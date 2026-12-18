"""Trọng 03/12: khuôn "kể chuyện kiểu Lóng" (docs/khuon-ke-chuyen.md).

Khác khuôn đối thoại cũ: giọng đọc ở ngoài khung, không bong bóng chữ, không phụ đề. Câu nào cũng có hình riêng,
và từng món trong hình bật ra đúng lúc giọng đọc tới chữ đó (mốc chữ đo từ giọng thật bằng Whisper).
Mọi hình ghép từ bộ đồ nghề cố định assets/kit (phông trống, nhân vật, đạo cụ cùng 1 nét vẽ), không vẽ tranh mới cho từng video.

Kịch bản (JSON):
    {"kind": "story", "title": "...", "lines": [
      {"text": "Lời đọc của câu này.",
       "shots": [
         {"kind": "scene", "set": "wood_room",
          "things": [{"id": "buffett/wave", "x": 0.5}, {"id": "heart", "x": 0.8, "y": 0.4, "at": "rời xa"}],
          "labels": [{"text": "1930 · 2026", "x": 0.5, "y": 0.2, "at": "..."}]},
         {"at": "100 tỷ đô", "kind": "board", "title": "Tài sản của cụ",
          "items": [{"at": "100 tỷ đô", "icon": "money_bag", "big": "100+ tỷ $", "text": "tài sản"}], "source": "Forbes"},
         {"at": "...", "kind": "split", "top": {"set": "...", "things": [...], "label": "..."}, "bottom": {...}}],
       "cameo": {"at": "...", "pose": "popcorn", "side": "right", "dur": 2.5}}]}

    "at": cụm chữ có NGUYÊN VĂN trong "text" của câu đó, món đó hiện ra đúng lúc đọc tới cụm này.
    "id" của món: tên đạo cụ trong assets/kit/kit.json ("money_bag") hoặc "<nhân vật>/<tư thế>" ("fomo/panic", "penguin/explain").

    python story.py check  kịch_bản.json          # kiểm luật, báo món còn thiếu trong bộ
    python story.py stills kịch_bản.json out/     # khung ảnh tĩnh để duyệt (chưa đọc giọng)
    python story.py render kịch_bản.json out.mp4  # đọc giọng, khớp mốc chữ, dựng (chạy trên GitHub)
"""
from __future__ import annotations

import json
import os
import math
import re
import struct
import sys
import wave
from pathlib import Path

import dialogue as D

ROOT = Path(__file__).resolve().parent
KIT = ROOT / "assets" / "kit"
FPS = 30
GAP = 0.25
ACTOR_H = 0.40     # nhân vật cao 40% khung nếu kịch bản không ghi
PROP_H = 0.20


def load_kit() -> dict:
    return json.loads((KIT / "kit.json").read_text(encoding="utf-8"))


def asset(kit: dict, cast: dict, ident: str) -> tuple[Path | None, str, bool]:
    """Tìm file của 1 món. Trả (file hoặc None nếu thiếu, đường dẫn trong public, có phải nhân vật không)."""
    if ident.startswith("logo/"):   # Trọng 04/12: logo thật của công ty, chỉ số, coin (vd logo/SPX) làm icon bảng hoặc món trong cảnh
        import project_logos as PL
        tk = ident.split("/", 1)[1].upper()
        f = PL.logo_file(tk)
        return f, f"logos/{tk}.png", False
    if "/" in ident:
        cid, pose = ident.split("/", 1)
        if cid not in cast["characters"]:
            return None, "", True
        if cid == "penguin":
            f = D.ROOT / "assets" / "mascot" / f"{pose}.png"
        else:
            f = ROOT / cast["characters"][cid]["dir"] / f"{pose}.png"
        if not f.exists():
            return None, "", True
        closed = f.parent / "talk" / f"{pose}_closed.png"   # đứng im thì dùng bản mỏ khép (ảnh gốc nhiều tư thế há miệng)
        if closed.exists():
            f = closed
        return f, f"kit/cast/{cid}/{f.name}", True
    f = KIT / "props" / f"{ident}.png"
    return (f if f.exists() else None), f"kit/props/{ident}.png", False


def set_file(kit: dict, name: str, wide: bool = False) -> Path | None:
    """wide: video dài 16:9 dùng bản ngang (assets/kit/sets_wide, vẽ lại từ chính phông dọc), chưa có thì lùi về bản dọc."""
    s = kit["sets"].get(name)
    if not s:
        return None
    if wide and (KIT / "sets_wide" / f"{name}.jpg").exists():
        return KIT / "sets_wide" / f"{name}.jpg"
    f = ROOT / s["file"] if "file" in s else KIT / "sets" / f"{name}.jpg"
    return f if f.exists() else None


