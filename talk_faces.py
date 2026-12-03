"""Trọng 03/12: ảnh miệng mở / mắt nhắm cho hoạt hình giới hạn (khuôn đối thoại).

Codex vẽ lại cả tư thế với miệng mở (hoặc mắt nhắm), nhưng AI hay làm nhân vật xê dịch, đổi nét vài điểm ảnh:
ghép thẳng vào video sẽ bị nhấp nháy. Nên máy:
  1. căn ảnh vẽ lại cho khớp ảnh gốc (cỡ + vị trí),
  2. tìm vùng khác nhau lớn nhất ở phần đầu (chính là miệng hoặc mắt),
  3. CHỈ dán vùng đó lên ảnh gốc, viền mờ cho liền. Vùng khác quá lớn = AI vẽ lệch, từ chối để vẽ lại.

    python talk_faces.py <ảnh gốc.png> <ảnh vẽ lại.png> <ảnh ra.png> [mouth|blink]
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

MAX_AREA = 0.16   # vùng dán lớn hơn 16% thân nhân vật thì coi là vẽ lệch


def _arr(im: Image.Image) -> np.ndarray:
    return np.asarray(im.convert("RGBA"), dtype=np.float32)


def solid_bbox(im: Image.Image, t: int = 128) -> tuple | None:
    """Khung chứa phần ĐẬM của nhân vật. getbbox() bắt cả điểm gần trong suốt (bóng mờ, viền nhiễu) nên đo cỡ sai."""
    a = np.asarray(im.convert("RGBA"))[..., 3] > t
    ys, xs = np.nonzero(a)
    if not len(xs):
        return None
    return int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1


def align(base: Image.Image, var: Image.Image) -> Image.Image:
    """Đưa ảnh vẽ lại về đúng cỡ và vị trí của ảnh gốc."""
    base, var = base.convert("RGBA"), var.convert("RGBA")
    bb, vb = solid_bbox(base), solid_bbox(var)
    if not bb or not vb:
        return var.resize(base.size)
    s0 = ((bb[2] - bb[0]) / (vb[2] - vb[0]) + (bb[3] - bb[1]) / (vb[3] - vb[1])) / 2
    A = _arr(base)
    body = A[..., 3] > 200
    best = None
    for ds in (0.98, 0.99, 1.0, 1.01, 1.02):
        s = s0 * ds
        v = var.resize((max(1, round(var.width * s)), max(1, round(var.height * s))), Image.LANCZOS)
        vbb = solid_bbox(v)
        ox0, oy0 = bb[0] - vbb[0], bb[3] - vbb[3]   # khớp mép trái và chân
        for dx in range(-8, 9, 2):
            for dy in range(-8, 9, 2):
                c = Image.new("RGBA", base.size, (0, 0, 0, 0))
                c.paste(v, (ox0 + dx, oy0 + dy), v)
                C = _arr(c)
                err = np.abs(C[..., :3] - A[..., :3])[body][::7].mean() + np.abs(C[..., 3] - A[..., 3])[::7, ::7].mean() * 0.5
                if best is None or err < best[0]:
                    best = (err, c)
    return best[1]


CELL = 12


def _largest_blob(m: np.ndarray, cell: int = CELL, fill: float = 0.15) -> list:
    """Cụm lớn nhất của mặt nạ m, tính trên lưới cell điểm ảnh (không cần scipy). Trả danh sách ô (y, x)."""
    b = _blobs(m, cell, fill)
    return b[0] if b else []


def _blobs(m: np.ndarray, cell: int = CELL, fill: float = 0.15) -> list:
    """Mọi cụm của mặt nạ m, lớn trước."""
    gh, gw = m.shape[0] // cell, m.shape[1] // cell
    grid = m[:gh * cell, :gw * cell].reshape(gh, cell, gw, cell).mean((1, 3)) > fill
    seen, comps = np.zeros_like(grid), []
    for y0 in range(gh):
        for x0 in range(gw):
            if grid[y0, x0] and not seen[y0, x0]:
                comp, st = [], [(y0, x0)]
                seen[y0, x0] = True
                while st:
                    y, x = st.pop()
                    comp.append((y, x))
                    for yy, xx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                        if 0 <= yy < gh and 0 <= xx < gw and grid[yy, xx] and not seen[yy, xx]:
                            seen[yy, xx] = True
                            st.append((yy, xx))
                comps.append(comp)
    return sorted(comps, key=len, reverse=True)


def beak_box(base: Image.Image) -> tuple | None:
    """Tìm mỏ (mảng cam lớn nhất ở 70% trên của thân; chân cũng cam nhưng nằm dưới)."""
    bb = solid_bbox(base)
    hsv = np.asarray(base.convert("RGB").convert("HSV")).astype(int)
    alpha = np.asarray(base.convert("RGBA"))[..., 3] > 128
    m = (hsv[..., 0] >= 12) & (hsv[..., 0] <= 40) & (hsv[..., 1] > 120) & (hsv[..., 2] > 150) & alpha
    m[bb[1] + int((bb[3] - bb[1]) * 0.7):] = False
    blobs = [b for b in _blobs(m, cell=4, fill=0.3) if len(b) >= 6]
    if not blobs:
        return None
    # 03/12: tia lấp lánh, giấy hoa, bàn chân cũng màu cam. Mỏ luôn nằm ngay dưới cặp kính xanh tráng gương,
    # nên ưu tiên mảng cam lớn nhất trong vùng ngay dưới kính.
    lens = (hsv[..., 0] >= 125) & (hsv[..., 0] <= 150) & (hsv[..., 1] > 150) & (hsv[..., 2] > 180) & alpha
    lens[bb[1] + int((bb[3] - bb[1]) * 0.7):] = False
    lb = _largest_blob(lens, cell=4, fill=0.3)
    if len(lb) >= 10:
        ly0, ly1 = min(c[0] for c in lb) * 4, (max(c[0] for c in lb) + 1) * 4
        lx0, lx1 = min(c[1] for c in lb) * 4, (max(c[1] for c in lb) + 1) * 4
        # 2 mắt kính là 2 cụm: lấy cả vùng kính bằng mọi điểm xanh quanh cụm lớn nhất
        ys, xs = np.nonzero(lens[max(0, ly0 - 40):ly1 + 40])
        if len(xs):
            lx0, lx1 = int(xs.min()), int(xs.max())
        near = []
        for b in blobs:
            cy = sum(c[0] for c in b) / len(b) * 4 + 2
            cx = sum(c[1] for c in b) / len(b) * 4 + 2
            wide = (max(c[1] for c in b) - min(c[1] for c in b) + 1) * 4
            if wide >= 24 and lx0 - 20 <= cx <= lx1 + 20 and ly0 <= cy <= ly1 + (ly1 - ly0) * 1.6:
                near.append(b)
        if near:
            # mảng sát mép dưới kính nhất là mỏ (đồng xu, tiền cầm tay nằm thấp hơn)
            blobs = sorted(near, key=lambda b: abs(min(c[0] for c in b) * 4 - ly1))
    blob = blobs[0]
    ys, xs = [c[0] for c in blob], [c[1] for c in blob]
    return min(xs) * 4, min(ys) * 4, (max(xs) + 1) * 4, (max(ys) + 1) * 4


def patch_mouth(base_path: Path, var_path: Path, out_path: Path) -> dict:
    """Miệng: dán đúng vùng quanh mỏ. Không dò "chỗ khác nhiều nhất" vì AI hay vẽ lại vệt phản chiếu trên kính,
    chỗ đó khác nhiều hơn cả cái mỏ (lỗi đã gặp 03/12: máy dán nhầm cái kính)."""
    base = Image.open(base_path).convert("RGBA")
    al = align(base, Image.open(var_path))
    bk = beak_box(base)
    if not bk:
        return {"ok": False, "why": "không tìm thấy mỏ màu cam ở ảnh gốc"}
    w, h = bk[2] - bk[0], bk[3] - bk[1]
    # mỏ há ra thì dài xuống dưới: lấy rộng hơn mỏ khép, phía dưới nhiều hơn phía trên
    box = (bk[0] - int(w * 0.45), bk[1] - int(h * 0.35), bk[2] + int(w * 0.45), bk[3] + int(h * 1.6))
    box = (max(0, box[0]), max(0, box[1]), min(base.width, box[2]), min(base.height, box[3]))
    # căn tinh tại chỗ: dịch ảnh vẽ lại vài điểm ảnh cho viền quanh mỏ khớp nhất (phần lõi mỏ được phép khác)
    A = _arr(base)
    ring = np.zeros(A.shape[:2], bool)
    p = 24
    ring[max(0, box[1] - p):box[3] + p, max(0, box[0] - p):box[2] + p] = True
    ring[box[1]:box[3], box[0]:box[2]] = False
    best = None
    for dx in range(-8, 9):
        for dy in range(-8, 9):
            c = Image.new("RGBA", base.size, (0, 0, 0, 0))
            c.paste(al, (dx, dy), al)
            err = np.abs(_arr(c) - A)[ring].mean()
            if best is None or err < best[0]:
                best = (err, c)
    al = best[1]
    # nới vùng dán theo chỗ khác thật quanh mỏ: miệng há gốc có thể dài gấp mấy lần mỏ khép
    # (03/12: bản mỏ khép còn sót vệt hồng dưới mỏ vì vùng dán ngắn hơn miệng há gốc)
    win = (max(0, bk[0] - int(w * 0.8)), max(0, bk[1] - int(h * 0.3)),
           min(base.width, bk[2] + int(w * 0.8)), min(base.height, bk[3] + int(h * 5)))
    dd = np.abs(_arr(al) - A)[win[1]:win[3], win[0]:win[2], :3].sum(-1) > 90
    ys, xs = np.nonzero(dd)
    if len(xs):
        blob = _largest_blob(dd, cell=4, fill=0.2)
        if blob:
            by0, by1 = min(c[0] for c in blob) * 4 + win[1], (max(c[0] for c in blob) + 1) * 4 + win[1]
            bx0, bx1 = min(c[1] for c in blob) * 4 + win[0], (max(c[1] for c in blob) + 1) * 4 + win[0]
            pw, ph = int((bx1 - bx0) * 0.25) + 8, int((by1 - by0) * 0.2) + 8
            box = (max(0, min(box[0], bx0 - pw)), max(0, min(box[1], by0 - ph)),
                   min(base.width, max(box[2], bx1 + pw)), min(base.height, max(box[3], by1 + ph)))
    # tỉ lệ điểm ảnh khác rõ trong vùng dán (miệng há thường nằm dưới mỏ khép, nên đo cả vùng, không chỉ khung mỏ)
    inner = float((np.abs(_arr(al) - A)[box[1]:box[3], box[0]:box[2], :3].sum(-1) > 120).mean())
    if inner < 0.06:
        return {"ok": False, "why": f"quanh mỏ gần như không đổi ({inner:.0%}), AI không vẽ miệng mở"}
    if best[0] > 25:
        return {"ok": False, "why": f"quanh mỏ lệch nhiều (sai số {best[0]:.0f}), AI vẽ lệch", "box": box}
    mask = Image.new("L", base.size, 0)
    ImageDraw.Draw(mask).ellipse(box, fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(4))
    Image.composite(al, base, mask).save(out_path)
    return {"ok": True, "box": box, "beak": bk, "ring_err": round(float(best[0]), 1), "inner": round(inner, 3)}


def patch(base_path: Path, var_path: Path, out_path: Path, kind: str = "mouth") -> dict:
    if kind == "mouth":
        return patch_mouth(base_path, var_path, out_path)
    base = Image.open(base_path).convert("RGBA")
    al = align(base, Image.open(var_path))
    A, B = _arr(base), _arr(al)
    diff = np.abs(B[..., :3] - A[..., :3]).sum(-1) + np.abs(B[..., 3] - A[..., 3]) * 2
    bb = solid_bbox(base)
    head = np.zeros_like(diff, dtype=bool)
    head[bb[1]:bb[1] + int((bb[3] - bb[1]) * 0.7), bb[0]:bb[2]] = True   # miệng, mắt nằm ở 70% trên của thân
    d = Image.fromarray(np.clip(diff * head / 3, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(4))
    m = np.asarray(d) > 40
    best = _largest_blob(m)
    if not best:
        return {"ok": False, "why": "không thấy chỗ nào khác (AI không đổi miệng/mắt)"}
    ys, xs = [c[0] for c in best], [c[1] for c in best]
    pad = 14
    box = (max(0, min(xs) * CELL - pad), max(0, min(ys) * CELL - pad),
           min(base.width, (max(xs) + 1) * CELL + pad), min(base.height, (max(ys) + 1) * CELL + pad))
    area = (box[2] - box[0]) * (box[3] - box[1]) / ((bb[2] - bb[0]) * (bb[3] - bb[1]))
    if area > MAX_AREA:
        return {"ok": False, "why": f"vùng khác quá lớn ({area:.0%} thân), AI vẽ lệch", "box": box}
    mask = Image.new("L", base.size, 0)
    ImageDraw.Draw(mask).ellipse(box, fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(5))
    out = Image.composite(al, base, mask)
    out.save(out_path)
    return {"ok": True, "box": box, "area": round(area, 3)}


if __name__ == "__main__":
    kind = sys.argv[4] if len(sys.argv) > 4 else ("blink" if "blink" in sys.argv[3] else "mouth")
    print(patch(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), kind))
