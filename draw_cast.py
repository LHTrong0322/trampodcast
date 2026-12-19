"""Trọng 03/12: vẽ thư viện nhân vật và nền cho khuôn video đối thoại, chạy 1 lần trên Mac.

Dùng Codex CLI (đăng nhập ChatGPT gói Plus, tính vào quota Plus, không tốn credit Claude).
Codex vẽ xong lưu thẳng file PNG vào assets/cast/<nhân vật>/<tư thế>.png, rồi script tạo trang duyệt
assets/cast/review.html để Trọng mở bằng trình duyệt, không cần Claude xem từng ảnh.

    python draw_cast.py                  # vẽ mọi tư thế, nền còn thiếu
    python draw_cast.py --only fomo      # chỉ 1 nhân vật (hoặc "bg" cho nền)
    python draw_cast.py --redo fomo/cry  # vẽ lại 1 ảnh chưa đạt
    python draw_cast.py --dry-run        # chỉ in danh sách sẽ vẽ
"""
from __future__ import annotations

import argparse
import html
import json
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CAST = ROOT / "assets" / "cast"
STYLE_REF = ROOT / "assets" / "mascot" / "reference.png"
STYLE = ("Pudgy Penguins art style: chubby round penguin body, thick black outlines, flat colors, simple shading, "
         "clean vector cartoon look")
# Trọng 05/12: nhân vật mới = ĐÚNG con Pudgy Penguin gốc (mẫu assets/mascot/reference.png), chỉ đổi 1 chi tiết nhỏ
# làm dấu hiệu nhận ra (mũ, kính, găng...). Trọng có giấy phép Pudgy. Không vẽ chim cánh cụt thường, không vẽ người.
# Trọng 05/12: màu thân ngẫu nhiên như bộ NFT, không đồng bộ 1 màu. Nhân vật ghi "color" trong cast.json thì dùng màu đó.
PUDGY_COLORS = ["classic black", "soft light sky blue", "soft pastel pink", "warm light grey", "chocolate brown",
                "deep navy blue", "soft lilac purple", "mint green"]
# Trọng 15/12: "vẽ penguin vector thì nhiều màu đa dạng lên nhé, sao cứ 1 màu mãi thế". Nhân vật MỚI lấy màu thân
# trong dải nhiều màu dưới đây (không đen, không xanh đen), cố định theo tên nhân vật để mọi dáng của 1 người cùng màu.
# Ghi màu vào "body" của kit.json để board_long.py check soát được (mỗi video tối đa 1 con thân đen).
PUDGY_BODY_COLORS = ["soft mint green", "soft lilac purple", "soft pastel pink", "warm light grey", "soft light sky blue",
                     "chocolate brown", "butter yellow", "soft coral red", "teal", "peach"]


def body_color(who: str) -> str:
    """Màu thân cố định cho 1 nhân vật (theo tên, bỏ phần dáng sau dấu _), không bao giờ đen."""
    import hashlib
    key = (who or "").split("_")[0].lower()
    return PUDGY_BODY_COLORS[int(hashlib.md5(key.encode()).hexdigest(), 16) % len(PUDGY_BODY_COLORS)]
PUDGY_SHEET = CAST / "pudgy_nft_ref.png"   # 10 ô NFT Pudgy Penguins thật (OpenSea), Trọng 05/12: "tham khảo bộ NFT y hệt"
PUDGY = ("The attached sheet shows real Pudgy Penguins NFTs. Draw ONE new Pudgy Penguin in EXACTLY that NFT art style, "
         "as if it were one more NFT from the collection: same framing (portrait from the chest up, character facing "
         "the viewer, slightly turned), same head and body shape: the top of the head is a smooth, perfectly ROUND "
         "dome (no point, no tuft, no crest), the body widens gently below it like the NFTs, taller than wide, not fat, same big white face patch with a soft point at the bottom, small black dot "
         "eyes set wide apart with a tiny white shine, small soft pink oval cheeks, tiny orange triangle beak, thick "
         "black outlines, flat colors, no gradients. Body color: {color}, with the white face. "
         "Add only ONE trait, given below. TRANSPARENT background (no colored square), no text, no logos. "
         "Everything else stays the original Pudgy Penguin. ")


