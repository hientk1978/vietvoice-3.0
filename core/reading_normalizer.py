"""Conservative Vietnamese reading-text normalization, separate from source text."""
from __future__ import annotations
import re

# Ambiguous short forms are deliberately omitted until an editorial dictionary is approved.
ABBREVIATIONS = {
    "Bộ GD&ĐT": "Bộ Giáo dục và Đào tạo",
    "GD&ĐT": "Giáo dục và Đào tạo",
    "KH&CN": "Khoa học và Công nghệ",
    "UBND": "Ủy ban nhân dân",
    "HĐND": "Hội đồng nhân dân",
    "PGS. TS.": "Phó Giáo sư, Tiến sĩ",
    "PGS.TS": "Phó Giáo sư, Tiến sĩ",
    "GS. TS.": "Giáo sư, Tiến sĩ",
    "GS.TS": "Giáo sư, Tiến sĩ",
    "TP.HCM": "Thành phố Hồ Chí Minh",
    "TP HCM": "Thành phố Hồ Chí Minh",
    "QĐND": "Quân đội nhân dân",
    "CAND": "Công an nhân dân",
    "TTXVN": "Thông tấn xã Việt Nam",
    "ThS": "Thạc sĩ",
    "TS": "Tiến sĩ",
    "BS": "Bác sĩ",
}

def normalize_reading_text(text: str) -> tuple[str, list[str]]:
    """Return (suggested reading copy, unresolved abbreviation flags); never mutate input."""
    result = text
    for short, full in sorted(ABBREVIATIONS.items(), key=lambda item: len(item[0]), reverse=True):
        pattern = re.compile(r"(?<![\wÀ-ỹĐđ])" + re.escape(short) + r"(?![\wÀ-ỹĐđ])", re.IGNORECASE)
        result = pattern.sub(full, result)
    result = re.sub(r"(?<!\d)(\d{1,2})h(\d{2})(?!\d)", r"\1 giờ \2 phút", result, flags=re.I)
    result = re.sub(r"(?<!\d)(\d+(?:[.,]\d+)?)\s*km\b", r"\1 ki-lô-mét", result, flags=re.I)
    result = re.sub(r"(?<!\d)(\d+(?:[.,]\d+)?)\s*%", r"\1 phần trăm", result)
    result = re.sub(r"(?<!\d)(\d+(?:[.,]\d+)?)\s*°\s*C\b", r"\1 độ C", result, flags=re.I)
    known = {key.upper() for key in ABBREVIATIONS}
    flags = []
    pattern = r"(?<!\w)(?:[A-ZĐ]{2,}(?:&[A-ZĐ]{2,})?|[A-ZĐ]{2,}\.[A-ZĐ.]{1,})(?!\w)"
    for token in sorted(set(re.findall(pattern, text))):
        if token.upper() not in known:
            flags.append(token)
    return result, flags
