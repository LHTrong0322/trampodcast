"""So sánh engine Whisper trên chính máy này. Kết quả ghi vào logs/benchmark.md."""
import resource
import time
from pathlib import Path

from .audio import normalize, probe_duration
from .config import LOG_DIR, TEMP_DIR, load_settings
from .transcribe import ENGINES

CANDIDATES = [
    ("mlx", {"mlx_model": "mlx-community/whisper-large-v3-turbo"}),
    ("mlx", {"mlx_model": "mlx-community/whisper-small-mlx"}),
    ("faster", {"faster_model": "small"}),
    ("faster", {"faster_model": "large-v3-turbo"}),
]


def _wer(ref, hyp):
    import re
    r = re.findall(r"\w+", ref.lower())
    h = re.findall(r"\w+", hyp.lower())
    d = list(range(len(h) + 1))
    for i, rw in enumerate(r, 1):
        prev, d[0] = d[0], i
        for j, hw in enumerate(h, 1):
            cur = min(d[j] + 1, d[j - 1] + 1, prev + (rw != hw))
            prev, d[j] = d[j], cur
    return d[len(h)] / max(1, len(r))


def main(sample, ref_path=None):
    sample = Path(sample).expanduser()
    ref = Path(ref_path).read_text(encoding="utf-8") if ref_path else None
    if not sample.exists():
        print("Cần file mẫu: ./se bench <file audio/video> [file lời đúng .txt]")
        return 1
    TEMP_DIR.mkdir(exist_ok=True)
    wav = normalize(sample, TEMP_DIR / "bench16k.wav")
    dur = probe_duration(wav)
    rows = []
    for engine, over in CANDIDATES:
        cfg = load_settings(over)
        name = over.get("mlx_model") or over.get("faster_model")
        try:
            ENGINES[engine](wav, cfg)  # lần 1: tải + nạp model
            t0 = time.time()
            lang, _, segs, model = ENGINES[engine](wav, cfg)  # lần 2: đo tốc độ khi model đã nằm trong RAM
            took = time.time() - t0
            text = " ".join(s["text"] for s in segs)
            rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9
            wer = f"{_wer(ref, text):.1%}" if ref else "-"
            rows.append(f"| {engine} | {name} | {lang} | {took:.1f}s | {dur / took:.1f}x | {wer} | {rss:.1f} GB |")
            print(rows[-1], flush=True)
        except Exception as e:
            rows.append(f"| {engine} | {name} | lỗi | {e} | | | |")
            print(rows[-1], flush=True)
    out = ["# Benchmark Whisper trên máy này", "", f"Mẫu: {sample.name}, dài {dur:.0f}s", "",
           "| Engine | Model | Ngôn ngữ | Thời gian | Nhanh hơn thời gian thực | Sai số chữ (WER) | RAM đỉnh tiến trình |",
           "|---|---|---|---|---|---|---|"] + rows
    (LOG_DIR / "benchmark.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\nĐã ghi logs/benchmark.md")
    return 0
