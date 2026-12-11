"""Nạp giọng xịn Gemini Ludo@kol cho hybrid-test/storyboard_brand.json (phiên bản v3 chuẩn sạch, chống lặp lỗi):

4 lớp bảo vệ vĩnh viễn:
  1. Khung prompt 3 mục chuẩn từ podcast.py (# AUDIO PROFILE / # DIRECTOR'S NOTES / # TRANSCRIPT)
     + tách dòng lấy hơi tự nhiên như voice_ludo2.lines() -> không bao giờ đọc nhầm prompt tiếng Anh.
  2. Giải mã đúng theo mimeType (tránh đọc nhầm header WAV thành tiếng rè/tạch) + fade-in/fade-out 25ms ở điểm nối.
  3. Cổng gác QA nghiêm ngặt bằng chính tts_qa.py của repo (bắt lỗi đọc thừa, đọc thiếu, đọc lặp, tiếng ực đầu câu)
     + kiểm tra lọt từ tiếng Anh prompt. CHỈ đoạn đạt 100% mới được lưu vào cache v3; lỗi thì tự đọc lại (tối đa 3 lần).
  4. Chuỗi lọc tạp âm & master studio (nâng cấp từ voice_master.py): afftdn khử rè/tạp âm nền + highpass + EQ +
     deesser + acompressor + loudnorm chuẩn YouTube (-14 LUFS).

Ưu tiên dùng INSIGHT_GEMINI_API_KEY, GEMINI_API_KEY2..9 và GEMINI_API_KEYS trước, để chừa key chính
GEMINI_API_KEY cho pipeline podcast 5:00 sáng. Không bao giờ in API key ra log.
"""
from __future__ import annotations

import argparse
import base64
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import wave
from pathlib import Path

import numpy as np
import requests

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

SB_IN = ROOT / "storyboard_brand.json"
SB_OUT = ROOT / "storyboard_brand_pro.json"
SRT_OUT = ROOT / "out" / "10-mo-hinh-smart-penguin-ludo.srt"
AUDIO_DIR = ROOT / "public" / "audio"
CACHE_DIR = ROOT / "cache" / "tts_pro_v3"

GEMINI_MODEL = "gemini-3.8-flash-tts"
LUDO_KOL_STYLE = (
    "Ludo, a respected young Vietnamese finance and business KOL. Confident, credible and serious, calm authority, "
    "never playful, never salesy. Standard Northern Vietnamese (Hanoi) accent, crisp and polished, "
    "absolutely no Southern or Mekong accent. About 165 words per minute, firm sentence endings. "
    "English business and tech terms pronounced naturally in English."
)

# Chuỗi lọc rè, khử tạp âm nền và làm ấm/sáng giọng chuẩn studio (dựa trên voice_master.py + afftdn)
MASTER_CHAIN = (
    "afftdn=nf=-25,"
    "highpass=f=85,lowpass=f=11000,"
    "equalizer=f=250:t=q:w=1.2:g=-2.5,"
    "equalizer=f=3500:t=q:w=1.0:g=2.2,"
    "deesser=i=0.35,"
    "acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=2,"
    "loudnorm=I=-14:TP=-1.0:LRA=7"
)

FORBIDDEN_PROMPT_WORDS = {
    "ludo", "respected", "confident", "credible", "authority", "playful", "salesy",
    "northern", "hanoi", "accent", "polished", "absolutely", "southern", "mekong",
    "minute", "intonation", "endings", "pronounced", "naturally",
    "transcript", "director", "headings", "aloud", "profile",
}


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


def format_lines(text: str) -> str:
    """Tách mỗi câu 1 dòng, câu dài tách sau dấu phẩy để giọng Ludo ngắt nghỉ tự nhiên như voice_ludo2.py."""
    out = []
    for s in re.split(r"(?<=[.!?:])\s+", text.strip()):
        if len(s.split()) > 22 and ", " in s:
            parts = s.split(", ")
            cur = parts[0]
            for p in parts[1:]:
                if len(cur.split()) >= 9:
                    out.append(cur + ",")
                    cur = p
                else:
                    cur += ", " + p
            if cur:
                out.append(cur)
        elif s:
            out.append(s)
    return "\n".join(out)


