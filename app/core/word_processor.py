from __future__ import annotations

import shutil
from pathlib import Path

from docx import Document

from app.core.masker import apply_text_replacements
from app.core.models import ScanResult, SensitiveItem


class WordProcessor:
    def __init__(self, detector):
        self.detector = detector

    def scan(self, file_path: str) -> ScanResult:
        path = Path(file_path)
        self.detector.reset()
        if path.suffix.lower() == ".doc":
            return ScanResult(
                path,
                "doc",
                "Word",
                "旧版 doc 仅提供兼容提示，建议另存为 docx 后处理。",
                [],
                ["旧版 doc 当前不做稳定解析和写回，请先使用 Office 或 WPS 另存为 docx。"],
            )
        document = Document(path)
        items: list[SensitiveItem] = []
        for index, paragraph in enumerate(document.paragraphs, start=1):
            items.extend(
                self.detector.detect_text(
                    paragraph.text,
                    file_type="Word",
                    location=f"段落 {index}",
                )
            )
        for table_index, table in enumerate(document.tables, start=1):
            headers = [cell.text.strip() for cell in table.rows[0].cells] if table.rows else []
            for row_index, row in enumerate(table.rows, start=1):
                values = [cell.text.strip() for cell in row.cells]
                items.extend(
                    self.detector.detect_table_row(
                        values,
                        headers,
                        file_type="Word",
                        location_prefix=f"表格 {table_index} 第{row_index}行",
                    )
                )
        for section_index, section in enumerate(document.sections, start=1):
            for para_index, paragraph in enumerate(section.header.paragraphs, start=1):
                items.extend(self.detector.detect_text(paragraph.text, file_type="Word", location=f"页眉 {section_index}-{para_index}"))
            for para_index, paragraph in enumerate(section.footer.paragraphs, start=1):
                items.extend(self.detector.detect_text(paragraph.text, file_type="Word", location=f"页脚 {section_index}-{para_index}"))
        return ScanResult(path, "docx", "Word", "已按通用 docx 文件格式处理，不区分 Microsoft Office 或 WPS 来源。", items, [])

    def export_masked(self, file_path: str, output_path: str, items: list[SensitiveItem]) -> Path:
        source = Path(file_path)
        if source.suffix.lower() == ".doc":
            raise ValueError("旧版 doc 不支持稳定写回，建议另存为 docx 后再生成脱敏文件。")
        target = Path(output_path)
        shutil.copy2(source, target)
        document = Document(target)
        for paragraph in document.paragraphs:
            self._replace_paragraph(paragraph, items)
        for table in document.tables:
            for row in table.rows:
                for cell in row.cells:
                    for paragraph in cell.paragraphs:
                        self._replace_paragraph(paragraph, items)
        for section in document.sections:
            for paragraph in section.header.paragraphs:
                self._replace_paragraph(paragraph, items)
            for paragraph in section.footer.paragraphs:
                self._replace_paragraph(paragraph, items)
        document.save(target)
        return target

    def _replace_paragraph(self, paragraph, items: list[SensitiveItem]) -> None:
        text = paragraph.text
        updated = apply_text_replacements(text, items)
        if updated == text:
            return
        if paragraph.runs:
            paragraph.runs[0].text = updated
            for run in paragraph.runs[1:]:
                run.text = ""
        else:
            paragraph.text = updated
