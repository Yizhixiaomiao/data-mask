from __future__ import annotations

import shutil
from pathlib import Path

import fitz

from app.core.masker import enabled_replacements
from app.core.models import ScanResult, SensitiveItem


class PdfProcessor:
    def __init__(self, detector):
        self.detector = detector

    def scan(self, file_path: str) -> ScanResult:
        path = Path(file_path)
        self.detector.reset()
        document = fitz.open(path)
        if document.needs_pass:
            return ScanResult(path, "pdf", "PDF", "当前 PDF 受密码保护。", [], ["当前文件受密码保护，请先解除密码后再处理。"])
        items: list[SensitiveItem] = []
        warnings: list[str] = []
        text_found = False
        for page_index, page in enumerate(document, start=1):
            text = page.get_text("text")
            if text.strip():
                text_found = True
            items.extend(self.detector.detect_text(text, file_type="PDF", location=f"第{page_index}页"))
        if not text_found:
            warnings.append("该 PDF 可能是扫描图片型文件，当前版本仅稳定支持文本型 PDF。")
        return ScanResult(path, "pdf", "PDF", "已按文本型 PDF 处理。", items, warnings)

    def export_masked(self, file_path: str, output_path: str, items: list[SensitiveItem]) -> Path:
        source = Path(file_path)
        target = Path(output_path)
        shutil.copy2(source, target)
        document = fitz.open(target)
        if document.needs_pass:
            raise ValueError("当前文件受密码保护，请先解除密码后再处理。")
        replacements = enabled_replacements(items)
        for page in document:
            page.wrap_contents()
            to_insert: list[tuple[fitz.Rect, str]] = []
            for original, masked in replacements:
                for rect in page.search_for(original):
                    page.add_redact_annot(rect, fill=(1, 1, 1))
                    to_insert.append((rect, masked))
            if to_insert:
                page.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE)
                for rect, masked in to_insert:
                    page.insert_textbox(rect, masked, fontsize=max(7, rect.height * 0.6), color=(0, 0, 0), align=0)
        document.save(target, garbage=4, deflate=True)
        document.close()
        return target
