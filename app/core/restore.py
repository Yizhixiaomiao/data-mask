from __future__ import annotations

from app.core.mapping import load_mapping


def restore_text(mapping_path: str, text: str) -> str:
    payload = load_mapping(mapping_path)
    mappings = payload.get("mappings", [])
    result = text
    ordered = sorted(mappings, key=lambda item: len(item["masked_value"]), reverse=True)
    for item in ordered:
        result = result.replace(item["masked_value"], item["original_value"])
    return result
