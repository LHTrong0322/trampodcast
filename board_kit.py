"""Bộ hàm viết BẢNG PHÂN CẢNH TAY cho video dài theo cách của bản thử 1 (Trọng chốt 15/12/2026).

Dùng trong file bảng phân cảnh `boards/<tên kịch bản>.py`:

    from board_kit import *
    TOTAL = 5                      # số phần (thẻ chương ghi "PHẦN i/TOTAL")
    SHOTS = [
        sc("Câu mở cảnh", "set_data_center", [C("pudgy_v_jensen_formal", 0.66)], mg=[chip("Nhãn ngắn", at="chữ bật")]),
        bd("Câu có con số", [M("money")], mg=[num(40000, prefix="$", at="40 nghìn đô", panel=True)]),
        chapter(2, "Tên phần 2", "Tên phần 2", total=TOTAL),
        ...
    ]

Mỗi cảnh neo vào CÂU NÓI bằng cụm chữ ("from" = chữ mở đầu cảnh, "at" = chữ làm món đó bật ra), KHÔNG ghi giây.
board_long.py khớp cụm chữ với giọng thật (Whisper) để ra giây. Cách viết và luật đẹp: QUY-TRINH-CHUNG.md Bước 2b.
Viết bằng JSON cũng được (`boards/<tên>.json` = {"shots": [...]}, mỗi cảnh là dict như hàm sc/bd trả ra).

Toạ độ x, y tính theo tỉ lệ khung (0 = trái/trên, 1 = phải/dưới); h = chiều cao theo tỉ lệ khung.
"""
from __future__ import annotations

K = "assets/kit/props/"
S = "assets/kit/sets_wide/"
GREEN, RED, INK, GOLD = "#2E9D5B", "#D64545", "#1C1A2E", "#F2B705"
# tư thế linh vật có ảnh mỏ mở (assets/mascot/talk/<tư thế>_mouth.png): linh vật mở mỏ theo giọng
TALK = {"explain", "point", "point_right", "think", "shrug", "sad", "neutral", "money", "facepalm", "cool", "chart_down"}

__all__ = ["K", "S", "GREEN", "RED", "INK", "GOLD", "C", "M", "P", "chip", "num", "stamp", "pin", "logo", "arrow", "cards",
           "lower", "tl", "chapter", "sc", "bd", "vid", "grey"]


def C(name, x=0.62, h=0.86, y=1.03, at=None, **kw):
    """Nhân vật trong kho assets/kit/props/<name>.png: máy dò mặt, đầu nghiêng mềm, mắt chớp.
    kw: anim ("up", "left", "right", "pop"), flip=True (lật gương), out_at="cụm chữ" (rời cảnh), d=giây cộng thêm."""
    return {"src": K + name + ".png", "x": x, "y": y, "h": h, "rig": True, "anim": kw.pop("anim", "up"), "at": at, **kw}


def M(pose, x=0.87, h=0.56, at=None, **kw):
    """Linh vật dẫn chuyện Smart Penguin (assets/mascot/<pose>.png), mở mỏ theo giọng nếu tư thế có ảnh mỏ."""
    d = {"src": f"assets/mascot/{pose}.png", "x": x, "y": 1.04, "h": h, "rig": kw.pop("rig", True),
         "anim": kw.pop("anim", "right" if x > 0.5 else "left"), "z": 5, "tilt": kw.pop("tilt", 0.8), "at": at, **kw}
    if pose in TALK:
        d["talk"] = f"assets/mascot/talk/{pose}_mouth.png"
    return d


def P(name, x=0.45, y=0.55, h=0.4, at=None, **kw):
    """Đồ vật trong kho (assets/kit/props/<name>.png). kw: label="chữ dưới món", out_at="cụm chữ"."""
    return {"src": K + name + ".png", "x": x, "y": y, "h": h, "at": at, **kw}


def chip(text, x=0.26, y=0.16, at=None, **kw):
    """Nhãn chữ ngắn (viên thuốc). kw: color, size, light=True (nền trắng viền màu)."""
    return {"type": "chip", "text": text, "x": x, "y": y, "at": at, **kw}


