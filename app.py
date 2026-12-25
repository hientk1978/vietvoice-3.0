from __future__ import annotations
import io
import hashlib
import secrets
import time
from pathlib import Path
from fastapi import FastAPI, HTTPException, UploadFile, File, Request
from fastapi.responses import HTMLResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from urllib.parse import urlparse

from core.document_service import DocumentProcessingError, extract_document_text
from core.reading_normalizer import normalize_reading_text
from core.text_processing import clean_text, normalize_pdf_text, safe_filename, split_text
from core.proofreading import proofread
from core.ai_workflows import ai_config, newsroom_assist, newsroom_product_draft, newsroom_execute_task, editorial_assist, test_gateway_connection, AIWorkflowUnavailable
import asyncio, os

BASE = Path(__file__).resolve().parent
APP_VERSION = "3.0.0-alpha.3.14.0"
MAX_CHARS = 120_000
MAX_DOCUMENT_BYTES = 3 * 1024 * 1024
VOICES = {"vi-VN-NamMinhNeural", "vi-VN-HoaiMyNeural"}
MEDIA_APPROVALS: dict[str, dict] = {}
APPROVAL_TTL_SECONDS = 8 * 60 * 60
AI_REQUESTS: dict[str, list[float]] = {}
AI_RATE_WINDOW_SECONDS = 300
AI_RATE_LIMIT = 8

app = FastAPI(title="VietVoice 3.0", version=APP_VERSION, docs_url=None, redoc_url=None, openapi_url=None)
app.mount("/static", StaticFiles(directory=str(BASE / "static")), name="static")

@app.middleware("http")
async def security_headers(request: Request, call_next):
    response = await call_next(request)
    for key, value in {
        "X-Content-Type-Options": "nosniff", "X-Frame-Options": "DENY",
        "Referrer-Policy": "strict-origin-when-cross-origin",
        "Permissions-Policy": "camera=(), geolocation=(), payment=()", "Cache-Control": "no-store",
    }.items():
        response.headers[key] = value
    return response

class TextRequest(BaseModel):
    text: str = Field(min_length=1, max_length=MAX_CHARS)

class EditorialReviewRequest(BaseModel):
    text: str = Field(min_length=1, max_length=MAX_CHARS)
    level: str = Field(default="review", pattern="^(review|edit|restructure)$")

class MediaAIReviewRequest(BaseModel):
    text: str = Field(min_length=1, max_length=MAX_CHARS)
    level: str = Field(default="review", pattern="^(review|edit|restructure)$")
    data_classification: str = Field(pattern="^(public|internal|restricted)$")

class NewsroomAssistRequest(BaseModel):
    topic: str = Field(min_length=2, max_length=300)
    objective: str = Field(default="", max_length=2000)
    context: str = Field(default="", max_length=MAX_CHARS)
    sources: list[str] = Field(default_factory=list, max_length=10)
    data_classification: str = Field(pattern='^(public|internal|restricted)$')

class NewsroomProductRequest(BaseModel):
    topic: str = Field(min_length=2, max_length=300)
    objective: str = Field(default="", max_length=2000)
    plan: dict = Field(default_factory=dict)
    context: str = Field(default="", max_length=MAX_CHARS)
    sources: list[str] = Field(default_factory=list, max_length=10)
    product_type: str = Field(default="tin phản ánh", max_length=80)
    data_classification: str = Field(pattern='^(public|internal|restricted)$')

class NewsroomTaskExecuteRequest(BaseModel):
    topic: str = Field(min_length=2, max_length=300)
    objective: str = Field(default="", max_length=2000)
    task_title: str = Field(min_length=2, max_length=500)
    deliverable: str = Field(default="", max_length=2000)
    context: str = Field(default="", max_length=MAX_CHARS)
    sources: list[str] = Field(default_factory=list, max_length=10)
    data_classification: str = Field(pattern='^(public|internal|restricted)$')

