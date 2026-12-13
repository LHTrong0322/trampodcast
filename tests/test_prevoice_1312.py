"""Trọng 13/12 (lượt 7): đọc giọng TRƯỚC khi chấm khung, hết lượt giọng thì báo rõ và vẫn lưu khung."""
import json

import pytest

import story_long as SL
import story_review as RV


def test_doc_giong_truoc_khi_cham_va_bao_ro_khi_het_luot(monkeypatch, tmp_path):
    lab = tmp_path / "lab"
    lab.mkdir()
    (lab / "plan.json").write_text(json.dumps({"title": "t", "lines": [{"text": "a"}]}), encoding="utf-8")
    story = {"lines": [{"text": "a", "shots": []}]}
    order = []
    monkeypatch.setattr(SL, "direct_long", lambda plan, ask: (story, []))
    monkeypatch.setattr(SL.S, "prevoice", lambda st, voice, workdir=None: order.append("giong"))
    monkeypatch.setattr(RV, "review", lambda plan, st, wide, out: order.append("cham") or st)
    monkeypatch.setattr(RV, "summary", lambda st: "")
    monkeypatch.setattr(RV, "gate", lambda st: (True, ""))

    def render(*a, **k):
        raise RuntimeError("gemini-3.8-flash-tts: hết lượt miễn phí trong ngày.")

    monkeypatch.setattr(SL.S, "render", render)
    out = tmp_path / "out"
    with pytest.raises(RuntimeError, match="HẾT LƯỢT GIỌNG"):
        SL.render(lab, out, voice="gemini:Ludo@kol", shorts=False)
    assert order == ["giong", "cham"]
    assert (out / "hinh-long.json").exists()


def test_doc_truoc_loi_van_cham_tiep(monkeypatch, tmp_path):
    lab = tmp_path / "lab"
    lab.mkdir()
    (lab / "plan.json").write_text(json.dumps({"title": "t", "lines": [{"text": "a"}]}), encoding="utf-8")
    story = {"lines": [{"text": "a", "shots": []}]}
    order = []
    monkeypatch.setattr(SL, "direct_long", lambda plan, ask: (story, []))

    def pre(*a, **k):
        raise RuntimeError("hết lượt")

    monkeypatch.setattr(SL.S, "prevoice", pre)
    monkeypatch.setattr(RV, "review", lambda plan, st, wide, out: order.append("cham") or st)
    monkeypatch.setattr(RV, "summary", lambda st: "")
    monkeypatch.setattr(RV, "gate", lambda st: (True, ""))
    monkeypatch.setattr(SL.S, "render", lambda *a, **k: (_ for _ in ()).throw(RuntimeError("hết lượt")))
    with pytest.raises(RuntimeError):
        SL.render(lab, tmp_path / "out", voice="gemini:Ludo@kol", shorts=False)
    assert order == ["cham"]
