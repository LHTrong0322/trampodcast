"""Bảng phân cảnh (storyboard) cho video dài: Trọng duyệt TRƯỚC khi dựng (Trọng chốt 14/12: "cho anh duyệt bảng phân cảnh
trước khi dựng, vì sửa trên giấy nhanh hơn sửa video nhiều. cái này okay hãy áp dụng nhé").

Mỗi cú hình một ô: ảnh khung tham chiếu (ảnh tĩnh Remotion đúng khung sẽ dựng), câu lời đọc nó phủ, chuyển động, chữ trên hình,
bảng số liệu. Không đọc giọng, không tốn lượt Gemini giọng; chỉ dùng khung đạo diễn đã chấm (hinh-long.json).

Dùng: story_long.render(..., storyboard_only=True) gọi make(); hoặc tay:
    python storyboard.py out/hinh-long.json out/storyboard/
"""
from __future__ import annotations

import json
import sys
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parent
COLS, ROWS = 3, 4
CELL_W, CELL_H, TEXT_H, GAP = 560, 315, 150, 10


def _name(x: str) -> str:
    return str(x).split("/")[-1].replace("_", " ").replace("-", " ")


def describe(sh: dict) -> tuple[str, str]:
    """(dòng hình, dòng chuyển động) của 1 cú hình, viết ngắn để Trọng đọc nhanh."""
    kind = sh.get("kind", "")
    look, move = [], []
    if kind == "scene":
        if sh.get("set"):
            look.append(f"Phông {_name(sh['set'])}")
        who = [_name(t.get("id", "")) for t in sh.get("things") or [] if t.get("id")]
        if who:
            look.append(", ".join(who[:3]) + (" ..." if len(who) > 3 else ""))
        anims = sorted({t.get("anim") for t in sh.get("things") or [] if t.get("anim")})
        if anims:
            move.append("vào: " + "/".join(anims))
        if sh.get("zoom") and sh["zoom"] != "none":
            move.append(f"máy quay {sh['zoom']}")
    elif kind == "board":
        look.append(f"Bảng {sh.get('layout', '')}: {sh.get('title', '')}".strip(" :"))
        items = [" ".join(str(i.get(k, "")) for k in ("big", "text") if i.get(k)) for i in sh.get("items") or []]
        items = [x for x in items if x]
        if items:
            look.append(" | ".join(items[:3]))
        if any(i.get("count") for i in sh.get("items") or []):
            move.append("số đếm chạy")
    elif kind == "split":
        parts = [f"{(sh.get(k) or {}).get('label', '')}".strip() for k in ("top", "bottom")]
        look.append("Chia đôi: " + " vs ".join(x for x in parts if x))
    elif kind == "subscribe":
        look.append("Màn like + đăng ký kênh")
    else:
        look.append(kind or "cú hình")
    labels = [str(lb.get("text", "")) for lb in sh.get("labels") or [] if lb.get("text")]
    if labels:
        look.append("Chữ: " + " / ".join(labels[:2]))
    for key in ("chart", "numbers", "stat", "counter"):
        if sh.get(key):
            look.append(f"Số liệu: {json.dumps(sh[key], ensure_ascii=False)[:60]}")
    return " · ".join(x for x in look if x), ", ".join(move)


def rows(story: dict, marks: list | None = None) -> list[dict]:
    """Mỗi cú hình một dòng (k đánh số từ 1 theo cả video, giống số khung bot chấm)."""
    chap = {int(k): str(n) for k, n in (marks or story.get("marks") or [])}
    out, k, cur = [], 0, ""
    for li, ln in enumerate(story["lines"]):
        cur = chap.get(li, cur)
        for si, sh in enumerate(ln.get("shots") or []):
            k += 1
            look, move = describe(sh)
            out.append({"k": k, "line": li, "shot": si, "chapter": cur, "text": ln.get("text", ""),
                        "at": sh.get("at", ""), "look": look, "move": move})
    return out


def _font(size: int, bold: bool = True):
    from PIL import ImageFont
    f = ROOT / "remotion" / "public" / "fonts" / ("BeVietnamPro-Bold.ttf" if bold else "BeVietnamPro-Regular.ttf")
    if not f.exists():
        f = ROOT / "fonts" / f.name
    try:
        return ImageFont.truetype(str(f), size)
    except Exception:
        return ImageFont.load_default()


