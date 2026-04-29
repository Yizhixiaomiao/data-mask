from __future__ import annotations

import csv
from pathlib import Path

import fitz
import openpyxl
import xlrd
from docx import Document
from pptx import Presentation


class LiteralSourceExtractor:
    SUPPORTED_EXTENSIONS = {".xlsx", ".xls", ".csv", ".docx", ".txt", ".pdf", ".pptx"}

    def extract_terms(self, file_path: str | Path) -> list[str]:
        path = Path(file_path)
        suffix = path.suffix.lower()
        if suffix not in self.SUPPORTED_EXTENSIONS:
            raise ValueError("当前词表文件仅支持 xlsx、xls、csv、docx、txt、pdf、pptx。")

        if suffix == ".xlsx":
            return self._extract_xlsx(path)
        if suffix == ".xls":
            return self._extract_xls(path)
        if suffix == ".csv":
            return self._extract_csv(path)
        if suffix == ".docx":
            return self._extract_docx(path)
        if suffix == ".txt":
            return self._extract_txt(path)
        if suffix == ".pdf":
            return self._extract_pdf(path)
        return self._extract_pptx(path)

    def _extract_xlsx(self, path: Path) -> list[str]:
        workbook = openpyxl.load_workbook(path, data_only=True)
        values: list[str] = []
        for sheet in workbook.worksheets:
            for row in sheet.iter_rows():
                for cell in row:
                    if cell.value is not None:
                        values.append(str(cell.value))
        return self._normalize_terms(values)

    def _extract_xls(self, path: Path) -> list[str]:
        workbook = xlrd.open_workbook(path)
        values: list[str] = []
        for sheet in workbook.sheets():
            for row_index in range(sheet.nrows):
                for col_index in range(sheet.ncols):
                    value = sheet.cell_value(row_index, col_index)
                    if value not in ("", None):
                        values.append(str(value))
        return self._normalize_terms(values)

    def _extract_csv(self, path: Path) -> list[str]:
        values: list[str] = []
        with path.open("r", encoding="utf-8-sig", newline="") as handle:
            for row in csv.reader(handle):
                values.extend(row)
        return self._normalize_terms(values)

    def _extract_docx(self, path: Path) -> list[str]:
        document = Document(path)
        values: list[str] = [paragraph.text for paragraph in document.paragraphs]
        for table in document.tables:
            for row in table.rows:
                for cell in row.cells:
                    values.append(cell.text)
        return self._normalize_terms(values)

    def _extract_txt(self, path: Path) -> list[str]:
        text = path.read_text(encoding="utf-8")
        return self._normalize_terms(text.splitlines())

    def _extract_pdf(self, path: Path) -> list[str]:
        document = fitz.open(path)
        if document.needs_pass:
            raise ValueError("词表 PDF 受密码保护，请先解密后再导入。")
        values: list[str] = []
        for page in document:
            values.extend(page.get_text("text").splitlines())
        return self._normalize_terms(values)

    def _extract_pptx(self, path: Path) -> list[str]:
        presentation = Presentation(path)
        values: list[str] = []
        for slide in presentation.slides:
            for shape in slide.shapes:
                if hasattr(shape, "text") and shape.text:
                    values.extend(shape.text.splitlines())
                if getattr(shape, "has_table", False):
                    for row in shape.table.rows:
                        for cell in row.cells:
                            values.extend(cell.text.splitlines())
        return self._normalize_terms(values)

    def _normalize_terms(self, raw_values: list[str]) -> list[str]:
        unique: dict[str, str] = {}
        for raw in raw_values:
            for part in self._split_value(raw):
                normalized = part.strip()
                if len(normalized) < 2:
                    continue
                if normalized.casefold() not in unique:
                    unique[normalized.casefold()] = normalized
        return sorted(unique.values(), key=len, reverse=True)

    def _split_value(self, raw: str) -> list[str]:
        text = str(raw).replace("\u3000", " ").strip()
        if not text:
            return []
        separators = ["\n", "\r", "\t", "；", ";", "，", ",", "|"]
        parts = [text]
        for separator in separators:
            next_parts: list[str] = []
            for part in parts:
                next_parts.extend(part.split(separator))
            parts = next_parts
        return [part.strip() for part in parts if part.strip()]
