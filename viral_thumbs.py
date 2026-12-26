"""Tự động dựng bộ 3 ảnh bìa Viral chuẩn Full HD 1920x1080 (tắt nén màu 4:4:4, < 2 MB).

Gọi từ story_long.py sau khi dựng xong video dài:
  paths = viral_thumbs.make_3_thumbs(plan, out_dir, tag, story=story, video_path=long_path)
"""
from __future__ import annotations
import re

import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

W, H = 1920, 1080
S = 1.5


def _font(size: int) -> ImageFont.FreeTypeFont:
    for p in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    ):
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def _scrim(im: Image.Image, top_h: int = 315, bot_h: int = 142) -> Image.Image:
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    for y in range(top_h):
        od.line([(0, y), (W, y)], fill=(8, 12, 24, int(225 * (1 - y / top_h))))
    for y in range(H - bot_h, H):
        od.line([(0, y), (W, y)], fill=(8, 12, 24, int(190 * ((y - (H - bot_h)) / bot_h))))
    return Image.alpha_composite(im, ov)


def _pick_sets_and_chars(story: dict | None) -> tuple[list[Path], list[Path]]:
    sets_dir = Path("assets/kit/sets_wide")
    props_dir = Path("assets/kit/props")
    sets, chars = [], []
    for sh in (story or {}).get("lines") or []:
        s = sh.get("set")
        if s:
            p = sets_dir / f"{s}.jpg"
            if p.exists() and p not in sets:
                sets.append(p)
        for th in sh.get("things") or []:
            tid = str(th.get("id", ""))
            if "/" not in tid:
                p = props_dir / f"{tid}.png"
                if p.exists() and p not in chars:
                    chars.append(p)
    if len(sets) < 2 and sets_dir.exists():
        for p in sorted(sets_dir.glob("*.jpg")):
            if p not in sets:
                sets.append(p)
            if len(sets) >= 2:
                break
    if len(chars) < 2:
        for fallback in (Path("assets/mascot/cool.png"), Path("assets/mascot/shock.png")):
            if fallback.exists() and fallback not in chars:
                chars.append(fallback)
    return sets, chars


def _extract_frame(video_path: Path | None, out_jpg: Path) -> Path | None:
    if not video_path or not video_path.exists():
        return None
    try:
        dur = float(subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "default=noprint_wrappers=1:nokey=1", str(video_path)],
            text=True,
        ).strip() or "300")
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-ss", str(round(dur * 0.52, 1)),
             "-i", str(video_path), "-vframes", "1", str(out_jpg)],
            check=True,
        )
        return out_jpg if out_jpg.exists() else None
    except Exception:
        return None


def vs_number(v) -> str:
    """Số và đơn vị tách nhau một khoảng (Trọng 19/12: "20 TR" thay vì "20TR" dính quá)."""
    t = re.sub(r"\s+", " ", str(v).upper()).strip()
    t = re.sub(r"(\d)([^\d\s.,%])", r"\1 \2", t)
    return t[:9]


