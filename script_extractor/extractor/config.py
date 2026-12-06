"""Đường dẫn và cấu hình chung của Script Extractor."""
import json
import os
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG_FILE = ROOT / "config" / "settings.json"
CACHE_DIR = ROOT / "cache"
TEMP_DIR = ROOT / "temp"
LOG_DIR = ROOT / "logs"
MODELS_DIR = ROOT / "models"
TRANSCRIPTS_DIR = ROOT / "transcripts"
ANALYSIS_DIR = ROOT / "analysis"
REWRITE_DIR = ROOT / "rewritten_scripts"
DB_FILE = CACHE_DIR / "library.sqlite"

PLATFORMS = ("youtube", "tiktok", "instagram", "facebook", "local", "other")

# Model Whisper tải một lần vào models/, lần sau dùng lại.
os.environ.setdefault("HF_HUB_CACHE", str(MODELS_DIR))
os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")
os.environ.setdefault("HF_HUB_DISABLE_PROGRESS_BARS", "1")

DEFAULTS = {
    "engine": "mlx",
    "mlx_model": "mlx-community/whisper-large-v3-turbo",
    "faster_model": "small",
    "language": None,
    "prefer_native_subtitles": True,
    "accept_auto_subtitles": True,
    "whisper_over_auto_langs": ["vi"],
    "keep_audio": False,
    "fetch_workers": 3,
    "transcribe_workers": 1,
    "max_retries": 3,
    "retry_backoff_seconds": 5,
    "cookies_from_browser": None,
    "unclear_logprob": -1.0,
    "unclear_no_speech": 0.6,
}


def load_settings(overrides=None):
    cfg = dict(DEFAULTS)
    if CONFIG_FILE.exists():
        data = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
        cfg.update({k: v for k, v in data.items() if not k.startswith("_")})
    if overrides:
        cfg.update({k: v for k, v in overrides.items() if v is not None})
    return cfg


def ensure_dirs():
    for d in (CACHE_DIR, TEMP_DIR, LOG_DIR, MODELS_DIR, ANALYSIS_DIR, REWRITE_DIR):
        d.mkdir(parents=True, exist_ok=True)
    for p in PLATFORMS:
        (TRANSCRIPTS_DIR / p).mkdir(parents=True, exist_ok=True)


def ffmpeg_path():
    """ffmpeg của máy nếu có, không thì bản đóng gói sẵn trong imageio-ffmpeg."""
    found = shutil.which("ffmpeg")
    if found:
        return found
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return None


def node_path():
    return shutil.which("node") or ("/usr/local/bin/node" if Path("/usr/local/bin/node").exists() else None)
