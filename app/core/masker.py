from __future__ import annotations

from app.core.models import SensitiveItem


def enabled_replacements(items: list[SensitiveItem]) -> list[tuple[str, str]]:
    replacements: dict[str, str] = {}
    for item in items:
        if item.enabled:
            replacements[item.original_value] = item.masked_value
    return sorted(replacements.items(), key=lambda pair: len(pair[0]), reverse=True)


def apply_text_replacements(text: str, items: list[SensitiveItem]) -> str:
    if not text:
        return text
    result = str(text)
    for original, masked in enabled_replacements(items):
        result = result.replace(original, masked)
    return result
