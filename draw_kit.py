"""Trọng 03/12: vẽ bộ đồ nghề cố định (assets/kit/kit.json) bằng Codex trên Mac, mọi món theo CÙNG 1 tờ mẫu nét.

Làm như Lóng: không vẽ tranh mới cho từng video, mà có 1 bộ phông trống + nhân vật + đạo cụ dùng đi dùng lại,
máy tự ghép cảnh. Món đã có thì bỏ qua, nên chạy lại bao nhiêu lần cũng được (chỉ vẽ món còn thiếu).

    python draw_kit.py                     # vẽ mọi món còn thiếu
    python draw_kit.py --first a b c       # vẽ các món này trước (vd món video sắp dựng cần)
    python draw_kit.py --redo props/bomb   # vẽ lại 1 món chưa đạt
    python draw_kit.py --sheet             # chỉ làm trang duyệt assets/kit/review.html

Ảnh ra:
    assets/kit/sets/<tên>.jpg      phông trống dọc 2:3, nền đầy đủ, không nhân vật
    assets/kit/props/<tên>.png     đạo cụ nền trong suốt
    assets/mascot/<tư thế>.png     tư thế mới của Smart Penguin (thò vào góc, ăn bỏng ngô...)
"""
from __future__ import annotations

import html
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import draw_cast as DC

ROOT = Path(__file__).resolve().parent
KIT = ROOT / "assets" / "kit"
SHEET = KIT / "style_sheet.png"
MASCOT = ROOT / "assets" / "mascot"

STYLE = ("Use the attached sheet ONLY as the art style reference and match it EXACTLY: flat 2D cartoon, thick dark "
         "brown-black outlines of the same weight, soft flat colors with one simple shade, the same warm palette. "
         "Do not copy the characters or scenes of the sheet. ")
NO_TEXT = " No text, no letters, no numbers, no logos anywhere."


def load() -> dict:
    return json.loads((KIT / "kit.json").read_text(encoding="utf-8"))


def jobs(kit: dict, redo: set[str]) -> list[dict]:
    out = []
    for name, s in kit["sets"].items():
        dst = KIT / "sets" / f"{name}.jpg"
        if "file" in s or (dst.exists() and f"sets/{name}" not in redo):
            continue
        out.append({"id": f"bg/set_{name}", "key": name, "kind": "sets", "ref": SHEET, "dst": dst.with_suffix(".png"), "jpg": True,
                    "size": "1024x1536",
                    "prompt": STYLE + f"Vertical 2:3 empty background set: {s['en']}. Eye-level view, the floor or ground "
                              "fills the bottom third and is flat and EMPTY in the middle so characters can stand on "
                              "it later. No characters, no animals, no people." + NO_TEXT})
    # Trọng 04/12 (video dài 16:9): bản NGANG của từng phông, vẽ lại từ chính phông dọc để vẫn là cùng 1 nơi, cùng đồ vật
    for name, s in kit["sets"].items():
        vert = ROOT / s["file"] if "file" in s else KIT / "sets" / f"{name}.jpg"
        dst = KIT / "sets_wide" / f"{name}.jpg"
        if not vert.exists() or (dst.exists() and f"wide/{name}" not in redo):
            continue
        out.append({"id": f"bg/wide_{name}", "key": name, "kind": "wide", "ref": vert, "dst": dst.with_suffix(".png"),
                    "jpg": True, "size": "1536x1024",
                    "prompt": ("Redraw the attached vertical scene as a WIDE horizontal 3:2 view of the SAME place: same objects, "
                               "same colors, same lighting, EXACTLY the same flat cartoon art style and outline weight, "
                               "simply extended to the left and right. Eye-level view, the floor or ground fills the bottom "
                               "third and is flat and EMPTY in the middle so characters can stand on it. No characters, "
                               "no animals, no people." + NO_TEXT)})
    for name, p in kit["props"].items():
        dst = KIT / "props" / f"{name}.png"
        if name.startswith("_") or dst.exists() and f"props/{name}" not in redo:
            continue
        out.append({"id": f"prop/{name}", "key": name, "kind": "props", "ref": SHEET, "dst": dst, "size": "1024x1024",
                    "prompt": STYLE + f"Draw ONE single object only: {p['en']}. Centered, filling about 80% of the "
                              "frame, slight front view, TRANSPARENT background, no ground shadow, no scene."
                              + NO_TEXT})
    for pose, how in kit["cameos"].items():
        dst = MASCOT / f"{pose}.png"
        if dst.exists() and f"cameos/{pose}" not in redo:
            continue
        out.append({"id": f"cameo/{pose}", "key": pose, "kind": "cameos", "ref": MASCOT / "reference.png", "dst": dst, "size": "1024x1024",
                    "prompt": ("Keep the character in the attached reference image EXACTLY the same: same face, blue "
                               "bandana, mirrored sunglasses, white lab coat, same colors. " + DC.STYLE +
                               f". New pose: {how}. Full body unless the pose says otherwise, the character only, "
                               "TRANSPARENT background." + NO_TEXT)})
    return out


