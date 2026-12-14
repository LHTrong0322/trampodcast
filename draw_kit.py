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
import os
import re
import shutil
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

# Trọng 12/12 (video NVIDIA làm lại): kịch bản ghi "art_style": "vector" thì món vẽ mới theo nét vector của dàn
# Pudgy vector (pudgy_v_*), không theo tờ mẫu nét 2D cũ. story_long đặt KIT_ART_STYLE=vector trong lượt dựng đó.
VSHEET = KIT / "style_sheet_vector.png"
VSTYLE = ("Use the attached sheet ONLY as the art style reference and match it EXACTLY: clean flat vector illustration "
          "like Pudgy Penguins NFT art, smooth bold black outlines of the same weight, flat fills with one soft cel shade "
          "and a small glossy highlight, slightly rounded chunky shapes, the same soft palette. "
          "Do not copy the characters of the sheet. ")


def vector_mode() -> bool:
    return os.getenv("KIT_ART_STYLE", "").strip().lower() == "vector" and VSHEET.exists()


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
                               "same colors, same lighting, EXACTLY the same art style and outline weight, "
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


MAX_NEW = 10_000   # Trọng 04/12: không giới hạn số món vẽ thêm mỗi video (trước là 4)


def can_draw() -> bool:
    """Máy này vẽ được bằng Codex không (Mac có đăng nhập, GitHub có secret CODEX_AUTH_JSON). STORY_DRAW=0 để tắt."""
    if os.getenv("STORY_DRAW", "1") == "0":
        return False
    import ai_image as AI
    try:
        return bool(AI._codex_ready() or (shutil.which("codex") and (Path.home() / ".codex" / "auth.json").exists()))
    except Exception:
        return False


def _new_id(x: str) -> str:
    return re.sub(r"[^a-z0-9_]", "", re.sub(r"[\s-]+", "_", str(x).strip().lower()))[:40]


# Trọng 07/12 (trần lượt vẽ): Codex Plus hết lượt sau khoảng 90 ảnh/ngày (03/12). Mỗi lượt chạy vẽ tối đa
# KIT_DRAW_BUDGET ảnh (mặc định 40, mỗi phông tính 2 vì có bản ngang). Chạm trần thì dừng vẽ, báo Telegram, dùng món đang có.
DRAW_BUDGET = int(os.getenv("KIT_DRAW_BUDGET", "10000"))
_drawn = 0   # số ảnh đã gọi vẽ trong lượt chạy này
MAX_NEW_SETS = 1000   # Trọng 08/12: không giới hạn số phông/món vẽ mới để tăng sáng tạo
USAGE = KIT / "usage.json"   # phông, đạo cụ từng video đã dùng: để đạo diễn tránh lặp cảnh quen


def _set_job(name: str, en: str, wide: bool) -> list[dict]:
    """Phông mới: bản dọc 2:3 theo tờ mẫu nét; video dài thì vẽ thêm bản ngang từ chính bản dọc (cùng 1 nơi)."""
    vert = KIT / "sets" / f"{name}.jpg"
    vec = vector_mode()
    jobs_ = [{"id": f"bg/set_{name}", "key": name, "kind": "sets", "ref": VSHEET if vec else SHEET, "dst": vert.with_suffix(".png"), "jpg": True,
              "size": "1024x1536",
              "prompt": (VSTYLE + "Soft depth: background slightly lighter and less detailed than the foreground. " if vec else STYLE)
                        + f"Vertical 2:3 empty background set: {en}. Eye-level view, the floor or ground "
                        "fills the bottom third and is flat and EMPTY in the middle so characters can stand on "
                        "it later. No characters, no animals, no people." + NO_TEXT}]
    if wide:
        jobs_.append({"id": f"bg/wide_{name}", "key": name, "kind": "wide", "ref": vert,
                      "dst": (KIT / "sets_wide" / f"{name}.jpg").with_suffix(".png"), "jpg": True, "size": "1536x1024",
                      "prompt": ("Redraw the attached vertical scene as a WIDE horizontal 3:2 view of the SAME place: same objects, "
                                 "same colors, same lighting, EXACTLY the same flat cartoon art style and outline weight, "
                                 "simply extended to the left and right. Eye-level view, the floor or ground fills the bottom "
                                 "third and is flat and EMPTY in the middle so characters can stand on it. No characters, "
                                 "no animals, no people." + NO_TEXT)})
    return jobs_


