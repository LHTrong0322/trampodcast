"""Nạp giọng xịn Gemini Ludo@kol cho hybrid-test/storyboard_brand.json và xuất file .srt sạch cho YouTube.

Ưu tiên dùng INSIGHT_GEMINI_API_KEY, GEMINI_API_KEY2..9 và GEMINI_API_KEYS trước, để chừa key chính GEMINI_API_KEY
cho pipeline podcast 5:00 sáng. Có cache từng phân đoạn ở hybrid-test/cache/tts_pro/ và không bao giờ in API key ra log.
"""
from __future__ import annotations

import argparse
import base64
import json
import os
import re
import shutil
import subprocess
import time
import wave
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent
SB_IN = ROOT / "storyboard_brand.json"
SB_OUT = ROOT / "storyboard_brand_pro.json"
SRT_OUT = ROOT / "out" / "10-mo-hinh-smart-penguin-ludo.srt"
AUDIO_DIR = ROOT / "public" / "audio"
CACHE_DIR = ROOT / "cache" / "tts_pro"

GEMINI_MODEL = "gemini-3.8-flash-tts"
LUDO_KOL_STYLE = (
    "Ludo, a respected young Vietnamese finance and business KOL. Confident, credible and serious, calm authority, "
    "never playful, never salesy. Standard Northern Vietnamese (Hanoi) accent, crisp and polished, "
    "absolutely no Southern or Mekong accent. About 165 words per minute, firm sentence endings. "
    "English business and tech terms pronounced naturally in English."
)


def _ffmpeg_bin() -> str:
    b = shutil.which("ffmpeg")
    if b:
        return b
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def _gemini_keys() -> list[str]:
    names = ["INSIGHT_GEMINI_API_KEY"] + [f"GEMINI_API_KEY{i}" for i in range(2, 10)]
    seen, out = set(), []
    for n in names:
        k = os.getenv(n, "").strip()
        if k and k not in seen:
            seen.add(k)
            out.append(k)
    extra = os.getenv("GEMINI_API_KEYS", "").strip()
    if extra:
        for k in re.split(r"[\s,;]+", extra):
            k = k.strip()
            if k and k not in seen:
                seen.add(k)
                out.append(k)
    main_k = os.getenv("GEMINI_API_KEY", "").strip()
    if main_k and main_k not in seen:
        out.append(main_k)
    return out


def split_chunks(text: str, max_chars: int = 1200) -> list[str]:
    sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s.strip()]
    out, cur = [], ""
    for s in sents:
        if cur and len(cur) + 1 + len(s) > max_chars:
            out.append(cur)
            cur = s
        else:
            cur = f"{cur} {s}".strip()
    if cur:
        out.append(cur)
    return out


def tts_gemini(text: str, voice: str, model: str, keys: list[str], dead: set[int]) -> bytes:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    prompt = f"{LUDO_KOL_STYLE}\n\nĐọc nguyên văn:\n{text}"
    body = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}},
        },
    }
    last_err = ""
    for idx, key in enumerate(keys):
        if idx in dead:
            continue
        for attempt in range(3):
            r = requests.post(url, params={"key": key}, json=body, timeout=90)
            if r.status_code == 429:
                txt = r.text[:160]
                last_err = f"key#{idx + 1} 429: {txt}"
                if "PerDay" in r.text or "per day" in r.text.lower():
                    dead.add(idx)
                    break
                time.sleep(12 * (attempt + 1))
                continue
            if r.status_code in (401, 403):
                last_err = f"key#{idx + 1} {r.status_code}"
                dead.add(idx)
                break
            if r.status_code in (500, 503):
                time.sleep(8 * (attempt + 1))
                continue
            if not r.ok:
                raise RuntimeError(f"Gemini TTS lỗi {r.status_code}: {r.text[:200]}")
            parts = (((r.json().get("candidates") or [{}])[0].get("content") or {}).get("parts") or [])
            for p in parts:
                inline = p.get("inlineData") or {}
                if inline.get("data"):
                    return base64.b64decode(inline["data"])
            raise RuntimeError("Gemini TTS không trả dữ liệu audio")
    raise RuntimeError(f"Hết lượt mọi key Gemini TTS ({last_err})")


def fmt_srt(sec: float) -> str:
    ms = int(round(max(0.0, sec) * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--voice", default="Ludo")
    ap.add_argument("--model", default=GEMINI_MODEL)
    args = ap.parse_args()

    keys = _gemini_keys()
    if not keys:
        raise RuntimeError("Chưa cấu hình key Gemini trong Secrets")
    print(f"Tìm thấy {len(keys)} key Gemini TTS, bắt đầu thu giọng {args.voice}@kol ({args.model})...", flush=True)

    data = json.loads(SB_IN.read_text(encoding="utf-8"))
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    sr = 24000
    pause_pcm = b"\x00\x00" * int(sr * 0.45)
    sent_pcm = b"\x00\x00" * int(sr * 0.16)

    all_pcm = bytearray()
    cur_t = 0.0
    srt_lines = []
    srt_idx = 1
    dead: set[int] = set()

    for i, sh in enumerate(data["shots"], 1):
        seg_file = CACHE_DIR / f"ludo_{sh['id']}.pcm"
        if seg_file.exists() and seg_file.stat().st_size > 1000:
            pcm = seg_file.read_bytes()
            print(f"  [{i:02d}/{len(data['shots'])}] CACHE {sh['id']} ({len(pcm)/(sr*2):.2f}s)", flush=True)
        else:
            parts = bytearray()
            for ch in split_chunks(sh["text"]):
                parts += tts_gemini(ch, args.voice, args.model, keys, dead)
                parts += sent_pcm
                time.sleep(1.2)
            parts += pause_pcm
            pcm = bytes(parts)
            seg_file.write_bytes(pcm)
            print(f"  [{i:02d}/{len(data['shots'])}] TTS   {sh['id']} ({len(pcm)/(sr*2):.2f}s)", flush=True)

        dur = len(pcm) / (sr * 2)
        sh["start"] = round(cur_t, 3)
        sh["dur"] = round(dur, 3)
        all_pcm += pcm

        sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+", sh["text"]) if s.strip()]
        total_c = sum(len(s) for s in sents) or 1
        tc = cur_t
        for s in sents:
            d = dur * (len(s) / total_c)
            srt_lines.append(f"{srt_idx}\n{fmt_srt(tc)} --> {fmt_srt(tc + d)}\n{s}\n")
            srt_idx += 1
            tc += d
        cur_t += dur

    wav_path = AUDIO_DIR / "full_pro.wav"
    with wave.open(str(wav_path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(bytes(all_pcm))

    mp3_path = AUDIO_DIR / "full_pro.mp3"
    subprocess.run(
        [_ffmpeg_bin(), "-y", "-i", str(wav_path), "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-b:a", "128k", str(mp3_path)],
        check=True, capture_output=True,
    )
    wav_path.unlink(missing_ok=True)

    data["audio"] = "audio/full_pro.mp3"
    data["duration"] = round(cur_t, 3)
    SB_OUT.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    SRT_OUT.parent.mkdir(parents=True, exist_ok=True)
    SRT_OUT.write_text("\n".join(srt_lines), encoding="utf-8")
    print(f"HOÀN TẤT GIỌNG LUDO@KOL: {cur_t/60:.2f} phút ({cur_t:.1f}s) -> {SB_OUT}", flush=True)


if __name__ == "__main__":
    main()
