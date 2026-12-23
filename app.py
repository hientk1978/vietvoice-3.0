import io
import re
import os
import unicodedata
import zipfile
from pathlib import Path

import edge_tts
from fastapi import FastAPI, HTTPException, UploadFile, File, Request
from fastapi.responses import HTMLResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

BASE = Path(__file__).resolve().parent
APP_VERSION = "3.0.0-alpha.1"
MAX_CHARS = 120_000
MAX_DOCUMENT_BYTES = 3 * 1024 * 1024
VOICES = {"vi-VN-NamMinhNeural", "vi-VN-HoaiMyNeural"}

# API docs are disabled in the public surface. Authentication and persistent
# rate limiting are required before any public/team deployment.
app = FastAPI(
    title="VietVoice 3.0",
    version=APP_VERSION,
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
)
app.mount("/static", StaticFiles(directory=str(BASE / "static")), name="static")


@app.middleware("http")
async def security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "camera=(), geolocation=(), payment=()"
    response.headers["Cache-Control"] = "no-store"
    return response


class RepairRequest(BaseModel):
    text: str = Field(min_length=1, max_length=MAX_CHARS)


class TTSRequest(BaseModel):
    text: str = Field(min_length=1, max_length=MAX_CHARS)
    voice: str = "vi-VN-NamMinhNeural"
    rate: int = Field(default=0, ge=-50, le=50)
    pitch: int = Field(default=0, ge=-50, le=50)
    volume: int = Field(default=0, ge=-50, le=50)
    filename: str = Field(default="vietvoice", max_length=100)


def clean_text(text: str) -> str:
    text = text.replace("\ufeff", "").replace("\u00a0", " ")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n[ \t]+", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


_VI_SYLLABLES = set("""
    lực lượng chức năng xác định khoảng giờ ngày tại cơ quan kiểm tra người điều khiển
    biển kiểm mắc giấy đội mũ bảo chứng điều khiển khiển mức người tỉnh thôn nậm hội
    phương tiện hành vi vi phạm giao thông nguy hiểm bản thân những tham gia khác
    thừa nhận mắc lỗi không giấy phép lái xe đội mũ bảo hiểm gương chiếu hậu bên trái
    chứng nhận bắt buộc trách nhiệm dân sự còn hiệu lực với các trên dự kiến xử phạt
    triệu đồng đối chủ giao cho đủ điều kiện mức phạt tỉnh thành phố xã huyện thôn
    quốc lộ đoạn qua đèo lưu thông biển kiểm soát công an nhân dân thông tin tuyên truyền
    báo chí chính trị xã hội kinh tế văn hóa hoạt động nhiệm vụ công tác bảo đảm an ninh
    trật tự phục vụ nhân dân thực hiện triển khai kết quả quyết định thông báo trường hợp
    phương án kiểm soát xử lý phát hiện làm việc xác minh thời điểm khoảng trước sau
    trong ngoài tháng năm phút địa bàn địa phương lào cai gia hội nậm lành khau phạ
    bằng cấp giấy tờ đăng ký đăng kiểm bảo hiểm hành chính hình sự pháp luật quy định
    kết luận nguyên nhân liên quan đồng thời ngoài ra tiến hành kiểm tra xử lý
""".split())


def repair_split_syllables(text: str) -> str:
    parts = re.split(r"(\s+)", text)
    for _ in range(3):
        changed = False
        i = 0
        while i + 2 < len(parts):
            left, gap, right = parts[i], parts[i + 1], parts[i + 2]
            if gap and gap.isspace():
                lm = re.match(r"^([A-Za-zÀ-ỹĐđ]+)(.*)$", left)
                rm = re.match(r"^(.*?)([A-Za-zÀ-ỹĐđ]+)([.,;:!?)]*)$", right)
                if lm and rm:
                    left_word, left_tail = lm.group(1), lm.group(2)
                    right_word, right_punct = rm.group(2), rm.group(3)
                    candidate = (left_word + right_word).lower()
                    if not left_tail and left_word.lower() not in _VI_SYLLABLES and candidate in _VI_SYLLABLES:
                        merged = left_word + right_word + right_punct
                        parts[i:i + 3] = [merged]
                        changed = True
                        continue
            i += 2
        if not changed:
            break
    text = "".join(parts)
    return re.sub(r"(?<=[A-Za-z])\s+(?=\.)", "", text)


def normalize_pdf_text(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"(?<!\n)\n(?!\n)", " ", text)
    return clean_text(repair_split_syllables(clean_text(text)))


def split_text(text: str, limit: int = 2400):
    text = clean_text(text)
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    chunks, current = [], ""
    for paragraph in paragraphs:
        units = re.split(r"(?<=[.!?…])\s+", paragraph)
        for unit in units:
            unit = unit.strip()
            while len(unit) > limit:
                cut = max(unit.rfind(" ", 0, limit), unit.rfind(",", 0, limit), unit.rfind(";", 0, limit))
                if cut < limit // 2:
                    cut = limit
                part, unit = unit[:cut].strip(), unit[cut:].strip()
                if current:
                    chunks.append(current)
                    current = ""
                if part:
                    chunks.append(part)
            candidate = (current + (" " if current else "") + unit).strip()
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


async def read_limited(upload: UploadFile, limit: int) -> bytes:
    chunks, total = [], 0
    while True:
        chunk = await upload.read(min(64 * 1024, limit + 1 - total))
        if not chunk:
            break
        total += len(chunk)
        if total > limit:
            raise HTTPException(413, f"Tệp vượt quá giới hạn {limit // (1024 * 1024)} MB.")
        chunks.append(chunk)
    return b"".join(chunks)


