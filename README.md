# VietVoice 3.0 – Alpha 3.14.0 · AI Newsroom, Editorial Assistant & Infographic

**Định vị:** Nền tảng hỗ trợ biên tập viên báo chí – công nghệ số.

## Mục tiêu Alpha 3.14.0

Mở rộng hai phân hệ thành công cụ có luồng thao tác thực chất, trong khi giữ nguyên VietVoice Studio và nguyên tắc **AI hỗ trợ – biên tập viên quyết định cuối cùng**.

- **AI Newsroom:** tổ chức đề tài, hồ sơ nguồn, checklist nhiệm vụ và hỗ trợ lập kế hoạch tác nghiệp từ tư liệu do người dùng cung cấp.
- **Trợ lý biên tập AI:** ba mức rà soát/biên tập/tái cấu trúc; tạo bản đề xuất riêng, nhận xét, gợi ý tiêu đề, ghi chú cấu trúc và điểm cần xác minh.
- Hai phân hệ sử dụng chung `core/ai_workflows.py`; không có hai cổng kết nối mô hình độc lập.
- AI không tự tìm nguồn Internet, không xác minh sự thật độc lập, không tự phê duyệt và không ghi đè bản gốc.

## Chức năng Alpha 3.14.0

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
Mặc định **AI tắt**. Không nhập API key trong giao diện VietVoice. Quản trị viên cấu hình thông tin nhà cung cấp tại Render Dashboard → Environment; trình duyệt chỉ gọi Gateway của VietVoice. Xem mục **VietVoice AI Gateway** ở cuối tài liệu để dùng đúng bộ biến `VV_AI_CLOUD_*` hoặc `VV_AI_LOCAL_*`.

- Không đặt API key trong HTML, JavaScript, GitHub hoặc tệp `.env` được đưa lên kho mã.
- Bản Render công khai chưa có đăng nhập/RBAC đầy đủ. Không bật AI cho nội dung nội bộ hoặc nhạy cảm trên dịch vụ công khai; tuyệt đối không gửi tài liệu mật, nghiệp vụ hoặc thông tin thuộc phạm vi hạn chế tới dịch vụ AI bên ngoài.

### 4. Các phân hệ được giữ nguyên
- Media & Document Studio: tiếp nhận PDF có lớp văn bản/DOCX/TXT/nhập trực tiếp; giữ bản gốc và bản làm việc; biên tập thủ công; kiểm tra kỹ thuật; phê duyệt và chuyển giao có kiểm tra hash.
- VietVoice Studio: dùng nguyên văn hoặc chuẩn hóa cách đọc tùy chọn; duyệt bản đọc; Nam Minh/Hoài My; tốc độ/cao độ/âm lượng; preset Bản tin/Thuyết minh; tạo, nghe và tải MP3.
- **Sổ tay phóng viên số:** ghi nhận có phân loại loại tư liệu, từ khóa, trạng thái xác minh, tìm kiếm/lọc, sửa/xóa, sao lưu/khôi phục JSON; chuyển tư liệu sang hồ sơ AI Newsroom mà vẫn giữ bản ghi gốc. Lưu bằng localStorage trên trình duyệt.
- **Data Journalism:** nhập CSV tối đa 5 MB, parser hỗ trợ dấu ngoặc kép và dấu phẩy trong trường; lập từ điển dữ liệu sơ bộ; thống kê độ đầy đủ, ô trống, dòng trùng; làm sạch bản làm việc (không ghi đè bản gốc); thống kê mô tả, biểu đồ phân bố, nhật ký thao tác; xuất CSV làm việc/JSON báo cáo; chuyển phát hiện sang Sổ tay với trạng thái cần xác minh.
- **Nền tảng quản trị:** màn hình quan sát trạng thái API/Gateway/TTS/Media, chính sách dữ liệu, ma trận vai trò Owner/Admin/Member và danh mục năng lực chưa triển khai. Đây là bảng quan sát và thiết kế quản trị, chưa cấp quyền hoặc tạo tài khoản.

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


