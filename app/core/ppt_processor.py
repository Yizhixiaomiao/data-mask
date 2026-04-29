from __future__ import annotations

import shutil
from pathlib import Path

from pptx import Presentation

from app.core.masker import apply_text_replacements
from app.core.models import ScanResult, SensitiveItem


class PptProcessor:
    def __init__(self, detector):
        self.detector = detector

    def scan(self, file_path: str) -> ScanResult:
        path = Path(file_path)
        self.detector.reset()
        if path.suffix.lower() == ".ppt":
            return ScanResult(
                path,
                "ppt",
                "PPT",
                "旧版 ppt 仅提供兼容提示，建议另存为 pptx 后处理。",
                [],
                ["旧版 ppt 当前不做稳定解析和写回，请先使用 Office 或 WPS 另存为 pptx。"],
            )
        presentation = Presentation(path)
        items: list[SensitiveItem] = []
        for slide_index, slide in enumerate(presentation.slides, start=1):
            for shape_index, shape in enumerate(slide.shapes, start=1):
                if hasattr(shape, "text") and shape.text:
                    items.extend(
                        self.detector.detect_text(
                            shape.text,
                            file_type="PPT",
                            location=f"第{slide_index}张幻灯片 形状{shape_index}",
                        )
                    )
                if getattr(shape, "has_table", False):
                    table = shape.table
                    headers = [cell.text.strip() for cell in table.rows[0].cells] if table.rows else []
                    for row_index, row in enumerate(table.rows, start=1):
                        values = [cell.text.strip() for cell in row.cells]
                        items.extend(
                            self.detector.detect_table_row(
                                values,
                                headers,
                                file_type="PPT",
                                location_prefix=f"第{slide_index}张幻灯片 表格第{row_index}行",
                            )
                        )
        return ScanResult(path, "pptx", "PPT", "已按通用 pptx 文件格式处理，不区分 Microsoft Office 或 WPS 来源。", items, [])

    def export_masked(self, file_path: str, output_path: str, items: list[SensitiveItem]) -> Path:
        source = Path(file_path)
        if source.suffix.lower() == ".ppt":
            raise ValueError("旧版 ppt 不支持稳定写回，建议另存为 pptx 后再生成脱敏文件。")
        target = Path(output_path)
        shutil.copy2(source, target)
        presentation = Presentation(target)
        for slide in presentation.slides:
            for shape in slide.shapes:
                if hasattr(shape, "text_frame") and shape.has_text_frame:
                    for paragraph in shape.text_frame.paragraphs:
                        for run in paragraph.runs:
                            run.text = apply_text_replacements(run.text, items)
                if getattr(shape, "has_table", False):
                    for row in shape.table.rows:
                        for cell in row.cells:
                            cell.text = apply_text_replacements(cell.text, items)
        presentation.save(target)
        return target
