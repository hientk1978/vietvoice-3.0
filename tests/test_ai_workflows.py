from core import ai_workflows


def test_newsroom_ai_is_opt_in(monkeypatch):
    monkeypatch.setenv('VV_AI_BASE_URL', 'http://127.0.0.1:11434/v1')
    monkeypatch.setenv('VV_AI_MODEL', 'test-model')
    monkeypatch.delenv('VV_AI_ENABLED', raising=False)
    assert ai_workflows.ai_config()['provider_configured'] is True
    assert ai_workflows.ai_config()['configured'] is False


def test_editorial_result_maps_quotes_to_source_offsets(monkeypatch):
    monkeypatch.setenv('VV_AI_BASE_URL', 'http://127.0.0.1:11434/v1')
    monkeypatch.setenv('VV_AI_MODEL', 'test-model')
    monkeypatch.setenv('VV_AI_ENABLED', 'true')
    monkeypatch.setattr(ai_workflows, '_chat', lambda *args, **kwargs: {
        'summary':'Cần kiểm tra số liệu.', 'revised_text':'Bản đề xuất đã biên tập.',
        'findings':[{'quote':'xẩy ra','replacement':'xảy ra','category':'Chính tả','severity':'error','confidence':'high','reason':'Lỗi chính tả.'}],
        'verification_flags':[{'quote':'số liệu 12','issue':'Cần nguồn','why':'Chưa có dẫn chứng.'}],
        'headline_options':['Tiêu đề A'], 'structure_notes':['Đưa kết quả lên trước']})
    result = ai_workflows.editorial_assist('Sự việc xẩy ra với số liệu 12.', 'Tiêu đề', 'review', '')
    assert result['revised_text'] == 'Bản đề xuất đã biên tập.'
    assert result['findings'][0]['start'] == 8
    assert result['verification_flags'][0]['issue'] == 'Cần nguồn'


def test_newsroom_result_normalizes_lists(monkeypatch):
    monkeypatch.setenv('VV_AI_BASE_URL', 'http://127.0.0.1:11434/v1')
    monkeypatch.setenv('VV_AI_MODEL', 'test-model')
    monkeypatch.setenv('VV_AI_ENABLED', 'true')
    monkeypatch.setattr(ai_workflows, '_chat', lambda *args, **kwargs: {
        'angle':'Góc tiếp cận', 'key_questions':['Ai?'], 'work_plan':[{'task':'Kiểm tra'}],
        'source_gaps':['Thiếu nguồn']})
    result = ai_workflows.newsroom_assist('Đề tài', '', '', ['Nguồn'])
    assert result['angle'] == 'Góc tiếp cận'
    assert result['source_count'] == 1
    assert result['verification_checklist'] == []


def test_newsroom_product_draft_marks_missing_information(monkeypatch):
    monkeypatch.setattr(ai_workflows, '_chat', lambda *args, **kwargs: {
        'headline':'Tiêu đề mẫu', 'standfirst':'Sapo mẫu', 'draft':'Nội dung [CẦN BỔ SUNG: số liệu].',
        'missing_information':['Số liệu chính thức'], 'verification_points':['Đối chiếu văn bản gốc']})
    result = ai_workflows.newsroom_product_draft('Đề tài', 'Mục tiêu', {'angle':'Góc'}, 'Bối cảnh', ['Nguồn A'], 'tin ngắn')
    assert result['headline'] == 'Tiêu đề mẫu'
    assert result['status'] == 'sample_draft'
    assert 'chưa phải sản phẩm đã xác minh' in result['notice']
    assert result['missing_information'] == ['Số liệu chính thức']


def test_newsroom_work_plan_normalizes_model_task_variants(monkeypatch):
    monkeypatch.setenv('VV_AI_BASE_URL', 'http://127.0.0.1:11434/v1')
    monkeypatch.setenv('VV_AI_MODEL', 'test-model')
    monkeypatch.setenv('VV_AI_ENABLED', 'true')
    monkeypatch.setattr(ai_workflows, '_chat', lambda *args, **kwargs: {
        'work_plan': [
            {'title': 'Xác minh số liệu', 'urgency': 'high', 'output': 'Bảng đối chiếu'},
            'Phỏng vấn nhân vật liên quan',
            {'action': 'Đối chiếu văn bản gốc', 'priority': 'low'},
            {'task': {'title': 'Hoàn thiện đề cương'}, 'priority': 'cao'},
            {'description': 'Không có tên tác vụ'},
        ]
    })
    result = ai_workflows.newsroom_assist('Đề tài', '', '', [])
    assert result['work_plan'] == [
        {'task': 'Xác minh số liệu', 'priority': 'Cao', 'deliverable': 'Bảng đối chiếu'},
        {'task': 'Phỏng vấn nhân vật liên quan', 'priority': 'Trung bình', 'deliverable': ''},
        {'task': 'Đối chiếu văn bản gốc', 'priority': 'Thấp', 'deliverable': ''},
        {'task': 'Hoàn thiện đề cương', 'priority': 'Cao', 'deliverable': ''},
        {'task': 'Không có tên tác vụ', 'priority': 'Trung bình', 'deliverable': ''},
    ]


