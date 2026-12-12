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


# 10/12: Buffett câu 18 "Cố gồng chờ nó hồi lên bốn mươi đô là bán tháo ngay." đọc 2 lần, khoảng nghỉ giữa có nhạc/hơi thở
def test_doubled_finds_cut_without_true_silence(monkeypatch):
    import numpy as np
    import tts_qa
    sr = 16000
    voice = lambda s: (np.random.RandomState(1).randn(int(s * sr)) * 0.2).astype(np.float32)
    breath = (np.random.RandomState(2).randn(int(0.6 * sr)) * 0.03).astype(np.float32)   # không đủ lặng cho ngưỡng cũ
    a = np.concatenate([voice(3.0), breath, voice(3.0)])
    script = "cố gồng chờ nó hồi lên bốn mươi đô là bán tháo ngay"

    class Seg:
        text = script
    monkeypatch.setattr(tts_qa, "_model", lambda: type("M", (), {"transcribe": lambda self, seg, **k: ([Seg()] if len(seg) > sr else [], None)})())
    cut = tts_qa.doubled("", script, audio=a)
    assert cut is not None and 2.8 < cut < 4.0


# 12/12: v3 hybrid run #6 kẹt ở intro_1: kịch bản "Ting ting", Whisper nghe "tinh tinh" bị báo đọc vấp oan
def test_scripted_reduplication_spelled_differently_passes():
    assert tts_qa.stutters(["thông", "báo", "tinh", "tinh", "tiền"], ["thông", "báo", "ting", "ting", "tiền"]) == []


def test_real_stutter_still_caught():
    assert tts_qa.stutters(["thông", "báo", "báo", "tiền"], ["thông", "báo", "tiền"]) == ["báo"]
    assert tts_qa.stutters(["áp", "lực", "áp", "lực"], ["ting", "ting", "áp", "lực"]) == ["áp lực"]
