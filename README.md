# VietVoice 3.0 – Alpha 3.4 · VietVoice Studio Upgrade

**Định vị:** Nền tảng hỗ trợ biên tập viên báo chí – công nghệ số.

Alpha 3.4 giữ nguyên giao diện tổng thể Alpha 3 và nâng cấp riêng VietVoice Studio theo hướng kế thừa đầy đủ trải nghiệm TTS của VietVoice 2.1, đồng thời kết nối bộ chuẩn hóa bản đọc của Shared Core.

## Alpha 3.4 – Media & Document Studio: quy trình 4 giai đoạn

Nguyên tắc bắt buộc: **SẠCH TRƯỚC – CHUYỂN GIAO SAU**. Media & Document Studio là cổng kiểm soát chất lượng đầu vào. Không chuyển bản trích xuất hoặc bản nháp chưa được biên tập viên xác nhận sang VietVoice Studio / Trợ lý biên tập.

Luồng xử lý: tiếp nhận và kiểm tra an toàn → trích xuất/khôi phục → chỉnh lý kỹ thuật → rà soát/đối chiếu → biên tập viên phê duyệt → chuyển giao bản sạch.

- Tách riêng bản trích xuất gốc (read-only) và bản đang chỉnh lý.
- Có ba chế độ: khôi phục kỹ thuật; rà soát bằng kiểm tra quy tắc; chỉnh lý thủ công bởi biên tập viên.
- Kiểm tra kỹ thuật nhận diện một số dấu hiệu như ký tự thay thế, khoảng trắng lặp, dòng trống bất thường, đoạn trùng hoàn toàn và kết thúc thiếu dấu câu. Đây **không phải** AI proofreading, kiểm chứng dữ kiện hoặc xác nhận tính đúng đắn của nội dung.
- Phê duyệt yêu cầu biên tập viên xác nhận đã đọc và đối chiếu nguồn. Bất kỳ thay đổi nào sau phê duyệt đều hủy trạng thái duyệt.
- Chuyển giao được máy chủ kiểm tra bằng token gắn với hash chính xác của bản đã duyệt; bản thay đổi hoặc token hết hạn bị từ chối.
- Trạng thái phê duyệt hiện chỉ lưu trong bộ nhớ tiến trình máy chủ, tối đa 8 giờ và mất khi máy chủ khởi động lại. Chưa có tài khoản/định danh biên tập viên, lưu trữ bền vững hoặc audit log; đây là cơ chế kiểm soát cho bản Alpha cá nhân, không phải quy trình phân quyền sản xuất.

## Chức năng đang chạy được
- Trang tổng quan và điều hướng 6 phân hệ.
- Sổ tay phóng viên: tạo ghi chú trong phiên trình duyệt (không lưu bền vững).
- Media & Document Studio: Clean Gate với bản gốc/bản làm việc riêng, kiểm tra kỹ thuật, xác nhận biên tập viên, token khóa chuyển giao; trích xuất PDF có lớp văn bản bằng chế độ giữ bố cục; phục hồi đoạn và ngắt câu theo dấu câu; giữ tiêu đề/danh sách ở mức heuristic; DOCX, TXT; kiểm tra chữ ký/cấu trúc tệp; sửa một số lỗi tách chữ PDF; giới hạn tài liệu 3 MB. PDF scan/ảnh vẫn cần OCR.
- Shared Core: làm sạch văn bản, trích xuất tài liệu, chuẩn hóa bản đọc.
- VietVoice Studio: nhập trực tiếp hoặc tải TXT/DOCX/PDF (3 MB); làm sạch khoảng trắng; khôi phục lỗi tách chữ PDF; thống kê đoạn/câu; tách riêng bản gốc và bản đọc; chuẩn hóa chữ viết tắt, số liệu và đơn vị; cảnh báo chữ viết tắt chưa nhận diện; biên tập và duyệt bản đọc; chọn Nam Minh/Hoài My; điều chỉnh tốc độ, cao độ, âm lượng; preset Bản tin/Thuyết minh; tạo, nghe, dừng và tải MP3; lịch sử metadata cục bộ trên trình duyệt.
- Data Journalism: đọc CSV và thống kê sơ bộ cục bộ trong trình duyệt.
- Trang AI Newsroom, Trợ lý biên tập và Quản trị: giao diện/luồng thiết kế; các năng lực backend tương ứng chưa tích hợp.