def split_chunks(text: str, max_chars: int = 1100) -> list[str]:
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


def decode_to_pcm24k(raw: bytes, mime: str) -> bytes:
    """Giải mã an toàn mọi định dạng (raw L16 hoặc WAV/MP3/OGG) về đúng PCM 24kHz 16-bit mono."""
    m = (mime or "").lower()
    if ("l16" in m or "pcm" in m) and not raw.startswith(b"RIFF"):
        rate_m = re.search(r"rate=(\d+)", m)
        in_sr = int(rate_m.group(1)) if rate_m else 24000
        if in_sr == 24000:
            return raw[: len(raw) // 2 * 2]
        return subprocess.run(
            [_ffmpeg_bin(), "-loglevel", "error", "-f", "s16le", "-ar", str(in_sr), "-ac", "1",
             "-i", "pipe:0", "-f", "s16le", "-ar", "24000", "-ac", "1", "pipe:1"],
            input=raw, capture_output=True, check=True,
        ).stdout
    return subprocess.run(
        [_ffmpeg_bin(), "-loglevel", "error", "-i", "pipe:0",
         "-f", "s16le", "-ar", "24000", "-ac", "1", "pipe:1"],
        input=raw, capture_output=True, check=True,
    ).stdout


def smooth_edges(pcm: bytes, sr: int = 24000, ms: int = 25) -> bytes:
    """Fade-in / fade-out nhẹ 25ms để triệt tiêu tiếng nổ tạch (click/pop) giữa các đoạn nối."""
    a = np.frombuffer(pcm[: len(pcm) // 2 * 2], dtype="<i2").astype(np.float32)
    n = min(len(a) // 4, int(sr * ms / 1000))
    if n > 1:
        ramp = np.linspace(0.0, 1.0, n, dtype=np.float32)
        a[:n] *= ramp
        a[-n:] *= ramp[::-1]
    return np.clip(a, -32768, 32767).astype("<i2").tobytes()


def tts_gemini_once(text: str, voice: str, model: str, keys: list[str], dead: set[int]) -> bytes:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    prompt = (
        "# AUDIO PROFILE\n" + LUDO_KOL_STYLE + "\n\n"
        "# DIRECTOR'S NOTES\nRead ONLY the transcript below, in Vietnamese, word for word, exactly ONCE. "
        "Never repeat any sentence or phrase. Stop right after the last word. "
        "Do not read these notes or any headings aloud.\n\n"
        "# TRANSCRIPT\n" + format_lines(text)
    )
    body = {
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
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
            r = requests.post(url, params={"key": key}, json=body, timeout=120)
            if r.status_code == 429:
                last_err = f"key#{idx + 1} 429: {r.text[:160]}"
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
            pcm = bytearray()
            parts = (((r.json().get("candidates") or [{}])[0].get("content") or {}).get("parts") or [])
            for p in parts:
                inline = p.get("inlineData") or {}
                if inline.get("data"):
                    pcm += decode_to_pcm24k(base64.b64decode(inline["data"]), inline.get("mimeType", ""))
            if not pcm:
                raise RuntimeError("Gemini TTS không trả dữ liệu audio")
            return smooth_edges(bytes(pcm))
    raise RuntimeError(f"Hết lượt mọi key Gemini TTS ({last_err})")


def strict_qa_check(pcm: bytes, expected_text: str, sr: int = 24000) -> tuple[bool, str, bytes]:
    """Cổng gác QA nghiêm ngặt bằng tts_qa.py + kiểm tra lọt từ prompt tiếng Anh."""
    import tts_qa as QA

    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
        wav_p = Path(tf.name)
    try:
        with wave.open(str(wav_p), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(sr)
            w.writeframes(pcm)

        # 1. Nếu Gemini lỡ đọc lặp cả đoạn 2 lần liền -> cắt sạch nửa sau
        cut_s = QA.double_cut(str(wav_p))
        if cut_s and cut_s > 2.0:
            pcm = smooth_edges(pcm[: int(cut_s * sr) * 2])
            with wave.open(str(wav_p), "wb") as w:
                w.setnchannels(1)
                w.setsampwidth(2)
                w.setframerate(sr)
                w.writeframes(pcm)

        # 2. Kiểm tra lỗi tiếng ực đầu câu + tỷ lệ khớp kịch bản bằng tts_qa.check()
        ok, reason = QA.check(str(wav_p), expected_text)
        if not ok:
            return False, reason, pcm

        # 3. Kiểm tra tuyệt đối không lọt từ khóa prompt tiếng Anh
        heard_words = set(QA.words(" ".join(t for _, _, t in QA.transcribe(str(wav_p)))))
        script_words = set(QA.words(expected_text))
        leaked = sorted((heard_words & FORBIDDEN_PROMPT_WORDS) - script_words)
        if leaked:
            return False, f"lọt từ prompt tiếng Anh: {', '.join(leaked[:4])}", pcm

        return True, reason, pcm
    finally:
        wav_p.unlink(missing_ok=True)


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
    ap.add_argument("--max-retries", type=int, default=3)
    args = ap.parse_args()

    keys = _gemini_keys()
    if not keys:
        raise RuntimeError("Chưa cấu hình key Gemini trong Secrets")
    print(f"Khởi chạy v3 chuẩn sạch ({len(keys)} key Gemini, giọng {args.voice}@kol, QA nghiêm ngặt + lọc rè studio)...", flush=True)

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
        seg_file = CACHE_DIR / f"ludo_v3_{sh['id']}.pcm"
        if seg_file.exists() and seg_file.stat().st_size > 1000:
            pcm = seg_file.read_bytes()
            dur = len(pcm) / (sr * 2)
            print(f"  [{i:02d}/{len(data['shots'])}] CACHE v3  {sh['id']} ({dur:.2f}s)", flush=True)
        else:
            parts = bytearray()
            for c_idx, ch in enumerate(split_chunks(sh["text"]), 1):
                ok_chunk = None
                last_why = ""
                for att in range(1, args.max_retries + 1):
                    raw_pcm = tts_gemini_once(ch, args.voice, args.model, keys, dead)
                    passed, why, cleaned_pcm = strict_qa_check(raw_pcm, ch, sr=sr)
                    if passed:
                        ok_chunk = cleaned_pcm
                        print(f"    -> {sh['id']} đoạn {c_idx} lần {att}: ĐẠT ({why})", flush=True)
                        break
                    last_why = why
                    print(f"    ! {sh['id']} đoạn {c_idx} lần {att}: TỪ CHỐI ({why}) -> đọc lại", flush=True)
                    time.sleep(2.0)
                if ok_chunk is None:
                    raise RuntimeError(f"Cảnh {sh['id']} đoạn {c_idx} không qua được cổng QA sau {args.max_retries} lần ({last_why})")
                parts += ok_chunk
                parts += sent_pcm
                time.sleep(1.2)
            parts += pause_pcm
            pcm = bytes(parts)
            seg_file.write_bytes(pcm)
            dur = len(pcm) / (sr * 2)
            print(f"  [{i:02d}/{len(data['shots'])}] TTS v3 OK {sh['id']} ({dur:.2f}s)", flush=True)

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
        [_ffmpeg_bin(), "-y", "-i", str(wav_path), "-af", MASTER_CHAIN, "-ar", "48000", "-b:a", "160k", str(mp3_path)],
        check=True, capture_output=True,
    )
    wav_path.unlink(missing_ok=True)

    data["audio"] = "audio/full_pro.mp3"
    data["duration"] = round(cur_t, 3)
    SB_OUT.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    SRT_OUT.parent.mkdir(parents=True, exist_ok=True)
    SRT_OUT.write_text("\n".join(srt_lines), encoding="utf-8")
    print(f"HOÀN TẤT v3 SẠCH STUDIO: {cur_t/60:.2f} phút ({cur_t:.1f}s) -> {mp3_path}", flush=True)


if __name__ == "__main__":
    main()
