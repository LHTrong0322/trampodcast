"""Xử lý transcript: gỡ trùng, chuẩn hoá dấu câu, đánh dấu chỗ nghe không rõ.
Chỉ chỉnh cơ học theo luật cố định. Không tóm tắt, không dịch, không thêm chữ."""
import html
import re

UNCLEAR = "[không rõ: {}]"
SUSPECT = "[nghi Whisper tự thêm, kiểm lại: {}]"

CLEAN_RULES = [
    "Bỏ timestamp",
    "Gỡ dòng phụ đề lặp (kiểu phụ đề tự động cuộn chữ)",
    "Gỡ khoảng trắng thừa, chuẩn hoá khoảng cách quanh dấu câu",
    "Viết hoa chữ đầu câu sau dấu . ! ?",
    "Ngắt đoạn khi người nói nghỉ trên 1,5 giây hoặc đoạn dài quá khoảng 90 chữ",
    "Đoạn Whisper kém tin cậy được bọc trong [không rõ: ...]",
]


def _norm_space(s):
    s = html.unescape(s).replace("​", "").replace("\xa0", " ")
    s = re.sub(r"\s+", " ", s)
    return s.strip()


def dedupe_rolling(segs):
    """Phụ đề cuộn: mỗi cue lặp lại dòng của cue trước. Giữ mỗi dòng một lần, giữ timestamp lần đầu xuất hiện."""
    out = []
    recent = []
    for seg in segs:
        lines = seg.get("lines") or [seg["text"]]
        for line in lines:
            line = _norm_space(line)
            if not line:
                continue
            if line in recent[-3:]:
                continue
            if recent and line.startswith(recent[-1]) and out:
                extra = line[len(recent[-1]):].strip()
                recent[-1] = line
                if extra:
                    out[-1]["text"] = _norm_space(out[-1]["text"] + " " + extra)
                    out[-1]["end"] = max(out[-1]["end"], seg["end"])
                continue
            recent.append(line)
            new = {k: v for k, v in seg.items() if k != "lines"}
            new["text"] = line
            out.append(new)
    return out


def dedupe_adjacent(segs):
    out = []
    for s in segs:
        t = _norm_space(s["text"])
        if not t:
            continue
        if out and t.lower() == out[-1]["text"].lower():
            out[-1]["end"] = max(out[-1]["end"], s["end"])
            continue
        s = dict(s, text=t)
        out.append(s)
    return out


def prepare(segs, from_vtt=False):
    segs = sorted(segs, key=lambda s: s["start"])
    if from_vtt:
        segs = dedupe_rolling(segs)
    return dedupe_adjacent(segs)


def fmt_time(t):
    t = max(0.0, float(t or 0))
    h, rem = divmod(int(t), 3600)
    m, s = divmod(rem, 60)
    ms = int(round((t - int(t)) * 1000))
    if ms == 1000:
        ms = 999
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def to_srt(segs):
    blocks = []
    for i, s in enumerate(segs, 1):
        text = s["text"]
        if s.get("suspect"):
            text = SUSPECT.format(text)
        elif s.get("unclear"):
            text = UNCLEAR.format(text)
        blocks.append(f"{i}\n{fmt_time(s['start'])} --> {fmt_time(s['end'])}\n{text}\n")
    return "\n".join(blocks)


def to_raw(segs):
    """Bản thô: đúng chữ nguồn trả về, mỗi đoạn một dòng, không sửa gì."""
    return "\n".join(s["text"] for s in segs) + "\n"


def _punct(text):
    text = re.sub(r"\s+([,.!?;:%…])", r"\1", text)
    text = re.sub(r"([,;:])(?=[^\s\d])", r"\1 ", text)
    text = re.sub(r"([.!?])(?=[A-Z])", r"\1 ", text)
    text = re.sub(r"([!?])\1+", r"\1", text)
    text = re.sub(r"\.{4,}", "...", text)
    text = re.sub(r",{2,}", ",", text)
    text = re.sub(r"\(\s+", "(", text)
    text = re.sub(r"\s+\)", ")", text)
    text = re.sub(r"\s{2,}", " ", text)
    return text.strip()


def _capitalize(text):
    text = re.sub(r"(^|(?<!\.\.)[.!?]\s+)([a-zà-ỹđ])", lambda m: m.group(1) + m.group(2).upper(), text)
    return text


def to_clean(segs, gap=1.5):
    paras, cur, prev_end = [], [], None
    for s in segs:
        text = s["text"]
        if s.get("suspect"):
            text = SUSPECT.format(text)
        elif s.get("unclear"):
            text = UNCLEAR.format(text)
        if prev_end is not None and s["start"] - prev_end > gap and cur:
            paras.append(" ".join(cur))
            cur = []
        cur.append(text)
        prev_end = s["end"]
        n_words = sum(len(x.split()) for x in cur)
        if (len(cur) >= 12 and re.search(r"[.!?]$", text)) or n_words >= 90:
            paras.append(" ".join(cur))
            cur = []
    if cur:
        paras.append(" ".join(cur))
    return "\n\n".join(_capitalize(_punct(p)) for p in paras if p.strip()) + "\n"


def counts(segs):
    words = sum(len(s["text"].split()) for s in segs)
    return {
        "segments": len(segs),
        "words": words,
        "unclear_segments": sum(1 for s in segs if s.get("unclear")),
        "suspect_segments": sum(1 for s in segs if s.get("suspect")),
    }
