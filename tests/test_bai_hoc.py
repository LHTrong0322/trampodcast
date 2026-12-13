"""Sổ bài học bot đạo diễn (Trọng 13/12): ghi lỗi vòng 0, đạo diễn đọc lỗi lặp lại, gộp về main không ghi đè."""
import json

import bai_hoc as BH


def _story(issues, aud=()):
    return {"title": "X", "review": {"history": [{"round": 0, "avg": 6.0,
            "low": [{"k": i, "score": 5, "issue": m} for i, m in enumerate(issues)], "aud": list(aud)}]},
            "audience_review": {"hook_3s": 7}}


def test_record_and_note(tmp_path, monkeypatch):
    f = tmp_path / "bh.json"
    monkeypatch.setattr(BH, "FILE", f)
    monkeypatch.setenv("GITHUB_RUN_ID", "1")
    BH.record(_story(["Câu 3: thiếu logo NVDA", "câu 7: thiếu logo NVDA; Ảnh set_a lặp quá 3 lần trong video"], ["hình nhạt"]))
    d = json.loads(f.read_text(encoding="utf-8"))
    msgs = dict((m, n) for m, n in d["runs"][0]["loi_khung"])
    assert msgs["thiếu logo NVDA"] == 2   # bỏ số câu để đếm chung
    assert "Dùng 1 ảnh/phông quá 3 lần trong video" in msgs   # bỏ tên ảnh
    monkeypatch.setenv("GITHUB_RUN_ID", "2")
    BH.record(_story(["thiếu logo NVDA"]))
    n = BH.note()
    assert "BÀI HỌC TỪ CÁC VIDEO TRƯỚC" in n and "thiếu logo NVDA (lặp ở 2 lượt)" in n
    d = json.loads(f.read_text(encoding="utf-8"))
    d["bo_qua"] = ["logo"]
    f.write_text(json.dumps(d), encoding="utf-8")
    assert "logo" not in BH.note()


def test_no_round0_no_record(tmp_path, monkeypatch):
    monkeypatch.setattr(BH, "FILE", tmp_path / "bh.json")
    assert BH.record({"review": {}}) is None
    assert BH.note() == ""


def test_sync_merges_without_overwrite(tmp_path, monkeypatch):
    f = tmp_path / "mine.json"
    f.write_text(json.dumps({"runs": [{"id": "a"}, {"id": "b"}]}), encoding="utf-8")
    monkeypatch.setattr(BH, "FILE", f)
    main = tmp_path / "main"
    (main / "qc").mkdir(parents=True)
    (main / "qc" / "mine.json").write_text(json.dumps({"runs": [{"id": "a"}, {"id": "c"}]}), encoding="utf-8")
    assert BH.sync(main)
    got = [r["id"] for r in json.loads((main / "qc" / "mine.json").read_text(encoding="utf-8"))["runs"]]
    assert got == ["a", "c", "b"]
    assert not BH.sync(main)


def test_seed_file_loads():
    assert "BÀI HỌC" in BH.note()
