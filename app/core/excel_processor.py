from __future__ import annotations

import csv
import shutil
from pathlib import Path

import openpyxl
import xlrd

from app.core.masker import apply_text_replacements
from app.core.models import ScanResult, SensitiveItem


class ExcelProcessor:
    def __init__(self, detector):
        self.detector = detector

    def scan(self, file_path: str) -> ScanResult:
        path = Path(file_path)
        suffix = path.suffix.lower()
        self.detector.reset()
        if suffix == ".xlsx":
            items = self._scan_xlsx(path)
        elif suffix == ".csv":
            items = self._scan_csv(path)
        elif suffix == ".xls":
            items = self._scan_xls(path)
        else:
            raise ValueError("不支持的 Excel 格式。")
        warnings = []
        if suffix == ".xls":
            warnings.append("旧版 xls 可扫描，但写回兼容性有限，建议另存为 xlsx 后再处理。")
        return ScanResult(path, suffix.lstrip("."), "Excel", self._compatibility(path), items, warnings)

    def export_masked(self, file_path: str, output_path: str, items: list[SensitiveItem]) -> Path:
        source = Path(file_path)
        target = Path(output_path)
        suffix = source.suffix.lower()
        if suffix == ".xlsx":
            shutil.copy2(source, target)
            workbook = openpyxl.load_workbook(target)
            for sheet in workbook.worksheets:
                for row in sheet.iter_rows():
                    for cell in row:
                        if isinstance(cell.value, str):
                            cell.value = apply_text_replacements(cell.value, items)
            workbook.save(target)
            return target
        if suffix == ".csv":
            with source.open("r", encoding="utf-8-sig", newline="") as handle:
                rows = list(csv.reader(handle))
            with target.open("w", encoding="utf-8-sig", newline="") as handle:
                writer = csv.writer(handle)
                for row in rows:
                    writer.writerow([apply_text_replacements(cell, items) for cell in row])
            return target
        raise ValueError("旧版 xls 不支持稳定写回，建议另存为 xlsx 后再生成脱敏文件。")

    def _scan_xlsx(self, path: Path) -> list[SensitiveItem]:
        workbook = openpyxl.load_workbook(path, data_only=False)
        result: list[SensitiveItem] = []
        for sheet in workbook.worksheets:
            headers = self._sheet_headers(sheet)
            for row_index, row in enumerate(sheet.iter_rows(), start=1):
                values = ["" if cell.value is None else str(cell.value) for cell in row]
                location = f"Sheet {sheet.title} 第{row_index}行"
                result.extend(self.detector.detect_table_row(values, headers, file_type="Excel", location_prefix=location))
        return result

    def _scan_csv(self, path: Path) -> list[SensitiveItem]:
        with path.open("r", encoding="utf-8-sig", newline="") as handle:
            rows = list(csv.reader(handle))
        headers = rows[0] if rows else []
        result: list[SensitiveItem] = []
        for row_index, row in enumerate(rows[1:], start=2):
            result.extend(self.detector.detect_table_row(row, headers, file_type="Excel", location_prefix=f"CSV 第{row_index}行"))
        return result

    def _scan_xls(self, path: Path) -> list[SensitiveItem]:
        workbook = xlrd.open_workbook(path)
        result: list[SensitiveItem] = []
        for sheet in workbook.sheets():
            headers = [str(sheet.cell_value(0, col)).strip() for col in range(sheet.ncols)] if sheet.nrows else []
            for row_index in range(sheet.nrows):
                values = [str(sheet.cell_value(row_index, col)).strip() for col in range(sheet.ncols)]
                result.extend(
                    self.detector.detect_table_row(
                        values,
                        headers,
                        file_type="Excel",
                        location_prefix=f"Sheet {sheet.name} 第{row_index + 1}行",
                    )
                )
        return result

    def _sheet_headers(self, sheet) -> list[str]:
        if sheet.max_row < 1:
            return []
        return ["" if cell.value is None else str(cell.value).strip() for cell in sheet[1]]

    def _compatibility(self, path: Path) -> str:
        if path.suffix.lower() == ".xls":
            return "旧版 xls 已兼容扫描，建议另存为 xlsx 后生成脱敏文件。"
        return "已按通用 Excel 文件格式处理，不区分 Microsoft Office 或 WPS 来源。"
