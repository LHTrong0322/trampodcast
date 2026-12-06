"""Xử lý một link hoặc một file: phụ đề gốc -> tải audio -> Whisper -> làm sạch -> lưu."""
import shutil
import time
from pathlib import Path

from . import clean, storage
from .audio import download_audio, normalize, probe_duration
from .config import TEMP_DIR
from .db import now
from .errors import ExtractError, classify
from .native import fetch_info, metadata, native_transcript
from .platforms import (AUDIO_EXT, VIDEO_EXT, detect_platform, is_local, local_id, make_key, quick_id,
                        safe_name)
from .transcribe import transcribe


def _retry(fn, cfg, log, label):
    tries = max(1, int(cfg.get("max_retries", 3)))
    for i in range(1, tries + 1):
        try:
            return fn()
        except Exception as e:
            err = classify(e)
            if not err.transient or i == tries:
                raise err
            wait = cfg.get("retry_backoff_seconds", 5) * i
            log(f"   {label}: {err.human()}. Thử lại lần {i + 1}/{tries} sau {wait}s")
            time.sleep(wait)


def cached(lib, item):
    """Trả về bản ghi đã xong nếu link/file này từng xử lý thành công."""
    key = lib.key_for_input(item)
    if not key and not is_local(item):
        vid = quick_id(item)
        if vid:
            key = make_key(detect_platform(item), vid)
    rec = lib.get(key) if key else None
    return rec if rec and rec["status"] == "done" else None


def _whisper_segments(wav, cfg, log, label):
    log(f"   {label}: chạy Whisper ({cfg.get('engine')})...")
    res = transcribe(wav, cfg)
    segs = clean.prepare(res["segments"])
    if not segs:
        raise ExtractError("no_speech", "Whisper không nghe ra lời thoại nào: có thể video chỉ có nhạc/hình")
    return res, segs


def process(item, cfg, lib, force=False, log=print):
    item = item.strip()
    t0 = time.time()
    if not force:
        rec = cached(lib, item)
        if rec:
            return {"key": rec["key"], "status": "cached", "method": rec["method"], "seconds": 0, "out_dir": rec["out_dir"]}
    if is_local(item):
        return _process_local(Path(item).expanduser().resolve(), item, cfg, lib, force, log, t0)
    return _process_url(item, cfg, lib, force, log, t0)


def _fail(lib, key, err, t0, base=None):
    lib.upsert(key, status="failed", error=err.human(), **(base or {}))
    return {"key": key, "status": "failed", "error": err.human(), "reason": err.reason, "seconds": round(time.time() - t0, 1)}


