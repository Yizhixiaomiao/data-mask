from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass
class SensitiveItem:
    enabled: bool
    original_value: str
    masked_value: str
    sensitive_type: str
    risk_level: str
    file_type: str
    location: str
    field_name: str
    method: str
    context: dict[str, Any] = field(default_factory=dict)


@dataclass
class ScanStats:
    total: int = 0
    high: int = 0
    medium: int = 0
    low: int = 0
    by_type: dict[str, int] = field(default_factory=dict)


@dataclass
class ScanResult:
    source_file: Path
    source_type: str
    display_type: str
    compatibility_status: str
    items: list[SensitiveItem] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    @property
    def stats(self) -> ScanStats:
        stats = ScanStats()
        for item in self.items:
            stats.total += 1
            stats.by_type[item.sensitive_type] = stats.by_type.get(item.sensitive_type, 0) + 1
            if item.risk_level == "高":
                stats.high += 1
            elif item.risk_level == "中":
                stats.medium += 1
            else:
                stats.low += 1
        return stats


@dataclass
class OutputBundle:
    output_dir: Path
    masked_file: Path | None
    mapping_file: Path
    report_file: Path