def check(plan: dict, kit: dict, cast: dict) -> tuple[list[str], list[str]]:
    """Lỗi (không dựng được) và món còn thiếu trong bộ (cần vẽ thêm bằng draw_kit.py)."""
    err, missing = [], []
    lines = plan.get("lines") or []
    if not lines:
        err.append("kịch bản không có câu nào")

    def need_at(at, text, where):
        if at and at.lower() not in text.lower():
            err.append(f"{where}: cụm \"{at}\" không có nguyên văn trong câu")

    def scene_ok(s, text, where):
        if s.get("set") and not set_file(kit, s["set"]):
            missing.append(f"sets/{s['set']}")
        for th in s.get("things") or []:
            if not asset(kit, cast, th["id"])[0]:
                missing.append(th["id"] if "/" in th["id"] else f"props/{th['id']}")
            need_at(th.get("at"), text, where)
        for lb in s.get("labels") or []:
            need_at(lb.get("at"), text, where)
        need_at(s.get("labelAt"), text, where)

    for i, ln in enumerate(lines, 1):
        text = ln.get("text", "")
        shots = ln.get("shots") or []
        if not shots:
            err.append(f"câu {i}: không có hình")
        for j, sh in enumerate(shots):
            where = f"câu {i} hình {j + 1}"
            if j and not sh.get("at"):
                err.append(f"{where}: hình thứ 2 trở đi phải có \"at\"")
            need_at(sh.get("at"), text, where)
            k = sh.get("kind", "scene")
            if k == "scene":
                scene_ok(sh, text, where)
            elif k == "split":
                for side in ("top", "bottom"):
                    scene_ok(sh.get(side) or {}, text, where)
            elif k == "subscribe":
                scene_ok(sh, text, where)
                for c in sh.get("chips") or []:
                    need_at(c.get("at"), text, where)
                need_at(sh.get("likeAt"), text, where)
                need_at(sh.get("subAt"), text, where)
            elif k == "board":
                for it in sh.get("items") or []:
                    need_at(it.get("at"), text, where)
                    if it.get("icon") and not asset(kit, cast, it["icon"])[0]:
                        missing.append(it["icon"] if "/" in it["icon"] else f"props/{it['icon']}")
            else:
                err.append(f"{where}: kiểu hình \"{k}\" không có")
        if ln.get("speaker", "penguin") not in cast["characters"]:
            err.append(f"câu {i}: người nói \"{ln.get('speaker')}\" không có trong cast.json")
        cm = ln.get("cameo")
        if cm:
            need_at(cm.get("at"), text, f"câu {i} cameo")
            if not asset(kit, cast, "penguin/" + cm.get("pose", ""))[0]:
                missing.append("penguin/" + cm.get("pose", ""))
    return err, sorted(set(missing))


def _norm_tok(w: str) -> str:
    return re.sub(r"[^\w%$.,]", "", w.lower()).strip(".,")


def _short_num(v: float) -> str:
    for lim, u in ((1e9, "B"), (1e6, "M"), (1e3, "K")):
        if v >= lim:
            return f"{v / lim:.2f}".rstrip("0").rstrip(".") + u
    return f"{v:g}"


def money(text: str) -> str:
    """Trọng (luật cứng): tiền trên hình viết kiểu $2B, $51K, không "2 tỷ $", "51.000 $".
    Dùng video.en_money (luật chung của kênh) + vá các dạng nó chưa bắt: "2+ tỷ $", "~51.000 $", "< 4 $"."""
    import video as V
    if not text or not re.search(r"\d", text):
        return text
    units = {"nghìn tỷ": "T", "nghìn": "K", "ngàn": "K", "triệu": "M", "tỷ": "B"}
    # "2+ tỷ $", "100+ tỷ đô" -> "$2B+"
    text = re.sub(r"(\d+(?:[.,]\d+)?)\+\s*(nghìn tỷ|nghìn|ngàn|triệu|tỷ)\s*(?:\$|đô(?: la)?|USD)",
                  lambda m: f"${m.group(1).replace(',', '.')}{units[m.group(2)]}+", text)
    # "51.000 $", "~51.000 $", "< 4 $" -> "$51K", "~$51K", "< $4"
    def tail(m):
        n = m.group(1)
        if re.fullmatch(r"\d{1,3}(?:\.\d{3})+", n):
            return "$" + _short_num(float(n.replace(".", "")))
        return "$" + n.replace(",", ".")
    text = re.sub(r"(\d{1,3}(?:\.\d{3})+|\d+(?:,\d+)?)\s*\$", tail, text)
    text = V.en_money(text)
    # 14/12 (NVIDIA lượt 8, câu mở màn bị chấm 5 vì nhãn "$3,000B"): từ 1000 tỷ trở lên viết theo nghìn tỷ, "$3,000B" -> "$3T"
    def big_b(m):
        v = float(m.group(1).replace(",", "").replace(".", "") if re.fullmatch(r"\d{1,3}(?:[.,]\d{3})+", m.group(1))
                  else m.group(1).replace(",", "."))
        return "$" + f"{v / 1000:.2f}".rstrip("0").rstrip(".") + "T" if v >= 1000 else m.group(0)
    return re.sub(r"\$(\d{1,3}(?:[.,]\d{3})+|\d{4,}(?:[.,]\d+)?)B\b", big_b, text)


