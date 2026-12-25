"""Fail-closed AI gateway for VietVoice 3.0.
Only operator-configured endpoints are used. No automatic provider fallback.
"""
from __future__ import annotations
import ipaddress, json, os, socket, time
from urllib.parse import urlparse
from urllib.request import Request, build_opener, HTTPRedirectHandler, ProxyHandler
from urllib.error import HTTPError, URLError

class GatewayError(RuntimeError): pass

class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise GatewayError('Endpoint AI trả redirect; Gateway từ chối chuyển tiếp để tránh lộ dữ liệu.')

def _truth(name: str, default: bool=False) -> bool:
    v=os.getenv(name)
    return default if v is None else v.strip().lower() in {'1','true','yes','on'}

def _endpoint(name: str, local: bool) -> str:
    raw=os.getenv(name,'').strip().rstrip('/')
    if not raw: return ''
    u=urlparse(raw)
    if u.scheme not in ({'http','https'} if local else {'https'}) or not u.hostname or u.username or u.password or u.query or u.fragment:
        raise GatewayError(f'{name} không hợp lệ; endpoint cloud bắt buộc HTTPS.')
    host=u.hostname.lower()
    if local:
        if not (_truth('VV_AI_ALLOW_PRIVATE_ENDPOINT') and (host in {'localhost','127.0.0.1','::1'} or _is_private_host(host))):
            raise GatewayError('Endpoint nội bộ chưa được cho phép. Cần VV_AI_ALLOW_PRIVATE_ENDPOINT=true và địa chỉ mạng riêng được quản trị viên kiểm soát.')
    else:
        allowed={x.strip().lower() for x in os.getenv('VV_AI_CLOUD_ALLOWED_HOSTS','').split(',') if x.strip()}
        if host not in allowed:
            raise GatewayError('Host AI đám mây chưa nằm trong VV_AI_CLOUD_ALLOWED_HOSTS; Gateway từ chối gửi dữ liệu.')
        try:
            for item in socket.getaddrinfo(host, u.port or 443, type=socket.SOCK_STREAM):
                ip=ipaddress.ip_address(item[4][0])
                if not ip.is_global: raise GatewayError('Host cloud phân giải tới địa chỉ IP không công khai; đã chặn để phòng SSRF.')
        except OSError as e: raise GatewayError('Không phân giải được host AI cloud.') from e
    return raw

def _is_private_host(host: str) -> bool:
    try:
        ip=ipaddress.ip_address(host)
        return ip.is_loopback or (ip.is_private and not (ip.is_link_local or ip.is_multicast or ip.is_reserved or ip.is_unspecified))
    except ValueError: return False

def gateway_config() -> dict:
    enabled=_truth('VV_AI_ENABLED')
    mode=os.getenv('VV_AI_ROUTING_MODE','hybrid').strip().lower()
    if mode not in {'hybrid','local_only','cloud_only'}: mode='hybrid'
    local_model=os.getenv('VV_AI_LOCAL_MODEL','').strip()
    cloud_model=os.getenv('VV_AI_CLOUD_MODEL','').strip()
    # Backward compatibility: legacy endpoint is treated as cloud only when explicitly allowlisted HTTPS.
    cloud_base=os.getenv('VV_AI_CLOUD_BASE_URL','').strip() or os.getenv('VV_AI_BASE_URL','').strip()
    cloud_model=cloud_model or (os.getenv('VV_AI_MODEL','').strip() if cloud_base else '')
    local_base=os.getenv('VV_AI_LOCAL_BASE_URL','').strip()
    return {'enabled':enabled,'mode':mode,'access_configured':bool(os.getenv('VV_AI_ACCESS_TOKEN','').strip()),'local_configured':bool(local_base and local_model),
            'cloud_configured':bool(cloud_base and cloud_model and os.getenv('VV_AI_CLOUD_ALLOWED_HOSTS','').strip()),
            'local_model':local_model or None,'cloud_model':cloud_model or None}

