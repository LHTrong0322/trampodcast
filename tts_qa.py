"""Kiểm tra giọng đọc trước khi dựng/gửi: nghe lại bằng máy (Whisper) rồi so với kịch bản.

Bắt 3 lỗi: đọc LẶP (một cụm từ bị đọc nhiều lần hơn kịch bản), đọc THIẾU (bỏ câu),
đọc THỪA (đọc cả lời dặn hoặc chữ lạ). Trọng chốt 21/11: không được gửi video bị lặp nữa.

Dùng trong code:   ok, reason = tts_qa.check("00.wav", "kịch bản đoạn này")
Dùng tay:          python tts_qa.py video.mp4 scripts/zeroxkyle-approved.json
"""
from __future__ import annotations

import difflib
import json
import re
import sys
from collections import Counter

_MODEL = None
_LAST_TEXT: dict[str, str] = {}   # file vừa nghe lại -> kịch bản của nó, để double_cut biết câu gốc (18/12)


def fold(w: str) -> str:
    """Bỏ dấu thanh và dấu chữ: "bà" và "Ba" thành cùng "ba". Whisper hay nghe "bà Ba" thành "bà bà" (log 17/12, 18/12)."""
    import unicodedata
    w = unicodedata.normalize("NFD", w.replace("đ", "d").replace("Đ", "D"))
    return "".join(c for c in w if unicodedata.category(c) != "Mn").lower()


def _model():
    global _MODEL
    if _MODEL is None:
        from faster_whisper import WhisperModel
        _MODEL = WhisperModel("small", device="cpu", compute_type="int8")
    return _MODEL


def words(t: str) -> list[str]:
    import vi_num   # bản nghe lại hay ghi số bằng chữ số: đổi sang chữ để so với lời đọc (23/11)
    t = vi_num.say_numbers(vi_num.say_dates(t).replace('%', ' phần trăm')).lower()   # 02/01/2027: ngày tháng, VN đọc như giọng đọc
    t = re.sub(r"\[[^\]]*\]", " ", t)
    # "một nghìn lẻ sáu mươi" (lời đọc) và "một nghìn không trăm sáu mươi" (Whisper) là cùng một số
    t = re.sub(r"\b(nghìn|ngàn) lẻ (\w+ mươi)", r"\1 không trăm \2", t)
    return re.findall(r"[0-9a-zà-ỹđ]+", t)


def transcribe(path: str) -> list[tuple[float, float, str]]:
    import subprocess
    import numpy as np
    # tự giải mã bằng ffmpeg (thư viện av trên máy GitHub hay lệch phiên bản)
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    audio = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    segs, _ = _model().transcribe(audio, language="vi", vad_filter=True, beam_size=1)
    return [(s.start, s.end, s.text.strip()) for s in segs]


def repeats(heard: list[str], script: list[str], n: int = 4) -> list[str]:
    """Cụm n từ xuất hiện trong bản nghe nhiều hơn trong kịch bản (dấu hiệu đọc lặp)."""
    def grams(w):
        return Counter(" ".join(w[i:i + n]) for i in range(len(w) - n + 1))
    h, s = grams(heard), grams(script)
    # log 23/11 (video 100y, phần chu kỳ 4 năm): Whisper ghi "chu kỳ" thành "chuukki", "một nghìn lẻ" thành "một nghìn không trăm",
    # nên cụm lặp HỢP LỆ trong kịch bản bị tính là đọc lặp, 4/4 lần. Chỉ tính cụm mà mọi chữ đều có trong kịch bản;
    # đọc lặp thật vẫn bị bắt qua các cụm viết đúng và qua kiểm tra độ dài (đọc thừa).
    vocab = set(script)
    return [g for g, c in h.items() if c > s.get(g, 0) and c >= 2 and all(w in vocab for w in g.split())]


