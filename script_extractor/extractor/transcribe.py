"""Level 3: Whisper chạy local. Model tải một lần, giữ trong RAM để dùng lại cho cả batch."""
import re
import threading
import time

_LOCK = threading.Lock()
_FASTER = {}

# Câu Whisper hay "bịa" ra khi gặp đoạn im lặng hoặc chỉ có nhạc.
HALLUCINATIONS = [
    r"subscribe cho kênh", r"ghiền mì gõ", r"đăng ký kênh", r"cảm ơn các bạn đã theo dõi",
    r"hẹn gặp lại các bạn trong những video tiếp theo", r"la la school",
    r"thanks for watching", r"please subscribe", r"subtitles by", r"amara\.org",
    r"字幕", r"ご視聴ありがとうございました",
]
_HALLU = re.compile("|".join(HALLUCINATIONS), re.I)


def _flag(seg, cfg):
    lp = seg.get("avg_logprob")
    ns = seg.get("no_speech_prob")
    cr = seg.get("compression_ratio")
    unclear = False
    if lp is not None and lp < cfg["unclear_logprob"]:
        unclear = True
    if ns is not None and lp is not None and ns > cfg["unclear_no_speech"] and lp < -0.5:
        unclear = True
    if cr is not None and cr > 2.4:
        unclear = True
    seg["unclear"] = unclear
    seg["suspect"] = bool(_HALLU.search(seg["text"])) and ((ns or 0) > 0.2 or (lp or 0) < -0.6)
    return seg


def load_wav(path):
    """Đọc WAV 16 kHz mono (đã chuẩn hoá ở audio.normalize) thành mảng float32, không cần ffmpeg hệ thống."""
    import wave
    import numpy as np
    with wave.open(str(path), "rb") as w:
        if w.getframerate() != 16000 or w.getnchannels() != 1 or w.getsampwidth() != 2:
            raise ValueError("WAV phải là 16 kHz mono 16-bit, hãy chạy audio.normalize trước")
        data = w.readframes(w.getnframes())
    return np.frombuffer(data, np.int16).astype(np.float32) / 32768.0


def _mlx(path, cfg):
    import mlx_whisper
    res = mlx_whisper.transcribe(
        load_wav(path),
        path_or_hf_repo=cfg["mlx_model"],
        language=cfg.get("language"),
        condition_on_previous_text=False,
        verbose=None,
    )
    segs = [
        {"start": s["start"], "end": s["end"], "text": s["text"].strip(), "avg_logprob": s.get("avg_logprob"),
         "no_speech_prob": s.get("no_speech_prob"), "compression_ratio": s.get("compression_ratio")}
        for s in res.get("segments", []) if s.get("text", "").strip()
    ]
    return res.get("language"), None, segs, cfg["mlx_model"]


def _faster(path, cfg):
    from faster_whisper import WhisperModel
    name = cfg["faster_model"]
    if name not in _FASTER:
        _FASTER[name] = WhisperModel(name, device="cpu", compute_type="int8")
    gen, info = _FASTER[name].transcribe(
        load_wav(path), language=cfg.get("language"), vad_filter=True, condition_on_previous_text=False, beam_size=5,
    )
    segs = [
        {"start": s.start, "end": s.end, "text": s.text.strip(), "avg_logprob": s.avg_logprob,
         "no_speech_prob": s.no_speech_prob, "compression_ratio": s.compression_ratio}
        for s in gen if s.text.strip()
    ]
    return info.language, info.language_probability, segs, f"faster-whisper/{name}"


ENGINES = {"mlx": _mlx, "faster": _faster}


def transcribe(path, cfg, engine=None):
    """Trả về dict: language, language_prob, segments, model, engine, seconds."""
    engine = engine or cfg.get("engine", "mlx")
    fn = ENGINES[engine]
    with _LOCK:  # 1 lần chạy Whisper mỗi lúc: RAM 16 GB an toàn, GPU không tranh nhau
        t0 = time.time()
        try:
            lang, prob, segs, model = fn(path, cfg)
        except ImportError:
            if engine == "mlx":  # máy không có MLX thì lùi về faster-whisper
                return transcribe(path, cfg, engine="faster")
            raise
        took = time.time() - t0
    segs = [_flag(s, cfg) for s in segs]
    return {"language": lang, "language_prob": prob, "segments": segs, "model": model, "engine": engine,
            "seconds": round(took, 1)}
