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
