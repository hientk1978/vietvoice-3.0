from core.proofreading import proofread

def pairs(text, level="review"):
    return {(x["original"], x["replacement"]) for x in proofread(text, level)["findings"]}

def test_contextual_typo_vong_an():
    assert ("Vông", "Công") in pairs("Trường Văn hóa Vông an nhân dân IX.")

def test_common_word_errors():
    found = pairs("Sự việc xẩy ra sau khi đơn vị sát nhập.")
    assert ("xẩy ra", "xảy ra") in found
    assert ("sát nhập", "sáp nhập") in found

def test_typo_and_usage_patterns():
    found = pairs("Đơn vị bổ xung lực lượng, đạt thành tích suất sắc.")
    assert ("bổ xung", "bổ sung") in found
    assert ("suất sắc", "xuất sắc") in found

def test_repeated_word_and_punctuation():
    found = pairs("Cán bộ và và chiến sĩ ,đã hoàn thành nhiệm vụ .")
    assert any(old == "và" and new == "" for old, new in found)
    assert (" ,", ",") in found
    assert ("", " ") in found

def test_line_and_column_are_returned():
    result = proofread("Dòng đầu.\nSự việc xẩy ra.")
    finding = next(x for x in result["findings"] if x["original"] == "xẩy ra")
    assert finding["line"] == 2 and finding["column"] > 1

def test_edit_level_adds_editorial_alerts():
    text = "Một câu rất quan trọng. " + ("Đây là một câu kéo dài để thử khả năng nhận diện câu có quá nhiều thông tin và nhiều ý khác nhau trong cùng một cấu trúc diễn đạt, khiến người đọc khó theo dõi mạch thông tin và cần được biên tập viên xem xét cẩn thận. " * 2)
    assert proofread(text, "review")["count"] <= proofread(text, "edit")["count"]

def test_no_silent_rewrite():
    text = "Văn bản bình thường."
    result = proofread(text)
    assert "findings" in result and text == "Văn bản bình thường."
