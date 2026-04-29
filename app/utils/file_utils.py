from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path


APP_NAME = "data-mask"
APP_VERSION = "1.0.0"
OUTPUT_DIR_NAME = "data-mask-output"


def now_text() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def ensure_output_dir(source_file: Path, preferred_dir: str | None = None) -> Path:
    if preferred_dir:
        target = Path(preferred_dir)
    else:
        target = source_file.parent / OUTPUT_DIR_NAME
    target.mkdir(parents=True, exist_ok=True)
    return target


def build_output_path(source_file: Path, output_dir: Path, suffix: str, extension: str | None = None) -> Path:
    ext = extension if extension is not None else source_file.suffix
    return output_dir / f"{source_file.stem}{suffix}{ext}"


def load_json(path: str | Path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))
