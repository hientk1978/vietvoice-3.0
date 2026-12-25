"""VietVoice Vietnamese newsroom proofreading engine.

Deterministic, explainable checks. This is not a full Vietnamese dictionary or
fact-checker; every finding is advisory and must be reviewed by an editor.
"""
from __future__ import annotations
import re
from typing import Any

# Conservative phrase-level corrections. Avoid broad single-syllable replacement.
_RULES = [
    (r"\bVông(?=\s+an\b)", "Công", "Lỗi gõ theo ngữ cảnh", "Trong cụm tên đơn vị '... an nhân dân', 'Vông' nhiều khả năng là lỗi gõ của 'Công'.", "high"),
    (r"\bxẩy ra\b", "xảy ra", "Chính tả", "Cách viết chuẩn là 'xảy ra'.", "high"),
    (r"\bsát nhập\b", "sáp nhập", "Chính tả / dùng từ", "Trong nghĩa hợp nhất tổ chức, dùng 'sáp nhập'.", "high"),
    (r"\bchính sác\b", "chính xác", "Lỗi gõ", "Có khả năng gõ nhầm trong từ 'chính xác'.", "high"),
    (r"\bchuẩn đoán\b", "chẩn đoán", "Chính tả / thuật ngữ", "Thuật ngữ y khoa thông dụng là 'chẩn đoán'.", "high"),
    (r"\btrãi qua\b", "trải qua", "Chính tả", "Trong nghĩa kinh qua, dùng 'trải qua'.", "high"),
    (r"\bnhận chức\b", "nhậm chức", "Dùng từ", "Trong nghĩa bắt đầu đảm nhiệm chức vụ, dùng 'nhậm chức'.", "medium"),
    (r"\bbổ xung\b", "bổ sung", "Chính tả", "Cách viết đúng là 'bổ sung'.", "high"),
    (r"\bsuất sắc\b", "xuất sắc", "Chính tả", "Cách viết đúng là 'xuất sắc'.", "high"),
    (r"\bthăm quan\b", "tham quan", "Chính tả / dùng từ", "Trong nghĩa đi xem, tìm hiểu một địa điểm, dùng 'tham quan'.", "high"),
    (r"\bvô hình chung\b", "vô hình trung", "Dùng từ", "Thành ngữ chuẩn là 'vô hình trung'.", "high"),
    (r"\btựu chung\b", "tựu trung", "Dùng từ", "Trong nghĩa xét chung lại, dùng 'tựu trung'.", "high"),
    (r"\bbàng quang\b(?=\s+(?:với|trước|trong)\b)", "bàng quan", "Dùng từ theo ngữ cảnh", "Nếu mang nghĩa thờ ơ, đứng ngoài cuộc, từ đúng là 'bàng quan'. Cần đọc lại ngữ cảnh.", "medium"),
    (r"\bgiành\s+(?:cho|để)\s+(?:các?\s+)?(?:đối tượng|người|học sinh|sinh viên)\b", None, "Cần xem xét ngữ cảnh", "Phân biệt 'dành' (để riêng, phân bổ) với 'giành' (đạt được bằng nỗ lực/cạnh tranh). Kiểm tra nghĩa câu.", "low"),
    (r"\bchấp hành nghiêm chỉnh\b", "chấp hành nghiêm", "Diễn đạt", "Có thể rút gọn thành 'chấp hành nghiêm' nếu không làm thay đổi sắc thái câu.", "low"),
    (r"\bnhằm mục đích\b", "nhằm", "Diễn đạt / khả năng thừa từ", "'Nhằm' đã thể hiện mục đích; cân nhắc bỏ 'mục đích' nếu câu không cần nhấn mạnh.", "low"),
]

_WORD = r"[A-Za-zÀ-ỹĐđ]+"

def _case_like(src: str, dst: str) -> str:
    if not dst: return ""
    if src.isupper(): return dst.upper()
    if src[:1].isupper(): return dst[:1].upper() + dst[1:]
    return dst

def _loc(text: str, start: int) -> tuple[int, int]:
    line = text.count("\n", 0, start) + 1
    last = text.rfind("\n", 0, start)
    return line, start - last

