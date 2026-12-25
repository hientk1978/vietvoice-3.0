# VietVoice 3.0 – Alpha 3.7 · Editorial Manual + TTS Standardization

**Định vị:** Nền tảng hỗ trợ biên tập viên báo chí – công nghệ số.

## Mục tiêu của bản 3.7

Bản này điều chỉnh phạm vi sản phẩm theo năng lực đã được kiểm chứng và quy trình người dùng đã chấp nhận:

**Biên tập viên tự biên tập, kiểm tra và chuẩn hóa nội dung → đưa bản text đã sẵn sàng vào VietVoice Studio → duyệt bản đọc → tạo MP3 bằng Nam Minh hoặc Hoài My.**

Không quảng bá bộ quy tắc dò lỗi hiện tại như một công cụ biên tập AI hoàn chỉnh. Các nút soát lỗi/AI chưa đạt yêu cầu được rút khỏi luồng làm việc chính để tránh gây hiểu nhầm.

## Chức năng hiện có

### 1. Media & Document Studio – tiếp nhận và bàn giao tư liệu
- Nhập văn bản trực tiếp bằng vùng soạn thảo lớn hoặc tải PDF có lớp văn bản, DOCX, TXT.
- Kiểm tra loại tệp, chữ ký/cấu trúc cơ bản và giới hạn 3 MB.
- Trích xuất văn bản; PDF scan/ảnh chưa có OCR.
- Giữ riêng bản trích xuất gốc và bản làm việc.
- Khôi phục một số lỗi tách chữ/ngắt dòng thường gặp; kết quả phải đối chiếu nguồn.
- Biên tập viên trực tiếp chỉnh sửa nội dung trong bàn biên tập; có thống kê, chế độ tập trung và tải bản nháp TXT.
- Kiểm tra kỹ thuật cơ bản, xác nhận của biên tập viên và khóa chuyển giao theo hash bản đã duyệt.
- Chỉ chuyển bản đã phê duyệt sang VietVoice Studio.

### 2. VietVoice Studio – chức năng sản xuất chính
- Nhập/dán văn bản đã biên tập; tải TXT, DOCX, PDF có lớp văn bản.
- Giữ văn bản nguồn riêng với bản đọc.
- Có hai cách chuẩn bị bản đọc:
  1. Dùng nguyên văn bản đã biên tập làm bản đọc, không tự mở rộng/đổi nội dung.
  2. Chạy chuẩn hóa cách đọc tùy chọn cho một số chữ viết tắt, số liệu, đơn vị đã nhận diện; các trường hợp chưa rõ được cảnh báo để biên tập viên quyết định.
- Cho phép chỉnh sửa bản đọc, duyệt trong phiên; mọi thay đổi sau duyệt tự hủy trạng thái duyệt.
- Hai giọng đọc: **Nam Minh** và **Hoài My**.
- Điều chỉnh tốc độ, cao độ, âm lượng; preset Bản tin/Thuyết minh.
- Tạo MP3, nghe thử, dừng phát, tải MP3.
- Lịch sử cục bộ lưu metadata trong trình duyệt; không lưu tệp MP3 trên cloud.

### 3. Các phân hệ khác
- Sổ tay phóng viên: ghi chú văn bản trong phiên trình duyệt; không lưu bền vững.
- AI Newsroom: bản xem trước, dữ liệu đề tài chỉ trong phiên; chưa có cộng tác, phân công hay kho tư liệu.
- Trợ lý biên tập AI: giao diện tham khảo; chưa tích hợp mô hình biên tập đạt yêu cầu. Không dùng như một công cụ biên tập đang hoạt động.
- Data Journalism: đọc CSV và thống kê sơ bộ cục bộ; chưa có phân tích Excel/PDF nâng cao, trực quan hóa hay phát hiện xu hướng.
- Quản trị: trang mô tả định hướng; chưa có đăng nhập, Owner/Admin/Member, phân quyền thật hoặc audit log.

## Quy trình khuyến nghị hiện tại

1. Biên tập viên xử lý nội dung ở quy trình nghiệp vụ phù hợp, ngoài VietVoice nếu cần.
2. Chỉ đưa văn bản đã được phép xử lý vào Media & Document Studio hoặc dán trực tiếp vào VietVoice Studio.
3. Nếu dùng Media & Document Studio: trích xuất → đối chiếu → biên tập thủ công → xác nhận → chuyển giao.
4. Trong VietVoice Studio: dán/tải văn bản → chọn dùng nguyên văn hoặc chuẩn hóa cách đọc → đọc duyệt → chọn giọng và thiết lập → tạo MP3 → nghe và tải về.

## Bảo mật và giới hạn

- Không tải tài liệu mật, nghiệp vụ hoặc thông tin thuộc phạm vi hạn chế lên nền tảng hoặc dịch vụ bên ngoài.
- **Edge TTS là dịch vụ trực tuyến:** nội dung gửi tổng hợp giọng đọc được truyền tới dịch vụ Microsoft. Chỉ sử dụng nội dung được phép gửi ra ngoài.
- Không có đăng nhập, phân quyền, lưu trữ riêng tư hoặc audit log; chưa phù hợp triển khai nhóm/tòa soạn với dữ liệu nội bộ.
- Trạng thái phê duyệt Media chỉ lưu trong bộ nhớ tiến trình, tối đa 8 giờ và mất khi máy chủ khởi động lại.
- MP3 chỉ được giữ trong phiên trình duyệt; tải về thiết bị để lưu giữ. Cloud MP3 library, cảnh báo 3 ngày/1 ngày và tự xóa sau 30 ngày chưa triển khai.
- OCR, Live STT, File STT, URL/Drive ingestion chưa triển khai.

## Cài đặt

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
uvicorn app:app --host 0.0.0.0 --port 8000
```

Mở `http://127.0.0.1:8000`.

## Render

Dùng Python 3.11.11 và `render.yaml`. Không commit `.env` hoặc khóa API.

## Kiểm thử

Chạy `pytest -q`, `python -m compileall -q app.py core`, và `node --check` trên script đã trích từ `static/index.html`.

Lưu ý: kiểm thử API TTS có thể mock Edge TTS để kiểm tra đường đi dữ liệu; việc đó không chứng minh dịch vụ Microsoft hoạt động thực tế. Cần thử một lần tạo MP3 trực tuyến trên môi trường có mạng trước khi chấp nhận triển khai.
