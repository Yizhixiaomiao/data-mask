from __future__ import annotations

from pathlib import Path

from app.core.excel_processor import ExcelProcessor
from app.core.pdf_processor import PdfProcessor
from app.core.ppt_processor import PptProcessor
from app.core.word_processor import WordProcessor
from app.utils.compatibility import compatibility_status


class FileRouter:
    DISPLAY_TYPES = {
        ".xlsx": "Excel",
        ".xls": "Excel",
        ".csv": "Excel",
        ".docx": "Word",
        ".doc": "Word",
        ".pdf": "PDF",
        ".pptx": "PPT",
        ".ppt": "PPT",
    }

    def __init__(self, detector):
        self.detector = detector

    def detect_type(self, file_path: str) -> tuple[str, str]:
        suffix = Path(file_path).suffix.lower()
        return suffix, self.DISPLAY_TYPES.get(suffix, "未知")

    def compatibility(self, file_path: str) -> str:
        return compatibility_status(file_path)

    def processor_for(self, file_path: str):
        suffix = Path(file_path).suffix.lower()
        if suffix in {".xlsx", ".xls", ".csv"}:
            return ExcelProcessor(self.detector)
        if suffix in {".docx", ".doc"}:
            return WordProcessor(self.detector)
        if suffix == ".pdf":
            return PdfProcessor(self.detector)
        if suffix in {".pptx", ".ppt"}:
            return PptProcessor(self.detector)
        raise ValueError("当前文件格式暂不支持。")
