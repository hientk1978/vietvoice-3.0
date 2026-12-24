import io, re, os, unicodedata, zipfile
from pathlib import Path
import edge_tts
from fastapi import FastAPI, HTTPException, UploadFile, File, Request
from fastapi.responses import HTMLResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

BASE = Path(__file__).resolve().parent
APP_VERSION = "3.0.0-alpha.2"
MAX_CHARS = 120_000
MAX_DOCUMENT_BYTES = 3 * 1024 * 1024
VOICES = {"vi-VN-NamMinhNeural", "vi-VN-HoaiMyNeural"}
app = FastAPI(title="VietVoice 3.0", version=APP_VERSION, docs_url=None, redoc_url=None, openapi_url=None)
app.mount("/static", StaticFiles(directory=str(BASE / "static")), name="static")

@app.middleware("http")
async def security_headers(request: Request, call_next):
    response = await call_next(request)
    for k, v in {"X-Content-Type-Options":"nosniff", "X-Frame-Options":"DENY", "Referrer-Policy":"strict-origin-when-cross-origin", "Permissions-Policy":"camera=(), geolocation=(), payment=()", "Cache-Control":"no-store"}.items(): response.headers[k] = v
    return response

class TextRequest(BaseModel):
    text: str = Field(min_length=1, max_length=MAX_CHARS)
class TTSRequest(BaseModel):
    text: str = Field(min_length=1, max_length=MAX_CHARS)
    voice: str = "vi-VN-NamMinhNeural"
    rate: int = Field(default=0, ge=-50, le=50)
    pitch: int = Field(default=0, ge=-50, le=50)
    volume: int = Field(default=0, ge=-50, le=50)
    filename: str = Field(default="vietvoice", max_length=100)

# Context-aware conservative dictionary. Ambiguous short forms are intentionally excluded.
ABBREVIATIONS = {
    "GD&ĐT":"Giáo dục và Đào tạo", "KH&CN":"Khoa học và Công nghệ",
    "UBND":"Ủy ban nhân dân", "HĐND":"Hội đồng nhân dân",
    "Bộ GD&ĐT":"Bộ Giáo dục và Đào tạo", "PGS.TS":"Phó Giáo sư, Tiến sĩ",
    "PGS. TS.":"Phó Giáo sư, Tiến sĩ", "GS.TS":"Giáo sư, Tiến sĩ",
    "GS. TS.":"Giáo sư, Tiến sĩ", "TS":"Tiến sĩ", "ThS":"Thạc sĩ",
    "BS":"Bác sĩ", "TP.HCM":"Thành phố Hồ Chí Minh", "TP HCM":"Thành phố Hồ Chí Minh",
    "QĐND":"Quân đội nhân dân", "CAND":"Công an nhân dân", "TTXVN":"Thông tấn xã Việt Nam",
}

def clean_text(text: str) -> str:
    text = text.replace("\ufeff", "").replace("\u00a0", " ")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n[ \t]+", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()

def normalize_reading_text(text: str):
    """Return suggested reading copy and review flags; never mutates the source."""
    result = text
    # Longest-first and token boundaries prevent replacements inside unrelated words.
    for short, full in sorted(ABBREVIATIONS.items(), key=lambda x: len(x[0]), reverse=True):
        pattern = re.compile(r"(?<![\wÀ-ỹĐđ])" + re.escape(short) + r"(?![\wÀ-ỹĐđ])", re.IGNORECASE)
        result = pattern.sub(full, result)
    result = re.sub(r"(?<!\d)(\d{1,2})h(\d{2})(?!\d)", r"\1 giờ \2 phút", result, flags=re.I)
    result = re.sub(r"(?<!\d)(\d+(?:[.,]\d+)?)\s*km\b", r"\1 ki-lô-mét", result, flags=re.I)
    result = re.sub(r"(?<!\d)(\d+(?:[.,]\d+)?)\s*%", r"\1 phần trăm", result)
    result = re.sub(r"(?<!\d)(\d+(?:[.,]\d+)?)\s*°\s*C\b", r"\1 độ C", result, flags=re.I)
    flags = []
    for token in sorted(set(re.findall(r"(?<!\w)(?:[A-ZĐ]{2,}(?:&[A-ZĐ]{2,})?|[A-ZĐ]{2,}\.[A-ZĐ.]{1,})(?!\w)", text))):
        if token not in ABBREVIATIONS and token.upper() not in {k.upper() for k in ABBREVIATIONS}:
            flags.append(token)
    return result, flags