class EditorialAssistRequest(BaseModel):
    text: str = Field(min_length=1, max_length=MAX_CHARS)
    title: str = Field(default="", max_length=500)
    level: str = Field(default="review", pattern="^(review|edit|restructure)$")
    brief: str = Field(default="", max_length=2000)
    data_classification: str = Field(pattern='^(public|internal|restricted)$')

class MediaApprovalRequest(BaseModel):
    text: str = Field(min_length=1, max_length=MAX_CHARS)
    source_text: str = Field(min_length=1, max_length=MAX_CHARS)
    source_name: str = Field(default="Tư liệu nhập trực tiếp", max_length=240)
    editor_confirmed: bool = False

class MediaVerifyRequest(BaseModel):
    text: str = Field(min_length=1, max_length=MAX_CHARS)
    approval_token: str = Field(min_length=20, max_length=100)

class TTSRequest(BaseModel):
    text: str = Field(min_length=1, max_length=MAX_CHARS)
    voice: str = "vi-VN-NamMinhNeural"
    rate: int = Field(default=0, ge=-50, le=50)
    pitch: int = Field(default=0, ge=-50, le=50)
    volume: int = Field(default=0, ge=-50, le=50)
    filename: str = Field(default="vietvoice", max_length=100)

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

@app.get("/", response_class=HTMLResponse)
async def home():
    return (BASE / "static" / "index.html").read_text(encoding="utf-8")

@app.get("/health")
async def health():
    return {"status": "ok", "app": "VietVoice", "version": APP_VERSION, "stage": "alpha3.14-professional-workspace"}

@app.get("/api/capabilities")
async def capabilities():
    """Machine-readable list of shared core services and current workflow adapters."""
    return {
        "architecture": "shared-core/workflow-adapters",
        "shared_services": [
            {"id": "document_extraction", "module": "core.document_service", "used_by": ["media_document_studio"]},
            {"id": "text_processing", "module": "core.text_processing", "used_by": ["media_document_studio", "vietvoice_studio"]},
            {"id": "proofreading", "module": "core.proofreading", "used_by": ["media_document_studio"]},
            {"id": "reading_normalization", "module": "core.reading_normalizer", "used_by": ["vietvoice_studio"]},
            {"id": "ai_workflow_gateway", "module": "core.ai_workflows", "used_by": ["newsroom", "editorial_assistant"]},
        ],
        "workflow_tools": ["reporter_notebook_local", "data_journalism_local_csv", "platform_status", "newsroom", "newsroom_task_execution", "editorial_assistant", "media_document_studio", "vietvoice_studio"],
        "ai_workflows": {"configured": ai_config()["configured"], "model": ai_config()["model"],
                         "newsroom": "topic_planning_task_execution_infographic_and_sample_product_draft", "editorial": "review_edit_restructure_with_editor_approval"},
        "current_primary_workflow": "editor_prepares_text_then_vietvoice_tts",
        "tts_voices": ["vi-VN-NamMinhNeural", "vi-VN-HoaiMyNeural"],
        "tts_provider": "Edge TTS (online; text is sent to Microsoft service)",
        "media_document_studio": {"quality_gate": True, "editor_approval_required_for_handoff": True,
                                   "approval_scope": "in-memory, single-process preview; cleared on restart"},
        "proofreading": {"local_rule_engine": True, "optional_ai_review": True,
                         "ai_requires_operator_configuration": True,
                         "full_vietnamese_dictionary_spellcheck": False,
                         "recommended_current_process": "manual_editorial_review_then_tts"},
        "not_yet_implemented": ["full_vietnamese_dictionary_spellcheck", "live_stt", "file_stt", "ocr", "xlsx_data_import", "server_side_notebook_storage", "user_authentication_rbac", "immutable_audit_log", "multiuser_collaboration", "persistent_server_side_newsroom_storage", "server_side_data_workspace", "admin_role_enforcement"],
    }

