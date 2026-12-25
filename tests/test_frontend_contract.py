from pathlib import Path

HTML = (Path(__file__).parents[1] / "static" / "index.html").read_text(encoding="utf-8")

def test_manual_entry_is_a_real_large_editor_not_prompt():
    assert "manualEntryPanel" in HTML
    assert 'id="manualEntryText"' in HTML
    assert "prompt('Dán văn bản được phép xử lý vào đây:'" not in HTML
    assert "min-height:420px" in HTML

def test_newsroom_desk_has_large_editor_and_metrics():
    assert 'id="newsroomDesk"' in HTML
    assert 'id="mediaDraftText"' in HTML
    assert "min-height:540px" in HTML
    for control in ("editorChars", "editorWords", "editorParas", "toggleEditorFocus", "downloadMediaDraft"):
        assert control in HTML

def test_focus_mode_keeps_working_stage_visible():
    assert 'id="mediaStageWork"' in HTML
    assert "#mediaStageIntake" in HTML and "#mediaStageApproval" in HTML and "#mediaStageHandoff" in HTML
    assert "#mediaStageWork" not in HTML.split("body.editor-focus", 1)[1].split("@media", 1)[0]

def test_manual_editorial_scope_is_explicit_and_ai_buttons_are_not_exposed():
    assert "Biên tập thủ công – do biên tập viên thực hiện" in HTML
    assert 'onclick="runVietnameseProofread()"' not in HTML
    assert 'onclick="runAIEditorialReview()"' not in HTML
    assert "chưa cung cấp AI proofreading đạt yêu cầu" in HTML

def test_tts_can_use_editor_prepared_text_without_auto_normalization():
    assert 'onclick="useSourceAsReading()"' in HTML
    assert "function useSourceAsReading()" in HTML
    assert "không tự mở rộng chữ viết tắt hoặc thay đổi nội dung" in HTML
    assert 'id="voice"' in HTML
    assert "vi-VN-NamMinhNeural" in HTML and "vi-VN-HoaiMyNeural" in HTML

def test_newsroom_has_project_sources_tasks_and_ai_plan_workflow():
    for token in ('newProject()', 'addNewsSource()', 'addProjectTask()', 'toggleProjectTask',
                  'runNewsroomAI()', '/api/newsroom/assist', 'vv38_news_projects'):
        assert token in HTML


def test_editorial_assistant_has_real_ai_workflow_and_review_controls():
    for token in ('runEditorialAI()', '/api/editorial/assist', 'editProposal',
                  'editorVerifyFlags', 'editorHeadlines', 'acceptEditorProposal()',
                  'restoreEditorOriginal()', '24.000 ký tự'):
        assert token in HTML


def test_newsroom_has_explicit_save_and_ai_buttons_remain_actionable_without_config():
    assert 'id="saveProjectDetailsBtn"' in HTML
    assert 'onclick="saveProjectDetails()"' in HTML
    assert 'function saveProjectDetails()' in HTML
    assert 'id="newsroomPlanBtn"' in HTML
    assert 'id="editorRunBtn"' in HTML
    assert "newsroomPlanBtn').disabled=false" in HTML
    assert "editorRunBtn').disabled=false" in HTML
    assert 'Gateway chưa có endpoint/mô hình hợp lệ' in HTML


def test_ai_workflows_show_clear_configuration_message_instead_of_silent_disabled_controls():
    assert 'if(!aiConfigured)' in HTML
    assert 'Hồ sơ của anh đã được lưu cục bộ' in HTML
    assert 'Bản thảo vẫn nằm trong trình duyệt' in HTML
    assert 'onclick="testAIConnection()"' in HTML

def test_ai_gateway_needs_no_browser_session_key_and_tts_stays_independent():
    assert 'id="newsClassification"' in HTML
    assert 'id="editClassification"' in HTML
    assert 'newsAiAccess' not in HTML and 'editorAiAccess' not in HTML
    assert 'getAiAccessToken' not in HTML and 'X-VV-AI-Access' not in HTML
    assert 'function testAIConnection()' in HTML
    tts = HTML.split("fetch('/api/tts'",1)[1].split(');',1)[0]
    assert 'X-VV-AI-Access' not in tts


def test_newsroom_deployment_handles_task_variants_and_persists_progress():
    from pathlib import Path
    html = (Path(__file__).resolve().parents[1] / 'static' / 'index.html').read_text(encoding='utf-8')
    assert 'x.title||x.name||x.action||x.step||x.description' in html
    assert 'p.planConvertedAt=new Date().toISOString()' in html
    assert 'Tiến độ:' in html
    assert 'Đã đưa ${items.length} đầu việc' in html
