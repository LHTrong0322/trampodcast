"""Bot đóng vai khán giả khó tính để chọn highlight cắt thành Short (AG viết 10/12, Claude nối vào máy dựng 10/12).

Chọn theo CÂU của kịch bản đã duyệt (không theo giây): Short khuôn kể chuyện đọc giọng lại và đạo diễn hình lại
cho khung dọc, nên chỉ cần biết ghép những câu nào. Lời đọc giữ ĐÚNG từng chữ đã duyệt, bot không được viết chữ mới.

Mỗi Short đề xuất phải qua cửa của bot đóng vai người xem lần đầu (PASS từ 8 điểm ở cả 4 tiêu chí):
  - hook_3s:  câu đầu có đánh trúng nỗi đau hoặc gây tò mò ngay không?
  - de_hieu:  người chưa xem video dài có hiểu trọn vẹn đầu đuôi không?
  - gia_tri:  xem xong có đọng lại kiến thức / công thức áp dụng được ngay không?
  - giu_chan: nhịp nối giữa các câu có liền mạch, không nhảy cóc khó hiểu không?
và dài 30 đến 150 giây (ước theo số chữ, khoảng 2,7 chữ mỗi giây).

Bật trong kịch bản: "highlight": true (hoặc "shorts": "auto"), rồi chạy nháp "visual": "shorts".
Chạy thử trên máy (in đề xuất, không sửa file):  python3 highlight_bot.py scripts/<ten>-approved.json
"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

PASS_SCORE = 8.0
MIN_SEC, MAX_SEC = 30.0, 150.0
MAX_SHORTS = 3
WORDS_PER_SEC = 2.7

SELECT_PROMPT = """Bạn là Đạo diễn Short + Khán giả khó tính hay lướt YouTube Shorts / TikTok.
Dưới đây là toàn bộ lời đọc ĐÃ DUYỆT của một video dài, đánh số từng câu (kèm tên phần):

{sentences}

Hãy chọn tối đa {max_shorts} Short ĐÁNG XEM NHẤT. Mỗi Short là 1 hoặc vài khoảng câu liền nhau [từ câu số, tới câu số],
ghép theo thứ tự tăng dần, tổng dài khoảng {min_sec:.0f} đến {max_sec:.0f} giây (mỗi câu khoảng 3 đến 6 giây).
KHÔNG được viết chữ mới: chỉ chọn số câu.
LUẬT BẮT BUỘC:
1. HOOK 3 GIÂY ĐẦU, ĐI THẲNG VÀO VẤN ĐỀ:
   Câu ĐẦU TIÊN của Short phải đánh thẳng vào vấn đề (nỗi đau tiền bạc, nghịch lý, con số gây sốc, hoặc câu hỏi gắt đánh thẳng vào người xem).
   Cấm mở bằng lời chào, tên tác giả, câu dẫn vòng vo ("hôm nay chúng ta...", "trong video này...", "như phần trước...").
   Nếu đoạn gốc mở đầu vòng vo, HÃY BỎ QUA các câu dẫn thừa và bắt đầu cắt thẳng từ câu đắt nhất.
2. KHÔNG VÒNG VO, GIỮ CHÂN TỚI CUỐI:
   Loại bỏ câu đệm, câu chuyển ý dài dòng; mỗi câu nối tiếp phải đẩy mạch nội dung tiến lên, không nhảy cóc làm người xem ngơ ngác, không ngắt khi ý chưa xong.
3. MANG LẠI GIÁ TRỊ RÕ RÀNG:
   Xem hết Short, người xem PHẢI rút ra được ít nhất 1 giá trị cụ thể (1 bài học, 1 công thức hoặc quy tắc áp dụng được ngay, 1 con số đối chiếu, hoặc 1 sai lầm cần tránh).
   Không chọn đoạn chỉ kể chuyện chung chung mà không có kết luận hoặc bài học rõ ràng.