@app.post("/api/extract")
async def extract(file: UploadFile = File(...)):
    data = await read_limited(file, MAX_DOCUMENT_BYTES)
    try:
        text = clean_text(extract_document_text(file.filename or "", data))
    except DocumentProcessingError as exc:
        raise HTTPException(exc.status_code, exc.message) from exc
    if not text:
        raise HTTPException(422, "Không tìm thấy văn bản có thể trích xuất trong tệp.")
    if len(text) > MAX_CHARS:
        raise HTTPException(413, f"Nội dung vượt quá {MAX_CHARS:,} ký tự.")
    paragraphs = [p for p in text.split("\n\n") if p.strip()]
    sentences = [s for p in paragraphs for s in __import__("re").split(r"(?<=[.!?…])\n", p) if s.strip()]
    return {"filename": Path(file.filename or "document").name, "text": text,
            "characters": len(text), "paragraphs": len(paragraphs), "sentences": len(sentences),
            "formatting": "paragraph-and-sentence-reconstruction" if Path(file.filename or "").suffix.lower() == ".pdf" else "document-paragraphs",
            "warnings": ["Định dạng đoạn/câu được phục hồi tự động; cần đối chiếu PDF gốc trước khi sử dụng.",
                         "PDF scan/ảnh cần OCR riêng; bản này chưa tự nhận dạng chữ trong ảnh."] if Path(file.filename or "").suffix.lower() == ".pdf" else []}


@app.post("/api/media/quality-check")
async def media_quality_check(req: TextRequest):
    """Deterministic technical checks only; this is not AI proofreading or fact verification."""
    import re
    text = req.text
    warnings = []
    if "\ufffd" in text:
        warnings.append({"code": "replacement_character", "level": "high", "message": "Có ký tự thay thế �; cần đối chiếu nguồn gốc."})
    if re.search(r"\n{3,}", text):
        warnings.append({"code": "excessive_blank_lines", "level": "medium", "message": "Có nhiều dòng trống liên tiếp; cần kiểm tra cấu trúc đoạn."})
    if re.search(r" {3,}", text):
        warnings.append({"code": "multiple_spaces", "level": "low", "message": "Có khoảng trắng lặp."})
    paragraphs = [x.strip() for x in re.split(r"\n\s*\n", text) if x.strip()]
    seen, duplicates = set(), 0
    for para in paragraphs:
        key = re.sub(r"\s+", " ", para).casefold()
        if key in seen: duplicates += 1
        seen.add(key)
    if duplicates:
        warnings.append({"code": "duplicate_paragraph", "level": "medium", "message": f"Phát hiện {duplicates} đoạn trùng hoàn toàn; cần xác minh."})
    if not re.search(r"[.!?…]$", text.strip()):
        warnings.append({"code": "ending_punctuation", "level": "low", "message": "Văn bản chưa kết thúc bằng dấu câu; có thể là chủ ý."})
    return {"characters": len(text), "paragraphs": len(paragraphs),
            "sentences_estimate": len([x for x in re.split(r"(?<=[.!?…])\s+", text) if x.strip()]),
            "warnings": warnings,
            "scope_note": "Chỉ kiểm tra kỹ thuật theo quy tắc; chưa kiểm tra chính tả/ngữ pháp bằng AI, chưa xác minh tên riêng, chức danh, địa danh, số liệu hoặc sự thật."}

@app.post("/api/media/proofread")
async def media_proofread(req: EditorialReviewRequest):
    """Explainable local Vietnamese newsroom checks; never auto-applies edits."""
    return proofread(req.text, req.level)

@app.get("/api/ai/status")
async def ai_status():
    config = ai_config()
    return {**config, "newsroom_available": config["configured"], "editorial_available": config["configured"],
            "connection_verified": False,
            "privacy": "Gateway fail-closed: dữ liệu công khai theo chính sách định tuyến; dữ liệu nội bộ chỉ tới endpoint nội bộ; dữ liệu hạn chế bị từ chối. Không có fallback tự động giữa nhà cung cấp.",
            "gateway": "VietVoice AI Gateway", "classification_required_in_ui": True}

