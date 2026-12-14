"""Nghe lại giọng đọc full video lượt 9 bằng Whisper, ghi mốc giây từng chữ ra JSON.
Dùng để viết bảng phân cảnh tay cho bản dựng full theo cách bản thử 1 (Trọng 15/12).
Chạy: python hybrid-test/align_words.py work/voice.wav out/nvda-words.json
"""
import json
import sys
import wave
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import word_align  # noqa: E402

src, dst = sys.argv[1], sys.argv[2]
with wave.open(src) as w:
    pcm, sr = w.readframes(w.getnframes()), w.getframerate()
heard = word_align.heard_words(pcm, sr)
Path(dst).write_text(json.dumps([[round(a, 2), round(b, 2), t] for a, b, t in heard], ensure_ascii=False), encoding="utf-8")
print(f"Xong: {len(heard)} chữ, chữ cuối ở giây {heard[-1][1] if heard else 0}")
