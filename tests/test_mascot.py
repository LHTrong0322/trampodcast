"""Trọng 02/12: MC penguin, tư thế thiếu thì lùi về tư thế gần nghĩa rồi neutral."""
import mascot as M


def test_thieu_tu_the_thi_ve_neutral(tmp_path, monkeypatch):
    for n in ("neutral", "happy"):
        (tmp_path / f"{n}.png").write_bytes(b"x")
    monkeypatch.setattr(M, "DIR", tmp_path)
    assert M.resolve("celebrate") == "happy"
    assert M.resolve("sad") == "neutral"
    i = M.info("sad")
    assert i["src"] == "mascot/neutral.png" and i["mood"] == "sad"


def test_gan_mascot_moi_canh(tmp_path, monkeypatch):
    (tmp_path / "neutral.png").write_bytes(b"x")
    monkeypatch.setattr(M, "DIR", tmp_path)
    sc = [{"type": "hook"}, {"type": "section", "idx": 1}, {"type": "section", "idx": 2}]
    plan = {"sections": [{"mood": "happy"}, {"narration": "Giá sập 40% chỉ trong 1 tuần"}]}
    M.attach(sc, plan, {})
    assert [x["mascot"]["mood"] for x in sc] == ["shock", "happy", "chart_down"]


def test_tat_mascot(tmp_path, monkeypatch):
    (tmp_path / "neutral.png").write_bytes(b"x")
    monkeypatch.setattr(M, "DIR", tmp_path)
    sc = [{"type": "hook"}]
    M.attach(sc, {}, {"insight": {"mascot": False}})
    assert "mascot" not in sc[0]
