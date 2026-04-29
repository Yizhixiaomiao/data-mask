from __future__ import annotations

import json
from copy import deepcopy
from pathlib import Path
from typing import Any

from app.utils.file_utils import load_json
from app.utils.paths import bundled_rules_path, custom_rules_path


DEFAULT_CUSTOM_RULES = {"custom_rules": [], "literal_sources": []}


class RulesManager:
    def __init__(self, base_rules_path: str | Path | None = None, custom_path: str | Path | None = None) -> None:
        self.base_rules_path = Path(base_rules_path) if base_rules_path else bundled_rules_path()
        self.custom_path = Path(custom_path) if custom_path else custom_rules_path()

    def load_effective_rules(self) -> dict[str, Any]:
        base_rules = load_json(self.base_rules_path)
        custom_payload = self.load_custom_rules_payload()
        merged = deepcopy(base_rules)
        merged["custom_rules"] = custom_payload.get("custom_rules", [])
        merged["literal_sources"] = custom_payload.get("literal_sources", [])
        return merged

    def load_custom_rules_payload(self) -> dict[str, Any]:
        if not self.custom_path.exists():
            return deepcopy(DEFAULT_CUSTOM_RULES)
        return json.loads(self.custom_path.read_text(encoding="utf-8"))

    def save_custom_rules(self, custom_rules: list[dict[str, Any]], literal_sources: list[dict[str, Any]] | None = None) -> Path:
        payload = {
            "custom_rules": custom_rules,
            "literal_sources": literal_sources if literal_sources is not None else self.load_custom_rules_payload().get("literal_sources", []),
        }
        self.custom_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        return self.custom_path

    def save_custom_payload(self, payload: dict[str, Any]) -> Path:
        merged = deepcopy(DEFAULT_CUSTOM_RULES)
        merged.update(payload)
        self.custom_path.write_text(json.dumps(merged, ensure_ascii=False, indent=2), encoding="utf-8")
        return self.custom_path