## Alpha 3.12.3 – sửa luồng thao tác Newsroom và Editorial

- AI Newsroom có nút **Lưu thông tin đề tài** rõ ràng; mục tiêu và ghi chú cũng tự lưu cục bộ khi nhập. Nguồn, trạng thái, nhiệm vụ tiếp tục lưu theo thao tác.
- Nút lập kế hoạch AI và nút phân tích biên tập không còn bị vô hiệu hóa âm thầm khi chưa cấu hình mô hình. Khi người dùng bấm, giao diện giải thích rõ trạng thái và các biến môi trường cần cấu hình; không giả lập kết quả AI.
- Có nút **Kiểm tra kết nối AI** ở cả hai phân hệ.
- Lưu đề tài không phụ thuộc vào việc kết nối AI. Dữ liệu đề tài vẫn chỉ lưu trong localStorage của trình duyệt hiện tại; không đồng bộ đa thiết bị.

### Điều kiện để AI thực sự chạy
Cần cấu hình `VV_AI_ENABLED=true`, `VV_AI_BASE_URL`, `VV_AI_MODEL` và tùy chọn `VV_AI_API_KEY` ở môi trường máy chủ. Chỉ dùng endpoint nội bộ/được đơn vị cho phép. **Không bật AI trên Render công khai chưa có xác thực và kiểm soát truy cập phù hợp**; rate limit hiện tại không thay thế xác thực. Nếu chưa cấu hình, các nút sẽ đưa ra thông báo rõ ràng nhưng không tạo nội dung giả.

## Alpha 3.12.3 – VietVoice AI Gateway (hybrid, fail-closed; no session key prompt)

Alpha 3.12.3 routes AI Newsroom and Editorial Assistant through `core/ai_gateway.py`.
The browser never receives the provider API key and no longer asks the editor to enter a
separate session access token. Provider credentials remain server-side in Render Environment.
AI POST routes reject cross-origin browser requests and retain per-IP throttling plus the
Gateway daily-call cap. These controls reduce casual abuse but are NOT authentication or RBAC;
the public Render application remains reachable by anyone who can access its URL.

### Routing policy
- `VV_AI_ROUTING_MODE=hybrid`: public material uses the local endpoint when configured;
  otherwise it may use the cloud endpoint only when its HTTPS hostname is explicitly allowlisted.
  Internal material is local-only. There is no automatic provider fallback after a request fails.
- `local_only`: all allowed requests use the local endpoint.
- `cloud_only`: public material only; internal material still requires local processing.
- `restricted`: rejected by the Gateway. This public Render deployment is not approved for
  classified, operational, or otherwise restricted material.
- Local endpoints require `VV_AI_ALLOW_PRIVATE_ENDPOINT=true` and a literal loopback/private IP.
  Cloud endpoints require HTTPS, exact `VV_AI_CLOUD_ALLOWED_HOSTS` allowlisting, and public DNS results.
  Redirects are rejected.

### Render configuration
Set secrets only in Render Dashboard → Environment. Do not put them in GitHub or `.env`.
Required to enable AI:
- `VV_AI_ENABLED=true`
- one configured model path:
  - local: `VV_AI_LOCAL_BASE_URL`, `VV_AI_LOCAL_MODEL`, `VV_AI_ALLOW_PRIVATE_ENDPOINT=true`; or
  - cloud: `VV_AI_CLOUD_BASE_URL`, `VV_AI_CLOUD_MODEL`, `VV_AI_CLOUD_ALLOWED_HOSTS`, `VV_AI_CLOUD_API_KEY` (if required).

For a cloud model, the provider hostname must be explicitly allowlisted. The legacy
`VV_AI_BASE_URL`, `VV_AI_MODEL`, `VV_AI_API_KEY` variables remain as cloud aliases, but
still require `VV_AI_CLOUD_ALLOWED_HOSTS` and HTTPS.

### Important limitations
- This Alpha does not implement user accounts/roles or a distributed rate limiter. Same-origin
  checks and best-effort rate limits are not authentication/RBAC. Anyone who can access the
  public Render URL may attempt to use the public AI route; configure provider quotas and
  keep the daily Gateway cap conservative. For private newsroom use, add proper sign-in or
  an access proxy before enabling AI on a public deployment.
