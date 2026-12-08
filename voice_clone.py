"""Tách mẫu giọng sạch (30 giây + 8 giây chuẩn) từ link YouTube và clone giọng miễn phí bằng VieNeu-TTS."""
from __future__ import annotations

import argparse
import inspect
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

SR = 24000
_vieneu = None
_ref_texts: dict[str, str] = {}


def _ffmpeg_bin() -> str:
    found = shutil.which("ffmpeg")
    if found:
        return found
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def _run(cmd: list[str]) -> None:
    subprocess.run(cmd, check=True)


def _hint_sec(url: str) -> int | None:
    m = re.search(r"[?&](?:t|start)=(\d+)", url or "")
    return int(m.group(1)) if m else None


def _pick_clean_window(wav_path: Path, win_sec: int, hint_sec: int | None = None) -> tuple[float, float]:
    """Quét audio 24kHz mono để chọn đoạn win_sec giây nói rõ, ít khoảng lặng và ít tạp âm nhất."""
    import wave

    with wave.open(str(wav_path), "rb") as w:
        sr = w.getframerate()
        pcm = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
    total_sec = len(pcm) / sr
    if total_sec <= win_sec + 1:
        return 0.0, max(1.0, total_sec)

    # Tính năng lượng RMS theo từng khung 0.5 giây
    hop = int(sr * 0.5)
    n_frames = len(pcm) // hop
    if n_frames <= win_sec * 2:
        return 0.0, float(win_sec)
    frames = pcm[: n_frames * hop].reshape(n_frames, hop)
    rms = np.sqrt(np.mean(frames ** 2, axis=1) + 1e-9)
    # Độ ổn định giọng nói (tránh đoạn quá im lặng hoặc quá gắt/nhạc to)
    win_f = win_sec * 2
    best_score = -1e9
    best_i = 0
    for i in range(0, n_frames - win_f + 1, 2):
        seg = rms[i : i + win_f]
        active = float(np.mean(seg > 0.02))
        mean_e = float(np.mean(seg))
        std_e = float(np.std(seg))
        # Ưu tiên đoạn nói đều (nhiều khung có tiếng > 0.02, độ dao động vừa phải, không rè)
        score = active * 3.0 + min(mean_e, 0.25) * 4.0 - std_e * 2.0
        if hint_sec is not None:
            t0 = i * 0.5
            if abs(t0 - hint_sec) <= 90:
                score += 0.35
        if score > best_score:
            best_score = score
            best_i = i
    start = best_i * 0.5
    return start, start + win_sec


def extract_from_youtube(url: str, out_30s: Path, out_ref: Path, win_sec: int = 30, ref_sec: int = 8) -> tuple[Path, Path]:
    """Tải audio từ YouTube, lọc sạch nền, cắt 30s chuẩn và 8s mẫu clone tối ưu cho VieNeu."""
    out_30s.parent.mkdir(parents=True, exist_ok=True)
    out_ref.parent.mkdir(parents=True, exist_ok=True)
    hint = _hint_sec(url)
    with tempfile.TemporaryDirectory() as tmp:
        raw = Path(tmp) / "raw.%(ext)s"
        full_wav = Path(tmp) / "full.wav"
        _run([sys.executable, "-m", "yt_dlp", "-x", "--audio-format", "wav", "--no-playlist", "--ffmpeg-location", _ffmpeg_bin(), "-o", str(raw), url])
        got = next(Path(tmp).glob("raw.*"))
        ff = _ffmpeg_bin()
        # Chuẩn hoá về 24kHz mono và lọc dải tần giọng nói (80Hz - 7500Hz) để giảm ồn nền
        _run([
            ff, "-y", "-loglevel", "error", "-i", str(got),
            "-af", "highpass=f=80,lowpass=f=7500",
            "-ac", "1", "-ar", str(SR), str(full_wav),
        ])
        s30, _ = _pick_clean_window(full_wav, win_sec, hint_sec=hint)
        _run([
            ff, "-y", "-loglevel", "error",
            "-ss", f"{s30:.2f}", "-t", str(win_sec), "-i", str(full_wav),
            "-ac", "1", "-ar", str(SR), str(out_30s),
        ])
        s8, _ = _pick_clean_window(out_30s, ref_sec, hint_sec=None)
        _run([
            ff, "-y", "-loglevel", "error",
            "-ss", f"{s8:.2f}", "-t", str(ref_sec), "-i", str(out_30s),
            "-ac", "1", "-ar", str(SR), str(out_ref),
        ])
    print(f"Đã trích mẫu giọng sạch: 30s={out_30s} (từ giây {s30:.1f}), ref={out_ref} ({ref_sec}s)", flush=True)
    return out_30s, out_ref