def stutters(heard: list[str], script: list[str]) -> list[str]:
    """Bắt lỗi đọc vấp / lặp liền kề 1 đến 3 từ (vd 'áp lực áp lực') mà kịch bản không có."""
    out = []
    script_dbl = {k: {" ".join(script[j:j + k]) for j in range(len(script) - 2 * k + 1)
                      if script[j:j + k] == script[j + k:j + 2 * k]} for k in (1, 2, 3)}
    for k in (1, 2, 3):
        if len(heard) < 2 * k:
            continue
        script_adj = {" ".join(script[j:j + 2 * k]) for j in range(max(0, len(script) - 2 * k + 1))}
        for i in range(len(heard) - 2 * k + 1):
            a = heard[i:i + k]
            if a == heard[i + k:i + 2 * k]:
                phrase = " ".join(a)
                if f"{phrase} {phrase}" in script_adj or phrase in out:
                    continue
                # 12/12: kịch bản "Ting ting", Whisper ghi "tinh tinh": từ láy có sẵn trong kịch bản, không phải đọc vấp
                if any(difflib.SequenceMatcher(None, phrase, sp).ratio() >= 0.75 for sp in script_dbl[k]):
                    continue
                # 18/12 (bà Ba, 4 lượt gọi bị bỏ oan): kịch bản "bà Ba", Whisper ghi "bà bà". Hai chữ chỉ khác dấu thanh
                # liền nhau trong kịch bản thì không phải đọc vấp.
                pair = " ".join(fold(w) for w in a + a)
                if any(" ".join(fold(w) for w in script[j:j + 2 * k]) == pair for j in range(max(0, len(script) - 2 * k + 1))):
                    continue
                out.append(phrase)
    return out


def leading_glitch(path: str) -> str | None:
    """Bắt lỗi 09/12: tiếng 'ực' hoặc chữ thừa ngắn (<= 0.8s) ở đầu clip rồi im bặt (>= 0.3s số 0) trước khi vào câu thật."""
    import numpy as np
    a = _pcm16k(path)
    step = 800  # 50ms ở 16kHz
    rms = [float(np.sqrt((a[i:i + step] ** 2).mean())) for i in range(0, min(len(a), 16000 * 3) - step, step)]
    i = 0
    while i < len(rms):
        if rms[i] < 0.0005:
            j = i
            while j < len(rms) and rms[j] < 0.0005:
                j += 1
            if (j - i) * 0.05 >= 0.30 and i > 0 and j < len(rms):
                k = i - 1
                while k >= 0 and rms[k] >= 0.008:
                    k -= 1
                burst_dur = (i - 1 - k) * 0.05
                peak = max(rms[k + 1:i]) if k + 1 < i else 0.0
                if 0 < burst_dur <= 0.85 and peak >= 0.02 and max(rms[j:]) >= 0.03:
                    return f"tiếng vấp/ực đầu câu ở {i * 0.05:.2f}s"
            i = j
        else:
            i += 1
    return None


SHORT_WORDS = 5   # câu từ 5 chữ trở xuống: so theo mặt chữ, không đếm số từ


def judge(heard_t: str, text: str) -> tuple[bool, str]:
    """So bản nghe lại (chữ) với kịch bản. Tách riêng khỏi check() để test được không cần file âm thanh."""
    heard, script = words(heard_t), words(text)
    if not script:
        return True, "trống"
    stut = stutters(heard, script)
    rep = repeats(heard, script)
    if stut:
        return False, f"đọc vấp lặp chữ: {', '.join(stut[:3])}"
    if len(rep) >= 2:
        return False, f"đọc lặp: {', '.join(rep[:3])}"
    if len(script) <= SHORT_WORDS:
        # log 10/12 (Buffett "Warren gật đầu."): Whisper tách tên tiếng Anh thành nhiều chữ ("oa ren"), câu 3 chữ
        # thành 4 chữ là "đọc thừa 133%", đọc lại 4 lần đốt key vẫn lỗi. Câu ngắn so theo mặt chữ liền nhau.
        h, s = "".join(heard), "".join(script)
        sim_c = difflib.SequenceMatcher(None, h, s, autojunk=False).ratio()
        ratio_c = len(h) / len(s)
        if ratio_c > 1.6:
            return False, f"đọc thừa {ratio_c:.0%} so với kịch bản (câu ngắn)"
        if ratio_c < 0.6:
            return False, f"đọc thiếu, chỉ {ratio_c:.0%} kịch bản (câu ngắn)"
        if sim_c < 0.6:
            return False, f"khác kịch bản nhiều (giống {sim_c:.0%}, câu ngắn)"
        return True, f"ổn (câu ngắn, giống {sim_c:.0%})"
    ratio = len(heard) / len(script)
    sim = difflib.SequenceMatcher(None, heard, script, autojunk=False).ratio()
    if ratio > 1.25:
        return False, f"đọc thừa {ratio:.0%} so với kịch bản"
    if ratio < 0.75:
        return False, f"đọc thiếu, chỉ {ratio:.0%} kịch bản"
    if sim < 0.55:
        return False, f"khác kịch bản nhiều (giống {sim:.0%})"
    return True, f"ổn (giống {sim:.0%}, độ dài {ratio:.0%})"


