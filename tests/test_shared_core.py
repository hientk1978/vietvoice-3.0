from core.document_service import DocumentProcessingError, extract_document_text
from core.reading_normalizer import normalize_reading_text
from core.text_processing import clean_text, normalize_pdf_text, safe_filename, split_text


def test_clean_text_preserves_paragraphs_and_cleans_spacing():
    assert clean_text("\ufeff A\u00a0  B\n\n\n C ") == "A B\n\nC"


def test_reading_normalizer_keeps_original_and_expands_known_terms():
    source = "Bộ GD&ĐT phối hợp UBND và CAND lúc 7h30, quãng đường 15km, tăng 25%."
    reading, flags = normalize_reading_text(source)
    assert source.startswith("Bộ GD&ĐT")
    assert "Bộ Giáo dục và Đào tạo" in reading
    assert "Ủy ban nhân dân" in reading
    assert "Công an nhân dân" in reading
    assert "7 giờ 30 phút" in reading
    assert "15 ki-lô-mét" in reading
    assert "25 phần trăm" in reading
    assert flags == []


def test_unknown_abbreviation_is_flagged_not_guessed():
    reading, flags = normalize_reading_text("Đại biểu XYZ phát biểu.")
    assert reading == "Đại biểu XYZ phát biểu."
    assert "XYZ" in flags


def test_normalizer_does_not_replace_inside_words():
    reading, _ = normalize_reading_text("UBND, nhưng từ XUBNDY giữ nguyên.")
    assert reading == "Ủy ban nhân dân, nhưng từ XUBNDY giữ nguyên."


def test_pdf_repair_joins_known_split_syllable():
    assert "Công an" in normalize_pdf_text("Công an\nnhân dân")


def test_split_text_respects_limit():
    chunks = split_text("Đây là câu thứ nhất. " + ("Tư liệu báo chí " * 100), limit=300)
    assert len(chunks) > 1
    assert all(len(chunk) <= 300 for chunk in chunks)


def test_safe_filename_strips_path_and_extension():
    assert safe_filename("../../Bản tin số 1.docx") == "Ban-tin-so-1.mp3"


def test_txt_extraction_requires_utf8_and_rejects_nul():
    assert extract_document_text("source.txt", b"Xin chao") == "Xin chao"
    try:
        extract_document_text("source.txt", b"a\x00b")
    except DocumentProcessingError as exc:
        assert exc.status_code == 415
    else:
        raise AssertionError("NUL-containing text should be rejected")


def test_extension_signature_mismatch_is_rejected():
    try:
        extract_document_text("fake.pdf", b"not a pdf")
    except DocumentProcessingError as exc:
        assert exc.status_code == 415
    else:
        raise AssertionError("Mismatched file signature should be rejected")


def test_pdf_layout_rebuilds_paragraphs_and_sentence_breaks():
    from core.text_processing import format_pdf_layout_text
    raw = """CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM
Độc lập - Tự do - Hạnh phúc

Ngày 24 tháng 12 năm 2026, cơ quan chức năng tổ chức hội nghị. Hội nghị tập trung
đánh giá kết quả công tác trong năm. Các đại biểu tham dự đầy đủ.

1. Nhiệm vụ trọng tâm
Tiếp tục nâng cao hiệu quả công tác. Bảo đảm an ninh, trật tự trên địa bàn."""
    got = format_pdf_layout_text(raw)
    assert "\n\n" in got
    assert "hội nghị.\nHội nghị" in got
    assert "đầy đủ.\n\n1. Nhiệm vụ" in got
    assert "hiệu quả công tác.\nBảo đảm" in got


def test_pdf_sentence_split_protects_common_abbreviations():
    from core.text_processing import format_pdf_layout_text
    got = format_pdf_layout_text("PGS.TS. Nguyễn Văn A phát biểu. TP. Hà Nội triển khai kế hoạch.")
    assert "PGS.TS. Nguyễn Văn A" in got
    assert "TP. Hà Nội" in got
    assert "phát biểu.\nTP." in got
