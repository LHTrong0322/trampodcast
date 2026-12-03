"""Trọng 03/12: khuôn video đối thoại. Máy kiểm luật khuôn (không dùng AI) và tính mốc thời gian cảnh."""
import json
from pathlib import Path

import dialogue as D

CAST = D.load_cast()
BUFFETT = json.loads((D.ROOT / "scripts" / "buffett-tribute-dialogue.json").read_text(encoding="utf-8"))


def _plan(*lines):
    return {"lines": list(lines)}


def test_kich_ban_buffett_dat_luat_khuon():
    err, _ = D.validate(BUFFETT, CAST)
    assert err == []


def test_cau_dau_phai_la_thoai_nhan_vat():
    err, _ = D.validate(_plan({"scene": "teach", "speaker": "penguin", "text": "Hôm nay mình nói về Buffett."}), CAST)
    assert any("câu 1" in e for e in err)


def test_bat_loi_cau_dai_gach_dai_va_nguoi_la():
    long = " ".join(["chữ"] * 40)
    err, _ = D.validate(_plan(
        {"scene": "skit", "speaker": "fomo", "text": long},
        {"scene": "skit", "speaker": "ai_do", "text": "Ai đây?"},
        {"scene": "skit", "speaker": "fomo", "text": "Giá sập — em hoảng."},
        {"scene": "versus", "speaker": "fomo", "text": "So nè.", "left": {"id": "fomo"}},
        {"scene": "bignum", "speaker": "penguin", "text": "Số to."},
        {"scene": "slide", "speaker": "penguin", "text": "Cảnh lạ."},
    ), CAST)
    text = " | ".join(err)
    for want in ("tối đa", "không có trong dàn", "gạch ngang dài", "thiếu 'left' hoặc 'right'", "thiếu 'value'", "kiểu cảnh 'slide'"):
        assert want in text, want


def test_canh_bao_mot_nguoi_noi_qua_lau():
    line = {"scene": "teach", "speaker": "penguin", "text": "Một hai ba bốn năm sáu bảy tám chín mười mười một mười hai."}
    _, warn = D.validate(_plan({"scene": "skit", "speaker": "fomo", "text": "Hả?"}, line, line, line), CAST)
    assert any("nói liền" in w for w in warn)


def test_moc_thoi_gian_lien_mach_va_khung_duyet():
    props = D.build_props(BUFFETT, CAST, durs=[3.0] * len(BUFFETT["lines"]))
    sc = props["scenes"]
    assert props["comp"] == "Dialogue"
    for a, b in zip(sc, sc[1:]):
        assert abs(a["start"] + a["dur"] - b["start"]) < 0.01
    assert props["duration"] >= sc[-1]["start"] + sc[-1]["dur"]
    ts = D.still_times(props)
    assert len(ts) == 6 and ts == sorted(ts)


def test_moc_chu_nam_trong_cau():
    ws = D.word_times("Bình tĩnh nào anh em", 2.0)
    assert len(ws) == 5 and ws[0]["s"] == 0 and ws[-1]["e"] <= 2.0


def test_thieu_tu_the_thi_lui_ve_neutral(tmp_path):
    (tmp_path / "neutral.png").write_bytes(b"x")
    cast = {"characters": {"x": {"dir": str(tmp_path)}}}
    f, name = D.pose_file(cast, "x", "khong_co")
    assert name == "neutral" and f == tmp_path / "neutral.png"


def test_tieu_pham_noi_tiep_giu_cho_dung_va_mo_dan_tu_the():
    plan = _plan(
        {"scene": "skit", "bg": "wood_room", "speaker": "fomo", "pose": "ask", "text": "Hỏi nè?", "with": [{"id": "buffett", "pose": "neutral"}]},
        {"scene": "skit", "bg": "wood_room", "speaker": "buffett", "pose": "laugh", "text": "Trả lời nè.", "with": [{"id": "fomo", "pose": "think"}]},
        {"scene": "teach", "speaker": "penguin", "text": "Giảng nè."})
    sc = D.build_props(plan, CAST)["scenes"]
    assert not sc[0].get("cont")                                   # câu 1: nhảy vào khung
    assert sc[1]["cont"] and sc[1]["speakerRight"]                # câu 2: cụ nói nhưng vẫn đứng bên phải như câu 1
    assert sc[1]["speaker"]["prev"].endswith("buffett/neutral.png")   # tư thế cũ mờ dần sang tư thế mới
    assert not sc[2].get("cont")                                   # đổi kiểu cảnh thì vào lại bình thường


def test_an_nhan_fomo():
    assert D.actor(CAST, "fomo")["name"] == ""
    assert D.actor(CAST, "buffett")["name"] == "Cụ Buffett"
