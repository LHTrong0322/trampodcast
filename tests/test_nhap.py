"""Bản nháp giọng free: khung nháp chỉ dùng lại khi kịch bản chưa sửa (Trọng 07/12/2026)."""
import json

import nhap


def test_save_load_and_stale(tmp_path, monkeypatch):
    monkeypatch.setattr(nhap, "ROOT", tmp_path / "drafts")
    script = tmp_path / "x-approved.json"
    script.write_text('{"sections": [1]}', encoding="utf-8")
    out = tmp_path / "out"
    out.mkdir()
    (out / "hinh-long.json").write_text(json.dumps({"lines": [{"text": "a"}], "marks": [[0, "Mở"]]}), encoding="utf-8")
    (out / "hinh-short1.json").write_text(json.dumps({"lines": [{"text": "b"}]}), encoding="utf-8")
    assert nhap.load(script)[0] is None
    nhap.save(script, out, "long")
    preset, _ = nhap.load(script)
    assert preset["lines"][0]["text"] == "a"
    assert preset["marks"] == [[0, "Mở"]]
    assert preset["shorts"]["1"]["lines"][0]["text"] == "b"
    script.write_text('{"sections": [2]}', encoding="utf-8")   # sửa lời sau khi nháp
    preset, why = nhap.load(script)
    assert preset is None and "đã sửa" in why