- Daily request budget is a best-effort single-process guard on ephemeral `/tmp`; it resets
  on restart and is not a billing meter. Provider billing limits must also be configured.
- Hybrid mode is local-first for public material when local is configured; it does not
  silently fall back to cloud if local fails. This prevents unexpected data transfer.
- No real external provider credentials are included. Live model quality and provider
  billing must be tested after the operator configures an approved endpoint.
- Do not submit restricted, operational, or classified materials to the public Render app.

### Data classification is mandatory
The two AI workflow APIs require `data_classification`; omission is rejected by request validation.
The UI has no preselected classification, so the operator must explicitly choose one for each
AI task. `public` may route according to the configured policy, `internal` is local-only, and
`restricted` is rejected. The synthetic connection test contains no user draft and uses only a
fixed public test prompt.


## Alpha 3.12.3 — AI Newsroom triển khai và tạo sản phẩm mẫu
- Chuyển kế hoạch AI thành checklist triển khai ngay trong hồ sơ đề tài; lưu trạng thái trên trình duyệt hiện tại.
- Tạo sản phẩm báo chí mẫu qua endpoint `/api/newsroom/product`, dựa trên kế hoạch và tư liệu được cung cấp.
- Bản mẫu có trường thông tin còn thiếu, điểm cần xác minh và cảnh báo chưa được duyệt; không tự xuất bản.
- Chuyển bản mẫu sang AI Editorial Assistant để tiếp tục rà soát/biên tập; tải bản mẫu TXT.
- Không thay đổi TTS hiện có.
- Lưu ý: bảng triển khai và sản phẩm vẫn lưu localStorage, chưa đồng bộ đa thiết bị hoặc có CMS/tự động giao việc.


## Alpha 3.12.3 – sửa luồng triển khai kế hoạch

- Chuẩn hóa `work_plan` từ các dạng phản hồi AI thường gặp (task/title/name/action/step/description; chuỗi; tasks/steps) thành một cấu trúc đầu việc thống nhất.
- Nút **Chuyển kế hoạch sang triển khai** nhận diện các biến thể cấu trúc, tránh trường hợp kế hoạch đã có nhưng bảng triển khai trống.
- Tự loại trùng theo tên nhiệm vụ; giữ trạng thái hoàn thành của các nhiệm vụ đã có; bổ sung mức ưu tiên và đầu ra cần có.
- Bảng triển khai hiển thị số việc, tiến độ hoàn thành và trạng thái ngay cả sau khi tải lại trang.
- Tự chuẩn hóa hồ sơ cũ trong localStorage nếu trường nguồn/nhiệm vụ không phải mảng.
- Bổ sung kiểm thử cho các biến thể cấu trúc đầu việc và hợp đồng giao diện.
- Không thay đổi API key, AI Gateway, luồng tạo sản phẩm mẫu hoặc mã nguồn VietVoice Studio/TTS.


## Alpha 3.12.3 – thực hiện nhiệm vụ và tạo sản phẩm đầu ra

Bản này sửa đúng điểm thiếu của nút **Triển khai kế hoạch**: chuyển kế hoạch sang checklist chỉ là bước tạo nhiệm vụ, không phải thực hiện nhiệm vụ. Mỗi nhiệm vụ nay có nút **Thực hiện bằng AI** gọi endpoint riêng `/api/newsroom/execute-task`.

