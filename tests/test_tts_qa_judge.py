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


def test_ba_ba_khong_phai_doc_vap():
    # 18/12: kịch bản "bà Ba", Whisper ghi "bà bà", 4 lượt gọi bị bỏ oan
    assert tts_qa.stutters(["bà", "bà", "bán", "cơm"], ["bà", "ba", "bán", "cơm"]) == []
    assert tts_qa.stutters(["ba", "ba", "bán"], ["bà", "ba", "bán"]) == []
    assert tts_qa.stutters(["bán", "bán", "cơm"], ["bà", "ba", "bán", "cơm"]) == ["bán"]


def test_giu_lan_doc_dau_khi_gemini_doc_3_lan():
    s = tts_qa.words("Thực trạng: cả nhà đang sống bằng đúng một nguồn thu nhập duy nhất.")
    h = s + s + s
    assert tts_qa.first_read_end(h, s) == len(s)
    lan_man = s + tts_qa.words("vĩnh vĩnh bộ học nhạc nhạc học hãng phát triển phát triển hãng")
    assert tts_qa.first_read_end(lan_man, s) == len(s)
    # đọc thiếu nửa sau thì không cắt (không cứu được, phải đọc lại)
    assert tts_qa.first_read_end(s[:5] + s[:5] + s[:5], s) is None
    # đọc đúng 1 lần thì không có gì để cắt
    assert tts_qa.first_read_end(s, s) is None


def test_bo_lan_man_truoc_va_sau():
    # 18/12 probe: "Chà mẹ ơi, mọi người thấy thế nào về thị trường..." rồi mới đọc, sau đó nói tiếp cả phút
    s = tts_qa.words("Cày thêm giờ, lương nhích lên, tiêu cũng nhích theo. Và cái trần đó do người khác đặt.")
    truoc = tts_qa.words("chà mẹ ơi mọi người thấy thế nào về thị trường tài chính bây giờ")
    sau = tts_qa.words("tích tóc cũng vài chục đô là cùng nhiều nhà đầu tư nói rằng")
    assert tts_qa.best_window(truoc + s + sau, s) == (len(truoc), len(truoc) + len(s))
    nghe = list(s); nghe[0] = "cảy"; nghe[-6] = "chân"   # Whisper nghe sai vài chữ vẫn nhận
    assert tts_qa.best_window(truoc + nghe + sau, s) == (len(truoc), len(truoc) + len(s))
    assert tts_qa.best_window(truoc + sau, s) is None
    h = tts_qa.words("ba đòn bẩy chỉ người kinh doanh mới có")
    t = tts_qa.words("mới nghi ngờ thật sự")
    assert tts_qa.best_window(t + h + h, h) == (len(t), len(t) + len(h))


def test_bat_doc_ca_loi_dan_giong():
    # 19/12: Trọng nghe câu "3 đòn bẩy" bị đọc tiếng Anh. Lời dặn giọng lọt vào bản nghe thì loại.
    assert tts_qa.prompt_leak("audio profile ludo standard northern vietnamese bà làm được nhờ 3 đòn bẩy",
                              "Bà làm được nhờ 3 đòn bẩy")
    assert tts_qa.prompt_leak("chào mừng mọi người quay lại với smart penguin insights",
                              "Chào mừng mọi người đã quay trở lại với Smart Penguin Insights.") is None