def check(path: str, text: str) -> tuple[bool, str]:
    _LAST_TEXT[str(path)] = text
    glitch = leading_glitch(path)
    if glitch:
        return False, glitch
    heard_t = " ".join(t for _, _, t in transcribe(path))
    ok, why = judge(heard_t, text)
    if ok:   # Trọng 19/12 ("sao tự nhiên đọc tiếng anh? ... phân biệt được đâu là prompt đâu là nội dung")
        bad = prompt_leak(heard_t, text)
        if not bad:
            try:
                bad = foreign_speech(_pcm16k(path), text)
            except Exception as ex:
                print(f"   ! không soát được tiếng nước ngoài ({str(ex)[:80]})", flush=True)
        if bad:
            return False, bad
    return ok, why


# Chữ của lời dặn giọng (voice_ludo2.STYLE) mà kịch bản tiếng Việt không bao giờ có. Nghe thấy là Gemini đọc cả lời dặn.
PROMPT_WORDS = {"profile", "transcript", "director", "directors", "accent", "northern", "southern", "vietnamese",
                "crisp", "polish", "polished", "speaker", "narrator", "tone", "pacing", "delivery", "notes", "style",
                "audio", "voice", "absolutely", "standard", "hanoi", "scene"}


def prompt_leak(heard_t: str, text: str) -> str | None:
    """Bản nghe có chữ của lời dặn giọng (tiếng Anh) mà kịch bản không có: Gemini đọc nhầm lời dặn thành nội dung."""
    script = {fold(w) for w in words(text)}
    leak = [w for w in words(heard_t) if fold(w) in PROMPT_WORDS and fold(w) not in script]
    if len(leak) >= 2:
        return f"đọc cả lời dặn giọng ({' '.join(leak[:6])})"
    return None


def foreign_speech(audio, text: str, win: float = 3.0, hop: float = 1.5, min_prob: float = 0.6) -> str | None:
    """Trọng 19/12 (bà Ba Bản 7, câu "3 đòn bẩy" tự nhiên đọc tiếng Anh): nghe từng khúc 3 giây, khúc nào máy nhận là
    tiếng nước ngoài VÀ chữ nghe được không có trong kịch bản thì là đọc lạc (tiếng Anh, lời dặn). Tên riêng tiếng Anh
    có trong kịch bản (Smart Penguin Insights, Bitcoin) khớp chữ kịch bản nên không bị loại."""
    import numpy as np
    script = {fold(w) for w in words(text)}
    sr, n = 16000, len(audio)
    step, size = int(hop * sr), int(win * sr)
    starts = list(range(0, max(1, n - size + 1), step))
    if n > size and starts[-1] + size < n:
        starts.append(n - size)
    m = _model()
    for st in starts:
        chunk = audio[st:st + size]
        if len(chunk) < sr or float(np.sqrt(np.mean(chunk ** 2))) < 0.01:
            continue
        _, info = m.transcribe(chunk, language=None, beam_size=1, without_timestamps=True)
        lang, prob = info.language, float(info.language_probability or 0)
        if lang == "vi" or prob < min_prob:
            continue
        segs, _ = m.transcribe(chunk, language="vi", beam_size=1, without_timestamps=True)
        toks = words(" ".join(s.text for s in segs))
        segs_l, _ = m.transcribe(chunk, language=lang, beam_size=1, without_timestamps=True)
        said = " ".join(s.text.strip() for s in segs_l)[:80]
        hit = sum(1 for t in toks if fold(t) in script)
        if len(toks) >= 2 and hit / len(toks) < 0.5:
            return f"đọc tiếng nước ngoài ({lang} {prob:.0%}) ở giây {st / sr:.1f}: \"{said}\""
    return None