def _at(words: list[dict], at: str | None, start: float, default: float, after: float = -1.0) -> float:
    """Mốc giây (tính từ đầu video) của cụm chữ "at" trong câu. after: chỉ nhận lần xuất hiện từ giây này trở đi
    (lỗi 04/12: "Lương tăng" khớp nhầm vào "hơn lương. Tăng lương" ở câu trước, cú hình chạy ngược thời gian)."""
    if not at:
        return default
    want = [_norm_tok(x) for x in D.words_of(at)]
    want = [x for x in want if x]
    toks = [_norm_tok(w["t"]) for w in words]
    hits = [words[i]["s"] for i in range(len(toks) - len(want) + 1) if want and toks[i:i + len(want)] == want]
    for h in hits:
        if start + h >= after - 0.01:
            return round(start + h, 3)
    return round(start + hits[0], 3) if hits else default


LOGO_DUR = 3.2       # logo dự án hiện bao lâu mỗi lần nhắc
LOGO_AGAIN = 15.0    # cùng 1 dự án nhắc lại trong khoảng này thì không bật logo lần nữa


def project_logos(lines: list[dict], durs: list[float], heard: list | None, out_shots: list[dict]) -> list[dict]:
    """Trọng 04/12 (luật cứng): dự án nào được nhắc trong lời đọc (coin, cổ phiếu, chỉ số) thì bật logo dự án đó
    ở góc trên, đúng lúc giọng đọc tới tên. Thiếu file logo thì hiện huy hiệu chữ (mã) và báo to trong log."""
    import project_logos as PL
    out, last, t = [], {}, 0.0
    for i, (ln, d) in enumerate(zip(lines, durs)):
        words = (heard[i] if heard and i < len(heard) else None) or D.word_times(ln["text"], d)
        for tk, name, said in PL.mentions(ln["text"]):
            at = _at(words, said, t, t + 0.3)
            cur = [o for o in out_shots if o["start"] <= at + 0.05]
            if cur and cur[-1]["kind"] == "subscribe":   # cảnh kết đăng ký kênh: không chen logo
                continue
            # hình đang có (hoặc sắp bật trong lúc huy hiệu còn hiện) logo này: không bật huy hiệu góc trùng, đè chữ
            near = [o for o in out_shots if o["start"] < at + LOGO_DUR and at < o["start"] + o.get("dur", 99)]
            if any(f"logos/{tk}.png" in json.dumps(o) or f"logo/{tk}" in json.dumps(o) for o in near):
                continue
            if tk in PL.NO_LOGO:   # Trọng 04/12: VN30/HOSE/VNDiamond không có logo, khung đã ghi tên bằng chữ: không bật huy hiệu góc
                continue
            if at - last.get(tk, -99) < LOGO_AGAIN:
                continue
            # Trọng 05/12: 1 câu nhắc liền nhiều tên (Apple, Microsoft, Nvidia) thì chỉ bật 1 huy hiệu, không xếp 2, 3 cái cạnh nhau.
            # Sang câu khác mà huy hiệu cũ còn hiện thì tắt sớm huy hiệu cũ, mỗi lúc chỉ 1 cái.
            on = [o for o in out if o["t"] < at + LOGO_DUR and at < o["t"] + o["dur"]]
            if any(o["_line"] == i for o in on):
                continue
            for o in on:
                o["dur"] = round(max(0.8, at - o["t"]), 3)
            last[tk] = at
            f = PL.logo_file(tk)
            if not f:
                print(f"   !! THIẾU LOGO {tk} ({name}): hiện huy hiệu chữ, nên thêm assets/logos/{tk}.png", flush=True)
            out.append({"t": round(at, 3), "dur": LOGO_DUR, "ticker": tk, "name": name, "slot": 0, "_line": i,
                        **({"src": D._public(f, f"logos/{f.name}")} if f else {})})
        t = round(t + d + GAP, 3)
    for o in out:
        o.pop("_line", None)
    return out


