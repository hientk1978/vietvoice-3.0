from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

def test_proofread_api_returns_structured_findings():
    r = client.post('/api/media/proofread', json={'text':'Sự việc xẩy ra.', 'level':'review'})
    assert r.status_code == 200
    body = r.json()
    assert body['count'] >= 1
    assert body['findings'][0]['line'] == 1

def test_ai_endpoint_fails_clearly_when_not_configured(monkeypatch):
    monkeypatch.delenv('VV_AI_BASE_URL', raising=False)
    monkeypatch.delenv('VV_AI_MODEL', raising=False)
    r = client.post('/api/media/editorial-review', json={'text':'Một bài báo.', 'level':'review'})
    assert r.status_code == 503
    assert 'Chưa cấu hình mô hình AI' in r.json()['detail']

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
