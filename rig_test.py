"""Trọng 14/12: dựng bản thử 60 giây "con rối 2D" (khuôn RigTest), tách hẳn khỏi video thật.
Đọc bảng phân cảnh hybrid-test/rig-nvda60.json, chép ảnh vào remotion/public/rigtest, dò mắt và đầu nhân vật
(rig_detect.py) để làm ảnh dịch chuyển cho đầu nghiêng, trộn giọng lượt 9 với nhạc nền tự tạo (nhạc nhỏ lại khi có giọng,
KHÔNG có tiếng vút, tiếng bụp theo luật Trọng 04-05/12), chuẩn âm lượng -14 LUFS, ghi props cho Remotion.

Chạy: python rig_test.py --voice voice.wav [--spec hybrid-test/rig-nvda60.json] [--out remotion/public/rigtest]
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly

import music
import rig_detect

ROOT = Path(__file__).resolve().parent
PUBLIC = ROOT / "remotion" / "public"


def _copy(rel: str, out: Path) -> str:
    """Chép 1 file của repo vào thư mục public/rigtest, trả đường dẫn tương đối trong public."""
    src = ROOT / rel
    dst = out / "a" / rel.replace("/", "__")
    dst.parent.mkdir(parents=True, exist_ok=True)
    if not dst.exists():
        shutil.copy(src, dst)
    return str(dst.relative_to(PUBLIC))


MAP_PAD = 0.1   # bằng lề vùng lọc của khuôn RigTest (x = -10%, rộng 120%)


def _rig(rel: str, out: Path) -> dict:
    src = ROOT / rel
    r = rig_detect.rig(src)
    eyes = [e for f in r["faces"] for e in f["eyes"]]
    res = {"iw": r["w"], "ih": r["h"], "eyes": eyes}
    if r["head"]:
        mp = out / "maps" / (Path(rel).stem + ".png")
        res["M"] = rig_detect.warp_map(r["head"], r["w"], r["h"], mp, pad=MAP_PAD)
        res["pad"] = MAP_PAD   # Trọng 15/12: ảnh dịch chuyển phủ cả lề vùng lọc, hết nét đen lơ lửng trên đầu
        res["map"] = str(mp.relative_to(PUBLIC))
    print(f"  rig {Path(rel).name}: {len(r['faces'])} mặt, {len(eyes)} mắt, đầu nghiêng={'có' if r['head'] else 'không'}")
    return res


def _load_voice(path: Path, sr: int, dur: float) -> np.ndarray:
    rate, x = wavfile.read(path)
    x = x.astype(np.float64)
    if x.ndim > 1:
        x = x.mean(axis=1)
    x /= 32768.0 if np.abs(x).max() > 2 else 1.0
    if rate != sr:
        x = resample_poly(x, sr, rate)
    n = int(dur * sr)
    return np.pad(x, (0, max(0, n - len(x))))[:n]


def _smooth_gain(target: np.ndarray, hop: float, attack: float, release: float) -> np.ndarray:
    g = np.empty_like(target)
    acc = target[0]
    a_up, a_dn = np.exp(-hop / release), np.exp(-hop / attack)
    for i, v in enumerate(target):
        k = a_dn if v < acc else a_up      # nhạc nhỏ xuống nhanh khi giọng vào, lên lại chậm
        acc = k * acc + (1 - k) * v
        g[i] = acc
    return g


SWELL = 0.95   # độ to nhạc lúc intro thương hiệu, không theo music_level


def intro_windows(shots: list[dict]) -> list[tuple[float, float]]:
    """Khoảng thời gian các cảnh intro thương hiệu (video assets/brand/intro-*)."""
    return [(float(s["start"]), float(s["start"]) + float(s["dur"])) for s in shots
            if "brand/intro-" in str(s.get("video") or "") and "start" in s and "dur" in s]


def music_target(speech: np.ndarray, hop: float, level: float, swells: list[tuple[float, float]] | None = None) -> np.ndarray:
    # Trọng 15/12 ("giảm nhạc nền đi một chút nhé, vì nhạc nền đang to"): level < 1 là nhạc nhỏ hơn mức chuẩn
    target = np.where(speech, 0.16, 0.42) * level
    # Trọng 15/12 ("sau đoạn intro nhớ cho nhạc nổi lên nhé"): trong cảnh intro thương hiệu, lúc giọng nghỉ
    # (sau câu chào kênh) nhạc nổi to lên, giọng vào lại thì nhạc lùi xuống như thường
    t = np.arange(len(speech)) * hop
    for a, b in swells or []:
        win = (t >= a) & (t < b) & ~speech
        target[win] = SWELL
    return target


def mix_audio(voice_path: Path, dur: float, seed: int, fps: int, out: Path, level: float = 1.0,
              swells: list[tuple[float, float]] | None = None) -> list[float]:
    sr = music.SR
    v = _load_voice(voice_path, sr, dur)
    m = np.frombuffer(music.make_music(dur + 1, seed), dtype=np.int16).astype(np.float64) / 32768.0
    m = np.pad(m, (0, max(0, len(v) - len(m))))[: len(v)]
    hop = 0.02
    hs = int(hop * sr)
    nh = len(v) // hs
    rms = np.sqrt(np.mean(v[: nh * hs].reshape(nh, hs) ** 2, axis=1) + 1e-12)
    speech = rms > 10 ** (-38 / 20)
    sp_rms = np.sqrt(np.mean(rms[speech] ** 2)) if speech.any() else 0.1
    m_rms = np.sqrt(np.mean(m ** 2)) or 1.0
    m *= sp_rms / m_rms
    target = music_target(speech, hop, level, swells)
    g = _smooth_gain(target, hop, 0.08, 0.6)
    gs = np.repeat(g, hs)
    gs = np.pad(gs, (0, len(v) - len(gs)), mode="edge")
    t = np.arange(len(v)) / sr
    fade = np.clip(t / 0.8, 0, 1) * np.clip((dur - t) / 1.5, 0, 1)
    mixd = v + m * gs * fade
    raw = out / "mix_raw.wav"
    wavfile.write(raw, sr, (np.clip(mixd, -1, 1) * 32767).astype(np.int16))
    # chuẩn âm lượng 2 lượt (đo rồi chỉnh) về -14 LUFS
    p1 = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(raw), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json",
                         "-f", "null", "-"], capture_output=True, text=True).stderr
    j = json.loads(re.findall(r"\{[^{}]*\}", p1, re.S)[-1])
    af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}"
          f":measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw), "-af", af, "-ar", "48000", "-ac", "2", str(out / "mix.wav")], check=True)
    raw.unlink()
    # độ to giọng từng khung hình (0..1) để mở mỏ linh vật
    spf = sr / fps
    nf = int(dur * fps)
    amp = np.array([np.sqrt(np.mean(v[int(i * spf): int((i + 1) * spf)] ** 2) + 1e-12) for i in range(nf)])
    ref = np.percentile(amp[amp > 10 ** (-38 / 20)], 90) if (amp > 10 ** (-38 / 20)).any() else 0.1
    amp = np.clip(amp / ref, 0, 1)
    amp[amp < 0.12] = 0
    return [round(float(a), 3) for a in amp]


def build(spec_path: Path, voice: Path, out: Path) -> Path:
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    out.mkdir(parents=True, exist_ok=True)
    if not (PUBLIC / "fonts").exists():   # font chữ Việt, như dialogue.py
        shutil.copytree(ROOT / "fonts", PUBLIC / "fonts")
    rigs: dict[str, dict] = {}
    swells = intro_windows(spec["shots"])
    shots = []
    for s in spec["shots"]:
        s = json.loads(json.dumps(s))
        for k in ("set", "bg", "video"):
            if s.get(k):
                s[k] = _copy(s[k], out)
        for c in s.get("chars", []):
            rel = c["src"]
            if c.pop("rig", False):
                if rel not in rigs:
                    rigs[rel] = _rig(rel, out)
                c["rig"] = rigs[rel]
            c["src"] = _copy(rel, out)
            if c.get("talk"):
                c["talk"] = _copy(c["talk"], out)
        for p in s.get("props", []):
            p["src"] = _copy(p["src"], out)
        for m in s.get("mg", []):
            if m.get("src"):
                m["src"] = _copy(m["src"], out)
        s.pop("line", None)
        s.pop("id", None)
        shots.append(s)
    amp = mix_audio(voice, spec["duration"], spec.get("music_seed", 0), spec["fps"], out, float(spec.get("music_level", 1.0)), swells)
    props = {"fps": spec["fps"], "width": spec["width"], "height": spec["height"], "duration": spec["duration"],
             "audio": str((out / "mix.wav").relative_to(PUBLIC)), "amp": amp, "shots": shots}
    pp = out / "props.json"
    pp.write_text(json.dumps(props, ensure_ascii=False), encoding="utf-8")
    print(f"Xong: {pp} ({len(shots)} cảnh, {len(amp)} khung)")
    return pp


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", default="hybrid-test/rig-nvda60.json")
    ap.add_argument("--voice", required=True)
    ap.add_argument("--out", default=str(PUBLIC / "rigtest"))
    a = ap.parse_args()
    build(ROOT / a.spec, Path(a.voice), Path(a.out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
