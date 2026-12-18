"""Thử đọc 1 câu bằng giọng Gemini Ludo@kol rồi in bản nghe lại (Whisper) kèm thời điểm, để xem có đọc lặp thật không.
Dùng: python tts_probe.py  (đọc các câu trong biến PROBE_TEXTS, ngăn cách bởi dòng '||')"""
import os
from pathlib import Path

import yaml

import podcast as P
import video as V
import voice_ab as VA
import voice_ludo2 as VL
import tts_qa

cfg = yaml.safe_load(Path("sources.yaml").read_text(encoding="utf-8"))
cfg["podcast"]["tts_provider"] = "gemini"
cfg["podcast"]["voice"] = "Ludo"
cfg["podcast"]["voice_style"] = VL.STYLE["kol"]
import dialogue as D
D._cap_tts_runaway()   # giống hệt lượt dựng video: có trần độ dài mỗi lượt gọi (18/12)
gem = P.Gemini(os.getenv("INSIGHT_GEMINI_API_KEY") or os.getenv("GEMINI_API_KEY", ""))
Path("probe").mkdir(exist_ok=True)
for i, t in enumerate(x.strip() for x in os.environ["PROBE_TEXTS"].split("||") if x.strip()):
    txt = VA.speakable(t)
    pcm = V.tts_once(gem, cfg, txt)
    out = Path("probe") / f"probe{i}.wav"
    V.pcm_to_wav(pcm, out)
    print(f"===== BẢN {i}: {txt}")
    print(f"   dài {len(pcm) / (P.SAMPLE_RATE * 2):.1f}s")
    for s, e, w in tts_qa.transcribe(str(out)):
        print(f"   [{s:5.1f} - {e:5.1f}] {w}")
    ok, why = tts_qa.check(str(out), txt)
    print("   kiểm tra:", ok, why)
    if not ok and ("lặp" in why or "thừa" in why):
        # 18/12: thử đúng bước cắt mà lượt dựng dùng, in chi tiết để biết vì sao cắt được hay không
        try:
            segs, _ = tts_qa._model().transcribe(tts_qa._pcm16k(str(out)), language="vi", vad_filter=True, beam_size=1,
                                                 word_timestamps=True)
            toks = [(t2, w.start, w.end) for s2 in segs for w in (s2.words or []) for t2 in tts_qa.words(w.word)]
            print("   chữ nghe được:", " ".join(f"{t2}@{a:.1f}" for t2, a, _ in toks)[:1500])
            print("   first_read_end:", tts_qa.first_read_end([t2 for t2, _, _ in toks], tts_qa.words(txt)),
                  "/", len(toks), "chữ nghe, kịch bản", len(tts_qa.words(txt)), "chữ")
        except Exception as ex:
            print("   ! không in được chữ nghe:", ex)
        cut = tts_qa.double_cut(str(out), txt)
        print("   double_cut:", cut)
        if cut:
            cut_out = Path("probe") / f"probe{i}_cut.wav"
            V.pcm_to_wav(pcm[: int(cut * P.SAMPLE_RATE) * 2], cut_out)
            print("   sau khi cắt:", tts_qa.check(str(cut_out), txt))