def project_brand_intro(plan: dict, lines: list[dict], durs: list[float], heard: list | None, wide: bool) -> dict | None:
    """Trọng 12/12: intro thương hiệu (avatar phù thuỷ, "Bản mới") phát chồng lên đúng câu chào kênh.
    plan["brand_intro"] = tên bản, file ở assets/brand/intro-<tên>-16x9.mp4 (dọc: -9x16). Không ghi thì không có gì."""
    name = plan.get("brand_intro")
    if not name:
        return None
    f = ROOT / "assets" / "brand" / f"intro-{name}-{'16x9' if wide else '9x16'}.mp4"
    if not f.exists():
        print(f"   !! THIẾU INTRO {f}: bỏ qua intro thương hiệu", flush=True)
        return None
    t = 0.0
    for i, (ln, d) in enumerate(zip(lines, durs)):
        if "chào mừng mọi người" in ln["text"].lower():
            words = (heard[i] if heard and i < len(heard) else None) or D.word_times(ln["text"], d)
            t = _at(words, "Chào mừng mọi người", t, t)   # câu có gộp chữ phía trước thì intro bật đúng chữ "Chào"
            dur = 4.2
            try:
                import subprocess
                dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)],
                                           capture_output=True, text=True, timeout=20).stdout.strip() or 4.2)
            except Exception:
                pass
            return {"t": round(t, 3), "dur": round(dur, 3), "src": D._public(f, f"brand/{f.name}")}
        t = round(t + d + GAP, 3)
    print("   !! INTRO THƯƠNG HIỆU: không thấy câu \"Chào mừng mọi người\", bỏ qua", flush=True)
    return None


def project_timeline(plan: dict, lines: list[dict], durs: list[float], heard: list | None) -> dict | None:
    """Trọng 12/12 (Tóm tắt Nvidia trong 10 phút): thanh mốc năm mỏng ở mép trên, sáng dần năm đang kể.
    plan["timeline"] = [{"year": 1993, "at": "Năm 1993"}, ...]: mốc bật đúng lúc giọng đọc tới cụm "at",
    theo thứ tự, mốc sau không chạy ngược mốc trước. Không có "timeline" thì không vẽ gì (video khác không đổi)."""
    tl = [x for x in (plan.get("timeline") or []) if isinstance(x, dict) and x.get("year")]
    if not tl:
        return None
    marks, k, t, last = [], 0, 0.0, -1.0
    for i, (ln, d) in enumerate(zip(lines, durs)):
        words = (heard[i] if heard and i < len(heard) else None) or D.word_times(ln["text"], d)
        low = " ".join(D.words_of(ln["text"])).lower()
        while k < len(tl):
            at = str(tl[k].get("at") or tl[k]["year"])
            if " ".join(D.words_of(at)).lower() not in low:
                break
            st = max(_at(words, at, t, t, after=last), last + 0.01)
            marks.append({"t": round(st, 3), "year": int(tl[k]["year"])})
            last, k = st, k + 1
        t = round(t + d + GAP, 3)
    if k < len(tl):
        print(f"   !! THANH MỐC NĂM: không thấy cụm \"{tl[k].get('at')}\" trong lời đọc, các mốc từ {tl[k]['year']} không bật", flush=True)
    return {"years": [int(x["year"]) for x in tl], "marks": marks} if marks else None


# Trọng 04/12: "đoạn nào value thì giữ lâu, đoạn nào ít value thì lướt nhanh, no value thì không cần nữa".
# Mỗi cú hình có "value": high (thẻ số, so sánh, ý chính), low (minh hoạ phụ, nhắc lại ý đã có), none (bỏ hẳn).
HOLD_HIGH = 4.0   # cú high giữ ít nhất chừng này giây: cú sau trong cùng câu lùi lại, hết chỗ thì bỏ cú sau
LOW_MAX = 2.5     # cú low hiện tối đa chừng này giây, phần dư nhường cho cú trước
MIN_SHOT = 1.2    # cú nào ngắn hơn chừng này thì bỏ (chớp qua người xem không kịp thấy)
CARRY = 1.5       # cú high ở cuối câu được giữ lấn sang đầu câu sau tối đa chừng này giây


def shot_value(sh: dict) -> str:
    """Mức giá trị của cú hình: ghi tay (đạo diễn, bot chấm khung) thì theo đó, không ghi thì máy đoán."""
    if sh.get("_fixed"):   # thẻ chương video dài: máy đặt, không bỏ, không giữ thêm
        return "fixed"
    if sh.get("kind") == "subscribe":   # màn đăng ký kênh: không bao giờ bỏ hay cắt
        return "high"
    v = str(sh.get("value") or "").lower()
    if v in ("high", "low", "none", "mid"):
        return v
    if sh.get("kind") == "board" and any(it.get("big") for it in sh.get("items") or []):
        return "high"
    return "mid"


