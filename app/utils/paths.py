from __future__ import annotations

import sys
from pathlib import Path


def app_root() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys._MEIPASS)  # type: ignore[attr-defined]
    return Path(__file__).resolve().parents[1]


def bundled_rules_path() -> Path:
    return app_root() / "config" / "rules.json"


def writable_config_dir() -> Path:
    target = Path.cwd() / "config"
    target.mkdir(parents=True, exist_ok=True)
    return target


def custom_rules_path() -> Path:
    return writable_config_dir() / "custom_rules.json"
