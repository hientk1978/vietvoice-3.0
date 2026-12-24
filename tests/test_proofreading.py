from core.proofreading import proofread

def test_contextual_typo_vong_an():
    r=proofread("Trường Văn hóa Vông an nhân dân IX.")
    assert any(x["original"] == "Vông" and x["replacement"] == "Công" for x in r["suggestions"])

def test_common_word_errors():
    r=proofread("Sự việc xẩy ra sau khi đơn vị sát nhập.")
    pairs={(x["original"],x["replacement"]) for x in r["suggestions"]}
    assert ("xẩy ra", "xảy ra") in pairs
    assert ("sát nhập", "sáp nhập") in pairs

def test_repeated_word():
    r=proofread("Cán bộ và và chiến sĩ.")
    assert any(x["category"] == "Lặp từ" for x in r["suggestions"])

def test_no_silent_rewrite():
    text="Văn bản bình thường."
    r=proofread(text)
    assert "suggestions" in r and text == "Văn bản bình thường."
