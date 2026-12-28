"""Bố cục THẬT của từng cảnh bảng phân cảnh tay, đo đúng như khuôn RigTest (remotion/src/RigTest.tsx) vẽ trên khung 1920x1080.

Trọng 28/12 ("lỗi dựng cơ bản nè? sau làm kĩ hơn nhé", "soát lại 1 lượt trước khi gửi tôi bản phân cảnh, đừng có ỷ lại"):
video "Âm thầm mua 6 thứ" có cảnh 6 thẻ bài, thẻ số 6 đè lên mặt ông Tư, thẻ số 1 lòi ra ngoài khung. Gốc lỗi:
  1. Tờ bảng phân cảnh (board_long.frame) vẽ thẻ bài thành 1 viên chữ nhỏ "6 thẻ: ...", không vẽ 6 thẻ to như video,
     nên nhìn tờ không thấy thẻ đè mặt. Tờ phải vẽ đúng kích thước video.
  2. Máy soát (board_long.check) chỉ soát file, cụm chữ, màu thân; không đo chữ, thẻ, đồ vật có đè lên nhân vật không.
File này đo hộp từng món (chữ, số, dấu, thẻ, ghim, logo, đồ vật, nhân vật: hộp đầu từ rig_detect + mặt nạ thân),
board_long.check báo LỖI CHẶN khi:
  - chữ đồ hoạ / thẻ / đồ vật đè lên ĐẦU (mặt) nhân vật,
  - chữ đồ hoạ / thẻ đè lên THÂN nhân vật quá 4% diện tích món đó,
  - 2 món chữ đồ hoạ đè lên nhau (cùng lúc trên hình),
  - món chữ đồ hoạ lòi ra ngoài khung,
  - món chữ đồ hoạ nằm trong dải phụ đề cuối khung.
Tính cả lúc máy quay đẩy vào (lớp nhân vật phóng to dần tới cuối cảnh).
"""
from __future__ import annotations

import functools
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent
W, H = 1920, 1080
FONT_X = ROOT / "fonts" / "BeVietnamPro-ExtraBold.ttf"
SUB_TOP = 0.86          # phụ đề in sát đáy (short_cut.burn_long_subs): dải từ 86% chiều cao trở xuống để trống cho phụ đề
BODY_MAX = 0.04          # chữ đồ hoạ được chạm thân nhân vật tối đa 4% diện tích của nó
MARGIN = 6               # px: khoảng hở tối thiểu giữa 2 món chữ


@functools.lru_cache(maxsize=64)
def _font(size: int):
    from PIL import ImageFont
    return ImageFont.truetype(str(FONT_X), max(6, int(size)))


def text_w(txt: str, size: float) -> float:
    return _font(round(size)).getlength(str(txt))


def vn_num(v, dec=0) -> str:
    if not isinstance(v, (int, float)):
        return str(v)
    s = f"{v:.{int(dec)}f}"
    i, _, d = s.partition(".")
    neg = i.startswith("-")
    i = i.lstrip("-")
    ii = ""
    while len(i) > 3:
        ii = "." + i[-3:] + ii
        i = i[:-3]
    ii = ("-" if neg else "") + i + ii
    return f"{ii},{d}" if d else ii


def _rot_box(cx, cy, w, h, deg):
    r = math.radians(deg)
    c, s = abs(math.cos(r)), abs(math.sin(r))
    bw, bh = w * c + h * s, w * s + h * c
    return (cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2)


def pill(text, size=44, light=False):
    """Viên chữ Pill: (rộng, cao) px."""
    border = max(3, size * 0.08) * 2 if light else 0
    return text_w(text, size) + size * 1.0 + border, size * 1.1 + size * 0.44 + border