def _save_drawn(j: dict) -> None:
    from PIL import Image
    if j.get("jpg"):   # phông: lưu JPG cho nhẹ repo
        Image.open(j["dst"]).convert("RGB").save(j["dst"].with_suffix(".jpg"), quality=88, optimize=True, progressive=True)
        j["dst"].unlink()
    else:
        im = Image.open(j["dst"])
        im.thumbnail((768, 768), Image.LANCZOS)
        im.save(j["dst"], optimize=True)


def load_usage() -> list[dict]:
    try:
        return json.loads(USAGE.read_text(encoding="utf-8"))
    except Exception:
        return []


def story_parts(story: dict) -> tuple[list[str], list[str]]:
    """Phông và đạo cụ 1 kịch bản hình dùng."""
    sets, props = [], []

    def scene(sc: dict):
        if sc.get("set"):
            sets.append(sc["set"])
        props.extend(t.get("id", "") for t in sc.get("things") or [] if "/" not in t.get("id", "/"))
    for ln in story.get("lines") or []:
        for sh in ln.get("shots") or []:
            scene(sh)
            for half in ("top", "bottom"):
                if isinstance(sh.get(half), dict):
                    scene(sh[half])
    return sets, props


def _write_usage(rows: list[dict]) -> None:
    # giữ 40 video công khai gần nhất + 40 nháp gần nhất
    pub = sorted((r for r in rows if r.get("public")), key=lambda r: r.get("at", ""))[-40:]
    dr = sorted((r for r in rows if not r.get("public")), key=lambda r: r.get("at", ""))[-40:]
    USAGE.write_text(json.dumps(pub + dr, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def record_usage(key: str, title: str, sets: list[str], props: list[str], tag: str = "", item: str = "",
                 public_at: str = "") -> None:
    """Ghi phông, đạo cụ 1 video. Trọng 05/12: chỉ video ĐĂNG CÔNG KHAI mới tính để tránh lặp, bản sửa lúc đang dựng
    chỉ là NHÁP (public false), tới lúc đặt lịch đăng mới chuyển thành công khai (mark_public). Cùng key thì ghi đè."""
    from datetime import datetime, timezone
    rows = [r for r in load_usage() if r.get("key") != key]
    rows.append({"key": key, "tag": tag, "item": item, "public": bool(public_at),
                 "at": public_at or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ"), "title": title[:80],
                 "sets": sorted(set(sets)), "props": sorted(set(props))})
    _write_usage(rows)


def mark_public(tag: str, item: str, when: str) -> int:
    """Lúc đặt lịch đăng: nháp cùng mã (tag) + cùng mục (short1, long...) thành video công khai, mốc giờ = giờ đăng.
    Trả số dòng đã chuyển."""
    rows = load_usage()
    n = 0
    for r in rows:
        if r.get("tag") == tag and (r.get("item") or "short1") == (item or "short1"):
            r["public"], r["at"] = True, when
            n += 1
    if n:
        _write_usage(rows)
    return n


def public_videos() -> list[dict]:
    """Video công khai (đã đặt lịch đăng), mỗi video 1 dòng (video dài ghi nhiều khối thì gộp), xếp theo giờ đăng."""
    vids: dict = {}
    for r in load_usage():
        if not r.get("public"):
            continue
        k = (r.get("tag") or r.get("key"), r.get("item") or "")
        v = vids.setdefault(k, {"at": r.get("at", ""), "sets": set(), "props": set()})
        v["sets"] |= set(r.get("sets", []))
        v["props"] |= set(r.get("props", []))
    return sorted(vids.values(), key=lambda v: v["at"])


def last_seen(n: int = 10) -> dict:
    """Trọng 05/12: phông dùng cách đây bao nhiêu video CÔNG KHAI (1 = video đăng gần nhất). Nháp không tính."""
    out: dict = {}
    for ago, v in enumerate(reversed(public_videos()[-n:]), 1):
        for x in v["sets"]:
            out.setdefault(x, ago)
    return out


def draw_new(items: list[dict], wide: bool = False) -> list[str]:
    """Trọng 04/12: đạo diễn khai báo món chưa có trong bộ (vd vợ cụ Buffett) -> vẽ NGAY theo đúng tờ mẫu nét, thêm vào kit.json
    để dùng luôn và dùng lại cho video sau. items: [{"id", "kind": "person"|"prop"|"set", "vi", "en"}]. Trả danh sách id vẽ được.
    Trọng 05/12: kind "set" là PHÔNG mới (cảnh lặp mãi vài phông quen thì người xem chán), tối đa MAX_NEW_SETS mỗi lượt."""
    kit = load()
    todo = []
    n_sets = 0
    for it in items[:MAX_NEW]:
        name = _new_id(it.get("id", ""))
        en = str(it.get("en") or "").strip()
        if not name or not en or name in kit["props"] or name in kit["sets"]:
            continue
        if it.get("kind") == "set":
            if n_sets >= MAX_NEW_SETS:
                continue
            n_sets += 1
            sj = _set_job(name, en, wide)
            sj[0]["entry"] = {"vi": str(it.get("vi") or name)[:80], "en": en[:300], **({"vector": True} if vector_mode() else {})}
            sj[0]["then"] = sj[1:]
            todo.append(sj[0])
            continue
        person = it.get("kind") == "person"
        vec = vector_mode()
        if vec:   # Trọng 12/12: nét vector như dàn pudgy_v_*; người là penguin Pudgy bán thân như dàn đó
            what = (f"ONE character: a chubby Pudgy penguin caricature with the SAME head shape, eyes, blush cheeks, beak and outline "
                    f"as the penguins on the sheet, BODY FEATHER COLOR {it.get('body') or DC.body_color(it.get('who') or name)} "
                    f"(not black, not navy; white face), dressed and styled as: {en}. Upper body, 3/4 front view, expressive pose"
                    if person else f"ONE single object only: {en}. Centered, filling about 80% of the frame, slight 3/4 view so it reads as 3D")
            ref, prompt = VSHEET, VSTYLE + f"Draw {what}. TRANSPARENT background, no ground shadow, no scene." + NO_TEXT
        elif person and DC.PUDGY_SHEET.exists():   # Trọng 05/12: người vẽ theo dàn Pudgy đã duyệt, không theo tờ mẫu nét chung
            ref, prompt = DC.PUDGY_SHEET, (DC.PUDGY.replace("{color}", it.get("body") or DC.body_color(it.get("who") or name)) + f"The ONE detail that tells who it is: {en}. Full body, "
                                           "standing, facing the viewer. TRANSPARENT background, no ground shadow, no scene." + NO_TEXT)
        else:
            what = (f"ONE character: a chubby Pudgy-style penguin with the SAME body shape, eyes and outline as the penguins on the sheet, "
                    f"dressed and styled as: {en}. A friendly caricature, NOT a realistic human. Full body, standing, 3/4 front view"
                    if person else f"ONE single object only: {en}. Centered, filling about 80% of the frame, slight front view")
            ref, prompt = SHEET, STYLE + f"Draw {what}. TRANSPARENT background, no ground shadow, no scene." + NO_TEXT
        todo.append({"id": f"prop/{name}", "key": name, "kind": "props", "ref": ref, "dst": KIT / "props" / f"{name}.png",
                     "size": "1024x1024", "prompt": prompt,
                     "entry": {"vi": str(it.get("vi") or name)[:60], "en": en[:200], **({"person": True} if person else {}),
                               **({"body": it.get("body") or DC.body_color(it.get("who") or name)} if person else {}),
                               **({"vector": True} if vec else {})}})
    if not todo:
        return []
    global _drawn
    keep, cost = [], 0
    for j in todo:
        c = 1 + len(j.get("then") or [])
        if _drawn + cost + c > DRAW_BUDGET:
            break
        keep.append(j)
        cost += c
    if len(keep) < len(todo):
        skip = [j["key"] for j in todo[len(keep):]]
        msg = (f"⛔ Chạm trần vẽ {DRAW_BUDGET} ảnh/lượt (đã dùng {_drawn}). Bỏ vẽ: {', '.join(skip)}. "
               "Khung đó dùng món đang có. Cần thêm thì chạy lại với KIT_DRAW_BUDGET lớn hơn.")
        print("   " + msg, flush=True)
        try:
            import insight_publish as PB
            PB.tg_text(msg)
        except Exception:
            pass
    todo = keep
    _drawn += cost
    if not todo:
        return []
    logd = KIT / "logs"
    logd.mkdir(parents=True, exist_ok=True)

    def run(j):
        try:
            ok = DC.codex_draw(j, logd)
            if ok:
                _save_drawn(j)
                for k in j.get("then") or []:   # bản ngang của phông mới: hỏng thì video dài dùng tạm bản dọc
                    try:
                        if DC.codex_draw(k, logd):
                            _save_drawn(k)
                    except Exception as ex:
                        print("   ! vẽ bản ngang", k["key"], "lỗi:", str(ex)[:200], flush=True)
            return ok
        except Exception as ex:
            print("   ! vẽ", j["key"], "lỗi:", str(ex)[:200], flush=True)
            return False

    print(f"   Vẽ thêm {len(todo)} món mới cho bộ đồ nghề: {', '.join(j['key'] for j in todo)}", flush=True)
    with ThreadPoolExecutor(3) as ex:
        oks = list(ex.map(run, todo))
    kit = load()
    done = []
    for j, ok in zip(todo, oks):
        if ok:
            kit["sets" if j["kind"] == "sets" else "props"][j["key"]] = j["entry"]
            done.append(j["key"])
    (KIT / "kit.json").write_text(json.dumps(kit, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"   Vẽ xong {len(done)}/{len(todo)} món", flush=True)
    return done


def sync_to(other: Path) -> int:
    """GitHub: gộp món mới vẽ trong lượt chạy vào bản repo khác (nhánh main mới nhất) mà không ghi đè món người khác vừa thêm.
    Trả số món đã gộp."""
    mine = load()
    path = other / "assets" / "kit" / "kit.json"
    theirs = json.loads(path.read_text(encoding="utf-8"))
    n = 0
    for name, entry in mine["props"].items():
        f = KIT / "props" / f"{name}.png"
        if name in theirs["props"] or not f.exists():
            continue
        theirs["props"][name] = entry
        dst = other / "assets" / "kit" / "props" / f.name
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(f, dst)
        n += 1
    for name, entry in mine["sets"].items():   # Trọng 05/12: phông mới vẽ khi dựng
        f = KIT / "sets" / f"{name}.jpg"
        if name in theirs["sets"] or "file" in entry or not f.exists():
            continue
        theirs["sets"][name] = entry
        for sub in ("sets", "sets_wide"):
            g = KIT / sub / f"{name}.jpg"
            if g.exists():
                dst = other / "assets" / "kit" / sub / g.name
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy(g, dst)
        n += 1
    if USAGE.exists():   # gộp nhật ký phông/đạo cụ đã dùng (theo key, không mất dòng của lượt khác)
        up = other / "assets" / "kit" / "usage.json"
        try:
            rows = json.loads(up.read_text(encoding="utf-8")) if up.exists() else []
        except Exception:
            rows = []
        have = {r.get("key"): r for r in rows}
        add = 0
        for r in load_usage():
            old = have.get(r.get("key"))
            if old is None:
                rows.append(r)
                add += 1
            elif r.get("public") and not old.get("public"):   # bản này vừa thành công khai
                old.update(r)
                add += 1
        if add:
            up.write_text(json.dumps(rows, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
            n += add
    for f in (ROOT / "assets" / "logos").glob("*.png"):   # logo mới tải
        dst = other / "assets" / "logos" / f.name
        if not dst.exists():
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(f, dst)
            n += 1
    if n:
        path.write_text(json.dumps(theirs, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return n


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
    if args[:1] == ["--sync"]:   # python draw_kit.py --sync <thư mục repo main>
        print(f"Gộp {sync_to(Path(args[1]))} món mới")
        return 0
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