def validate_and_extract_text(filename: str, data: bytes) -> str:
    suffix = Path(filename or "").suffix.lower()
    if suffix == ".txt":
        if b"\x00" in data:
            raise HTTPException(415, "Tệp TXT có dấu hiệu không phải văn bản thuần.")
        try:
            return data.decode("utf-8-sig")
        except UnicodeDecodeError as exc:
            raise HTTPException(415, "Tệp TXT phải sử dụng mã hóa UTF-8.") from exc

    if suffix == ".pdf":
        if not data.startswith(b"%PDF-"):
            raise HTTPException(415, "Phần mở rộng PDF không khớp chữ ký định dạng thực tế.")
        try:
            from pypdf import PdfReader
            reader = PdfReader(io.BytesIO(data), strict=True)
            if reader.is_encrypted:
                raise HTTPException(415, "PDF được mã hóa/chặn trích xuất; vui lòng dùng bản được phép xử lý.")
            return normalize_pdf_text("\n\n".join(page.extract_text() or "" for page in reader.pages))
        except HTTPException:
            raise
        except Exception as exc:
            raise HTTPException(422, "Không đọc được PDF. PDF scan/ảnh cần OCR trước khi tải lên.") from exc

    if suffix == ".docx":
        if not data.startswith(b"PK\x03\x04"):
            raise HTTPException(415, "Phần mở rộng DOCX không khớp chữ ký ZIP/OOXML thực tế.")
        try:
            with zipfile.ZipFile(io.BytesIO(data)) as archive:
                names = set(archive.namelist())
                if "[Content_Types].xml" not in names or "word/document.xml" not in names:
                    raise HTTPException(415, "Tệp ZIP không có cấu trúc DOCX hợp lệ.")
                total_uncompressed = sum(info.file_size for info in archive.infolist())
                if total_uncompressed > 30 * 1024 * 1024:
                    raise HTTPException(413, "DOCX có kích thước giải nén bất thường; đã từ chối để bảo vệ hệ thống.")
                if any(info.file_size > 10 * 1024 * 1024 for info in archive.infolist()):
                    raise HTTPException(413, "DOCX chứa thành phần quá lớn; đã từ chối xử lý.")
            from docx import Document
            doc = Document(io.BytesIO(data))
            text = "\n\n".join(p.text for p in doc.paragraphs if p.text.strip())
            for table in doc.tables:
                text += "\n" + "\n".join(" | ".join(c.text.strip() for c in row.cells) for row in table.rows)
            return text
        except HTTPException:
            raise
        except zipfile.BadZipFile as exc:
            raise HTTPException(415, "Tệp DOCX bị lỗi hoặc không phải gói OOXML hợp lệ.") from exc
        except Exception as exc:
            raise HTTPException(422, "Không trích xuất được nội dung DOCX.") from exc

    raise HTTPException(415, "Chỉ hỗ trợ TXT, DOCX và PDF ở phiên bản khởi đầu.")


@app.get("/", response_class=HTMLResponse)
async def home():
    return (BASE / "static" / "index.html").read_text(encoding="utf-8")


@app.get("/health")
async def health():
    return {"status": "ok", "app": "VietVoice", "version": APP_VERSION, "stage": "alpha"}


@app.post("/api/extract")
async def extract(file: UploadFile = File(...)):
    data = await read_limited(file, MAX_DOCUMENT_BYTES)
    text = clean_text(validate_and_extract_text(file.filename or "", data))
    if not text:
        raise HTTPException(422, "Không tìm thấy văn bản có thể trích xuất trong tệp.")
    if len(text) > MAX_CHARS:
        raise HTTPException(413, f"Nội dung vượt quá {MAX_CHARS:,} ký tự.")
    return {"filename": Path(file.filename or "document").name, "text": text, "characters": len(text),
            "paragraphs": len([p for p in text.split("\n\n") if p.strip()])}


@app.post("/api/repair")
async def repair(req: RepairRequest):
    repaired = normalize_pdf_text(req.text)
    return {"text": repaired, "characters": len(repaired)}


@app.post("/api/tts")
async def tts(req: TTSRequest):
    text = clean_text(req.text)
    if not text:
        raise HTTPException(400, "Vui lòng nhập nội dung cần đọc.")
    if req.voice not in VOICES:
        raise HTTPException(400, "Giọng đọc không hợp lệ.")
    chunks = split_text(text)
    output = io.BytesIO()
    try:
        for chunk in chunks:
            communicate = edge_tts.Communicate(chunk, req.voice, rate=f"{req.rate:+d}%",
                                                pitch=f"{req.pitch:+d}Hz", volume=f"{req.volume:+d}%")
            async for item in communicate.stream():
                if item["type"] == "audio":
                    output.write(item["data"])
    except Exception as exc:
        raise HTTPException(502, "Không kết nối được dịch vụ giọng đọc trực tuyến. Hãy kiểm tra Internet và thử lại.") from exc
    if not output.getvalue():
        raise HTTPException(502, "Không tạo được tệp âm thanh.")
    output.seek(0)
    filename = safe_filename(req.filename)
    return StreamingResponse(output, media_type="audio/mpeg", headers={
        "Content-Disposition": f'attachment; filename="{filename}"',
        "X-Audio-Chunks": str(len(chunks)),
    })