- Với nhiệm vụ thiết kế infographic/đồ họa thông tin, AI tạo nội dung theo cấu trúc tiêu đề, thông điệp, 4–6 nhóm thông tin, điểm còn thiếu và điểm cần xác minh. Backend dựng thành tệp SVG vector có thể xem ngay trong bảng triển khai và tải xuống.
- Với các nhiệm vụ khác, AI tạo sản phẩm văn bản/khung đầu ra tương ứng; nếu thiếu tư liệu, phải ghi rõ phần cần bổ sung, không bịa dữ kiện.
- Kết quả gắn với nhiệm vụ và lưu trong `localStorage` hiện tại. Trạng thái được ghi là **Có sản phẩm · chờ duyệt**, không tự đánh dấu hoàn thành. Biên tập viên chỉ đánh dấu hoàn thành sau khi xem xét.
- SVG là bản thiết kế vector mẫu, không phải tệp thiết kế đồ họa chuyên nghiệp có layer trong phần mềm DTP. Có thể mở bằng trình duyệt hoặc phần mềm hỗ trợ SVG và tiếp tục chỉnh sửa.
- Không có AI tự tìm nguồn hoặc xác minh độc lập. Với infographic về lừa đảo, mọi số liệu, hotline, tên cơ quan và khuyến cáo chuyên biệt phải có nguồn chính thức trước khi xuất bản.

### Luồng sử dụng mới
1. Lập kế hoạch bằng AI.
2. Bấm **Chuyển kế hoạch sang triển khai** để tạo danh sách nhiệm vụ.
3. Tại nhiệm vụ cần làm, bấm **Thực hiện bằng AI**.
4. Xem sản phẩm hiển thị dưới nhiệm vụ; tải SVG nếu là infographic.
5. Biên tập viên đối chiếu nguồn, chỉnh sửa và tự quyết định khi nào đánh dấu hoàn thành.

Kiểm thử Alpha 3.14.0: `71 passed`; kiểm tra cú pháp Python và JavaScript đạt. Kiểm thử AI dùng mô hình giả lập trong test, không thay thế việc chạy thử Gemini thật sau khi deploy.


## Alpha 3.14.0 – nâng cấp thiết kế infographic báo chí

- Thay mẫu SVG dạng các thẻ chữ đơn giản bằng bố cục infographic dọc: tiêu đề phân cấp, vùng nguyên tắc nhận diện, lưới 2 cột, đánh số nhóm dấu hiệu, bảng hành động ba bước, bộ pictogram SVG theo nhóm dấu hiệu và chú thích biên tập.
- Nội dung trong SVG được escape an toàn; văn bản dài được ngắt dòng, không phụ thuộc ảnh bên ngoài.
- Prompt yêu cầu mỗi dấu hiệu có mô tả quan sát được và cách tự kiểm tra; hạn chế nội dung chung chung/lặp ý.
- SVG vector có thể phóng to, tải xuống và tiếp tục chỉnh sửa; bổ sung xuất PNG ngay trên trình duyệt để dùng trên báo điện tử/mạng xã hội.
- Kiểm thử bổ sung xác nhận cấu trúc XML, phân cấp thông tin, các bước hành động và escape nội dung.
- Đây vẫn là bản thiết kế mẫu do AI tạo; biên tập viên phải đối chiếu nguồn và duyệt trước khi phát hành.


## Alpha 3.14.0 – Sổ tay phóng viên số, Data Journalism và Nền tảng quản trị

### Luồng dữ liệu thiết kế
1. **Sổ tay → AI Newsroom:** ghi nhận tư liệu ban đầu, phân loại và đánh dấu trạng thái; khi chuyển sang đề tài, hệ thống tạo bản tham chiếu trong hồ sơ nguồn, không xóa bản ghi Sổ tay.
2. **Data Journalism → Sổ tay → AI Newsroom:** CSV được đọc và xử lý cục bộ; bản gốc bất biến trong phiên, thao tác làm sạch trên bản làm việc; nhật ký phương pháp và thống kê được chuyển sang Sổ tay ở trạng thái cần xác minh. Biên tập viên có thể tiếp tục đưa nguồn vào đề tài.
3. **AI Newsroom → Media & Document Studio → Editorial Assistant / VietVoice:** tư liệu đã tổ chức theo đề tài; bản thảo/đầu ra phải qua kiểm tra và phê duyệt phù hợp trước khi chuyển tiếp. Không bỏ qua Clean Gate.
4. **Nền tảng quản trị:** quan sát trạng thái và công bố minh bạch khoảng cách giữa năng lực đã tích hợp với năng lực còn là thiết kế.

