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
    return {"id": cid, "name": c.get("name", cid), "src": _public(f, f"cast/{cid}/{name}.png"), "facing": facing,
            "mood": pose or "neutral", **({"label": label} if label else {})}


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


def build_props(plan: dict, cast: dict, durs: list[float] | None = None, audio: str = "") -> dict:
    lines = plan["lines"]
    durs = durs or [est_seconds(str(ln.get("text") or "")) for ln in lines]
    scenes, t = [], 0.0
    for ln, d in zip(lines, durs):
        sc = ln.get("scene", "skit")
        bg = ln.get("bg") or BG_DEFAULT.get(sc, "studio")
        bgf = ROOT / "assets" / "cast" / "bg" / f"{bg}.png"
        dur = round(d + GAP, 3)
        item = {"scene": sc, "start": round(t, 3), "dur": dur, "text": ln["text"], "words": word_times(ln["text"], d),
                "speaker": actor(cast, ln["speaker"], ln.get("pose", "neutral")),
                "others": [actor(cast, w["id"], w.get("pose", "neutral")) for w in ln.get("with") or []],
                "bg": _public(bgf, f"cast/bg/{bg}.png") if bgf.exists() else ""}
        for k in ("value", "label", "caption"):
            if ln.get(k):
                item[k] = ln[k]
        for k in ("left", "right"):
            if ln.get(k):
                item[k] = actor(cast, ln[k]["id"], ln[k].get("pose", "neutral"), ln[k].get("label", ""))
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
    R.run_remotion(props, out, frames)


def speak_lines(plan: dict, cast: dict, outdir: Path) -> tuple[Path, list[float]]:
    """Đọc giọng từng câu thoại bằng giọng riêng của nhân vật, ghép thành 1 file. Trả (file wav, độ dài từng câu)."""
    import insight_lab as L
    import video as V
    cfg = V.load_cfg()
    outdir.mkdir(parents=True, exist_ok=True)
    pcm_all, durs, sr = b"", [], V.SR
    for i, ln in enumerate(plan["lines"]):
        voice = cast["characters"][ln["speaker"]].get("voice") or "gemini:Ludo@kol"
        d = outdir / f"{i:02d}"
        if not L.speak(cfg, voice, [ln["text"]], d):
            raise RuntimeError(f"không đọc được giọng {voice} cho câu {i + 1}")
        with wave.open(str(d / "00.wav")) as w:
            sr = w.getframerate()
            pcm = w.readframes(w.getnframes())
        durs.append(round(len(pcm) / 2 / sr, 3))
        pcm_all += pcm + b"\x00\x00" * int(sr * GAP)
    out = outdir / "voice.wav"
    with wave.open(str(out), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm_all)
    return out, durs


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
        _remotion(props, out / "khung.png", ",".join(str(x) for x in ts))
        print(f"{len(ts)} khung ảnh tĩnh ở {out}/ (khung-f<giây>.png)")
        return 0
    out = Path(argv[2] if len(argv) > 2 else "dialogue.mp4")
    wav, durs = speak_lines(plan, cast, Path("dialogue_voice"))
    props = build_props(plan, cast, durs, audio=_public(wav, "dialogue/voice.wav"))
    _remotion(props, out)
    print("Xong:", out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
