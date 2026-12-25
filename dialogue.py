"""Trọng 03/12: khuôn video đối thoại kiểu "kể chuyện có tiểu phẩm" (docs/khuon-video-doi-thoai.md).

Kịch bản là 1 file JSON gồm các câu thoại, mỗi câu 1 cảnh:
    {"title": "...", "lines": [
      {"scene": "skit", "bg": "trade_night", "speaker": "fomo", "pose": "panic", "text": "...",
       "with": [{"id": "penguin", "pose": "think"}]},
      {"scene": "bignum", "speaker": "penguin", "pose": "point", "text": "...", "value": "5.500.000%", "label": "...",
       "with": [{"id": "fomo", "pose": "rekt"}]},
      {"scene": "versus", "speaker": "fomo", "pose": "phone", "text": "...",
       "left": {"id": "fomo", "pose": "phone", "label": "..."}, "right": {"id": "buffett", "pose": "read", "label": "..."}},
      {"scene": "end", "speaker": "penguin", "pose": "neutral", "text": "...", "caption": "1930 · 2026"}]}

Quy trình mới (không còn bot chấm rồi dựng lại nhiều vòng):
    python dialogue.py check  kịch_bản.json            # máy kiểm luật khuôn, không dùng AI
    python dialogue.py stills kịch_bản.json out/       # 6 khung ảnh tĩnh để Trọng duyệt (chưa đọc giọng)
    python dialogue.py render kịch_bản.json out.mp4    # đọc giọng từng câu, dựng 1 lần
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PUBLIC = ROOT / "remotion" / "public"
SCENES = ("skit", "teach", "bignum", "versus", "end")
MAX_WORDS = 32          # mỗi lượt thoại tối đa khoảng 8 giây
MAX_SENTENCES = 2
MAX_SAME_SECONDS = 10   # cùng người nói, cùng kiểu cảnh quá 10 giây là nhàm
GAP = 0.22              # nghỉ giữa 2 câu thoại (giây)
FPS = 30
BG_DEFAULT = {"teach": "studio", "bignum": "studio", "versus": "studio", "end": "wood_room", "skit": "studio"}


def load_cast(path: Path = ROOT / "assets" / "cast" / "cast.json") -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def words_of(text: str) -> list[str]:
    return [w for w in re.split(r"\s+", text.strip()) if w]


def est_seconds(text: str) -> float:
    """Ước độ dài câu đọc khi chưa có giọng (khoảng 2,7 chữ mỗi giây tiếng Việt)."""
    return round(max(1.6, len(words_of(text)) / 2.7 + 0.35), 2)


def pose_file(cast: dict, cid: str, pose: str) -> tuple[Path, str]:
    """File ảnh tư thế. Thiếu thì lùi về tư thế gần nhất (penguin) hoặc neutral. Trả (đường dẫn, tên tư thế dùng thật)."""
    c = cast["characters"][cid]
    d = ROOT / c["dir"]
    if cid == "penguin":
        import mascot as MS
        name = MS.resolve(pose)
        return MS.poses()[name], name
    f = d / f"{pose}.png"
    if f.exists():
        return f, pose
    for alt in ("neutral", "reference"):
        if (d / f"{alt}.png").exists():
            return d / f"{alt}.png", alt
    return d / f"{pose}.png", pose


def validate(plan: dict, cast: dict) -> tuple[list[str], list[str]]:
    """Luật khuôn (docs/khuon-video-doi-thoai.md). Trả (lỗi phải sửa, cảnh báo)."""
    err, warn = [], []
    chars = cast.get("characters") or {}
    lines = plan.get("lines") or []
    if not lines:
        return ["kịch bản chưa có câu thoại nào"], warn
    first = lines[0]
    if first.get("scene") not in ("skit", "versus"):
        err.append("câu 1 phải là tiểu phẩm (skit) hoặc hai phía: mở bằng thoại nhân vật, không mở bằng giảng")
    if re.match(r"\s*(chào|xin chào|smart penguin|hôm nay)", str(first.get("text", "")), re.I):
        err.append("câu 1 không được mở bằng lời chào hay tên kênh")
    run_s, run_key = 0.0, None
    for i, ln in enumerate(lines, 1):
        tag = f"câu {i}"
        sc, sp, text = ln.get("scene"), ln.get("speaker"), str(ln.get("text") or "")
        if sc not in SCENES:
            err.append(f"{tag}: kiểu cảnh '{sc}' không có trong {', '.join(SCENES)}")
        if sp not in chars:
            err.append(f"{tag}: người nói '{sp}' không có trong dàn nhân vật")
        if not text.strip():
            err.append(f"{tag}: thiếu lời thoại")
        if len(words_of(text)) > MAX_WORDS:
            err.append(f"{tag}: {len(words_of(text))} chữ, tối đa {MAX_WORDS} (khoảng 8 giây)")
        if len([s for s in re.split(r"[.!?…]+", text) if s.strip()]) > MAX_SENTENCES:
            err.append(f"{tag}: quá {MAX_SENTENCES} câu trong 1 lượt thoại")
        if re.search("[–—]", json.dumps(ln, ensure_ascii=False)):
            err.append(f"{tag}: có gạch ngang dài (Trọng cấm), dùng dấu phẩy hoặc hai chấm")
        if sc == "bignum" and not ln.get("value"):
            err.append(f"{tag}: cảnh con số lớn thiếu 'value'")
        if sc == "versus" and not (ln.get("left") and ln.get("right")):
            err.append(f"{tag}: cảnh hai phía thiếu 'left' hoặc 'right'")
        for who in [ln] + list(ln.get("with") or []) + [x for x in (ln.get("left"), ln.get("right")) if x]:
            cid = who.get("speaker") if who is ln else who.get("id")
            if cid in chars and cid != "penguin" and who.get("pose"):
                if pose_file(cast, cid, who["pose"])[1] != who["pose"]:
                    warn.append(f"{tag}: {cid} chưa có tư thế '{who['pose']}', tạm dùng tư thế khác")
        for x in ln.get("inserts") or []:
            if beat_time(word_times(text, est_seconds(text)), str(x.get("at", ""))) is None:
                warn.append(f"{tag}: cảnh chèn tại '{x.get('at')}' không thấy cụm chữ đó trong lời thoại, sẽ bỏ")
            if x.get("img") and not insert_file(str(x["img"])):
                warn.append(f"{tag}: chưa có tranh minh hoạ '{x['img']}' (vẽ bằng draw_inserts.py), sẽ bỏ cảnh chèn này")
            if x.get("chart") and x["chart"] not in CHARTS:
                err.append(f"{tag}: biểu đồ '{x['chart']}' không có, chỉ dùng {', '.join(CHARTS)}")
        key = (sp, sc)
        run_s = run_s + est_seconds(text) if key == run_key else est_seconds(text)
        run_key = key
        if run_s > MAX_SAME_SECONDS:
            warn.append(f"{tag}: '{sp}' nói liền {run_s:.0f} giây cùng một kiểu cảnh, nên đổi vai hoặc đổi cảnh")
    return err, warn


def _public(src: Path, sub: str) -> str:
    """Chép ảnh vào remotion/public để Remotion đọc được. Trả đường dẫn tương đối trong public."""
    dst = PUBLIC / sub
    dst.parent.mkdir(parents=True, exist_ok=True)
    if src.exists():
        shutil.copy(src, dst)
    return sub


def actor(cast: dict, cid: str, pose: str = "neutral", label: str = "") -> dict:
    c = cast["characters"][cid]
    f, name = pose_file(cast, cid, pose or "neutral")
    facing = "left"
    if cid == "penguin":
        import mascot as MS
        facing = "right" if name in set(MS._manifest().get("FACING_RIGHT", [])) else "left"
    elif name in set(c.get("facing_right") or []):
        facing = "right"
    # "tag": chữ trên nhãn bong bóng thoại, để "" là ẩn nhãn (Trọng 03/12: bỏ chữ FOMO)
    out = {"id": cid, "name": c.get("tag", c.get("name", cid)), "src": _public(f, f"cast/{cid}/{name}.png"), "facing": facing,
           "mood": pose or "neutral", **({"label": label} if label else {})}
    fv = face_variants(cast, cid, name)
    if "closed" in fv:
        # Trọng 03/12: nhiều tư thế gốc vẽ sẵn miệng há, nên lúc nghỉ dùng bản mỏ khép, lúc nói mới hiện ảnh gốc (há)
        fv["mouth"] = out["src"]
        out["src"] = fv.pop("closed")
    out.update(fv)
    return out


def face_variants(cast: dict, cid: str, name: str) -> dict:
    """Trọng 03/12 (hoạt hình giới hạn): ảnh cùng tư thế nhưng miệng mở / mắt nhắm, nằm ở thư mục talk/ cạnh ảnh gốc.
    Có thì nhân vật mở miệng theo giọng và chớp mắt; không có thì vẫn dựng bình thường."""
    import mascot as MS
    d = (MS.DIR if cid == "penguin" else ROOT / cast["characters"][cid]["dir"]) / "talk"
    out = {}
    for kind in ("mouth", "blink", "closed"):
        f = d / f"{name}_{kind}.png"
        if f.exists():
            out[kind] = _public(f, f"cast/{cid}/{name}_{kind}.png")
    return out


def word_times(text: str, dur: float) -> list[dict]:
    """Mốc chữ trong câu (giây, tính từ đầu cảnh): chia theo độ dài chữ."""
    ws = words_of(text)
    total = sum(len(w) + 2 for w in ws) or 1
    t, out = 0.0, []
    speak = max(0.5, dur - 0.15)
    for w in ws:
        d = speak * (len(w) + 2) / total
        out.append({"t": w, "s": round(t, 3), "e": round(t + d, 3)})
        t += d
    return out


def beat_time(words: list[dict], at: str) -> float | None:
    """Mốc giây của cụm chữ 'at' trong câu (chữ đầu của cụm)."""
    want = [w.lower() for w in words_of(at)]
    toks = [re.sub(r"[^\w%$.,]", "", w["t"].lower()).strip(".,") for w in words]
    for i in range(len(toks)):
        if [t for t in toks[i:i + len(want)]] == [re.sub(r"[^\w%$.,]", "", x).strip(".,") for x in want]:
            return words[i]["s"]
    return None


INSERT_DIR = ROOT / "assets" / "cast" / "insert"
CHARTS = ("timeline", "bars", "stats")


def insert_file(name: str) -> Path | None:
    """Tranh minh hoạ trong kho: JPG (nhẹ, tranh có nền đầy đủ), PNG nếu còn bản cũ."""
    for ext in ("jpg", "png"):
        f = INSERT_DIR / f"{name}.{ext}"
        if f.exists():
            return f
    return None


def insert_library_text() -> str:
    """Kho tranh minh hoạ (chỉ những tranh đã vẽ xong) để đưa vào prompt bot viết kịch bản."""
    f = INSERT_DIR / "library.json"
    lib = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    return "\n".join(f"  {k}: {v['vi']}" for k, v in lib.items()
                     if not k.startswith("_") and insert_file(k)) or "  (kho trống, chỉ dùng thẻ số liệu)"


def build_inserts(ln: dict, words: list[dict], dur: float) -> list[dict]:
    """Trọng 03/12: cảnh chèn tại từ khoá. Trong kịch bản:
      "inserts": [{"at": "100 tỷ đô", "img": "money_mountain", "title": "100 TỶ ĐÔ"},
                  {"at": "Huyền thoại", "chart": "timeline", "title": "...", "items": [{"label": "1930", "text": "..."}]}]
    img: tranh Codex vẽ ở assets/cast/insert/<tên>.jpg (draw_inserts.py). chart: timeline | bars | stats, số lấy đúng như kịch bản.
    Thiếu tranh hoặc không thấy từ khoá thì bỏ cảnh đó, video vẫn dựng được."""
    out = []
    for x in ln.get("inserts") or []:
        t = beat_time(words, str(x.get("at", "")))
        if t is None:
            continue
        d = float(x.get("dur") or (2.6 if x.get("chart") else 1.8))
        d = round(max(0.8, min(d, dur - t - 0.1)), 3)
        it = {"t": round(t, 3), "dur": d, **({"title": x["title"]} if x.get("title") else {})}
        if x.get("img"):
            f = insert_file(str(x["img"]))
            if not f:
                continue
            it.update(kind="img", src=_public(f, f"cast/insert/{f.name}"))
        elif x.get("chart") in CHARTS:
            it.update(kind=x["chart"], items=list(x.get("items") or []))
        else:
            continue
        out.append(it)
    return out


SHOT_EVERY = 2.4   # giây: cứ khoảng này máy quay đổi cú một lần (video mẫu cắt 2 đến 3 giây)


def plan_shots(scene: str, dur: float, cont: bool, cams: list[tuple[float, str]], words: list[dict]) -> list[dict]:
    """Trọng 03/12: máy quay theo luật, không đứng im. Cú máy: wide (toàn), medium (trung), close (cận mặt người nói).
    Câu mới cảnh mới mở bằng toàn, câu nối tiếp mở bằng trung; sau đó cứ khoảng SHOT_EVERY giây đổi cú, ưu tiên cắt
    đúng ở đầu chữ (không cắt giữa chữ) và đúng các mốc 'cam' Trọng ghi trong kịch bản."""
    if scene in ("versus", "end"):
        return [{"t": 0, "shot": "wide"}]
    seq = ["close", "medium", "close", "wide"] if scene != "bignum" else ["punch", "wide", "punch"]
    shots = [{"t": 0, "shot": "medium" if cont else "wide"}]
    fixed = sorted(cams)
    starts = [w["s"] for w in words] or [0.0]
    t, k = 0.0, 0
    while True:
        nxt = [c for c in fixed if c[0] > t + 0.6]
        cand = t + SHOT_EVERY
        if nxt and nxt[0][0] <= cand + 0.8:
            t, shot = nxt[0][0], nxt[0][1]
        else:
            later = [s for s in starts if s >= cand - 0.3]
            if not later:
                break
            t, shot = later[0], seq[k % len(seq)]
            k += 1
        if t > dur - 0.9:
            break
        if shot != shots[-1]["shot"]:
            shots.append({"t": round(t, 3), "shot": shot})
    return shots


def build_props(plan: dict, cast: dict, durs: list[float] | None = None, audio: str = "",
                mouths: list[list[float]] | None = None, heard: list[list[dict] | None] | None = None) -> dict:
    """heard: mốc chữ từng câu đo từ giọng thật (Whisper). Có thì phụ đề, cảnh chèn, đổi tư thế bám đúng lúc nói tới từ khoá;
    không có (ảnh duyệt, Whisper lỗi) thì ước theo độ dài chữ."""
    lines = plan["lines"]
    durs = durs or [est_seconds(str(ln.get("text") or "")) for ln in lines]
    scenes, t = [], 0.0
    prev = None   # (kiểu cảnh, nền, bộ nhân vật, ai đứng trái)
    last_src: dict = {}
    for ln, d in zip(lines, durs):
        sc = ln.get("scene", "skit")
        bg = ln.get("bg") or BG_DEFAULT.get(sc, "studio")
        bgf = ROOT / "assets" / "cast" / "bg" / f"{bg}.png"
        dur = round(d + GAP, 3)
        i_ln = len(scenes)
        real = heard[i_ln] if heard and i_ln < len(heard) else None
        item = {"scene": sc, "start": round(t, 3), "dur": dur, "text": ln["text"], "words": real or word_times(ln["text"], d),
                "speaker": actor(cast, ln["speaker"], ln.get("pose", "neutral")),
                "others": [actor(cast, w["id"], w.get("pose", "neutral")) for w in ln.get("with") or []],
                "bg": _public(bgf, f"cast/bg/{bg}.png") if bgf.exists() else ""}
        for k in ("value", "label", "caption"):
            if ln.get(k):
                item[k] = ln[k]
        # miệng theo giọng thật (hoặc giả lập theo chữ khi chưa có giọng)
        i_line = len(scenes)
        item["speaker"]["talk"] = (mouths[i_line] if mouths and i_line < len(mouths) else mouth_from_words(item["words"], d))
        # đổi tư thế giữa câu tại từ khoá ("beats": [{"at": "99%", "pose": "point", "cam": "close"}])
        cams, poses = [], []
        for b in ln.get("beats") or []:
            bt = beat_time(item["words"], str(b.get("at", "")))
            if bt is None:
                continue
            if b.get("pose"):
                pa = actor(cast, ln["speaker"], b["pose"])
                poses.append({"t": round(bt, 3), **{k: pa[k] for k in ("src", "mouth", "blink", "facing", "mood") if k in pa}})
            if b.get("cam"):
                cams.append((bt, b["cam"]))
        if poses:
            item["speaker"]["poses"] = poses
        ins = build_inserts(ln, item["words"], dur)
        if ins:
            item["inserts"] = ins
        for k in ("left", "right"):
            if ln.get(k):
                item[k] = actor(cast, ln[k]["id"], ln[k].get("pose", "neutral"), ln[k].get("label", ""))
        # Trọng 03/12: 2 câu tiểu phẩm liền nhau cùng nền, cùng 2 nhân vật thì giữ chỗ đứng, không nhảy vào khung lại
        pair = frozenset([ln["speaker"]] + [w["id"] for w in ln.get("with") or []])
        left = ln["speaker"]
        if sc == "skit" and prev and prev[:3] == (sc, bg, pair) and len(pair) == 2:
            item["cont"] = True
            left = prev[3]
            item["speakerRight"] = left != ln["speaker"]
            for act in [item["speaker"]] + item["others"]:   # tư thế câu trước, để mờ dần sang tư thế mới
                old = last_src.get(act["id"])
                if old and old != act["src"]:
                    act["prev"] = old
        item["shots"] = plan_shots(sc, dur, bool(item.get("cont")), cams, item["words"])
        prev = (sc, bg, pair, left)
        last_src = {a["id"]: (a.get("poses") or [a])[-1]["src"] for a in [item["speaker"]] + item["others"]}
        scenes.append(item)
        t += dur
    return {"comp": "Dialogue", "fps": FPS, "width": 1080, "height": 1920, "duration": round(t + 0.6, 3),
            "audio": audio, "scenes": scenes, "title": plan.get("title", ""),
            "brand": {"name": "Smart Penguin Insights"}}


def still_times(props: dict, n: int = 6) -> list[float]:
    """n khung để duyệt: giữa mỗi cảnh, chọn đều nếu nhiều cảnh hơn n."""
    sc = props["scenes"]
    idx = [round(i * (len(sc) - 1) / max(1, n - 1)) for i in range(n)] if len(sc) > n else range(len(sc))
    # lấy lúc 70% câu thoại: bong bóng đã hiện gần hết chữ
    return [round(sc[i]["start"] + sc[i]["dur"] * 0.7, 2) for i in sorted(set(idx))]


def _remotion(props: dict, out: Path, frames: str = ""):
    import insight_render as R
    if not (PUBLIC / "fonts").exists():   # font chữ Việt và logo, như insight_render.prep_public
        shutil.copytree(ROOT / "fonts", PUBLIC / "fonts")
    if (ROOT / "logo.png").exists():
        shutil.copy(ROOT / "logo.png", PUBLIC / "logo.png")
    R.run_remotion(props, out, frames)


MOUTH_HOLD = 3      # số khung há mỗi lần (3 khung = 0,1 giây)
MOUTH_REST = 4      # sau mỗi lần há phải khép ít nhất chừng này khung


def mouth_beats(env: list[float], hold: int = MOUTH_HOLD, rest: int = MOUTH_REST) -> list[float]:
    """Trọng 03/12 (xem bản thử): "miệng mở lặp đi lặp lại hơi ảo, không cần lúc nào cũng mở".
    Từ đường độ to giọng (0..1 từng khung) chỉ giữ lại ĐỈNH các âm tiết nhấn: há ngắn ở đỉnh, còn lại khép.
    Đỉnh yếu hơn trung vị các đỉnh của câu thì bỏ (tiếng nói nhỏ, không cần há). Trả 1.0 = há, 0.0 = khép."""
    n = len(env)
    peaks = [i for i in range(1, n - 1) if env[i] >= 0.25 and env[i] >= env[i - 1] and env[i] > env[i + 1]]
    if not peaks:
        return [0.0] * n
    vals = sorted(env[i] for i in peaks)
    floor = vals[len(vals) // 2] * 0.9
    out, free = [0.0] * n, 0
    for i in peaks:
        if env[i] < floor or i < free:
            continue
        a = max(0, i - 1)   # há sớm 1 khung: mắt người thấy khớp tiếng hơn
        for k in range(a, min(n, a + hold)):
            out[k] = 1.0
        free = a + hold + rest
    return out


def mouth_track(pcm: bytes, sr: int, fps: int = FPS) -> list[float]:
    """Há/khép từng khung hình, đo từ độ to của giọng thật (16 bit mono)."""
    import array
    a = array.array("h", pcm)
    step = max(1, int(sr / fps))
    rms = []
    for i in range(0, len(a), step):
        seg = a[i:i + step]
        rms.append((sum(x * x for x in seg) / max(1, len(seg))) ** 0.5 if seg else 0.0)
    if not rms:
        return []
    ref = sorted(rms)[int(len(rms) * 0.95)] or 1.0
    env, v = [], 0.0
    for r in rms:   # làm mượt nhẹ để 1 âm tiết chỉ có 1 đỉnh
        v = 0.6 * min(1.0, r / ref) + 0.4 * v
        env.append(v)
    return mouth_beats(env)


def mouth_from_words(words: list[dict], dur: float, fps: int = FPS) -> list[float]:
    """Chưa có giọng (ảnh duyệt, bản không tiếng): giả lập 1 đỉnh giữa mỗi chữ."""
    n = int(dur * fps) + 1
    env = [0.0] * n
    for j, w in enumerate(words):
        a, b = int(w["s"] * fps), int(w["e"] * fps)
        mid = (a + b) // 2
        for k in range(a, min(n, b)):
            env[k] = max(0.0, 0.9 - abs(k - mid) * 0.15) * (1.0 if j % 3 != 2 else 0.6)
    return mouth_beats(env)


def heard_times(text: str, pcm: bytes, sr: int, dur: float) -> list[dict] | None:
    """Trọng 03/12 ("chữ và hình không liên quan"): mốc từng chữ theo giọng THẬT bằng Whisper, như video insight.
    Lỗi, chưa cài Whisper hoặc nghe khớp dưới 50% thì trả None (dùng cách ước theo độ dài chữ)."""
    try:
        import word_align as WA
        return WA.align(words_of(text), WA.heard_words(pcm, sr), dur)
    except Exception as ex:
        print(f"   ! khớp chữ theo giọng thật lỗi: {str(ex)[:150]}", file=sys.stderr)
        return None


def trim_breath(pcm: bytes, sr: int, frame: float = 0.01, rel: float = 0.22, lead: float = 0.08, tail: float = 0.16) -> bytes:
    """Trọng 05/12: "tiếng huỵt huỵt mỗi khi đổi khung hình". Mỗi câu Gemini đọc riêng 1 đoạn, đầu và cuối đoạn có khoảng lặng
    kèm tiếng hít/thở ra; nối các đoạn lại thì tiếng hơi rơi đúng lúc đổi hình. Cắt bỏ phần trước tiếng nói đầu tiên và sau tiếng nói
    cuối cùng (chừa lead/tail giây cho phụ âm nhẹ và đuôi chữ), rồi vuốt to dần/nhỏ dần cho khỏi kêu tách ở chỗ nối.
    Tiếng nói = khung 10 ms có độ lớn từ rel lần mức to của câu trở lên (hơi thở nhỏ hơn hẳn giọng)."""
    import array
    a = array.array("h", pcm[: len(pcm) // 2 * 2])
    n = max(1, int(sr * frame))
    if len(a) < n * 10:
        return pcm
    rms = [(sum(x * x for x in a[i:i + n]) / n) ** 0.5 for i in range(0, len(a) - n + 1, n)]
    loud = sorted(rms)[int(len(rms) * 0.95)] or 1.0
    on = [r >= loud * rel for r in rms]
    run = 3   # 3 khung liền (30 ms) mới tính là tiếng nói, tránh 1 tiếng tách lẻ
    first = next((i for i in range(len(on) - run) if all(on[i:i + run])), None)
    last = next((i + run for i in range(len(on) - run, -1, -1) if all(on[i:i + run])), None)
    if first is None or last is None or last <= first:
        return pcm
    s0 = max(0, first * n - int(lead * sr))
    s1 = min(len(a), last * n + int(tail * sr))
    out = a[s0:s1]
    fi, fo = int(0.012 * sr), int(0.04 * sr)
    for k in range(min(fi, len(out))):
        out[k] = int(out[k] * k / fi)
    for k in range(min(fo, len(out))):
        out[len(out) - 1 - k] = int(out[len(out) - 1 - k] * k / fo)
    return out.tobytes()


GEMINI_DAY = int(__import__("os").getenv("GEMINI_LINES_PER_DAY", "40"))   # khoảng 40 lượt gọi TTS/ngày (đo 05 và 06/12)
TTS_BATCH = int(__import__("os").getenv("TTS_BATCH_SIZE", "3"))            # Trọng 10/12: gộp 3 câu / 1 lượt gọi TTS Gemini (giảm 3x lượt API)
TTS_BATCH_MAX_CHARS = 420


def _plan_batches(lines: list[dict], cast: dict, L) -> list[tuple[str, list[tuple[int, dict]]]]:
    """Gộp tối đa TTS_BATCH câu liên tiếp cùng giọng Gemini thành 1 lượt gọi TTS.
    Câu đã có lẻ trong cache thì giữ riêng để tái sử dụng không tốn lượt; không gộp vượt ranh giới chương (pause)."""
    batches: list[tuple[str, list[tuple[int, dict]]]] = []
    cur_voice, cur_group, cur_chars = "", [], 0

    def flush():
        nonlocal cur_voice, cur_group, cur_chars
        if cur_group:
            batches.append((cur_voice, cur_group))
            cur_voice, cur_group, cur_chars = "", [], 0

    def voice_of(ln: dict) -> str:
        return ln.get("voice") or cast["characters"][ln["speaker"]].get("voice") or "gemini:Ludo@kol"

    def cached_run(i: int) -> int:
        """Trọng 21/12 ("dùng giọng nếu còn nhé"): kịch bản sửa lại (thêm/bớt câu) làm lệch cách gộp 3 câu, cả kho cũ
        thành vô dụng. Nên nếu từ câu i có sẵn một cụm 2 đến TTS_BATCH câu đã đọc trong kho thì lấy y nguyên cụm đó."""
        v = voice_of(lines[i])
        if not v.startswith("gemini") or TTS_BATCH <= 1:
            return 0
        for n in range(min(TTS_BATCH, len(lines) - i), 1, -1):
            grp = lines[i:i + n]
            if any(voice_of(x) != v for x in grp) or any(x.get("pause") and not x.get("keep_with_next") for x in grp[:-1]):
                continue
            joined = " ".join(str(x.get("text") or "").strip() for x in grp)
            try:
                if L.gemini_cached(v, joined):
                    return n
            except Exception:
                return 0
        return 0

    skip = 0
    for i, ln in enumerate(lines):
        if skip:
            skip -= 1
            continue
        n = cached_run(i)
        if n:
            flush()
            batches.append((voice_of(ln), [(k, lines[k]) for k in range(i, i + n)]))
            skip = n - 1
            continue
        voice = voice_of(ln)
        txt = str(ln.get("text") or "").strip()
        cached_single = False
        if voice.startswith("gemini"):
            try:
                cached_single = bool(L.gemini_cached(voice, txt))
            except Exception:
                cached_single = False
        if not voice.startswith("gemini") or TTS_BATCH <= 1 or cached_single:
            flush()
            batches.append((voice, [(i, ln)]))
            continue
        if cur_group and (voice != cur_voice or len(cur_group) >= TTS_BATCH or cur_chars + len(txt) + 1 > TTS_BATCH_MAX_CHARS):
            flush()
        cur_voice = voice
        cur_group.append((i, ln))
        cur_chars += len(txt) + 1
        if ln.get("pause") and not ln.get("keep_with_next"):   # hết chương: ngắt cụm để không dính qua chương sau
            flush()
    flush()
    return batches


def _fade_pcm(pcm: bytes, sr: int, ms: int = 8) -> bytes:
    """Vuốt nhẹ đầu/cuối đoạn PCM khi cắt cụm 3 câu để không có tiếng tách nhỏ."""
    import array
    a = array.array("h", pcm[: len(pcm) // 2 * 2])
    n = min(len(a) // 4, int(sr * ms / 1000))
    if n > 1:
        for k in range(n):
            a[k] = int(a[k] * k / n)
            a[len(a) - 1 - k] = int(a[len(a) - 1 - k] * k / n)
    return a.tobytes()


def gemini_budget_note(plan: dict, cast: dict) -> int:
    """Trọng 07/12 (trần lượt giọng) + 10/12 (gộp 3 câu/lượt): đếm số lượt gọi TTS MỚI bằng Gemini."""
    import insight_lab as L
    batches = _plan_batches(plan["lines"], cast, L)
    need_calls, need_lines = 0, 0
    for voice, group in batches:
        if not voice.startswith("gemini"):
            continue
        joined = " ".join(str(ln.get("text") or "").strip() for _, ln in group)
        try:
            if not L.gemini_cached(voice, joined):
                need_calls += 1
                need_lines += len(group)
        except Exception:
            need_calls += 1
            need_lines += len(group)
    print(f"   Giọng Gemini: cần {need_calls} lượt gọi mới cho {need_lines}/{len(plan['lines'])} câu (gộp tối đa {TTS_BATCH} câu/lượt)", flush=True)
    if need_calls > GEMINI_DAY:
        days = -(-need_calls // GEMINI_DAY)
        try:
            import insight_publish as PB
            PB.tg_text(f"⚠️ Video này cần {need_calls} lượt gọi Gemini mới ({need_lines} câu, đã gộp {TTS_BATCH} câu/lượt), "
                       f"quá lượt 1 ngày (khoảng {GEMINI_DAY} lượt). Sẽ mất khoảng {days} ngày: hôm nay đọc phần đầu giữ vào kho, "
                       "lượt sau chỉ đọc phần còn thiếu.")
        except Exception:
            pass
    return need_calls


# Trọng 07/12: "giọng đọc cần khoảng nghỉ như người thật". Nghỉ sau câu tuỳ dấu câu (giây, tính cả GAP chung):
PAUSE_COMMA = 0.25     # câu bị ngắt giữa chừng (dấu phẩy, hai chấm, không dấu): nối liền như đang nói tiếp
PAUSE_STOP = 0.5       # hết câu (dấu chấm, chấm than)
PAUSE_ASK = 0.7        # câu hỏi: dừng lâu hơn cho người xem kịp nghĩ
PAUSE_CHAPTER = 1.1    # hết một phần, sang chương mới (ln["pause"] do story_long gắn)


def natural_pause(ln: dict) -> float:
    """Khoảng nghỉ sau 1 câu như người thật nói: hết ý nghỉ lâu, ý còn dở nghỉ ngắn, câu hỏi nghỉ lâu nhất."""
    if ln.get("pause"):
        return float(ln["pause"])
    t = str(ln.get("text") or "").rstrip().rstrip('"\'”’)»').rstrip()
    if t.endswith("?"):
        return PAUSE_ASK
    if t.endswith((".", "!", "…")):
        return PAUSE_STOP
    return PAUSE_COMMA


def silence_cuts(pcm: bytes, sr: int, est: list[float], win: float = 1.0, frame: float = 0.02) -> list[float]:
    """Dời từng mốc cắt ước lượng về giữa khoảng lặng gần nhất (trong +/- win giây), để không cắt ngang chữ.
    Khoảng lặng = đoạn âm lượng thấp dài nhất quanh mốc; hoà thì lấy đoạn gần mốc ước hơn. Mốc luôn tăng dần."""
    import array
    a = array.array("h", pcm[: len(pcm) // 2 * 2])
    n = max(1, int(sr * frame))
    rms = [(sum(x * x for x in a[k:k + n]) / max(1, len(a[k:k + n]))) ** 0.5 for k in range(0, len(a), n)]
    if not rms:
        return list(est)
    quiet = max(rms) * 0.06
    total = len(rms) * frame
    out: list[float] = []
    for t in est:
        lo = max(0, int((t - win) / frame))
        hi = min(len(rms), int((t + win) / frame) + 1)
        best, k = None, lo
        while k < hi:
            if rms[k] <= quiet:
                j = k
                while j < hi and rms[j] <= quiet:
                    j += 1
                mid = (k + j) / 2 * frame
                key = (j - k, -abs(mid - t))
                if best is None or key > best[0]:
                    best = (key, mid)
                k = j
            else:
                k += 1
        c = best[1] if best else t
        prev = out[-1] if out else 0.0
        out.append(round(min(total - 0.05, max(prev + 0.05, c)), 3))
    return out


def segment_ok(seg: bytes, sr: int, text: str) -> tuple[bool, str]:
    """Nghe lại 1 đoạn cắt từ cụm (Whisper trên máy, không tốn lượt Gemini) rồi so với câu kịch bản."""
    if len(seg) < sr * 2 * 0.3:
        return False, "đoạn quá ngắn"
    try:
        import tts_qa
        import word_align as WA
        ok, why = tts_qa.judge(" ".join(w for _, _, w in WA.heard_words(seg, sr)), text)
        if ok:   # 10/12 (Buffett câu 18 đọc 2 lần vẫn "ổn"): Whisper nuốt lần đọc thứ 2, nghe riêng từng nửa
            import numpy as np
            a = np.frombuffer(seg, np.int16).astype(np.float32) / 32768
            a16 = np.interp(np.arange(0, len(a), sr / 16000), np.arange(len(a)), a).astype(np.float32)
            if tts_qa.doubled("", text, audio=a16):
                return False, "đọc cả câu 2 lần"
        return ok, why
    except Exception as ex:   # chưa cài Whisper (máy Mac): tin khoảng lặng
        return True, f"không nghe lại được ({str(ex)[:60]})"


def _frame_rms(pcm: bytes, sr: int, frame: float = 0.02):
    import numpy as np
    a = np.frombuffer(pcm[: len(pcm) // 2 * 2], np.int16).astype(np.float32)
    n = max(1, int(sr * frame))
    m = len(a) // n
    if m < 10:
        return None, n
    return np.sqrt((a[: m * n].reshape(m, n) ** 2).mean(axis=1)), n


def squeeze_gaps(pcm: bytes, sr: int, max_gap: float = 1.2, keep: float = 0.45,
                 frame: float = 0.02) -> tuple[bytes, list[float]]:
    """Trọng 15/12 (kinh doanh nhỏ lượt 1, giây 00:51 "phần này bị lỗi mất tiếng"): Gemini đôi khi chèn một khoảng
    im vài giây giữa câu. Đo theo chữ (tts_qa) vẫn "ổn" vì không thiếu chữ, và ngưỡng "dài bất thường" x1,35 không bắt được.
    Khoảng im nằm GIỮA đoạn đọc dài hơn max_gap giây thì rút còn keep giây (không tốn lượt đọc). Trả (pcm, các khoảng đã rút)."""
    try:
        rms, n = _frame_rms(pcm, sr, frame)
    except Exception:
        return pcm, []
    if rms is None:
        return pcm, []
    import numpy as np
    loud = float(np.percentile(rms, 95)) or 1.0
    quiet = rms <= loud * 0.06
    voiced = np.flatnonzero(~quiet)
    if len(voiced) < 2:
        return pcm, []
    first, last = int(voiced[0]), int(voiced[-1])
    out, removed, pos, k = [], [], 0, first
    half = int(keep / 2 / frame)
    while k <= last:
        if quiet[k]:
            j = k
            while j <= last and quiet[j]:
                j += 1
            if (j - k) * frame > max_gap:
                a0, a1 = (k + half) * n * 2, (j - half) * n * 2
                out.append(pcm[pos:a0])
                pos = a1
                removed.append(round((j - k) * frame, 2))
            k = j
        else:
            k += 1
    if not removed:
        return pcm, []
    out.append(pcm[pos:])
    return b"".join(out), removed


def segment_suspect(seg: bytes, sr: int, n_words: int) -> str | None:
    """Đoạn của 1 câu cắt từ cụm đã khớp chữ: khớp chữ chỉ cần nghe ra 50% (chữ còn lại nội suy), nên 1 câu mất tiếng
    vẫn lọt. Bắt bằng đo tiếng, không gọi Whisper: quá ngắn so với số chữ hoặc phần có tiếng nói quá ít."""
    dur = len(seg) / 2 / sr
    if n_words >= 6 and dur < n_words / 6.0:
        return f"quá ngắn ({dur:.1f}s cho {n_words} chữ)"
    if dur >= 1.0:
        try:
            rms, _ = _frame_rms(seg, sr)
        except Exception:
            return None
        if rms is not None:
            import numpy as np
            loud = float(np.percentile(rms, 95)) or 1.0
            ratio = float((rms > loud * 0.06).mean())
            if ratio < 0.35:
                return f"gần như im lặng (tiếng nói {ratio:.0%})"
    return None


TTS_CAP_X = 3.0        # lượt gọi giọng dài tối đa gấp 3 lần độ dài đọc ước tính
TTS_CAP_FLOOR = 30.0   # nhưng không dưới 30 giây (câu ngắn, ngắt nghỉ)
# key Gemini cuối danh sách để dành cho podcast 5:00, lượt dựng video không đụng tới.
# Trọng 25/12 ("GIỮ 1 KEY CHO PODCAST THÔI"): mặc định giữ 1 key (trước đây 2).
# Trọng 18/12 ("vẫn dựng tối nay"): yêu cầu dựng ghi "reserve_keys": "0" thì dùng cả key giữ cho podcast.
def _reserve_keys() -> int:
    """Số key cuối để dành cho podcast. Workflow chỉ chuyển một số trường của dung.json thành biến môi trường,
    nên đọc thẳng trường "reserve_keys" trong yêu cầu dựng (đúng bản của commit đang chạy)."""
    env = __import__("os").getenv("TTS_RESERVE_KEYS", "").strip()
    if env.isdigit():
        return int(env)
    try:
        req = json.loads(Path("render-requests/dung.json").read_text(encoding="utf-8"))
        if str(req.get("reserve_keys", "")).strip() != "":
            return max(0, int(req["reserve_keys"]))
    except Exception:
        pass
    return 1


TTS_RESERVE_KEYS = _reserve_keys()
TTS_TOK_PER_SEC = 25   # đo 18/12 trên probe: 1850 token ra 73,8 giây, tức khoảng 25 token mỗi giây


def _trim_babble(data: dict, text: str):
    """18/12 (lượt 7 dừng ở tên chương "3 đòn bẩy..."): Gemini có lúc nói lan man TRƯỚC khi đọc câu, rồi nói tiếp sau câu.
    Bước soát cũ chỉ cắt được đuôi nên bỏ cả lượt. Ngay khi Gemini trả giọng, nghe từng chữ, tìm đúng 1 lần đọc kịch bản
    và chỉ giữ đoạn đó (bỏ cả lan man đầu lẫn cuối). Lượt đọc gọn sẵn thì để nguyên, không nghe lại.
    Trả (data, kết quả): None là không cần nghe lại, True là đã gọt, False là nghe cả lượt không thấy câu nào."""
    import base64
    import numpy as np
    import podcast as P
    import tts_qa
    parts = data["candidates"][0]["content"]["parts"]
    pcm = b"".join(P.decode_audio(base64.b64decode(x["inlineData"]["data"]), x["inlineData"].get("mimeType", ""))
                   for x in parts if "inlineData" in x)
    sr = P.SAMPLE_RATE
    dur = len(pcm) / 2 / sr
    n = len(tts_qa.words(text))
    if not n or dur <= n * 0.3 * 1.3 + 1.5:   # đọc khoảng 200 chữ/phút: không dài bất thường thì khỏi nghe lại
        return data, None
    a = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
    m = int(len(a) * 16000 / sr)
    a16 = np.interp(np.linspace(0, len(a) - 1, m), np.arange(len(a)), a).astype(np.float32)
    span = tts_qa.script_span(a16, text)
    if not span:
        return data, False
    s0, s1 = span
    cut = pcm[int(s0 * sr) * 2:int(s1 * sr) * 2]
    print(f"   ✂ giữ đúng lần đọc câu ở giây {s0} đến {s1} (lượt dài {dur:.1f} giây, bỏ phần lan man)", flush=True)
    data["candidates"][0]["content"]["parts"] = [
        {"inlineData": {"mimeType": f"audio/L16;codec=pcm;rate={sr}", "data": base64.b64encode(cut).decode()}}]
    return data, True


# Gốc lỗi 18/12 (tài liệu Google cho Gemini 3.8 Flash TTS): trường "text" được đọc NGUYÊN VĂN như lời thoại.
# Lời dặn giọng (AUDIO PROFILE, DIRECTOR'S NOTES) nhét chung vào text nên Gemini đọc to cả phần dặn rồi nói lan man.
# Cách đúng: text chỉ có câu cần đọc, phong cách giọng để ở parts[].speechMetadata.style.
_TTS_META = {"ok": True}


def _split_tts_prompt(prompt: str) -> tuple[str, str]:
    """Tách prompt kiểu cũ của podcast.Gemini.tts thành (lời dặn phong cách, câu cần đọc)."""
    if "# TRANSCRIPT" in prompt:
        head, _, transcript = prompt.partition("# TRANSCRIPT")
        style = head.split("# AUDIO PROFILE", 1)[-1].split("# DIRECTOR'S NOTES", 1)[0].strip()
        return style, transcript.strip()
    if prompt.lstrip().startswith("## Transcript:"):
        return "", prompt.split("## Transcript:", 1)[1].strip()
    return "", prompt.strip()


def _tts_body(body: dict, style: str, transcript: str, meta: bool) -> dict:
    part = {"text": transcript}
    if meta and style:
        part["speechMetadata"] = {"style": style}
    return dict(body, contents=[{"role": "user", "parts": [part]}])



def _cap_tts_runaway() -> None:
    """Trọng 18/12 ("đừng lười, tìm nguyên nhân"): Gemini đọc xong câu không chịu dừng, đọc lại 3 lần hoặc nói lan man
    tới 3 phút một lượt (log: tên chương 12 chữ thành 350 chữ nghe được, mỗi lượt gọi 3 phút), mỗi lượt nuốt rất nhiều
    token nên key hết lượt ngày sau vài câu. Lượt gọi giọng không có trần độ dài (maxOutputTokens).
    Chỉ cho lượt dựng video (file này): đặt trần theo độ dài câu, podcast.py giữ nguyên. Trần chặn trả về rỗng
    thì gọi lại 1 lần không trần, để không bao giờ làm hỏng câu đọc đúng."""
    import podcast as P
    if getattr(P.Gemini._post, "_tts_cap", False):
        return
    orig = P.Gemini._post

    def _post(self, model, body, timeout=240):
        gc = body.get("generationConfig") or {}
        if "AUDIO" in (gc.get("responseModalities") or []) and not getattr(self, "_reserved", False):
            # Trọng 18/12 ("dựng tối nay", nhớ giữ key cho podcast 5:00): lượt dựng video không dùng 2 key cuối,
            # để podcast sáng hôm sau còn lượt đọc giọng. Hết các key còn lại thì dừng, câu đã đọc vẫn nằm trong kho.
            self._reserved = True
            # Trọng 25/12 ("nhiều key mà đọc được có 9 câu"): lỗi gốc là lấy 2 key cuối của self.keys, danh sách
            # ĐÃ bỏ các key giữ trước đó, nên mỗi lần tạo Gemini mới lại giấu thêm 2 key (5 lần là mất 8/10 key).
            # Giờ luôn lấy 2 key cuối của KHO ĐẦY ĐỦ (self.pool), giữ đúng 2 key đó, in 1 lần.
            pool = list(getattr(self, "pool", None) or self.keys)
            n_keep = TTS_RESERVE_KEYS if 0 < TTS_RESERVE_KEYS < len(pool) else 0   # cẩn thận: pool[-0:] là cả danh sách
            keep = list(pool[-n_keep:]) if n_keep else []
            if keep and not set(keep) <= P._SKIP_KEYS:
                print(f"   🔒 giữ riêng {len(keep)} key Gemini cuối cho podcast, lượt dựng này dùng {len(pool) - len(keep)} key còn lại", flush=True)
            P._SKIP_KEYS.update(keep)
            if self.key in P._SKIP_KEYS:
                self._key_for(model)   # đối tượng tạo trước khi giữ key: chuyển ngay sang key được dùng
        if "AUDIO" not in (gc.get("responseModalities") or []) or "maxOutputTokens" in gc:
            return orig(self, model, body, timeout)
        prompt = body["contents"][0]["parts"][0]["text"]
        style, transcript = _split_tts_prompt(prompt)
        n = len(words_of(transcript))
        sec = max(TTS_CAP_FLOOR, n / 165 * 60 * TTS_CAP_X)
        capped = dict(body, generationConfig=dict(gc, maxOutputTokens=int(sec * TTS_TOK_PER_SEC)))
        body = _tts_body(body, style, transcript, _TTS_META["ok"])
        capped = _tts_body(capped, style, transcript, _TTS_META["ok"])
        try:
            data = orig(self, model, capped, timeout)
        except RuntimeError as ex:
            if "HTTP 400" not in str(ex) or not (_TTS_META["ok"] and style):
                raise
            # API chưa nhận speechMetadata: vẫn chỉ gửi câu cần đọc (giọng Ludo), bỏ lời dặn phong cách
            print(f"   ! Gemini không nhận lời dặn phong cách tách riêng ({str(ex)[:120]}), đọc chỉ với câu kịch bản", flush=True)
            _TTS_META["ok"] = False
            body = _tts_body(body, style, transcript, False)
            capped = _tts_body(capped, style, transcript, False)
            data = orig(self, model, capped, timeout)
        try:
            cand = data["candidates"][0]
            has_audio = any("inlineData" in x for x in cand.get("content", {}).get("parts", []))
            used = (data.get("usageMetadata") or {}).get("candidatesTokenCount")
            if cand.get("finishReason") == "MAX_TOKENS":
                print(f"   ✂ Gemini đọc quá dài, chặn ở trần {int(sec)} giây ({used} token) thay vì để chạy vài phút", flush=True)
            if not has_audio:
                print("   ! lượt có trần không trả giọng, gọi lại 1 lần không trần", flush=True)
                return orig(self, model, body, timeout)
        except Exception:
            pass
        try:
            data, _ = _trim_babble(data, transcript)
        except Exception as ex:
            print(f"   ! không gọt được phần lan man ({str(ex)[:80]})", flush=True)
        return data
    _post._tts_cap = True
    P.Gemini._post = _post


def _render_req() -> dict:
    """Yêu cầu dựng đang chạy (render-requests/dung.json), đọc thẳng vì workflow chỉ chuyển vài trường thành biến môi trường."""
    try:
        return json.loads(Path("render-requests/dung.json").read_text(encoding="utf-8"))
    except Exception:
        return {}


def _cache_file(L, voice: str, text: str) -> tuple[Path | None, str]:
    """File giọng trong kho cho đúng đoạn chữ này (cùng cách tìm với insight_lab.speak), kèm chữ đã chuẩn hoá để đọc."""
    prov, name = voice.split(":", 1)
    if prov != "gemini":
        return None, text
    if name == "Ludo":
        name = "Ludo@kol"
    name, _, style = name.partition("@")
    if not style:
        return None, text
    import voice_ab as VA
    import voice_ludo2 as VL
    import os
    txt = VA.speakable(text) if len(text.split()) < 60 else VL.lines(VA.speakable(text))
    cache = Path(os.getenv("TTS_CACHE", "public/insight/tts-cache"))
    return L._find_tts_cache(cache, name, style, VL.STYLE[style], txt), txt


def audit_voice_cache(lines: list[dict], batches, L, reread=None) -> list[str]:
    """Trọng 19/12 ("đoạn này sao tự nhiên đọc tiếng anh? ... phân biệt được đâu là prompt đâu là nội dung"):
    nghe lại mọi câu đã lưu trong kho của video này bằng bộ soát mới (lời dặn bị đọc, tiếng nước ngoài, lặp, thừa, thiếu).
    Câu hỏng thì xoá khỏi kho để lượt dựng đọc lại; reread là các câu Trọng chỉ ra (số thứ tự hoặc 1 cụm chữ trong câu),
    xoá bất kể bộ soát nói gì. Không gọi Gemini, không tốn lượt."""
    import tts_qa
    reread = reread or []

    def asked(i, ln):
        return any((isinstance(r, int) and r == i) or (isinstance(r, str) and r and r in str(ln["text"])) for r in reread)

    bad, seen = [], set()
    units = list(batches)
    # mọi câu lẻ đã có trong kho cũng soát (lượt sau có thể chia cụm khác và dùng lại chúng)
    for i, ln in enumerate(lines):
        voice = ln.get("voice") or "gemini:Ludo@kol"
        if all(i != g[0][0] or len(g) != 1 for _, g in batches):
            units.append((voice, [(i, ln)]))
    for voice, group in units:
        text = " ".join(str(ln["text"]).strip() for _, ln in group)
        f, txt = _cache_file(L, voice, text)
        if f is None or not f.exists() or f in seen:
            continue
        seen.add(f)
        tag = f"câu {group[0][0] + 1}" + (f"-{group[-1][0] + 1}" if len(group) > 1 else "")
        if any(asked(i, ln) for i, ln in group):
            why = "Trọng chỉ ra, đọc lại"
        else:
            try:
                ok, why = tts_qa.check(str(f), txt)
            except Exception as ex:
                print(f"   ? {tag}: không nghe lại được ({str(ex)[:80]})", flush=True)
                continue
            if ok:
                print(f"   ✓ {tag}: {why}", flush=True)
                continue
        print(f"   ✗ {tag}: {why} | \"{text[:90]}\"", flush=True)
        bad.append(f"{tag} ({why}): \"{text[:70]}\"")
        f.unlink()
    return bad


def speak_lines(plan: dict, cast: dict, outdir: Path, gap: float = GAP,
                natural: bool = False) -> tuple[Path, list[float], list[list[float]], list]:
    """Đọc giọng từng câu thoại (gộp tối đa TTS_BATCH câu cùng giọng Gemini thành 1 lượt gọi), ghép thành 1 file.
    Trả (file wav, độ dài từng câu, độ mở miệng từng khung của từng câu, mốc chữ thật từng câu hoặc None)."""
    import insight_lab as L
    import video as V
    _cap_tts_runaway()
    cfg = V.load_cfg()
    outdir.mkdir(parents=True, exist_ok=True)
    pcm_all, durs, mouths, heard, sr = b"", [], [], [], V.SR
    gemini_budget_note(plan, cast)
    lines = plan["lines"]
    batches = _plan_batches(lines, cast, L)
    req = _render_req()
    if req.get("voice_audit") or req.get("reread"):
        print(f"🔎 Soát kho giọng ({len(lines)} câu, {len(batches)} cụm)...", flush=True)
        bad = audit_voice_cache(lines, batches, L, reread=req.get("reread"))
        print(f"🔎 SOÁT KHO XONG: {len(bad)} file giọng hỏng đã bỏ khỏi kho" + "".join(f"\n   - {b}" for b in bad), flush=True)
        if req.get("voice_audit"):
            # Trọng 19/12: lượt chỉ soát kho dừng có chủ đích, workflow đọc file này để báo "soát xong" thay vì "bị lỗi"
            Path("out").mkdir(exist_ok=True)
            Path("out/dung-co-chu-dich.txt").write_text(
                f"🔎 Soát kho giọng xong (chưa dựng video, không tốn lượt Gemini): {len(bad)} chỗ hỏng đã bỏ khỏi kho để đọc lại"
                + "".join(f"\n- {b}" for b in bad), encoding="utf-8")
            raise SystemExit(f"SOÁT KHO GIỌNG (chưa dựng, không tốn lượt Gemini): {len(bad)} chỗ hỏng: " + "; ".join(bad)[:1500])
        batches = _plan_batches(lines, cast, L)   # câu vừa bỏ khỏi kho thì chia cụm lại như câu chưa đọc
    res, failed = {}, []   # câu số i -> (giọng kèm khoảng nghỉ, độ dài, độ mở miệng, mốc chữ)

    def _one(voice, i, ln):
        nonlocal sr
        d = outdir / f"{i:02d}"
        if not L.speak(cfg, voice, [ln["text"]], d):
            raise RuntimeError(f"không đọc được giọng {voice} cho câu {i + 1}")
        with wave.open(str(d / "00.wav")) as w:
            sr = w.getframerate()
            pcm = w.readframes(w.getnframes())
        pcm = trim_breath(pcm, sr)   # bỏ tiếng hít/thở ở đầu, cuối câu (nghe "huỵt" mỗi lần đổi hình)
        pcm, gaps = squeeze_gaps(pcm, sr)
        if gaps:
            print(f"   câu {i + 1}: rút khoảng im giữa câu {gaps} giây", flush=True)
        bad = segment_suspect(pcm, sr, len(words_of(ln["text"])))
        if bad:
            print(f"   ! câu {i + 1}: giọng nghi lỗi ({bad}), soát kỹ đoạn này khi xem", flush=True)
        speech = round(len(pcm) / 2 / sr, 3)
        if natural and i + 1 < len(lines):   # nghỉ thêm sau câu (phần ngoài gap chung), tính vào độ dài câu để hình khớp giọng
            pcm += b"\x00\x00" * int(sr * max(0.0, natural_pause(ln) - gap))
        hw = heard_times(ln["text"], pcm, sr, speech)
        print(f"   câu {i + 1}: mốc chữ {'theo giọng thật' if hw else 'ước theo độ dài chữ'}", flush=True)
        res[i] = (pcm + b"\x00\x00" * int(sr * gap), round(len(pcm) / 2 / sr, 3), mouth_track(pcm, sr), hw)

    def _try_one(voice, i, ln):
        # Trọng 18/12 ("sao cứ dừng liên tục, fix triệt để"): 1 câu hỏng không dừng cả bài nữa.
        # Để câu đó lại, đọc tiếp các câu sau (câu đạt vào kho giọng), cuối bài đọc lại riêng các câu hỏng.
        try:
            _one(voice, i, ln)
        except RuntimeError as ex:
            if "đọc lỗi" not in str(ex):
                raise
            print(f"   ! câu {i + 1} đọc hỏng, để lại đọc lại ở cuối bài: {str(ex)[:120]}", flush=True)
            failed.append((voice, i, ln))

    for voice, group in batches:
        if len(group) == 1:
            _try_one(voice, *group[0])
            continue

        # Cụm nhiều câu (2-3 câu cùng giọng Gemini): gọi TTS 1 lần, dùng Whisper cắt mốc từng câu
        joined = " ".join(str(ln["text"]).strip() for _, ln in group)
        d = outdir / f"b{group[0][0]:03d}"
        try:
            spoke = L.speak(cfg, voice, [joined], d)
        except RuntimeError as ex:
            if "đọc lỗi" not in str(ex):
                raise
            # Trọng 18/12 (lượt 6 dừng ở cụm câu 25): cụm 3 câu dài Gemini hay đọc lan man, câu lẻ thì qua tốt.
            # Cụm hỏng 4 lần thì đọc lẻ từng câu thay vì dừng cả bài.
            print(f"   ! cụm câu {group[0][0] + 1}-{group[-1][0] + 1} đọc hỏng ({str(ex)[:80]}), đọc lẻ từng câu", flush=True)
            for i, ln in group:
                _try_one(voice, i, ln)
            continue
        if not spoke:
            raise RuntimeError(f"không đọc được giọng {voice} cho cụm câu {group[0][0] + 1}-{group[-1][0] + 1}")
        with wave.open(str(d / "00.wav")) as w:
            sr = w.getframerate()
            pcm_batch = w.readframes(w.getnframes())
        pcm_batch = trim_breath(pcm_batch, sr)
        pcm_batch, gaps = squeeze_gaps(pcm_batch, sr)
        if gaps:
            print(f"   cụm câu {group[0][0] + 1}-{group[-1][0] + 1}: rút khoảng im giữa câu {gaps} giây", flush=True)
        total_sec = len(pcm_batch) / 2 / sr
        hw_all = heard_times(joined, pcm_batch, sr, total_sec)
        wcs = [len(words_of(ln["text"])) for _, ln in group]
        aligned = bool(hw_all) and len(hw_all) == sum(wcs)
        if aligned:   # ranh giới câu = giữa chữ cuối câu trước và chữ đầu câu sau, rồi bám vào khoảng lặng gần nhất
            est, off = [], 0
            for wc in wcs[:-1]:
                off += wc
                est.append((float(hw_all[off - 1]["e"]) + float(hw_all[off]["s"])) / 2.0)
            inner = silence_cuts(pcm_batch, sr, est, win=0.35)
        else:
            # 10/12 (AG phản biện: đọc lẻ cả cụm tốn 1 + 3 lượt). Nghe lại không khớp thì ước ranh giới theo số chữ,
            # bám vào khoảng lặng giữa câu (người đọc luôn ngừng hơi ở dấu chấm), rồi nghe lại TỪNG đoạn:
            # chỉ câu nào đoạn cắt ra sai mới đọc lẻ câu đó.
            lens = [max(1, len(str(ln["text"]).strip())) for _, ln in group]
            est, acc = [], 0
            for c_len in lens[:-1]:
                acc += c_len
                est.append(total_sec * acc / sum(lens))
            inner = silence_cuts(pcm_batch, sr, est, win=1.2)
            print(f"   cụm câu {group[0][0] + 1}-{group[-1][0] + 1}: mốc chữ không khớp, cắt theo khoảng lặng rồi nghe lại từng câu",
                  flush=True)
        cuts = [0.0] + inner + [total_sec]

        off = 0
        for g_idx, (i, ln) in enumerate(group):
            t0, t1 = cuts[g_idx], cuts[g_idx + 1]
            wc = wcs[g_idx]
            b0 = max(0, int(t0 * sr)) * 2
            b1 = min(len(pcm_batch), int(t1 * sr) * 2)
            seg = _fade_pcm(pcm_batch[b0:b1], sr) if b1 > b0 else b""
            if aligned:
                bad = segment_suspect(seg, sr, wc)
                if bad:
                    print(f"   câu {i + 1}: đoạn cắt từ cụm lỗi ({bad}), đọc lẻ riêng câu này", flush=True)
                    off += wc
                    _try_one(voice, i, ln)
                    continue
                sub_hw = [{"t": w["t"], "s": round(max(0.0, w["s"] - t0), 3), "e": round(max(0.0, w["e"] - t0), 3)}
                          for w in hw_all[off:off + wc]]
            else:
                ok, why = segment_ok(seg, sr, ln["text"])
                if not ok:
                    print(f"   câu {i + 1}: đoạn cắt từ cụm lỗi ({why}), đọc lẻ riêng câu này", flush=True)
                    off += wc
                    _try_one(voice, i, ln)
                    continue
                sub_hw = heard_times(ln["text"], seg, sr, len(seg) / 2 / sr)
            off += wc
            if natural and i + 1 < len(lines):
                # trong cùng cụm 3 câu đã có nghỉ tự nhiên của giọng nói, chỉ chèn thêm nếu là câu hỏi hoặc hết chương
                extra_p = natural_pause(ln) - gap if (ln.get("pause") or str(ln["text"]).rstrip().endswith("?")) else 0.0
                if extra_p > 0:
                    seg += b"\x00\x00" * int(sr * extra_p)
            print(f"   câu {i + 1} (cụm {len(group)}): mốc chữ {'theo giọng thật' if sub_hw else 'ước theo độ dài chữ'}", flush=True)
            res[i] = (seg + b"\x00\x00" * int(sr * gap), round(len(seg) / 2 / sr, 3), mouth_track(seg, sr), sub_hw)
    if failed:
        print(f"   ↻ đọc lại {len(failed)} câu hỏng ở lượt đầu: {', '.join(str(i + 1) for _, i, _ in failed)}", flush=True)
        still = []
        for voice, i, ln in failed:
            try:
                _one(voice, i, ln)
            except RuntimeError as ex:
                if "đọc lỗi" not in str(ex):
                    raise
                still.append(f"câu {i + 1}: \"{str(ln['text'])[:70]}\"")
        if still:
            raise RuntimeError(f"{len(still)} câu đọc lỗi 4 lần sau khi đọc lại ở cuối bài ({len(lines) - len(still)}/{len(lines)} câu đã vào kho giọng): "
                               + "; ".join(still))
    for i in range(len(lines)):
        seg, d_i, m_i, h_i = res[i]
        pcm_all += seg
        durs.append(d_i)
        mouths.append(m_i)
        heard.append(h_i)
    out = outdir / "voice.wav"
    with wave.open(str(out), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm_all)
    return out, durs, mouths, heard


# ---------------------------------------------------------------------------
# BOT TIN NÓNG VIẾT KỊCH BẢN ĐỐI THOẠI (Trọng 03/12: "bot tin nóng chạy theo cái mới luôn")
# ---------------------------------------------------------------------------
WRITE_PROMPT = """Bạn viết kịch bản short dọc 9:16 tiếng Việt cho kênh crypto "Smart Penguin Insights", khuôn ĐỐI THOẠI:
các penguin nói chuyện với nhau như tiểu phẩm (kiểu kênh "Bò và Gấu"), KHÔNG phải một người đọc tin.