def pace(shots: list[dict], line_end: list[float]) -> list[dict]:
    """Xếp lại mốc bắt đầu các cú hình theo giá trị. shots: [{_abs, _spec, _line}] theo thứ tự; line_end[i]: giây hết câu i.
    Câu nào cũng còn ít nhất 1 cú; cú đầu video (hook) không bao giờ dời."""
    by_line: dict[int, list[dict]] = {}
    for s in shots:
        by_line.setdefault(s["_line"], []).append(s)
    keep = []
    for li in sorted(by_line):
        grp = by_line[li]
        kept = [s for s in grp if shot_value(s["_spec"]) != "none"]
        keep += kept or grp[:1]
    out: list[dict] = []
    for s in keep:
        if not out:
            out.append(s)
            continue
        prev, val = out[-1], shot_value(s["_spec"])
        first = s["_line"] != prev["_line"]
        need = HOLD_HIGH if shot_value(prev["_spec"]) == "high" else MIN_SHOT
        start = max(s["_abs"], prev["_abs"] + need)
        bound = line_end[s["_line"]] - MIN_SHOT
        if first:   # sang câu mới: chỉ cho cú high trước lấn sang chút ít
            start = min(start, s["_abs"] + CARRY, max(s["_abs"], bound))
        elif start > bound:
            if val not in ("high", "fixed"):
                continue   # cú sau ít giá trị hơn, không còn chỗ: bỏ để cú high trước được giữ lâu
            start = max(s["_abs"], prev["_abs"] + MIN_SHOT)
        s["_abs"] = round(start, 3)
        out.append(s)
    for n, s in enumerate(out):   # cú low trong câu: chỉ hiện LOW_MAX giây cuối của chỗ nó, cú trước giữ lâu hơn
        if n == 0 or out[n - 1]["_line"] != s["_line"] or shot_value(s["_spec"]) != "low":
            continue
        end = out[n + 1]["_abs"] if n + 1 < len(out) else line_end[s["_line"]]
        if end - s["_abs"] > LOW_MAX:
            s["_abs"] = round(end - LOW_MAX, 3)
    return out