def mg_boxes(m: dict) -> list[tuple[float, float, float, float]]:
    """Các hộp (x0, y0, x1, y1) px của 1 món chữ đồ hoạ lúc đã hiện hẳn. Rỗng = món không chiếm chỗ (mũi tên, thẻ phần)."""
    t = m.get("type")
    x, y = m.get("x", 0.5) * W, m.get("y", 0.5) * H
    if t == "chip":
        w, h = pill(m.get("text", ""), m.get("size", 46), m.get("light"))
        return [(x - w / 2, y - h / 2, x + w / 2, y + h / 2)]
    if t in ("counter", "bignum"):
        s = m.get("size", 190)
        txt = f"{m.get('prefix', '')}{vn_num(m.get('to', 0), m.get('dec', 0))}{m.get('suffix', '')}"
        nw, nh = text_w(txt, s), s * 1.0
        if m.get("panel"):
            nw, nh = nw + 68, nh + 20
        parts = []
        if m.get("kicker"):
            kw, kh = pill(m["kicker"], 34)
            parts.append((kw, kh + 8))
        parts.append((nw, nh))
        if m.get("label"):
            ls = m.get("labelSize", 40)
            lw = text_w(m["label"], ls) + (32 if m.get("panel") else 0)
            parts.append((lw, ls * 1.3 + 8 + 10))
        tw, th = max(p[0] for p in parts), sum(p[1] for p in parts)
        return [(x - tw / 2, y - th / 2, x + tw / 2, y + th / 2)]
    if t == "stamp":
        s = m.get("size", 130)
        w = text_w(m.get("text", ""), s) * 1.04 + 80 + 24
        h = s * 1.3 + 8 + 24
        return [_rot_box(x, y, w, h, m.get("rot", -9))]
    if t == "cards":
        n, gap = int(m.get("n", 3)), m.get("gap", 0.16)
        out = []
        for i in range(n):
            cx = (m.get("x", 0.42) + (i - (n - 1) / 2) * gap) * W
            rot = (i - (n - 1) / 2) * 5 * 0.7 + 1.5
            b = _rot_box(cx, y, 246, 326, rot)
            out.append((min(b[0], cx - 123 - 34), min(b[1], y - 163 - 34), b[2], b[3]))   # cả huy hiệu số góc trên trái
        if m.get("label"):
            lw, lh = pill(m["label"], 44)
            ly = (m.get("y", 0.5) + 0.23) * H
            out.append((x - lw / 2, ly, x + lw / 2, ly + lh))
        return out
    if t == "pin":
        s = m.get("size", 58)
        w = max(text_w(m.get("title", ""), s), text_w(m.get("sub", ""), 32) if m.get("sub") else 0) + 56 + 10
        h = s * 1.05 + (32 * 1.3 + 4 if m.get("sub") else 0) + 28 + 10 + 86
        return [(x - w / 2, y - h, x + w / 2, y)]
    if t == "lower":
        w = max(text_w(m.get("name", ""), 64) + 60 + 18, text_w(m.get("role", ""), 34) + 40 + 18)
        h = 64 + 26 + 8 + 34 * 1.3 + 12
        return [(90, H - 110 - h, 90 + w, H - 110)]
    if t == "logo":
        hh = m.get("h", 0.14) * H
        p = ROOT / str(m.get("src", ""))
        ar = 1.0
        if p.exists():
            ar = _img_size(str(p))[0] / max(1, _img_size(str(p))[1])
        w, h = hh * ar + 44, hh + 44
        return [(x - w / 2, y - h / 2, x + w / 2, y + h / 2)]
    if t == "timeline":
        x0, x1, yy = m.get("x0", 0.08) * W, m.get("x1", 0.72) * W, m.get("y", 0.12) * H
        ys = [str(v) for v in m.get("years", [])]
        lw0 = text_w(ys[0], 50) / 2 if ys else 30
        lw1 = text_w(ys[-1], 50) / 2 if ys else 30
        return [(min(x0 - 26, x0 - lw0), yy - 26, max(x1 + 26, x1 + lw1), yy + 50 + 70)]
    return []


@functools.lru_cache(maxsize=256)
def _img_size(path: str) -> tuple[int, int]:
    from PIL import Image
    with Image.open(path) as im:
        return im.size


@functools.lru_cache(maxsize=128)
def _mask(path: str):
    """Mặt nạ thân (alpha > 40) thu nhỏ còn cao 270 px để đo nhanh."""
    import numpy as np
    from PIL import Image
    im = Image.open(path).convert("RGBA")
    sc = 270 / im.height
    a = im.resize((max(1, round(im.width * sc)), 270)).getchannel("A")
    return np.asarray(a) > 40


