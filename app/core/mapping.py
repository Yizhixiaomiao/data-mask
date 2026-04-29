from __future__ import annotations

import json
from pathlib import Path

from app.core.models import SensitiveItem
from app.utils.file_utils import APP_NAME, APP_VERSION, now_text


def save_mapping(path: str | Path, source_file: str, source_type: str, items: list[SensitiveItem]) -> Path:
    target = Path(path)
    payload = {
        "project": APP_NAME,
        "version": APP_VERSION,
        "created_at": now_text(),
        "source_file": source_file,
        "source_type": source_type,
        "mappings": [
            {
                "masked_value": item.masked_value,
                "original_value": item.original_value,
                "type": item.sensitive_type,
                "risk_level": item.risk_level,
            }
            for item in items
            if item.enabled
        ],
    }
    target.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return target


def load_mapping(path: str | Path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))
