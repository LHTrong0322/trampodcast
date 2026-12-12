"""Chạy: python branding/make_intro_phu_thuy_B.py <thư mục khung>, rồi ghép bằng ffmpeg ra assets/brand/intro-phu-thuy-B-*.mp4.
Intro thương hiệu bản B (Trọng 12/12, chọn "Bản mới"): avatar phù thuỷ mới, nền giấy sáng cùng tông video kể chuyện,
đồng xu vàng bay vào xoay 3D rồi lật thành avatar, chữ bật từng chữ cái, kết bằng vòng tròn khép (iris)."""
import math, random, subprocess, sys, wave, struct
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

R = Path(__file__).resolve().parents[1]   # gốc repo
OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
FPS, DUR = 30, 4.2
N = int(FPS * DUR)
INK, PAPER, GOLD, GOLD_D, BLUE = (28, 26, 46), (251, 248, 241), (255, 201, 60), (214, 150, 20), (52, 116, 246)
F_XB = str(R / "fonts/BeVietnamPro-ExtraBold.ttf"); F_B = str(R / "fonts/BeVietnamPro-Bold.ttf")
AV = Image.open(R / "assets/kit/props/pudgy_v_wizard.png").convert("RGBA")

def ease_out(x): x = min(1, max(0, x)); return 1 - (1 - x) ** 3
def back_out(x, s=1.9):
    x = min(1, max(0, x)); x -= 1; return x * x * ((s + 1) * x + s) + 1
def clamp(x): return min(1, max(0, x))

def avatar_disc(D):
    """Avatar tròn: nền xanh nhạt, viền mực + viền vàng dày, giống huy hiệu."""
    S = 4 * D
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((0, 0, S, S), fill=INK)
    g = int(S * 0.035); d.ellipse((g, g, S - g, S - g), fill=GOLD)
    g2 = int(S * 0.085); d.ellipse((g2, g2, S - g2, S - g2), fill=INK)
    g3 = int(S * 0.10); d.ellipse((g3, g3, S - g3, S - g3), fill=(214, 230, 255))
    inner = S - 2 * g3
    a = AV.resize((int(inner * 1.08), int(inner * 1.08)), Image.LANCZOS)
    mask = Image.new("L", (S, S), 0); ImageDraw.Draw(mask).ellipse((g3, g3, S - g3, S - g3), fill=255)
    layer = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    layer.paste(a, (g3 - int(inner * 0.04), g3 + int(inner * 0.02)), a)
    layer.putalpha(Image.composite(layer.getchannel("A"), Image.new("L", (S, S), 0), mask))
    im.alpha_composite(layer)
    return im.resize((D, D), Image.LANCZOS)

def coin(D):
    S = 4 * D
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((0, 0, S, S), fill=INK)
    g = int(S * 0.04); d.ellipse((g, g, S - g, S - g), fill=GOLD_D)
    g2 = int(S * 0.12); d.ellipse((g2, g2, S - g2, S - g2), fill=GOLD)
    f = ImageFont.truetype(F_XB, int(S * 0.5))
    d.text((S / 2, S / 2 + S * 0.02), "$", font=f, fill=GOLD_D, anchor="mm", stroke_width=int(S * 0.012), stroke_fill=INK)
    d.ellipse((S * 0.22, S * 0.18, S * 0.42, S * 0.3), fill=(255, 240, 190))
    return im.resize((D, D), Image.LANCZOS)