@functools.lru_cache(maxsize=128)
def _head(path: str):
    """Hộp đầu (tỉ lệ ảnh x0, y0, x1, y1). Ưu tiên rig_detect (đo từ 2 mắt), không có thì lấy 42% trên của thân."""
    try:
        import rig_detect
        r = rig_detect.rig(Path(path))
        hd = r.get("head")
        if hd:
            return (hd["cx"] - hd["rx"], hd["cy"] - hd["up"], hd["cx"] + hd["rx"], hd["cy"] + hd["down"])
        fs = [f["face"] for f in r.get("faces", [])]
        if fs:
            return (min(f["x0"] for f in fs), min(f["y0"] for f in fs), max(f["x1"] for f in fs), max(f["y1"] for f in fs))
    except Exception:
        pass
    import numpy as np
    m = _mask(path)
    ys, xs = np.nonzero(m)
    if not len(ys):
        return None
    y0, y1 = ys.min() / m.shape[0], ys.max() / m.shape[0]
    top = m[: int(ys.min() + (ys.max() - ys.min()) * 0.42) + 1]
    yy, xx = np.nonzero(top)
    return (xx.min() / m.shape[1], y0, xx.max() / m.shape[1], y0 + (y1 - y0) * 0.42)


def push_of(sh: dict) -> dict | None:
    """Máy quay đẩy mặc định như board_long.build_spec."""
    if sh.get("push"):
        return sh["push"]
    if sh.get("kind") == "video":
        return None
    chars = sh.get("chars") or []
    x = chars[0].get("x", 0.62) if (chars and sh.get("kind") == "scene") else 0.5
    return {"x": x, "y": 0.5, "z": 0.08 if sh.get("kind") == "scene" else 0.04}


def _scaled(box, push):
    if not push:
        return box
    z = 1 + push.get("z", 0)
    ox, oy = push.get("x", 0.5) * W, push.get("y", 0.5) * H
    a = (ox + (box[0] - ox) * z, oy + (box[1] - oy) * z, ox + (box[2] - ox) * z, oy + (box[3] - oy) * z)
    return (min(box[0], a[0]), min(box[1], a[1]), max(box[2], a[2]), max(box[3], a[3]))


def actor(c: dict, is_char: bool, push=None) -> dict | None:
    """Nhân vật / đồ vật: hộp ảnh, hộp đầu (nhân vật), mặt nạ thân, tính cả lúc máy quay đẩy vào."""
    p = ROOT / c["src"]
    if not p.exists():
        return None
    iw, ih = _img_size(str(p))
    h = c.get("h", 0.86 if is_char else 0.4) * H
    w = h * iw / ih
    cx = c.get("x", 0.5) * W
    if is_char:
        top = c.get("y", 1.03) * H - h
    else:
        top = c.get("y", 0.55) * H - h / 2 - 6
        h += 12   # đồ vật trôi lên xuống 6 px
    box = (cx - w / 2, top, cx + w / 2, top + h)
    out = {"src": c["src"], "box": box, "flip": bool(c.get("flip")), "push": push, "char": is_char, "name": Path(c["src"]).stem}
    if is_char:
        hd = _head(str(p))
        if hd:
            hx0, hx1 = (1 - hd[2], 1 - hd[0]) if c.get("flip") else (hd[0], hd[2])
            out["head"] = (box[0] + hx0 * w, box[1] + hd[1] * h, box[0] + hx1 * w, box[1] + hd[3] * h)
    return out


def _inter(a, b) -> float:
    w = min(a[2], b[2]) - max(a[0], b[0])
    h = min(a[3], b[3]) - max(a[1], b[1])
    return w * h if w > 0 and h > 0 else 0.0


def _area(a) -> float:
    return max(0.0, a[2] - a[0]) * max(0.0, a[3] - a[1])


def body_cover(box, act) -> float:
    """Tỉ lệ diện tích hộp `box` nằm trên thân (điểm ảnh thật) của nhân vật/đồ vật `act`, ở cả 2 cỡ (đầu và cuối cảnh)."""
    import numpy as np
    m = _mask(str(ROOT / act["src"]))
    if act["flip"]:
        m = m[:, ::-1]
    best = 0.0
    for z in ((0.0,) if not act.get("push") else (0.0, act["push"].get("z", 0))):
        b = act["box"]
        if z:
            ox, oy = act["push"].get("x", 0.5) * W, act["push"].get("y", 0.5) * H
            b = (ox + (b[0] - ox) * (1 + z), oy + (b[1] - oy) * (1 + z), ox + (b[2] - ox) * (1 + z), oy + (b[3] - oy) * (1 + z))
        ix0, iy0, ix1, iy1 = max(box[0], b[0]), max(box[1], b[1]), min(box[2], b[2]), min(box[3], b[3])
        if ix1 <= ix0 or iy1 <= iy0:
            continue
        sx, sy = m.shape[1] / (b[2] - b[0]), m.shape[0] / (b[3] - b[1])
        sub = m[int((iy0 - b[1]) * sy): max(int((iy0 - b[1]) * sy) + 1, int((iy1 - b[1]) * sy)),
                int((ix0 - b[0]) * sx): max(int((ix0 - b[0]) * sx) + 1, int((ix1 - b[0]) * sx))]
        if sub.size:
            cov = float(sub.mean()) * (ix1 - ix0) * (iy1 - iy0) / max(1.0, _area(box))
            best = max(best, cov)
    return best


