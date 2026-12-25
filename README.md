# VietVoice 3.0 – Alpha 3.8 · AI Newsroom & Editorial Assistant

**Định vị:** Nền tảng hỗ trợ biên tập viên báo chí – công nghệ số.

## Mục tiêu Alpha 3.8

Mở rộng hai phân hệ thành công cụ có luồng thao tác thực chất, trong khi giữ nguyên VietVoice Studio và nguyên tắc **AI hỗ trợ – biên tập viên quyết định cuối cùng**.

- **AI Newsroom:** tổ chức đề tài, hồ sơ nguồn, checklist nhiệm vụ và hỗ trợ lập kế hoạch tác nghiệp từ tư liệu do người dùng cung cấp.
- **Trợ lý biên tập AI:** ba mức rà soát/biên tập/tái cấu trúc; tạo bản đề xuất riêng, nhận xét, gợi ý tiêu đề, ghi chú cấu trúc và điểm cần xác minh.
- Hai phân hệ sử dụng chung `core/ai_workflows.py`; không có hai cổng kết nối mô hình độc lập.
- AI không tự tìm nguồn Internet, không xác minh sự thật độc lập, không tự phê duyệt và không ghi đè bản gốc.

## Chức năng Alpha 3.8

### 1. AI Newsroom
- Tạo, mở, cập nhật trạng thái và xóa hồ sơ đề tài.
- Lưu hồ sơ đề tài, nguồn tư liệu do người dùng nhập, đường dẫn, trích yếu và checklist nhiệm vụ trong `localStorage` của trình duyệt.
- Theo dõi số nguồn, nhiệm vụ và trạng thái hoàn thành.
- Gửi tiêu đề, mục tiêu, bối cảnh và tối đa 10 nguồn đã nhập tới mô hình AI đã được quản trị viên cấu hình.
- AI đề xuất góc tiếp cận, pitch, câu hỏi tác nghiệp, kế hoạch công việc, khoảng trống nguồn, checklist xác minh, rủi ro và định dạng sản phẩm.
- Không tự động trích xuất nội dung URL, không theo dõi báo chí/mạng xã hội, không có cộng tác nhiều người hoặc lưu trữ máy chủ.

### 2. Trợ lý biên tập AI
- Ba mức: **Rà soát**, **Biên tập**, **Tái cấu trúc**.
- Nhận bản thảo tối đa 24.000 ký tự/lượt; không cắt ngầm văn bản dài.
- Tạo bản đề xuất hoàn chỉnh ở vùng riêng, giữ bản gốc trong vùng nhập.
- Hiển thị nhận xét biên tập, điểm cần xác minh, gợi ý tiêu đề và cấu trúc.
- Biên tập viên chủ động đưa bản đề xuất vào vùng làm việc; có thể khôi phục bản gốc, sao chép hoặc tải TXT.
- Không tự xuất bản, không tự ghi đè CMS, không tự xác minh tên người/chức danh/địa danh/số liệu/trích dẫn bằng nguồn độc lập.
- Kết quả AI có thể sai, bỏ sót hoặc làm thay đổi sắc thái; phải đối chiếu nguồn và duyệt thủ công.

### 3. Cấu hình AI dùng chung (opt-in)
Mặc định **AI tắt**. Không có endpoint hoặc mô hình nào được gọi nếu chưa bật rõ ràng.

Các biến môi trường máy chủ:

```env
VV_AI_ENABLED=true
VV_AI_BASE_URL=http://127.0.0.1:11434/v1
VV_AI_MODEL=qwen2.5:14b-instruct
VV_AI_API_KEY=
```

- Ví dụ trên phù hợp khi ứng dụng và Ollama chạy trong cùng môi trường/máy. Nếu VietVoice chạy trên Render, `127.0.0.1` là máy/container Render, **không phải máy tính cá nhân của người dùng**. Cần endpoint riêng tư được phép và có thể truy cập từ Render, hoặc chạy VietVoice cùng mạng với mô hình nội bộ.
- Không đặt API key trong HTML, JavaScript, GitHub hoặc biến môi trường công khai. Chỉ cấu hình ở môi trường máy chủ.
- **Không bật AI trên bản Render công khai hiện chưa có đăng nhập/xác thực.** Giới hạn 8 lượt/5 phút/IP là hàng rào best-effort, không thay thế xác thực, phân quyền hoặc rate limiter dùng chung nhiều tiến trình.
- Nếu endpoint AI là dịch vụ bên ngoài, văn bản gửi đi sẽ rời khỏi máy chủ VietVoice. Chỉ gửi nội dung được phép; tuyệt đối không gửi tài liệu mật, nghiệp vụ, nhạy cảm hoặc thuộc phạm vi hạn chế.

### 4. Các phân hệ được giữ nguyên
- Media & Document Studio: tiếp nhận PDF có lớp văn bản/DOCX/TXT/nhập trực tiếp; giữ bản gốc và bản làm việc; biên tập thủ công; kiểm tra kỹ thuật; phê duyệt và chuyển giao có kiểm tra hash.
- VietVoice Studio: dùng nguyên văn hoặc chuẩn hóa cách đọc tùy chọn; duyệt bản đọc; Nam Minh/Hoài My; tốc độ/cao độ/âm lượng; preset Bản tin/Thuyết minh; tạo, nghe và tải MP3.
- Sổ tay: ghi chú văn bản trong phiên.
- Data Journalism: đọc CSV và thống kê cơ bản cục bộ.

## Giới hạn và bảo mật

- Không có đăng nhập, RBAC, phân quyền Owner/Admin/Member, audit log, cộng tác nhóm hoặc kho lưu trữ máy chủ.
- Hồ sơ AI Newsroom lưu ở trình duyệt hiện tại; xóa dữ liệu trình duyệt có thể làm mất hồ sơ. Chưa đồng bộ thiết bị.
- Nội dung gửi tới AI chỉ được giữ trong quá trình xử lý của máy chủ và endpoint mô hình theo chính sách của môi trường đó; Alpha chưa cung cấp cơ chế lưu trữ/kiểm soát retention ở endpoint AI.
- Giới hạn AI 24.000 ký tự/lượt; Newsroom tổng hợp nguồn cũng phải nằm trong giới hạn này.
- Rate limit AI là bộ đếm trong bộ nhớ tiến trình, không phải biện pháp bảo vệ đầy đủ cho dịch vụ công khai.
- Edge TTS là dịch vụ trực tuyến; nội dung gửi tổng hợp giọng đọc được truyền tới dịch vụ Microsoft. Chỉ sử dụng nội dung được phép gửi ra ngoài.
- Trạng thái phê duyệt Media lưu trong bộ nhớ tiến trình tối đa 8 giờ; mất khi máy chủ khởi động lại.
- MP3 chỉ được giữ trong phiên trình duyệt; chưa có Cloud MP3 Library, cảnh báo hạn 3 ngày/1 ngày và tự xóa sau 30 ngày.
- OCR, Live STT, File STT, URL/Drive ingestion, xác minh nguồn độc lập, CMS connector và cộng tác nhiều người chưa triển khai.

## Cài đặt

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
uvicorn app:app --host 0.0.0.0 --port 8000
```

Mở `http://127.0.0.1:8000`.

## Kiểm thử

```bash
pytest -q
python -m compileall -q app.py core
```

Trích script từ `static/index.html` và chạy `node --check` để kiểm tra cú pháp JavaScript. Test AI trong bộ kiểm thử dùng mock; **không chứng minh mô hình thật hoặc endpoint AI thật hoạt động**. Cần thử kết nối với mô hình được phê duyệt trong môi trường phù hợp trước khi nghiệm thu.
