"""Tự dựng "con rối 2D" từ 1 ảnh Pudgy phẳng (Trọng 14/12: nhân vật lắc như tờ giấy là không ổn, muốn nhân vật sống).

Ảnh nhân vật trong kho là 1 lớp phẳng. File này đọc ảnh, tìm:
- mắt: hình bầu dục tối màu nằm trong vùng mặt trắng (bỏ qua kính đen, khung kính mảnh),
- mỏ: mảng cam vàng giữa 2 mắt, phía dưới,
- màu da mặt quanh mắt (để vẽ mí mắt khi chớp),
- đường cổ: dưới mỏ một đoạn, để tách đầu xoay nhẹ quanh cổ như rối thật.
Kết quả là toạ độ tỉ lệ (0..1 theo khung ảnh) cho khuôn Remotion RigTest.tsx vẽ mí mắt, đầu nghiêng.
Không sửa ảnh gốc, không cần mạng, không tốn credit.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi


def _faces(rgb: np.ndarray, alpha: np.ndarray) -> list[np.ndarray]:
    """Các vùng mặt trắng ngà (đã lấp lỗ mắt, mỏ), lớn đủ để là 1 khuôn mặt."""
    r, g, b = rgb[..., 0].astype(int), rgb[..., 1].astype(int), rgb[..., 2].astype(int)
    mx, mn = np.maximum(np.maximum(r, g), b), np.minimum(np.minimum(r, g), b)
    white = (alpha > 200) & (mn > 200) & (mx - mn < 40)
    white = ndi.binary_opening(white, iterations=2)
    # gọng kính, nét mi cắt mặt thành nhiều mảnh: hàn các mảnh lại (nét viền dày dưới khoảng 12 px)
    white = ndi.binary_closing(white, structure=np.ones((3, 3)), iterations=6)
    lab, n = ndi.label(white)
    out = []
    h, w = alpha.shape
    for i in range(1, n + 1):
        m = lab == i
        if m.sum() < h * w * 0.01:
            continue
        out.append(ndi.binary_fill_holes(ndi.binary_closing(m, iterations=6)))
    return out


def _eyes_in(face: np.ndarray, rgb: np.ndarray, alpha: np.ndarray) -> list[dict]:
    lum = rgb.astype(int).mean(-1)
    dark = face & (lum < 95) & (alpha > 200)
    eyes = _eye_pair(face, dark)
    if not eyes:
        # 17/12 (bà Ba bán cơm sườn): kính tròn gọng dày dính liền vào mắt thành 1 mảng thưa, lượt đầu bỏ sót.
        # Gọt nét mảnh (gọng kính, nét viền) bằng mở hình đĩa bán kính 3 px rồi dò lại. Nhân vật đã dò được ở lượt đầu không đổi.
        yy, xx = np.ogrid[-3:4, -3:4]
        eyes = _eye_pair(face, ndi.binary_opening(dark, structure=(xx * xx + yy * yy) <= 9))
    return eyes


def _eye_pair(face: np.ndarray, dark: np.ndarray) -> list[dict]:
    ys, xs = np.nonzero(face)
    fh = ys.max() - ys.min() + 1
    lab, n = ndi.label(dark)
    cands = []
    for i, sl in enumerate(ndi.find_objects(lab), start=1):
        m = lab[sl] == i
        a = int(m.sum())
        hh, ww = m.shape
        if a < 25 or hh < 6 or ww < 4:
            continue
        fill = a / (hh * ww)
        asp = hh / ww
        if fill < 0.5 or not 0.7 <= asp <= 2.6:   # khung kính, nét viền mảnh thì loại
            continue
        if hh > fh * 0.35:
            continue
        # mắt có chấm trắng phản quang hoặc đặc tối: đều nhận
        cy, cx = sl[0].start + hh / 2, sl[1].start + ww / 2
        cands.append({"cx": cx, "cy": cy, "w": ww, "h": hh, "a": a})
    # ghép cặp: 2 ứng viên gần cùng độ cao, cùng cỡ
    best, score = None, 1e9
    for i in range(len(cands)):
        for j in range(i + 1, len(cands)):
            p, q = cands[i], cands[j]
            dy = abs(p["cy"] - q["cy"])
            ra = max(p["a"], q["a"]) / max(1, min(p["a"], q["a"]))
            dx = abs(p["cx"] - q["cx"])
            if dy > max(p["h"], q["h"]) * 0.6 or ra > 1.8 or dx < max(p["w"], q["w"]) * 1.5:
                continue
            s = dy + (ra - 1) * 20 - (p["a"] + q["a"]) * 0.01
            if s < score:
                best, score = (p, q), s
    return sorted(best, key=lambda e: e["cx"]) if best else []


def _beak(face: np.ndarray, rgb: np.ndarray, eyes: list[dict]) -> dict | None:
    r, g, b = rgb[..., 0].astype(int), rgb[..., 1].astype(int), rgb[..., 2].astype(int)
    orange = face & (r > 200) & (g > 110) & (g < 215) & (b < 120) & (r - b > 110)
    if eyes:
        x0 = min(e["cx"] for e in eyes)
        x1 = max(e["cx"] for e in eyes)
        y0 = min(e["cy"] for e in eyes)
        box = np.zeros_like(orange)
        box[int(y0):, int(x0):int(x1) + 1] = True
        orange &= box
    lab, n = ndi.label(orange)
    if not n:
        return None
    sizes = ndi.sum(orange, lab, range(1, n + 1))
    k = int(np.argmax(sizes)) + 1
    sl = ndi.find_objects(lab)[k - 1]
    return {"x": sl[1].start, "y": sl[0].start, "w": sl[1].stop - sl[1].start, "h": sl[0].stop - sl[0].start}


def _lid_color(rgb: np.ndarray, face: np.ndarray, e: dict) -> str:
    y0, y1 = int(e["cy"] - e["h"] * 1.3), int(e["cy"] - e["h"] * 0.6)
    x0, x1 = int(e["cx"] - e["w"]), int(e["cx"] + e["w"])
    y0, x0 = max(0, y0), max(0, x0)
    patch = rgb[y0:y1, x0:x1][face[y0:y1, x0:x1]]
    if len(patch) < 5:
        patch = rgb[face]
    c = np.median(patch, axis=0).astype(int)
    return "#%02x%02x%02x" % tuple(c)


def rig(path: Path) -> dict:
    im = Image.open(path).convert("RGBA")
    a = np.asarray(im)
    rgb, alpha = a[..., :3], a[..., 3]
    H, W = alpha.shape
    faces = []
    for face in _faces(rgb, alpha):
        eyes = _eyes_in(face, rgb, alpha)
        if not eyes:
            continue
        bk = _beak(face, rgb, eyes)
        ys, xs = np.nonzero(face)
        faces.append({
            "eyes": [{"x": e["cx"] / W, "y": e["cy"] / H, "w": e["w"] / W, "h": e["h"] / H,
                      "lid": _lid_color(rgb, face, e)} for e in eyes],
            "beak": ({"x": bk["x"] / W, "y": bk["y"] / H, "w": bk["w"] / W, "h": bk["h"] / H} if bk else None),
            "face": {"x0": xs.min() / W, "x1": xs.max() / W, "y0": ys.min() / H, "y1": ys.max() / H},
        })
    faces.sort(key=lambda f: f["face"]["x0"])
    out = {"w": W, "h": H, "faces": faces, "head": None}
    if len(faces) == 1 and len(faces[0]["eyes"]) == 2:
        e0, e1 = faces[0]["eyes"]
        out["head"] = head_from_eyes((e0["x"] + e1["x"]) / 2 * W, (e0["y"] + e1["y"]) / 2 * H, abs(e1["x"] - e0["x"]) * W, W, H)
    return out


def head_from_eyes(cx: float, ey: float, d: float, W: int, H: int) -> dict:
    """Đầu Pudgy theo khoảng cách 2 mắt d (đo trên ảnh mẫu): rộng mỗi bên khoảng 1.3d, lên tới đỉnh tóc 1.35d,
    xuống cằm 1.15d. Cổ (điểm xoay) ở dưới cằm."""
    return {"cx": cx / W, "cy": ey / H, "rx": 1.3 * d / W, "up": 1.35 * d / H, "down": 1.15 * d / H,
            "px": cx / W, "py": min(0.98, (ey + 1.3 * d) / H), "feather": 0.35 * d / H}


def warp_map(head: dict, W: int, H: int, out: Path, size: int = 256, pad: float = 0.0) -> float:
    """Ảnh dịch chuyển cho bộ lọc SVG feDisplacementMap: xoay đầu quanh cổ một góc nhỏ, phần thân đứng yên,
    vùng giữa chuyển mềm (như khung biến dạng của Live2D), nên không có đường cắt, không có viền ma.
    Kênh R = 0.5 + w*vy/(2M), G = 0.5 - w*vx/(2M), v là toạ độ so với điểm xoay (đơn vị pixel ảnh gốc).
    Trả M (pixel ảnh gốc): khuôn tính scale = 2*M*tỉ_lệ_hiển_thị*góc_radian.
    pad (Trọng 15/12, lỗi nét đen lơ lửng trên đầu): ảnh dịch chuyển phủ thêm lề pad mỗi phía, khớp vùng lọc của khuôn.
    Không có lề thì vùng lọc ngoài ảnh đọc màu đen trong suốt (R=G=0) = dịch chuyển nửa scale, chép viền đầu sát mép ảnh
    ra ngoài thành một nét đen tách rời phía trên đầu."""
    sx, sy = W * (1 + 2 * pad) / size, H * (1 + 2 * pad) / size
    yy, xx = np.mgrid[0:size, 0:size].astype(float)
    X, Y = (xx + 0.5) * sx - pad * W, (yy + 0.5) * sy - pad * H
    cx, cy = head["cx"] * W, head["cy"] * H
    rx = head["rx"] * W
    up, down = head["up"] * H, head["down"] * H
    ry = np.where(Y < cy, up, down)
    r = np.sqrt(((X - cx) / rx) ** 2 + ((Y - cy) / ry) ** 2)
    f = head["feather"] * H / max(rx, down)
    w = np.clip((1 + f - r) / (2 * f), 0, 1)
    w = w * w * (3 - 2 * w)
    px, py = head["px"] * W, head["py"] * H
    vx, vy = X - px, Y - py
    M = float(np.max(np.abs(np.stack([vx * w, vy * w])))) or 1.0
    R = 0.5 + w * vy / (2 * M)
    G = 0.5 - w * vx / (2 * M)
    img = np.stack([R, G, np.full_like(R, 0.5)], -1)
    out.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(np.clip(img * 255 + 0.5, 0, 255).astype(np.uint8), "RGB").save(out)
    return M


def main(argv: list[str]) -> int:
    res = {p: rig(Path(p)) for p in argv[1:]}
    print(json.dumps(res, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
