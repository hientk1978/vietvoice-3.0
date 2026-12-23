# VietVoice 3.0 – Alpha 1

Nền tảng hỗ trợ biên tập viên báo chí – công nghệ số. Đây là bản khung thử nghiệm cá nhân, kế thừa TTS tiếng Việt và xử lý PDF từ VietVoice 2.1 PDF Fix.

## Có trong Alpha 1
- TTS tiếng Việt qua Edge TTS, giữ hai giọng Nam Minh và Hoài My.
- Nhập văn bản, tạo/nghe/tải MP3.
- Trích xuất TXT, DOCX, PDF có văn bản.
- Khôi phục một số lỗi tách âm tiết thường gặp khi trích xuất PDF.
- Giới hạn tải tài liệu 3 MB/tệp; kiểm tra chữ ký PDF, DOCX và mã hóa UTF-8 của TXT.
- Kiểm tra cấu trúc DOCX và giới hạn kích thước giải nén cơ bản.
- Tắt các endpoint tài liệu API tự sinh; thêm một số HTTP security headers.

## Chạy cục bộ
Yêu cầu Python 3.11.

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app:app --reload
```

Mở `http://127.0.0.1:8000`.

## Triển khai thử trên Render
1. Tạo repository GitHub mới, ví dụ `vietvoice-3.0`.
2. Upload toàn bộ nội dung thư mục `vietvoice-web` lên thư mục gốc repository.
3. Tạo Web Service mới trên Render, kết nối repository này.
4. Render nhận cấu hình từ `render.yaml`.

Không kết nối repository này với dịch vụ VietVoice 2.0 đang chạy.

## Cảnh báo dữ liệu và giới hạn Alpha
- TTS dùng Edge TTS trực tuyến: văn bản gửi tới dịch vụ bên ngoài để tổng hợp giọng. Không nhập thông tin mật, tài liệu nghiệp vụ hoặc dữ liệu thuộc phạm vi hạn chế.
- Đây chưa phải bản triển khai cho nhóm/tòa soạn. Chưa có đăng nhập, phân quyền, giới hạn tốc độ bền vững, workspace, audit log hoặc kho MP3 cloud.
- Không mở dịch vụ công khai cho nhiều người dùng trước khi hoàn thành xác thực, rate limiting, kiểm soát chi phí, kiểm thử bảo mật và đánh giá luồng dữ liệu.
- Tệp tải lên chỉ được xử lý trong request; ứng dụng không phải kho lưu trữ tệp gốc.
- Giới hạn hiện tại: TXT/DOCX/PDF tối đa 3 MB mỗi tệp. PDF scan cần OCR; chưa có OCR trong Alpha 1.
- Mẫu giọng và danh sách voice hiện giữ nguyên từ bản 2.1; chưa hỗ trợ tải lên hoặc tạo giọng mới.

## Nguyên tắc phát triển
- Giữ nguyên VietVoice 2.0; 3.0 triển khai ở repository và dịch vụ riêng.
- Bản gốc người dùng tự lưu; không dựa vào browser cache.
- AI hỗ trợ, biên tập viên quyết định cuối cùng.
- Bảo mật, độ chính xác và độ ổn định quan trọng hơn số lượng tính năng.