DÀN NHÂN VẬT (chỉ dùng các mã này):
{cast}

KIỂU CẢNH (chỉ 5 kiểu):
- skit: tiểu phẩm trên nền minh hoạ, người nói + 1 hoặc 2 người phản ứng ("with").
- teach: Smart Penguin giảng 1 ý, tối đa 6 chữ trên màn hình (ghi vào "label").
- bignum: 1 con số chiếm cả khung ("value", "label"), người khác phản ứng ("with").
- versus: chia đôi màn hình, "left" và "right" mỗi bên 1 nhân vật + "label" ngắn.
- end: câu chốt của Smart Penguin, có thể có "caption" ngắn.
NỀN (trường "bg", chỉ cho skit/end): {bgs}

LUẬT CỨNG:
- 6 đến 9 câu thoại, tổng khoảng 30 đến 45 giây. Mỗi câu thoại tối đa 2 câu, tối đa 25 chữ.
- Câu 1 là thoại của Penguin FOMO trong 1 tiểu phẩm (skit), hoảng hoặc hỏi ngây ngô về tin. KHÔNG chào, KHÔNG nói tên kênh.
- Con số do Smart Penguin (penguin) nói, FOMO phản ứng ngay sau. Ít nhất 1 cảnh bignum.
- Không 2 câu liền cùng người nói cùng kiểu cảnh. Có ít nhất 1 nhịp đùa (đùa vào FOMO, không đùa vào người thật hay nạn nhân thật).
- Tự do sáng tạo: được thêm so sánh, ví von, con số minh hoạ cho dễ hiểu (chủ kênh duyệt sau). Ghi mọi con số và nơi lấy vào "sources" (tự nghĩ ra thì ghi "minh hoạ"). Không khuyên mua bán.
- Câu cuối là cảnh end: Smart Penguin chốt bài học. KHÔNG nói "không phải lời khuyên đầu tư" (màn đăng ký cuối đã hiện dòng này). KHÔNG mời theo dõi, đăng ký, like: máy tự thêm cảnh kêu gọi đăng ký ngay sau câu này.
- Lời thoại là văn NÓI để máy đọc: số đọc tự nhiên ("1,2 tỷ đô", "tăng 8 phần trăm"), ticker đọc thành tên coin, không emoji.
- Không dùng dấu gạch ngang dài (em dash, en dash) ở bất cứ đâu.
- "pose" chọn trong danh sách tư thế của đúng nhân vật đó.

