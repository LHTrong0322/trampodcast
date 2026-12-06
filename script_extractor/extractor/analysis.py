"""Content Intelligence: phân tích nội dung transcript khi Trọng yêu cầu.

Hai lớp:
1. Số liệu máy đếm được (không đoán): độ dài, tốc độ nói, câu mở đầu 15 giây, câu có số liệu cần fact-check,
   câu kêu gọi hành động, từ khoá lặp lại giữa nhiều video.
2. Phân tích sâu (hook, cấu trúc kể chuyện, nỗi đau khán giả...) do Claude làm: module soạn sẵn prompt kèm
   transcript. Chạy bằng `claude -p` (gói Pro của Trọng, không phải API trả phí) hoặc dán prompt vào chat.
"""
import json
import re
import shutil
import subprocess
from collections import Counter
from datetime import datetime

from .config import ANALYSIS_DIR

CTA_PATTERNS = [
    r"subscribe", r"đăng ký", r"theo dõi", r"follow", r"like", r"bình luận", r"comment", r"chia sẻ", r"share",
    r"link (?:ở|trong|dưới)", r"link in bio", r"bấm", r"nhấn", r"click", r"tải (?:app|ứng dụng)", r"inbox", r"nhắn tin",
]
_CTA = re.compile(r"\b(" + "|".join(CTA_PATTERNS) + r")", re.I)
_NUM = re.compile(r"\d|phần trăm|percent|tỷ|triệu|nghìn|billion|million|trillion|\$|%")

STOP = set("""và là của có không một những các được cho này đó thì mà với như để khi trong ra vào lại cũng rất
nhưng nếu đã sẽ đang bạn tôi mình chúng ta họ nó anh em ông bà người cái việc về từ theo hay hơn nhiều rồi nữa
chỉ vì nên còn làm đi đến lên xuống thế nào gì sao đây kia ở bị the a an and or of to in on for is are was were be
it this that you i we they he she with as at by from but not so if do does did have has had just like what your my
our their them me us oh yeah okay ok um uh""".split())


def _sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", text) if len(s.strip()) > 3]


def load(out_dir):
    from pathlib import Path
    d = Path(out_dir)
    meta = json.loads((d / "meta.json").read_text(encoding="utf-8"))
    segs = json.loads((d / "segments.json").read_text(encoding="utf-8"))
    clean_md = (d / "clean.md").read_text(encoding="utf-8")
    body = clean_md.split("\n---\n", 1)[-1].strip()
    return meta, segs, body


def facts(meta, segs, body):
    words = sum(len(s["text"].split()) for s in segs)
    dur = meta.get("duration") or (segs[-1]["end"] if segs else None)
    hook = " ".join(s["text"] for s in segs if s["start"] < 15).strip()
    sents = _sentences(body)
    return {
        "title": meta.get("title"),
        "creator": meta.get("creator"),
        "platform": meta.get("platform"),
        "duration_sec": dur,
        "words": words,
        "words_per_minute": round(words / (dur / 60), 1) if dur else None,
        "hook_first_15s": hook,
        "questions": [s for s in sents if s.endswith("?")][:10],
        "cta_candidates": [s for s in sents if _CTA.search(s)][:10],
        "numbers_to_factcheck": [s for s in sents if _NUM.search(s)][:25],
        "unclear_segments": sum(1 for s in segs if s.get("unclear")),
    }


def keywords(text, n=25):
    toks = [t for t in re.findall(r"[\wÀ-ỹ]+", text.lower()) if len(t) > 2 and t not in STOP and not t.isdigit()]
    bigrams = [f"{a} {b}" for a, b in zip(toks, toks[1:])]
    return Counter(toks).most_common(n), Counter(bigrams).most_common(n)


SINGLE_PROMPT = """Bạn là chuyên gia phân tích nội dung video ngắn và dài cho kênh Smart Penguin Insights (crypto, tài chính, đầu tư, tiếng Việt).
Phân tích transcript dưới đây. Quy tắc bắt buộc:
- Chỉ dựa vào transcript và số liệu máy đếm. Không bịa thông tin không có trong video.
- Trích nguyên văn khi nêu ví dụ. Chỗ nào transcript ghi [không rõ: ...] thì nói rõ là không chắc.
- Viết tiếng Việt, gọn, không dùng dấu gạch dài.

Trả lời đúng các mục:
1. Chủ đề chính
2. Hook (câu mở đầu, vì sao giữ chân hoặc không)
3. Key insights
4. Cấu trúc kể chuyện (chia theo mốc thời gian nếu được)
5. Nỗi đau khán giả (audience pain points)
6. Cảm xúc được kích hoạt (emotional triggers)
7. Kỹ thuật giữ chân người xem (retention techniques)
8. Giá trị giáo dục
9. Call to action
10. Điểm mạnh
11. Điểm yếu
12. Thông tin cần fact-check (liệt kê từng câu, ghi lý do)
13. Ý tưởng phát triển thành video mới cho Smart Penguin Insights (3 đến 5 ý)

SỐ LIỆU MÁY ĐẾM:
{facts}

TRANSCRIPT:
{body}
"""

