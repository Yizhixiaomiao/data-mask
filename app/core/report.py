from __future__ import annotations

from pathlib import Path

from app.core.models import ScanResult
from app.utils.file_utils import now_text


def build_report_text(scan_result: ScanResult) -> str:
    stats = scan_result.stats
    type_lines = [f"{key}：{value} 个" for key, value in sorted(stats.by_type.items())]
    warning_lines = scan_result.warnings or ["无"]
    lines = [
        "data-mask 敏感数据扫描报告",
        "",
        f"文件名称：{scan_result.source_file.name}",
        f"文件类型：{scan_result.display_type}",
        f"扫描时间：{now_text()}",
        "",
        "扫描结果：",
        f"共识别敏感项：{stats.total} 个",
        f"高风险项：{stats.high} 个",
        f"中风险项：{stats.medium} 个",
        f"低风险项：{stats.low} 个",
        "",
        "类型统计：",
        *type_lines,
        "",
        "兼容性说明：",
        scan_result.compatibility_status,
        "",
        "安全建议：",
        "建议仅将脱敏版文件提供给外部 AI 工具，映射表仅限企业内部保管。",
        "还原后的真实数据仅可在受控内网或授权终端内部使用。",
        "",
        "处理提示：",
        *warning_lines,
        "",
    ]
    return "\n".join(lines)


def save_report(path: str | Path, scan_result: ScanResult) -> Path:
    target = Path(path)
    target.write_text(build_report_text(scan_result), encoding="utf-8")
    return target
