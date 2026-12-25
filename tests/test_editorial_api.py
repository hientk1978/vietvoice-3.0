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
