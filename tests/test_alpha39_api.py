from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

def test_health_reports_alpha39():
    r = client.get('/health')
    assert r.status_code == 200
    assert r.json()['version'] == '3.0.0-alpha.3.9'

def test_ai_status_is_explicit_when_not_configured(monkeypatch):
    monkeypatch.delenv('VV_AI_BASE_URL', raising=False)
    monkeypatch.delenv('VV_AI_MODEL', raising=False)
    monkeypatch.delenv('VV_AI_ENABLED', raising=False)
    r = client.get('/api/ai/status')
    assert r.status_code == 200
    assert r.json()['configured'] is False

def test_ai_endpoints_return_actionable_configuration_error(monkeypatch):
    monkeypatch.delenv('VV_AI_BASE_URL', raising=False)
    monkeypatch.delenv('VV_AI_MODEL', raising=False)
    monkeypatch.delenv('VV_AI_ENABLED', raising=False)
    newsroom = client.post('/api/newsroom/assist', json={'topic':'Đề tài thử'})
    editorial = client.post('/api/editorial/assist', json={'text':'Bản thảo thử'})
    assert newsroom.status_code == 503
    assert editorial.status_code == 503
    assert 'Chưa cấu hình mô hình AI' in newsroom.json()['detail']
    assert 'Chưa cấu hình mô hình AI' in editorial.json()['detail']
