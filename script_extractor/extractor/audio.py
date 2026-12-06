"""Level 2: chỉ tải phần âm thanh, chuẩn hoá về WAV 16 kHz mono bằng FFmpeg."""
import subprocess
from pathlib import Path

import yt_dlp

from .config import TEMP_DIR, ffmpeg_path
from .errors import ExtractError, classify
from .native import ydl_opts
from .platforms import safe_name


def download_audio(url, key, cfg):
    out = TEMP_DIR / safe_name(key)
    out.mkdir(parents=True, exist_ok=True)
    opts = ydl_opts(
        cfg,
        skip_download=False,
        format="bestaudio[ext=m4a]/bestaudio/best[height<=480]/best",
        outtmpl=str(out / "source.%(ext)s"),
    )
    try:
        with yt_dlp.YoutubeDL(opts) as ydl:
            ydl.download([url])
    except Exception as e:
        raise classify(e)
    files = [p for p in out.iterdir() if p.name.startswith("source.") and not p.name.endswith(".part")]
    if not files:
        raise ExtractError("no_audio", "yt-dlp không tải được luồng âm thanh")
    return files[0]


def normalize(src, dst=None):
    """WAV 16 kHz, 1 kênh, PCM 16-bit: đúng định dạng Whisper cần."""
    ff = ffmpeg_path()
    if not ff:
        raise ExtractError("file", "Không tìm thấy ffmpeg (chạy lại setup.sh)")
    src = Path(src)
    dst = Path(dst) if dst else src.with_name("audio16k.wav")
    cmd = [ff, "-nostdin", "-y", "-loglevel", "error", "-i", str(src), "-vn", "-ac", "1", "-ar", "16000",
           "-c:a", "pcm_s16le", str(dst)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0 or not dst.exists() or dst.stat().st_size < 1000:
        err = (r.stderr or "").strip().splitlines()
        if any("does not contain any stream" in l or "Output file #0 does not contain" in l for l in err):
            raise ExtractError("no_audio", "File không có luồng âm thanh")
        raise ExtractError("file", "ffmpeg lỗi: " + (err[-1] if err else "không rõ"))
    return dst


def probe_duration(path):
    """Độ dài file (giây) đọc bằng ffmpeg. None nếu không đọc được."""
    ff = ffmpeg_path()
    if not ff:
        return None
    r = subprocess.run([ff, "-nostdin", "-i", str(path)], capture_output=True, text=True)
    import re
    m = re.search(r"Duration:\s*(\d+):(\d+):([\d.]+)", r.stderr or "")
    if not m:
        return None
    return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))
