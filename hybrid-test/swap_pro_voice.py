"""Nạp giọng xịn Gemini Ludo@kol cho hybrid-test/storyboard_brand.json, kèm bot rà soát Whisper
tự cắt bỏ đoạn đọc nhầm prompt tiếng Anh (hoặc đọc lại riêng đoạn lỗi) và xuất file .srt sạch.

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
import tempfile
import time
import unicodedata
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

PROMPT_LEAK_WORDS = {
    "ludo", "respected", "confident", "credible", "authority", "playful", "salesy",
    "northern", "hanoi", "accent", "polished", "absolutely", "southern", "mekong",
    "minute", "intonation", "sentence", "endings", "pronounced", "naturally",
    "transcript", "director", "headings", "aloud", "profile", "nguyên", "văn",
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
    prompt = (
        "# AUDIO PROFILE\n" + LUDO_KOL_STYLE + "\n\n"
        "# DIRECTOR'S NOTES\nRead ONLY the transcript below, in Vietnamese, word for word, exactly ONCE. "
        "Never repeat any sentence or phrase. Stop right after the last word. "
        "Do not read these notes or any headings aloud.\n\n"
        "# TRANSCRIPT\n" + text.strip()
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
            r = requests.post(url, params={"key": key}, json=body, timeout=90)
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
            parts = (((r.json().get("candidates") or [{}])[0].get("content") or {}).get("parts") or [])
            for p in parts:
                inline = p.get("inlineData") or {}
                if inline.get("data"):
                    return base64.b64decode(inline["data"])
            raise RuntimeError("Gemini TTS không trả dữ liệu audio")
    raise RuntimeError(f"Hết lượt mọi key Gemini TTS ({last_err})")


def _norm(w: str) -> str:
    w = unicodedata.normalize("NFC", w.lower())
    return re.sub(r"[^\wÀ-ỹ]", "", w)


def qa_and_trim_pcm(pcm: bytes, expected_text: str, sr: int, whisper_model) -> tuple[bytes | None, str]:
    """Dùng faster-whisper rà soát đoạn audio (giải mã bằng ffmpeg -> numpy như tts_qa.py để tránh lỗi PyAV trên GitHub):
    - Tự cắt bỏ đoạn đọc nhầm prompt tiếng Anh ở đầu hoặc giữa (trả về PCM sạch).
    - Nếu cả đoạn bị lỗi nặng / đọc sai ngôn ngữ thì trả (None, lý do) để đọc lại riêng đoạn đó.
    """
    import numpy as np
    raw16 = subprocess.run(
        [_ffmpeg_bin(), "-loglevel", "error", "-f", "s16le", "-ar", str(sr), "-ac", "1", "-i", "pipe:0",
         "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
        input=pcm, capture_output=True, check=True,
    ).stdout
    audio = np.frombuffer(raw16, np.int16).astype(np.float32) / 32768.0
    segs, info = whisper_model.transcribe(audio, word_timestamps=True, beam_size=1)
    words = []
    for s in segs:
        for wd in (s.words or []):
            nw = _norm(wd.word)
            if nw:
                words.append((nw, float(wd.start), float(wd.end)))

    if not words:
        return None, "whisper không nghe thấy lời nào"

    exp_words = [_norm(w) for w in expected_text.split() if _norm(w)]
    exp_set = set(exp_words)
    first_targets = set(exp_words[:10])

    # Đánh dấu các khoảng thời gian bị dính từ khóa prompt tiếng Anh (không nằm trong kịch bản gốc)
    bad_spans = []
    i = 0
    while i < len(words):
        nw, st, en = words[i]
        if nw in PROMPT_LEAK_WORDS and nw not in exp_set:
            j = i
            while j + 1 < len(words):
                nxt = words[j + 1][0]
                # Kéo dài vùng cắt cho đến khi gặp cụm 2 từ liên tiếp thuộc kịch bản tiếng Việt
                if nxt in exp_set and (j + 2 >= len(words) or words[j + 2][0] in exp_set):
                    break
                j += 1
            bad_spans.append((max(0.0, st - 0.08), words[j][2] + 0.08))
            i = j + 1
        else:
            i += 1

    # Kiểm tra tỷ lệ từ khớp kịch bản gốc (bỏ các đoạn dính prompt)
    kept_words = [nw for nw, st, en in words if not any(a <= (st + en) / 2 <= b for a, b in bad_spans)]
    overlap = sum(1 for nw in kept_words if nw in exp_set) / max(1, len(kept_words))
    coverage = sum(1 for nw in exp_words if nw in set(kept_words)) / max(1, len(exp_words))

    if overlap < 0.45 or coverage < 0.38:
        return None, f"khớp thấp (overlap={overlap:.0%}, cov={coverage:.0%}, lang={getattr(info, 'language', '?')})"

    if not bad_spans:
        return pcm, f"SẠCH (overlap={overlap:.0%}, cov={coverage:.0%})"

    # Cắt bỏ chính xác các khoảng bad_spans trong buffer PCM 16-bit mono
    total_samples = len(pcm) // 2
    keep = bytearray()
    cur_sample = 0
    for a, b in bad_spans:
        sa = max(cur_sample, min(total_samples, int(a * sr)))
        sb = max(sa, min(total_samples, int(b * sr)))
        if sa > cur_sample:
            keep += pcm[cur_sample * 2: sa * 2]
        cur_sample = sb
    if cur_sample < total_samples:
        keep += pcm[cur_sample * 2:]

    cut_sec = sum(b - a for a, b in bad_spans)
    if len(keep) < sr * 2:
        return None, f"cắt xong quá ngắn (đã cắt {cut_sec:.1f}s)"
    return bytes(keep), f"ĐÃ CẮT {len(bad_spans)} đoạn prompt ({cut_sec:.1f}s)"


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
    ap.add_argument("--qa", action="store_true", help="Rà soát Whisper, tự cắt prompt tiếng Anh và đọc lại đoạn lỗi")
    args = ap.parse_args()

    keys = _gemini_keys()
    print(f"Tìm thấy {len(keys)} key Gemini TTS, bắt đầu xử lý giọng {args.voice}@kol (QA={'BẬT' if args.qa else 'TẮT'})...", flush=True)

    whisper_model = None
    if args.qa:
        from faster_whisper import WhisperModel
        print("Đang tải mô hình faster-whisper (small, int8) để rà soát cắt ghép...", flush=True)
        whisper_model = WhisperModel("small", device="cpu", compute_type="int8")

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
    trimmed_cnt, reread_cnt = 0, 0

    for i, sh in enumerate(data["shots"], 1):
        seg_file = CACHE_DIR / f"ludo_{sh['id']}.pcm"
        pcm = seg_file.read_bytes() if (seg_file.exists() and seg_file.stat().st_size > 1000) else None
        status = "CACHE"

        if pcm is not None and whisper_model is not None:
            cleaned, msg = qa_and_trim_pcm(pcm, sh["text"], sr, whisper_model)
            if cleaned is None:
                print(f"  [{i:02d}/{len(data['shots'])}] LỖI   {sh['id']}: {msg} -> đọc lại bằng khung chuẩn", flush=True)
                pcm = None
            elif cleaned != pcm:
                pcm = cleaned
                seg_file.write_bytes(pcm)
                trimmed_cnt += 1
                status = f"TRIM ({msg})"
            else:
                status = f"CACHE OK ({msg})"

        if pcm is None:
            if not keys:
                raise RuntimeError("Thiếu key Gemini để đọc lại đoạn lỗi")
            parts = bytearray()
            for ch in split_chunks(sh["text"]):
                parts += tts_gemini(ch, args.voice, args.model, keys, dead)
                parts += sent_pcm
                time.sleep(1.2)
            parts += pause_pcm
            pcm = bytes(parts)
            seg_file.write_bytes(pcm)
            reread_cnt += 1
            status = "ĐỌC LẠI"

        dur = len(pcm) / (sr * 2)
        print(f"  [{i:02d}/{len(data['shots'])}] {status:34s} {sh['id']} ({dur:.2f}s)", flush=True)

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
    print(f"HOÀN TẤT RÀ SOÁT & CẮT GHÉP: {cur_t/60:.2f} phút (đã cắt {trimmed_cnt} đoạn, đọc lại {reread_cnt} đoạn)", flush=True)


if __name__ == "__main__":
    main()
