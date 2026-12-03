"""Trọng 03/12: tranh minh hoạ lời thoại (cảnh chèn) cho khuôn đối thoại, Codex vẽ cùng nét Pudgy với dàn nhân vật.
Ảnh ra: assets/cast/insert/<tên>.jpg (dọc 2:3, có nền đầy đủ).

    python draw_inserts.py <tên>=<mô tả cảnh tiếng Anh> [<tên>=<mô tả> ...]
    python draw_inserts.py --library      # vẽ mọi tranh trong assets/cast/insert/library.json chưa có ảnh
"""
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import draw_cast as DC

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "assets" / "cast" / "insert"
STYLE = ("Flat 2D cartoon illustration in EXACTLY the same art style as the attached reference: thick dark outlines, "
         "soft flat colors, cute chubby Pudgy-style penguins. Vertical 2:3 full-bleed scene with a complete background "
         "(no white background, no border). No text, no letters, no numbers, no logos anywhere in the image. Scene: ")


def main(args: list[str]) -> int:
    if args[:1] == ["--library"]:
        lib = json.loads((OUT / "library.json").read_text(encoding="utf-8"))
        args = [f"{k}={v['en']}" for k, v in lib.items() if not k.startswith("_") and not (OUT / f"{k}.jpg").exists()]
        print(f"{len(args)} tranh cần vẽ", flush=True)
    jobs = []
    for a in args:
        name, _, desc = a.partition("=")
        # id bắt đầu "bg/": draw_cast KHÔNG xoá nền (tranh cảnh cần nền đầy đủ)
        jobs.append({"id": f"bg/insert_{name}", "ref": ROOT / "assets" / "mascot" / "reference.png",
                     "dst": OUT / f"{name}.png", "size": "1024x1536", "prompt": STYLE + desc})
    logd = OUT / "logs"
    logd.mkdir(parents=True, exist_ok=True)
    t0 = time.time()

    def run(j):
        try:
            ok = DC.codex_draw(j, logd)
            if ok:   # lưu JPG cho nhẹ repo (tranh có nền đầy đủ, không cần trong suốt)
                from PIL import Image
                Image.open(j["dst"]).convert("RGB").save(j["dst"].with_suffix(".jpg"), quality=88, optimize=True, progressive=True)
                j["dst"].unlink()
        except Exception as ex:
            ok = False
            print("   ", j["id"], ex, flush=True)
        print(("OK " if ok else "LỖI ") + j["id"], f"{time.time() - t0:.0f}s", flush=True)
        return ok

    with ThreadPoolExecutor(3) as ex:
        res = list(ex.map(run, jobs))
    return 0 if all(res) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