def _label(m: dict) -> str:
    t = m.get("type")
    if t == "cards":
        return f"{m.get('n')} thẻ \"{m.get('label', '')}\""
    if t in ("counter", "bignum"):
        return f"số {m.get('prefix', '')}{vn_num(m.get('to', 0), m.get('dec', 0))}{m.get('suffix', '')}"
    return f"{t} \"{m.get('text') or m.get('title') or m.get('name') or ''}\""


def collisions(sh: dict, alive=None) -> list[tuple[str, tuple]]:
    """Lỗi bố cục của 1 cảnh: [(mô tả, hộp px để khoanh đỏ trên tờ tự soát)].
    alive(item_a, item_b) -> bool: 2 món có cùng lúc trên hình không (mặc định: có)."""
    if sh.get("kind") == "video" or sh.get("chapter"):
        return []
    alive = alive or (lambda a, b: True)
    push = push_of(sh)
    acts = [(c, actor(c, True, push)) for c in sh.get("chars", [])] + [(p, actor(p, False, push)) for p in sh.get("props", [])]
    acts = [(c, a) for c, a in acts if a]
    out = []
    mgs = [(m, mg_boxes(m)) for m in sh.get("mg", [])]
    for m, bs in mgs:
        for b in bs:
            if b[0] < -4 or b[1] < -4 or b[2] > W + 4 or b[3] > H + 4:
                out.append((f"{_label(m)} lòi ra ngoài khung", b))
                break
        for b in bs:
            if b[3] > SUB_TOP * H + 4 and m.get("type") != "lower":
                out.append((f"{_label(m)} nằm trong dải phụ đề cuối khung (dưới {round(SUB_TOP * 100)}% chiều cao)", b))
                break
        for c, a in acts:
            if not alive(m, c):
                continue
            hit = False
            if a.get("head"):
                hb = _scaled(a["head"], push)
                for b in bs:
                    if _inter(b, hb) > 0.02 * _area(hb):
                        out.append((f"{_label(m)} đè lên MẶT {a['name']}", b))
                        hit = True
                        break
            if hit or not a["char"]:
                continue
            for b in bs:
                cov = body_cover(b, a)
                if cov > BODY_MAX:
                    out.append((f"{_label(m)} đè lên thân {a['name']} ({round(cov * 100)}% diện tích món)", b))
                    break
    for i, (m1, b1) in enumerate(mgs):
        for m2, b2 in mgs[i + 1:]:
            if not alive(m1, m2):
                continue
            for x in b1:
                xx = (x[0] - MARGIN, x[1] - MARGIN, x[2] + MARGIN, x[3] + MARGIN)
                if any(_inter(xx, y) > 0 for y in b2):
                    out.append((f"{_label(m1)} đè lên {_label(m2)}", x))
                    break
            else:
                continue
            break
    for c, a in acts:   # đồ vật đè lên mặt nhân vật
        if a["char"]:
            continue
        for c2, a2 in acts:
            if a2["char"] and a2.get("head") and alive(c, c2):
                hb = _scaled(a2["head"], push)
                pb = _scaled(a["box"], push)
                if body_cover(hb, a) > 0.06:
                    out.append((f"đồ vật {a['name']} đè lên MẶT {a2['name']}", pb))
    return out


# ---------- vẽ đúng cỡ cho tờ bảng phân cảnh ----------

