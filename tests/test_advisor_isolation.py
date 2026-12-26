"""Trọng 26/12: "bot cố vấn dài và short là tách biệt đừng học nhầm ông này cắm ông nọ nhé", "đây là 2 cố vấn độc lập".
Phần bot Short (test chung 2 bot ở test_advisor_tach_biet.py): mục 5 sổ tay và lệnh đo chỉ có Short."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import short_advisor as SA  # noqa: E402


def test_short_playbook_has_no_long_video_results():
    pb = SA.PLAYBOOK.read_text(encoding="utf-8")
    sec5 = pb[pb.index("## 5."):]
    assert "video dài" not in sec5.lower().replace("cắt từ video dài", "")


def test_advisor_ids_skip_long_video_plans(tmp_path, monkeypatch):
    (tmp_path / "long.json").write_text(json.dumps({"tag": "long", "advisor_cut": True, "youtube": {"item": "long"}}))
    (tmp_path / "long.state.json").write_text(json.dumps({"yt_id": "LLL"}))
    (tmp_path / "s.json").write_text(json.dumps({"tag": "s", "advisor_cut": True, "youtube": {"item": "short1"}}))
    (tmp_path / "s.state.json").write_text(json.dumps({"yt_id": "SSS"}))
    monkeypatch.setattr(SA, "POSTS", tmp_path)
    assert SA.advisor_ids() == {"SSS": "s"}
