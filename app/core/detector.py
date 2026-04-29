from __future__ import annotations

from collections import defaultdict
from pathlib import Path
import re

from app.core.models import SensitiveItem
from app.core.rules_manager import RulesManager
from app.utils.regex_rules import (
    REGEX_RULES,
    looks_like_low_information_text,
    probable_organization,
    probable_account,
    probable_name,
    probable_password,
)


class SensitiveDataDetector:
    def __init__(self, rules_path: str | Path):
        self.rules_manager = RulesManager(base_rules_path=rules_path)
        self.rules: dict = {}
        self.risk_levels: dict[str, str] = {}
        self.mask_labels: dict[str, str] = {}
        self.header_keywords: dict[str, list[str]] = {}
        self.custom_rules: list[dict] = []
        self.literal_sources: list[dict] = []
        self._counters: dict[str, int] = defaultdict(int)
        self._assigned: dict[tuple[str, str], str] = {}
        self.context_patterns: list[tuple[str, re.Pattern[str]]] = [
            (
                "客户名称",
                re.compile(r"(?:客户(?:名称|单位|公司)?|甲方|采购方|需求方)[：:\s]{0,3}([^\n，。；;,.]{2,60})"),
            ),
            (
                "供应商名称",
                re.compile(r"(?:供应商(?:名称|单位|公司)?|乙方|服务商|承建方)[：:\s]{0,3}([^\n，。；;,.]{2,60})"),
            ),
            (
                "联系人",
                re.compile(r"(?:联系人|联系人员|负责人|姓名)[：:\s]{0,3}([\u4e00-\u9fa5·]{2,10})"),
            ),
            (
                "地址",
                re.compile(r"(?:地址|收货地址|客户地址|详细地址)[：:\s]{0,3}([^\n]{4,80})"),
            ),
        ]
        self.reload_rules()

    def reload_rules(self) -> None:
        self.rules = self.rules_manager.load_effective_rules()
        self.risk_levels = self.rules["risk_levels"]
        self.mask_labels = dict(self.rules["mask_labels"])
        self.header_keywords = self.rules["header_keywords"]
        self.custom_rules = self.rules.get("custom_rules", [])
        self.literal_sources = self.rules.get("literal_sources", [])
        for rule in self.custom_rules:
            name = str(rule.get("name", "")).strip()
            label = str(rule.get("mask_label", "")).strip()
            if name and label:
                self.mask_labels[name] = label
        for source in self.literal_sources:
            name = str(source.get("name", "")).strip()
            label = str(source.get("mask_label", "")).strip()
            if name and label:
                self.mask_labels[name] = label

    def reset(self) -> None:
        self._counters.clear()
        self._assigned.clear()

    def detect_text(
        self,
        text: str,
        *,
        file_type: str,
        location: str,
        field_name: str = "",
    ) -> list[SensitiveItem]:
        if not text:
            return []

        normalized = str(text)
        found: list[SensitiveItem] = []
        seen: set[tuple[str, str]] = set()
        literal_values: set[str] = set()

        for sensitive_type, original, risk_level, method in self._extract_literal_source_entities(normalized):
            key = (sensitive_type, original)
            if key in seen:
                continue
            seen.add(key)
            literal_values.add(original)
            found.append(
                SensitiveItem(
                    enabled=True,
                    original_value=original,
                    masked_value=self._masked_value(sensitive_type, original),
                    sensitive_type=sensitive_type,
                    risk_level=risk_level,
                    file_type=file_type,
                    location=location,
                    field_name=field_name,
                    method=method,
                )
            )

        for sensitive_type, original in self._extract_contextual_entities(normalized, field_name):
            if original in literal_values:
                continue
            key = (sensitive_type, original)
            if key in seen:
                continue
            seen.add(key)
            found.append(
                SensitiveItem(
                    enabled=True,
                    original_value=original,
                    masked_value=self._masked_value(sensitive_type, original),
                    sensitive_type=sensitive_type,
                    risk_level=self.risk_levels[sensitive_type],
                    file_type=file_type,
                    location=location,
                    field_name=field_name,
                    method="上下文规则",
                )
            )

        for sensitive_type, pattern in REGEX_RULES.items():
            for match in pattern.finditer(normalized):
                original = match.group(0).strip()
                if original in literal_values:
                    continue
                if self._should_skip_match(sensitive_type, original, field_name):
                    continue
                if sensitive_type in {"客户名称", "供应商名称"} and any(item.original_value == original for item in found):
                    continue
                key = (sensitive_type, original)
                if key in seen:
                    continue
                seen.add(key)
                found.append(
                    SensitiveItem(
                        enabled=True,
                        original_value=original,
                        masked_value=self._masked_value(sensitive_type, original),
                        sensitive_type=sensitive_type,
                        risk_level=self.risk_levels[sensitive_type],
                        file_type=file_type,
                        location=location,
                        field_name=field_name,
                        method="正则",
                    )
                )

        for rule in self.custom_rules:
            if not rule.get("enabled", True):
                continue
            name = str(rule.get("name", "")).strip()
            pattern_text = str(rule.get("pattern", "")).strip()
            if not name or not pattern_text:
                continue
            try:
                pattern = re.compile(pattern_text)
            except re.error:
                continue
            for match in pattern.finditer(normalized):
                original = match.group(0).strip()
                if original in literal_values:
                    continue
                if self._should_skip_custom_match(original):
                    continue
                key = (name, original)
                if key in seen:
                    continue
                seen.add(key)
                found.append(
                    SensitiveItem(
                        enabled=True,
                        original_value=original,
                        masked_value=self._masked_value(name, original),
                        sensitive_type=name,
                        risk_level=str(rule.get("risk_level", "中")),
                        file_type=file_type,
                        location=location,
                        field_name=field_name,
                        method="自定义规则",
                    )
                )

        header_match = self._header_type(field_name)
        if header_match:
            value = normalized.strip()
            if value and not any(item.original_value == value for item in found):
                if value in literal_values:
                    return found
                if looks_like_low_information_text(value):
                    return found
                if header_match == "联系人" and not probable_name(value):
                    return found
                if header_match == "账号" and not probable_account(value):
                    return found
                if header_match == "密码" and not probable_password(value):
                    return found
                found.append(
                    SensitiveItem(
                        enabled=True,
                        original_value=value,
                        masked_value=self._masked_value(header_match, value),
                        sensitive_type=header_match,
                        risk_level=self.risk_levels[header_match],
                        file_type=file_type,
                        location=location,
                        field_name=field_name,
                        method="表头关键词",
                    )
                )

        return found

    def _extract_literal_source_entities(self, text: str) -> list[tuple[str, str, str, str]]:
        found: list[tuple[str, str, str, str]] = []
        for source in self.literal_sources:
            if not source.get("enabled", True):
                continue
            name = str(source.get("name", "")).strip() or "外部词表"
            risk_level = str(source.get("risk_level", "中")).strip() or "中"
            source_name = str(source.get("source_name", "")).strip()
            terms = source.get("terms", [])
            for raw_term in terms:
                term = str(raw_term).strip()
                if self._should_skip_literal_term(term):
                    continue
                if term in text:
                    method = f"外部词表:{source_name}" if source_name else "外部词表"
                    found.append((name, term, risk_level, method))
        return found

    def detect_table_row(
        self,
        values: list[str],
        headers: list[str],
        *,
        file_type: str,
        location_prefix: str,
    ) -> list[SensitiveItem]:
        result: list[SensitiveItem] = []
        for index, value in enumerate(values):
            header = headers[index] if index < len(headers) else ""
            location = f"{location_prefix} 第{index + 1}列"
            result.extend(self.detect_text(value, file_type=file_type, location=location, field_name=header))
        return result

    def _header_type(self, header: str) -> str | None:
        for sensitive_type, keywords in self.header_keywords.items():
            for keyword in keywords:
                if keyword and keyword in header:
                    return sensitive_type
        return None

    def _masked_value(self, sensitive_type: str, original: str) -> str:
        key = (sensitive_type, original)
        if key in self._assigned:
            return self._assigned[key]
        self._counters[sensitive_type] += 1
        label = self.mask_labels.get(sensitive_type, sensitive_type)
        masked = f"[{label}{self._counters[sensitive_type]:03d}]"
        self._assigned[key] = masked
        return masked

    def _should_skip_match(self, sensitive_type: str, original: str, field_name: str) -> bool:
        value = original.strip()
        if not value:
            return True
        if looks_like_low_information_text(value):
            return True
        if sensitive_type == "金额" and re.fullmatch(r"\d+(?:\.\d+)?", value):
            return True
        if sensitive_type in {"合同编号", "订单编号", "工单编号", "设备编号"}:
            if not re.search(r"\d{6,}", value):
                return True
            if not field_name.strip() and len(value) < 8:
                return True
        if sensitive_type in {"客户名称", "供应商名称"}:
            if any(symbol in value for symbol in "，。；！？\n"):
                return True
            if len(value) > 60:
                return True
            if not probable_organization(value):
                return True
        return False

    def _should_skip_custom_match(self, value: str) -> bool:
        stripped = value.strip()
        if not stripped:
            return True
        if looks_like_low_information_text(stripped):
            return True
        return False

    def _should_skip_literal_term(self, value: str) -> bool:
        stripped = value.strip()
        if not stripped or len(stripped) < 2:
            return True
        if looks_like_low_information_text(stripped):
            return True
        if re.fullmatch(r"[\d.\-_/]+", stripped):
            return True
        return False

    def _extract_contextual_entities(self, text: str, field_name: str) -> list[tuple[str, str]]:
        found: list[tuple[str, str]] = []
        if field_name.strip():
            header_type = self._header_type(field_name)
            if header_type:
                candidate = self._normalize_context_value(text)
                if self._is_context_candidate_valid(header_type, candidate):
                    found.append((header_type, candidate))
        for sensitive_type, pattern in self.context_patterns:
            for match in pattern.finditer(text):
                candidate = self._normalize_context_value(match.group(1))
                if not self._is_context_candidate_valid(sensitive_type, candidate):
                    continue
                found.append((sensitive_type, candidate))
        return found

    def _normalize_context_value(self, value: str) -> str:
        candidate = value.strip()
        candidate = re.split(r"[\n\r]", candidate)[0]
        candidate = re.split(r"[，。；;]", candidate)[0]
        candidate = re.split(r"\s+(?:联系人|联系人员|负责人|姓名|电话|手机号|地址)\b", candidate)[0]
        candidate = candidate.strip(" ：:[]【】()（）\"'")
        return candidate.strip()

    def _is_context_candidate_valid(self, sensitive_type: str, candidate: str) -> bool:
        if not candidate or looks_like_low_information_text(candidate):
            return False
        if sensitive_type in {"客户名称", "供应商名称"}:
            return probable_organization(candidate)
        if sensitive_type == "联系人":
            return probable_name(candidate)
        if sensitive_type == "地址":
            return len(candidate) >= 6 and not re.fullmatch(r"[\d.\-]+", candidate)
        if sensitive_type == "账号":
            return probable_account(candidate)
        if sensitive_type == "密码":
            return probable_password(candidate)
        return True
