"""Video dài theo cách của bản thử 1 (Trọng chốt 15/12/2026: "tôi muốn quy trình mới sẽ giống hệt quy trình bạn làm đoạn đầu";
"vibe bản 1 oke chứ k phải sách giáo khoa 100%, hãy linh hoạt miễn là nó đẹp như vibe bản 1").

Khác đường cũ (story_long.py + Story.tsx, bot đạo diễn chọn cảnh từng câu):
  1. AI (Claude, Antigravity...) đọc TRỌN kịch bản đã duyệt rồi tự tay viết bảng phân cảnh boards/<tên kịch bản>.py
     (hàm trong board_kit.py) hoặc .json. Mỗi cảnh neo vào cụm chữ của câu nói, không ghi giây.
  2. Trọng duyệt bảng phân cảnh (tờ ảnh ghép thô + bản chữ) TRƯỚC khi đọc giọng, dựng.
  3. Đọc giọng như cũ (Gemini Ludo, nháp thì VieNeu), Whisper nghe lại cả file để lấy mốc từng chữ, khớp cụm chữ ra giây.
  4. Dựng bằng khuôn RigTest (remotion/src/RigTest.tsx, rig_test.py): nhân vật to, đầu nghiêng, mắt chớp, linh vật mở mỏ
     theo giọng, số đếm, ghim, dòng thời gian, thẻ phần; nhạc nền nhỏ dưới giọng, không tiếng vút, tiếng bụp.
Đường cũ để nguyên (không có "board" trong yêu cầu dựng thì chạy như trước).

Dòng lệnh (chạy trên Mac được, không cần key):
  python board_long.py check  scripts/<tên>-approved.json boards/<tên>-approved.py     # soát file ảnh + cụm chữ
  python board_long.py sheets scripts/<tên>-approved.json boards/<tên>-approved.py out/sb   # tờ bảng phân cảnh xem trước
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import re
import subprocess
import sys
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PUBLIC = ROOT / "remotion" / "public"
CTA = "Nếu bạn thấy video này hữu ích, đừng quên nhấn like và đăng ký kênh để nhận thêm nhiều video giá trị hơn nhé!"
# Trọng 15/12 duyệt: đoạn kết like + đăng ký với avatar phù thuỷ (branding/make_outro_dang_ky.py), tự phủ từ câu CTA tới hết video.
# Mốc bấm nút trong file khớp nhịp câu CTA ở trên (like 2,9 giây, đăng ký 3,55 giây tính từ chữ "Nếu"). Tắt: kịch bản ghi "outro_cta": false.
OUTRO = "assets/brand/outro-dang-ky-16x9.mp4"
OUTRO_FROM = "Nếu bạn thấy video này"
# Trọng 22/12: "outro đoạn cuối thêm 1 dòng ngắn. Yêu quý các bạn....", "áp dụng từ video sau": đọc ngay sau câu CTA,
# nằm trong đoạn kết like + đăng ký. Video đã dựng trước 22/12 ghi "outro_love": false trong kịch bản để giữ nguyên.
LOVE = "Yêu quý các bạn."
# Trọng 22/12 "chữ yêu quý các bạn bị lỗi giọng": câu 4 chữ đứng một mình bị Gemini đọc riêng một lượt (0,9 giây, hụt hơi),
# vì câu CTA ngay trước đã có sẵn trong kho nên bị tách thành lượt riêng. Gốc: câu ngắn không được đứng một mình.
# Sửa: lúc đọc, câu LOVE nhập chung một câu với câu CTA, Gemini đọc liền một hơi (cụm "CTA + Yêu quý các bạn" dùng chung
# cho mọi video nên chỉ tốn 1 lượt Gemini một lần rồi nằm trong kho).


def finish_outro(plan: dict) -> dict:
    """Nối câu CTA và câu "Yêu quý các bạn..." vào cuối lời kết (nếu thiếu). Dùng chung cho soát, đọc giọng trước và dựng,
    để giọng đọc trước trúng kho khi dựng thật."""
    out = plan.get("outro", "")
    if CTA not in out:
        out = (out.rstrip() + " " + CTA).strip()
    if plan.get("outro_love") is not False and LOVE not in out:
        out = (out.rstrip() + " " + LOVE).strip()
    plan["outro"] = out
    return plan


def with_outro(plan: dict, board: list[dict]) -> list[dict]:
    """Thêm cảnh cuối là đoạn kết like + đăng ký nếu bảng chưa có, kịch bản có câu CTA và file đoạn kết có sẵn."""
    if plan.get("outro_cta") is False or not (ROOT / OUTRO).exists():
        return board
    if any(sh.get("video") == OUTRO for sh in board):
        return board
    words = script_words(plan)
    F = Finder(words)
    i = F.find(OUTRO_FROM, 0)
    if i is None:
        print("Không thấy câu kêu gọi đăng ký trong kịch bản, không thêm đoạn kết like + đăng ký", flush=True)
        return board
    j = 0
    for sh in board:   # đoạn kết phải nằm sau mọi cảnh viết tay
        k = F.find(sh["from"], j)
        if k is not None:
            j = k + 1
    if i < j - 1:
        print("Câu kêu gọi đăng ký nằm trước cảnh cuối của bảng, không thêm đoạn kết", flush=True)
        return board
    return board + [{"from": OUTRO_FROM, "kind": "video", "video": OUTRO}]
PUNCT = re.compile(r"[.,?!:;“”\"'()…]+")
FPS, W, H = 30, 1920, 1080


# ---------- bảng phân cảnh ----------

def board_path(script: str | Path) -> Path:
    """Bảng phân cảnh mặc định của 1 kịch bản: boards/<tên kịch bản>.py (hoặc .json)."""
    stem = Path(script).stem
    for ext in (".py", ".json"):
        p = ROOT / "boards" / f"{stem}{ext}"
        if p.exists():
            return p
    return ROOT / "boards" / f"{stem}.py"


def load_board(path: str | Path) -> list[dict]:
    path = ROOT / path if not Path(path).is_absolute() else Path(path)
    if path.suffix == ".json":
        d = json.loads(path.read_text(encoding="utf-8"))
        return [dict(s) for s in (d["shots"] if isinstance(d, dict) else d)]
    sys.path.insert(0, str(ROOT))
    spec = importlib.util.spec_from_file_location(f"board_{path.stem.replace('-', '_')}", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return [json.loads(json.dumps(s)) for s in mod.SHOTS]


def board_hash(path: str | Path) -> str:
    path = ROOT / path if not Path(path).is_absolute() else Path(path)
    return hashlib.sha1(path.read_bytes()).hexdigest()[:16]


def norm(w: str) -> str:
    return PUNCT.sub("", w.lower().replace("’", "'")).strip()


def speak_headings(plan: dict) -> bool:
    """Trọng 21/12: video dài không đọc tên phần, không thẻ tóm tắt chương nữa; câu nối, câu chuyển tiếp trong lời đọc
    dẫn từ phần này sang phần kia. "heading" vẫn giữ trong kịch bản để làm mốc chương YouTube.
    Kịch bản cũ muốn đọc tên phần như trước thì ghi "speak_headings": true."""
    return bool(plan.get("speak_headings", False))


def chapter_name(heading: str) -> str:
    return re.sub(r"^\s*Phần\s+\d+\s*:\s*", "", heading or "").strip()


def script_words(plan: dict) -> list[str]:
    """Chữ của kịch bản theo đúng thứ tự đọc: hook, mở đầu, (tên phần nếu đọc, lời phần)..., kết."""
    parts = [plan.get("hook", ""), plan.get("intro", "")]
    for s in plan.get("sections", []):
        parts += ([s.get("heading", "")] if speak_headings(plan) else []) + [s.get("narration", "")]
    parts.append(plan.get("outro", ""))
    return " ".join(p for p in parts if p).split()


class Finder:
    def __init__(self, words: list[str]):
        self.raw = words
        self.n = [norm(w) for w in words]

    def find(self, phrase: str, lo: int = 0, hi: int | None = None) -> int | None:
        toks = [t for t in (norm(x) for x in str(phrase).split()) if t]
        hi = len(self.n) if hi is None else hi
        if not toks:
            return None
        for i in range(lo, max(lo, hi - len(toks) + 1)):
            if self.n[i:i + len(toks)] == toks:
                return i
        return None


def _files(sh: dict) -> list[str]:
    out = [sh.get(k) for k in ("set", "bg", "video")]
    for c in sh.get("chars", []) + sh.get("props", []):
        out += [c.get("src"), c.get("talk")]
    out += [m.get("src") for m in sh.get("mg", [])]
    return [x for x in out if x]


# Trọng 15/12: "vẽ penguin vector thì nhiều màu đa dạng lên nhé, sao cứ 1 màu mãi thế". Mỗi nhân vật penguin một màu thân
# riêng như bộ NFT Pudgy (bạc hà, tím nhạt, hồng, xám, nâu, xanh trời, vàng...). Màu thân lấy từ "body" trong kit.json,
# không có thì đọc cụm "<màu> body" trong mô tả "en". Linh vật Smart Penguin (M) giữ màu thương hiệu, không tính.
BODY_BUCKETS = [("đen", ("black", "navy", "dark", "charcoal")), ("xám", ("grey", "gray", "silver")),
                ("hồng", ("pink", "rose", "peach")), ("tím", ("purple", "lilac", "lavender", "violet")),
                ("xanh lá", ("mint", "green", "teal", "sage", "jade")), ("xanh trời", ("blue", "sky", "cyan", "aqua")),
                ("nâu", ("brown", "chocolate", "tan", "caramel")), ("vàng", ("yellow", "gold", "lemon", "cream")),
                ("đỏ", ("red", "crimson", "coral")), ("cam", ("orange",)), ("trắng", ("white", "snow"))]


def _kit_props() -> dict:
    try:
        return json.loads((ROOT / "assets" / "kit" / "kit.json").read_text(encoding="utf-8")).get("props", {})
    except Exception:
        return {}


def body_bucket(entry: dict) -> str | None:
    """Nhóm màu thân của 1 penguin trong kit.json ("body" trước, rồi "<màu> body" trong "en")."""
    txt = str(entry.get("body") or "").lower()
    if not txt:
        m = re.search(r"((?:[a-z]+[ -]){0,2}[a-z]+) body", str(entry.get("en") or "").lower())
        txt = m.group(1) if m else ""
    for name, words in BODY_BUCKETS:
        if any(re.search(rf"\b{w}", txt) for w in words):
            return name
    return None


def _who(name: str, entry: dict) -> str:
    if entry.get("who"):
        return str(entry["who"])
    base = re.sub(r"^pudgy_(v_|nft_|rivals_)?", "", name)
    return base.split("_")[0] or name


def body_colors(board: list[dict]) -> tuple[list[str], list[str]]:
    """(lỗi, cảnh báo) về màu thân penguin trong cả video: tối đa 1 nhân vật thân đen/xanh đen,
    các nhân vật khác nhau nên khác màu thân, nhân vật chưa ghi màu thân thì cảnh báo."""
    kit, who_col, warn = _kit_props(), {}, []
    for sh in board:
        for c in sh.get("chars", []):
            name = Path(str(c.get("src") or "")).stem
            e = kit.get(name)
            if not e or not e.get("person"):
                continue
            col = body_bucket(e)
            if col is None:
                warn.append(f"{name}: kit.json chưa ghi màu thân (\"body\")")
                continue
            who_col.setdefault(_who(name, e), set()).add(col)
    err = []
    dark = sorted(w for w, cs in who_col.items() if "đen" in cs)
    if len(dark) > 1:
        err.append(f"penguin thân đen/xanh đen quá nhiều ({', '.join(dark)}): mỗi video tối đa 1, vẽ lại các con khác màu thân khác (Trọng 15/12)")
    seen: dict[str, str] = {}
    for w, cs in sorted(who_col.items()):
        for col in cs:
            if col != "đen" and col in seen:
                warn.append(f"{seen[col]} và {w} cùng màu thân {col}: nên đổi 1 con cho dễ phân biệt")
            seen.setdefault(col, w)
    return err, sorted(set(warn))


def check(plan: dict, board: list[dict]) -> list[str]:
    """Lỗi chặn dựng: file ảnh thiếu, cụm chữ "from" không tìm thấy (theo thứ tự), cụm "at" không có trong cảnh,
    quá 1 nhân vật penguin thân đen (body_colors)."""
    err = list(body_colors(board)[0])
    import video_lint   # Trọng 15/12: không giọng phòng thủ trong lời đọc và chữ trên hình
    err += video_lint.hedge_issues(video_lint.plan_texts(plan))
    if not speak_headings(plan):   # Trọng 21/12: không câu "bài học cho người mới", không tóm tắt chương (kịch bản cũ ghi speak_headings giữ nguyên)
        err += video_lint.lesson_issues(plan)
        for k, sh in enumerate(board, 1):
            if sh.get("chapter"):
                err.append(f"cảnh {k}: thẻ tên phần (chapter) đã bỏ từ 21/12, tên phần không còn đọc thành tiếng. "
                           "Thay bằng cảnh của câu nối/chuyển tiếp.")
    for k, sh in enumerate(board, 1):
        err += video_lint.hedge_issues([str(m.get("text", "")) for m in sh.get("mg", [])], f"cảnh {k}: ")
        for f in _files(sh):
            if not (ROOT / f).exists():
                err.append(f"cảnh {k}: thiếu file {f}")
        if not sh.get("from"):
            err.append(f"cảnh {k}: thiếu \"from\"")
    F = Finder(script_words(plan))
    cur, idx = 0, []
    for k, sh in enumerate(board, 1):
        i = F.find(sh.get("from", ""), cur)
        if i is None:
            err.append(f"cảnh {k}: không thấy câu mở cảnh {sh.get('from')!r} (sau cảnh trước, đúng thứ tự kịch bản)")
            idx.append(None)
            continue
        idx.append(i)
        cur = i + 1
    for k, sh in enumerate(board):
        if idx[k] is None:
            continue
        nxt = next((j for j in idx[k + 1:] if j is not None), len(F.n))
        for it in sh.get("chars", []) + sh.get("props", []) + sh.get("mg", []):
            for key in ("at",):
                if it.get(key) and F.find(it[key], max(0, idx[k] - 30), min(len(F.n), nxt + 30)) is None:
                    err.append(f"cảnh {k + 1}: không thấy cụm {it[key]!r} quanh câu {sh['from']!r}")
    return err


def build_spec(plan: dict, board: list[dict], heard: list, duration: float, warn: list[str], head: dict | None = None) -> dict:
    """Ghép bảng phân cảnh với mốc chữ Whisper nghe được (heard = [(giây đầu, giây cuối, chữ)]) thành spec cho rig_test.py."""
    import word_align
    words = script_words(plan)
    times = word_align.align(words, heard, duration)
    if times is None:
        raise RuntimeError("giọng và kịch bản khớp dưới 50%, không dựng (giọng đọc lệch kịch bản?)")
    F = Finder(words)
    head_shots = [dict(s) for s in (head or {}).get("shots", [])]
    head_end = max((s["start"] + s["dur"] for s in head_shots), default=0.0)
    cur, idxs = 0, []
    for sh in board:
        i = F.find(sh["from"], cur)
        if i is None:
            raise RuntimeError(f"không tìm thấy câu mở cảnh: {sh['from']!r}")
        idxs.append(i)
        cur = i + 1
    starts = []
    for k, i in enumerate(idxs):
        st = head_end if k == 0 else round(max(times[i]["s"] - 0.12, 0), 2)
        if starts and st < starts[-1] + 0.6:
            warn.append(f"cảnh {k + 1} ({board[k]['from']!r}) sát cảnh trước ({st:.2f}s), đẩy lùi")
            st = starts[-1] + 0.6
        starts.append(st)
    ends = starts[1:] + [duration]
    out_shots = []
    for k, sh in enumerate(board):
        st, en = starts[k], ends[k]
        lo, hi = idxs[k], (idxs[k + 1] if k + 1 < len(idxs) else len(words))

        def when(item: dict, default_d: float | None) -> float | None:
            at, d = item.pop("at", None), item.pop("d", None)
            if at:
                j = F.find(at, lo, hi)
                if j is None:
                    j = F.find(at, max(0, lo - 30), min(len(words), hi + 30))
                if j is None:
                    warn.append(f"cảnh {k + 1}: không thấy cụm {at!r}, dùng đầu cảnh")
                    t = st + 0.4
                else:
                    t = times[j]["s"] + (d or 0)
            elif d is not None:
                t = st + d
            elif default_d is not None:
                t = st + default_d
            else:
                return None
            return round(min(max(t, st), en - 0.3), 2)

        def out_of(item: dict) -> None:
            oa = item.pop("out_at", None)
            if oa:
                j = F.find(oa, lo, len(words))
                if j is not None:
                    item["out"] = round(times[j]["s"] - 0.1, 2)

        s = {"start": st, "dur": round(en - st, 2), "kind": sh["kind"], "line": " ".join(words[lo:hi])}
        for key in ("set", "bg", "video"):
            if sh.get(key):
                s[key] = sh[key]
        chars, props, mgs = [], [], []
        for c in sh.get("chars", []):
            c = {k2: v for k2, v in c.items() if v is not None}
            t = when(c, None)
            if t is not None and t > st + 0.05:
                c["t"] = t
            out_of(c)
            c.setdefault("seed", round(1.1 + k * 0.73, 2))
            chars.append(c)
        for p in sh.get("props", []):
            p = {k2: v for k2, v in p.items() if v is not None}
            t = when(p, None)
            if t is not None and t > st + 0.05:
                p["t"] = t
            out_of(p)
            props.append(p)
        for m in sh.get("mg", []):
            m = {k2: v for k2, v in m.items() if v is not None}
            m["t"] = when(m, 0.3)
            out_of(m)
            mgs.append(m)
        if chars:
            s["chars"] = chars
        if props:
            s["props"] = props
        if mgs:
            s["mg"] = mgs
        if sh.get("push"):
            s["push"] = sh["push"]
        elif sh["kind"] != "video":
            x = chars[0]["x"] if (chars and sh["kind"] == "scene") else 0.5
            s["push"] = {"x": x, "y": 0.5, "z": 0.08 if sh["kind"] == "scene" else 0.04}
        _fill_empty_open(s, k, warn)
        if sh.get("grey_at"):
            j = F.find(sh["grey_at"], lo, hi)
            g = times[j]["s"] if j is not None else st + s["dur"] * 0.5
            if j is None:
                warn.append(f"cảnh {k + 1}: không thấy cụm chuyển xám {sh['grey_at']!r}")
            s["grade"] = [{"t": st, "sat": 1.1, "bright": 1.04}, {"t": round(g, 2), "sat": 1.1, "bright": 1.04},
                          {"t": round(g + 0.4, 2), "sat": 0.35, "bright": 0.86}]
        out_shots.append(s)
    base = {"fps": FPS, "width": W, "height": H,
            "music_seed": int(plan.get("music_seed") or int(hashlib.sha1(str(plan.get("title", "")).encode()).hexdigest(), 16) % 97)}
    if plan.get("music_level") is not None:   # Trọng 15/12: chỉnh độ to nhạc nền (1 = chuẩn, 0.6 = nhỏ hơn)
        base["music_level"] = float(plan["music_level"])
    base.update({k: v for k, v in (head or {}).items() if k != "shots"})
    all_shots = head_shots + out_shots
    base.update({"duration": round(duration, 2), "shots": all_shots})
    # 19/12: phụ đề không đi qua RigTest nữa (rig_test.build vốn làm rơi trường này nên video dài chưa từng có phụ đề);
    # render() in phụ đề bằng đúng công thức Short (short_cut.burn_long_subs) sau khi dựng xong.
    return base


def _fill_empty_open(s: dict, k: int, warn: list[str], gap: float = 0.8) -> None:
    """Trọng 26/12 (ảnh video Gen Z giây 16: khung giấy trống trơn, chỉ có phụ đề): cảnh bảng giấy không bối cảnh mà
    mọi nhân vật, đồ vật đều chờ cụm chữ ("at") mới hiện thì đầu cảnh là khung trống. Lỗi gốc nằm ở đây, nên tự kéo
    món hiện sớm nhất (ưu tiên nhân vật, rồi đồ vật, rồi chữ) vào ngay đầu cảnh, có ghi cảnh báo để người viết bảng biết."""
    if s.get("kind") != "board" or s.get("bg"):
        return
    st = s["start"]
    chars, props, mgs = s.get("chars", []), s.get("props", []), s.get("mg", [])
    first = min([c.get("t", st) for c in chars + props] + [m["t"] for m in mgs if m.get("t") is not None], default=None)
    if first is not None and first <= st + gap:
        return
    pick = min(chars, key=lambda c: c.get("t", st), default=None) or min(props, key=lambda p: p.get("t", st), default=None)
    if pick is not None:
        pick.pop("t", None)
    elif mgs:
        m = min((m for m in mgs if m.get("t") is not None), key=lambda m: m["t"], default=None)
        if m is None:
            return
        m["t"] = round(st + 0.3, 2)
    else:
        return
    warn.append(f"cảnh {k + 1}: bảng giấy trống ở đầu cảnh (món đầu tiên hiện sau {((first or st) - st):.1f}s), kéo 1 món vào ngay đầu cảnh")


def _build_subtitles(shots: list[dict]) -> list[dict]:
    """Tạo phụ đề từng cụm ngắn (kiểu Short Be Vietnam Pro ExtraBold) theo mốc từng cảnh."""
    import short_cut as SC
    cues: list[dict] = []
    for sh in shots:
        if sh.get("kind") == "video":
            continue
        line = " ".join(str(sh.get("line") or "").split())
        if not line:
            continue
        cs = SC.chunks(line)
        tot = sum(len(c.split()) for c in cs) or 1
        t = float(sh["start"])
        dur = float(sh["dur"])
        for c in cs:
            d = dur * len(c.split()) / tot
            cues.append({"start": round(t, 3), "end": round(t + d, 3), "text": c})
            t += d
    return cues


def chapters(plan: dict, heard: list, duration: float) -> list[tuple[float, str]]:
    """Mốc chương (giây, tên) theo lúc giọng đọc tên từng phần; mở đầu luôn 0."""
    import word_align
    words = script_words(plan)
    times = word_align.align(words, heard, duration) or []
    F = Finder(words)
    out, cur = [(0.0, "Mở đầu")], 0
    for s in plan.get("sections", []):
        key = s.get("heading", "") if speak_headings(plan) else " ".join(s.get("narration", "").split()[:6])
        i = F.find(key, cur)
        if i is not None and i < len(times):
            out.append((round(times[i]["s"], 2), chapter_name(s["heading"]) if not speak_headings(plan) else s["heading"]))
            cur = i + 1
    if plan.get("outro"):
        i = F.find(" ".join(plan["outro"].split()[:6]), cur)
        if i is not None and i < len(times):
            # Trọng 21/12: không "tóm lại"; chương cuối của video kể liền mạch tên là "Kết" (kịch bản cũ đọc tên phần giữ "Tóm lại")
            out.append((round(times[i]["s"], 2), "Tóm lại" if speak_headings(plan) else "Kết"))
    return out


# ---------- giọng ----------

def _say(t: str) -> str:
    try:
        import podcast as P
        return P.sanitize_script(t)
    except Exception:
        return t


def sentences(text: str) -> list[str]:
    return [x.strip() for x in re.split(r"(?<=[.!?…])\s+", " ".join(str(text).split())) if x.strip()]


def _voiced(plan: dict, x: str) -> dict:
    """Trọng 23/12 (video Gen Z Trung Quốc): các đoạn đối thoại hài 2 nhân vật đọc bằng giọng riêng.
    Kịch bản ghi "voice_lines": {"<câu nguyên văn>": "gemini:<Tên giọng>"}; câu không có trong đó đọc giọng dẫn chuyện."""
    ln = {"text": _say(x)}
    v = (plan.get("voice_lines") or {}).get(x)
    if v:
        ln["voice"] = v
    return ln


def spoken_lines(plan: dict) -> list[dict]:
    """Câu đọc theo thứ tự: hook, mở đầu, tên phần (nghỉ lâu), lời phần, tóm lại. Nghỉ như đường cũ (story_long)."""
    lines: list[dict] = []
    for x in sentences(" ".join(p for p in (plan.get("hook", ""), plan.get("intro", "")) if p)):
        lines.append({"text": _say(x)})
    if plan.get("brand_intro"):   # intro thương hiệu phát đúng câu chào kênh, giọng chờ intro chạy xong
        for ln in lines:
            if "chào mừng mọi người" in ln["text"].lower():
                ln["pause"] = 2.2
                break
    for s in plan.get("sections", []):
        if lines:
            lines[-1]["pause"] = max(float(lines[-1].get("pause") or 0), 1.1)
        if speak_headings(plan):
            head = {"text": _say(f"{s['heading'].rstrip('.')}."), "pause": 1.4}
            if plan.get("group_headings"):   # Trọng duyệt 18/12 (video Trump): tên phần đọc một mình thì Gemini đọc loạn,
                head["keep_with_next"] = True   # nên gửi chung lượt với câu đầu của phần; khoảng nghỉ 1,4 giây vẫn giữ sau khi cắt
            lines.append(head)
        lines += [_voiced(plan, x) for x in sentences(s.get("narration", ""))]
    for x in sentences(plan.get("outro", "")):
        if x == LOVE and lines:   # đọc liền với câu trước (câu CTA), không để câu 4 chữ đứng một mình
            lines[-1]["text"] = (lines[-1]["text"].rstrip() + " " + _say(x)).strip()
            continue
        lines.append({"text": _say(x)})
    return lines


def make_voice(plan: dict, voice: str, workdir: Path) -> tuple[Path, float]:
    """Đọc giọng cả video (kho tts-cache, xoay key như đường cũ), trả (file wav, độ dài giây)."""
    import dialogue as D
    import story as S
    spoken, cast = S._spoken({"lines": spoken_lines(plan)}, D.load_cast(), voice)
    wav, _durs, _mouths, _heard = D.speak_lines(spoken, cast, workdir, gap=S.GAP, natural=True)
    with wave.open(str(wav)) as w:
        dur = w.getnframes() / w.getframerate()
    return Path(wav), round(dur + 0.6, 2)


def hear(wav: Path) -> list[tuple[float, float, str]]:
    """Whisper nghe lại cả file giọng, mốc từng chữ."""
    import word_align
    with wave.open(str(wav)) as w:
        sr, pcm, ch = w.getframerate(), w.readframes(w.getnframes()), w.getnchannels()
    if ch != 1:
        import numpy as np
        a = np.frombuffer(pcm, np.int16).reshape(-1, ch).mean(axis=1).astype(np.int16)
        pcm = a.tobytes()
    return word_align.heard_words(pcm, sr)


# ---------- tờ bảng phân cảnh (ảnh ghép thô, không cần Remotion) ----------

def _font(size: int, bold: bool = True):
    from PIL import ImageFont
    f = ROOT / "fonts" / ("BeVietnamPro-Bold.ttf" if bold else "BeVietnamPro-Regular.ttf")
    try:
        return ImageFont.truetype(str(f), size)
    except Exception:
        return ImageFont.load_default()


def _mg_text(m: dict) -> str:
    t = m.get("type")
    if t in ("counter", "bignum"):
        to = m.get("to", 0)
        v = f"{to:,.{int(m.get('dec', 0))}f}".replace(",", ".") if isinstance(to, (int, float)) else str(to)
        return f"{m.get('prefix', '')}{v}{m.get('suffix', '')}"
    if t == "chapter":
        return f"{m.get('kicker', '')}: {m.get('title', '')}"
    if t == "pin":
        return f"Ghim: {m.get('title', '')}"
    if t == "lower":
        return f"{m.get('name', '')}, {m.get('role', '')}"
    if t == "cards":
        return f"{m.get('n')} thẻ: {m.get('label', '')}"
    if t == "timeline":
        return " > ".join(str(y) for y in m.get("years", []))
    return str(m.get("text") or m.get("title") or "")


def frame(sh: dict, w: int = 640) -> "Image.Image":
    """Ảnh ghép thô 1 cảnh: bối cảnh, nhân vật, đồ vật, chữ đồ hoạ ở đúng chỗ (không có chuyển động)."""
    from PIL import Image, ImageDraw
    h = w * 9 // 16
    if sh.get("kind") == "video" and sh.get("video"):
        im = Image.new("RGB", (w, h), "#20232E")
        try:
            tmp = Path("/tmp") / f"bl2_{hashlib.sha1(sh['video'].encode()).hexdigest()[:8]}.jpg"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "6" if sh["video"] == OUTRO else "1", "-i", str(ROOT / sh["video"]), "-frames:v", "1",
                            str(tmp)], check=True, timeout=60)
            im = Image.open(tmp).convert("RGB").resize((w, h))
        except Exception:
            pass
        return im
    bgf = sh.get("set") or sh.get("bg")
    if bgf and (ROOT / bgf).exists():
        im = Image.open(ROOT / bgf).convert("RGB").resize((w, h))
        if sh.get("kind") == "board":
            from PIL import ImageFilter
            im = Image.blend(im.filter(ImageFilter.GaussianBlur(6)), Image.new("RGB", (w, h), "#F6F1E7"), 0.75)
    else:
        im = Image.new("RGB", (w, h), "#F6F1E7")
    items = sorted(sh.get("props", []) + sh.get("chars", []), key=lambda c: c.get("z", 0))
    for c in items:
        p = ROOT / c["src"]
        if not p.exists():
            continue
        a = Image.open(p).convert("RGBA")
        ph = max(8, int(c.get("h", 0.4) * h))
        a = a.resize((max(8, a.width * ph // max(1, a.height)), ph))
        if c.get("flip"):
            a = a.transpose(Image.FLIP_LEFT_RIGHT)
        cx = int(c.get("x", 0.5) * w)
        if c in sh.get("chars", []):   # nhân vật: y = mép dưới
            top = int(c.get("y", 1.03) * h) - ph
        else:                          # đồ vật: y = tâm
            top = int(c.get("y", 0.55) * h) - ph // 2
        im.paste(a, (cx - a.width // 2, top), a)
    d = ImageDraw.Draw(im)
    for m in sh.get("mg", []):
        if m.get("type") == "logo" and (ROOT / str(m.get("src"))).exists():
            a = Image.open(ROOT / m["src"]).convert("RGBA")
            lh = max(8, int(m.get("h", 0.14) * h))
            a = a.resize((max(8, a.width * lh // max(1, a.height)), lh))
            im.paste(a, (int(m.get("x", 0.2) * w) - a.width // 2, int(m.get("y", 0.2) * h) - lh // 2), a)
            continue
        if m.get("type") == "arrow":
            ax, ay = m.get("a", [0.3, 0.5])
            bx, by = m.get("b", [0.6, 0.5])
            d.line([(ax * w, ay * h), (bx * w, by * h)], fill="#D64545", width=4)
            continue
        txt = _mg_text(m)
        if not txt:
            continue
        if m.get("type") == "chapter":
            d.rectangle([0, h * 0.34, w, h * 0.66], fill="#1C1A2E")
            d.text((w / 2, h * 0.42), str(m.get("kicker", "")), font=_font(20), fill="#F2B705", anchor="mm")
            ttl, fs = str(m.get("title", "")), 26
            while fs > 12 and d.textlength(ttl, font=_font(fs)) > w * 0.92:
                fs -= 2
            d.text((w / 2, h * 0.56), ttl, font=_font(fs), fill="#FFFFFF", anchor="mm")
            continue
        size = {"counter": 30, "bignum": 30, "stamp": 30}.get(m.get("type"), 16)
        if m.get("type") in ("stamp", "chip") and m.get("size"):
            size = max(12, round(m["size"] * w / 1920))  # theo đúng cỡ chữ trên khung 1920
        f = _font(size)
        x, y = m.get("x", 0.5) * w, m.get("y", 0.5) * h
        bb = d.textbbox((x, y), txt, font=f, anchor="mm")
        d.rounded_rectangle([bb[0] - 6, bb[1] - 4, bb[2] + 6, bb[3] + 4], radius=8,
                            fill="#FFFFFF" if m.get("light") or m.get("panel") else (m.get("color") or "#1C1A2E"))
        d.text((x, y), txt, font=f, fill="#1C1A2E" if m.get("light") or m.get("panel") else "#FFFFFF", anchor="mm")
    return im


def sheets(plan: dict, board: list[dict], out_dir: Path, per: int = 12) -> tuple[list[Path], Path]:
    """Tờ bảng phân cảnh: mỗi ô 1 cảnh (ảnh ghép thô + số cảnh + câu mở cảnh + chữ trên hình). Kèm bản chữ storyboard.md."""
    from PIL import Image, ImageDraw
    out_dir.mkdir(parents=True, exist_ok=True)
    words = script_words(plan)
    F = Finder(words)
    idx, cur = [], 0
    for sh in board:
        i = F.find(sh.get("from", ""), cur)
        idx.append(i)
        cur = (i + 1) if i is not None else cur
    lines = []
    for k, i in enumerate(idx):
        nxt = next((j for j in idx[k + 1:] if j is not None), len(words))
        lines.append(" ".join(words[i:nxt]) if i is not None else "(KHÔNG THẤY câu mở cảnh)")
    cw, ch, cap = 640, 360, 120
    cols = 3
    files = []
    md = [f"# Bảng phân cảnh: {plan.get('title', '')}", "", f"{len(board)} cảnh. Mỗi cảnh: câu nói nó phủ, bối cảnh, nhân vật, chữ.", ""]
    for n in range(0, len(board), per):
        part = board[n:n + per]
        rows = (len(part) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * cw + (cols + 1) * 16, rows * (ch + cap) + (rows + 1) * 16 + 50), "#FFFFFF")
        d = ImageDraw.Draw(sheet)
        d.text((16, 12), f"{plan.get('title', '')}  ·  cảnh {n + 1} đến {n + len(part)} / {len(board)}", font=_font(26), fill="#1C1A2E")
        for j, sh in enumerate(part):
            k = n + j
            x0 = 16 + (j % cols) * (cw + 16)
            y0 = 50 + 16 + (j // cols) * (ch + cap + 16)
            sheet.paste(frame(sh, cw), (x0, y0))
            d.rectangle([x0, y0, x0 + 64, y0 + 34], fill="#F2B705")
            d.text((x0 + 8, y0 + 4), f"#{k + 1}", font=_font(22), fill="#1C1A2E")
            txt = lines[k]
            wrapped, cur_l = [], ""
            for wd in txt.split():
                if len(cur_l) + len(wd) > 62:
                    wrapped.append(cur_l)
                    cur_l = wd
                else:
                    cur_l = (cur_l + " " + wd).strip()
            wrapped.append(cur_l)
            d.multiline_text((x0, y0 + ch + 6), "\n".join(wrapped[:4]) + (" ..." if len(wrapped) > 4 else ""),
                             font=_font(17, bold=False), fill="#333333", spacing=4)
        f = out_dir / f"storyboard-{n // per + 1:02d}.jpg"
        sheet.save(f, quality=86)
        files.append(f)
    for k, sh in enumerate(board):
        who = [Path(c["src"]).stem for c in sh.get("chars", [])]
        things = [Path(p["src"]).stem for p in sh.get("props", [])]
        texts = [_mg_text(m) for m in sh.get("mg", []) if _mg_text(m)]
        place = Path(sh.get("set") or sh.get("bg") or sh.get("video") or "").stem or "bảng giấy"
        md.append(f"**#{k + 1}** ({sh.get('kind')}, {place}): {lines[k]}")
        if who or things or texts:
            md.append(f"- nhân vật: {', '.join(who) or 'không'} · đồ vật: {', '.join(things) or 'không'} · chữ: {' | '.join(texts) or 'không'}")
        md.append("")
    mdp = out_dir / "storyboard.md"
    mdp.write_text("\n".join(md), encoding="utf-8")
    return files, mdp


# ---------- dựng ----------

def render(plan: dict, script: str, board_file: str | Path, out_dir: Path, voice: str = "", storyboard_only: bool = False) -> dict:
    """Đường video dài bản thử 1. storyboard_only: chỉ soát + xuất tờ bảng phân cảnh cho Trọng duyệt (không giọng, không dựng)."""
    board = with_outro(plan, load_board(board_file))
    err = check(plan, board)
    if err:
        raise RuntimeError("Bảng phân cảnh chưa dựng được:\n" + "\n".join(err[:30]))
    out_dir.mkdir(parents=True, exist_ok=True)
    if storyboard_only:
        files, md = sheets(plan, board, out_dir / "storyboard")
        print(f"Bảng phân cảnh tay: {len(board)} cảnh, {len(files)} tờ. CHƯA đọc giọng, CHƯA dựng video. Chờ Trọng duyệt.", flush=True)
        return {"storyboard": files, "md": md, "board_hash": board_hash(board_file)}
    work = Path("board_long_voice")
    wav, dur = make_voice(plan, voice, work)
    print(f"Giọng xong: {dur} giây. Whisper nghe lại cả file để lấy mốc chữ", flush=True)
    heard = hear(wav)
    warn: list[str] = []
    spec = build_spec(plan, board, heard, dur, warn)
    for w in warn:
        print("Cảnh báo:", w, flush=True)
    spec_path = out_dir / "rig-spec.json"
    spec_path.write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
    import rig_test
    props = rig_test.build(spec_path.resolve(), wav, PUBLIC / "rigtest")
    tag = Path(script).stem
    long_path = (out_dir / f"smart-penguin-{tag}-16x9.mp4").resolve()
    print(f"Dựng khuôn RigTest: {len(spec['shots'])} cảnh, {dur} giây", flush=True)
    subprocess.run(["npx", "remotion", "render", "src/index.ts", "RigTest", str(long_path), f"--props={props.relative_to(ROOT / 'remotion')}",
                    "--concurrency=4", "--crf=20", "--timeout=120000"], cwd=ROOT / "remotion", check=True)
    if plan.get("subtitles", True):   # Trọng 19/12: phụ đề y hệt Short, tắt bằng "subtitles": false
        import short_cut
        raw = long_path.with_name(long_path.stem + "-nosub.mp4")
        long_path.rename(raw)
        short_cut.burn_long_subs(raw, spec_path, long_path)
        # 23/12: giữ bản không phụ đề (video-nosub.mp4, có trong artifact dialogue-video) để cắt Short không bị 2 lớp chữ

    ch = chapters(plan, heard, dur)
    (out_dir / "chapters.txt").write_text("\n".join(f"{int(t) // 60:02d}:{int(t) % 60:02d} {n}" for t, n in ch), encoding="utf-8")
    try:
        import viral_thumbs
        # 19/12: trước đây story=None nên ảnh bìa lấy 2 phông đầu bảng chữ cái trong kho, không phải phông của video.
        # Giờ lấy phông và nhân vật theo đúng thứ tự xuất hiện trong bảng phân cảnh (kịch bản có thumb_sets/thumb_chars thì theo đó).
        story = {"lines": [{"set": Path(sh["set"]).stem if sh.get("set") else None,
                            "things": [{"id": Path(c["src"]).stem} for c in sh.get("chars", [])
                                       if "assets/kit/props/" in str(c.get("src", ""))]} for sh in board]}
        thumbs = viral_thumbs.make_3_thumbs(plan, out_dir, tag, story=story, video_path=long_path)
        if thumbs:
            print(f"Đã dựng {len(thumbs)} mẫu thumbnail: {[t.name for t in thumbs]}", flush=True)
    except Exception as ex:
        print(f"Bỏ qua bước thumbnail: {str(ex)[:200]}", flush=True)
    return {"long": long_path, "chapters": ch, "duration": dur, "spec": spec_path}


def main(argv: list[str]) -> int:
    if len(argv) < 3 or argv[0] not in ("check", "sheets"):
        print(__doc__)
        return 2
    plan = json.loads((ROOT / argv[1]).read_text(encoding="utf-8"))
    finish_outro(plan)   # máy tự nối câu CTA + "Yêu quý các bạn..." vào cuối lúc dựng, soát giống vậy
    board = with_outro(plan, load_board(argv[2]))
    err = check(plan, board)
    for e in err:
        print("LỖI:", e)
    for w in body_colors(board)[1]:
        print("CẢNH BÁO:", w)
    try:   # Trọng 19/12: soát câu gửi đọc giọng trước khi thu (prompt_review.py, không tốn Gemini, không chặn dựng)
        import prompt_review as PR
        for w in PR.voice_warnings(spoken_lines(plan)):
            print("CẢNH BÁO giọng:", w)
    except Exception as ex:
        print("CẢNH BÁO: soát câu đọc bỏ qua:", str(ex)[:120])
    try:   # Trọng 25/12: bot cố vấn video dài soát nhịp bảng phân cảnh và kịch bản (không chặn dựng: kịch bản đã duyệt)
        import long_advisor as LA
        for w in LA.board_issues(plan, board):
            print("CỐ VẤN nhịp:", w)
        for lvl, m in LA.check_plan(plan):
            if lvl != "GỢI Ý":
                print(f"CỐ VẤN ({lvl.lower()}):", m)
    except Exception as ex:
        print("CẢNH BÁO: cố vấn video dài bỏ qua:", str(ex)[:120])
    if argv[0] == "check":
        print(f"{len(board)} cảnh, {len(err)} lỗi")
        return 1 if err else 0
    files, md = sheets(plan, board, Path(argv[3] if len(argv) > 3 else "out/sb"))
    print("Tờ:", *files, md, sep="\n  ")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