def build_props(plan: dict, durs: list[float] | None = None, heard: list | None = None, audio: str = "",
                size: tuple[int, int] = (1080, 1920), pace_shots: bool = True) -> dict:
    """size: (rộng, cao). (1080, 1920) short dọc; (1920, 1080) video dài ngang (phông lấy bản ngang)."""
    wide = size[0] > size[1]
    kit, cast = load_kit(), D.load_cast()
    lines = plan["lines"]
    durs = durs or [D.est_seconds(ln["text"]) for ln in lines]
    shots, cameos, pops, t, line_end = [], [], [], 0.0, []
    for i, (ln, d) in enumerate(zip(lines, durs)):
        real = heard[i] if heard and i < len(heard) else None
        words = real or D.word_times(ln["text"], d)
        for j, sh in enumerate(ln["shots"]):
            prev = shots[-1]["_abs"] + 0.4 if shots else 0.0
            st = t if j == 0 else _at(words, sh.get("at"), t, t + d * j / len(ln["shots"]), after=prev)
            if j and st < prev:   # vẫn ngược thời gian thì đẩy lên sau cú trước
                st = round(prev, 3)
            shots.append({"_abs": st, "_spec": sh, "_words": words, "_line_start": t, "_line": i})
        cm = ln.get("cameo")
        if cm and asset(kit, cast, "penguin/" + cm["pose"])[0]:
            ct = _at(words, cm.get("at"), t, t + 0.3)
            f, pub, _ = asset(kit, cast, "penguin/" + cm["pose"])
            import mascot as MS
            right_facing = cm["pose"] in set(MS._manifest().get("FACING_RIGHT", []))
            side = cm.get("side", "right")
            cameos.append({"t": ct, "dur": float(cm.get("dur", 2.6)), "src": D._public(f, pub), "side": side,
                           # nhìn vào giữa khung: đứng góc phải thì quay mặt sang trái
                           "flip": (side == "right") == right_facing})
            pops.append(ct)
        line_end.append(round(t + d, 3))
        t = round(t + d + GAP, 3)
    total = round(t + 0.5, 3)
    if pace_shots:   # bot chấm khung tắt cái này để chấm đủ mọi cú
        shots = pace(shots, line_end)

    def thing(th: dict, s0: float, words, ls, k: int, actor_default_y=0.9) -> dict:
        f, pub, is_actor = asset(kit, cast, th["id"])
        rel = max(0.0, _at(words, th.get("at"), ls, s0 + 0.08 * k) - s0)
        if th.get("at"):
            pops.append(s0 + rel)
        out = {"src": D._public(f, pub), "x": th.get("x", 0.5), "y": th.get("y", actor_default_y if is_actor else 0.62),
               "h": th.get("h", ACTOR_H if is_actor else PROP_H), "t": round(rel, 3)}
        for key in ("flip", "anim", "idle", "rot", "z"):
            if key in th:
                out[key] = th[key]
        if "out" in th:   # biến mất tại cụm chữ khác
            out["out"] = round(max(0.1, _at(words, th["out"], ls, s0 + 99) - s0), 3)
        if is_actor and "idle" not in out:
            out["idle"] = "breathe"
        if not is_actor and "idle" not in out:
            out["idle"] = "float" if out["y"] < 0.75 else "none"
        if not is_actor and out.get("idle") == "float" and out["y"] >= 0.8:   # đặt trên sàn mà lơ lửng trông như lỗi
            out["idle"] = "none"
        return out

    def scene(sp: dict, s0: float, words, ls) -> dict:
        o = {}
        if sp.get("set") and set_file(kit, sp["set"], wide):
            sf = set_file(kit, sp["set"], wide)
            o["set"] = D._public(sf, f"kit/{sf.parent.name}/{sf.name}")
        # món chưa vẽ (chỉ xảy ra khi duyệt nháp, bản dựng thật bị check chặn trước) thì bỏ qua
        o["things"] = [thing(th, s0, words, ls, k) for k, th in enumerate(sp.get("things") or []) if asset(kit, cast, th["id"])[0]]
        o["labels"] = []
        for lb in sp.get("labels") or []:
            rel = max(0.0, _at(words, lb.get("at"), ls, s0 + 0.3) - s0)
            pops.append(s0 + rel)
            o["labels"].append({**{k: v for k, v in lb.items() if k != "at"}, "text": money(str(lb.get("text", ""))), "t": round(rel, 3)})
        for k in ("zoom", "focus", "tint", "label", "labelColor"):
            if k in sp:
                o[k] = sp[k]
        if o.get("label"):   # mọi chữ trên hình đi qua luật tiền $2B
            o["label"] = money(o["label"])
        if sp.get("label"):
            o["labelT"] = round(max(0.0, _at(words, sp.get("labelAt"), ls, s0 + 0.2) - s0), 3)
            pops.append(s0 + o["labelT"])
        return o

    out_shots = []
    for n, s in enumerate(shots):
        end = shots[n + 1]["_abs"] if n + 1 < len(shots) else total
        sp, s0, words, ls = s["_spec"], s["_abs"], s["_words"], s["_line_start"]
        o = {"start": s0, "dur": round(end - s0, 3), "kind": sp.get("kind", "scene")}
        if o["kind"] == "scene":
            o.update(scene(sp, s0, words, ls))
        elif o["kind"] == "split":
            o["top"] = scene(sp.get("top") or {}, s0, words, ls)
            o["bottom"] = scene(sp.get("bottom") or {}, s0, words, ls)
        elif o["kind"] == "subscribe":   # cảnh kết kêu gọi đăng ký: thẻ lợi ích, like, nút đăng ký theo mốc chữ
            o.update(scene(sp, s0, words, ls))
            rel = lambda at, dflt: round(max(0.0, _at(words, at, ls, s0 + dflt) - s0), 3)
            o["chips"] = [{"text": c["text"], "t": rel(c.get("at"), 0.4 + 0.7 * k)} for k, c in enumerate(sp.get("chips") or [])]
            o["likeT"] = rel(sp.get("likeAt"), 2.5)
            o["subT"] = rel(sp.get("subAt"), 3.2)
            pops.extend(s0 + c["t"] for c in o["chips"])
            pops.extend([s0 + o["likeT"], s0 + o["subT"] + 0.45])
            for k in ("title", "note"):
                if sp.get(k):
                    o[k] = money(sp[k])
        else:
            o["title"] = money(sp.get("title", ""))
            items = []
            for k, it in enumerate(sp.get("items") or []):
                rel = max(0.35 if o["title"] else 0.0, _at(words, it.get("at"), ls, s0 + 0.5 + 0.6 * k) - s0)
                pops.append(s0 + rel)
                x = {kk: v for kk, v in it.items() if kk not in ("at", "icon")}
                for kk in ("big", "text"):
                    if x.get(kk):
                        x[kk] = money(str(x[kk]))
                if it.get("icon") and asset(kit, cast, it["icon"])[0]:
                    f, pub, _ = asset(kit, cast, it["icon"])
                    x["icon"] = D._public(f, pub)
                items.append({**x, "t": round(rel, 3)})
            o["items"] = items
            for k in ("layout", "source", "accent", "kicker"):
                if k in sp:
                    o[k] = sp[k]
            if sp.get("set") and set_file(kit, sp["set"], wide):   # Trọng 14/12: bảng tổng hợp lấy phông mờ của phần đang kể
                sf = set_file(kit, sp["set"], wide)
                o["bg"] = D._public(sf, f"kit/{sf.parent.name}/{sf.name}")
        out_shots.append(o)
    logos = project_logos(lines, durs, heard, out_shots)
    for c in cameos:   # thò vào lúc đang là bảng trắng: nhỏ lại, nép sát đáy để không che ô số
        cur = [o for o in out_shots if o["start"] <= c["t"] + 0.05]
        if cur and cur[-1]["kind"] == "board":
            c["small"] = True
    return {"comp": "Story", "fps": FPS, "width": size[0], "height": size[1], "duration": total, "audio": audio,
            "shots": out_shots, "cameos": cameos, "logos": logos, "_pops": sorted(pops), "_cuts": [s["start"] for s in out_shots[1:]],
            "brand": {"name": "Smart Penguin Insights"},
            # Trọng 10/12: kiểu nhãn chữ linh hoạt theo nội dung. "clean" nền tối chữ sạch (nghiêm túc, số liệu),
            # "sticker" vàng viền đen kiểu Lóng (đời thường, vui). Từng nhãn có thể tự đặt "style" riêng.
            "labelStyle": plan.get("label_style") or "clean",
            "motion": plan.get("motion") or "",   # Trọng 12/12: "3d" = chuyển động 3D đầy đủ (Story.tsx), trống = như cũ
            "timeline": project_timeline(plan, lines, durs, heard),
            "brandIntro": project_brand_intro(plan, lines, durs, heard, wide)}


