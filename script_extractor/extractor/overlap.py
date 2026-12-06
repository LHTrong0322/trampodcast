"""Đo độ trùng chữ giữa kịch bản mới và transcript gốc: chặn việc chép nguyên văn khi "clone" kịch bản.

Cách đo: tách cả hai bên thành chuỗi chữ thường, tìm các cụm từ 6 chữ liên tiếp trùng y nguyên.
Tỷ lệ trùng = số chữ của kịch bản mới nằm trong cụm trùng / tổng số chữ kịch bản mới.
"""
import re
from pathlib import Path

N = 6
LIMIT = 0.10  # trên 10% chữ trùng nguyên cụm 6 chữ: coi là chép, phải viết lại


def _words(text):
    text = re.sub(r"<[^>]+>|\*\*|\[\d+\]", " ", text)
    return re.findall(r"[0-9A-Za-zÀ-ỹđĐ%$]+", text.lower())


def draft_speech(md_text):
    """Lấy riêng phần lời đọc trong nháp (dòng 'Lời đọc:'), không tính chữ trên hình, tiêu đề."""
    lines = [l.split(":", 1)[1] for l in md_text.splitlines() if l.strip().lower().startswith("lời đọc:")]
    return "\n".join(lines) if lines else md_text


def compare(source_text, draft_text, n=N):
    src, new = _words(source_text), _words(draft_text)
    grams = {tuple(src[i:i + n]) for i in range(len(src) - n + 1)}
    hit = [False] * len(new)
    for i in range(len(new) - n + 1):
        if tuple(new[i:i + n]) in grams:
            for k in range(i, i + n):
                hit[k] = True
    passages, cur = [], []
    for w, h in zip(new, hit):
        if h:
            cur.append(w)
        elif cur:
            passages.append(" ".join(cur))
            cur = []
    if cur:
        passages.append(" ".join(cur))
    ratio = sum(hit) / max(1, len(new))
    return {"ratio": ratio, "words": len(new), "copied_words": sum(hit),
            "passages": sorted(passages, key=len, reverse=True), "ok": ratio <= LIMIT}


def check(source_dirs, draft_path):
    draft = draft_speech(Path(draft_path).read_text(encoding="utf-8"))
    source = "\n".join(Path(d, "raw.txt").read_text(encoding="utf-8") for d in source_dirs)
    return compare(source, draft)
