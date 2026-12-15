"""Trọng 15/12 ("thi thoảng bị lỗi"): nét đen lơ lửng tách khỏi đầu penguin khi đầu chạm mép trên ảnh.
Mô phỏng feDisplacementMap của khuôn RigTest: vùng lọc rộng hơn ảnh 10% mỗi phía, ngoài ảnh dịch chuyển phủ tới thì
đọc màu đen trong suốt. Ảnh dịch chuyển phải phủ cả lề (pad) để phía trên đầu không bị chép thành nét rời."""
import numpy as np

import rig_detect
import rig_test


def _apply(img, mp, pad, scale, margin):
    H, W = img.shape
    fh, fw = mp.shape[:2]
    ys, xs = np.mgrid[-margin:H + margin, -margin:W + margin]
    mx = ((xs + pad * W) / (W * (1 + 2 * pad)) * fw).astype(int)
    my = ((ys + pad * H) / (H * (1 + 2 * pad)) * fh).astype(int)
    inside = (mx >= 0) & (mx < fw) & (my >= 0) & (my < fh)
    R = np.where(inside, mp[np.clip(my, 0, fh - 1), np.clip(mx, 0, fw - 1), 0], 0.0)
    G = np.where(inside, mp[np.clip(my, 0, fh - 1), np.clip(mx, 0, fw - 1), 1], 0.0)
    sx = np.round(xs + scale * (R - 0.5)).astype(int)
    sy = np.round(ys + scale * (G - 0.5)).astype(int)
    ok = (sx >= 0) & (sx < W) & (sy >= 0) & (sy < H)
    out = np.zeros(xs.shape)
    out[ok] = img[sy[ok], sx[ok]]
    return out


def _runs(col):
    on = np.flatnonzero(col > 0.5)
    return 0 if on.size == 0 else 1 + int(np.sum(np.diff(on) > 1))


def _case(pad, tmp_path):
    W = H = 400
    yy, xx = np.mgrid[0:H, 0:W]
    r = np.hypot(xx - 200, (yy - 150) * 1.0)
    img = ((r > 140) & (r < 152)).astype(float)   # viền đầu tròn, đỉnh chạm sát mép trên ảnh
    head = rig_detect.head_from_eyes(200, 150, 110, W, H)
    M = rig_detect.warp_map(head, W, H, tmp_path / "m.png", pad=pad)
    from PIL import Image
    mp = np.asarray(Image.open(tmp_path / "m.png").convert("RGB")).astype(float) / 255
    margin = int(0.1 * H)
    worst = 0
    for deg in (-5, -3, 3, 5):
        out = _apply(img, mp, pad, 2 * M * np.deg2rad(deg), margin)
        worst = max(worst, max(_runs(out[: margin + 40, c]) for c in range(margin + 150, margin + 250)))
    return worst


def test_co_le_thi_khong_co_net_roi_tren_dau(tmp_path):
    assert _case(rig_test.MAP_PAD, tmp_path) == 1


def test_khong_le_thi_tai_hien_loi_cu(tmp_path):
    assert _case(0.0, tmp_path) >= 2


def test_khuon_dung_le_bang_vung_loc():
    src = open("remotion/src/RigTest.tsx", encoding="utf-8").read()
    assert "rig.pad" in src and "x={-w * 0.1}" in src and rig_test.MAP_PAD == 0.1
