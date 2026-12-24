# VietVoice 3.0 Alpha 2

Bản thử nghiệm kế tiếp của VietVoice 3.0, giữ các năng lực TTS và trích xuất TXT/DOCX/PDF có lớp văn bản của Alpha 1; bổ sung bước chuẩn hóa bản đọc riêng và giao diện Media & Document Studio.

## Điểm mới
- Bản gốc và bản đọc TTS là hai vùng dữ liệu riêng; chuẩn hóa không ghi đè bản gốc.
- API `POST /api/normalize-reading` trả về `reading_text` và danh sách `review_flags`.
- Biên tập viên có thể sửa bản đọc và phải bấm **Duyệt bản đọc** trước khi TTS.
- Quy tắc cơ bản: GD&ĐT, KH&CN, UBND, HĐND, PGS.TS, GS.TS, TS, ThS, CAND, TTXVN, giờ-phút, km, %, độ C.
- Các chữ viết tắt chưa nhận diện được cảnh báo; không tự suy đoán.
- Giữ TTS Edge với hai giọng Nam Minh và Hoài My; giữ endpoint `/api/extract`, `/api/repair`, `/api/tts`.

## Chạy cục bộ
```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app:app --reload
```
Mở `http://127.0.0.1:8000`.

## Kiểm thử nhanh
```bash
python -m compileall -q app.py
python - <<'PY'
from app import normalize_reading_text
source = 'Bộ GD&ĐT phối hợp UBND lúc 7h30, quãng đường 15km, tăng 25%.'
reading, flags = normalize_reading_text(source)
assert source == 'Bộ GD&ĐT phối hợp UBND lúc 7h30, quãng đường 15km, tăng 25%.'
assert 'Bộ Giáo dục và Đào tạo' in reading
assert 'Ủy ban nhân dân' in reading
assert '7 giờ 30 phút' in reading
assert '15 ki-lô-mét' in reading
assert '25 phần trăm' in reading
print(reading, flags)
PY
```

## Giới hạn và bảo mật
- Alpha 2 vẫn dùng Edge TTS trực tuyến; nội dung gửi tới dịch vụ Microsoft. Tuyệt đối không dùng với tài liệu mật, tài liệu nghiệp vụ hoặc thông tin thuộc phạm vi hạn chế.
- Chưa có OCR cho PDF scan/ảnh; chưa có STT, đăng nhập, phân quyền, lưu trữ MP3 cloud, nhật ký kiểm toán hoặc giới hạn tần suất bền vững.
- Đây là bản thử nghiệm cá nhân, chưa sẵn sàng triển khai cho nhóm/phòng toà soạn hoặc dữ liệu nhạy cảm.
- Quy tắc chuẩn hóa là gợi ý; người biên tập phải kiểm tra tên riêng, chức danh, ngữ cảnh và duyệt bản đọc trước khi tạo âm thanh.
