# VietVoice 3.0 Alpha 2 – Shared Core build

**Định vị:** Nền tảng hỗ trợ biên tập viên báo chí – công nghệ số.

Bản build này tiếp tục Alpha 2, giữ luồng Media & Document Studio → tạo bản đọc đề xuất → biên tập viên duyệt → VietVoice Studio tạo MP3. Điểm kỹ thuật mới là tách các năng lực dùng chung khỏi giao diện và luồng nghiệp vụ, tạo nền để các công cụ khác gọi lại cùng một dịch vụ.

## 1. Cấu trúc mã nguồn

```text
app.py                         # API và điều phối workflow
core/
  document_service.py          # Trích xuất TXT/DOCX/PDF có lớp văn bản
  reading_normalizer.py        # Chuẩn hóa bản đọc TTS
  text_processing.py           # Làm sạch, sửa lỗi tách chữ, chia đoạn, tên tệp
static/index.html              # Giao diện Alpha 2
 tests/
  test_shared_core.py           # Kiểm thử các dịch vụ lõi
```

## 2. Nguyên tắc kiến trúc

- Một năng lực dùng chung được triển khai tại một đầu mối trong `core/`.
- Công cụ nghiệp vụ gọi dịch vụ lõi qua API hoặc lớp dịch vụ; không sao chép lại thuật toán.
- Dữ liệu nguồn và bản đọc TTS tách biệt; chuẩn hóa không ghi đè bản gốc.
- Dịch vụ lõi không phụ thuộc giao diện, để có thể tái sử dụng trong AI Editorial Assistant, Data Journalism Assistant và các công cụ khác khi triển khai.
- `GET /api/capabilities` công bố danh mục năng lực và trạng thái triển khai hiện tại.

## 3. API hiện có

- `GET /health` – trạng thái ứng dụng.
- `GET /api/capabilities` – danh mục năng lực dùng chung và công cụ nghiệp vụ.
- `POST /api/extract` – trích xuất TXT/DOCX/PDF có lớp văn bản.
- `POST /api/repair` – khôi phục một số lỗi tách chữ khi trích xuất PDF.
- `POST /api/normalize-reading` – tạo bản đọc đề xuất và cảnh báo chữ viết tắt chưa nhận diện.
- `POST /api/tts` – tổng hợp MP3 bằng Edge TTS.

## 4. Chạy cục bộ

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app:app --reload
```

Mở `http://127.0.0.1:8000`.

## 5. Kiểm thử

```bash
python -m compileall -q app.py core tests
python -m pytest -q
```

## 6. Phạm vi chưa triển khai

Các mục sau vẫn là định hướng trong Đề án 1.1, chưa được coi là đã có trong bản build này: AI Editorial Assistant đầy đủ; kiểm tra chính tả/ngữ pháp theo ngữ cảnh; OCR ảnh/PDF scan; STT trực tiếp và STT tệp; Data Journalism Assistant; đăng nhập, phân quyền nhóm, nhật ký kiểm toán và thư viện MP3 cloud.

## 7. Bảo mật và giới hạn

- Giới hạn tệp đầu vào hiện tại: 3 MB/tệp; giới hạn văn bản: 120.000 ký tự.
- Kiểm tra chữ ký PDF/DOCX và cấu trúc DOCX; giới hạn kích thước giải nén DOCX.
- Alpha 2 vẫn sử dụng Edge TTS trực tuyến; nội dung gửi tới dịch vụ Microsoft. **Không đưa tài liệu mật, tài liệu nghiệp vụ hoặc thông tin thuộc phạm vi hạn chế lên hệ thống/dịch vụ trực tuyến.**
- Chưa có xác thực người dùng và giới hạn tần suất bền vững; chỉ dùng thử cá nhân, không triển khai cho nhóm/tòa soạn hoặc dữ liệu nhạy cảm.
- PDF scan/ảnh chưa được OCR; chỉ trích xuất PDF có lớp văn bản.
- Quy tắc chuẩn hóa là gợi ý; biên tập viên phải rà soát và duyệt bản đọc trước khi tạo âm thanh.

## 8. Phiên bản

`3.0.0-alpha.2-core` – Tách lớp dịch vụ lõi dùng chung, giữ các API và luồng Alpha 2 hiện có.
