"""Ghép bảng phân cảnh TAY (neo theo câu chữ) với giọng thật thành file spec cho khuôn RigTest (cách làm bản thử 1).

- Đầu video: lấy nguyên các cảnh đã duyệt trong --head (vd 58,3 giây đầu ở hybrid-test/rig-nvda60.json).
- Phần còn lại: mỗi cảnh trong --board có "from" (cụm chữ mở đầu câu), mỗi nhân vật, đồ vật, đồ hoạ có thể có "at" (cụm chữ)
  và "d" (giây cộng thêm). Máy khớp kịch bản với mốc từng chữ Whisper nghe được (--words) để ra giây thật.
- Không đoán: cụm chữ nào không tìm thấy thì in cảnh báo rõ ràng; có cảnh không tìm thấy "from" thì dừng (exit 1).

Chạy: python hybrid-test/build_full_spec.py --board hybrid-test/nvda_full_board.py --words out/nvda-words.json \
        --script scripts/nvidia-pudgy-approved.json --duration 687.0 --out work/rig-full.json
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

PUNCT = re.compile(r"[.,?!:;“”\"'()…]+")


def norm(w: str) -> str:
    return PUNCT.sub("", w.lower().replace("’", "'")).strip()


def script_words(script: dict) -> list[str]:
    parts = [script.get("hook", ""), script.get("intro", "")]
    for s in script.get("sections", []):
        parts += [s.get("heading", ""), s.get("narration", "")]
    parts.append(script.get("outro", ""))
    return " ".join(p for p in parts if p).split()


class Finder:
    def __init__(self, words: list[str]):
        self.raw = words
        self.n = [norm(w) for w in words]

    def find(self, phrase: str, lo: int = 0, hi: int | None = None) -> int | None:
        toks = [t for t in (norm(x) for x in phrase.split()) if t]
        hi = len(self.n) if hi is None else hi
        for i in range(lo, max(lo, hi - len(toks) + 1)):
            if self.n[i:i + len(toks)] == toks:
                return i
        return None


def load_board(path: Path):
    spec = importlib.util.spec_from_file_location("board", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.SHOTS


def build(board: list[dict], head: dict, words: list[str], times: list[dict], duration: float, warn: list[str]) -> dict:
    F = Finder(words)
    head_shots = [dict(s) for s in head["shots"]]
    head_end = max(s["start"] + s["dur"] for s in head_shots)
    # 1. vị trí chữ mở đầu từng cảnh (tìm tuần tự, không lùi)
    cur, idxs = 0, []
    for sh in board:
        i = F.find(sh["from"], cur)
        if i is None:
            raise SystemExit(f"LỖI: không tìm thấy câu mở cảnh: {sh['from']!r}")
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
        for key in ("set", "bg"):
            if sh.get(key):
                s[key] = sh[key]
        chars = []
        for c in sh.get("chars", []):
            c = {k2: v for k2, v in c.items() if v is not None or k2 in ("at", "d")}
            t = when(c, None)
            if t is not None and t > st + 0.05:
                c["t"] = t
            c.setdefault("seed", round(1.1 + k * 0.73, 2))
            chars.append(c)
        props = []
        for p in sh.get("props", []):
            p = {k2: v for k2, v in p.items() if v is not None or k2 in ("at", "d")}
            t = when(p, None)
            if t is not None and t > st + 0.05:
                p["t"] = t
            out_of(p)
            props.append(p)
        mgs = []
        for m in sh.get("mg", []):
            m = {k2: v for k2, v in m.items() if v is not None or k2 in ("at", "d")}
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
        else:
            x = chars[0]["x"] if (chars and sh["kind"] == "scene") else 0.5
            s["push"] = {"x": x, "y": 0.5, "z": 0.08 if sh["kind"] == "scene" else 0.04}
        if sh.get("grey_at"):
            j = F.find(sh["grey_at"], lo, hi)
            g = times[j]["s"] if j is not None else st + s["dur"] * 0.5
            if j is None:
                warn.append(f"cảnh {k + 1}: không thấy cụm chuyển xám {sh['grey_at']!r}")
            s["grade"] = [{"t": st, "sat": 1.1, "bright": 1.04}, {"t": round(g, 2), "sat": 1.1, "bright": 1.04},
                          {"t": round(g + 0.4, 2), "sat": 0.35, "bright": 0.86}]
        out_shots.append(s)
    return {**{k: v for k, v in head.items() if k != "shots"},
            "note": "Bản full NVDA theo cách bản thử 1: 58,3 giây đầu như bản thử 1, phần sau viết phân cảnh tay, giờ khớp giọng thật.",
            "duration": round(duration, 2), "shots": head_shots + out_shots}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--board", default="hybrid-test/nvda_full_board.py")
    ap.add_argument("--head", default="hybrid-test/rig-nvda60.json")
    ap.add_argument("--words", required=True, help="mốc từng chữ Whisper nghe được: [[giây đầu, giây cuối, chữ], ...]")
    ap.add_argument("--script", default="scripts/nvidia-pudgy-approved.json")
    ap.add_argument("--duration", type=float, required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    import word_align
    words = script_words(json.loads((ROOT / a.script).read_text(encoding="utf-8")))
    heard = [tuple(x) for x in json.loads(Path(a.words).read_text(encoding="utf-8"))]
    times = word_align.align(words, heard, a.duration)
    if times is None:
        print("LỖI: giọng và kịch bản khớp dưới 50%, không dựng.")
        return 1
    warn: list[str] = []
    spec = build(load_board(ROOT / a.board), json.loads((ROOT / a.head).read_text(encoding="utf-8")), words, times, a.duration, warn)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
    for w in warn:
        print("Cảnh báo:", w)
    print(f"Xong: {a.out} ({len(spec['shots'])} cảnh, {spec['duration']} giây, {len(warn)} cảnh báo)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