### Giới hạn cần hiểu đúng
- Sổ tay và dự án Newsroom vẫn lưu cục bộ trong trình duyệt; không có đồng bộ thiết bị, chia sẻ nhóm hay sao lưu máy chủ. Hãy xuất JSON định kỳ nếu cần lưu giữ.
- Data Journalism bản này chỉ nhận CSV; chưa hỗ trợ XLSX, PDF, cơ sở dữ liệu, ghép bảng nâng cao, kiểm định thống kê, bản đồ, AI phân tích hoặc kết luận tự động. Parser và kiểu dữ liệu suy đoán cần kiểm tra với dữ liệu thực tế.
- Biểu đồ chỉ mô tả phân bố; không suy diễn quan hệ nhân quả. Các giá trị ngoại lai, mẫu thiếu, định nghĩa trường và tính đại diện cần biên tập viên kiểm chứng.
- Nền tảng quản trị chưa có đăng nhập, RBAC thực thi ở API, ủy quyền/thu hồi, audit log bất biến, quản lý tài khoản, lưu trữ riêng tư hoặc cấu hình hệ thống từ giao diện. Ma trận quyền trong UI chỉ là thiết kế mục tiêu.
- Không sử dụng bản Render công khai này với tài liệu nghiệp vụ, dữ liệu nhạy cảm hoặc thông tin thuộc phạm vi hạn chế.


## Alpha 3.14.0 – Professional Workspace Upgrade

### Sổ tay phóng viên số
- Sửa tư liệu theo cơ chế cập nhật tại chỗ; không xóa bản ghi trước khi người dùng lưu thay đổi.
- Lọc đồng thời theo từ khóa, loại tư liệu và trạng thái; cập nhật trạng thái, liên kết đề tài, xóa có xác nhận.
- Xuất JSON và CSV; nhập bản sao lưu có kiểm tra cấu trúc, chuẩn hóa trạng thái và bỏ qua ID trùng.
- Hiển thị trạng thái lưu trên thiết bị.

### Data Journalism
- Đọc CSV dấu phẩy, chấm phẩy hoặc tab; kiểm tra số trường nhất quán và dấu ngoặc kép.
- Từ điển dữ liệu, chất lượng, thống kê mô tả, biểu đồ phân bố và bảng xem trước.
- Lọc nhanh bảng, sắp xếp theo trường, hoàn tác tối đa 20 thao tác làm sạch/sắp xếp, khôi phục bản làm việc từ dữ liệu gốc.
- Xuất bản CSV sạch và báo cáo phương pháp; chuyển phát hiện sang Sổ tay ở trạng thái cần xác minh.

### Nền tảng quản trị
- Bảng trạng thái dịch vụ, chính sách dữ liệu, ma trận vai trò mục tiêu.
- Sao lưu/khôi phục dữ liệu cục bộ, kiểm tra API/Gateway/localStorage và xuất báo cáo chẩn đoán.
- Cảnh báo rõ: xác thực, RBAC thực thi ở API, nhật ký bất biến, kho dữ liệu máy chủ và cộng tác nhiều người chưa được triển khai. Không giả lập các quyền quản trị này.

### Giới hạn vận hành cần biết
- Sổ tay, đề tài, lịch sử TTS và bản sao lưu được lưu trên trình duyệt của thiết bị; không đồng bộ đa thiết bị. Người dùng phải tự sao lưu định kỳ.
- Data Journalism xử lý CSV trên trình duyệt; chưa có XLSX, cơ sở dữ liệu lớn, thống kê suy luận hoặc đồng bộ dự án.
- Bảng quản trị hiện cung cấp giám sát và công cụ sao lưu phía trình duyệt; chưa phải hệ thống quản trị người dùng/RBAC.
- Edge TTS tiếp tục gửi văn bản tới dịch vụ Microsoft; chỉ sử dụng nội dung được phép gửi ra ngoài.
- Không đưa dữ liệu mật, nghiệp vụ hoặc thông tin thuộc phạm vi hạn chế vào bản Render công khai.
