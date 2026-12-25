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
