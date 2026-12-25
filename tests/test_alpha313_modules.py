from pathlib import Path
from fastapi.testclient import TestClient
from app import app

client = TestClient(app)


def test_alpha313_health_and_capabilities():
    health = client.get('/health')
    assert health.status_code == 200
    assert health.json()['version'] == '3.0.0-alpha.3.13.0'
    caps = client.get('/api/capabilities').json()
    assert 'reporter_notebook_local' in caps['workflow_tools']
    assert 'data_journalism_local_csv' in caps['workflow_tools']
    assert 'user_authentication_rbac' in caps['not_yet_implemented']


def test_alpha313_workspace_contract():
    html = client.get('/').text
    for required in [
        'page-notebook', 'vv313_reporter_notes', 'exportNotebook',
        'linkNoteToProject', 'page-data', 'parseCSV', 'removeDuplicateRows',
        'exportCleanCsv', 'sendDataToNotebook', 'page-admin',
        'refreshPlatformStatus', 'Ma trận vai trò mục tiêu',
    ]:
        assert required in html
    assert 'Lưu cục bộ trên trình duyệt' in html
    assert 'chưa phải cơ chế RBAC đang thực thi' in html
