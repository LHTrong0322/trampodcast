"""Trọng 26/12: "bot cố vấn dài và short là tách biệt đừng học nhầm ông này cắm ông nọ nhé", "đây là 2 cố vấn độc lập".
Test chặn: 2 bot không import nhau, sổ tay, dữ liệu đo, bài học lưu ở 2 thư mục riêng, workflow mỗi bot chỉ ghi thư mục của mình,
bot video dài không đo Short (video từ 3 phút trở xuống)."""
import re
from pathlib import Path

import long_advisor as LA
import short_advisor as SA

ROOT = Path(__file__).resolve().parents[1]


def _imports(path: str) -> set[str]:
    src = (ROOT / path).read_text(encoding="utf-8")
    return set(re.findall(r"^\s*(?:import|from)\s+([\w.]+)", src, flags=re.M))


def test_hai_bot_khong_import_nhau():
    assert "short_advisor" not in _imports("long_advisor.py")
    assert "long_advisor" not in _imports("short_advisor.py")
    # ống gọi Gemini chung không được giữ kiến thức hay dữ liệu của bot nào
    shared = _imports("advisor_gemini.py")
    assert not shared & {"long_advisor", "short_advisor"}
    assert "PLAYBOOK" not in (ROOT / "advisor_gemini.py").read_text(encoding="utf-8")


def test_so_tay_va_du_lieu_o_hai_thu_muc_rieng():
    long_dir, short_dir = LA.CO_VAN.resolve(), SA.CO_VAN.resolve()
    assert long_dir != short_dir
    assert long_dir not in short_dir.parents and short_dir not in long_dir.parents
    for f in (LA.PLAYBOOK, LA.RESEARCH, LA.TRACK, LA.STUDY_DIR, LA.POST_DIR):
        assert long_dir in Path(f).resolve().parents or Path(f).resolve() == long_dir
    for f in (SA.PLAYBOOK, SA.RESEARCH):
        assert short_dir in Path(f).resolve().parents
    # sổ tay video dài không trỏ sang kho của bot Short và ngược lại
    assert "short-cuts/_co-van" not in LA.playbook()
    assert "long-advisor" not in SA.PLAYBOOK.read_text(encoding="utf-8")


def test_workflow_moi_bot_chi_ghi_thu_muc_cua_minh():
    lw = (ROOT / ".github/workflows/long-advisor.yml").read_text(encoding="utf-8")
    sw = (ROOT / ".github/workflows/short-advisor.yml").read_text(encoding="utf-8")
    adds_l = re.findall(r"git add (\S+)", lw)
    adds_s = re.findall(r"git add (\S+)", sw)
    assert adds_l and all(a.startswith("scripts/long-advisor") for a in adds_l)
    assert adds_s and all(a.startswith("scripts/short-cuts/_co-van") for a in adds_s)
    assert "short_advisor" not in lw and "long_advisor" not in sw


def test_bot_video_dai_khong_luu_short(tmp_path, monkeypatch):
    monkeypatch.setattr(LA, "RESEARCH", tmp_path / "research.json")
    monkeypatch.setattr(LA, "TRACK", tmp_path / "theo-doi.json")
    LA.track("dai1", "video dài")
    LA.save_results([{"id": "short1", "mark": "48h", "avg_pct": 80.0, "seconds": 50}])
    assert LA._db()["own"] == {}
    src = (ROOT / "long_advisor.py").read_text(encoding="utf-8")
    assert "if secs <= 180:" in src   # measure bỏ mọi video từ 3 phút trở xuống (Short)
