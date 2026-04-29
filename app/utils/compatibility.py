from __future__ import annotations

from pathlib import Path


LEGACY_NOTICE = "当前文件为旧版 Office 格式，建议另存为 xlsx/docx/pptx 后处理，以获得最佳兼容性。"


def compatibility_status(path: str | Path) -> str:
    suffix = Path(path).suffix.lower()
    if suffix in {".xlsx", ".docx", ".pptx", ".pdf", ".csv"}:
        return "已按通用文件格式处理，不区分 Microsoft Office 或 WPS 来源。"
    if suffix in {".xls", ".doc", ".ppt"}:
        return LEGACY_NOTICE
    return "当前文件格式暂不支持。"
