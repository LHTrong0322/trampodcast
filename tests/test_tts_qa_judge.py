"""tts_qa.judge: câu ngắn có tên tiếng Anh không bị báo đọc thừa oan (log Buffett 10/12)."""
import tts_qa


def test_short_english_name_split_by_whisper_passes():
    ok, why = tts_qa.judge("Oa ren gật đầu.", "Warren gật đầu.")
    assert ok, why


def test_short_line_really_doubled_fails():
    ok, _ = tts_qa.judge("Warren gật đầu. Warren gật đầu.", "Warren gật đầu.")
    assert not ok


def test_short_line_wrong_content_fails():
    ok, _ = tts_qa.judge("Hôm nay trời mưa to quá.", "Warren gật đầu.")
    assert not ok


def test_short_line_missing_fails():
    ok, _ = tts_qa.judge("Warren.", "Warren tức điên lắm.")
    assert not ok


def test_long_line_rules_unchanged():
    script = "Năm 1964, ông chủ nhà máy đề nghị mua lại số cổ phiếu đó với giá cao hơn"
    ok, _ = tts_qa.judge(script + " " + script, script)
    assert not ok
    ok, why = tts_qa.judge(script, script)
    assert ok, why
