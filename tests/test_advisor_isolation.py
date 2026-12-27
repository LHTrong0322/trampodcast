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


def test_each_channel_has_its_own_store():
    for key in SA.CHANNELS:
        SA.set_channel(key)
        assert SA.PLAYBOOK.parent.name == key and SA.RESEARCH.parent.name == key
    SA.set_channel(None)
    assert SA.PLAYBOOK.exists() and SA.CHANNEL == SA.DEFAULT_CHANNEL


def test_unknown_channel_stops():
    import pytest
    with pytest.raises(SystemExit):
        SA.set_channel("kenh-la")
    SA.set_channel(None)


def test_research_only_same_market():
    SA.set_channel("smart-penguin-insights")
    assert SA.same_market({"title": "Bà bán xôi lãi 30 triệu", "country": "VN", "lang": "vi"})
    assert not SA.same_market({"title": "Index Funds Explained", "country": "IN", "lang": "en"})
    assert not SA.same_market({"title": "Raat 12 Baje Momo Bechkar 3 Guna Kamai", "country": "", "lang": ""})
    assert not SA.same_market({"title": "Job vs Business", "country": "US", "lang": ""})


def test_measure_only_own_channel(tmp_path, monkeypatch):
    (tmp_path / "a.json").write_text(json.dumps({"advisor_cut": True, "youtube": {"item": "short1"}}))
    (tmp_path / "a.state.json").write_text(json.dumps({"yt_id": "AAA"}))
    (tmp_path / "b.json").write_text(json.dumps({"advisor_cut": True, "channel": "kenh-khac", "youtube": {"item": "short1"}}))
    (tmp_path / "b.state.json").write_text(json.dumps({"yt_id": "BBB"}))
    monkeypatch.setattr(SA, "POSTS", tmp_path)
    assert set(SA.advisor_ids("smart-penguin-insights")) == {"AAA"}
    assert set(SA.advisor_ids("kenh-khac")) == {"BBB"}


def test_research_groups_by_source_and_no_guessed_results(tmp_path, monkeypatch):
    SA.set_channel(None)
    monkeypatch.setattr(SA, "PLAYBOOK", tmp_path / "playbook.md")
    monkeypatch.setattr(SA, "RESEARCH", tmp_path / "research.json")
    monkeypatch.setattr(SA, "advisor_ids", lambda channel=None: {})
    SA.PLAYBOOK.write_text("# Sổ tay\n\n## 1. Nền\nx\n", encoding="utf-8")
    cands = [{"id": "v1", "title": "Bà Ba lãi 31 triệu", "channel": "Kênh A", "channel_id": "UCA", "country": "VN", "views": 1, "seconds": 30},
             {"id": "v2", "title": "Cô Tư bán bánh mì", "channel": "Kênh B", "channel_id": "UCB", "country": "VN", "views": 1, "seconds": 30}]
    seen = {}

    def ask(prompt):
        seen["p"] = prompt
        return {"muc_4_5": "## 4. Mẫu\n### 4a. Theo từng kênh nguồn\n- Kênh A: mở bằng số\n## 5. Kết quả\nbịa 90% ở lại"}
    notes, ok = SA.research(2, watch=lambda u, p: {"dang_mo": "so_nguoc_doi"}, ask=ask, find=lambda n: cands)
    assert ok and '"UCA"' in seen["p"] and '"UCB"' in seen["p"]
    pb = SA.PLAYBOOK.read_text(encoding="utf-8")
    assert "bịa 90%" not in pb and "chưa có số đo" in pb