def load(path: Path = CAST / "cast.json") -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def jobs(cast: dict, only: set[str] | None = None, redo: set[str] | None = None) -> list[dict]:
    """Danh sách ảnh cần vẽ: ảnh chưa có, hoặc ảnh ghi trong redo (dạng "fomo/cry", "bg/studio")."""
    redo = redo or set()
    out = []
    for cid, c in (cast.get("characters") or {}).items():
        if only and cid not in only or not c.get("poses"):
            continue
        d = ROOT / c["dir"]
        if not (d / "reference.png").exists() and c.get("desc"):   # nhân vật mới: vẽ mẫu gốc trước, tư thế vẽ ở lượt sau
            out.append({"id": f"{cid}/reference", "dst": d / "reference.png", "ref": PUDGY_SHEET, "size": "1024x1024",
                        "prompt": (PUDGY.replace("{color}", c.get("color") or body_color(cid))
                                   + f"The ONE trait: {c['desc']}. Friendly expression.")})
            continue
        for pose, how in c["poses"].items():
            dst = d / f"{pose}.png"
            if dst.exists() and f"{cid}/{pose}" not in redo:
                continue
            out.append({"id": f"{cid}/{pose}", "dst": dst, "ref": d / "reference.png", "size": "1024x1024",
                        "prompt": (f"Keep the character in the attached reference image EXACTLY the same: same face, same "
                                   f"head shape, same clothing and colors ({c['desc']}). {STYLE}. New pose: {how}. "
                                   + ("Same Pudgy NFT framing as the reference (chest-up portrait, round head), show the "
                                      "flippers when the pose needs them. " if c.get("color") else "Full body, centered. ")
                                   + "The character only, TRANSPARENT background, no text, no logos.")})
    if not only or "bg" in only:
        for name, how in (cast.get("backgrounds") or {}).items():
            dst = CAST / "bg" / f"{name}.png"
            if dst.exists() and f"bg/{name}" not in redo:
                continue
            out.append({"id": f"bg/{name}", "dst": dst, "ref": STYLE_REF, "size": "1024x1536",
                        "prompt": (f"Use the attached image ONLY as an art style reference ({STYLE}); do not draw that "
                                   f"character. Vertical 9:16 background scene: {how}. Leave the lower half fairly "
                                   "simple so characters can stand there. No text, no logos.")})
    return out


def codex_draw(job: dict, logdir: Path) -> bool:
    work = Path(tempfile.mkdtemp(prefix="cast-"))
    shutil.copy(job["ref"], work / "ref.png")
    out = work / "out.png"
    try:   # Trọng 19/12: soát và nâng cấp prompt trước khi gửi (prompt_review.py, không tốn lượt Gemini; tắt: PROMPT_REVIEW=0)
        import prompt_review as PR
        entry = job.get("entry") or {}
        kind = "person" if entry.get("person") or job.get("kind") == "cameos" else job.get("kind")
        job["prompt"] = PR.upgrade_image(job["prompt"], {"kind": kind, "body": entry.get("body")},
                                         logdir / "prompt-review.jsonl", job.get("id", ""))
    except Exception as ex:
        print("   ! soát prompt bỏ qua:", str(ex)[:120], flush=True)
    ask = (f"Generate ONE image with your image generation tool, size {job['size']}. {job['prompt']}\n"
           f"Save the final image as {out}. Do nothing else.")
    t0 = time.time()
    # "--": không có thì cờ -i nuốt luôn câu lệnh vẽ (lỗi đã gặp 03/12)
    r = subprocess.run(["codex", "exec", "--enable", "image_generation", "--skip-git-repo-check", "-s", "workspace-write",
                        "-C", str(work), "-i", str(work / "ref.png"), "--", ask],
                       capture_output=True, text=True, timeout=900,
                       stdin=subprocess.DEVNULL)   # stdin để mở thì codex chờ đọc mãi (kẹt 03/12 16:02)
    (logdir / (job["id"].replace("/", "_") + ".log")).write_text((r.stdout or "") + (r.stderr or ""), encoding="utf-8")
    if not out.exists():
        cands = sorted((p for p in work.rglob("*.png") if p.name != "ref.png" and p.stat().st_mtime >= t0),
                       key=lambda p: p.stat().st_mtime)
        if not cands:
            return False
        out = cands[-1]
    job["dst"].parent.mkdir(parents=True, exist_ok=True)
    shutil.copy(out, job["dst"])
    if not job["id"].startswith("bg/"):
        clear_background(job["dst"])
    return True


