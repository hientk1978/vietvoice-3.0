"""Optional OpenAI-compatible editorial review (Ollama/local or approved endpoint).
No provider is contacted unless explicitly configured by the operator.
"""
from __future__ import annotations
import json, os, urllib.request, urllib.error
from typing import Any

class AIReviewUnavailable(RuntimeError): pass

def ai_review(text: str, level: str = "review") -> dict[str, Any]:
    base = os.getenv("VV_AI_BASE_URL", "").strip().rstrip("/")
    model = os.getenv("VV_AI_MODEL", "").strip()
    key = os.getenv("VV_AI_API_KEY", "").strip()
    if not base or not model:
        raise AIReviewUnavailable("Chưa cấu hình mô hình AI. Có thể dùng Ollama nội bộ hoặc một API tương thích OpenAI đã được đơn vị cho phép.")
    if len(text) > 24000:
        raise AIReviewUnavailable("Bản thử nghiệm giới hạn 24.000 ký tự cho một lượt phân tích AI; hãy chia văn bản theo phần.")
    level_desc = {
        "review": "Chỉ rà soát chính tả, lỗi gõ, dấu câu, ngữ pháp và dùng từ; không đổi cấu trúc.",
        "edit": "Rà soát như mức review, thêm diễn đạt, logic, liên kết, trùng lặp và độ rõ; đề xuất sửa từng đoạn, không viết lại toàn bài.",
        "restructure": "Rà soát như mức edit, thêm nhận xét về trật tự thông tin, cấu trúc, đoạn có thể tách/gộp/di chuyển; tuyệt đối không tự thêm dữ kiện.",
    }.get(level, "Chỉ rà soát chính tả, ngữ pháp và dùng từ.")
    system = ("Bạn là trợ lý biên tập tiếng Việt cho báo chí chính thống. Phân tích thận trọng, không bịa dữ kiện, "
              "không suy đoán tên/chức danh/địa danh/số liệu, không thay đổi trích dẫn. Chỉ trả JSON hợp lệ, không markdown. "
              "Schema: {\"summary\":string,\"findings\":[{\"quote\":string,\"replacement\":string|null,\"category\":string,\"severity\":\"error|warning|info\",\"confidence\":\"high|medium|low\",\"reason\":string}]}.")
    user = f"Mức xử lý: {level}. {level_desc}\n\nVăn bản cần rà soát (chỉ dùng nội dung này, không suy diễn nguồn ngoài):\n{text}"
    payload = json.dumps({"model": model, "temperature": 0.1, "messages": [{"role":"system","content":system},{"role":"user","content":user}], "response_format":{"type":"json_object"}}, ensure_ascii=False).encode("utf-8")
    headers = {"Content-Type":"application/json"}
    if key: headers["Authorization"] = "Bearer " + key
    req = urllib.request.Request(base + "/chat/completions", data=payload, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=90) as resp: data = json.loads(resp.read().decode("utf-8"))
        raw = data["choices"][0]["message"]["content"]
        result = json.loads(raw)
    except Exception as exc:
        raise AIReviewUnavailable(f"Không nhận được kết quả AI hợp lệ: {type(exc).__name__}: {exc}") from exc
    findings = []
    cursor = 0
    for item in result.get("findings", [])[:150]:
        quote = str(item.get("quote", ""))
        if not quote: continue
        pos = text.find(quote, cursor)
        if pos < 0: pos = text.find(quote)
        if pos < 0: continue
        cursor = pos + len(quote)
        findings.append({"id":f"ai{len(findings)+1}", "start":pos, "end":pos+len(quote),
            "line":text.count("\n",0,pos)+1, "column":pos-text.rfind("\n",0,pos),
            "original":quote, "replacement":item.get("replacement"),
            "category":str(item.get("category","Nhận xét AI")),
            "severity":item.get("severity","warning") if item.get("severity") in {"error","warning","info"} else "warning",
            "confidence":item.get("confidence","medium") if item.get("confidence") in {"high","medium","low"} else "medium",
            "reason":str(item.get("reason","")), "actionable":bool(item.get("replacement"))})
    return {"summary":str(result.get("summary","")), "findings":findings, "count":len(findings), "engine":f"AI · {model}", "level":level,
            "scope_note":"Đề xuất do mô hình AI tạo; có thể sai hoặc bỏ sót. Biên tập viên phải đối chiếu nguồn và quyết định từng thay đổi."}
