import json, threading
from http.server import BaseHTTPRequestHandler, HTTPServer
import pytest
from core.ai_gateway import chat_json, GatewayError, gateway_config

class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        n=int(self.headers.get('Content-Length','0')); payload=json.loads(self.rfile.read(n))
        body={'choices':[{'message':{'content':json.dumps({'ok':True,'echo':payload['model']})}}]}
        raw=json.dumps(body).encode(); self.send_response(200); self.send_header('Content-Type','application/json'); self.send_header('Content-Length',str(len(raw))); self.end_headers(); self.wfile.write(raw)
    def log_message(self,*a): pass

@pytest.fixture
def local_server():
    server=HTTPServer(('127.0.0.1',0),Handler); thread=threading.Thread(target=server.serve_forever,daemon=True); thread.start()
    yield f'http://127.0.0.1:{server.server_port}/v1'
    server.shutdown(); thread.join()

def setup_local(monkeypatch, url):
    monkeypatch.setenv('VV_AI_ENABLED','true'); monkeypatch.setenv('VV_AI_ACCESS_TOKEN','test-access-token'); monkeypatch.setenv('VV_AI_ROUTING_MODE','hybrid')
    monkeypatch.setenv('VV_AI_ALLOW_PRIVATE_ENDPOINT','true'); monkeypatch.setenv('VV_AI_LOCAL_BASE_URL',url)
    monkeypatch.setenv('VV_AI_LOCAL_MODEL','test-local'); monkeypatch.delenv('VV_AI_CLOUD_BASE_URL',raising=False)
    monkeypatch.delenv('VV_AI_BASE_URL',raising=False); monkeypatch.delenv('VV_AI_CLOUD_ALLOWED_HOSTS',raising=False)

def test_local_endpoint_real_http_roundtrip(monkeypatch, local_server):
    setup_local(monkeypatch,local_server)
    result,engine=chat_json('system','hello',classification='public')
    assert result=={'ok':True,'echo':'test-local'} and 'LOCAL' in engine

def test_internal_never_uses_cloud(monkeypatch):
    monkeypatch.setenv('VV_AI_ENABLED','true'); monkeypatch.setenv('VV_AI_ACCESS_TOKEN','test-access-token'); monkeypatch.setenv('VV_AI_CLOUD_BASE_URL','https://api.example.test/v1')
    monkeypatch.setenv('VV_AI_CLOUD_MODEL','cloud'); monkeypatch.setenv('VV_AI_CLOUD_ALLOWED_HOSTS','api.example.test')
    monkeypatch.delenv('VV_AI_LOCAL_BASE_URL',raising=False); monkeypatch.delenv('VV_AI_LOCAL_MODEL',raising=False)
    with pytest.raises(GatewayError,match='chỉ được xử lý bằng mô hình nội bộ'):
        chat_json('s','u',classification='internal')

def test_restricted_data_is_rejected(monkeypatch):
    monkeypatch.setenv('VV_AI_ENABLED','true')
    with pytest.raises(GatewayError,match='không được xử lý'):
        chat_json('s','u',classification='restricted')

def test_cloud_requires_https_and_allowlist(monkeypatch):
    monkeypatch.setenv('VV_AI_ENABLED','true'); monkeypatch.setenv('VV_AI_ACCESS_TOKEN','test-access-token'); monkeypatch.setenv('VV_AI_ROUTING_MODE','cloud_only')
    monkeypatch.setenv('VV_AI_CLOUD_BASE_URL','http://api.example.test/v1'); monkeypatch.setenv('VV_AI_CLOUD_MODEL','cloud')
    monkeypatch.setenv('VV_AI_CLOUD_ALLOWED_HOSTS','api.example.test')
    with pytest.raises(GatewayError,match='HTTPS'):
        chat_json('s','u',classification='public')

def test_missing_endpoint_fails_closed(monkeypatch):
    monkeypatch.setenv('VV_AI_ENABLED','true'); monkeypatch.setenv('VV_AI_ACCESS_TOKEN','test-access-token'); monkeypatch.delenv('VV_AI_LOCAL_BASE_URL',raising=False)
    monkeypatch.delenv('VV_AI_CLOUD_BASE_URL',raising=False); monkeypatch.delenv('VV_AI_BASE_URL',raising=False)
    with pytest.raises(GatewayError): chat_json('s','u')

def test_gateway_config_requires_access_token(monkeypatch, local_server):
    setup_local(monkeypatch,local_server)
    monkeypatch.delenv('VV_AI_ACCESS_TOKEN',raising=False)
    assert gateway_config()['access_configured'] is False

def test_local_endpoint_blocks_cloud_metadata_ip(monkeypatch):
    monkeypatch.setenv('VV_AI_ENABLED','true'); monkeypatch.setenv('VV_AI_ACCESS_TOKEN','test-access-token')
    monkeypatch.setenv('VV_AI_ALLOW_PRIVATE_ENDPOINT','true'); monkeypatch.setenv('VV_AI_LOCAL_BASE_URL','http://169.254.169.254/latest')
    monkeypatch.setenv('VV_AI_LOCAL_MODEL','test-local')
    with pytest.raises(GatewayError,match='chưa được cho phép'):
        chat_json('s','u',classification='internal')
