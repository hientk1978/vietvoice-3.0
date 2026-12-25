from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

import pytest
@pytest.fixture(autouse=True)
def bypass_access_gate_for_unit_tests(monkeypatch):
    import app as app_module
    monkeypatch.setattr(app_module, "enforce_ai_access", lambda request: None)
    app_module.AI_REQUESTS.clear()

def test_proofread_api_returns_structured_findings():
    r = client.post('/api/media/proofread', json={'text':'Sự việc xẩy ra.', 'level':'review'})
    assert r.status_code == 200
    body = r.json()
    assert body['count'] >= 1
    assert body['findings'][0]['line'] == 1

def test_ai_endpoint_fails_clearly_when_not_configured(monkeypatch):
    monkeypatch.delenv('VV_AI_BASE_URL', raising=False)
    monkeypatch.delenv('VV_AI_MODEL', raising=False)
    r = client.post('/api/media/editorial-review', json={'text':'Một bài báo.', 'level':'review', 'data_classification':'public'})
    assert r.status_code == 503
    assert 'AI Gateway đang tắt' in r.json()['detail']

def test_capabilities_report_ai_off_by_default(monkeypatch):
    monkeypatch.delenv('VV_AI_BASE_URL', raising=False)
    monkeypatch.delenv('VV_AI_MODEL', raising=False)
    r = client.get('/api/media/editorial-capabilities')
    assert r.status_code == 200 and r.json()['ai_engine'] is False

def test_capabilities_describe_manual_editorial_to_tts_workflow():
    body = client.get('/api/capabilities').json()
    assert body['current_primary_workflow'] == 'editor_prepares_text_then_vietvoice_tts'
    assert set(body['tts_voices']) == {'vi-VN-NamMinhNeural', 'vi-VN-HoaiMyNeural'}

def test_reading_normalization_api_keeps_original_separate():
    source = 'UBND tổ chức họp lúc 7h30.'
    r = client.post('/api/normalize-reading', json={'text': source})
    assert r.status_code == 200
    body = r.json()
    assert body['original'] == source
    assert body['reading_text'] != source
    assert 'Ủy ban nhân dân' in body['reading_text']
    assert '7 giờ 30 phút' in body['reading_text']


def test_tts_endpoint_streams_audio_with_mocked_edge_tts(monkeypatch):
    import sys, types, asyncio
    class FakeCommunicate:
        def __init__(self, text, voice, **kwargs):
            self.text, self.voice = text, voice
        async def stream(self):
            yield {'type': 'audio', 'data': b'fake-mp3-data'}
    monkeypatch.setitem(sys.modules, 'edge_tts', types.SimpleNamespace(Communicate=FakeCommunicate))
    r = client.post('/api/tts', json={'text':'Nội dung đã được biên tập.', 'voice':'vi-VN-NamMinhNeural'})
    assert r.status_code == 200
    assert r.headers['content-type'].startswith('audio/mpeg')
    assert r.content == b'fake-mp3-data'


def test_tts_rejects_unapproved_voice():
    r = client.post('/api/tts', json={'text':'Thử giọng đọc.', 'voice':'unknown-voice'})
    assert r.status_code == 400

def test_ai_status_reports_unconfigured_by_default(monkeypatch):
    monkeypatch.delenv('VV_AI_BASE_URL', raising=False)
    monkeypatch.delenv('VV_AI_MODEL', raising=False)
    r = client.get('/api/ai/status')
    assert r.status_code == 200
    assert r.json()['configured'] is False
    assert r.json()['newsroom_available'] is False


def test_newsroom_ai_endpoint_fails_closed_when_not_configured(monkeypatch):
    monkeypatch.delenv('VV_AI_BASE_URL', raising=False)
    monkeypatch.delenv('VV_AI_MODEL', raising=False)
    r = client.post('/api/newsroom/assist', json={'topic':'An toàn giao thông','data_classification':'public'})
    assert r.status_code == 503
    assert 'AI Gateway đang tắt' in r.json()['detail']


def test_editorial_ai_endpoint_fails_closed_when_not_configured(monkeypatch):
    monkeypatch.delenv('VV_AI_BASE_URL', raising=False)
    monkeypatch.delenv('VV_AI_MODEL', raising=False)
    r = client.post('/api/editorial/assist', json={'text':'Bản thảo thử nghiệm.','data_classification':'public'})
    assert r.status_code == 503
    assert 'AI Gateway đang tắt' in r.json()['detail']


def test_newsroom_assist_returns_structured_plan(monkeypatch):
    import app as app_module
    monkeypatch.setattr(app_module, 'newsroom_assist', lambda topic, objective, context, sources, classification='public': {
        'angle':'Góc tiếp cận dựa trên tư liệu', 'pitch':'Pitch', 'key_questions':['Câu hỏi 1'],
        'work_plan':[{'task':'Đối chiếu nguồn','priority':'cao','deliverable':'Bảng nguồn'}],
        'source_gaps':['Thiếu số liệu gốc'], 'verification_checklist':['Kiểm tra ngày tháng'],
        'risks':['Không suy diễn'], 'suggested_formats':['Bài phản ánh'], 'disclaimer':'Cần kiểm chứng.'})
    r = client.post('/api/newsroom/assist', json={'topic':'Đề tài thử nghiệm','sources':['Nguồn A'],'data_classification':'public'})
    assert r.status_code == 200
    assert r.json()['work_plan'][0]['task'] == 'Đối chiếu nguồn'


def test_editorial_assist_returns_draft_and_flags(monkeypatch):
    import app as app_module
    monkeypatch.setattr(app_module, 'editorial_assist', lambda text, title, level, brief, classification='public': {
        'summary':'Đã rà soát', 'revised_text':'Bản đề xuất đã rà soát.', 'findings':[], 'count':0,
        'verification_flags':[{'quote':'số liệu','issue':'cần đối chiếu','why':'không có nguồn'}],
        'headline_options':['Tiêu đề gợi ý'], 'structure_notes':['Mở bài cần rõ hơn'],
        'limitations':'AI có thể sai.', 'engine':'AI test', 'level':level, 'scope_note':'Biên tập viên duyệt.'})
    r = client.post('/api/editorial/assist', json={'text':'Bản gốc.','level':'edit','data_classification':'public'})
    assert r.status_code == 200
    assert r.json()['revised_text'] == 'Bản đề xuất đã rà soát.'
    assert r.json()['verification_flags'][0]['issue'] == 'cần đối chiếu'

def test_ai_rate_limit_is_applied(monkeypatch):
    import app as app_module
    app_module.AI_REQUESTS.clear()
    monkeypatch.setattr(app_module, 'newsroom_assist', lambda *args: {'angle':'ok'})
    for _ in range(app_module.AI_RATE_LIMIT):
        r = client.post('/api/newsroom/assist', json={'topic':'Đề tài','data_classification':'public'})
        assert r.status_code == 200
    r = client.post('/api/newsroom/assist', json={'topic':'Đề tài','data_classification':'public'})
    assert r.status_code == 429
    app_module.AI_REQUESTS.clear()
