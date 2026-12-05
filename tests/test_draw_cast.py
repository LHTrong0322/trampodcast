"""Trọng 03/12: vẽ thư viện nhân vật bằng Codex. Kiểm danh sách việc cần vẽ và bước xoá nền (không gọi Codex)."""
from PIL import Image

import draw_cast as DC


def _cast(d):
    return {"characters": {"x": {"dir": str(d), "desc": "a penguin", "poses": {"neutral": "stand", "cry": "cry"}}},
            "backgrounds": {}}


def test_chi_ve_anh_con_thieu_va_anh_ve_lai(tmp_path):
    (tmp_path / "neutral.png").write_bytes(b"x")
    assert [j["id"] for j in DC.jobs(_cast(tmp_path), {"x"})] == ["x/reference"]   # 05/12: nhân vật mới vẽ mẫu gốc trước
    (tmp_path / "reference.png").write_bytes(b"x")
    assert [j["id"] for j in DC.jobs(_cast(tmp_path), {"x"})] == ["x/cry"]
    assert [j["id"] for j in DC.jobs(_cast(tmp_path), {"x"}, {"x/neutral"})] == ["x/neutral", "x/cry"]


def test_xoa_nen_phang_giu_nhan_vat(tmp_path):
    p = tmp_path / "a.png"
    im = Image.new("RGB", (60, 60), (200, 200, 200))
    for x in range(20, 40):
        for y in range(20, 40):
            im.putpixel((x, y), (10, 10, 10))
    im.save(p)
    assert DC.clear_background(p)
    out = Image.open(p)
    assert out.getpixel((0, 0))[3] == 0 and out.getpixel((30, 30))[3] == 255
    assert not DC.clear_background(p)   # đã trong suốt thì thôi