def _select(classification: str):
    if classification not in {'public','internal','restricted'}: raise GatewayError('Phân loại dữ liệu không hợp lệ.')
    if classification=='restricted': raise GatewayError('Dữ liệu nhạy cảm/hạn chế không được xử lý qua AI Gateway của bản triển khai này.')
    cfg=gateway_config()
    if not cfg['enabled']: raise GatewayError('AI Gateway đang tắt. Cần VV_AI_ENABLED=true.')
    if not cfg['access_configured']: raise GatewayError('Chưa cấu hình VV_AI_ACCESS_TOKEN để bảo vệ các API AI trên ứng dụng công khai.')
    if classification=='internal' or cfg['mode']=='local_only':
        if not cfg['local_configured']: raise GatewayError('Dữ liệu nội bộ chỉ được xử lý bằng mô hình nội bộ đã cấu hình; hiện chưa có endpoint nội bộ.')
        return _endpoint('VV_AI_LOCAL_BASE_URL', True), cfg['local_model'], os.getenv('VV_AI_LOCAL_API_KEY','').strip(), 'local'
    if cfg['mode']=='cloud_only' or (cfg['mode']=='hybrid' and not cfg['local_configured']):
        if not cfg['cloud_configured']: raise GatewayError('Chưa cấu hình endpoint cloud được allowlist. Không gửi dữ liệu.')
        base=os.getenv('VV_AI_CLOUD_BASE_URL','').strip() or os.getenv('VV_AI_BASE_URL','').strip()
        return _endpoint('VV_AI_CLOUD_BASE_URL' if os.getenv('VV_AI_CLOUD_BASE_URL','').strip() else 'VV_AI_BASE_URL', False), cfg['cloud_model'], os.getenv('VV_AI_CLOUD_API_KEY','').strip() or os.getenv('VV_AI_API_KEY','').strip(), 'cloud'
    # Hybrid: public material uses local when configured; cloud is selected only if local is absent.
    return _endpoint('VV_AI_LOCAL_BASE_URL', True), cfg['local_model'], os.getenv('VV_AI_LOCAL_API_KEY','').strip(), 'local'

def chat_json(system: str, user: str, temperature: float=.15, classification: str='public') -> tuple[dict,str]:
    base,model,key,provider=_select(classification)
    max_chars=int(os.getenv('VV_AI_MAX_INPUT_CHARS','32000'))
    if len(system)+len(user)>max_chars: raise GatewayError(f'Yêu cầu vượt giới hạn {max_chars:,} ký tự của Gateway.')
    max_tokens=max(128,min(int(os.getenv('VV_AI_MAX_OUTPUT_TOKENS','3000')),8000))
    budget=int(os.getenv('VV_AI_DAILY_MAX_CALLS','60'))
    # Single-process emergency guard; production multi-worker requires shared limiter/auth.
    day=time.strftime('%Y-%m-%d',time.gmtime())
    count_file='/tmp/vietvoice_ai_daily_count.json'
    try:
        state=json.load(open(count_file,encoding='utf-8'))
    except Exception: state={}
    used=state.get(day,0)
    if used>=budget: raise GatewayError('Đã đạt hạn mức lượt gọi AI trong ngày. Gateway tạm dừng để kiểm soát chi phí.')
    payload={'model':model,'temperature':temperature,'max_tokens':max_tokens,
             'messages':[{'role':'system','content':system},{'role':'user','content':user}],
             'response_format':{'type':'json_object'}}
    data=json.dumps(payload,ensure_ascii=False).encode('utf-8')
    headers={'Content-Type':'application/json'}
    if key: headers['Authorization']='Bearer '+key
    req=Request(base+'/chat/completions',data=data,headers=headers,method='POST')
    try:
        opener=build_opener(ProxyHandler({}), _NoRedirect)
        with opener.open(req,timeout=max(5,min(int(os.getenv('VV_AI_TIMEOUT_SECONDS','60')),120))) as resp:
            if resp.status!=200: raise GatewayError(f'AI endpoint trả HTTP {resp.status}.')
            raw=resp.read(2_000_000)
        body=json.loads(raw.decode('utf-8'))
        content=body['choices'][0]['message']['content']
        parsed=json.loads(content)
        if not isinstance(parsed,dict): raise ValueError('JSON result is not object')
    except GatewayError: raise
    except HTTPError as e: raise GatewayError(f'AI endpoint trả HTTP {e.code}; kiểm tra cấu hình máy chủ.') from e
    except (URLError,TimeoutError) as e: raise GatewayError('Không kết nối được endpoint AI hoặc đã hết thời gian chờ.') from e
    except Exception as e: raise GatewayError(f'Phản hồi AI không hợp lệ ({type(e).__name__}); bản gốc được giữ nguyên.') from e
    state[day]=used+1
    try:
        with open(count_file,'w',encoding='utf-8') as f: json.dump(state,f)
    except Exception: pass
    return parsed, f'{provider.upper()} · {model}'
