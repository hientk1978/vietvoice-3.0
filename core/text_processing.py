"""Shared text utilities. Keep these independent of any UI or workflow."""
from __future__ import annotations
import re
import unicodedata
from pathlib import Path

_VI_SYLLABLES = set("""
lực lượng chức năng xác định khoảng giờ ngày tại cơ quan kiểm tra người điều khiển
biển kiểm soát giấy phép lái xe đội mũ bảo hiểm công an nhân dân thông tin tuyên truyền
báo chí chính trị xã hội kinh tế văn hóa hoạt động nhiệm vụ công tác bảo đảm an ninh
trật tự phục vụ nhân dân thực hiện triển khai kết quả quyết định thông báo trường hợp
phương án kiểm soát xử lý phát hiện làm việc xác minh thời điểm khoảng trước sau
trong ngoài tháng năm phút địa bàn địa phương thành phố hội đồng ủy ban nhân dân
giáo dục đào tạo khoa học công nghệ
""".split())

def clean_text(text: str) -> str:
    text = str(text).replace("\ufeff", "").replace("\u00a0", " ")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n[ \t]+", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()

def repair_split_syllables(text: str) -> str:
    parts = re.split(r"(\s+)", text)
    for _ in range(3):
        changed = False
        i = 0
        while i + 2 < len(parts):
            left, gap, right = parts[i:i + 3]
            lm = re.match(r"^([A-Za-zÀ-ỹĐđ]+)$", left)
            rm = re.match(r"^([A-Za-zÀ-ỹĐđ]+)([.,;:!?)]*)$", right)
            if gap and gap.isspace() and lm and rm and (lm.group(1) + rm.group(1)).lower() in _VI_SYLLABLES:
                parts[i:i + 3] = [lm.group(1) + rm.group(1) + rm.group(2)]
                changed = True
                continue
            i += 2
        if not changed:
            break
    return re.sub(r"(?<=[A-Za-z])\s+(?=\.)", "", "".join(parts))

def normalize_pdf_text(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"(?<!\n)\n(?!\n)", " ", text)
    return clean_text(repair_split_syllables(clean_text(text)))

def split_text(text: str, limit: int = 2400) -> list[str]:
    if limit < 100:
        raise ValueError("Chunk limit must be at least 100 characters")
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", clean_text(text)) if p.strip()]
    chunks: list[str] = []
    current = ""
    for paragraph in paragraphs:
        for unit in re.split(r"(?<=[.!?…])\s+", paragraph):
            unit = unit.strip()
            while len(unit) > limit:
                cut = max(unit.rfind(" ", 0, limit), unit.rfind(",", 0, limit), unit.rfind(";", 0, limit))
                if cut < limit // 2:
                    cut = limit
                if current:
                    chunks.append(current)
                    current = ""
                chunks.append(unit[:cut].strip())
                unit = unit[cut:].strip()
            candidate = (current + " " + unit).strip() if current else unit
            if len(candidate) > limit:
                if current:
                    chunks.append(current)
                current = unit
            else:
                current = candidate
        if current:
            chunks.append(current)
            current = ""
    if current:
        chunks.append(current)
    return chunks

def safe_filename(name: str) -> str:
    name = Path(name or "vietvoice").stem
    name = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode("ascii")
    name = re.sub(r"[^A-Za-z0-9_-]+", "-", name).strip("-_")
    return (name[:70] or "vietvoice") + ".mp3"
