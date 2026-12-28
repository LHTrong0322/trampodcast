"""Tờ khung hình THẬT của video dài đã dựng, để AI tự soát trước khi gửi Trọng (Trọng 28/12: "bạn làm xong hãy tự soát lại 1 lượt").

Mỗi cảnh lấy 1 khung gần cuối cảnh (lúc mọi chữ, thẻ, số đã hiện hẳn, máy quay đã đẩy vào), ghép thành tờ có số cảnh.
Workflow dialogue-render đẩy các tờ lên nhánh `qc-frames` (thư mục <tên kịch bản>/), máy Claude kéo về xem được
(máy Claude không tải được artifact GitHub). Nhánh `qc-frames` chỉ giữ 1 commit, ghi đè mỗi lượt, không làm nặng repo.

Dùng: python3 frame_sheets.py out/video.mp4 out/rig-spec.json out/qc-frames
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent


def _font(size: int):
    try:
        return ImageFont.truetype(str(ROOT / "fonts" / "BeVietnamPro-Bold.ttf"), size)
    except Exception:
        return ImageFont.load_default()


def grab(video: Path, t: float, out: Path, w: int = 640) -> bool:
    r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{max(0.0, t):.2f}", "-i", str(video), "-frames:v", "1",
                        "-vf", f"scale={w}:-2", "-q:v", "4", str(out)], capture_output=True, timeout=120)
    return r.returncode == 0 and out.exists()


def make(video: Path, spec: Path, out_dir: Path, per: int = 12, cols: int = 3) -> list[Path]:
    shots = json.loads(spec.read_text(encoding="utf-8"))["shots"]
    out_dir.mkdir(parents=True, exist_ok=True)
    tmp = out_dir / "_f"
    tmp.mkdir(exist_ok=True)
    cw, ch, cap = 640, 360, 70
    files = []
    for n in range(0, len(shots), per):
        part = shots[n:n + per]
        rows = (len(part) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * cw + (cols + 1) * 14, rows * (ch + cap) + (rows + 1) * 14 + 46), "#FFFFFF")
        d = ImageDraw.Draw(sheet)
        d.text((14, 10), f"Khung thật sau khi dựng · cảnh {n + 1} đến {n + len(part)} / {len(shots)}", font=_font(24), fill="#1C1A2E")
        for j, s in enumerate(part):
            k = n + j
            t = s["start"] + max(0.2, s["dur"] - 0.3)   # khung cuối cảnh: lúc mọi món đã hiện, số đã đếm xong
            f = tmp / f"{k + 1:03d}.jpg"
            x0 = 14 + (j % cols) * (cw + 14)
            y0 = 46 + 14 + (j // cols) * (ch + cap + 14)
            if grab(video, t, f):
                sheet.paste(Image.open(f).convert("RGB").resize((cw, ch)), (x0, y0))
            d.rectangle([x0, y0, x0 + 70, y0 + 32], fill="#F2B705")
            d.text((x0 + 8, y0 + 4), f"#{k + 1}", font=_font(22), fill="#1C1A2E")
            line = str(s.get("line", ""))
            d.text((x0, y0 + ch + 6), (line[:80] + (" ..." if len(line) > 80 else "")), font=_font(16), fill="#333333")
            d.text((x0, y0 + ch + 30), f"{int(t) // 60:02d}:{t % 60:05.2f}", font=_font(16), fill="#888888")
        p = out_dir / f"frames-{n // per + 1:02d}.jpg"
        sheet.save(p, quality=82)
        files.append(p)
    for f in tmp.glob("*.jpg"):
        f.unlink()
    tmp.rmdir()
    return files


if __name__ == "__main__":
    if len(sys.argv) < 4:
        print(__doc__)
        sys.exit(2)
    for p in make(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])):
        print(p)