def sfx_track(pops: list[float], cuts: list[float], total: float, out: Path, sr: int = 24000) -> Path:
    """Mặc định IM LẶNG. Trọng 04/12: BỎ tiếng 'bụp' (nghe như tiếng bíp) mỗi lần món bật ra.
    Trọng 05/12: BỎ luôn tiếng 'vút' lúc đổi hình (nghe huỵt huỵt mỗi lần chữ hiện). Bật lại: STORY_POP=1, STORY_WHOOSH=1."""
    import random
    buf = [0.0] * int(total * sr + sr)

    def add(t0: float, samples: list[float]):
        i0 = int(t0 * sr)
        for k, v in enumerate(samples):
            if 0 <= i0 + k < len(buf):
                buf[i0 + k] += v

    pop = []
    n = int(0.09 * sr)
    ph = 0.0
    for k in range(n):
        x = k / n
        ph += 2 * math.pi * (720 - 420 * x) / sr
        pop.append(0.55 * math.sin(ph) * math.exp(-x * 6))
    rnd = random.Random(7)
    whoosh, prev = [], 0.0
    n = int(0.22 * sr)
    for k in range(n):
        x = k / n
        prev = prev * 0.86 + rnd.uniform(-1, 1) * 0.14   # tiếng ồn lọc thấp
        whoosh.append(prev * 1.6 * math.sin(math.pi * x))
    last = -1.0
    for p in pops if os.getenv("STORY_POP") == "1" else []:   # mặc định tắt tiếng bíp
        if p - last >= 0.12:   # nhiều món bật cùng lúc chỉ kêu 1 lần
            add(p, pop)
            last = p
    for c in cuts if os.getenv("STORY_WHOOSH") == "1" else []:   # mặc định tắt tiếng vút
        add(max(0.0, c - 0.08), whoosh)
    out.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(out), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1, min(1, v)) * 20000)) for v in buf))
    return out


def _finish(props: dict, sfx_dir: Path) -> dict:
    sfx = sfx_track(props.pop("_pops"), props.pop("_cuts"), props["duration"], sfx_dir / "sfx.wav")
    props["sfx"] = D._public(sfx, f"story/{sfx_dir.name}-sfx.wav")
    return props