MULTI_PROMPT = """Bạn là chuyên gia phân tích nội dung cho kênh Smart Penguin Insights.
Dưới đây là {n} transcript. Chỉ dựa vào đúng nội dung này, không bịa. Viết tiếng Việt, không dùng dấu gạch dài.

Trả lời:
1. Common patterns: cách mở đầu, cấu trúc, độ dài, nhịp nói, CTA giống nhau
2. Trending topics trong tập video này (xếp theo số video nhắc tới, ghi rõ video nào)
3. Hook nào mạnh nhất, vì sao
4. Khoảng trống nội dung: chủ đề khán giả quan tâm mà tập video chưa làm tốt
5. Những thông tin cần fact-check
6. 5 ý tưởng video mới cho Smart Penguin Insights, mỗi ý kèm hook gợi ý

TỪ KHOÁ LẶP NHIỀU (máy đếm): {kw}

{blocks}
"""


def _claude(prompt):
    exe = shutil.which("claude")
    if not exe:
        return None, "Không thấy lệnh claude trên máy: dán prompt vào chat Claude để phân tích."
    r = subprocess.run([exe, "-p"], input=prompt, capture_output=True, text=True, timeout=900)
    if r.returncode != 0:
        return None, "claude -p lỗi: " + (r.stderr or r.stdout)[-400:]
    return r.stdout.strip(), None


def analyze_one(rec, run=False):
    meta, segs, body = load(rec["out_dir"])
    f = facts(meta, segs, body)
    stamp = datetime.now().strftime("%Y%m%d-%H%M")
    name = rec["key"].replace(":", "_")
    prompt = SINGLE_PROMPT.format(facts=json.dumps(f, ensure_ascii=False, indent=1), body=body)
    (ANALYSIS_DIR / f"{name}-facts.json").write_text(json.dumps(f, ensure_ascii=False, indent=2), encoding="utf-8")
    (ANALYSIS_DIR / f"{name}-prompt.md").write_text(prompt, encoding="utf-8")
    out = {"facts": ANALYSIS_DIR / f"{name}-facts.json", "prompt": ANALYSIS_DIR / f"{name}-prompt.md"}
    if run:
        text, err = _claude(prompt)
        if text:
            p = ANALYSIS_DIR / f"{name}-analysis-{stamp}.md"
            p.write_text(f"# Phân tích: {meta.get('title')}\n\n> Do Claude phân tích từ transcript, cần người duyệt.\n\n{text}\n", encoding="utf-8")
            out["analysis"] = p
        else:
            out["error"] = err
    return out


def analyze_many(recs, run=False, label=None):
    stamp = datetime.now().strftime("%Y%m%d-%H%M")
    label = label or f"multi-{stamp}"
    blocks, all_text, rows = [], [], []
    for i, rec in enumerate(recs, 1):
        meta, segs, body = load(rec["out_dir"])
        f = facts(meta, segs, body)
        all_text.append(body)
        rows.append(f)
        blocks.append(f"=== VIDEO {i}: {meta.get('title')} ({meta.get('creator') or 'unknown'}, {meta.get('platform')}) ===\n"
                      f"Hook 15s: {f['hook_first_15s']}\n{body}\n")
    uni, bi = keywords("\n".join(all_text))
    kw = ", ".join(f"{w} ({c})" for w, c in bi[:15] + uni[:15])
    prompt = MULTI_PROMPT.format(n=len(recs), kw=kw, blocks="\n".join(blocks))
    summary = {"videos": rows, "top_words": uni, "top_bigrams": bi,
               "avg_words_per_minute": round(sum(r["words_per_minute"] or 0 for r in rows) / max(1, len(rows)), 1)}
    (ANALYSIS_DIR / f"{label}-facts.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")
    (ANALYSIS_DIR / f"{label}-prompt.md").write_text(prompt, encoding="utf-8")
    out = {"facts": ANALYSIS_DIR / f"{label}-facts.json", "prompt": ANALYSIS_DIR / f"{label}-prompt.md"}
    if run:
        text, err = _claude(prompt)
        if text:
            p = ANALYSIS_DIR / f"{label}-analysis.md"
            p.write_text(f"# Phân tích {len(recs)} video\n\n> Do Claude phân tích từ transcript, cần người duyệt.\n\n{text}\n", encoding="utf-8")
            out["analysis"] = p
        else:
            out["error"] = err
    return out