## Lưu ý về trích xuất PDF
- PDF có lớp văn bản: ưu tiên trích xuất giữ bố cục, gom dòng bị xuống dòng do dàn trang, tách câu theo dấu câu và bảo toàn các đoạn/tiêu đề/danh sách ở mức quy tắc.
- Kết quả phục hồi cấu trúc là tự động, có thể nhầm với tài liệu nhiều cột, bảng biểu, biểu mẫu, tiêu đề chân trang hoặc văn bản dùng dấu câu bất thường. Luôn đối chiếu PDF gốc.
- PDF scan/ảnh không có lớp văn bản: chưa có OCR; hệ thống không được coi ảnh là văn bản đã trích xuất.

## Chưa triển khai – không được hiểu là đã hoạt động
- Đăng nhập, Owner/Admin/Member, phân quyền thật, workspace nhiều người, audit log.
- AI Editorial Assistant, soát lỗi chính tả/ngữ pháp bằng mô hình AI, kiểm chứng dữ kiện, CMS editing assistant. Kiểm tra quy tắc trong Media Studio không thay thế các chức năng này.
- OCR ảnh/PDF scan/chữ viết tay; Live STT; File STT; trích xuất URL/Google Drive.
- AI Newsroom cộng tác, phân công và giám sát nguồn.
- Phân tích Excel nâng cao, làm sạch dữ liệu, biểu đồ và phát hiện xu hướng.
- Cloud MP3 library, cảnh báo hạn 3 ngày/1 ngày, tự xóa sau 30 ngày. Lịch sử hiện tại chỉ lưu metadata trên trình duyệt; không lưu MP3 hoặc cung cấp phát lại lịch sử sau khi tải lại trang.
- Lưu trữ cloud tư liệu, đồng bộ và phân quyền truy cập.

## Cài đặt

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app:app --host 0.0.0.0 --port 8000
```

Mở `http://127.0.0.1:8000`.

## Render
`render.yaml` dùng Python 3.11.11, `uvicorn app:app --host 0.0.0.0 --port $PORT` và health check `/health`.

## Bảo mật và dữ liệu
- Không đưa tài liệu nghiệp vụ, thông tin mật/nhạy cảm/thuộc phạm vi hạn chế lên dịch vụ AI/OCR/STT công cộng.
- Edge TTS gửi văn bản đọc tới dịch vụ trực tuyến của Microsoft. Chỉ dùng văn bản được phép gửi ra ngoài.
- File tải trong VietVoice Studio dùng chung API trích xuất tài liệu, giới hạn 3 MB; PDF scan/ảnh chưa được OCR không thể trích xuất.
- Trạng thái duyệt bản đọc chỉ có hiệu lực trong phiên hiện tại; mọi chỉnh sửa bản đọc sẽ hủy duyệt và khóa nút tạo MP3 cho đến khi duyệt lại.
- Sổ tay phiên hiện tại không lưu bền vững; dữ liệu nhập trên trang có thể còn trong bộ nhớ trình duyệt cho đến khi đóng/tải lại trang.
- Alpha 3 chưa có xác thực, rate limit bền vững, phân quyền, kho lưu trữ riêng tư hoặc audit log; chưa phù hợp triển khai cho nhóm/tòa soạn với dữ liệu nội bộ.
- Người dùng cần giữ bản gốc của mọi tư liệu.

## Nguyên tắc sản phẩm
AI hỗ trợ, biên tập viên quyết định cuối cùng. Bản gốc không bị ghi đè. Chỉ bản đọc đã duyệt mới được đưa vào TTS.

## Kiểm thử Alpha 3.4