def clear_background(path: Path, tol: int = 28) -> bool:
    """Ảnh nhân vật phải nền trong suốt. Codex đôi khi trả nền phẳng (xám/trắng): xoá phần nền nối với 4 góc.
    Trả True nếu có xoá."""
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        print("   ! chưa có Pillow, bỏ qua bước xoá nền", file=sys.stderr)
        return False
    im = Image.open(path).convert("RGBA")
    w, h = im.size
    if im.getpixel((0, 0))[3] < 10 and im.getpixel((w - 1, h - 1))[3] < 10:
        return False   # đã trong suốt
    mark = (255, 0, 255, 0)
    for xy in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)):
        if im.getpixel(xy)[3] > 0:
            ImageDraw.floodfill(im, xy, mark, thresh=tol)
    px = im.load()
    for y in range(h):
        for x in range(w):
            if px[x, y] == mark:
                px[x, y] = (0, 0, 0, 0)
    im.save(path)
    return True


def review_page(cast: dict, path: Path = CAST / "review.html") -> Path:
    """Trang duyệt: mỗi nhân vật 1 hàng ảnh, mở bằng trình duyệt."""
    rows = []
    groups = [(c.get("name", cid), ROOT / c["dir"], list((c.get("poses") or {}).keys()) or
               sorted(p.stem for p in (ROOT / c["dir"]).glob("*.png")))
              for cid, c in (cast.get("characters") or {}).items()]
    groups.append(("Nền", CAST / "bg", list((cast.get("backgrounds") or {}).keys())))
    for name, d, names in groups:
        cells = []
        for n in names:
            f = d / f"{n}.png"
            rel = Path("../..") / f.relative_to(ROOT) if f.exists() else None
            img = f'<img src="{html.escape(str(rel))}">' if rel else '<div class="miss">chưa có</div>'
            cells.append(f'<figure>{img}<figcaption>{html.escape(n)}</figcaption></figure>')
        rows.append(f"<h2>{html.escape(name)}</h2><div class=row>{''.join(cells)}</div>")
    path.write_text(
        "<!doctype html><meta charset=utf-8><title>Duyệt dàn nhân vật</title><style>"
        "body{font:15px system-ui;margin:24px;background:#f3f4f7;color:#141833}"
        ".row{display:flex;flex-wrap:wrap;gap:14px}figure{margin:0;background:"
        "repeating-conic-gradient(#e3e5ec 0 25%,#fff 0 50%) 0 0/18px 18px;border-radius:10px;padding:8px}"
        "img{width:200px;height:200px;object-fit:contain;display:block}figcaption{text-align:center;padding-top:6px}"
        ".miss{width:200px;height:200px;display:grid;place-items:center;color:#999}</style>"
        "<h1>Duyệt dàn nhân vật</h1><p>Ảnh chưa đạt: <code>python draw_cast.py --redo fomo/cry</code></p>"
        + "".join(rows), encoding="utf-8")
    return path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="", help="vd fomo,buffett,bg")
    ap.add_argument("--redo", default="", help="vd fomo/cry,bg/studio")
    ap.add_argument("--jobs", type=int, default=3)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    cast = load()
    todo = jobs(cast, {x for x in a.only.split(",") if x} or None, {x for x in a.redo.split(",") if x})
    print(f"Cần vẽ {len(todo)} ảnh: " + ", ".join(j["id"] for j in todo))
    if a.dry_run or not todo:
        print("Trang duyệt:", review_page(cast))
        return
    if not shutil.which("codex"):
        sys.exit("Chưa cài Codex CLI (npm i -g @openai/codex), rồi chạy codex login")
    logdir = CAST / ".logs"
    logdir.mkdir(exist_ok=True)
    t0 = time.time()

    def one(j):
        ok = codex_draw(j, logdir)
        print(f"  {'OK ' if ok else 'LỖI'} {j['id']} ({time.time() - t0:.0f}s)", flush=True)
        return ok
    with ThreadPoolExecutor(max_workers=max(1, a.jobs)) as ex:
        res = list(ex.map(one, todo))
    print(f"Xong {sum(res)}/{len(res)} ảnh trong {time.time() - t0:.0f}s. Trang duyệt: {review_page(cast)}")


if __name__ == "__main__":
    main()