def make_3_thumbs(plan: dict, out_dir: Path, tag: str, story: dict | None = None,
                  video_path: Path | None = None) -> list[Path]:
    """Tạo 3 mẫu thumbnail 1920x1080 4:4:4 (2 mẫu split-screen đối lập + 1 mẫu cảnh chính có nhân vật),
    thêm mẫu 4 (2 con số đối đầu) khi kịch bản có thumb_vs."""
    out_dir.mkdir(parents=True, exist_ok=True)
    # 19/12: kịch bản chỉ định phông và nhân vật cho ảnh bìa (thumb_sets, thumb_chars: bên trái trước, bên phải sau)
    if plan.get("thumb_sets") or plan.get("thumb_chars"):
        story = {"lines": [{"set": st, "things": [{"id": ch}] if ch else []}
                           for st, ch in zip((plan.get("thumb_sets") or [None, None]) + [None],
                                             (plan.get("thumb_chars") or [None, None]) + [None]) if st or ch]}
    sets, chars = _pick_sets_and_chars(story)
    if not sets:
        return []
    bg_l = sets[0]
    bg_r = sets[-1] if len(sets) > 1 else sets[0]
    ch_l = chars[0] if chars else None
    ch_r = chars[1] if len(chars) > 1 else ch_l

    title = str(plan.get("thumb_text") or plan.get("title") or "BÀI HỌC TÀI CHÍNH").upper()[:36]
    kicker = str(plan.get("thumb_kicker") or "Cùng xuất phát từ 0 -> 2 số phận khác biệt")[:52]
    stat = str(plan.get("thumb_stat") or "10 NĂM SAU").upper()[:18]
    tag_txt = str(plan.get("thumb_tag") or plan.get("video_series") or "SMART PENGUIN").upper()[:24]

    f_huge = _font(int(64 * S))
    f_sub = _font(int(33 * S))
    f_pill = _font(int(26 * S))
    f_brand = _font(int(22 * S))

    results: list[Path] = []

    def save_jpg(im: Image.Image, name: str):
        p = out_dir / name
        im.convert("RGB").save(p, quality=97, subsampling=0, optimize=True)
        results.append(p)

    # 1. Split-screen đối lập + VS
    l_im = ImageEnhance.Brightness(ImageEnhance.Color(
        Image.open(bg_l).convert("RGBA").resize((W, H), Image.Resampling.LANCZOS)
    ).enhance(0.68)).enhance(0.78)
    r_im = ImageEnhance.Brightness(ImageEnhance.Color(
        Image.open(bg_r).convert("RGBA").resize((W, H), Image.Resampling.LANCZOS)
    ).enhance(1.15)).enhance(1.05)
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).polygon([(int(665 * S), 0), (W, 0), (W, H), (int(615 * S), H)], fill=255)
    im1 = _scrim(Image.composite(r_im, l_im, mask))
    if ch_l:
        c1 = Image.open(ch_l).convert("RGBA")
        c1.thumbnail((int(430 * S), int(430 * S)), Image.Resampling.LANCZOS)
        im1.paste(c1, (int(95 * S), int(245 * S)), c1)
    if ch_r:
        c2 = Image.open(ch_r).convert("RGBA")
        c2.thumbnail((int(450 * S), int(450 * S)), Image.Resampling.LANCZOS)
        im1.paste(c2, (int(765 * S), int(225 * S)), c2)
    div = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(div).line([(int(665 * S), int(165 * S)), (int(615 * S), H)], fill=(250, 204, 21, 180), width=int(16 * S))
    im1 = Image.alpha_composite(im1, div.filter(ImageFilter.GaussianBlur(int(8 * S))))
    d1 = ImageDraw.Draw(im1)
    d1.line([(int(665 * S), int(165 * S)), (int(615 * S), H)], fill=(255, 255, 255, 255), width=int(6 * S))
    d1.ellipse([(int(598 * S), int(410 * S)), (int(682 * S), int(494 * S))], fill=(239, 68, 68, 255), outline=(255, 255, 255, 255), width=int(5 * S))
    d1.text((int(619 * S), int(435 * S)), "VS", font=f_pill, fill=(255, 255, 255, 255))
    im1_bare = im1.copy()  # mẫu 4 viết tiêu đề riêng lên nền này
    b1 = d1.textbbox((0, 0), title, font=f_huge)
    d1.text(((W - (b1[2] - b1[0])) // 2, int(22 * S)), title, font=f_huge, fill=(250, 204, 21, 255), stroke_width=8, stroke_fill=(8, 12, 24, 255))
    b1s = d1.textbbox((0, 0), kicker, font=f_sub)
    d1.text(((W - (b1s[2] - b1s[0])) // 2, int(102 * S)), kicker, font=f_sub, fill=(255, 255, 255, 255), stroke_width=5, stroke_fill=(8, 12, 24, 255))
    d1.text((int(32 * S), int(678 * S)), "SMART PENGUIN INSIGHTS", font=f_brand, fill=(226, 232, 240, 235))
    save_jpg(im1, f"{tag}-thumb-1.jpg")

    # 2. Twist + mũi tên tăng trưởng + nhãn stat
    im2 = _scrim(Image.composite(r_im, l_im, mask))
    if ch_l:
        c1 = Image.open(ch_l).convert("RGBA")
        c1.thumbnail((int(440 * S), int(440 * S)), Image.Resampling.LANCZOS)
        im2.paste(c1, (int(85 * S), int(240 * S)), c1)
    arrow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ad = ImageDraw.Draw(arrow)
    ad.line([(int(720 * S), int(560 * S)), (int(880 * S), int(440 * S)), (int(960 * S), int(470 * S)), (int(1165 * S), int(240 * S))],
            fill=(34, 197, 94, 235), width=int(20 * S), joint="curve")
    ad.polygon([(int(1180 * S), int(222 * S)), (int(1120 * S), int(242 * S)), (int(1166 * S), int(290 * S))], fill=(34, 197, 94, 245))
    im2 = Image.alpha_composite(im2, arrow)
    if ch_r:
        c2 = Image.open(ch_r).convert("RGBA")
        c2.thumbnail((int(420 * S), int(420 * S)), Image.Resampling.LANCZOS)
        im2.paste(c2, (int(775 * S), int(255 * S)), c2)
    d2 = ImageDraw.Draw(im2)
    d2.line([(int(665 * S), int(165 * S)), (int(615 * S), H)], fill=(255, 255, 255, 255), width=int(5 * S))
    d2.rounded_rectangle([(int(920 * S), int(195 * S)), (int(1245 * S), int(247 * S))], radius=int(12 * S),
                         fill=(250, 204, 21, 250), outline=(15, 23, 42, 255), width=4)
    d2.text((int(940 * S), int(206 * S)), stat, font=f_pill, fill=(15, 23, 42, 255))
    b2 = d2.textbbox((0, 0), title, font=f_huge)
    d2.text(((W - (b2[2] - b2[0])) // 2, int(20 * S)), title, font=f_huge, fill=(255, 255, 255, 255), stroke_width=8, stroke_fill=(8, 12, 24, 255))
    d2.text(((W - (b1s[2] - b1s[0])) // 2, int(102 * S)), kicker, font=f_sub, fill=(250, 204, 21, 255), stroke_width=5, stroke_fill=(8, 12, 24, 255))
    d2.text((int(32 * S), int(678 * S)), "SMART PENGUIN INSIGHTS", font=f_brand, fill=(226, 232, 240, 235))
    save_jpg(im2, f"{tag}-thumb-2.jpg")

    # 3. Khung trích giữa video + 2 nhân vật đứng hai bên
    mid_jpg = _extract_frame(video_path, out_dir / f"_{tag}_mid.jpg")
    bg3 = Image.open(mid_jpg or bg_r).convert("RGBA").resize((W, H), Image.Resampling.LANCZOS)
    im3 = _scrim(bg3)
    if ch_l:
        c1 = Image.open(ch_l).convert("RGBA")
        c1.thumbnail((int(320 * S), int(320 * S)), Image.Resampling.LANCZOS)
        im3.paste(c1, (int(95 * S), int(315 * S)), c1)
    if ch_r:
        c2 = Image.open(ch_r).convert("RGBA")
        c2.thumbnail((int(340 * S), int(340 * S)), Image.Resampling.LANCZOS)
        im3.paste(c2, (int(915 * S), int(295 * S)), c2)
    d3 = ImageDraw.Draw(im3)
    d3.rounded_rectangle([(int(36 * S), int(20 * S)), (int(380 * S), int(62 * S))], radius=int(10 * S), fill=(250, 204, 21, 255))
    d3.text((int(52 * S), int(27 * S)), tag_txt, font=f_brand, fill=(15, 23, 42, 255))
    d3.text((int(38 * S), int(72 * S)), title, font=f_huge, fill=(255, 255, 255, 255), stroke_width=6, stroke_fill=(10, 14, 28, 255))
    d3.text((int(38 * S), int(146 * S)), kicker, font=f_sub, fill=(250, 204, 21, 255), stroke_width=4, stroke_fill=(10, 14, 28, 255))
    d3.text((int(36 * S), int(678 * S)), "SMART PENGUIN INSIGHTS", font=f_brand, fill=(226, 232, 240, 230))
    save_jpg(im3, f"{tag}-thumb-3.jpg")

    # 4. Trọng 19/12 (bà Ba): so sánh 2 con số khổng lồ trên nền split-screen, mỗi bên 1 nhãn (thumb_vs)
    vs = [x for x in (plan.get("thumb_vs") or []) if isinstance(x, dict) and x.get("value")][:2]
    if len(vs) == 2:
        # Trọng 19/12: mẫu 4 có tiêu đề riêng (thumb_vs_title), thay cho tiêu đề + dòng phụ của mẫu 1
        head4 = str(plan.get("thumb_vs_title") or "").strip()
        im4 = (im1_bare if head4 else im1).copy()
        d4 = ImageDraw.Draw(im4)
        if head4:
            head4 = head4.upper()[:40]
            size = int(64 * S)
            f_h4 = _font(size)
            while size > 30 and d4.textbbox((0, 0), head4, font=f_h4)[2] > W * 0.92:
                size -= 2
                f_h4 = _font(size)
            d4.text((W // 2, int(62 * S)), head4, font=f_h4, fill=(250, 204, 21, 255), anchor="mm",
                    stroke_width=8, stroke_fill=(8, 12, 24, 255))
            d4.text((int(32 * S), int(678 * S)), "SMART PENGUIN INSIGHTS", font=f_brand, fill=(226, 232, 240, 235))
        anton = Path("fonts/Anton-Regular.ttf")
        f_num = ImageFont.truetype(str(anton), int(H * 0.20)) if anton.exists() else _font(int(H * 0.20))
        bvp = Path("fonts/BeVietnamPro-ExtraBold.ttf")
        f_lab = ImageFont.truetype(str(bvp), int(H * 0.045)) if bvp.exists() else _font(int(H * 0.045))
        # Trọng 26/12 (Gen Z): nhãn 2 bên ("TRUNG QUỐC", "VIỆT NAM") trước đây nằm giữa khung, đè lên nhân vật, khó đọc khi thu nhỏ.
        # Giờ nhãn nằm trên dải trống ngay dưới tiêu đề, trong khung nền tối riêng, chữ to và tương phản cao; con số vẫn ở đáy.
        f_pill = ImageFont.truetype(str(bvp), int(H * 0.062)) if bvp.exists() else _font(int(H * 0.062))
        for (x, item, col) in ((0.26, vs[0], (255, 255, 255)), (0.75, vs[1], (255, 206, 60))):
            num = vs_number(item["value"])
            d4.text((int(W * x), int(H * 0.80)), num, font=f_num, fill=col, anchor="mm",
                    stroke_width=max(6, f_num.size // 14), stroke_fill=(20, 16, 30))
            lab = str(item.get("label", "")).upper()[:18]
            if lab:
                cx, cy = int(W * x), int(H * (0.215 if head4 else 0.10))
                l, t, r, b = d4.textbbox((cx, cy), lab, font=f_pill, anchor="mm")
                px, py = int(H * 0.03), int(H * 0.018)
                d4.rounded_rectangle((l - px, t - py, r + px, b + py), radius=int(H * 0.03), fill=(12, 14, 26, 235),
                                     outline=col, width=max(4, int(H * 0.006)))
                d4.text((cx, cy), lab, font=f_pill, fill=col, anchor="mm")
        save_jpg(im4, f"{tag}-thumb-4.jpg")
    # 5, 6. Trọng 20/12 (Anthropic: "ảnh bìa quá chán, cần 2 logo thay vì nhân vật ... logo phải to hơn"):
    # 2 logo thật đối đầu chiếm phần lớn khung (thumb_logos: [{logo, label}], bên phải là bên thắng, to hơn, có hào quang),
    # tiêu đề riêng thumb_logo_title. Mẫu 5 chỉ có logo, mẫu 6 thêm nhân vật nhỏ hơn logo đứng cạnh.
    lg = [x for x in (plan.get("thumb_logos") or []) if isinstance(x, dict) and x.get("logo")][:2]
    if len(lg) == 2:
        paths = [Path("assets/logos/hd") / f"{str(x['logo']).upper()}.png" for x in lg]
        paths = [p if p.exists() else Path("assets/logos") / p.name for p in paths]
        if all(p.exists() for p in paths):
            head = str(plan.get("thumb_logo_title") or plan.get("thumb_vs_title") or title).strip().upper()
            base = Image.composite(r_im, l_im, mask)
            base = ImageEnhance.Brightness(base).enhance(0.55)
            base = _scrim(base)
            for variant, with_chars in ((5, False), (6, True)):
                im = base.copy()
                sizes = (int(H * 0.40), int(H * 0.50))       # bên phải (bên thắng) to hơn
                centers = ((int(W * 0.27), int(H * 0.60)), (int(W * 0.72), int(H * 0.58)))
                if with_chars:
                    for chp, (cx, cy), sz, flip in ((ch_l, centers[0], sizes[0], False), (ch_r, centers[1], sizes[1], True)):
                        if not chp:
                            continue
                        c = Image.open(chp).convert("RGBA")
                        c.thumbnail((int(sz * 0.62), int(sz * 0.62)), Image.Resampling.LANCZOS)
                        x = cx + sz // 2 - c.width // 3 if flip else cx - sz // 2 - c.width + c.width // 3
                        im.alpha_composite(c, (max(0, min(W - c.width, x)), H - c.height - int(H * 0.06)))
                for k, (pth, (cx, cy), sz) in enumerate(zip(paths, centers, sizes)):
                    lo = Image.open(pth).convert("RGBA").resize((sz, sz), Image.Resampling.LANCZOS)
                    if k == 0:
                        lo = Image.merge("RGBA", (*ImageEnhance.Color(lo.convert("RGB")).enhance(0.55).split(), lo.split()[3]))
                    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                    gc = (250, 204, 21, 210) if k == 1 else (0, 0, 0, 150)
                    ImageDraw.Draw(glow).rounded_rectangle((cx - sz // 2 - 26, cy - sz // 2 - 26, cx + sz // 2 + 26, cy + sz // 2 + 26),
                                                           radius=int(sz * 0.26), fill=gc)
                    im = Image.alpha_composite(im, glow.filter(ImageFilter.GaussianBlur(28)))
                    im.alpha_composite(lo, (cx - sz // 2, cy - sz // 2))
                    lab = str(lg[k].get("label") or "").upper()
                    if lab:
                        d = ImageDraw.Draw(im)
                        fl = _font(int(30 * S))
                        d.text((cx, cy + sz // 2 + int(36 * S) // 2 + 8), lab, font=fl, anchor="mm", fill=(255, 255, 255, 255) if k else (203, 213, 225, 255),
                               stroke_width=6, stroke_fill=(8, 12, 24, 255))
                d = ImageDraw.Draw(im)
                vx, vy, vr = int(W * 0.495), int(H * 0.58), int(58 * S)
                d.ellipse((vx - vr, vy - vr, vx + vr, vy + vr), fill=(239, 68, 68, 255), outline=(255, 255, 255, 255), width=int(5 * S))
                d.text((vx, vy), "VS", font=_font(int(40 * S)), anchor="mm", fill=(255, 255, 255, 255))
                # tiêu đề: tối đa 2 dòng, tự thu cỡ cho vừa khung
                words, size = head.split(), int(60 * S)
                while True:
                    f_h = _font(size)
                    lines, cur = [], ""
                    for w_ in words:
                        t = (cur + " " + w_).strip()
                        if d.textbbox((0, 0), t, font=f_h)[2] <= W * 0.92 or not cur:
                            cur = t
                        else:
                            lines.append(cur); cur = w_
                    lines.append(cur)
                    if len(lines) <= 2 or size < 40:
                        break
                    size -= 4
                y = int(24 * S)
                if len(lines) == 1 and len(words) <= 5:
                    # Trọng 20/12: chữ ngắn gây tò mò ("VŨ KHÍ BÍ MẬT?") thì in thật to trên nền đỏ, đọc được cả khi bìa nhỏ
                    size = int(96 * S)
                    while size > 40 and d.textbbox((0, 0), head, font=_font(size))[2] > W * 0.78:
                        size -= 4
                    f_h = _font(size)
                    bx = d.textbbox((W // 2, y + int(8 * S)), head, font=f_h, anchor="mt")
                    pad_x, pad_y = int(34 * S), int(16 * S)
                    d.rounded_rectangle((bx[0] - pad_x, bx[1] - pad_y, bx[2] + pad_x, bx[3] + pad_y), radius=int((bx[3] - bx[1] + 2 * pad_y) / 2),
                                        fill=(220, 38, 38, 255), outline=(255, 255, 255, 255), width=int(4 * S))
                    d.text((W // 2, y + int(8 * S)), head, font=f_h, anchor="mt", fill=(255, 255, 255, 255),
                           stroke_width=5, stroke_fill=(120, 10, 10, 255))
                else:
                    for i_, ln in enumerate(lines[:2]):
                        d.text((W // 2, y), ln, font=f_h, anchor="mt", fill=(250, 204, 21, 255) if i_ == 0 else (255, 255, 255, 255),
                               stroke_width=8, stroke_fill=(8, 12, 24, 255))
                        y += int(size * 1.12)
                d.text((int(32 * S), int(678 * S)), "SMART PENGUIN INSIGHTS", font=f_brand, fill=(226, 232, 240, 235))
                save_jpg(im, f"{tag}-thumb-{variant}.jpg")
    if mid_jpg and mid_jpg.exists():
        mid_jpg.unlink(missing_ok=True)
    return results
