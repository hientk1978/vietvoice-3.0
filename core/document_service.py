"""Shared, bounded document extraction service for workflow tools."""
from __future__ import annotations
import io
import zipfile
from pathlib import Path

class DocumentProcessingError(Exception):
    def __init__(self, status_code: int, message: str):
        super().__init__(message)
        self.status_code = status_code
        self.message = message

def extract_document_text(filename: str, data: bytes) -> str:
    suffix = Path(filename or "").suffix.lower()
    if suffix == ".txt":
        if b"\x00" in data:
            raise DocumentProcessingError(415, "Tệp TXT có dấu hiệu không phải văn bản thuần.")
        try:
            return data.decode("utf-8-sig")
        except UnicodeDecodeError as exc:
            raise DocumentProcessingError(415, "Tệp TXT phải sử dụng mã hóa UTF-8.") from exc
    if suffix == ".pdf":
        if not data.startswith(b"%PDF-"):
            raise DocumentProcessingError(415, "Phần mở rộng PDF không khớp chữ ký định dạng thực tế.")
        try:
            from pypdf import PdfReader
            from .text_processing import format_pdf_layout_text, normalize_pdf_text
            reader = PdfReader(io.BytesIO(data), strict=False)
            if reader.is_encrypted:
                raise DocumentProcessingError(415, "PDF được mã hóa hoặc chặn trích xuất.")
            pages = []
            for page in reader.pages:
                try:
                    page_text = page.extract_text(extraction_mode="layout") or ""
                except TypeError:  # compatibility with older pypdf APIs
                    page_text = page.extract_text() or ""
                pages.append(page_text)
            raw_text = "\n\n\n".join(pages)
            # Layout mode retains line geometry; rebuild paragraphs/sentences before
            # the generic cleanup. Fall back to ordinary extraction if layout is empty.
            formatted = format_pdf_layout_text(raw_text)
            if not formatted.strip():
                formatted = normalize_pdf_text("\n\n".join(page.extract_text() or "" for page in reader.pages))
            return formatted
        except DocumentProcessingError:
            raise
        except Exception as exc:
            raise DocumentProcessingError(422, "Không đọc được PDF. PDF scan/ảnh cần OCR trước khi tải lên.") from exc
    if suffix == ".docx":
        if not data.startswith(b"PK\x03\x04"):
            raise DocumentProcessingError(415, "Phần mở rộng DOCX không khớp chữ ký ZIP/OOXML thực tế.")
        try:
            with zipfile.ZipFile(io.BytesIO(data)) as archive:
                names = set(archive.namelist())
                if "[Content_Types].xml" not in names or "word/document.xml" not in names:
                    raise DocumentProcessingError(415, "Tệp ZIP không có cấu trúc DOCX hợp lệ.")
                infos = archive.infolist()
                if sum(item.file_size for item in infos) > 30 * 1024 * 1024 or any(item.file_size > 10 * 1024 * 1024 for item in infos):
                    raise DocumentProcessingError(413, "DOCX có kích thước giải nén bất thường; đã từ chối xử lý.")
            from docx import Document
            doc = Document(io.BytesIO(data))
            text = "\n\n".join(p.text for p in doc.paragraphs if p.text.strip())
            for table in doc.tables:
                text += "\n" + "\n".join(" | ".join(cell.text.strip() for cell in row.cells) for row in table.rows)
            return text
        except DocumentProcessingError:
            raise
        except zipfile.BadZipFile as exc:
            raise DocumentProcessingError(415, "Tệp DOCX bị lỗi hoặc không phải gói OOXML hợp lệ.") from exc
        except Exception as exc:
            raise DocumentProcessingError(422, "Không trích xuất được nội dung DOCX.") from exc
    raise DocumentProcessingError(415, "Chỉ hỗ trợ TXT, DOCX và PDF có lớp văn bản ở phiên bản này.")