@app.post("/api/ai/test")
async def ai_test(request: Request):
    enforce_ai_access(request)
    enforce_ai_rate_limit(request)
    try:
        result = await asyncio.to_thread(test_gateway_connection)
        return {**result, "connection_verified": True, "note": "Đã gửi một yêu cầu kiểm tra tổng hợp, không chứa bản thảo người dùng."}
    except AIWorkflowUnavailable as exc:
        raise HTTPException(503, str(exc)) from exc

def enforce_ai_access(request: Request):
    """No per-session key prompt. Reject cross-origin browser posts as a CSRF guard.

    This is not user authentication: the Render app remains publicly reachable.
    IP throttling and the Gateway daily cap are additional abuse controls only.
    """
    origin = request.headers.get("origin")
    if not origin:
        raise HTTPException(403, "Thiếu Origin của yêu cầu. Hãy mở VietVoice từ đúng địa chỉ ứng dụng.")
    parsed = urlparse(origin)
    host = request.headers.get("host", "").split(":", 1)[0].lower()
    origin_host = (parsed.hostname or "").lower()
    if parsed.scheme not in {"https", "http"} or not host or origin_host != host:
        raise HTTPException(403, "Yêu cầu AI chỉ được chấp nhận từ giao diện cùng nguồn VietVoice.")

def enforce_ai_rate_limit(request: Request):
    # Best-effort in-memory guard. Not a substitute for authentication or a shared rate limiter.
    now = time.time()
    key = request.client.host if request.client else "unknown"
    recent = [stamp for stamp in AI_REQUESTS.get(key, []) if now - stamp < AI_RATE_WINDOW_SECONDS]
    if len(recent) >= AI_RATE_LIMIT:
        raise HTTPException(429, "Đã vượt giới hạn tạm thời: tối đa 8 lượt AI trong 5 phút từ một địa chỉ. Hãy thử lại sau.")
    recent.append(now)
    AI_REQUESTS[key] = recent

@app.post("/api/newsroom/assist")
async def newsroom_assist_api(req: NewsroomAssistRequest, request: Request):
    enforce_ai_access(request)
    enforce_ai_rate_limit(request)
    try:
        return await asyncio.to_thread(newsroom_assist, req.topic, req.objective, req.context, req.sources, req.data_classification)
    except AIWorkflowUnavailable as exc:
        raise HTTPException(503, str(exc)) from exc

@app.post("/api/newsroom/execute-task")
async def newsroom_execute_task_api(req: NewsroomTaskExecuteRequest, request: Request):
    enforce_ai_access(request)
    enforce_ai_rate_limit(request)
    try:
        return await asyncio.to_thread(newsroom_execute_task, req.topic, req.objective, req.task_title, req.deliverable, req.context, req.sources, req.data_classification)
    except AIWorkflowUnavailable as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc

@app.post("/api/newsroom/product")
async def newsroom_product_api(req: NewsroomProductRequest, request: Request):
    enforce_ai_access(request)
    enforce_ai_rate_limit(request)
    if not req.plan:
        raise HTTPException(422, "Cần có kế hoạch đề tài trước khi tạo sản phẩm mẫu.")
    try:
        return await asyncio.to_thread(newsroom_product_draft, req.topic, req.objective, req.plan, req.context, req.sources, req.product_type, req.data_classification)
    except AIWorkflowUnavailable as exc:
        raise HTTPException(503, str(exc)) from exc

@app.post("/api/editorial/assist")
async def editorial_assist_api(req: EditorialAssistRequest, request: Request):
    enforce_ai_access(request)
    enforce_ai_rate_limit(request)
    try:
        return await asyncio.to_thread(editorial_assist, req.text, req.title, req.level, req.brief, req.data_classification)
    except AIWorkflowUnavailable as exc:
        raise HTTPException(503, str(exc)) from exc

@app.get("/api/media/editorial-capabilities")
async def editorial_capabilities():
    config = ai_config()
    return {"local_engine": True, "ai_engine": config["configured"],
            "ai_model": config["model"], "gateway": "VietVoice AI Gateway",
            "privacy_note": "AI gọi qua Gateway phía máy chủ; không yêu cầu mã phiên ở trình duyệt; dữ liệu hạn chế bị từ chối."}