def num(to, x=0.42, y=0.5, at=None, **kw):
    """Số đếm chạy. kw: frm (số bắt đầu), prefix, suffix, dec, label, kicker, panel=True (thẻ giấy), size, color, dur."""
    return {"type": "counter", "from": kw.pop("frm", 0), "to": to, "x": x, "y": y, "at": at, "dur": kw.pop("dur", 1.2), **kw}


def stamp(text, x=0.16, y=0.2, at=None, **kw):
    """Con dấu đóng xuống (năm, KHÔNG, x2...). kw: size, color.
    Trọng 01/01/2027 ("rà soát lại những đoạn chữ lệch (xéo thay vì nằm ngang)"): chữ trên hình luôn nằm ngang, bỏ rot."""
    kw.pop("rot", None)
    return {"type": "stamp", "text": text, "x": x, "y": y, "at": at, "size": kw.pop("size", 110), "color": kw.pop("color", INK), **kw}


def pin(title, x, y, at=None, sub=None, **kw):
    """Ghim địa điểm có dòng phụ."""
    d = {"type": "pin", "title": title, "x": x, "y": y, "at": at, **kw}
    if sub:
        d["sub"] = sub
    return d


def logo(tk, x=0.2, y=0.2, h=0.14, at=None, **kw):
    """Logo thật trong assets/logos/<tk>.png."""
    return {"type": "logo", "src": f"assets/logos/{tk}.png", "x": x, "y": y, "h": h, "at": at, **kw}


def arrow(a, b, at=None, **kw):
    """Mũi tên vẽ dần từ điểm a [x, y] tới b. kw: bend, dot, noHead, dashed."""
    return {"type": "arrow", "a": a, "b": b, "at": at, "dur": kw.pop("dur", 0.8), **kw}


def cards(n, label, x=0.42, y=0.5, at=None, **kw):
    """Chồng n thẻ lật ra (vd số sản phẩm, số lần thử)."""
    return {"type": "cards", "n": n, "label": label, "x": x, "y": y, "at": at, **kw}


def lower(name, role, at=None):
    """Thanh tên người ở mép dưới."""
    return {"type": "lower", "name": name, "role": role, "at": at}


def tl(years, at=None, **kw):
    """Dòng thời gian các năm chạy ngang phía trên."""
    return {"type": "timeline", "x0": 0.08, "x1": 0.72, "y": 0.12, "years": years, "at": at, "dur": 1.6, **kw}


def chapter(part, title, frm, total=5):
    """Thẻ mở phần (câu đọc tên phần). frm = cụm chữ đầu tên phần như lúc đọc."""
    return {"from": frm, "kind": "board", "chapter": True,
            "mg": [{"type": "chapter", "kicker": f"PHẦN {part}/{total}", "title": title, "part": part, "total": total, "d": 0.15}]}


def sc(frm, set_, chars=(), props=(), mg=(), push=None, **kw):
    """Cảnh có bối cảnh (assets/kit/sets_wide/<set_>.jpg). push = {"x","y","z"} máy quay đẩy vào (mặc định theo nhân vật)."""
    return {"from": frm, "kind": "scene", "set": S + set_ + ".jpg", "chars": list(chars), "props": list(props), "mg": list(mg),
            "push": push, **kw}


def bd(frm, chars=(), props=(), mg=(), bg=None, push=None, **kw):
    """Bảng giấy sạch (đặt con số, so sánh, danh sách). bg = bối cảnh mờ phía sau nếu muốn."""
    d = {"from": frm, "kind": "board", "chars": list(chars), "props": list(props), "mg": list(mg), "push": push, **kw}
    if bg:
        d["bg"] = S + bg + ".jpg"
    return d


def vid(frm, src):
    """Đoạn video có sẵn phủ cả khung (vd intro thương hiệu assets/brand/intro-<tên>-16x9.mp4), tắt tiếng."""
    return {"from": frm, "kind": "video", "video": src}


def grey(at):
    """Màu nhạt dần sang xám từ cụm chữ `at` (tin xấu). Dùng: sc(..., **grey("suýt mất tất cả"))."""
    return {"grey_at": at}