CẢNH CHÈN VÀ NHỊP (Trọng 03/12: video phải có nhiều cảnh minh hoạ theo lời thoại, không chỉ nhân vật đứng nói):
- "inserts" trong 1 câu: cảnh chèn bật ra đúng lúc nói tới cụm chữ "at" (cụm này phải có NGUYÊN VĂN trong "text" của câu đó).
  Cả video ít nhất 4 cảnh chèn, mỗi câu tối đa 2, không chèn ngay chữ đầu câu 1 (để người xem thấy nhân vật trước).
- Tranh minh hoạ: {{"at": "...", "img": "<tên>", "title": "2 đến 4 CHỮ IN HOA"}}. CHỈ chọn tên trong kho dưới đây:
{inserts}
- Thẻ số liệu (máy vẽ, số đúng như bạn ghi): {{"at": "...", "chart": "timeline" | "bars" | "stats", "title": "...", "items": [...]}}
  timeline: 2 đến 4 mốc {{"label": "2021", "text": "tối đa 4 chữ"}}; bars: 2 đến 4 cột {{"label": "...", "value": số, "display": "chữ hiện trên cột"}};
  stats: 1 đến 3 thẻ {{"display": "8%", "label": "tối đa 4 chữ"}}. Số trong thẻ phải khớp lời thoại và ghi vào "sources".
