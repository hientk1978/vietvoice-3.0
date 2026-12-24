"""Conservative Vietnamese proofreading rules.

This is a rule-based first pass, not a general-purpose Vietnamese spellchecker,
AI editor, or fact checker. Suggestions are never applied automatically.
"""
from __future__ import annotations
import re
from typing import Any

# Exact lexical/phrase corrections. Keep these conservative and explainable.
_RULES = [
    (re.compile(r"\bVông(?=\s+an\b)", re.IGNORECASE), "Công", "Lỗi gõ có khả năng cao", "Trong ngữ cảnh '... an', 'Vông' nhiều khả năng là lỗi gõ của 'Công'."),
    (re.compile(r"\bxẩy ra\b", re.IGNORECASE), "xảy ra", "Từ ngữ", "Cách viết chuẩn thông dụng là 'xảy ra'."),
    (re.compile(r"\bsát nhập\b", re.IGNORECASE), "sáp nhập", "Từ ngữ", "Trong nghĩa hợp nhất đơn vị, cách viết là 'sáp nhập'."),
    (re.compile(r"\bchính sác\b", re.IGNORECASE), "chính xác", "Lỗi gõ", "Có khả năng thiếu/sai ký tự trong từ 'chính xác'."),
    (re.compile(r"\bchuẩn đoán\b", re.IGNORECASE), "chẩn đoán", "Từ ngữ", "Danh từ/động từ chuyên môn thường dùng là 'chẩn đoán'."),
    (re.compile(r"\btrãi qua\b", re.IGNORECASE), "trải qua", "Từ ngữ", "Trong nghĩa kinh qua, cách viết là 'trải qua'."),
    (re.compile(r"\bnhận chức\b", re.IGNORECASE), "nhậm chức", "Từ ngữ", "Trong nghĩa bắt đầu đảm nhiệm chức vụ, dùng 'nhậm chức'."),
    (re.compile(r"\bchấp hành nghiêm chỉnh\b", re.IGNORECASE), "chấp hành nghiêm", "Diễn đạt cần xem xét", "Cụm 'chấp hành nghiêm chỉnh' có thể thừa nghĩa; cần xem ngữ cảnh trước khi sửa."),
]


def _preserve_case(source: str, replacement: str) -> str:
    if source.isupper(): return replacement.upper()
    if source[:1].isupper(): return replacement[:1].upper() + replacement[1:]
    return replacement


def proofread(text: str) -> dict[str, Any]:
    suggestions: list[dict[str, Any]] = []
    occupied: list[tuple[int, int]] = []
    def add(start: int, end: int, original: str, replacement: str, category: str, reason: str, confidence: str = "high"):
        if any(start < b and end > a for a, b in occupied): return
        occupied.append((start, end))
        suggestions.append({"id": f"s{len(suggestions)+1}", "start": start, "end": end,
            "original": original, "replacement": replacement, "category": category,
            "reason": reason, "confidence": confidence})

    for pattern, replacement, category, reason in _RULES:
        for m in pattern.finditer(text):
            original = m.group(0)
            repl = _preserve_case(original, replacement)
            # For a phrase-level match, retain the user's case only on first character.
            add(m.start(), m.end(), original, repl, category, reason,
                "medium" if category == "Diễn đạt cần xem xét" else "high")

    # Repeated adjacent words (e.g. "và và") are likely typing errors.
    for m in re.finditer(r"(?i)\b([A-Za-zÀ-ỹĐđ]{2,})\s+\1\b", text):
        add(m.start(1), m.end(1), m.group(1), "", "Lặp từ", "Hai từ liền nhau bị lặp; kiểm tra xem có phải lỗi gõ không.")

    # Punctuation spacing: flag only, do not attempt broad sentence rewriting.
    for m in re.finditer(r"(?<=[\wÀ-ỹĐđ])\s+([,.;:!?])", text):
        add(m.start(), m.end(), m.group(0), m.group(1), "Dấu câu", "Không đặt khoảng trắng trước dấu câu.")
    for m in re.finditer(r"([,;:!?])(?=[^\s\d])", text):
        # Avoid suggesting a change inside URLs or decimal-like tokens.
        if m.start() > 0 and text[max(0,m.start()-8):m.start()].lower().find('http') >= 0: continue
        add(m.start()+1, m.end()+1, m.group(0)[1:], " " + m.group(0)[1:], "Dấu câu", "Thông thường cần một khoảng trắng sau dấu câu.")

    suggestions.sort(key=lambda x: (x['start'], x['end']))
    for i, item in enumerate(suggestions, 1): item['id'] = f"s{i}"
    return {"suggestions": suggestions, "count": len(suggestions),
        "engine": "VietVoice conservative newsroom rules v0.1",
        "scope_note": "Bản thử nghiệm dựa trên bộ quy tắc và lỗi thường gặp có kiểm soát. Chưa có từ điển tiếng Việt đầy đủ, chưa phát hiện được mọi lỗi chính tả/ngữ pháp, chưa xác minh tên riêng, chức danh, địa danh, số liệu hoặc sự thật. Không tự động sửa."}
