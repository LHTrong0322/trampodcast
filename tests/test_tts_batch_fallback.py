"""dialogue.speak_lines: cụm 3 câu mà mốc chữ không khớp thì cắt theo khoảng lặng, nghe lại từng đoạn,
CHỈ câu lỗi mới đọc lẻ (AG phản biện 10/12: đọc lẻ cả cụm tốn 1 + 3 lượt)."""
import sys
import types
import wave

import dialogue as D


def _fake_libs(monkeypatch, calls):
    lab = types.ModuleType("insight_lab")

    def speak(cfg, voice, parts, d):
        calls.append(parts[0])
        d.mkdir(parents=True, exist_ok=True)
        with wave.open(str(d / "00.wav"), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(24000)
            w.writeframes(b"\x10\x00" * 24000)   # 1 giây
        return True

    lab.speak = speak
    lab.gemini_cached = lambda voice, text: False
    vid = types.ModuleType("video")
    vid.load_cfg = lambda: {}
    vid.SR = 24000
    monkeypatch.setitem(sys.modules, "insight_lab", lab)
    monkeypatch.setitem(sys.modules, "video", vid)


def _plan():
    return {"lines": [{"speaker": "nk", "text": t} for t in ("Câu một ngắn.", "Câu hai ngắn.", "Câu ba ngắn.")]}


CAST = {"characters": {"nk": {"voice": "gemini:Ludo@kol"}}}


def test_mismatch_rereads_only_bad_line(monkeypatch, tmp_path):
    calls = []
    _fake_libs(monkeypatch, calls)
    monkeypatch.setattr(D, "heard_times", lambda text, pcm, sr, dur: None)   # Whisper không khớp số chữ
    monkeypatch.setattr(D, "segment_ok", lambda seg, sr, text: (text != "Câu hai ngắn.", "thiếu chữ"))
    wav, durs, mouths, heard = D.speak_lines(_plan(), CAST, tmp_path)
    assert calls[0] == "Câu một ngắn. Câu hai ngắn. Câu ba ngắn."   # gộp 1 lượt
    assert calls[1:] == ["Câu hai ngắn."]                             # chỉ đọc lẻ câu lỗi: tổng 2 lượt, không phải 4
    assert len(durs) == 3 and len(heard) == 3


def test_mismatch_all_segments_ok_keeps_one_call(monkeypatch, tmp_path):
    calls = []
    _fake_libs(monkeypatch, calls)
    monkeypatch.setattr(D, "heard_times", lambda text, pcm, sr, dur: None)
    monkeypatch.setattr(D, "segment_ok", lambda seg, sr, text: (True, ""))
    wav, durs, mouths, heard = D.speak_lines(_plan(), CAST, tmp_path)
    assert len(calls) == 1 and len(durs) == 3


def test_silence_cuts_snaps_to_gap():
    import array
    sr = 16000
    loud = array.array("h", [8000, -8000] * (sr // 2)).tobytes()          # 1 giây tiếng
    gap = b"\x00\x00" * int(sr * 0.4)                                    # 0,4 giây lặng
    pcm = loud + gap + loud                                                # khoảng lặng ở 1,0 đến 1,4 giây
    cut = D.silence_cuts(pcm, sr, [0.6], win=1.0)[0]                       # ước sai 0,6 giây
    assert 1.1 <= cut <= 1.3


def test_match_keeps_one_call(monkeypatch, tmp_path):
    calls = []
    _fake_libs(monkeypatch, calls)

    def heard(text, pcm, sr, dur):
        ws = D.words_of(text)
        return [{"t": w, "s": k * 0.1, "e": k * 0.1 + 0.08} for k, w in enumerate(ws)]

    monkeypatch.setattr(D, "heard_times", heard)
    wav, durs, mouths, hw = D.speak_lines(_plan(), CAST, tmp_path)
    assert len(calls) == 1
    assert len(durs) == 3 and all(h for h in hw)
