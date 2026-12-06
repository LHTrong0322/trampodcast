"""Nhận diện nền tảng và ID video từ link, không cần mạng."""
import hashlib
import re
from pathlib import Path
from urllib.parse import parse_qs, urlparse

VIDEO_EXT = {".mp4", ".mov", ".m4v", ".mkv", ".webm"}
AUDIO_EXT = {".mp3", ".wav", ".m4a", ".aac", ".flac", ".ogg", ".opus"}

_YT_ID = re.compile(r"^[A-Za-z0-9_-]{11}$")


def detect_platform(url):
    host = (urlparse(url).hostname or "").lower()
    if host.endswith("youtube.com") or host.endswith("youtu.be") or host.endswith("youtube-nocookie.com"):
        return "youtube"
    if host.endswith("tiktok.com"):
        return "tiktok"
    if host.endswith("instagram.com"):
        return "instagram"
    if host.endswith("facebook.com") or host.endswith("fb.watch") or host.endswith("fb.com"):
        return "facebook"
    return "other"


def youtube_id(url):
    u = urlparse(url)
    host = (u.hostname or "").lower()
    if host.endswith("youtu.be"):
        cand = u.path.strip("/").split("/")[0]
        return cand if _YT_ID.match(cand) else None
    q = parse_qs(u.query).get("v")
    if q and _YT_ID.match(q[0]):
        return q[0]
    m = re.match(r"^/(?:shorts|live|embed|v)/([A-Za-z0-9_-]{11})", u.path)
    return m.group(1) if m else None


def quick_id(url):
    """ID đoán được ngay từ link (để kiểm tra cache trước khi gọi mạng). None nếu cần hỏi yt-dlp."""
    p = detect_platform(url)
    if p == "youtube":
        return youtube_id(url)
    if p == "tiktok":
        m = re.search(r"/(?:video|photo)/(\d+)", url)
        return m.group(1) if m else None
    if p == "instagram":
        m = re.search(r"/(?:reel|reels|p|tv)/([A-Za-z0-9_-]+)", url)
        return m.group(1) if m else None
    if p == "facebook":
        m = re.search(r"/(?:reel|videos)/(\d+)", url) or re.search(r"[?&]v=(\d+)", url)
        return m.group(1) if m else None
    return None


def is_local(item):
    if re.match(r"^https?://", item, re.I):
        return False
    return Path(item).expanduser().exists()


def local_id(path):
    """ID theo nội dung file (cùng file đổi tên vẫn nhận ra là đã xử lý)."""
    h = hashlib.sha1()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()[:16]


def make_key(platform, vid):
    return f"{platform}:{vid}"


def safe_name(s):
    return re.sub(r"[^A-Za-z0-9_.-]", "_", s)[:80]
