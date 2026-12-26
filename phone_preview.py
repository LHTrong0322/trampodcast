"""Xem thử Short và ảnh bìa trên màn hình điện thoại thật (Trọng 26/12: "bạn chỉ cắt sơ sài mà chưa tính đến hiển thị thực tế").

Mỗi Short và mỗi ảnh bìa phải qua bước này TRƯỚC khi gửi Trọng duyệt:
  1. Vùng an toàn (safe_issues): phụ đề, logo, tiêu đề, nhãn phần của Short không nằm dưới nút, chữ, thanh điều hướng của app
     (YouTube Shorts, TikTok, Facebook Reels). Nội dung chính của ảnh bìa nằm trong ô vuông giữa (lưới kênh cắt bìa về 1:1,
     4:5 hoặc 3:4 nên phần trên, dưới bìa có thể mất).
  2. Ảnh xem thử (preview_*): ảnh bìa đặt trong lưới kênh YouTube, lưới TikTok, lưới Facebook ở đúng cỡ trên điện thoại;
     khung đầu Short đặt dưới lớp giao diện mô phỏng của từng app. Người soát (Claude, AG) NHÌN ảnh này rồi mới gửi.

Toạ độ trên khung 1080x1920. Vùng app che là ước lượng thận trọng gộp từ hướng dẫn "safe zone" phổ biến cho 3 app
(app đổi giao diện theo máy và phiên bản), nên lấy hợp của cả 3 cho chắc.

Lệnh:
  python phone_preview.py cover --covers out/covers --out out/previews/luoi.jpg
  python phone_preview.py short --video out/shorts/x-01-....mp4 --cover out/covers/x-01-thumb.jpg --out out/previews/x-01.jpg
"""
from __future__ import annotations

import argparse
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent
FONTS = ROOT / "fonts"
W, H = 1080, 1920

# vùng app che trên khung 1080x1920 (x0, y0, x1, y1): hợp của YouTube Shorts, TikTok, Facebook Reels
UNSAFE = {
    "đỉnh (thanh tìm kiếm, tab Dành cho bạn)": (0, 0, W, 170),
    "cột nút bên phải (thích, bình luận, chia sẻ)": (930, 860, W, 1760),
    "đáy (tên kênh, chú thích, nhạc, thanh điều hướng)": (0, 1490, W, H),
}
COVER_CORE = (40, 420, W - 40, 1500)   # ô vuông giữa: lưới 1:1 giữ y 420..1500; mọi chữ chính của bìa phải nằm trong đây
CROPS = {"9:16": (0, 0, W, H), "3:4": (0, 240, W, 1680), "4:5": (0, 285, W, 1635), "1:1": (0, 420, W, 1500)}


def _f(size: int, name: str = "BeVietnamPro-ExtraBold.ttf") -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONTS / name), size)


def _hit(a, b) -> bool:
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def safe_issues(boxes: dict[str, tuple]) -> list[str]:
    """boxes: tên phần tử -> (x0, y0, x1, y1) trên khung Short 1080x1920. Trả các chỗ bị app che."""
    out = []
    for name, b in boxes.items():
        for zone, z in UNSAFE.items():
            if _hit(b, z):
                out.append(f"{name} nằm dưới {zone}")
    return out


def cover_issues(boxes: dict[str, tuple]) -> list[str]:
    """Chữ chính của ảnh bìa phải nằm trọn trong ô vuông giữa, để lưới kênh cắt 1:1, 4:5, 3:4 vẫn còn đủ."""
    x0, y0, x1, y1 = COVER_CORE
    return [f"{n} ra ngoài ô vuông giữa ({b[1]:.0f} đến {b[3]:.0f}), lưới kênh sẽ cắt mất" for n, b in boxes.items()
            if b[0] < x0 or b[1] < y0 or b[2] > x1 or b[3] > y1]


# ---------------------------------------------------------------- lớp giao diện mô phỏng

def _rail(d: ImageDraw.ImageDraw, x: int, ys: list[int], labels: list[str]):
    for y, lb in zip(ys, labels):
        d.ellipse((x - 46, y - 46, x + 46, y + 46), fill=(255, 255, 255, 70), outline=(255, 255, 255, 230), width=5)
        d.text((x, y + 70), lb, font=_f(30, "BeVietnamPro-Bold.ttf"), fill=(255, 255, 255, 235), anchor="mm")


