"""Trọng 03/12: công tắc mascot: false phải chặn cả cảnh AI vẽ penguin (trước đây chỉ tắt lớp penguin dán lên video)."""
import insight_lab as L


def _prompt():
    return L.PROMPT.format(posts="x", minutes=1, max_sections=1)


def test_mascot_tat_thi_prompt_khong_dan_ve_penguin():
    out = L.mascot_prompt(_prompt(), {"insight": {"mascot": False}})
    assert "beat photo kể chuyện" not in out
    assert '"mascot": "(photo)' not in out
    assert '"mood"' in out   # phần còn lại giữ nguyên


def test_mascot_bat_thi_prompt_giu_nguyen():
    p = _prompt()
    assert "beat photo kể chuyện" in p
    assert L.mascot_prompt(p, {"insight": {"mascot": True}}) == p


def test_mascot_tat_thi_photo_beats_khong_gui_anh_penguin(tmp_path, monkeypatch):
    calls = []
    monkeypatch.setattr(L, "gen_image", lambda gem, cfg, prompt, mascot=False: calls.append(mascot) or None)
    plan = {"sections": [{"beats": [{"type": "photo", "at": "x", "gen": "penguin buying the top", "mascot": True}]}]}
    L.photo_beats(tmp_path, plan, None, {"insight": {"ai_images": True, "mascot": False}})
    assert calls == [False]