def text_sprite(t, size, font, fill, stroke=0, sfill=INK):
    f = ImageFont.truetype(font, size * 2)
    bb = f.getbbox(t, stroke_width=stroke * 2)
    w, h = bb[2] - bb[0] + 8, bb[3] - bb[1] + 8
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((4 - bb[0], 4 - bb[1]), t, font=f, fill=fill, stroke_width=stroke * 2, stroke_fill=sfill)
    return im.resize((w // 2, h // 2), Image.LANCZOS)

def star(r, col=GOLD):
    S = r * 8; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5; rr = S / 2 if i % 2 == 0 else S / 4.6
        pts.append((S / 2 + rr * math.cos(a), S / 2 + rr * math.sin(a)))
    d.polygon(pts, fill=col, outline=INK, width=max(2, S // 22))
    return im.resize((r * 2, r * 2), Image.LANCZOS)

def paste_c(base, sp, cx, cy, sx=1.0, sy=1.0, alpha=1.0, rot=0):
    if sx <= 0.01 or sy <= 0.01 or alpha <= 0.01: return
    w, h = max(1, int(sp.width * sx)), max(1, int(sp.height * sy))
    s = sp.resize((w, h), Image.BILINEAR)
    if rot: s = s.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alpha < 1: s.putalpha(s.getchannel("A").point(lambda v: int(v * alpha)))
    base.alpha_composite(s, (int(cx - s.width / 2), int(cy - s.height / 2)))

def shadow_of(sp, blur=18, op=0.28):
    a = sp.getchannel("A").point(lambda v: int(v * op))
    sh = Image.new("RGBA", sp.size, INK + (0,)); sh.putalpha(a)
    pad = blur * 3; big = Image.new("RGBA", (sp.width + pad * 2, sp.height + pad * 2), (0, 0, 0, 0))
    big.alpha_composite(sh, (pad, pad)); return big.filter(ImageFilter.GaussianBlur(blur))

def background(W, H):
    bg = Image.new("RGBA", (W, H), PAPER + (255,)); d = ImageDraw.Draw(bg)
    step = 56 if W > H else 54
    for x in range(0, W, step):
        for y in range(0, H, step):
            d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(225, 219, 205))
    return bg

def render(W, H, tag):
    wide = W > H
    D = int(H * 0.46) if wide else int(W * 0.62)
    disc, cn = avatar_disc(D), coin(int(D * 0.62))
    disc_sh = shadow_of(disc)
    ts = int(H * 0.085) if wide else int(W * 0.092)
    title = "SMART PENGUIN"
    letters = [text_sprite(c, ts, F_XB, INK) if c != " " else None for c in title]
    adv = [ImageFont.truetype(F_XB, ts).getlength(c) for c in title]
    pill_txt = text_sprite("INSIGHTS", int(ts * 0.78), F_XB, INK)
    tag_txt = text_sprite("Tài chính cho người mới bắt đầu", int(ts * 0.44), F_B, INK)
    st_big, st_sm = star(int(D * 0.07)), star(int(D * 0.045))
    bg = background(W, H)
    cx = W * (0.30 if wide else 0.5); cy = H * (0.5 if wide else 0.36)
    tx = W * (0.665 if wide else 0.5); ty = H * (0.40 if wide else 0.665)
    random.seed(3)
    sparks = [(random.uniform(0, 2 * math.pi), random.uniform(0.55, 1.0), random.uniform(0.6, 1.2)) for _ in range(14)]
    orbit = [(i * 2 * math.pi / 5, (st_big if i % 2 == 0 else st_sm)) for i in range(5)]
    for i in range(N):
        t = i / FPS
        fr = bg.copy(); d = ImageDraw.Draw(fr)
        # lớp nền: dải nến mờ chạy ngang (gợi biểu đồ), lệch theo thời gian cho có chiều sâu
        for k in range(9):
            bx = (k / 9) * W + (t * 26) % (W / 9); bh = H * (0.08 + 0.05 * math.sin(k * 1.7))
            by = H * (0.82 if wide else 0.9) - bh * 0.5
            col = (210, 232, 214) if k % 3 else (247, 214, 210)
            d.rounded_rectangle((bx - 9, by, bx + 9, by + bh), 6, fill=col)
            d.line((bx, by - 18, bx, by + bh + 18), fill=col, width=3)
        # 0 đến 0,75 giây: đồng xu bay vào xoay 3D
        if t < 0.95:
            p = ease_out(t / 0.75)
            x0, y0 = (W * 1.08, H * 0.85) if wide else (W * 1.1, H * 0.7)
            x = x0 + (cx - x0) * p; y = y0 + (cy - y0) * p - math.sin(p * math.pi) * H * 0.18
            spin = abs(math.cos(t * 16)) if t < 0.75 else abs(math.cos(0.75 * 16)) * (1 - clamp((t - 0.75) / 0.2))
            sc = 0.6 + 0.4 * p
            for j in range(1, 5):   # vệt sáng phía sau
                q = max(0, p - j * 0.05); xx = x0 + (cx - x0) * q; yy = y0 + (cy - y0) * q - math.sin(q * math.pi) * H * 0.18
                paste_c(fr, st_sm, xx, yy, 0.6, 0.6, alpha=0.5 - j * 0.1, rot=t * 200)
            paste_c(fr, cn, x, y, sc * max(0.04, spin), sc)
        # 0,75 giây: chớp sáng + vòng toả
        if 0.72 < t < 1.3:
            q = clamp((t - 0.72) / 0.5); r = D * (0.45 + 0.6 * ease_out(q)); w = max(2, int(22 * (1 - q)))
            d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=GOLD, width=w)
            for a, s1, s2 in sparks:
                rr = D * (0.5 + 0.55 * ease_out(q) * s1)
                paste_c(fr, st_sm, cx + rr * math.cos(a), cy + rr * math.sin(a), 0.7 * s2 * (1 - q), 0.7 * s2 * (1 - q), rot=a * 50)
        # 0,9 giây trở đi: avatar lật mở (xoay quanh trục dọc) rồi nảy
        if t >= 0.9:
            p = clamp((t - 0.9) / 0.45)
            sx = back_out(p, 1.4); sy = 0.9 + 0.1 * back_out(clamp((t - 0.9) / 0.6), 2.4)
            fl = math.sin(max(0, t - 1.4) * 2.2) * 0.012   # thở nhẹ
            bob = math.sin(max(0, t - 1.4) * 2.6) * H * 0.008
            fr.alpha_composite(disc_sh.resize((max(1, int(disc_sh.width * sx)), int(disc_sh.height * 0.92))),
                               (int(cx - disc_sh.width * sx / 2), int(cy + D * 0.06 - disc_sh.height * 0.46 + bob)))
            paste_c(fr, disc, cx, cy + bob, sx * (1 + fl), sy * (1 + fl))
            if t > 1.25:   # sao bay vòng quanh avatar
                k = ease_out((t - 1.25) / 0.5)
                for a0, sp in orbit:
                    a = a0 + t * 0.9; rr = D * 0.62 * k
                    paste_c(fr, sp, cx + rr * math.cos(a), cy + rr * math.sin(a) * 0.85 + bob, k, k, rot=a * 40)
        # 1,25 đến 2,2 giây: chữ SMART PENGUIN bật từng chữ cái
        tw = sum(adv); x = tx - tw / 2
        for j, (sp, a) in enumerate(zip(letters, adv)):
            if sp is not None:
                st = 1.25 + j * 0.045; p = clamp((t - st) / 0.32)
                if p > 0:
                    yy = ty - (1 - ease_out(p)) * ts * 0.9
                    s = back_out(p, 2.2)
                    paste_c(fr, sp, x + a / 2, yy, s, s, alpha=clamp(p * 2.5))
            x += a
        # 1,85 giây: nhãn vàng INSIGHTS trượt vào
        p = clamp((t - 1.85) / 0.4)
        if p > 0:
            pw, ph = pill_txt.width + ts * 0.9, pill_txt.height + ts * 0.36
            py = ty + ts * 1.15; px = tx + (1 - ease_out(p)) * (W * 0.12)
            sk = (1 - ease_out(p)) * 10
            pill = Image.new("RGBA", (int(pw) + 12, int(ph) + 12), (0, 0, 0, 0)); pd = ImageDraw.Draw(pill)
            pd.rounded_rectangle((8, 8, pw + 8, ph + 8), int(ph / 2), fill=INK)
            pd.rounded_rectangle((0, 0, pw, ph), int(ph / 2), fill=GOLD, outline=INK, width=4)
            pill.alpha_composite(pill_txt, (int((pw - pill_txt.width) / 2), int((ph - pill_txt.height) / 2)))
            paste_c(fr, pill, px, py, 1, 1, alpha=clamp(p * 2), rot=sk)
        # 2,3 giây: dòng phụ
        p = clamp((t - 2.3) / 0.4)
        if p > 0:
            paste_c(fr, tag_txt, tx, ty + ts * 2.15 + (1 - ease_out(p)) * 20, 1, 1, alpha=p)
        # 3,65 giây trở đi: vòng tròn khép lại quanh avatar (iris), cắt vào video
        if t > 3.65:
            q = ease_out((t - 3.65) / 0.5)
            rmax = math.hypot(W, H); r = rmax * (1 - q) + 1
            m = Image.new("L", (W, H), 255); ImageDraw.Draw(m).ellipse((cx - r, cy - r, cx + r, cy + r), fill=0)
            blk = Image.new("RGBA", (W, H), INK + (255,)); fr = Image.composite(blk, fr, m)
        fr.convert("RGB").save(OUT / f"{tag}_{i:04d}.png")
    print(tag, "frames", N)

def sound(path):
    sr = 44100; n = int(sr * DUR); buf = [0.0] * n
    def add_tone(t0, freqs, dur, vol, decay):
        s0 = int(t0 * sr)
        for k in range(int(dur * sr)):
            if s0 + k >= n: break
            tt = k / sr; env = math.exp(-tt * decay) * min(1, tt * 400)
            buf[s0 + k] += vol * env * sum(math.sin(2 * math.pi * f * tt) for f in freqs) / len(freqs)
    def add_whoosh(t0, dur, vol):
        random.seed(7); s0 = int(t0 * sr); prev = 0.0
        for k in range(int(dur * sr)):
            x = k / (dur * sr); env = math.sin(math.pi * x) ** 2
            prev = prev * 0.92 + random.uniform(-1, 1) * 0.08
            buf[s0 + k] += vol * env * prev * 6
    add_whoosh(0.0, 0.75, 0.35)
    add_tone(0.74, [1568, 2349, 3136], 1.4, 0.45, 3.2)   # tiếng "ting" đồng xu
    add_tone(0.76, [2637, 3951], 0.9, 0.18, 5.0)
    for j in range(5):   # lách cách nhẹ khi chữ bật
        add_tone(1.25 + j * 0.13, [1200 + j * 120], 0.08, 0.08, 40)
    add_tone(1.86, [784, 1175], 0.6, 0.2, 6.0)
    add_whoosh(3.6, 0.5, 0.25)
    peak = max(abs(v) for v in buf) or 1
    with wave.open(str(path), "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes(b"".join(struct.pack("<h", int(v / peak * 0.8 * 32767)) for v in buf))

if __name__ == "__main__":
    which = sys.argv[2] if len(sys.argv) > 2 else "both"
    if which in ("both", "wide"): render(1920, 1080, "wide")
    if which in ("both", "tall"): render(1080, 1920, "tall")
    sound(OUT / "intro.wav")
