from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

def test_health_reports_alpha310():
    r = client.get('/health')
    assert r.status_code == 200
    assert r.json()['version'] == '3.0.0-alpha.3.10'

def test_ai_status_is_explicit_when_not_configured(monkeypatch):
    monkeypatch.delenv('VV_AI_BASE_URL', raising=False)
    monkeypatch.delenv('VV_AI_MODEL', raising=False)
    monkeypatch.delenv('VV_AI_ENABLED', raising=False)
    r = client.get('/api/ai/status')
    assert r.status_code == 200
    assert r.json()['configured'] is False

def test_ai_endpoints_return_actionable_configuration_error(monkeypatch):
    import app as app_module
    monkeypatch.setattr(app_module, "enforce_ai_access", lambda request: None)
    monkeypatch.delenv('VV_AI_BASE_URL', raising=False)
    monkeypatch.delenv('VV_AI_MODEL', raising=False)
    monkeypatch.delenv('VV_AI_ENABLED', raising=False)
    newsroom = client.post('/api/newsroom/assist', json={'topic':'Đề tài thử','data_classification':'public'})
    editorial = client.post('/api/editorial/assist', json={'text':'Bản thảo thử','data_classification':'public'})
    assert newsroom.status_code == 503
    assert editorial.status_code == 503
    assert 'AI Gateway đang tắt' in newsroom.json()['detail']
    assert 'AI Gateway đang tắt' in editorial.json()['detail']

def test_ai_endpoint_requires_operator_access_token(monkeypatch):
    monkeypatch.setenv('VV_AI_ACCESS_TOKEN','expected-token')
    denied = client.post('/api/newsroom/assist', json={'topic':'Đề tài thử','data_classification':'public'})
    assert denied.status_code == 401
    allowed = client.post('/api/newsroom/assist', headers={'X-VV-AI-Access':'expected-token'}, json={'topic':'Đề tài thử','data_classification':'public'})
    # With the correct token the request reaches the Gateway and fails only because no model is configured.
    assert allowed.status_code == 503

def test_ai_connection_check_uses_synthetic_probe_and_requires_token(monkeypatch):
    import app as app_module
    monkeypatch.setenv('VV_AI_ACCESS_TOKEN','expected-token')
    monkeypatch.setattr(app_module, 'test_gateway_connection', lambda: {'status':'ok','engine':'LOCAL · test'})
    denied = client.post('/api/ai/test')
    assert denied.status_code == 401
    passed = client.post('/api/ai/test', headers={'X-VV-AI-Access':'expected-token'})
    assert passed.status_code == 200
    assert passed.json()['connection_verified'] is True

def test_ai_workflow_requires_explicit_data_classification(monkeypatch):
    monkeypatch.setenv('VV_AI_ACCESS_TOKEN','expected-token')
    response = client.post('/api/newsroom/assist', headers={'X-VV-AI-Access':'expected-token'}, json={'topic':'Đề tài thử'})
    assert response.status_code == 422