def first_read_end(heard: list[str], script: list[str]) -> int | None:
    """Số chữ nghe được tính tới hết LẦN ĐỌC ĐẦU của kịch bản, hoặc None nếu lần đọc đầu chưa đủ.
    Gemini 18/12 không chịu dừng: đọc xong câu rồi đọc lại 2, 3 lần hoặc nói lan man thêm cả phút. Phần đầu vẫn đúng,
    nên tìm chỗ phần đầu khớp kịch bản nhất rồi cắt, khỏi tốn lượt gọi mới."""
    if len(script) < 2 or len(heard) <= len(script):
        return None
    fs = [fold(w) for w in script]
    fh = [fold(w) for w in heard]
    best, best_e = 0.0, None
    lo = max(1, int(len(script) * 0.7))
    hi = min(len(heard), int(len(script) * 1.3) + 2)
    for e in range(lo, hi + 1):
        r = difflib.SequenceMatcher(None, fh[:e], fs, autojunk=False).ratio()
        if r > best + 1e-9:
            best, best_e = r, e
    if best_e is None or best < 0.8 or best_e >= len(heard):
        return None
    if fh[best_e - 1] != fs[-1] and fs[-1] not in fh[max(0, best_e - 3):best_e]:
        return None   # chữ cuối kịch bản phải nằm ở cuối phần giữ lại: không cắt cụt giữa câu
    return best_e


def best_window(heard: list[str], script: list[str]) -> tuple[int, int] | None:
    """Đoạn liền trong bản nghe khớp kịch bản nhất (chỉ số chữ đầu, chữ cuối + 1), hoặc None nếu không đoạn nào đủ giống.
    Gemini 18/12 có lúc nói lan man TRƯỚC rồi mới đọc ("Chà mẹ ơi, mọi người thấy thế nào..."), nên không thể chỉ cắt đuôi."""
    L = len(script)
    if L < 2 or not heard:
        return None
    fs = [fold(w) for w in script]
    fh = [fold(w) for w in heard]
    starts = {0} | {i for i, w in enumerate(fh) if w in fs[:3]}
    best, best_se = 0.0, None
    for a in sorted(starts):
        for b in range(a + max(1, int(L * 0.7)), min(len(fh), a + int(L * 1.3) + 2) + 1):
            r = difflib.SequenceMatcher(None, fh[a:b], fs, autojunk=False).ratio()
            if r > best + 1e-9:
                best, best_se = r, (a, b)
    if best_se is None or best < 0.8:
        return None
    a, b = best_se
    if fs[-1] not in fh[max(a, b - 3):b]:
        return None   # chữ cuối kịch bản phải có ở cuối đoạn giữ lại
    return best_se


def heard_tokens(pcm16k) -> list[tuple[str, float, float]]:
    """Từng chữ nghe được kèm giây bắt đầu, giây kết thúc (đã chuẩn hoá như words())."""
    segs, _ = _model().transcribe(pcm16k, language="vi", vad_filter=True, beam_size=1, word_timestamps=True)
    out = []
    for s in segs:
        for w in (s.words or []):
            for t in words(w.word):
                out.append((t, float(w.start), float(w.end)))
    return out


def script_span(pcm16k, text: str) -> tuple[float, float] | None:
    """Giây bắt đầu và kết thúc của đúng 1 lần đọc kịch bản trong file (bỏ lan man trước và sau). None nếu không thấy
    hoặc file đã gọn sẵn."""
    toks = heard_tokens(pcm16k)
    win = best_window([t for t, _, _ in toks], words(text))
    if win is None:
        return None
    a, b = win
    if a == 0 and b == len(toks):
        return None
    dur = len(pcm16k) / 16000
    start = 0.0 if a == 0 else max(toks[a - 1][2], toks[a][1] - 0.15)
    end = dur if b == len(toks) else min(toks[b - 1][2] + 0.35, max(toks[b - 1][2] + 0.05, toks[b][1] - 0.05))
    return round(start, 2), round(min(end, dur), 2)


def first_read_cut(path: str, text: str) -> float | None:
    """Giây nên cắt để giữ đúng lần đọc đầu (nghe từng chữ có mốc giờ). Không thấy thì None."""
    import numpy as np
    script = words(text)
    a = _pcm16k(path)
    segs, _ = _model().transcribe(a, language="vi", vad_filter=True, beam_size=1, word_timestamps=True)
    toks = []   # (chữ đã chuẩn hoá, giây kết thúc, giây bắt đầu)
    for s in segs:
        for w in (s.words or []):
            for t in words(w.word):
                toks.append((t, float(w.end), float(w.start)))
    e = first_read_end([t for t, _, _ in toks], script)
    if e is None:
        return None
    end = toks[e - 1][1]
    nxt = toks[e][2] if e < len(toks) else end + 1.0
    cut = min(end + 0.35, max(end + 0.05, nxt - 0.05))
    return round(cut, 2) if cut < len(a) / 16000 - 0.3 else None