def sheets(items: list[dict], pngs: dict[int, Path], out_dir: Path, title: str = "") -> list[Path]:
    """Ghép các ô thành tờ 3x4 (JPG). pngs: số cú hình -> ảnh khung tham chiếu (thiếu thì để ô xám)."""
    from PIL import Image, ImageDraw
    out_dir.mkdir(parents=True, exist_ok=True)
    f_num, f_txt, f_small = _font(30), _font(19, False), _font(17)
    per = COLS * ROWS
    head = 70
    res = []
    for n in range(0, len(items), per):
        part = items[n:n + per]
        rws = (len(part) + COLS - 1) // COLS
        W = COLS * CELL_W + (COLS + 1) * GAP
        H = head + rws * (CELL_H + TEXT_H + GAP) + GAP
        sh = Image.new("RGB", (W, H), "#F4F1EA")
        d = ImageDraw.Draw(sh)
        d.text((GAP + 6, 16), f"BẢNG PHÂN CẢNH {textwrap.shorten(title, 60, placeholder=' ...')}  ·  tờ {n // per + 1}/{(len(items) + per - 1) // per}".strip(),
               fill="#1E2340", font=_font(32))
        for i, x in enumerate(part):
            px = GAP + (i % COLS) * (CELL_W + GAP)
            py = head + (i // COLS) * (CELL_H + TEXT_H + GAP)
            p = pngs.get(x["k"])
            if p and Path(p).exists():
                sh.paste(Image.open(p).convert("RGB").resize((CELL_W, CELL_H)), (px, py))
            else:
                d.rectangle([px, py, px + CELL_W, py + CELL_H], fill="#C9C4B8")
                d.text((px + 20, py + CELL_H // 2 - 12), "(khung máy dựng, không có ảnh)", fill="#555", font=f_small)
            d.rectangle([px, py, px + 86, py + 44], fill="#E2504C")
            d.text((px + 8, py + 4), f"#{x['k']}", fill="white", font=f_num)
            ty = py + CELL_H + 4
            d.rectangle([px, ty - 4, px + CELL_W, ty + TEXT_H - 4], fill="white")
            lines = textwrap.wrap(f"“{x['text']}”", 52)[:3]
            for j, t in enumerate(lines):
                d.text((px + 8, ty + j * 24), t, fill="#1E2340", font=f_txt)
            y2 = ty + 3 * 24 + 2
            d.text((px + 8, y2), textwrap.shorten(x["look"], 58, placeholder=" ..."), fill="#2E7D32", font=f_small)
            if x["move"]:
                d.text((px + 8, y2 + 22), textwrap.shorten("Chuyển động: " + x["move"], 58, placeholder=" ..."),
                       fill="#8A5A00", font=f_small)
        f = out_dir / f"storyboard-{n // per + 1:02d}.jpg"
        sh.save(f, quality=82)
        res.append(f)
    return res


def write_md(items: list[dict], path: Path, title: str = "") -> Path:
    """Bản chữ của bảng phân cảnh (để sửa trên giấy: Trọng nhắn số cú hình + chỗ muốn đổi)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    out = [f"# Bảng phân cảnh: {title}", "", "Trọng duyệt bảng này trước khi dựng. Muốn sửa: nhắn số cú hình (#) + điều muốn đổi.", ""]
    cur = None
    for x in items:
        if x["chapter"] != cur:
            cur = x["chapter"]
            out += ["", f"## {cur or 'Mở đầu'}", ""]
        out.append(f"- #{x['k']} (câu {x['line'] + 1}) \"{x['text'][:140]}\": {x['look']}" + (f"; chuyển động: {x['move']}" if x['move'] else ""))
    path.write_text("\n".join(out) + "\n", encoding="utf-8")
    return path


def make(story: dict, out_dir: Path, size: tuple[int, int] = (1920, 1080), marks: list | None = None,
         title: str = "") -> list[Path]:
    """Ảnh tĩnh mọi cú hình (Remotion, như bot chấm khung) + tờ bảng phân cảnh + bản chữ. Trả danh sách tờ JPG."""
    items = rows(story, marks)
    pngs: dict[int, Path] = {}
    try:
        import story_review as RV
        for x in RV._stills(story, size, out_dir / "stills"):
            pngs[x["k"]] = x["png"]
    except Exception as ex:   # không có Remotion (vd trên Mac chưa cài) thì vẫn ra bản chữ + ô xám
        print(f"   ! không xuất được ảnh tĩnh cho bảng phân cảnh ({str(ex)[:160]})", flush=True)
    write_md(items, out_dir / "storyboard.md", title)
    return sheets(items, pngs, out_dir, title)


def main(argv: list[str]) -> int:
    story = json.loads(Path(argv[1]).read_text(encoding="utf-8"))
    out = Path(argv[2]) if len(argv) > 2 else Path("out/storyboard")
    no_stills = "--no-stills" in argv
    if no_stills:
        items = rows(story)
        write_md(items, out / "storyboard.md", story.get("title", ""))
        files = sheets(items, {}, out, story.get("title", ""))
    else:
        files = make(story, out, title=story.get("title", ""))
    print("\n".join(str(f) for f in files))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))


def send_telegram(files: list[Path], md: Path | None, caption: str) -> bool:
    """Gửi các tờ bảng phân cảnh dạng tệp (giữ nét chữ, không bị Telegram nén), gộp 10 tờ một lượt, kèm bản chữ .md.
    Không in token ra log."""
    import os
    import requests
    tok, chat = os.getenv("TELEGRAM_BOT_TOKEN"), os.getenv("TELEGRAM_CHAT_ID")
    if not tok or not chat:
        print("   ! thiếu khoá Telegram, không gửi bảng phân cảnh", flush=True)
        return False
    api = f"https://api.telegram.org/bot{tok}"
    ok = requests.post(f"{api}/sendMessage", timeout=60, data={"chat_id": chat, "text": caption[:3900]}).ok
    docs = list(files) + ([md] if md and md.exists() else [])
    for n in range(0, len(docs), 10):
        part = docs[n:n + 10]
        media, opened = [], {}
        for i, f in enumerate(part):
            key = f"f{i}"
            opened[key] = (f.name, open(f, "rb"))
            media.append({"type": "document", "media": f"attach://{key}"})
        try:
            if len(part) == 1:
                r = requests.post(f"{api}/sendDocument", timeout=300, data={"chat_id": chat},
                                  files={"document": opened["f0"]})
            else:
                r = requests.post(f"{api}/sendMediaGroup", timeout=300,
                                  data={"chat_id": chat, "media": json.dumps(media)}, files=opened)
            if not r.ok:
                print(f"   ! Telegram gửi bảng phân cảnh lỗi: {r.text[:200]}", flush=True)
                ok = False
        finally:
            for _, fh in opened.values():
                fh.close()
    return ok
