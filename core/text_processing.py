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


_SENTENCE_ABBREVIATIONS = {
    "tp.", "ts.", "ths.", "pgs.", "gs.", "th.s.", "đ/c.", "qđ.",
    "đ.", "t.", "v.v.", "etc.", "stt.", "số.", "tr.", "t/p.",
}
_HEADING_RE = re.compile(r"^(?:第|[IVXLC]+[.)]|\d+(?:\.\d+)*[.)]?\s+|[A-ZĐÀ-Ỹ][A-ZĐÀ-Ỹ0-9\s,:;()/-]{3,}$)")
_LIST_RE = re.compile(r"^(?:[-•●▪◦‣]|\(?\d+[.)]|[a-zđ][.)])\s+")

def _join_pdf_lines(lines: list[str]) -> list[str]:
    """Rebuild paragraphs from PDF layout lines without flattening sentence boundaries."""
    paragraphs: list[str] = []
    current = ""
    previous_indent: int | None = None
    current_is_block_title = False

    def flush() -> None:
        nonlocal current, previous_indent, current_is_block_title
        if current.strip():
            paragraphs.append(current.strip())
        current = ""
        previous_indent = None
        current_is_block_title = False

    for raw in lines:
        line = re.sub(r"\s+", " ", raw).strip()
        if not line:
            flush()
            continue
        indent = len(raw) - len(raw.lstrip(" "))
        is_heading = bool(_HEADING_RE.match(line))
        is_list = bool(_LIST_RE.match(line))
        if not current:
            current = line
            previous_indent = indent
            current_is_block_title = is_heading or is_list
            continue
        if current_is_block_title:
            flush()
            current = line
            previous_indent = indent
            current_is_block_title = is_heading or is_list
            continue
        prev = current.rstrip()
        # A clear new block: heading/list, strong indentation shift, or previous
        # line already ended a sentence. Otherwise this is likely a wrapped line.
        if is_heading or is_list or (previous_indent is not None and indent > previous_indent + 2) or re.search(r"[.!?…][\"'”’)]?$", prev):
            flush()
            current = line
            current_is_block_title = is_heading or is_list
        else:
            # Repair words split at a line-end hyphen only when it looks lexical.
            if prev.endswith("-") and re.match(r"^[a-zà-ỹđ]", line):
                current = prev[:-1] + line
            else:
                current = prev + " " + line
        previous_indent = indent
    flush()
    return paragraphs

def _split_pdf_sentences(paragraph: str) -> str:
    """Put sentence boundaries on separate lines while protecting common abbreviations."""
    text = re.sub(r"\s+", " ", paragraph).strip()
    if not text:
        return ""
    protected = text
    tokens = {}
    for i, abbr in enumerate(sorted(_SENTENCE_ABBREVIATIONS, key=len, reverse=True)):
        pattern = re.compile(re.escape(abbr), re.IGNORECASE)
        key = f"\u0001ABBR{i}\u0001"
        def keep_case(match, key=key):
            tokens[key] = match.group(0)
            return key
        protected = pattern.sub(keep_case, protected)
    # Protect numbered list prefixes (e.g. "1. Nhiệm vụ") from sentence splitting.
    protected = re.sub(r"(?m)(^|\s)(\d+)\.\s+(?=[A-ZÀ-ỸĐ])", lambda m: m.group(1) + m.group(2) + "\u0001DOT\u0001 ", protected)
    # Sentence punctuation followed by a capital/digit/opening quote is a likely boundary.
    protected = re.sub(r"([.!?…]+[\"'”’)]?)(\s+)(?=(?:[\"'“‘(\[]*[A-ZÀ-ỸĐ0-9]|\u0001ABBR))", r"\1\n", protected)
    protected = protected.replace("\u0001DOT\u0001", ".")
    for key, value in tokens.items():
        protected = protected.replace(key, value)
    return protected

def format_pdf_layout_text(text: str) -> str:
    """Restore readable paragraphs and sentence breaks from layout-preserving PDF text."""
    text = text.replace("\r\n", "\n").replace("\r", "\n").replace("\u00a0", " ")
    pages = re.split(r"\n\s*\n\s*\n+", text)
    output: list[str] = []
    for page in pages:
        page = page.strip("\n")
        if not page.strip():
            continue
        paragraphs = _join_pdf_lines(page.split("\n"))
        for para in paragraphs:
            repaired = repair_split_syllables(para)
            formatted = _split_pdf_sentences(repaired)
            if formatted:
                output.append(formatted)
    return clean_text("\n\n".join(output))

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