- "beats" trong 1 câu: đổi tư thế hoặc cú máy tại từ khoá: [{{"at": "...", "pose": "<tư thế>", "cam": "close" | "punch"}}].

TIN:
{story}
{notes}
Trả về đúng 1 JSON:
{{"title": "tiêu đề Shorts dưới 70 ký tự, có số hoặc câu hỏi",
 "thumb_text": "chữ ảnh bìa 2 đến 5 chữ",
 "caption": "caption TikTok/Reels 1 đến 2 câu",
 "hashtags": ["#crypto", "..."],
 "sources": [{{"value": "con số", "claim": "nói gì", "source": "nguồn", "url": "link nếu có"}}],
 "lines": [
  {{"scene": "skit", "bg": "trade_night", "speaker": "fomo", "pose": "panic", "text": "...", "with": [{{"id": "penguin", "pose": "think"}}]}},
  {{"scene": "bignum", "speaker": "penguin", "pose": "point", "value": "...", "label": "...", "text": "...", "with": [{{"id": "fomo", "pose": "shock"}}],
   "inserts": [{{"at": "...", "img": "whale", "title": "CÁ VOI GOM"}}], "beats": [{{"at": "...", "pose": "chart_up", "cam": "punch"}}]}},
  {{"scene": "versus", "speaker": "fomo", "pose": "think", "text": "...", "left": {{"id": "fomo", "pose": "phone", "label": "..."}}, "right": {{"id": "penguin", "pose": "cool", "label": "..."}}}},
  {{"scene": "end", "bg": "studio", "speaker": "penguin", "pose": "wave", "text": "...", "with": [{{"id": "fomo", "pose": "happy"}}]}}
 ]}}"""


def cast_text(cast: dict, ids: list[str]) -> str:
    import mascot as MS
    rows = []
    for cid in ids:
        c = cast["characters"][cid]
        poses = sorted(MS.poses()) if cid == "penguin" else sorted((c.get("poses") or {}).keys())
        rows.append(f"- {cid}: {c.get('name', cid)}. Vai: {c.get('role', '')}. Tư thế: {', '.join(poses)}")
    return "\n".join(rows)


def write_plan(story: str, ask, notes: list[str] | None = None, ids: list[str] | None = None, tries: int = 2) -> dict:
    """ask(prompt) -> dict: Claude hoặc Gemini. Máy kiểm luật khuôn, sai thì đưa lỗi cho AI viết lại (không tốn lượt giọng)."""
    import podcast as P
    cast = load_cast()
    ids = [i for i in (ids or ["penguin", "fomo"]) if i in cast["characters"]]
    base = WRITE_PROMPT.format(cast=cast_text(cast, ids), bgs=", ".join(cast.get("backgrounds") or {}), inserts=insert_library_text(),
                               story=story[:8000], notes=("\nGÓP Ý PHẢI LÀM THEO:\n" + "\n".join(notes)) if notes else "")
    prompt, err = base, []
    for _ in range(tries):
        plan = P.nodash(ask(prompt))
        plan["format"] = "dialogue"
        err, warn = validate(plan, cast)
        err += [f"người nói '{ln.get('speaker')}' không nằm trong dàn được dùng" for ln in plan.get("lines") or []
                if ln.get("speaker") in cast["characters"] and ln.get("speaker") not in ids]
        # cảnh chèn: tranh phải có trong kho, cụm "at" phải có trong lời thoại, cả video ít nhất 3 cảnh
        n_ins = 0
        for i, ln in enumerate(plan.get("lines") or [], 1):
            ws = word_times(str(ln.get("text") or ""), est_seconds(str(ln.get("text") or "")))
            for x in ln.get("inserts") or []:
                if x.get("img") and not insert_file(str(x["img"])):
                    err.append(f"câu {i}: tranh '{x['img']}' không có trong kho, chỉ chọn tên trong danh sách")
                elif beat_time(ws, str(x.get("at", ""))) is None:
                    err.append(f"câu {i}: cảnh chèn tại '{x.get('at')}' nhưng lời thoại không có nguyên văn cụm đó")
                else:
                    n_ins += 1
        if n_ins < 3:
            err.append(f"mới có {n_ins} cảnh chèn hợp lệ, cần ít nhất 3 (tranh trong kho hoặc thẻ số liệu)")
        if not err:
            plan["check_warnings"] = warn
            return plan
        prompt = base + "\n\nBẢN TRƯỚC SAI LUẬT, sửa hết các lỗi sau:\n- " + "\n- ".join(err) + \
            "\nBản trước: " + json.dumps(plan.get("lines"), ensure_ascii=False)
    raise RuntimeError("kịch bản đối thoại vẫn sai luật khuôn: " + "; ".join(err[:5]))


def draft_text(plan: dict) -> list[str]:
    """Các dòng kịch bản đối thoại để gửi Telegram duyệt."""
    cast = load_cast()
    secs = build_props(plan, cast)["duration"]
    out = [f"Khuôn: ĐỐI THOẠI · {len(plan['lines'])} câu · khoảng {secs:.0f} giây", "",
           f"TIÊU ĐỀ: {plan.get('title', '')}", f"ẢNH BÌA: {plan.get('thumb_text', '')}", ""]
    for i, ln in enumerate(plan["lines"], 1):
        who = cast["characters"].get(ln.get("speaker"), {}).get("name", ln.get("speaker"))
        extra = f" [{ln['value']}: {ln.get('label', '')}]" if ln.get("value") else ""
        if ln.get("left"):
            extra = f" [{ln['left'].get('label', '')} | {ln['right'].get('label', '')}]"
        out.append(f"{i}. ({ln.get('scene')}) {who}: {ln.get('text', '')}{extra}")
    for w in plan.get("check_warnings") or []:
        out.append(f"⚠️ {w}")
    return out


def render(plan: dict, out: Path, voice: str = "", workdir: Path = Path("dialogue_voice")) -> dict:
    """Đọc giọng + dựng 1 lần. voice: ép 1 giọng cho mọi nhân vật (bản nháp), để trống = giọng riêng từng nhân vật."""
    cast = load_cast()
    err, _ = validate(plan, cast)
    if err:
        raise RuntimeError("kịch bản sai luật khuôn: " + "; ".join(err[:5]))
    if voice:
        cast = json.loads(json.dumps(cast))
        for c in cast["characters"].values():
            c["voice"] = voice
    wav, durs, mouths, heard = speak_lines(plan, cast, workdir)
    props = build_props(plan, cast, durs, audio=_public(wav, "dialogue/voice.wav"), mouths=mouths, heard=heard)
    _remotion(props, out)
    return {"path": out, "duration": props["duration"]}


def main(argv: list[str]) -> int:
    if len(argv) < 2 or argv[0] not in ("check", "stills", "render"):
        print(__doc__)
        return 2
    cmd, script = argv[0], Path(argv[1])
    plan, cast = json.loads(script.read_text(encoding="utf-8")), load_cast()
    err, warn = validate(plan, cast)
    for w in warn:
        print("  cảnh báo:", w)
    for e in err:
        print("  LỖI:", e)
    if err:
        print(f"Kịch bản chưa đạt luật khuôn: {len(err)} lỗi")
        return 1
    print(f"Kịch bản đạt luật khuôn ({len(plan['lines'])} câu, khoảng {build_props(plan, cast)['duration']:.0f} giây)")
    if cmd == "check":
        return 0
    if cmd == "stills":
        out = Path(argv[2] if len(argv) > 2 else "dialogue_stills")
        out.mkdir(parents=True, exist_ok=True)
        props = build_props(plan, cast)
        ts = still_times(props)
        _remotion(props, out / "khung.mp4", ",".join(str(x) for x in ts))   # đuôi mp4: mỗi khung ra 1 file khung-f<giây>.png
        print(f"{len(ts)} khung ảnh tĩnh ở {out}/ (khung-f<giây>.png)")
        return 0
    out = Path(argv[2] if len(argv) > 2 else "dialogue.mp4")
    render(plan, out)
    print("Xong:", out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
