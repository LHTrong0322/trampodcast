"""Trọng 22/12: video dài từ video sau thêm câu "Yêu quý các bạn..." ngay sau câu CTA; video cũ ghi outro_love false."""
import json
from pathlib import Path

import board_long as BL
import nhap

ROOT = Path(__file__).resolve().parents[1]


def test_new_video_gets_cta_then_love():
    plan = BL.finish_outro({"outro": "Cảm ơn mọi người."})
    assert plan["outro"].endswith(BL.CTA + " " + BL.LOVE)
    last = BL.spoken_lines(plan)[-1]["text"]
    assert last.startswith("Nếu bạn thấy video này") and last.endswith("Yêu quý các bạn.")   # đọc liền với câu CTA
    assert BL.finish_outro(dict(plan))["outro"] == plan["outro"]   # gọi lại không nối thêm


def test_old_videos_keep_outro():
    plan = BL.finish_outro({"outro": "Kết.", "outro_love": False})
    assert BL.LOVE not in plan["outro"] and plan["outro"].endswith(BL.CTA)
    for name in ("trump-ty-phu-v2-approved", "7-bi-quyet-nguoi-nhat-approved", "anthropic-ipo-approved",
                 "kinh-doanh-nho-vs-luong-approved", "trump-ty-phu-approved"):
        d = json.loads((ROOT / "scripts" / f"{name}.json").read_text(encoding="utf-8"))
        assert d["outro_love"] is False


def test_flag_does_not_break_storyboard_approval(tmp_path):
    a = tmp_path / "a.json"
    b = tmp_path / "b.json"
    a.write_text(json.dumps({"hook": "x", "outro": "y"}), encoding="utf-8")
    b.write_text(json.dumps({"hook": "x", "outro": "y", "outro_love": False}), encoding="utf-8")
    assert nhap.fingerprint(a) == nhap.fingerprint(b)