def repair_split_syllables(text: str) -> str:
    syllables = set("lực lượng chức năng xác định khoảng giờ ngày tại cơ quan kiểm tra người điều khiển biển kiểm soát giấy phép lái xe đội mũ bảo hiểm công an nhân dân thông tin tuyên truyền báo chí chính trị xã hội kinh tế văn hóa hoạt động nhiệm vụ công tác bảo đảm an ninh trật tự phục vụ nhân dân thực hiện triển khai kết quả quyết định thông báo trường hợp phương án kiểm soát xử lý phát hiện làm việc xác minh thời điểm khoảng trước sau trong ngoài tháng năm phút địa bàn địa phương thành phố hội đồng ủy ban nhân dân giáo dục đào tạo khoa học công nghệ".split())
    parts = re.split(r"(\s+)", text)
    for _ in range(3):
        changed = False; i = 0
        while i + 2 < len(parts):
            left, gap, right = parts[i:i+3]
            lm = re.match(r"^([A-Za-zÀ-ỹĐđ]+)$", left); rm = re.match(r"^([A-Za-zÀ-ỹĐđ]+)([.,;:!?)]*)$", right)
            if gap and gap.isspace() and lm and rm and (lm.group(1)+rm.group(1)).lower() in syllables:
                parts[i:i+3] = [lm.group(1)+rm.group(1)+rm.group(2)]; changed=True; continue
            i += 2
        if not changed: break
    return re.sub(r"(?<=[A-Za-z])\s+(?=\.)", "", "".join(parts))

def normalize_pdf_text(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"(?<!\n)\n(?!\n)", " ", text)
    return clean_text(repair_split_syllables(clean_text(text)))

def split_text(text: str, limit: int = 2400):
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", clean_text(text)) if p.strip()]
    chunks=[]; current=""
    for paragraph in paragraphs:
        for unit in re.split(r"(?<=[.!?…])\s+", paragraph):
            unit=unit.strip()
            while len(unit)>limit:
                cut=max(unit.rfind(" ",0,limit),unit.rfind(",",0,limit),unit.rfind(";",0,limit)); cut=limit if cut<limit//2 else cut
                if current: chunks.append(current); current=""
                chunks.append(unit[:cut].strip()); unit=unit[cut:].strip()
            candidate=(current+" "+unit).strip() if current else unit
            if len(candidate)>limit:
                if current: chunks.append(current)
                current=unit
            else: current=candidate
        if current: chunks.append(current); current=""
    if current: chunks.append(current)
    return chunks

def safe_filename(name: str) -> str:
    name=Path(name or "vietvoice").stem
    name=unicodedata.normalize("NFKD",name).encode("ascii","ignore").decode("ascii")
    return (re.sub(r"[^A-Za-z0-9_-]+","-",name).strip("-_")[:70] or "vietvoice")+".mp3"

async def read_limited(upload: UploadFile, limit: int):
    chunks=[]; total=0
    while True:
        chunk=await upload.read(min(65536,limit+1-total))
        if not chunk: break
        total+=len(chunk)
        if total>limit: raise HTTPException(413,"Tệp vượt quá giới hạn 3 MB.")
        chunks.append(chunk)
    return b"".join(chunks)