def double_cut(path: str, text: str | None = None) -> float | None:
    """Gemini đôi khi đọc CẢ đoạn 2 lần liền (đo 23/11: hook 8s thành 16s, nửa sau giống hệt nửa đầu).
    Tìm chỗ bản nghe bắt đầu lại từ đầu, trả về giây nên cắt (giữa 2 lần đọc). Không thấy thì None.
    18/12: Gemini đọc 3 lần trở lên hoặc nói lan man sau câu. Nếu có kịch bản (từ lần check gần nhất của file này)
    thì cắt theo chữ: giữ đúng lần đọc đầu."""
    text = text or _LAST_TEXT.get(str(path))
    if text:
        try:
            cut = first_read_cut(path, text)
            if cut:
                return cut
        except Exception as ex:
            print(f"   ! cắt theo chữ không được ({str(ex)[:80]}), thử cách cũ", flush=True)
    segs = transcribe(path)
    if len(segs) < 2:
        return None
    head = words(segs[0][2])[:5]
    if len(head) < 3:
        return None
    for k in range(1, len(segs)):
        if segs[k][0] > 1.5 and words(segs[k][2])[:len(head)] == head:
            return round((segs[k - 1][1] + segs[k][0]) / 2, 2)
    return None


def _pcm16k(path: str):
    import subprocess
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768


def doubled(path: str, text: str, audio=None) -> float | None:
    """Trọng 05/12 (short index fund: "không đặt cược vào riêng ai" đọc 2 lần mà vẫn lọt): nghe cả đoạn 1 lượt thì Whisper
    hay nuốt mất lần đọc thứ 2, check() và double_cut() đều không thấy. Cách chắc hơn: tìm các chỗ ngắt hơi quanh giữa đoạn,
    nghe RIÊNG từng nửa; nếu nửa nào cũng giống gần đủ cả câu thì là đọc 2 lần, trả giây nên cắt. Không thấy thì None."""
    import numpy as np
    script = words(text)
    if len(script) < 6:
        return None
    a = _pcm16k(path) if audio is None else audio
    sr, n = 16000, 160
    rms = np.array([np.sqrt((a[i:i + n] ** 2).mean()) for i in range(0, len(a) - n, n)])
    if len(rms) < 200:
        return None
    quiet = rms < max(1e-4, np.percentile(rms, 95) * 0.08)
    gaps, k = [], 0
    while k < len(quiet):   # khoảng lặng từ 0,15 giây trong 30% đến 70% đoạn
        if quiet[k]:
            j = k
            while j < len(quiet) and quiet[j]:
                j += 1
            mid = (k + j) / 2
            if j - k >= 15 and 0.3 * len(rms) <= mid <= 0.7 * len(rms):
                gaps.append(mid)
            k = j
        else:
            k += 1

    if len(rms) > 40:   # 10/12 (Buffett câu 18 "Cố gồng..." đọc 2 lần vẫn lọt): khoảng lặng giữa 2 lần đọc không đủ "lặng"
        lo, hi = int(0.3 * len(rms)), int(0.7 * len(rms))   # (nhạc nền, hơi thở) thì vẫn thử chỗ nhỏ tiếng nhất ở giữa đoạn
        sm = np.convolve(rms, np.ones(15) / 15, mode="same")
        quietest = float(lo + int(np.argmin(sm[lo:hi])))
        if all(abs(quietest - g) > 15 for g in gaps):
            gaps.append(quietest)

    def sim(seg):
        r, _ = _model().transcribe(seg, language="vi", beam_size=1)
        heard = words(" ".join(s.text for s in r))
        return difflib.SequenceMatcher(None, heard, script, autojunk=False).ratio()
    for g in sorted(gaps, key=lambda x: abs(x - len(rms) / 2))[:3]:
        cut = int(g * n)
        if sim(a[:cut]) >= 0.65 and sim(a[cut:]) >= 0.65:   # 10/12: Whisper nghe "cố gồng" thành "cũng gòng", 0.7 hụt
            return round(cut / sr, 2)
    return None