def ui_overlay(img: Image.Image, app: str) -> Image.Image:
    """Phủ lên khung Short 1080x1920 các nút, chữ của app (mô phỏng gần đúng vị trí, cỡ)."""
    im = img.convert("RGBA").resize((W, H))
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    grad = Image.new("RGBA", (W, 520), (0, 0, 0, 0)); gd = ImageDraw.Draw(grad)
    for y in range(520):
        gd.line((0, y, W, y), fill=(0, 0, 0, int(150 * y / 520)))
    ov.alpha_composite(grad, (0, H - 520))
    fb, fr = _f(40), _f(34, "BeVietnamPro-Regular.ttf")
    if app == "youtube":
        d.text((60, 110), "Shorts", font=_f(48), fill="white", anchor="lm")
        for x in (870, 990):
            d.ellipse((x - 34, 76, x + 34, 144), outline="white", width=5)
        _rail(d, 990, [1060, 1210, 1360, 1510, 1660], ["12N", "Không thích", "320", "Chia sẻ", "Phối lại"])
        d.ellipse((50, 1560, 130, 1640), fill=(220, 220, 220, 255))
        d.text((150, 1600), "@smartpenguininsights", font=fb, fill="white", anchor="lm")
        d.rounded_rectangle((640, 1572, 820, 1628), 28, fill="white")
        d.text((730, 1600), "Đăng ký", font=_f(30), fill="black", anchor="mm")
        d.text((60, 1690), "Tiêu đề Short hiện ở đây, dài 1 đến 2 dòng #Shorts", font=fr, fill="white", anchor="lm")
        d.text((60, 1750), "♫ Âm thanh gốc", font=_f(30, "BeVietnamPro-Regular.ttf"), fill="white", anchor="lm")
        d.rectangle((0, 1800, W, H), fill=(15, 15, 15, 255))
        for i, lb in enumerate(["Trang chủ", "Shorts", "+", "Kênh đăng ký", "Bạn"]):
            d.text((108 + i * 216, 1860), lb, font=_f(26, "BeVietnamPro-Bold.ttf"), fill="white", anchor="mm")
        d.rectangle((0, 1794, W * 0.3, 1800), fill=(255, 0, 0, 255))
    elif app == "tiktok":
        d.text((W // 2 - 150, 120), "Đang Follow", font=_f(38, "BeVietnamPro-Bold.ttf"), fill=(255, 255, 255, 190), anchor="mm")
        d.text((W // 2 + 150, 120), "Dành cho bạn", font=_f(40), fill="white", anchor="mm")
        d.ellipse((945, 880, 1055, 990), fill=(220, 220, 220, 255), outline="white", width=4)
        _rail(d, 1000, [1100, 1260, 1420, 1580], ["12,4K", "320", "1.024", "Chia sẻ"])
        d.text((50, 1590), "@smartpenguininsights", font=fb, fill="white", anchor="lm")
        d.text((50, 1650), "Chú thích bài đăng hiện ở đây, 1 đến 2 dòng...", font=fr, fill="white", anchor="lm")
        d.text((50, 1715), "♫ âm thanh gốc - Smart Penguin", font=_f(30, "BeVietnamPro-Regular.ttf"), fill="white", anchor="lm")
        d.rectangle((0, 1790, W, H), fill=(0, 0, 0, 255))
        for i, lb in enumerate(["Trang chủ", "Bạn bè", "+", "Hộp thư", "Hồ sơ"]):
            d.text((108 + i * 216, 1855), lb, font=_f(26, "BeVietnamPro-Bold.ttf"), fill="white", anchor="mm")
    else:   # reels
        d.text((60, 110), "Reels", font=_f(48), fill="white", anchor="lm")
        _rail(d, 995, [1150, 1310, 1470, 1630], ["Thích", "Bình luận", "Chia sẻ", "..."])
        d.ellipse((50, 1560, 130, 1640), fill=(220, 220, 220, 255))
        d.text((150, 1600), "Smart Penguin Insights · Theo dõi", font=fb, fill="white", anchor="lm")
        d.text((60, 1680), "Chú thích Reel hiện ở đây... Xem thêm", font=fr, fill="white", anchor="lm")
        d.rectangle((0, 1790, W, H), fill=(255, 255, 255, 255))
    im.alpha_composite(ov)
    return im.convert("RGB")


def _phone(screen: Image.Image, label: str, w: int = 390) -> Image.Image:
    """Đặt ảnh màn hình 9:16 vào khung điện thoại cỡ thật (390 điểm ngang, như iPhone 13 đến 15)."""
    h = int(w * 16 / 9)
    sc = screen.resize((w, h), Image.LANCZOS)
    ph = Image.new("RGB", (w + 28, h + 90), (245, 246, 248))
    d = ImageDraw.Draw(ph)
    d.rounded_rectangle((0, 0, w + 27, h + 27), 44, fill=(24, 24, 28))
    ph.paste(sc, (14, 14))
    d.text(((w + 28) // 2, h + 58), label, font=_f(22, "BeVietnamPro-Bold.ttf"), fill=(30, 34, 44), anchor="mm")
    return ph


def _grid_screen(covers: list[Image.Image], ratio: str, app: str) -> Image.Image:
    """Màn hình lưới kênh 1080x1920: 3 cột, ảnh bìa cắt theo tỉ lệ ô của app, số lượt xem góc dưới."""
    scr = Image.new("RGB", (W, H), (255, 255, 255) if app != "tiktok" else (250, 250, 250))
    d = ImageDraw.Draw(scr)
    title = {"youtube": "Kênh · Shorts", "tiktok": "Hồ sơ TikTok", "facebook": "Trang Facebook · Reels", "search": "Kết quả tìm kiếm"}[app]
    d.text((W // 2, 120), title, font=_f(44), fill="black", anchor="mm")
    d.rectangle((0, 190, W, 196), fill=(230, 230, 230))
    gap = 6; cw = (W - 2 * gap) // 3
    rw, rh = {"9:16": (9, 16), "3:4": (3, 4), "4:5": (4, 5), "1:1": (1, 1)}[ratio]
    ch = cw * rh // rw
    x0, y0, x1, y1 = CROPS[ratio]
    for i, cv in enumerate(covers[:9]):
        tile = cv.convert("RGB").resize((W, H)).crop((x0, y0, x1, y1)).resize((cw, ch), Image.LANCZOS)
        x, y = (i % 3) * (cw + gap), 210 + (i // 3) * (ch + gap)
        if y + ch > H:
            break
        scr.paste(tile, (x, y))
        d.text((x + 16, y + ch - 30), "▷ 1.234", font=_f(30), fill="white", anchor="lm", stroke_width=3, stroke_fill="black")
    return scr


def preview_covers(covers: list[Path], out: Path) -> Path:
    """Ảnh bìa trong lưới YouTube (9:16), TikTok (3:4), Facebook (4:5) và 1:1 ở cỡ thật trên điện thoại."""
    ims = [Image.open(p) for p in covers]
    phones = [_phone(_grid_screen(ims, "9:16", "youtube"), "YouTube: lưới Shorts của kênh"),
              _phone(_grid_screen(ims, "3:4", "tiktok"), "TikTok: lưới hồ sơ (cắt 3:4)"),
              _phone(_grid_screen(ims, "4:5", "facebook"), "Facebook: lưới Reels (cắt 4:5)"),
              _phone(_grid_screen(ims, "1:1", "search"), "Tìm kiếm, gợi ý (cắt vuông)")]
    return _sheet(phones, out)


def _grab(video: Path, t: float) -> Image.Image:
    with tempfile.TemporaryDirectory() as td:
        f = Path(td) / "f.png"
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", str(video), "-frames:v", "1", str(f)],
                       check=True)
        return Image.open(f).convert("RGB")


def preview_short(video: Path, out: Path, cover: Path | None = None, t: float = 1.0) -> Path:
    """Khung Short (giây t) dưới giao diện YouTube Shorts, TikTok, Reels; kèm ảnh bìa trong ô lưới nếu có."""
    fr = _grab(video, t)
    phones = [_phone(ui_overlay(fr, a), lb) for a, lb in
              (("youtube", "YouTube Shorts đang phát"), ("tiktok", "TikTok đang phát"), ("reels", "Facebook Reels đang phát"))]
    if cover:
        phones.append(_phone(_grid_screen([Image.open(cover)] * 3, "3:4", "tiktok"), "Bìa trong lưới TikTok"))
    return _sheet(phones, out)


def _sheet(phones: list[Image.Image], out: Path) -> Path:
    w = sum(p.width for p in phones) + 20 * (len(phones) + 1); h = max(p.height for p in phones) + 40
    sh = Image.new("RGB", (w, h), (245, 246, 248)); x = 20
    for p in phones:
        sh.paste(p, (x, 20)); x += p.width + 20
    out.parent.mkdir(parents=True, exist_ok=True)
    sh.save(out, quality=85)
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description="Xem thử Short, ảnh bìa trên điện thoại")
    sp = p.add_subparsers(dest="cmd", required=True)
    x = sp.add_parser("cover"); x.add_argument("--covers", required=True); x.add_argument("--out", required=True)
    x = sp.add_parser("short"); x.add_argument("--video", required=True); x.add_argument("--out", required=True)
    x.add_argument("--cover"); x.add_argument("--t", type=float, default=1.0)
    a = p.parse_args(argv)
    if a.cmd == "cover":
        fs = sorted(Path(a.covers).glob("*.jpg"))
        print(preview_covers(fs, Path(a.out)))
    else:
        print(preview_short(Path(a.video), Path(a.out), Path(a.cover) if a.cover else None, a.t))


if __name__ == "__main__":
    main()
