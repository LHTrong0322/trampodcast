"""Ghép bản thử 2 (Blender 2.5D + Manim): khung hình từng cảnh của Blender + đoạn intro thương hiệu
+ lớp đồ hoạ Manim trong suốt phủ lên trên + giọng lượt 9 trộn nhạc nền (mix.wav của rig_test.py).

Chạy: python style2_combine.py --frames out/frames --mg out/mg/mg.mov --mix work/mix.wav --out out/thu2-blender-manim.mp4
Khung thiếu (máy dựng hỏng giữa chừng) thì lặp khung liền trước và ghi rõ trong log, để vẫn có bản xem.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", default="hybrid-test/rig-nvda60.json")
    ap.add_argument("--frames", default="out/frames")
    ap.add_argument("--mg", default="out/mg/mg.mov")
    ap.add_argument("--mix", required=True)
    ap.add_argument("--out", default="out/thu2-blender-manim.mp4")
    ap.add_argument("--work", default="work/seq")
    a = ap.parse_args()
    spec = json.loads((ROOT / a.spec).read_text(encoding="utf-8"))
    fps, W, H = spec["fps"], spec["width"], spec["height"]
    seq = Path(a.work)
    if seq.exists():
        shutil.rmtree(seq)
    seq.mkdir(parents=True)
    k = 0
    missing = 0
    last: Path | None = None
    for shot in spec["shots"]:
        n = int(round(shot["dur"] * fps))
        if shot["kind"] == "video":
            tmp = seq.parent / f"vid_{shot['id']}"
            tmp.mkdir(parents=True, exist_ok=True)
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(ROOT / shot["video"]), "-an",
                            "-vf", f"fps={fps},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}",
                            "-frames:v", str(n), str(tmp / "%04d.png")], check=True)
            src = [tmp / f"{i:04d}.png" for i in range(1, n + 1)]
        else:
            d = Path(a.frames) / shot["id"]
            src = [d / f"{i:04d}.png" for i in range(1, n + 1)]
        for f in src:
            k += 1
            if f.exists():
                last = f
            else:
                missing += 1
                if last is None:
                    raise SystemExit(f"Thiếu khung đầu tiên {f}")
            (seq / f"{k:05d}.png").symlink_to(last.resolve())
        print(f"Cảnh {shot['id']}: {n} khung", flush=True)
    if missing:
        print(f"⚠️ Thiếu {missing} khung, đã lặp khung liền trước", flush=True)
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    cmd = ["ffmpeg", "-y", "-loglevel", "error",
           "-framerate", str(fps), "-i", str(seq / "%05d.png"),
           "-i", a.mg, "-i", a.mix,
           "-filter_complex", f"[1:v]fps={fps},format=rgba[mg];[0:v]format=rgba[bg];[bg][mg]overlay=0:0:shortest=0:eof_action=pass,format=yuv420p[v]",
           "-map", "[v]", "-map", "2:a", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
           "-c:a", "aac", "-b:a", "192k", "-t", str(spec["duration"]), "-movflags", "+faststart", str(out)]
    subprocess.run(cmd, check=True)
    print(f"Xong: {out} ({k} khung)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
