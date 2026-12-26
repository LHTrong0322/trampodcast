"""Trọng 26/12: Short và ảnh bìa phải hiển thị đủ trên điện thoại thật (lưới kênh, giao diện YouTube Shorts, TikTok, Reels)."""
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import phone_preview as P  # noqa: E402
import short_cut as S  # noqa: E402


def test_short_layout_outside_app_ui():
    assert P.safe_issues(S.short_layout_boxes()) == []


def test_old_layout_was_caught():
    old = {"logo kênh": (260, 1528, 820, 1592), "nhãn phần": (300, 150, 780, 212), "phụ đề": (70, 1320, 1010, 1415)}
    bad = P.safe_issues(old)
    assert any("logo" in b for b in bad) and any("nhãn phần" in b for b in bad) and any("cột nút" in b for b in bad)


def _cover(tmp, cv, art_h=810):
    brand = S.make_brand(tmp / "brand.png", S.ROOT / "assets/kit/props/pudgy_v_wizard.png")
    art = Image.new("RGB", (1080, art_h), (90, 120, 160))
    out = S.make_cover(1, cv, art, brand, tmp / "c.jpg")
    return Image.open(out), S.make_cover.boxes


def test_cover_inside_square_core(tmp_path):
    for cv in ({"white": "VỐN 15 TRIỆU", "yellow": "LÃI 31 TRIỆU/THÁNG", "label": "LÃI KHỦNG"},
               {"white": "", "yellow": "TRỤ ĐƯỢC\nBAO LÂU?", "label": "CẢNH BÁO\nCHO NGƯỜI MỚI"},
               {"white": "MỘT DÒNG RẤT RẤT DÀI ĐỂ THỬ CHỮ", "yellow": "VÀNG CŨNG DÀI KHÔNG KÉM", "label": "SO SÁNH"}):
        for h in (810, 608):
            im, boxes = _cover(tmp_path, cv, h)
            assert im.size == (1080, 1920)
            assert P.cover_issues(boxes) == [], (cv, h, boxes)


def test_cover_frame_fill_L_not_stretched(tmp_path, monkeypatch):
    monkeypatch.setattr(S, "_grab", lambda v, t, tmp: Image.new("RGB", (1920, 1080), "white"))
    im = S.cover_frame("L10:240", 1, tmp_path, "x", tmp_path / "v.mp4", tmp_path, aspect="fill")
    assert im.size == (1080, 810)


def test_preview_sheet(tmp_path):
    im, _ = _cover(tmp_path, {"white": "A", "yellow": "B", "label": "C"})
    out = P.preview_covers([tmp_path / "c.jpg"] * 3, tmp_path / "grid.jpg")
    assert Image.open(out).width > 1000