4. VÒNG LẶP: câu cuối nên nối được tự nhiên về câu mở để người xem xem lặp.
5. Các Short không trùng câu với nhau.
Trả JSON:
{{
  "shorts": [
    {{
      "slug": "ten-ngan-khong-dau",
      "headline": "TIÊU ĐỀ HOOK TRÊN KHUNG (tối đa 8 từ)",
      "ranges": [[12, 18], [21, 23]],
      "scores": {{"hook_3s": 9, "de_hieu": 9, "gia_tri": 9, "giu_chan": 8.5}},
      "gia_tri_mang_lai": "1 câu ngắn: người xem nhận được bài học / công thức gì sau khi xem hết",
      "ly_do_giu_chan": "Vì sao câu mở hút ngay 3 giây đầu và người xem lần đầu sẽ xem hết"
    }}
  ]
}}"""

_SENT = re.compile(r"(?<=[.!?…])\s+")


def sentences(plan: dict) -> list[dict]:
    """Các câu đọc của kịch bản, đánh số từ 1: câu hook rồi lời đọc từng phần (bỏ lời chào intro và outro)."""
    out: list[dict] = []
    hook = str(plan.get("hook") or "").strip()
    for s in _SENT.split(hook) if hook else []:
        if s.strip():
            out.append({"id": len(out) + 1, "section": 0, "heading": "Mở đầu", "text": s.strip()})
    for i, sec in enumerate(plan.get("sections") or []):
        if not isinstance(sec, dict):
            continue
        for s in _SENT.split(str(sec.get("narration") or "").strip()):
            if s.strip():
                out.append({"id": len(out) + 1, "section": i, "heading": str(sec.get("heading") or ""), "text": s.strip()})
    return out


def est_seconds(text: str) -> float:
    return len(re.findall(r"\w+", text)) / WORDS_PER_SEC


_WEAK_OPEN_RE = re.compile(
    r"^\s*(chào\s+mừng|xin\s+chào|hôm\s+nay\s+chúng\s+ta|trong\s+video\s+này|ở\s+phần\s+này|"
    r"như\s+(?:đã\s+)?nói\s+ở\s+phần\s+trước|tiếp\s+theo\s+là|phần\s+tiếp\s+theo)\b",
    re.IGNORECASE,
)


def _has_weak_opener(first_sentence: str) -> bool:
    return bool(_WEAK_OPEN_RE.search(first_sentence or ""))


def _min_score(scores: dict) -> float:
    vals = [float(scores.get(k, 0) or 0) for k in ("hook_3s", "de_hieu", "gia_tri", "giu_chan")]
    return min(vals) if vals else 0.0


def _rank_key(item: dict) -> tuple[float, float]:
    scores = item.get("scores") or {}
    hv = float(scores.get("hook_3s", 0) or 0) + float(scores.get("gia_tri", 0) or 0)
    return (-_min_score(scores), -hv)


def assemble(sents: list[dict], item: dict) -> dict | None:
    """Đề xuất của bot -> Short thật (lời đọc ghép từ câu đã duyệt). Sai số câu, chồng lấn, ngoài độ dài thì bỏ."""
    by_id = {s["id"]: s for s in sents}
    picked: list[dict] = []
    last = 0
    for r in item.get("ranges") or []:
        try:
            a, b = int(r[0]), int(r[1])
        except (TypeError, ValueError, IndexError):
            return None
        if a > b or a <= last or a not in by_id or b not in by_id:
            return None
        picked += [by_id[k] for k in range(a, b + 1)]
        last = b
    if not picked or _has_weak_opener(picked[0]["text"]):
        return None
    text = " ".join(s["text"] for s in picked)
    dur = round(sum(est_seconds(s["text"]) for s in picked), 1)
    if not MIN_SEC <= dur <= MAX_SEC:
        return None
    return {"text": text, "section": picked[0]["section"], "ids": [s["id"] for s in picked], "duration": dur,
            "title": str(item.get("headline") or picked[0]["heading"]).strip(), "slug": item.get("slug", ""),
            "scores": item.get("scores") or {}, "value": item.get("gia_tri_mang_lai", ""),
            "why": item.get("ly_do_giu_chan", "")}


def filter_approved(sents: list[dict], candidates: list[dict]) -> list[dict]:
    """Chỉ giữ Short qua cửa từ 8 điểm ở cả 4 tiêu chí, đúng độ dài, không mở vòng vo, không trùng câu với Short đã giữ."""
    kept, used = [], set()
    ranked = sorted((c for c in candidates if isinstance(c, dict)), key=_rank_key)
    for item in ranked:
        if _min_score(item.get("scores") or {}) < PASS_SCORE:
            continue
        sh = assemble(sents, item)
        if not sh or used & set(sh["ids"]):
            continue
        used |= set(sh["ids"])
        kept.append(sh)
        if len(kept) >= MAX_SHORTS:
            break
    return kept


def _gemini_ask(prompt: str) -> dict:
    key = (os.getenv("GEMINI_API_KEY") or os.getenv("INSIGHT_GEMINI_API_KEY") or "").strip()
    if not key:
        raise RuntimeError("Thiếu GEMINI_API_KEY để chạy highlight_bot")
    # Dùng chung bộ Gemini của dự án: key gửi qua header, tự xoay 10 key, model theo cấu hình chung.
    import podcast as P
    import video as V
    return V.llm_json(P.Gemini(key), V.load_cfg(), "Bạn là khán giả YouTube khó tính. Chỉ trả JSON.", prompt)


def pick(plan: dict, ask=None, tries: int = 2) -> list[dict]:
    """Chọn các Short đạt chuẩn. ask(prompt) -> dict (mặc định Gemini). Thử lại 1 lần nếu không Short nào qua cửa."""
    sents = sentences(plan)
    if not sents:
        return []
    listing = "\n".join(f"{s['id']}. [{s['heading'][:40]}] {s['text']}" for s in sents)
    prompt = SELECT_PROMPT.format(sentences=listing, max_shorts=MAX_SHORTS, min_sec=MIN_SEC, max_sec=MAX_SEC)
    ask = ask or _gemini_ask
    note = ""
    for _ in range(tries):
        kept = filter_approved(sents, (ask(prompt + note) or {}).get("shorts") or [])
        if kept:
            return kept
        note = ("\n\nLẦN TRƯỚC KHÔNG SHORT NÀO ĐẠT: số câu phải có thật, tăng dần, không chồng nhau, "
                f"tổng {MIN_SEC:.0f} đến {MAX_SEC:.0f} giây, và chỉ trả Short tự chấm từ 8 điểm ở cả 4 tiêu chí.")
    return []


def wants_auto(plan: dict) -> bool:
    return bool(plan.get("highlight")) or plan.get("shorts") == "auto"


def apply(plan: dict, shorts: list[dict]) -> dict:
    """Ghi các Short đã chọn vào kế hoạch theo khuôn máy dựng sẵn có: short_scripts (lời ghép), shorts (phần chứa câu mở),
    short_titles (tiêu đề trên khung, từng Short riêng)."""
    plan["short_scripts"] = [s["text"] for s in shorts]
    plan["shorts"] = [s["section"] for s in shorts]
    plan["short_titles"] = [s["title"] for s in shorts]
    return plan


def main(argv: list[str]) -> int:
    if not argv:
        print(__doc__)
        return 1
    plan = json.loads(Path(argv[0]).read_text(encoding="utf-8"))
    shorts = pick(plan)
    print(json.dumps(shorts, ensure_ascii=False, indent=1))
    return 0 if shorts else 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