- 14/14 unit/API tests passed trong môi trường kiểm thử ngoại tuyến.
- Python compile check: passed.
- JavaScript syntax check (Node.js): passed.
- Kiểm thử API approval: từ chối khi chưa xác nhận; cho phép đúng nội dung đã duyệt; từ chối nếu nội dung thay đổi.
- Edge TTS thực tế không được kiểm thử trong phiên build này do môi trường không có kết nối cài đặt gói; không coi đây là xác nhận dịch vụ TTS trực tuyến đang hoạt động.


## Trợ lý rà soát tiếng Việt (Alpha 3.5)

- `/api/media/proofread`: bộ quy tắc cục bộ có giải thích; rà soát một số lỗi chính tả/dùng từ thường gặp, lỗi gõ, từ lặp, dấu câu, khoảng trắng; ở mức biên tập có thêm cảnh báo câu dài và điểm cần xem xét. Trả về vị trí dòng/cột, mức độ, độ tin cậy và đề xuất. Không tự sửa.
- `/api/media/editorial-review`: cổng tích hợp tùy chọn với mô hình tương thích OpenAI Chat Completions. Chỉ hoạt động khi người vận hành cấu hình `VV_AI_BASE_URL`, `VV_AI_MODEL` và tùy chọn `VV_AI_API_KEY`. Hỗ trợ mức rà soát, biên tập và tái cấu trúc; kết quả AI vẫn phải được biên tập viên duyệt.
- `/api/media/editorial-capabilities`: cho biết AI đã được cấu hình hay chưa.
- Không cấu hình AI mặc định. Có thể dùng máy chủ Ollama nội bộ tương thích API. Nếu ứng dụng chạy trên Render, `127.0.0.1` là máy chủ Render chứ không phải máy tính cá nhân; không trỏ tùy tiện tới máy cá nhân hoặc mở Ollama công khai. Chỉ kết nối endpoint có kiểm soát truy cập, được đơn vị cho phép và phù hợp phân loại tài liệu.
- Đây chưa phải từ điển tiếng Việt đầy đủ, chưa bảo đảm phát hiện mọi lỗi ngữ pháp/ngữ nghĩa và không xác minh sự thật, tên riêng, chức danh, địa danh, số liệu hay trích dẫn. AI có thể bỏ sót hoặc đề xuất sai. Biên tập viên chịu trách nhiệm quyết định cuối cùng.
- Không đưa tài liệu mật, nghiệp vụ hoặc thuộc phạm vi hạn chế lên dịch vụ AI/OCR/STT công cộng.

## Alpha 3.6 – Newsroom Editorial Desk

This revision focuses on the actual editorial workspace rather than adding more navigation:

- Replaced the browser `prompt()` used by “Nhập văn bản trực tiếp” with an inline, large text-entry panel (420px minimum height, resizable, 120,000-character limit).
- Added a dedicated newsroom writing desk with a 540px minimum-height editor, readable long-form typography, live character/word/paragraph counts, and a distraction-reduced focus mode.
- Added local `.txt` draft export. The export is generated in the browser; no new cloud persistence was introduced.
- Moved the immutable extracted original into a collapsible comparison panel so the working draft has the full width.
- Kept the original/working-copy separation and approval invalidation behavior.

### Alpha 3.6 verification

- Python compile check: passed.
- Automated test suite: 27 passed.
- JavaScript syntax check (`node --check`): passed.
- API smoke checks: `/health`, `/`, `/api/capabilities` returned 200; `/api/media/proofread` returned structured findings for test typos.
- Headless Chromium interaction test (HTML loaded in browser): manual text entry → load to working draft → live metrics → focus mode → `.txt` download; passed with no JavaScript page errors.

### Honest scope

Alpha 3.6 does not claim a full Vietnamese spellchecker or full AI editing engine. The local proofreading engine remains rule-based; the optional AI review still requires an explicitly configured, approved model endpoint. OCR, STT, durable cloud storage, authentication and multi-user collaboration remain unimplemented. The browser test validates the editor interactions, not a production deployment on Render.
