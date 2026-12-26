"""5 bản bìa A video dài Gen Z Trung Quốc (Trọng 26/12: "ý tưởng ổn rồi nhưng hãy nghĩ cách cook sao cho đẹp và oke friendly
thu hút nhé, cứ cook cỡ 5 bản đi tôi duyệt cho"). Ý chung: 1 căn hộ, Trung Quốc 20 năm lương, Việt Nam 81 năm lương.
Nhãn Trung Quốc, Việt Nam không đè lên nhân vật. Chạy: python scripts/genz_cover_variants.py <thư mục ra>
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance

R = Path(__file__).resolve().parent.parent
W, H = 1920, 1080
ANTON = str(R / "fonts/Anton-Regular.ttf")
BVP = str(R / "fonts/BeVietnamPro-ExtraBold.ttf")
SET = R / "assets/kit/sets_wide"
PROP = R / "assets/kit/props"
INK = (18, 16, 30)
YEL = (255, 206, 60)
RED = (222, 41, 16)
WHITE = (255, 255, 255)


def F(path, size):
    return ImageFont.truetype(path, size)


def prop(name, h):
    im = Image.open(PROP / f"{name}.png").convert("RGBA")
    im = im.crop(im.getbbox())
    return im.resize((int(im.width * h / im.height), h), Image.LANCZOS)


def bg(name, blur=0, dark=1.0, sat=1.0):
    im = Image.open(SET / f"{name}.jpg").convert("RGB").resize((W, H))
    if blur:
        im = im.filter(ImageFilter.GaussianBlur(blur))
    if dark != 1.0:
        im = ImageEnhance.Brightness(im).enhance(dark)
    if sat != 1.0:
        im = ImageEnhance.Color(im).enhance(sat)
    return im.convert("RGBA")


def shadow(im, ch, xy, r=18, off=(0, 14), a=150):
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    m = ch.getchannel("A").point(lambda v: min(a, v))
    blk = Image.new("RGBA", ch.size, (0, 0, 0, 255))
    blk.putalpha(m)
    sh.paste(blk, (xy[0] + off[0], xy[1] + off[1]), blk)
    sh = sh.filter(ImageFilter.GaussianBlur(r))
    im.alpha_composite(sh)
    im.alpha_composite(ch, xy)


def text(d, xy, s, font, fill, anchor="mm", stroke=0, sfill=INK):
    d.text(xy, s, font=font, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=sfill)


def pill(d, cx, cy, s, font, fill, ink, outline=None, pad=(34, 18), r=None):
    l, t, rr, b = d.textbbox((cx, cy), s, font=font, anchor="mm")
    box = (l - pad[0], t - pad[1], rr + pad[0], b + pad[1])
    d.rounded_rectangle(box, radius=r or (b - t + 2 * pad[1]) // 2, fill=fill, outline=outline, width=6 if outline else 0)
    d.text((cx, cy), s, font=font, fill=ink, anchor="mm")
    return box


def brand(d, light=True):
    d.text((54, H - 50), "SMART PENGUIN INSIGHTS", font=F(BVP, 34), fill=(255, 255, 255, 235) if light else INK, anchor="ls")


def v1_race(out):
    """Thanh đua thời gian: 2 thanh ngang, thanh Việt Nam dài gấp 4 chạm tới căn nhà."""
    im = bg("set_genz_hanoi_towers", blur=6, dark=0.45)
    d = ImageDraw.Draw(im)
    text(d, (W // 2, 120), "MUA 1 CĂN HỘ", F(BVP, 104), YEL, stroke=10)
    x0, x1 = 120, 1400
    fl, fn = F(BVP, 54), F(ANTON, 130)
    for y, lab, num, yrs, col, ink in ((400, "TRUNG QUỐC", "20 NĂM", 20, RED, WHITE), (720, "VIỆT NAM", "81 NĂM", 81, YEL, INK)):
        pill(d, x0 + 150, y - 140, lab, fl, col, ink, pad=(30, 14), r=20)
        tr = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(tr).rounded_rectangle((x0, y - 60, x1, y + 60), radius=60, fill=(255, 255, 255, 70))
        im.alpha_composite(tr)
        d = ImageDraw.Draw(im)
        xe = x0 + int((x1 - x0) * yrs / 81)
        d.rounded_rectangle((x0, y - 60, xe, y + 60), radius=60, fill=col)
        if yrs < 50:
            text(d, (xe + 30, y), num, fn, WHITE, anchor="lm", stroke=8)
        else:
            text(d, (xe - 40, y), num, fn, INK, anchor="rm")
    house = prop("house", 300)
    shadow(im, house, (x1 + 20, 720 - 270))
    grad = prop("pudgy_v_genz_vn_grad", 300)
    shadow(im, grad, (W - grad.width - 30, H - grad.height + 10))
    brand(d)
    im.convert("RGB").save(out / "1-thanh-dua.jpg", quality=92)


def v2_cards(out):
    """2 thẻ số trên nền sáng, nhân vật đứng cạnh thẻ, đồng hồ cát ở giữa."""
    im = Image.new("RGBA", (W, H))
    top, bot = (126, 200, 255), (255, 236, 200)
    d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=tuple(int(top[i] * (1 - t) + bot[i] * t) for i in range(3)))
    text(d, (W // 2, 110), "MUA 1 CĂN HỘ MẤT BAO LÂU?", F(BVP, 78), INK)
    cards = [(90, "TRUNG QUỐC", "20", RED), (1070, "VIỆT NAM", "81", (232, 160, 0))]
    for x, lab, num, col in cards:
        box = (x, 220, x + 760, 900)
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle((box[0], box[1] + 18, box[2], box[3] + 18), radius=60, fill=(0, 0, 0, 90))
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(20)))
        d.rounded_rectangle(box, radius=60, fill=WHITE)
        d.rounded_rectangle((box[0], box[1], box[2], box[1] + 140), radius=60, fill=col)
        d.rectangle((box[0], box[1] + 80, box[2], box[1] + 140), fill=col)
        text(d, ((box[0] + box[2]) // 2, box[1] + 72), lab, F(BVP, 70), WHITE)
        text(d, (box[0] + 60, 560), num, F(ANTON, 360), col, anchor="lm")
        text(d, (box[0] + 60, 820), "NĂM LƯƠNG", F(BVP, 54), INK, anchor="lm")
    for name, xr, h in (("pudgy_v_genz_cn_lieflat", 900, 220), ("pudgy_v_genz_vn_grad", 1840, 400)):
        ch = prop(name, h)
        shadow(im, ch, (xr - ch.width, H - ch.height - 40))
    hg = prop("prop_kdn_hourglass", 230)
    shadow(im, hg, (W // 2 - hg.width // 2, 430))
    brand(d, light=False)
    im.convert("RGB").save(out / "2-hai-the-so.jpg", quality=92)


def v3_bubble(out):
    """Nhân vật Việt Nam to, bong bóng thoại 81 NĂM?!, căn nhà gắn giá 9 TỶ, huy hiệu Trung Quốc 20 năm ở góc."""
    im = bg("set_genz_hanoi_towers", blur=2, dark=0.85)
    d = ImageDraw.Draw(im)
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    for x in range(W):
        od.line([(x, 0), (x, H)], fill=(10, 12, 30, int(200 * max(0, 1 - x / 1100))))
    im.alpha_composite(ov)
    grad = prop("pudgy_v_genz_vn_grad", 760)
    shadow(im, grad, (W - grad.width - 60, H - grad.height + 40))
    bx = (90, 150, 1040, 640)
    d.rounded_rectangle(bx, radius=70, fill=WHITE, outline=INK, width=10)
    d.polygon([(900, 610), (1150, 700), (960, 560)], fill=WHITE)
    d.line([(900, 640), (1150, 700), (1000, 600)], fill=INK, width=10)
    text(d, ((bx[0] + bx[2]) // 2, 330), "81 NĂM", F(ANTON, 230), (232, 140, 0))
    text(d, ((bx[0] + bx[2]) // 2, 535), "LƯƠNG MỚI CÓ NHÀ?!", F(BVP, 64), INK)
    pill(d, 420, 820, "TRUNG QUỐC: 20 NĂM", F(BVP, 58), RED, WHITE, pad=(40, 24))
    brand(d)
    im.convert("RGB").save(out / "3-bong-bong-thoai.jpg", quality=92)


def v4_flags(out):
    """Chia đôi chéo: dải nhãn màu cờ ở 2 góc trên, số to ngay dưới nhãn, nhân vật đứng ở đáy không bị đè."""
    left = bg("set_genz_cn_ghost_towers", dark=0.7, sat=0.6)
    right = bg("set_genz_hanoi_towers", dark=0.95, sat=1.15)
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).polygon([(1010, 0), (W, 0), (W, H), (880, H)], fill=255)
    im = Image.composite(right, left, m).convert("RGBA")
    d = ImageDraw.Draw(im)
    d.line([(1010, 0), (880, H)], fill=WHITE, width=12)
    for cx, lab, col, ink, num, ncol in ((470, "TRUNG QUỐC", RED, YEL, "20 NĂM", WHITE), (1450, "VIỆT NAM", RED, YEL, "81 NĂM", YEL)):
        pill(d, cx, 110, lab, F(BVP, 66), col, ink, pad=(46, 20), r=24)
        text(d, (cx, 300), num, F(ANTON, 200), ncol, stroke=12)
    for name, x, h in (("pudgy_v_genz_cn_lieflat", 160, 430), ("pudgy_v_genz_vn_grad", 1180, 560)):
        ch = prop(name, h)
        shadow(im, ch, (x, H - ch.height - 10))
    pill(d, 945, 560, "1 CĂN HỘ", F(BVP, 54), WHITE, INK, pad=(34, 18))
    brand(d)
    im.convert("RGB").save(out / "4-chia-doi-co.jpg", quality=92)


def v5_hourglass(out):
    """Đồng hồ cát giữa khung: số 81 NĂM to bên trái, nhân vật bên phải, nhãn Trung Quốc nhỏ bên dưới số."""
    im = Image.new("RGBA", (W, H), (33, 28, 74, 255))
    d = ImageDraw.Draw(im)
    for r in range(900, 0, -6):
        a = int(110 * (1 - r / 900))
        d.ellipse((W // 2 - r, H // 2 - r, W // 2 + r, H // 2 + r), fill=(120, 80, 200, a))
    im = Image.alpha_composite(Image.new("RGBA", (W, H), (33, 28, 74, 255)), im.filter(ImageFilter.GaussianBlur(30)))
    d = ImageDraw.Draw(im)
    text(d, (90, 150), "1 CĂN HỘ Ở VIỆT NAM", F(BVP, 70), WHITE, anchor="lm")
    text(d, (90, 450), "81 NĂM", F(ANTON, 330), YEL, anchor="lm", stroke=10)
    text(d, (100, 690), "LƯƠNG", F(BVP, 100), WHITE, anchor="lm")
    pill(d, 380, 860, "TRUNG QUỐC: 20 NĂM", F(BVP, 54), RED, WHITE, pad=(40, 22))
    hg = prop("hourglass", 460)
    shadow(im, hg, (1010, 300))
    grad = prop("pudgy_v_genz_vn_grad", 560)
    shadow(im, grad, (W - grad.width - 40, H - grad.height + 20))
    brand(d)
    im.convert("RGB").save(out / "5-dong-ho-cat.jpg", quality=92)


if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "out/genz-covers")
    out.mkdir(parents=True, exist_ok=True)
    for f in (v1_race, v2_cards, v3_bubble, v4_flags, v5_hourglass):
        f(out)
        print("✓", f.__doc__.split(":")[0])


# ---- Trọng 27/12 06:20 (VN): "cook lại bìa này nha bro" (gửi ảnh bản 4). Giữ ý chia đôi, làm đẹp và gây tò mò hơn:
# nhân vật to hơn, số nổi hơn, bỏ chữ tên kênh, nhãn và chữ không chạm nhân vật.
def _split(dark_l=0.7, sat_l=0.55, dark_r=1.0, sat_r=1.2, top=1010, bot=880):
    left = bg("set_genz_cn_ghost_towers", dark=dark_l, sat=sat_l)
    right = bg("set_genz_hanoi_towers", dark=dark_r, sat=sat_r)
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).polygon([(top, 0), (W, 0), (W, H), (bot, H)], fill=255)
    im = Image.composite(right, left, m).convert("RGBA")
    ImageDraw.Draw(im).line([(top, 0), (bot, H)], fill=WHITE, width=14)
    return im


def _top_scrim(im, h=470, a=170):
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    for y in range(h):
        od.line([(0, y), (W, y)], fill=(8, 10, 24, int(a * (1 - y / h) ** 1.4)))
    im.alpha_composite(ov)


def _glow(im, cx, cy, r, col, a=150):
    g = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse((cx - r, cy - r, cx + r, cy + r), fill=col + (a,))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(r // 2)))


def v4a(out):
    """4A: nhân vật to, số to ở trên, căn nhà ở giữa vạch chia kèm nhãn 1 CĂN HỘ."""
    im = _split()
    _top_scrim(im)
    _glow(im, 1480, 300, 260, (255, 190, 40), 90)
    d = ImageDraw.Draw(im)
    for cx, lab, num, ncol in ((470, "TRUNG QUỐC", "20 NĂM", WHITE), (1470, "VIỆT NAM", "81 NĂM", YEL)):
        pill(d, cx, 86, lab, F(BVP, 62), RED, YEL, pad=(44, 18), r=22)
        text(d, (cx, 285), num, F(ANTON, 240), ncol, stroke=14)
    for name, x, h in (("pudgy_v_genz_cn_lieflat", 60, 520), ("pudgy_v_genz_vn_grad", 1160, 680)):
        ch = prop(name, h)
        shadow(im, ch, (x, H - ch.height + 20))
    house = prop("house", 210)
    shadow(im, house, (945 - house.width // 2, 470))
    d = ImageDraw.Draw(im)
    pill(d, 945, 720, "1 CĂN HỘ", F(BVP, 50), WHITE, INK, pad=(30, 14))
    im.convert("RGB").save(out / "4a-nha-giua.jpg", quality=92)


def v4b(out):
    """4B: như 4A, thêm huy hiệu GẤP 4 LẦN bên Việt Nam để gây tò mò."""
    im = _split()
    _top_scrim(im)
    d = ImageDraw.Draw(im)
    for cx, lab, num, ncol in ((470, "TRUNG QUỐC", "20 NĂM", WHITE), (1470, "VIỆT NAM", "81 NĂM", YEL)):
        pill(d, cx, 86, lab, F(BVP, 62), RED, YEL, pad=(44, 18), r=22)
        text(d, (cx, 285), num, F(ANTON, 240), ncol, stroke=14)
    for name, x, h in (("pudgy_v_genz_cn_lieflat", 60, 520), ("pudgy_v_genz_vn_grad", 1220, 660)):
        ch = prop(name, h)
        shadow(im, ch, (x, H - ch.height + 20))
    # huy hiệu tròn đỏ GẤP 4
    cx, cy, r = 1010, 640, 120
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse((cx - r, cy - r + 14, cx + r, cy + r + 14), fill=(0, 0, 0, 120))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    d = ImageDraw.Draw(im)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=RED, outline=WHITE, width=10)
    text(d, (cx, cy - 34), "GẤP", F(BVP, 48), WHITE)
    text(d, (cx, cy + 34), "4 LẦN", F(ANTON, 76), YEL)
    im.convert("RGB").save(out / "4b-gap-4-lan.jpg", quality=92)


def v4c(out):
    """4C: số đặt trên khung nền tối bo góc kèm dòng NĂM LƯƠNG, nhân vật rất to."""
    im = _split(dark_l=0.6)
    d = ImageDraw.Draw(im)
    for cx, lab, num, ncol in ((460, "TRUNG QUỐC", "20", WHITE), (1480, "VIỆT NAM", "81", YEL)):
        box = (cx - 300, 40, cx + 300, 440)
        ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(ov).rounded_rectangle(box, radius=50, fill=(10, 12, 28, 200))
        im.alpha_composite(ov)
        d = ImageDraw.Draw(im)
        d.rounded_rectangle(box, radius=50, outline=ncol, width=6)
        text(d, (cx, 100), lab, F(BVP, 56), ncol)
        text(d, (cx, 250), num, F(ANTON, 210), ncol)
        text(d, (cx, 392), "NĂM LƯƠNG", F(BVP, 44), WHITE)
    for name, x, h in (("pudgy_v_genz_cn_lieflat", 40, 560), ("pudgy_v_genz_vn_grad", 1180, 640)):
        ch = prop(name, h)
        shadow(im, ch, (x, H - ch.height + 30))
    d = ImageDraw.Draw(im)
    pill(d, 945, 560, "MUA 1 CĂN HỘ", F(BVP, 50), YEL, INK, pad=(30, 14))
    im.convert("RGB").save(out / "4c-khung-so.jpg", quality=92)


def v4d(out):
    """4D: Việt Nam chiếm 2/3 khung, Trung Quốc thu nhỏ bên trái, số 81 NĂM khổng lồ."""
    im = _split(top=760, bot=640)
    _top_scrim(im, a=150)
    _glow(im, 1350, 280, 320, (255, 180, 40), 100)
    d = ImageDraw.Draw(im)
    pill(d, 350, 80, "TRUNG QUỐC", F(BVP, 52), RED, YEL, pad=(36, 16), r=20)
    text(d, (350, 230), "20 NĂM", F(ANTON, 160), WHITE, stroke=10)
    pill(d, 1340, 86, "VIỆT NAM", F(BVP, 66), RED, YEL, pad=(46, 18), r=22)
    text(d, (1340, 365), "81 NĂM", F(ANTON, 290), YEL, stroke=16)
    for name, x, h in (("pudgy_v_genz_cn_lieflat", 30, 420), ("pudgy_v_genz_vn_grad", 1020, 540)):
        ch = prop(name, h)
        shadow(im, ch, (x, H - ch.height + 20))
    d = ImageDraw.Draw(im)
    pill(d, 1700, 840, "1 CĂN HỘ", F(BVP, 54), WHITE, INK, pad=(32, 16))
    im.convert("RGB").save(out / "4d-viet-nam-to.jpg", quality=92)


def remix4(out):
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    for f in (v4a, v4b, v4c, v4d):
        f(out)