def test_newsroom_execute_infographic_builds_svg(monkeypatch):
    monkeypatch.setattr(ai_workflows, '_chat', lambda *args, **kwargs: {
        'title':'Nhận diện dấu hiệu lừa đảo', 'subtitle':'5 dấu hiệu cần cảnh giác',
        'sections':[{'heading':'Thúc ép chuyển tiền','body':'Yêu cầu chuyển tiền ngay, không cho thời gian kiểm tra.'},
                    {'heading':'Xin mã OTP','body':'Đề nghị cung cấp OTP hoặc mật khẩu.'}],
        'takeaway':'Bình tĩnh, dừng giao dịch và kiểm tra qua kênh chính thức.',
        'missing_information':['Số liệu chính thức nếu muốn đưa vào'],
        'verification_points':['Đối chiếu khuyến cáo từ cơ quan có thẩm quyền']})
    result = ai_workflows.newsroom_execute_task('Cảnh báo lừa đảo', 'Thông tin phòng ngừa',
        'Thiết kế infographic tóm tắt các dấu hiệu nhận biết lừa đảo', 'Infographic 5 dấu hiệu', '', [], 'public')
    assert result['artifact_type'] == 'infographic_svg'
    assert result['svg'].startswith('<svg')
    assert 'Thúc ép chuyển tiền' in result['svg']
    assert 'Nhận diện dấu hiệu lừa đảo' in result['svg']
    assert result['status'] == 'sample_artifact'


def test_newsroom_execute_generic_task_returns_work_product(monkeypatch):
    monkeypatch.setattr(ai_workflows, '_chat', lambda *args, **kwargs: {
        'title':'Bảng câu hỏi xác minh', 'summary':'Khung câu hỏi',
        'content':'1. Nguồn thông tin là gì?', 'sections':[],
        'missing_information':['Tên đầu mối'], 'verification_points':['Kiểm tra tài liệu gốc']})
    result = ai_workflows.newsroom_execute_task('Đề tài A', '', 'Xây dựng câu hỏi xác minh', '', '', [], 'public')
    assert result['artifact_type'] == 'text_work_product'
    assert 'Nguồn thông tin' in result['content']


def test_infographic_renderer_has_editorial_hierarchy_and_action_steps():
    from xml.etree import ElementTree as ET
    svg = ai_workflows.build_infographic_svg(
        'Nhận diện dấu hiệu lừa đảo', 'Nhận biết sớm để tự bảo vệ',
        [{'heading':'Thúc ép chuyển tiền','body':'Tạo áp lực khẩn cấp và yêu cầu chuyển tiền ngay.'},
         {'heading':'Yêu cầu mã OTP','body':'Đề nghị cung cấp mã xác thực hoặc mật khẩu.'},
         {'heading':'Giả danh cơ quan','body':'Tự xưng cơ quan chức năng và yêu cầu làm theo.'},
         {'heading':'Gửi liên kết lạ','body':'Yêu cầu đăng nhập hoặc tải tệp không rõ nguồn gốc.'}],
        'Dừng lại và xác minh độc lập trước khi thực hiện giao dịch.')
    ET.fromstring(svg)
    assert 'NHỮNG DẤU HIỆU CẦN NHẬN BIẾT' in svg
    assert '01 · DỪNG LẠI' in svg and '02 · TỰ XÁC MINH' in svg and '03 · TRÌNH BÁO' in svg
    assert 'Nhận diện dấu hiệu lừa đảo' in svg
    assert '<g transform="translate(' in svg


def test_infographic_renderer_escapes_untrusted_text():
    svg = ai_workflows.build_infographic_svg('<script>alert(1)</script>', 'Phụ đề',
        [{'heading':'Dấu hiệu & cảnh báo','body':'Nội dung <không an toàn> cần escape.'}], 'Thông điệp')
    assert '<script>' not in svg
    assert '&lt;script&gt;' in svg
