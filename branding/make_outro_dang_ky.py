"""Đoạn kết kêu gọi like + đăng ký kênh (Trọng 15/12): avatar phù thuỷ mới, tên kênh, nút like, nút ĐĂNG KÝ, chuông.
Chạy: python branding/make_outro_dang_ky.py [16x9|9x16] -> assets/brand/outro-dang-ky-<khổ>.mp4 (không tiếng, nhạc nền
của video vẫn chạy bên dưới; không có tiếng bụp hay vút).

Mốc thời gian (giây, tính từ lúc bắt đầu câu "Nếu bạn thấy video này hữu ích..."), khớp nhịp đọc thường gặp:
  0,0  avatar bật vào, tên kênh hiện từng chữ
  1,4  hàng nút trượt lên
  2,9  bấm like (đúng chữ "like")
  3,55 bấm ĐĂNG KÝ (đúng chữ "đăng ký")
  4,0  chuông rung, đổi vàng
  sau đó giữ yên tới hết (DUR giây)
Bảng phân cảnh dùng: vid("Nếu bạn thấy video này", "assets/brand/outro-dang-ky-16x9.mp4") (board_long tự thêm nếu thiếu)."""
import math, subprocess, sys, tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

R = Path(__file__).resolve().parents[1]
FPS, DUR = 30, 9.0
N = int(FPS * DUR)
INK, PAPER, GOLD, GOLD_D = (28, 26, 46), (251, 248, 241), (255, 201, 60), (214, 150, 20)
RED, BLUE, GREY, WHITE = (229, 45, 39), (79, 141, 245), (215, 217, 224), (255, 255, 255)
F_XB = str(R / "fonts/BeVietnamPro-ExtraBold.ttf"); F_B = str(R / "fonts/BeVietnamPro-Bold.ttf")
AV = Image.open(R / "assets/kit/props/pudgy_v_wizard.png").convert("RGBA")
MASCOT = Image.open(R / "assets/mascot/point.png").convert("RGBA")
T_LIKE, T_SUB, T_BELL = 2.9, 3.55, 4.0


def clamp(x): return min(1.0, max(0.0, x))
def ease_out(x): x = clamp(x); return 1 - (1 - x) ** 3
def ease_io(x): x = clamp(x); return 3 * x * x - 2 * x * x * x
def back_out(x, s=1.7):
    x = clamp(x) - 1; return x * x * ((s + 1) * x + s) + 1


def avatar_disc(D):
    """Avatar tròn giống intro phù thuỷ: viền mực, viền vàng, nền xanh nhạt."""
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