def draw_mg(im, m: dict) -> None:
    """Vẽ 1 món chữ đồ hoạ lên ảnh 1920x1080 đúng chỗ, đúng cỡ như video (bản tĩnh, không chuyển động)."""
    from PIL import Image, ImageDraw
    d = ImageDraw.Draw(im)
    t = m.get("type")
    INK, GOLD, GREEN = "#1C1A2E", "#FFC93C", "#2E9D5B"
    x, y = m.get("x", 0.5) * W, m.get("y", 0.5) * H

    def pill_at(cx, cy, text, size, color=INK, light=False, top=False):
        w, h = pill(text, size, light)
        y0 = cy if top else cy - h / 2
        d.rounded_rectangle([cx - w / 2, y0, cx + w / 2, y0 + h], radius=size * 0.4, fill="#FFFFFF" if light else color,
                            outline=color if light else None, width=int(max(3, size * 0.08)) if light else 0)
        d.text((cx, y0 + h / 2), text, font=_font(size), fill=INK if light else "#FFFFFF", anchor="mm")

    if t == "chip":
        pill_at(x, y, m.get("text", ""), m.get("size", 46), m.get("color") or INK, m.get("light"))
    elif t in ("counter", "bignum"):
        b = mg_boxes(m)[0]
        s = m.get("size", 190)
        cy = b[1]
        if m.get("kicker"):
            kw, kh = pill(m["kicker"], 34)
            pill_at(x, cy, m["kicker"], 34, m.get("color") or GREEN, top=True)
            cy += kh + 8
        txt = f"{m.get('prefix', '')}{vn_num(m.get('to', 0), m.get('dec', 0))}{m.get('suffix', '')}"
        nw, nh = text_w(txt, s) + (68 if m.get("panel") else 0), s + (20 if m.get("panel") else 0)
        if m.get("panel"):
            d.rounded_rectangle([x - nw / 2, cy, x + nw / 2, cy + nh], radius=28, fill="#FFFFFF")
        d.text((x, cy + nh / 2), txt, font=_font(s), fill=m.get("color") or GREEN, anchor="mm")
        cy += nh + 10
        if m.get("label"):
            ls = m.get("labelSize", 40)
            lw = text_w(m["label"], ls) + 32
            if m.get("panel"):
                d.rounded_rectangle([x - lw / 2, cy, x + lw / 2, cy + ls * 1.3 + 8], radius=12, fill="#FFFFFF")
            d.text((x, cy + (ls * 1.3 + 8) / 2), m["label"], font=_font(ls), fill=m.get("labelColor") or INK, anchor="mm")
    elif t == "stamp":
        s = m.get("size", 130)
        col = m.get("color") or "#E2504C"
        w = int(text_w(m.get("text", ""), s) * 1.04 + 104)
        h = int(s * 1.3 + 32)
        tile = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        td = ImageDraw.Draw(tile)
        td.rounded_rectangle([6, 6, w - 6, h - 6], radius=24, fill=(255, 255, 255, 225), outline=col, width=12)
        td.text((w / 2, h / 2), m.get("text", ""), font=_font(s), fill=col, anchor="mm")
        tile = tile.rotate(-m.get("rot", -9), expand=True, resample=Image.BICUBIC)   # CSS rotate dương = chiều kim đồng hồ, PIL ngược lại
        im.paste(tile, (int(x - tile.width / 2), int(y - tile.height / 2)), tile)
    elif t == "cards":
        n, gap = int(m.get("n", 3)), m.get("gap", 0.16)
        for i in range(n):
            cx = (m.get("x", 0.42) + (i - (n - 1) / 2) * gap) * W
            rot = (i - (n - 1) / 2) * 5 * 0.7
            tile = Image.new("RGBA", (330, 410), (0, 0, 0, 0))
            td = ImageDraw.Draw(tile)
            td.rounded_rectangle([42, 42, 288, 368], radius=26, fill=INK, outline=GOLD, width=8)
            td.text((165, 205), "?", font=_font(150), fill=GOLD, anchor="mm")
            td.ellipse([8, 8, 84, 84], fill=GOLD, outline=INK, width=6)
            td.text((46, 46), str(i + 1), font=_font(46), fill=INK, anchor="mm")
            tile = tile.rotate(-rot, expand=True, resample=Image.BICUBIC)
            im.paste(tile, (int(cx - tile.width / 2), int(y - tile.height / 2)), tile)
        if m.get("label"):
            pill_at(x, (m.get("y", 0.5) + 0.23) * H, m["label"], 44, GREEN, top=True)
    elif t == "pin":
        b = mg_boxes(m)[0]
        s = m.get("size", 58)
        bh = s * 1.05 + (32 * 1.3 + 4 if m.get("sub") else 0) + 28 + 10
        d.rounded_rectangle([b[0], b[1], b[2], b[1] + bh], radius=22, fill="#FFFFFF", outline=INK, width=5)
        d.text((x, b[1] + 19 + s * 0.52), m.get("title", ""), font=_font(s), fill=m.get("color") or "#E2504C", anchor="mm")
        if m.get("sub"):
            d.text((x, b[1] + 19 + s * 1.05 + 22), m["sub"], font=_font(32), fill=INK, anchor="mm")
        d.polygon([(x - 31, b[1] + bh + 20), (x + 31, b[1] + bh + 20), (x, y)], fill=m.get("color") or "#E2504C", outline=INK)
    elif t == "lower":
        b = mg_boxes(m)[0]
        d.rectangle([b[0], b[1], b[0] + 18, b[1] + 90], fill=GOLD)
        d.rounded_rectangle([b[0] + 18, b[1], b[0] + 18 + text_w(m.get("name", ""), 64) + 60, b[1] + 90], radius=14, fill=INK)
        d.text((b[0] + 44, b[1] + 45), m.get("name", ""), font=_font(64), fill="#FFFFFF", anchor="lm")
        d.rounded_rectangle([b[0] + 18, b[1] + 98, b[0] + 58 + text_w(m.get("role", ""), 34), b[3]], radius=10, fill="#FFFFFF")
        d.text((b[0] + 38, (b[1] + 98 + b[3]) / 2), m.get("role", ""), font=_font(34), fill=INK, anchor="lm")
    elif t == "timeline":
        x0, x1, yy = m.get("x0", 0.08) * W, m.get("x1", 0.72) * W, m.get("y", 0.12) * H
        d.rounded_rectangle([x0, yy - 6, x1, yy + 6], radius=6, fill=INK)
        ys = m.get("years", [])
        nv = [float(str(v).replace(",", ".")) if str(v).replace(",", ".").replace(".", "", 1).isdigit() else i for i, v in enumerate(ys)]
        if len(ys) > 1:
            for i, v in enumerate(ys):
                fx = (nv[i] - nv[0]) / ((nv[-1] - nv[0]) or 1)
                px = x0 + (x1 - x0) * fx
                end = i in (0, len(ys) - 1)
                r = 20 if end else 12
                d.ellipse([px - r - 6, yy - r - 6, px + r + 6, yy + r + 6], fill=GOLD if end else "#FFFFFF", outline=INK, width=6)
                d.text((px, yy + (50 if end else 40) + 28), str(v), font=_font(50 if end else 34), fill=INK, anchor="mm")
    elif t == "logo":
        p = ROOT / str(m.get("src", ""))
        hh = int(m.get("h", 0.14) * H)
        if p.exists():
            a = Image.open(p).convert("RGBA")
            a = a.resize((max(8, a.width * hh // max(1, a.height)), hh))
            d.rounded_rectangle([x - a.width / 2 - 22, y - hh / 2 - 22, x + a.width / 2 + 22, y + hh / 2 + 22], radius=30, fill="#FFFFFF")
            im.paste(a, (int(x - a.width / 2), int(y - hh / 2)), a)
    elif t == "arrow":
        ax, ay = m.get("a", [0.3, 0.5])
        bx, by = m.get("b", [0.6, 0.5])
        ax, ay, bx, by = ax * W, ay * H, bx * W, by * H
        cx, cy = (ax + bx) / 2, min(ay, by) - m.get("bend", 0.12) * H
        pts = [((1 - q) ** 2 * ax + 2 * (1 - q) * q * cx + q * q * bx, (1 - q) ** 2 * ay + 2 * (1 - q) * q * cy + q * q * by)
               for q in [i / 30 for i in range(31)]]
        d.line(pts, fill=m.get("color") or INK, width=14, joint="curve")
        if not m.get("noHead"):
            d.ellipse([bx - 18, by - 18, bx + 18, by + 18], fill=m.get("color") or INK)
    elif t == "chapter":
        d.rectangle([0, H * 0.34, W, H * 0.66], fill=INK)
        d.text((W / 2, H * 0.42), str(m.get("kicker", "")), font=_font(60), fill=GOLD, anchor="mm")
        d.text((W / 2, H * 0.56), str(m.get("title", "")), font=_font(90), fill="#FFFFFF", anchor="mm")


# ---------- cỡ nhân vật vừa khung ----------
# Trọng 28/12 ("nhớ luôn fix kích thước nhân vật phù hợp với khung hình nhé", cảnh thuế sĩ diện: penguin to gần kín khung,
# chân bị cắt mép dưới, phụ đề đè ngang bụng). Luật chung mọi video dài, máy tự áp lúc nạp bảng phân cảnh (board_long.load_board):
CHAR_MAX = 0.68      # phần thân nhìn thấy cao tối đa 68% khung, tính cả lúc máy quay đã đẩy vào cuối cảnh
FEET_MAX = 0.985     # chân (điểm thấp nhất của thân) phải nằm trong khung
HEAD_MIN = 0.03      # đỉnh đầu cách mép trên ít nhất 3% khung
SIDE_MIN = 0.01      # thân cách mép trái, phải ít nhất 1% khung (không bị cắt tay)


@functools.lru_cache(maxsize=128)
def _vis(path: str) -> tuple[float, float]:
    """Mép trên, mép dưới phần thân thật (alpha) tính theo tỉ lệ chiều cao ảnh."""
    import numpy as np
    m = _mask(path)
    ys = np.nonzero(m.any(axis=1))[0]
    return (ys.min() / m.shape[0], (ys.max() + 1) / m.shape[0]) if len(ys) else (0.0, 1.0)


def fit_char(c: dict, push: dict | None) -> tuple[dict, str | None]:
    """Thu nhỏ / nhấc nhân vật cho vừa khung: thấy trọn chân, không chạm mép trên, không cao quá CHAR_MAX khung.
    Trả (nhân vật đã chỉnh, mô tả thay đổi hoặc None)."""
    p = ROOT / str(c.get("src", ""))
    if not p.exists():
        return c, None
    t0, t1 = _vis(str(p))
    z = 1 + (push or {}).get("z", 0)
    oy = (push or {}).get("y", 0.5) * H
    h0, y0 = c.get("h", 0.86), c.get("y", 1.03)
    h, y = h0, y0
    vis = (t1 - t0) * h * z
    if vis > CHAR_MAX:
        h = round(CHAR_MAX / ((t1 - t0) * z), 3)
    # chân thật: y*H - h*H*(1 - t1); sau khi đẩy vào: oy + (chân - oy)*z <= FEET_MAX*H
    feet_lim = (oy + (FEET_MAX * H - oy) / z) / H
    feet = y - h * (1 - t1)
    if feet > feet_lim:
        y = round(y - (feet - feet_lim), 3)
    head = y - h * (1 - t0)
    head_lim = (oy + (HEAD_MIN * H - oy) / z) / H
    if head < head_lim:
        y = round(y + (head_lim - head), 3)
    # ngang: thân không lòi khỏi mép trái/phải (tính cả lúc đẩy vào), dời x vào trong
    x0 = x = c.get("x", 0.62)
    l, r = _hvis(str(p))
    if c.get("flip"):
        l, r = 1 - r, 1 - l
    iw, ih = _img_size(str(p))
    wf = h * H * iw / ih / W
    ox = (push or {}).get("x", 0.5)
    left = x - wf / 2 + l * wf
    right = x - wf / 2 + r * wf
    lim_l = ox + (SIDE_MIN - ox) / z
    lim_r = ox + (1 - SIDE_MIN - ox) / z
    if right > lim_r:
        x = round(x - (right - lim_r), 3)
    elif left < lim_l:
        x = round(x + (lim_l - left), 3)
    if (h, y, x) == (h0, y0, x0):
        return c, None
    d = dict(c)
    d["h"], d["y"], d["x"] = h, y, x
    return d, f"{Path(str(c['src'])).stem}: cao {h0} -> {h}, chân {y0} -> {y}, giữa {x0} -> {x}"


@functools.lru_cache(maxsize=128)
def _hvis(path: str) -> tuple[float, float]:
    import numpy as np
    m = _mask(path)
    xs = np.nonzero(m.any(axis=0))[0]
    return (xs.min() / m.shape[1], (xs.max() + 1) / m.shape[1]) if len(xs) else (0.0, 1.0)


def fit_board(board: list[dict], notes: list[str] | None = None) -> list[dict]:
    out = []
    for k, sh in enumerate(board, 1):
        if not sh.get("chars") or sh.get("kind") == "video":
            out.append(sh)
            continue
        sh = dict(sh)
        push = push_of(sh)
        chars = []
        for c in sh["chars"]:
            c2, msg = fit_char(c, push)
            chars.append(c2)
            if msg and notes is not None:
                notes.append(f"cảnh {k}: {msg}")
        sh["chars"] = chars
        out.append(sh)
    return out