def validate_and_extract_text(filename: str, data: bytes) -> str:
    suffix=Path(filename or "").suffix.lower()
    if suffix==".txt":
        if b"\x00" in data: raise HTTPException(415,"Tệp TXT không hợp lệ.")
        try: return data.decode("utf-8-sig")
        except UnicodeDecodeError as exc: raise HTTPException(415,"Tệp TXT phải dùng UTF-8.") from exc
    if suffix==".pdf":
        if not data.startswith(b"%PDF-"): raise HTTPException(415,"Phần mở rộng PDF không khớp chữ ký tệp.")
        try:
            from pypdf import PdfReader
            reader=PdfReader(io.BytesIO(data),strict=True)
            if reader.is_encrypted: raise HTTPException(415,"PDF được mã hóa hoặc chặn trích xuất.")
            return normalize_pdf_text("\n\n".join(p.extract_text() or "" for p in reader.pages))
        except HTTPException: raise
        except Exception as exc: raise HTTPException(422,"Không đọc được PDF. PDF scan cần OCR; Alpha 2 chưa tích hợp OCR.") from exc
    if suffix==".docx":
        if not data.startswith(b"PK\x03\x04"): raise HTTPException(415,"Phần mở rộng DOCX không khớp chữ ký ZIP/OOXML.")
        try:
            with zipfile.ZipFile(io.BytesIO(data)) as z:
                names=set(z.namelist())
                if "[Content_Types].xml" not in names or "word/document.xml" not in names: raise HTTPException(415,"Cấu trúc DOCX không hợp lệ.")
                infos=z.infolist()
                if sum(x.file_size for x in infos)>30*1024*1024 or any(x.file_size>10*1024*1024 for x in infos): raise HTTPException(413,"DOCX có kích thước giải nén bất thường.")
            from docx import Document
            doc=Document(io.BytesIO(data)); text="\n\n".join(p.text for p in doc.paragraphs if p.text.strip())
            for table in doc.tables: text += "\n"+"\n".join(" | ".join(c.text.strip() for c in row.cells) for row in table.rows)
            return text
        except HTTPException: raise
        except Exception as exc: raise HTTPException(422,"Không trích xuất được DOCX.") from exc
    raise HTTPException(415,"Chỉ hỗ trợ TXT, DOCX và PDF có lớp văn bản.")

@app.get("/",response_class=HTMLResponse)
async def home(): return (BASE/"static"/"index.html").read_text(encoding="utf-8")
@app.get("/health")
async def health(): return {"status":"ok","app":"VietVoice","version":APP_VERSION,"stage":"alpha2"}
@app.post("/api/extract")
async def extract(file: UploadFile=File(...)):
    data=await read_limited(file,MAX_DOCUMENT_BYTES); text=clean_text(validate_and_extract_text(file.filename or "",data))
    if not text: raise HTTPException(422,"Không tìm thấy văn bản có thể trích xuất.")
    if len(text)>MAX_CHARS: raise HTTPException(413,f"Nội dung vượt {MAX_CHARS:,} ký tự.")
    return {"filename":Path(file.filename or "document").name,"text":text,"characters":len(text),"paragraphs":len([p for p in text.split("\n\n") if p.strip()])}
@app.post("/api/repair")
async def repair(req: TextRequest):
    t=normalize_pdf_text(req.text); return {"text":t,"characters":len(t)}
@app.post("/api/normalize-reading")
async def normalize_reading(req: TextRequest):
    reading,flags=normalize_reading_text(req.text)
    return {"original":req.text,"reading_text":reading,"review_flags":flags,"changed":reading!=req.text}
@app.post("/api/tts")
async def tts(req: TTSRequest):
    text=clean_text(req.text)
    if not text: raise HTTPException(400,"Vui lòng nhập nội dung cần đọc.")
    if req.voice not in VOICES: raise HTTPException(400,"Giọng đọc không hợp lệ.")
    output=io.BytesIO(); chunks=split_text(text)
    try:
        for chunk in chunks:
            communicate=edge_tts.Communicate(chunk,req.voice,rate=f"{req.rate:+d}%",pitch=f"{req.pitch:+d}Hz",volume=f"{req.volume:+d}%")
            async for item in communicate.stream():
                if item["type"]=="audio": output.write(item["data"])
    except Exception as exc: raise HTTPException(502,"Không kết nối được dịch vụ giọng đọc trực tuyến. Không gửi nội dung hạn chế lên dịch vụ này.") from exc
    if not output.getvalue(): raise HTTPException(502,"Không tạo được âm thanh.")
    output.seek(0)
    return StreamingResponse(output,media_type="audio/mpeg",headers={"Content-Disposition":f'attachment; filename="{safe_filename(req.filename)}"',"X-Audio-Chunks":str(len(chunks))})