def proofread(text: str, level: str = "review") -> dict[str, Any]:
    findings: list[dict[str, Any]] = []
    occupied: list[tuple[int, int]] = []
    def add(start: int, end: int, original: str, replacement: str | None, category: str,
            reason: str, confidence: str = "medium", severity: str = "warning"):
        if start < 0 or end < start or any(start < b and end > a for a, b in occupied): return
        occupied.append((start, end))
        line, col = _loc(text, start)
        findings.append({"id": "", "start": start, "end": end, "line": line, "column": col,
            "original": original, "replacement": replacement, "category": category,
            "reason": reason, "confidence": confidence, "severity": severity,
            "actionable": replacement is not None})

    for pattern, replacement, category, reason, confidence in _RULES:
        for m in re.finditer(pattern, text, re.IGNORECASE):
            old = m.group(0)
            new = _case_like(old, replacement) if replacement is not None else None
            add(m.start(), m.end(), old, new, category, reason, confidence,
                "error" if confidence == "high" else "warning")

    # Repeated adjacent words, excluding short function words likely to be intentional.
    for m in re.finditer(rf"(?i)\b({_WORD})\s+\1\b", text):
        w = m.group(1)
        if w.casefold() not in {"rất", "xa", "xanh", "đều", "càng", "vẫn"}:
            add(m.start(1), m.end(1), w, "", "Lặp từ", "Hai từ giống nhau đứng liền nhau; có thể là lỗi gõ.", "high", "error")

    # Punctuation and spacing.
    for m in re.finditer(r"(?<=[\wÀ-ỹĐđ])\s+([,.;:!?])", text):
        add(m.start(), m.end(), m.group(0), m.group(1), "Dấu câu", "Không đặt khoảng trắng trước dấu câu.", "high", "error")
    for m in re.finditer(r"([,;:!?])(?=[^\s\d])", text):
        if text[max(0, m.start()-12):m.start()].lower().find("http") >= 0: continue
        add(m.end(), m.end(), "", " ", "Dấu câu", "Thông thường cần một khoảng trắng sau dấu câu.", "high", "error")
    for m in re.finditer(r" {2,}", text):
        add(m.start(), m.end(), m.group(0), " ", "Khoảng trắng", "Có nhiều khoảng trắng liên tiếp.", "high", "warning")

    # Editorial warnings: not automatic corrections; require reading context.
    if level in {"edit", "restructure"}:
        for m in re.finditer(r"[^.!?…\n]{220,}", text):
            add(m.start(), m.end(), m.group(0)[:100] + "…", None, "Câu dài", "Câu có độ dài lớn; cân nhắc tách câu nếu chứa nhiều ý. Không tự động viết lại.", "medium", "info")
        for m in re.finditer(r"\b(?:rất|vô cùng|hết sức)\s+(?:quan trọng|cần thiết|ý nghĩa)\b", text, re.IGNORECASE):
            add(m.start(), m.end(), m.group(0), None, "Sắc thái diễn đạt", "Kiểm tra xem tính từ/cường điệu có cần thiết và có căn cứ trong văn phong báo chí không.", "low", "info")
        for m in re.finditer(r"\b(?:đã|sẽ|đang)\s+(?:tiếp tục\s+)?(?:triển khai|thực hiện|tổ chức)\b", text, re.IGNORECASE):
            add(m.start(), m.end(), m.group(0), None, "Cần làm rõ thông tin", "Động từ này chưa cho biết kết quả cụ thể; cân nhắc bổ sung kết quả nếu tư liệu nguồn có căn cứ.", "low", "info")

    findings.sort(key=lambda x: (x["start"], x["end"]))
    for i, item in enumerate(findings, 1): item["id"] = f"f{i}"
    counts = {k: sum(1 for f in findings if f["severity"] == k) for k in ("error", "warning", "info")}
    return {"findings": findings, "suggestions": findings, "count": len(findings), "counts": counts,
        "engine": "VietVoice Newsroom Proofreader · deterministic rules v1.0",
        "scope_note": "Đây là lượt rà soát theo quy tắc có giải thích, không phải từ điển tiếng Việt đầy đủ hay AI hiểu toàn diện ngữ cảnh. Không phát hiện lỗi không đồng nghĩa văn bản đã đúng. Tên riêng, chức danh, địa danh, số liệu, trích dẫn và sự thật phải được đối chiếu nguồn.",
        "level": level}
