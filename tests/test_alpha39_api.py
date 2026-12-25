from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

def test_health_reports_alpha312():
    r = client.get('/health')
    assert r.status_code == 200
    assert r.json()['version'] == '3.0.0-alpha.3.12.3'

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

def test_ai_endpoint_no_longer_requires_operator_session_token(monkeypatch):
    monkeypatch.delenv('VV_AI_ACCESS_TOKEN', raising=False)
    headers = {'Origin': 'http://testserver'}
    response = client.post('/api/newsroom/assist', headers=headers,
                           json={'topic':'Đề tài thử','data_classification':'public'})
    assert response.status_code == 503
    assert 'AI Gateway đang tắt' in response.json()['detail']

def test_ai_connection_check_no_longer_requires_session_token(monkeypatch):
    import app as app_module
    monkeypatch.delenv('VV_AI_ACCESS_TOKEN', raising=False)
    monkeypatch.setattr(app_module, 'test_gateway_connection', lambda: {'status':'ok','engine':'LOCAL · test'})
    passed = client.post('/api/ai/test', headers={'Origin':'http://testserver'})
    assert passed.status_code == 200
    assert passed.json()['connection_verified'] is True

def test_ai_routes_reject_cross_origin_posts():
    denied = client.post('/api/newsroom/assist', headers={'Origin':'https://evil.example'},
                         json={'topic':'Đề tài thử','data_classification':'public'})
    assert denied.status_code == 403

def test_ai_workflow_requires_explicit_data_classification(monkeypatch):
    response = client.post('/api/newsroom/assist', headers={'Origin':'http://testserver'}, json={'topic':'Đề tài thử'})
    assert response.status_code == 422


def test_newsroom_execute_task_endpoint_returns_infographic(monkeypatch):
    import app as app_module
    monkeypatch.setattr(app_module, "enforce_ai_access", lambda request: None)
    monkeypatch.setattr(app_module, "newsroom_execute_task", lambda *args: {
        "title":"Nhận diện lừa đảo", "artifact_type":"infographic_svg",
        "svg":"<svg xmlns=\"http://www.w3.org/2000/svg\"></svg>", "status":"sample_artifact"})
    response = client.post('/api/newsroom/execute-task', headers={'Origin':'http://testserver'}, json={
        'topic':'Cảnh báo lừa đảo', 'task_title':'Thiết kế infographic nhận diện lừa đảo',
        'data_classification':'public'})
    assert response.status_code == 200
    assert response.json()['artifact_type'] == 'infographic_svg'
    assert response.json()['svg'].startswith('<svg')