@app.post("/api/media/editorial-review")
async def media_editorial_review(req: MediaAIReviewRequest, request: Request):
    """Legacy route now uses the same protected AI Gateway as Editorial Assistant."""
    enforce_ai_access(request)
    enforce_ai_rate_limit(request)
    try:
        return await asyncio.to_thread(editorial_assist, req.text, "", req.level, "", req.data_classification)
    except AIWorkflowUnavailable as exc:
        raise HTTPException(503, str(exc)) from exc

@app.post("/api/media/approve")
async def media_approve(req: MediaApprovalRequest):
    if not req.editor_confirmed:
        raise HTTPException(400, "Biên tập viên phải xác nhận đã đối chiếu và kiểm tra tư liệu.")
    if not req.text.strip() or not req.source_text.strip():
        raise HTTPException(400, "Thiếu văn bản gốc hoặc bản chỉnh lý.")
    token = secrets.token_urlsafe(32)
    digest = hashlib.sha256(req.text.encode("utf-8")).hexdigest()
    now = time.time()
    MEDIA_APPROVALS[token] = {"digest": digest, "source_digest": hashlib.sha256(req.source_text.encode("utf-8")).hexdigest(),
                              "source_name": req.source_name, "approved_at": now, "expires_at": now + APPROVAL_TTL_SECONDS}
    # Opportunistic cleanup of expired approvals.
    for key in list(MEDIA_APPROVALS):
        if MEDIA_APPROVALS[key]["expires_at"] < now:
            MEDIA_APPROVALS.pop(key, None)
    return {"approval_token": token, "approved_at": int(now), "expires_in_seconds": APPROVAL_TTL_SECONDS,
            "source_name": req.source_name, "text_sha256": digest}

@app.post("/api/media/verify-handoff")
async def media_verify_handoff(req: MediaVerifyRequest):
    record = MEDIA_APPROVALS.get(req.approval_token)
    digest = hashlib.sha256(req.text.encode("utf-8")).hexdigest()
    if not record or record["expires_at"] < time.time() or not secrets.compare_digest(record["digest"], digest):
        raise HTTPException(403, "Bản tư liệu chưa được phê duyệt, đã hết hạn hoặc đã thay đổi. Hãy quay lại Media & Document Studio để kiểm tra và duyệt lại.")
    return {"authorized": True, "source_name": record["source_name"], "approved_at": int(record["approved_at"]),
            "expires_in_seconds": max(0, int(record["expires_at"] - time.time()))}

@app.post("/api/repair")
async def repair(req: TextRequest):
    repaired = normalize_pdf_text(req.text)
    return {"text": repaired, "characters": len(repaired)}

@app.post("/api/normalize-reading")
async def normalize_reading(req: TextRequest):
    reading, flags = normalize_reading_text(req.text)
    return {"original": req.text, "reading_text": reading, "review_flags": flags, "changed": reading != req.text}

@app.post("/api/tts")
async def tts(req: TTSRequest):
    text = clean_text(req.text)
    if not text:
        raise HTTPException(400, "Vui lòng nhập nội dung cần đọc.")
    if req.voice not in VOICES:
        raise HTTPException(400, "Giọng đọc không hợp lệ.")
    try:
        import edge_tts
    except ImportError as exc:
        raise HTTPException(503, "Thiếu thư viện tổng hợp giọng đọc trên máy chủ. Hãy cài đặt requirements.txt.") from exc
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
        raise HTTPException(502, "Không kết nối được dịch vụ giọng đọc trực tuyến. Không gửi nội dung hạn chế lên dịch vụ này.") from exc
    if not output.getvalue():
        raise HTTPException(502, "Không tạo được âm thanh.")
    output.seek(0)
    return StreamingResponse(output, media_type="audio/mpeg", headers={
        "Content-Disposition": f'attachment; filename="{safe_filename(req.filename)}"',
        "X-Audio-Chunks": str(len(chunks)),
    })