def _transcribe_ref(ref_wav: Path) -> str:
    """Đọc lại chính xác lời nói trong file mẫu (ref_text) để VieNeu khoá đúng chất giọng và nhịp KOL."""
    txt_f = ref_wav.with_suffix(".txt")
    if txt_f.exists():
        return txt_f.read_text(encoding="utf-8").strip()
    if str(ref_wav) in _ref_texts:
        return _ref_texts[str(ref_wav)]
    try:
        from faster_whisper import WhisperModel
        model = WhisperModel("small", device="cpu", compute_type="int8")
        segs, _ = model.transcribe(str(ref_wav), language="vi")
        txt = " ".join(s.text.strip() for s in segs).strip()
        if txt:
            txt_f.write_text(txt, encoding="utf-8")
        _ref_texts[str(ref_wav)] = txt
        print(f"   (ref_text mẫu {ref_wav.name}: {txt[:80]})", flush=True)
        return txt
    except Exception as ex:
        print(f"   (không đọc được ref_text: {ex})", flush=True)
        _ref_texts[str(ref_wav)] = ""
        return ""


def speak_clone(ref_wav: str, text: str) -> bytes:
    """Đọc 1 câu tiếng Việt bằng VieNeu-TTS clone từ file ref_wav (trả PCM 24kHz 16-bit mono, vibe KOL nét)."""
    global _vieneu
    if _vieneu is None:
        from vieneu import Vieneu

        print("   (tải mô hình VieNeu-TTS để clone giọng KOL…)", flush=True)
        _vieneu = Vieneu()
    ref_p = Path(ref_wav)
    # Làm nét mẫu giọng lần đầu nếu chưa có bản mastered
    master_ref = ref_p.with_name(ref_p.stem + "_kol.wav")
    if not master_ref.exists():
        _run([
            _ffmpeg_bin(), "-y", "-loglevel", "error", "-i", str(ref_p),
            "-af", "highpass=f=75,acompressor=threshold=-20dB:ratio=3:attack=5:release=50,loudnorm=I=-16:TP=-1.5:LRA=9",
            "-ac", "1", "-ar", str(SR), str(master_ref),
        ])
    ref = str(master_ref)
    ref_txt = _transcribe_ref(master_ref)
    sig = inspect.signature(_vieneu.infer)
    kw: dict = {}
    if "ref_audio" in sig.parameters:
        kw["ref_audio"] = ref
    if "denoise" in sig.parameters:
        kw["denoise"] = True
    if ref_txt and "ref_text" in sig.parameters:
        kw["ref_text"] = ref_txt
    audio = _vieneu.infer(text, **kw) if kw else _vieneu.infer(text, ref_audio=ref)
    a = np.asarray(audio, dtype=np.float32).reshape(-1)
    raw = (np.clip(a, -1, 1) * 32767).astype("<i2").tobytes()
    p = subprocess.run(
        [_ffmpeg_bin(), "-y", "-loglevel", "error", "-f", "s16le", "-ar", "48000", "-ac", "1",
         "-i", "pipe:0",
         "-af", "highpass=f=75,equalizer=f=3200:t=q:w=1.2:g=2.5,acompressor=threshold=-18dB:ratio=2.5:attack=5:release=50",
         "-f", "s16le", "-ar", str(SR), "-ac", "1", "pipe:1"],
        input=raw, capture_output=True, check=True,
    )
    return p.stdout


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", required=True)
    ap.add_argument("--out", default="assets/voices/long_30s.wav")
    ap.add_argument("--ref", default="assets/voices/long_ref.wav")
    args = ap.parse_args()
    extract_from_youtube(args.url, Path(args.out), Path(args.ref))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