def text_sprite(t, size, font, fill, stroke=0, sfill=INK):
    f = ImageFont.truetype(font, size * 2)
    bb = f.getbbox(t, stroke_width=stroke * 2)
    w, h = bb[2] - bb[0] + 8, bb[3] - bb[1] + 8
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((4 - bb[0], 4 - bb[1]), t, font=f, fill=fill, stroke_width=stroke * 2, stroke_fill=sfill)
    return im.resize((w // 2, h // 2), Image.LANCZOS)


def shadow_of(sp, blur=16, op=0.28):
    a = sp.getchannel("A").point(lambda v: int(v * op))
    sh = Image.new("RGBA", sp.size, INK + (0,)); sh.putalpha(a)
    pad = blur * 3; big = Image.new("RGBA", (sp.width + pad * 2, sp.height + pad * 2), (0, 0, 0, 0))
    big.alpha_composite(sh, (pad, pad)); return big.filter(ImageFilter.GaussianBlur(blur))


def paste_c(base, sp, cx, cy, sx=1.0, sy=None, alpha=1.0, rot=0.0):
    sy = sx if sy is None else sy
    if sx <= 0.01 or sy <= 0.01 or alpha <= 0.01: return
    s = sp.resize((max(1, int(sp.width * sx)), max(1, int(sp.height * sy))), Image.BICUBIC)
    if rot: s = s.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alpha < 1: s.putalpha(s.getchannel("A").point(lambda v: int(v * alpha)))
    base.alpha_composite(s, (int(cx - s.width / 2), int(cy - s.height / 2)))


def pill(w, h, fill, r=None, border=6, drop=9):
    """Nút giấy viền mực, bóng đổ cứng phía dưới (cùng nét nhãn chữ bản thử 1)."""
    r = r or h // 2
    S = 2
    im = Image.new("RGBA", ((w + border * 2) * S, (h + border * 2 + drop) * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, drop * S, (w + border * 2) * S, (h + border * 2 + drop) * S), r * S, fill=INK)
    d.rounded_rectangle((0, 0, (w + border * 2) * S, (h + border * 2) * S), r * S, fill=INK)
    d.rounded_rectangle((border * S, border * S, (w + border) * S, (h + border) * S), (r - border) * S, fill=fill)
    return im.resize((im.width // S, im.height // S), Image.LANCZOS)


def svg_path_icon(kind, size, color):
    """Ngón tay like và cái chuông vẽ bằng đa giác (không cần thư viện svg)."""
    S = size * 4
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    k = S / 24
    if kind == "like":
        d.rounded_rectangle((1 * k, 9 * k, 5 * k, 21 * k), int(0.8 * k), fill=color, outline=INK, width=int(1.1 * k))
        pts = [(7, 9), (13.6, 2.4), (14.6, 3.4), (15, 4.2), (14.7, 5.2), (14, 8), (21, 8), (23, 10), (23, 12), (20, 20), (18.5, 21), (9, 21), (7, 19)]
        d.polygon([(x * k, y * k) for x, y in pts], fill=color, outline=INK, width=int(1.1 * k))
    else:
        d.ellipse((10 * k, 19.5 * k, 14 * k, 23 * k), fill=color, outline=INK, width=int(1.0 * k))
        pts = [(12, 2.5), (13.5, 3.5), (13.5, 4.7), (18, 8), (18, 16), (20.5, 18.5), (20.5, 19.6), (3.5, 19.6), (3.5, 18.5), (6, 16), (6, 8), (10.5, 4.7), (10.5, 3.5)]
        d.polygon([(x * k, y * k) for x, y in pts], fill=color, outline=INK, width=int(1.1 * k))
    return im.resize((size, size), Image.LANCZOS)


def cursor(size):
    S = size * 4; k = S / 24
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    pts = [(5, 2), (5, 19), (9.2, 15.2), (12, 21.5), (15, 20.2), (12.3, 14), (18, 14)]
    ImageDraw.Draw(im).polygon([(x * k, y * k) for x, y in pts], fill=WHITE, outline=INK, width=int(1.4 * k))
    return im.resize((size, size), Image.LANCZOS)


def background(W, H):
    bg = Image.new("RGBA", (W, H), PAPER + (255,)); d = ImageDraw.Draw(bg)
    for x in range(0, W, 56):
        for y in range(0, H, 56):
            d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(225, 219, 205))
    glow = Image.new("L", (W, H), 0)
    ImageDraw.Draw(glow).ellipse((W * 0.5 - H * 0.55, H * 0.36 - H * 0.55, W * 0.5 + H * 0.55, H * 0.36 + H * 0.55), fill=120)
    glow = glow.filter(ImageFilter.GaussianBlur(H * 0.12))
    layer = Image.new("RGBA", (W, H), (255, 226, 150, 0)); layer.putalpha(glow)
    bg.alpha_composite(layer)
    return bg


def render(W, H, out_mp4):
    wide = W > H
    u = H / 1080 if wide else W / 1080
    bg = background(W, H)
    D = int(480 * u)
    disc = avatar_disc(D); disc_sh = shadow_of(disc, int(18 * u))
    cx, cy = W / 2, H * (0.285 if wide else 0.27)
    name = "Smart Penguin Insights"
    nsz = int(96 * u)
    letters = [text_sprite(c, nsz, F_XB, INK) if c != " " else None for c in name]
    fnt = ImageFont.truetype(F_XB, nsz); adv = [fnt.getlength(c) for c in name]; total = sum(adv)
    tag = text_sprite("Đầu tư dễ hiểu cho người mới", int(46 * u), F_B, (90, 86, 110))
    ny = cy + D * 0.5 + 82 * u
    tgy = ny + 80 * u
    # hàng nút
    by = tgy + 175 * u if wide else H * 0.70
    like_off, like_on = svg_path_icon("like", int(104 * u), WHITE), svg_path_icon("like", int(104 * u), BLUE)
    bell_off, bell_on = svg_path_icon("bell", int(124 * u), WHITE), svg_path_icon("bell", int(124 * u), GOLD)
    like_btn = pill(int(150 * u), int(150 * u), WHITE, border=int(6 * u), drop=int(8 * u))
    sub_w, sub_h = int(540 * u), int(140 * u)
    sub_red = pill(sub_w, sub_h, RED, r=int(30 * u), border=int(6 * u), drop=int(9 * u))
    sub_grey = pill(sub_w, sub_h, GREY, r=int(30 * u), border=int(6 * u), drop=int(9 * u))
    t_sub = text_sprite("ĐĂNG KÝ", int(78 * u), F_XB, WHITE)
    t_done = text_sprite("✓ ĐÃ ĐĂNG KÝ", int(56 * u), F_XB, INK) if False else text_sprite("ĐÃ ĐĂNG KÝ", int(62 * u), F_XB, INK)
    tick = text_sprite("✓", int(70 * u), "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", INK) if Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf").exists() else None
    gap = 46 * u
    row_w = like_btn.width + gap + sub_red.width + gap + bell_off.width
    x0 = W / 2 - row_w / 2
    lx = x0 + like_btn.width / 2
    sx = x0 + like_btn.width + gap + sub_red.width / 2
    bx = x0 + like_btn.width + gap + sub_red.width + gap + bell_off.width / 2
    cur = cursor(int(120 * u))
    mascot = MASCOT.resize((int(MASCOT.width * 520 * u / MASCOT.height), int(520 * u)), Image.LANCZOS)
    hearts_seed = [(-0.9, 1.0), (-0.3, 1.3), (0.4, 1.1), (0.9, 0.9)]
    frames = Path(tempfile.mkdtemp())
    for i in range(N):
        t = i / FPS
        fr = bg.copy()
        # avatar bật vào rồi thở nhẹ (scale đều cả khung, không méo như giấy)
        p = clamp(t / 0.55)
        s = back_out(p, 1.9) if p < 1 else 1 + 0.012 * math.sin((t - 0.55) * 2.4)
        bob = 0 if t < 0.55 else math.sin((t - 0.55) * 2.0) * 6 * u
        paste_c(fr, disc_sh, cx, cy + 14 * u + bob, s)
        paste_c(fr, disc, cx, cy + bob, s)
        # vòng sáng toả ra một lần khi avatar vào
        if 0.25 < t < 1.0:
            q = clamp((t - 0.25) / 0.7); r = D * (0.5 + 0.35 * ease_out(q))
            ImageDraw.Draw(fr).ellipse((cx - r, cy - r, cx + r, cy + r), outline=GOLD, width=max(1, int(14 * u * (1 - q))))
        # tên kênh hiện từng chữ
        x = W / 2 - total / 2
        for k, (sp, a) in enumerate(zip(letters, adv)):
            tk = t - 0.35 - k * 0.028
            if sp is not None and tk > 0:
                q = back_out(clamp(tk / 0.3), 2.2)
                paste_c(fr, sp, x + a / 2, ny + (1 - clamp(tk / 0.3)) * 30 * u, q, alpha=clamp(tk / 0.15))
            x += a
        if t > 1.05:
            q = clamp((t - 1.05) / 0.35)
            paste_c(fr, tag, W / 2, tgy + (1 - ease_out(q)) * 20 * u, 1.0, alpha=q)
        # hàng nút trượt lên
        if t > 1.4:
            q = ease_out((t - 1.4) / 0.5); dy = (1 - q) * 90 * u; al = clamp((t - 1.4) / 0.25)
            # like: nảy khi bấm
            lk = 1.0
            if t >= T_LIKE:
                e = t - T_LIKE; lk = 1 + 0.22 * math.exp(-e * 6) * math.sin(e * 22)
            paste_c(fr, like_btn, lx, by + dy, 1.0, alpha=al)
            paste_c(fr, like_on if t >= T_LIKE else like_off, lx, by + dy - 4 * u, lk, alpha=al,
                    rot=(-14 * math.exp(-(t - T_LIKE) * 5) * math.sin((t - T_LIKE) * 18)) if t >= T_LIKE else 0)
            # ĐĂNG KÝ: lún xuống lúc bấm rồi đổi màu
            done = t >= T_SUB
            pr = 1 - 0.08 * max(0.0, 1 - (t - T_SUB) * 6) if done else 1.0
            paste_c(fr, sub_grey if done else sub_red, sx, by + dy, pr, alpha=al)
            if done:
                w_t = t_done.width + ((tick.width + 12 * u) if tick else 0)
                if tick:
                    paste_c(fr, tick, sx - w_t / 2 + tick.width / 2, by + dy - 5 * u, pr, alpha=al)
                paste_c(fr, t_done, sx + w_t / 2 - t_done.width / 2, by + dy - 5 * u, pr, alpha=al)
            else:
                paste_c(fr, t_sub, sx, by + dy - 5 * u, pr, alpha=al)
            # chuông rung rồi vàng
            ring = 0.0
            if t >= T_BELL:
                e = t - T_BELL; ring = 22 * math.exp(-e * 1.8) * math.sin(e * 26)
            paste_c(fr, bell_on if t >= T_BELL else bell_off, bx, by + dy, 1.0, alpha=al, rot=ring)
            # tim nhỏ bay lên từ nút like sau khi bấm (không tiếng)
            if T_LIKE < t < T_LIKE + 1.6:
                e = (t - T_LIKE) / 1.6
                d = ImageDraw.Draw(fr)
                for hx, hs in hearts_seed:
                    r = 18 * u * hs * (1 - e * 0.4)
                    px, py = lx + hx * 60 * u + math.sin(e * 6 + hx) * 12 * u, by - 80 * u - e * 190 * u * hs
                    a = int(255 * (1 - e))
                    lay = Image.new("RGBA", fr.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
                    ld.ellipse((px - r, py - r, px, py), fill=(240, 80, 110, a))
                    ld.ellipse((px, py - r, px + r, py), fill=(240, 80, 110, a))
                    ld.polygon([(px - r, py - r / 2), (px + r, py - r / 2), (px, py + r)], fill=(240, 80, 110, a))
                    fr.alpha_composite(lay)
        # con trỏ: vào từ góc dưới phải, tới like, bấm, sang ĐĂNG KÝ, bấm, rồi lui ra
        path = [(T_LIKE - 0.7, W * 0.92, H * 1.05), (T_LIKE, lx + 30 * u, by + 34 * u), (T_LIKE + 0.25, lx + 30 * u, by + 34 * u),
                (T_SUB, sx + 70 * u, by + 40 * u), (T_SUB + 0.5, sx + 70 * u, by + 40 * u), (T_SUB + 1.2, W * 0.95, H * 1.08)]
        if path[0][0] <= t <= path[-1][0]:
            for (ta, xa, ya), (tb, xb, yb) in zip(path, path[1:]):
                if ta <= t <= tb:
                    q = ease_io((t - ta) / max(1e-3, tb - ta))
                    pc = 0.9 if (T_LIKE <= t < T_LIKE + 0.12 or T_SUB <= t < T_SUB + 0.12) else 1.0
                    paste_c(fr, cur, xa + (xb - xa) * q + cur.width * 0.25, ya + (yb - ya) * q + cur.height * 0.4, pc)
                    break
        # Smart Penguin chỉ tay vào nút (khung ngang), trượt vào từ phải
        if wide and t > 1.6:
            q = ease_out((t - 1.6) / 0.6)
            mx = W - mascot.width * 0.42 + (1 - q) * mascot.width
            fr.alpha_composite(mascot, (int(mx - mascot.width / 2), int(H - mascot.height + 30 * u + math.sin(t * 2) * 4 * u)))
        fr.convert("RGB").save(frames / f"{i:04d}.png")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(frames / "%04d.png"),
                    "-f", "lavfi", "-t", str(DUR), "-i", "anullsrc=r=48000:cl=stereo", "-shortest",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "medium", "-c:a", "aac", "-b:a", "128k",
                    "-movflags", "+faststart", str(out_mp4)], check=True)
    return frames


if __name__ == "__main__":
    fmt = sys.argv[1] if len(sys.argv) > 1 else "16x9"
    W, H = (1920, 1080) if fmt == "16x9" else (1080, 1920)
    out = R / f"assets/brand/outro-dang-ky-{fmt}.mp4"
    fr = render(W, H, out)
    print(out, fr)
