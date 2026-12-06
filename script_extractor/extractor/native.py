"""Level 1: đọc metadata và phụ đề gốc bằng yt-dlp, không tải video."""
import json
import re

import yt_dlp

from .config import ffmpeg_path, node_path
from .errors import ExtractError, classify

SUB_EXT_ORDER = ("json3", "vtt", "srt")


class _QuietLogger:
    def __init__(self):
        self.warnings = []

    def debug(self, msg):
        pass

    def info(self, msg):
        pass

    def warning(self, msg):
        self.warnings.append(msg)

    def error(self, msg):
        pass


def ydl_opts(cfg, **extra):
    opts = {
        "quiet": True,
        "no_warnings": True,
        "noprogress": True,
        "skip_download": True,
        "socket_timeout": 30,
        "retries": 2,
        "logger": _QuietLogger(),
        "noplaylist": True,
    }
    node = node_path()
    if node:
        opts["js_runtimes"] = {"node": {"path": node}}
    ff = ffmpeg_path()
    if ff:
        opts["ffmpeg_location"] = ff
    if cfg.get("cookies_from_browser"):
        opts["cookiesfrombrowser"] = (cfg["cookies_from_browser"],)
    opts.update(extra)
    return opts


def fetch_info(url, cfg):
    try:
        with yt_dlp.YoutubeDL(ydl_opts(cfg)) as ydl:
            info = ydl.extract_info(url, download=False)
    except Exception as e:  # yt-dlp ném DownloadError với thông điệp gốc
        raise classify(e)
    if info is None:
        raise ExtractError("unsupported", "yt-dlp không trả về thông tin")
    if info.get("_type") == "playlist":
        raise ExtractError("unsupported", "Đây là playlist: hãy dán link từng video hoặc dùng lệnh batch")
    return info


def metadata(info):
    """Chỉ lấy đúng cái nền tảng trả về. Không có thì None."""
    return {
        "video_id": info.get("id"),
        "title": info.get("title") or None,
        "creator": info.get("channel") or info.get("uploader") or info.get("creator") or None,
        "duration": info.get("duration"),
        "language": info.get("language") or None,
        "upload_date": info.get("upload_date") or None,
        "webpage_url": info.get("webpage_url") or None,
        "extractor": info.get("extractor_key") or None,
    }


def _norm_lang(code):
    return (code or "").lower().split("-")[0]


def pick_track(info, accept_auto=True):
    """Chọn phụ đề theo thứ tự: chính thức đúng ngôn ngữ gốc, rồi phụ đề tự động của ngôn ngữ gốc.
    Không bao giờ chọn phụ đề tự động đã DỊCH sang ngôn ngữ khác."""
    lang = _norm_lang(info.get("language"))
    subs = {k: v for k, v in (info.get("subtitles") or {}).items() if k != "live_chat" and v}
    autos = {k: v for k, v in (info.get("automatic_captions") or {}).items() if v}

    if subs:
        cands = [k for k in subs if lang and _norm_lang(k) == lang]
        if not cands and len(subs) == 1:
            cands = list(subs)
        if not cands and not lang:
            # nhiều phụ đề chính thức, không biết ngôn ngữ gốc: lấy bản không phải bản dịch đầu tiên
            cands = [k for k in subs if "orig" in k] or list(subs)[:1]
        if cands:
            return "native_official", cands[0], subs[cands[0]]

    if accept_auto and autos:
        orig = [k for k in autos if k.endswith("-orig")]
        if orig:
            return "native_auto", orig[0], autos[orig[0]]
        if lang:
            exact = [k for k in autos if k.lower() == lang]
            if exact:
                return "native_auto", exact[0], autos[exact[0]]
        if len(autos) == 1:
            k = next(iter(autos))
            return "native_auto", k, autos[k]
    return None


def download_track(formats, cfg):
    by_ext = {f.get("ext"): f for f in formats if f.get("url")}
    for ext in SUB_EXT_ORDER:
        if ext in by_ext:
            with yt_dlp.YoutubeDL(ydl_opts(cfg)) as ydl:
                data = ydl.urlopen(by_ext[ext]["url"]).read().decode("utf-8", "replace")
            return ext, data
    return None, None


def _ts(t):
    total = 0.0
    for part in t.replace(",", ".").split(":"):
        total = total * 60 + float(part)
    return total


_TAG = re.compile(r"<[^>]+>")


def parse_json3(data):
    segs = []
    for ev in json.loads(data).get("events", []):
        if "segs" not in ev:
            continue
        text = "".join(s.get("utf8", "") for s in ev["segs"]).replace("\n", " ").strip()
        if not text:
            continue
        start = ev.get("tStartMs", 0) / 1000
        segs.append({"start": start, "end": start + ev.get("dDurationMs", 0) / 1000, "text": text})
    return segs


def parse_vtt(data):
    """Đọc VTT/SRT. Phụ đề tự động kiểu 'cuộn' (mỗi cue lặp lại dòng trước) được gỡ trùng ở clean.py."""
    segs = []
    blocks = re.split(r"\n\s*\n", data.replace("\r", ""))
    for b in blocks:
        lines = [l for l in b.split("\n") if l.strip()]
        idx = next((i for i, l in enumerate(lines) if "-->" in l), None)
        if idx is None:
            continue
        m = re.match(r"\s*([\d:.,]+)\s*-->\s*([\d:.,]+)", lines[idx])
        if not m:
            continue
        text_lines = [_TAG.sub("", l).strip() for l in lines[idx + 1:]]
        text_lines = [l for l in text_lines if l]
        if not text_lines:
            continue
        segs.append({"start": _ts(m.group(1)), "end": _ts(m.group(2)), "lines": text_lines,
                     "text": " ".join(text_lines)})
    return segs


def native_transcript(info, cfg):
    """Trả về (method, lang, segments) hoặc None nếu không có phụ đề dùng được."""
    picked = pick_track(info, cfg.get("accept_auto_subtitles", True))
    if not picked:
        return None
    method, lang, formats = picked
    weak = {x.lower() for x in cfg.get("whisper_over_auto_langs") or []}
    if method == "native_auto" and _norm_lang(lang) in weak:
        return None  # phụ đề tự động ngôn ngữ này kém: để pipeline chuyển sang Whisper
    ext, data = download_track(formats, cfg)
    if not data:
        return None
    segs = parse_json3(data) if ext == "json3" else parse_vtt(data)
    if not segs:
        return None
    return method, lang, segs
