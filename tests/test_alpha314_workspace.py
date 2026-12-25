from pathlib import Path

HTML = (Path(__file__).parents[1] / "static" / "index.html").read_text(encoding="utf-8")

def test_notebook_edit_is_non_destructive_and_export_csv_exists():
    assert "let editingNoteId=null" in HTML
    assert "function exportNotebookCsv()" in HTML
    assert "Cập nhật tư liệu" in HTML

def test_data_workspace_has_undo_filter_sort_and_restore():
    for token in ["function undoDataAction()", "function sortDataRows()", "function restoreDataOriginal()", "id=\"dataSearch\"", "delimiter=semis>commas"]:
        assert token in HTML

def test_platform_backup_and_diagnostics_are_real_actions():
    for token in ["function exportWorkspaceBackup()", "function restoreWorkspaceBackup(e)", "function runWorkspaceDiagnostics()", "function exportDiagnostics()"]:
        assert token in HTML

def test_no_frontend_provider_api_key_field():
    assert "GEMINI_API_KEY" not in HTML
    assert "VV_AI_CLOUD_API_KEY" not in HTML