def review_page(kit: dict) -> Path:
    def cell(f: Path, label: str) -> str:
        rel = html.escape(str(Path("../..") / f.relative_to(ROOT))) if f.exists() else ""
        img = f'<img src="{rel}">' if rel else '<div class="miss">chưa có</div>'
        return f"<figure>{img}<figcaption>{html.escape(label)}</figcaption></figure>"
    rows = [("Phông", [cell(ROOT / s["file"] if "file" in s else KIT / "sets" / f"{n}.jpg", n)
                       for n, s in kit["sets"].items()]),
            ("Đạo cụ", [cell(KIT / "props" / f"{n}.png", n) for n in kit["props"] if not n.startswith("_")]),
            ("Smart Penguin thò vào", [cell(MASCOT / f"{n}.png", n) for n in kit["cameos"]])]
    page = KIT / "review.html"
    page.write_text(
        "<!doctype html><meta charset=utf-8><title>Duyệt bộ đồ nghề</title><style>"
        "body{font:15px system-ui;margin:24px;background:#f3f4f7;color:#141833}.row{display:flex;flex-wrap:wrap;gap:12px}"
        "figure{margin:0;background:repeating-conic-gradient(#e3e5ec 0 25%,#fff 0 50%) 0 0/18px 18px;border-radius:10px;padding:6px}"
        "img{width:170px;height:170px;object-fit:contain;display:block}figcaption{text-align:center;padding-top:4px}"
        ".miss{width:170px;height:170px;display:grid;place-items:center;color:#999}</style><h1>Duyệt bộ đồ nghề</h1>"
        "<p>Món chưa đạt: <code>python draw_kit.py --redo props/tên</code></p>"
        + "".join(f"<h2>{t}</h2><div class=row>{''.join(c)}</div>" for t, c in rows), encoding="utf-8")
    return page


def main(args: list[str]) -> int:
    kit = load()
    if args[:1] == ["--sheet"]:
        print(review_page(kit))
        return 0
    redo = set(args[args.index("--redo") + 1:]) if "--redo" in args else set()
    first = args[args.index("--first") + 1:] if "--first" in args else []
    first = [f for f in first if not f.startswith("--")]
    todo = jobs(kit, redo)
    if redo:   # --redo: chỉ vẽ lại đúng các món ghi, không vẽ thêm món thiếu khác (tránh trùng với lượt đang chạy)
        todo = [j for j in todo if j["kind"] + "/" + j["key"] in redo]
    todo.sort(key=lambda j: (first.index(j["key"]) if j["key"] in first else len(first)))
    print(f"{len(todo)} món cần vẽ", flush=True)
    logd = KIT / "logs"
    logd.mkdir(parents=True, exist_ok=True)
    t0 = time.time()

    def run(j):
        try:
            ok = DC.codex_draw(j, logd)
            if ok and j.get("jpg"):   # phông có nền đầy đủ: lưu JPG cho nhẹ repo
                from PIL import Image
                Image.open(j["dst"]).convert("RGB").save(j["dst"].with_suffix(".jpg"), quality=88, optimize=True,
                                                         progressive=True)
                j["dst"].unlink()
            elif ok:   # đạo cụ, tư thế: 768 px là đủ nét (món to nhất cao khoảng 700 px trên khung), repo nhẹ hơn 3 lần
                from PIL import Image
                im = Image.open(j["dst"])
                im.thumbnail((768, 768), Image.LANCZOS)
                im.save(j["dst"], optimize=True)
        except Exception as ex:
            ok = False
            print("   ", j["id"], ex, flush=True)
        print(("OK " if ok else "LỖI ") + j["id"], f"{time.time() - t0:.0f}s", flush=True)
        return ok

    with ThreadPoolExecutor(3) as ex:
        res = list(ex.map(run, todo))
    review_page(kit)
    return 0 if all(res) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
