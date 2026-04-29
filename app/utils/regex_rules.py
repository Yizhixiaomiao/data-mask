from __future__ import annotations

import re


REGEX_RULES: dict[str, re.Pattern[str]] = {
    "手机号": re.compile(r"(?<!\d)1[3-9]\d{9}(?!\d)"),
    "身份证号": re.compile(r"(?<!\d)[1-9]\d{5}(18|19|20)\d{2}(0[1-9]|1[0-2])(0[1-9]|[12]\d|3[01])\d{3}[\dXx](?!\d)"),
    "邮箱": re.compile(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+"),
    "固定电话": re.compile(r"(?<!\d)0\d{2,3}-?\d{7,8}(?!\d)"),
    "IP地址": re.compile(r"\b((25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)\.){3}(25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)\b"),
    "URL": re.compile(r"https?://[^\s]+"),
    "银行卡号": re.compile(r"(?<!\d)\d{16,19}(?!\d)"),
    "客户名称": re.compile(r"[\u4e00-\u9fa5A-Za-z0-9()（）\-]{2,50}(有限公司|股份有限公司|集团|公司|中心|研究院|医院|学校|厂|分公司)"),
    "供应商名称": re.compile(r"[\u4e00-\u9fa5A-Za-z0-9()（）\-]{2,50}(有限公司|股份有限公司|集团|公司|中心|研究院|医院|学校|厂|分公司)"),
    "合同编号": re.compile(r"\b(?:HT|CON|CN)[-_]?(?:[A-Z]{1,4}[-_]?)?\d{6,}\b", re.IGNORECASE),
    "订单编号": re.compile(r"\b(?:DD|ORD|SO)[-_]?(?:[A-Z]{1,4}[-_]?)?\d{6,}\b", re.IGNORECASE),
    "工单编号": re.compile(r"\b(?:GD|WK|WO)[-_]?(?:[A-Z]{1,4}[-_]?)?\d{6,}\b", re.IGNORECASE),
    "设备编号": re.compile(r"\b(?:SB|DEV|EQ)[-_]?(?:[A-Z]{1,4}[-_]?)?\d{6,}\b", re.IGNORECASE),
    "金额": re.compile(r"(?:(?:人民币)?[¥￥]\s?\d+(?:,\d{3})*(?:\.\d{1,2})?|(?<![\w.])\d+(?:,\d{3})*(?:\.\d{1,2})?(?:元|万元|美元|USD))(?!\w)", re.IGNORECASE),
}


def probable_account(value: str) -> bool:
    return bool(re.fullmatch(r"[A-Za-z][A-Za-z0-9_.@-]{3,31}", value))


def probable_password(value: str) -> bool:
    if len(value) < 6 or len(value) > 32:
        return False
    if " " in value:
        return False
    return bool(re.fullmatch(r"[A-Za-z0-9@#$%^&*_.!+=-]+", value))


def probable_name(value: str) -> bool:
    if 2 <= len(value) <= 10 and re.fullmatch(r"[\u4e00-\u9fa5·]{2,10}", value):
        return True
    return False


def looks_like_outline_number(value: str) -> bool:
    text = value.strip()
    if re.fullmatch(r"\d+(?:[.\-、]\d+){0,5}[.)]?", text):
        return True
    if re.fullmatch(r"[（(]?\d+[）)]", text):
        return True
    return False


def looks_like_low_information_text(value: str) -> bool:
    text = value.strip()
    if not text:
        return True
    if looks_like_outline_number(text):
        return True
    if re.fullmatch(r"[A-Za-z]{1,3}", text):
        return True
    return False


def probable_organization(value: str) -> bool:
    text = value.strip()
    if len(text) < 4 or len(text) > 60:
        return False
    suffixes = ("有限公司", "股份有限公司", "集团", "公司", "中心", "研究院", "医院", "学校", "厂", "分公司")
    return any(suffix in text for suffix in suffixes)