def _fmt_srt_time(sec: float) -> str:
    ms = int(round(max(0.0, sec) * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def _split_caption(text: str, max_chars: int = 72) -> list[str]:
    clean = " ".join(str(text or "").replace("\u2014", ",").replace("\u2013", ",").split())
    if not clean:
        return []
    if len(clean) <= max_chars:
        return [clean]
    parts = [p.strip() for p in re.split(r"(?<=[.!?;:])\s+", clean) if p.strip()]
    out: list[str] = []
    for p in parts:
        if len(p) <= max_chars:
            out.append(p)
            continue
        cur = ""
        for w in p.split():
            if cur and len(cur) + 1 + len(w) > max_chars:
                out.append(cur)
                cur = w
            else:
                cur = f"{cur} {w}".strip()
        if cur:
            out.append(cur)
    return out


def write_srt(lines: list[dict], durs: list[float], gap: float, out_srt: Path) -> Path:
    """Xuất file phụ đề mềm .srt chuẩn YouTube CC khớp đúng độ dài thực từng câu."""
    out_srt.parent.mkdir(parents=True, exist_ok=True)
    idx, t, blocks = 1, 0.0, []
    for ln, d in zip(lines, durs):
        dur = max(0.05, float(d))
        segs = _split_caption(ln.get("text", ""))
        if segs:
            total_c = sum(len(s) for s in segs) or 1
            cur = t
            for k, s in enumerate(segs):
                seg_d = dur * (len(s) / total_c)
                end = t + dur if k == len(segs) - 1 else min(t + dur, cur + seg_d)
                blocks.append(f"{idx}\n{_fmt_srt_time(cur)} --> {_fmt_srt_time(max(cur + 0.05, end))}\n{s}\n")
                idx += 1
                cur = end
        t = round(t + dur + gap, 3)
    out_srt.write_text("\n".join(blocks), encoding="utf-8")
    return out_srt


def _spoken(plan: dict, cast: dict, voice: str = "") -> tuple[dict, dict]:
    """Lời đọc + cast theo giọng đã chọn (dùng chung cho dựng video và đọc giọng trước)."""
    cast = json.loads(json.dumps(cast))
    if voice:
        cast["characters"]["penguin"]["voice"] = voice
        if voice.startswith(("vieneu:", "elevenlabs:", "vieneu_clone:")):   # nháp giọng free, ElevenLabs hoặc VieNeu clone thì MỌI nhân vật dùng chung giọng đó
            for c in cast["characters"].values():
                c["voice"] = voice
    # câu có "speaker" (vd "fomo") đọc bằng giọng của nhân vật đó trong cast.json, mặc định là Smart Penguin
    override_free = bool(voice and voice.startswith(("vieneu:", "elevenlabs:", "vieneu_clone:")))
    spoken = {"lines": [{"speaker": ln.get("speaker", "penguin"), "text": ln["text"], "pause": ln.get("pause"),
                         **({"voice": ln["voice"]} if ln.get("voice") and not override_free else {}),
                         **({"keep_with_next": True} if ln.get("keep_with_next") else {})}
                        for ln in plan["lines"]]}
    return spoken, cast


def prevoice(plan: dict, voice: str = "", workdir: Path = Path("story_voice")) -> None:
    """Trọng 13/12 (NVIDIA lượt 7 chấm khung 2 tiếng rồi mới đọc giọng, hết lượt giọng ở câu 123/125):
    đọc giọng TRƯỚC khi chấm khung. Giọng chỉ phụ thuộc lời (bot chấm không đổi lời), nên đọc xong vào kho
    tts-cache, lúc dựng thật không tốn thêm lượt. Hết lượt giọng thì biết ngay từ đầu, không phí 2 tiếng."""
    spoken, cast = _spoken(plan, D.load_cast(), voice)
    D.speak_lines(spoken, cast, workdir, gap=GAP, natural=True)


def render(plan: dict, out: Path, voice: str = "", workdir: Path = Path("story_voice"),
           size: tuple[int, int] = (1080, 1920)) -> dict:
    if plan.get("format") == "dialogue":   # kịch bản đối thoại của bot tin nóng: máy tự ghép cảnh (story_auto.py)
        import story_auto as SA
        plan = SA.convert(plan)
    kit, cast = load_kit(), D.load_cast()
    err, miss = check(plan, kit, cast)
    if err or miss:
        raise RuntimeError("kịch bản chưa dựng được: " + "; ".join(err[:5] + [f"thiếu {m}" for m in miss[:5]]))
    spoken, cast = _spoken(plan, cast, voice)
    # Trọng 07/12: nghỉ như người thật (dấu câu, hết chương); gap = GAP của story để giọng và hình không lệch dần
    wav, durs, _mouths, heard = D.speak_lines(spoken, cast, workdir, gap=GAP, natural=True)
    props = _finish(build_props(plan, durs, heard, audio=D._public(wav, f"story/{workdir.name}-voice.wav"), size=size), workdir)
    D._remotion(props, out)
    srt_path = write_srt(plan["lines"], durs, GAP, out.with_suffix(".srt"))
    starts, t = [], 0.0   # giây bắt đầu từng câu (video dài cần để ghi mốc chương)
    for d in durs:
        starts.append(t)
        t = round(t + d + GAP, 3)
    return {"path": out, "srt": srt_path, "duration": props["duration"], "starts": starts}


def main(argv: list[str]) -> int:
    if len(argv) < 2 or argv[0] not in ("check", "stills", "render"):
        print(__doc__)
        return 2
    cmd, script = argv[0], Path(argv[1])
    plan = json.loads(script.read_text(encoding="utf-8"))
    err, miss = check(plan, load_kit(), D.load_cast())
    for e in err:
        print("  LỖI:", e)
    for m in miss:
        print("  THIẾU trong bộ đồ nghề:", m)
    if miss:
        print("  -> thêm món thiếu vào assets/kit/kit.json rồi chạy: python draw_kit.py --first <tên>")
    import os
    if err or (miss and not (cmd == "stills" and os.environ.get("STORY_DRAFT"))):   # STORY_DRAFT=1: duyệt nháp khi bộ còn thiếu món
        return 1
    props = build_props(plan, size=(1920, 1080) if os.environ.get("STORY_WIDE") else (1080, 1920))   # STORY_WIDE=1: duyệt khung ngang
    print(f"Kịch bản đạt ({len(plan['lines'])} câu, {len(props['shots'])} hình, khoảng {props['duration']:.0f} giây)")
    if cmd == "check":
        return 0
    if cmd == "stills":
        outd = Path(argv[2] if len(argv) > 2 else "story_stills")
        outd.mkdir(parents=True, exist_ok=True)
        props.pop("_pops"), props.pop("_cuts")
        # mỗi hình 1 khung, lấy ở 85% thời lượng hình: mọi món đã bật ra hết
        ts = [round(s["start"] + s["dur"] * 0.85, 2) for s in props["shots"]]
        if len(argv) > 3:
            ts = [float(x) for x in argv[3].split(",")]
        D._remotion(props, outd / "khung.mp4", ",".join(str(x) for x in ts))
        print(f"{len(ts)} khung ở {outd}/")
        return 0
    render(plan, Path(argv[2] if len(argv) > 2 else "story.mp4"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