def _process_local(path, item, cfg, lib, force, log, t0):
    if path.suffix.lower() not in VIDEO_EXT | AUDIO_EXT:
        err = ExtractError("file", f"Đuôi file {path.suffix} chưa hỗ trợ (dùng mp4, mov, mp3, wav, m4a...)")
        return {"key": f"local:{path.name}", "status": "failed", "error": err.human(), "reason": err.reason, "seconds": 0}
    vid = local_id(path)
    key = make_key("local", vid)
    lib.remember_input(item, key)
    rec = lib.get(key)
    if rec and rec["status"] == "done" and not force:
        return {"key": key, "status": "cached", "method": rec["method"], "seconds": 0, "out_dir": rec["out_dir"]}
    base = {"platform": "local", "video_id": vid, "source_url": str(path), "title": path.stem, "creator": None}
    lib.upsert(key, status="running", error=None, **base)
    lib.bump_attempts(key)
    tmp = TEMP_DIR / safe_name(key)
    tmp.mkdir(parents=True, exist_ok=True)
    try:
        duration = probe_duration(path)
        wav = normalize(path, tmp / "audio16k.wav")
        res, segs = _whisper_segments(wav, cfg, log, key)
        meta = dict(base, video_id=vid, platform="local", duration=duration, language=res["language"],
                    language_prob=res["language_prob"], method="whisper", model=res["model"], engine=res["engine"],
                    extracted_at=now(), status="done", error=None, stats=clean.counts(segs),
                    whisper_seconds=res["seconds"])
        d = storage.write("local", vid, meta, segs)
        lib.upsert(key, status="done", method="whisper", model=res["model"], language=res["language"],
                   duration=duration, extracted_at=meta["extracted_at"], out_dir=str(d), error=None)
        return {"key": key, "status": "done", "method": "whisper", "seconds": round(time.time() - t0, 1), "out_dir": str(d)}
    except Exception as e:
        return _fail(lib, key, classify(e), t0, base)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _process_url(url, cfg, lib, force, log, t0):
    platform = detect_platform(url)
    qid = quick_id(url)
    key = make_key(platform, qid) if qid else make_key(platform, "pending_" + safe_name(url)[-30:])
    try:
        info = _retry(lambda: fetch_info(url, cfg), cfg, log, key)
    except ExtractError as err:
        if qid:
            lib.upsert(key, platform=platform, video_id=qid, source_url=url, attempts=1)
            return _fail(lib, key, err, t0)
        return {"key": key, "status": "failed", "error": err.human(), "reason": err.reason, "seconds": round(time.time() - t0, 1)}

    m = metadata(info)
    vid = m["video_id"] or qid
    key = make_key(platform, vid)
    lib.remember_input(url, key)
    rec = lib.get(key)
    if rec and rec["status"] == "done" and not force:
        return {"key": key, "status": "cached", "method": rec["method"], "seconds": 0, "out_dir": rec["out_dir"]}

    base = {"platform": platform, "video_id": vid, "source_url": m["webpage_url"] or url, "title": m["title"],
            "creator": m["creator"], "duration": m["duration"]}
    lib.upsert(key, status="running", error=None, **base)
    lib.bump_attempts(key)
    meta = dict(base, upload_date=m["upload_date"], extractor=m["extractor"], platform_language=m["language"])
    tmp = TEMP_DIR / safe_name(key)
    try:
        native = None
        if cfg.get("prefer_native_subtitles", True):
            try:
                native = _retry(lambda: native_transcript(info, cfg), cfg, log, key)
            except ExtractError as err:
                log(f"   {key}: không đọc được phụ đề gốc ({err.human()}), chuyển sang Whisper")
        if native:
            method, lang, segs = native
            segs = clean.prepare(segs, from_vtt=True)
            meta.update(language=lang.replace("-orig", ""), subtitle_track=lang, method=method, model=None, engine=None)
        else:
            log(f"   {key}: không có phụ đề gốc dùng được, tải audio")
            src = _retry(lambda: download_audio(url, key, cfg), cfg, log, key)
            wav = normalize(src, src.with_name("audio16k.wav"))
            res, segs = _whisper_segments(wav, cfg, log, key)
            method = "whisper"
            meta.update(language=res["language"], language_prob=res["language_prob"], method=method,
                        model=res["model"], engine=res["engine"], whisper_seconds=res["seconds"])
            if cfg.get("keep_audio"):
                keep = storage.out_dir(platform, vid) / ("audio" + src.suffix)
                shutil.copy2(src, keep)
                meta["audio_file"] = keep.name
        meta.update(extracted_at=now(), status="done", error=None, stats=clean.counts(segs))
        d = storage.write(platform, vid, meta, segs)
        lib.upsert(key, status="done", method=meta["method"], model=meta.get("model"), language=meta["language"],
                   extracted_at=meta["extracted_at"], out_dir=str(d), error=None)
        return {"key": key, "status": "done", "method": meta["method"], "seconds": round(time.time() - t0, 1), "out_dir": str(d)}
    except Exception as e:
        err = classify(e)
        storage.write_meta(platform, vid, dict(meta, status="failed", error=err.human(), extracted_at=now()))
        return _fail(lib, key, err, t0)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