def check_video(path: str, script_json: str | None = None) -> list[str]:
    """Nghe cả video, liệt kê chỗ lặp kèm thời điểm."""
    segs = transcribe(path)
    script = []
    if script_json:
        d = json.load(open(script_json))
        parts = [d.get("hook", ""), d.get("intro", "")] + [s.get("narration", "") if isinstance(s, dict) else s
                                                          for s in d.get("sections", [])] + [d.get("outro", "")]
        script = words(" ".join(p for p in parts if isinstance(p, str)))
    allw, owner = [], []
    for i, (_, _, t) in enumerate(segs):
        w = words(t)
        allw += w
        owner += [i] * len(w)
    probs = []
    for g in repeats(allw, script, 5):
        gw = g.split()
        hits = [owner[k] for k in range(len(allw) - 4) if allw[k:k + 5] == gw]
        probs.append(f"'{g}' ở " + ", ".join(f"{segs[h][0]:.0f}s" for h in dict.fromkeys(hits)))
    for s, e, t in segs:
        print(f"{s:6.1f}-{e:6.1f} {t}")
    return probs


def find_leading_glitches(path: str) -> list[tuple[float, float]]:
    """Tìm các đoạn lỗi đầu câu (khoảng lặng >= 0.45s -> tiếng vấp/ực ngắn <= 0.85s -> im bặt số 0 >= 0.30s)."""
    import numpy as np
    a = _pcm16k(path)
    step = 800  # 50ms ở 16kHz
    rms = [float(np.sqrt((a[i:i + step] ** 2).mean())) for i in range(0, len(a) - step, step)]
    cuts = []
    i = 0
    while i < len(rms):
        if rms[i] < 0.0005:
            j = i
            while j < len(rms) and rms[j] < 0.0005:
                j += 1
            if (j - i) * 0.05 >= 0.30 and i > 0 and j < len(rms):
                k = i - 1
                while k >= 0 and rms[k] >= 0.008:
                    k -= 1
                burst_dur = (i - 1 - k) * 0.05
                peak = max(rms[k + 1:i]) if k + 1 < i else 0.0
                # Kiểm tra trước burst có khoảng lặng >= 0.45s (tức burst bị cô lập, không phải từ cuối câu)
                q = k
                while q >= 0 and rms[q] < 0.018:
                    q -= 1
                pre_quiet = (k - q) * 0.05
                if 0 < burst_dur <= 0.85 and peak >= 0.02 and pre_quiet >= 0.45 and max(rms[j:min(len(rms), j + 20)]) >= 0.03:
                    cuts.append((round(max(0.0, (k + 1) * 0.05 - 0.10), 2), round(j * 0.05 - 0.05, 2)))
            i = j
        else:
            i += 1
    return cuts


def clean_video_glitches(video_path: str) -> list[tuple[float, float]]:
    """Tự động cắt các đoạn vấp/ực đầu câu khỏi file .mp4 hoàn chỉnh bằng ffmpeg trước khi gửi Telegram."""
    import subprocess
    from pathlib import Path
    cuts = find_leading_glitches(video_path)
    if not cuts:
        return []
    src = Path(video_path)
    tmp_dir = src.parent / f"_clean_{src.stem}"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    segs = []
    cur = 0.0
    for a, b in cuts:
        if a > cur + 0.1:
            segs.append((cur, a))
        cur = b
    segs.append((cur, None))
    lst = []
    for idx, (s, e) in enumerate(segs):
        p = tmp_dir / f"seg{idx}.mp4"
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-ss", str(s)]
        if e is not None:
            cmd += ["-to", str(e)]
        cmd += ["-i", str(src), "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-c:a", "aac", "-b:a", "192k", str(p)]
        subprocess.run(cmd, check=True)
        lst.append(f"file '{p.resolve()}'")
    cf = tmp_dir / "concat.txt"
    cf.write_text("\n".join(lst) + "\n", encoding="utf-8")
    out_tmp = tmp_dir / "cleaned.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(cf), "-c", "copy", str(out_tmp)], check=True)
    out_tmp.replace(src)
    for f in tmp_dir.iterdir():
        f.unlink(missing_ok=True)
    tmp_dir.rmdir()
    return cuts


if __name__ == "__main__":
    probs = check_video(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
    print("\nCHỖ LẶP:" if probs else "\nKhông thấy chỗ lặp.")
    for p in probs:
        print(" -", p)
