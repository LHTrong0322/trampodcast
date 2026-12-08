"""Bot biên kịch & kiểm duyệt kịch bản khó tính cho Smart Penguin Insights.

Thiết kế ngang độ khó tính với cặp đạo diễn hình (`story_bot.py` + `story_review.py`):
  1. Kiểm tra luật cứng tự động (lint_script, 0 token):
     - Cấm dấu gạch ngang dài (em/en dash).
     - Cấm đọc câu "không phải lời khuyên đầu tư" trong lời đọc (màn cuối đã hiện).
     - Cấm từ mồi scam; nhắc chuẩn thuật ngữ (insider, retail, unlock).
     - Kiểm độ dài hook (<= 15 giây, tối đa ~60 tiếng) và intro (bắt buộc có câu chào kênh, <= 4 câu).
     - Bắt lỗi mở Phần 1 kiểu tiểu sử Wikipedia ("sinh năm", "sinh ở", "ra đời năm" ngay câu đầu) làm tụt giữ chân 30-60 giây đầu.
     - Kiểm đủ trường JSON cho khuôn `story_long` khi kiểm file `*-approved.json`.
  2. Bot chấm kịch bản khó tính (`review_script`):
     - Đọc tự động `qc/qc_script.md` (ví dụ Trọng chê) và `qc/kho_loi.md` (góc nhìn kênh).
     - Chấm 1-10 với LUẬT CỨNG CHẶN TRẦN ĐIỂM, nặng nhất ở 0-15 giây đầu (`hook_15s`), 15-60 giây đầu (`giu_chan_60s`),
       và Luật giá trị (`dang_xem`).
     - Chỉ ĐẠT khi: điểm tổng >= 8.5, hook_15s >= 8.5, giu_chan_60s >= 8.5, dang_xem >= 8.0, quy_tac >= 8.0, và 0 lỗi lint cứng.
  3. Vòng lặp cook & sửa tự động (`cook_script`):
     - Chấm -> nếu trượt thì viết lại đúng các chỗ bị chê -> chấm lại, tối đa 3 vòng.
     - Bản sửa điểm thấp hơn bản cũ thì giữ bản tốt hơn (giống `story_review.py`).

Dùng tay:
    python3 script_bot.py lint scripts/nvidia-approved.json
    python3 script_bot.py review scripts/nvidia-approved.json
    python3 script_bot.py cook scripts/nvidia-story-v4-draft.md --out scripts/nvidia-story-v4-cooked.md
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
QC_SCRIPT = ROOT / "qc" / "qc_script.md"
KHO_LOI = ROOT / "qc" / "kho_loi.md"

PASS_TOTAL = 8.5
PASS_HOOK = 8.5
PASS_OPENING = 8.5
PASS_VALUE = 8.0
PASS_RULES = 8.0
MAX_ROUNDS = 3
WPM = 226  # giọng gemini:Ludo@kol ~226 tiếng/phút

MANDATORY_GREETING = "Chào mừng mọi người đã quay trở lại với Smart Penguin Insights"

BANNED_SCAM_PHRASES = [
    "x100 chắc chắn",
    "giveaway",
    "gửi coin nhận lại",
    "airdrop miễn phí",
    "lãi đảm bảo",
    "cam kết lợi nhuận",
]

DISCLAIMER_PATTERNS = [
    r"không phải lời khuyên đầu tư",
    r"không phải là lời khuyên đầu tư",
]

WIKI_OPENER_RE = re.compile(
    r"^[^.!?]{0,60}\b(sinh\s+(ở|tại|năm)|ra\s+đời\s+(ở|tại|năm)|được\s+sinh\s+ra)\b",
    re.I,
)

REQUIRED_JSON_KEYS = (
    "title",
    "video_series",
    "hook",
    "intro",
    "sections",
    "outro",
    "pinned_comment",
    "shorts",
    "short_hooks",
)


def _count_words(text: str) -> int:
    return len(re.findall(r"\S+", (text or "").strip()))


def _count_sentences(text: str) -> int:
    sents = [s.strip() for s in re.split(r"[.!?…]+", (text or "").strip()) if s.strip()]
    return len(sents)


def _load_text_if_exists(path: Path) -> str:
    return path.read_text(encoding="utf-8").strip() if path.exists() else ""


def extract_parts(raw: str) -> dict:
    """Tách các phần chính từ kịch bản JSON (`*-approved.json`) hoặc Markdown (`*-draft.md`)."""
    raw = (raw or "").strip()
    try:
        data = json.loads(raw)
        if isinstance(data, dict) and "sections" in data:
            sections = [
                {
                    "heading": str(s.get("heading") or ""),
                    "narration": str(s.get("narration") or ""),
                }
                for s in (data.get("sections") or [])
                if isinstance(s, dict)
            ]
            return {
                "kind": "json",
                "data": data,
                "title": str(data.get("title") or ""),
                "hook": str(data.get("hook") or ""),
                "intro": str(data.get("intro") or ""),
                "sections": sections,
                "outro": str(data.get("outro") or ""),
                "all_narration": " ".join(
                    [str(data.get("hook") or ""), str(data.get("intro") or "")]
                    + [s["narration"] for s in sections]
                    + [str(data.get("outro") or "")]
                ),
            }
    except Exception:
        pass

    # Parse Markdown draft
    def _grab_section(pattern: str) -> str:
        m = re.search(pattern, raw, re.I | re.M)
        if not m:
            return ""
        rest = raw[m.end():]
        nxt = re.search(r"^\s*(#{1,3}\s+|-{4,}\s+CHẶNG|\Z)", rest, re.M)
        block = rest[: nxt.start()] if nxt else rest
        nar = re.search(r"Lời đọc\s*:\s*(.+?)(?=\n(?:Chữ trên hình|Thẻ|Hình|CHART|Split|Bảng|Sơ đồ|$)|\Z)", block, re.S)
        return (nar.group(1) if nar else block).strip()

    hook = _grab_section(r"^\s*(?:#{1,3}\s*)?Hook[^\n]*\n")
    intro = _grab_section(r"^\s*(?:#{1,3}\s*)?Mở đầu[^\n]*\n")
    outro = _grab_section(r"^\s*(?:#{1,3}\s*)?Tóm lại[^\n]*\n")

    sections = []
    for m in re.finditer(r"^\s*(?:#{1,3}\s*)?Phần\s+\d+\s*:\s*([^\n]+)\n", raw, re.I | re.M):
        heading = m.group(1).strip()
        rest = raw[m.end():]
        nxt = re.search(r"^\s*(?:#{1,3}\s*(?:Phần\s+\d+|Tóm lại|Tự phản biện)|-{4,}\s+)", rest, re.I | re.M)
        block = rest[: nxt.start()] if nxt else rest
        nar = re.search(r"Lời đọc\s*:\s*(.+?)(?=\n(?:Chữ trên hình|Thẻ|Hình|CHART|Split|Bảng|Sơ đồ|$)|\Z)", block, re.S)
        sections.append({"heading": heading, "narration": (nar.group(1) if nar else "").strip()})

    all_nar = " ".join([hook, intro] + [s["narration"] for s in sections] + [outro]).strip()
    return {
        "kind": "md",
        "data": None,
        "title": "",
        "hook": hook,
        "intro": intro,
        "sections": sections,
        "outro": outro,
        "all_narration": all_nar,
    }


def lint_script(raw: str) -> dict:
    """Kiểm tra luật cứng không tốn token. Trả về {"ok": bool, "errors": [...], "warnings": [...], "stats": {...}}."""
    errors: list[str] = []
    warnings: list[str] = []
    parts = extract_parts(raw)

    # 1. Cấm em-dash / en-dash ở mọi nơi
    if "\u2014" in raw or "\u2013" in raw:
        errors.append("Có dấu gạch ngang dài (em dash/en dash). Phải thay bằng dấu phẩy hoặc dấu hai chấm.")

    nar = parts["all_narration"]
    nar_low = nar.lower()

    # 2. Cấm đọc câu "không phải lời khuyên đầu tư" trong lời đọc (Trọng 04/12)
    for pat in DISCLAIMER_PATTERNS:
        if re.search(pat, nar_low):
            errors.append(
                'Lời đọc chứa câu "không phải lời khuyên đầu tư". Luật Trọng 04/12: màn cuối đã hiện, phải bỏ khỏi lời đọc.'
            )
            break

    # 3. Cấm từ mồi scam
    for phrase in BANNED_SCAM_PHRASES:
        if phrase in nar_low:
            errors.append(f'Lời đọc chứa cụm từ cấm "{phrase}".')

    # 4. Kiểm độ dài Hook (<= 15 giây ~ 56-62 tiếng)
    hook_words = _count_words(parts["hook"])
    hook_sec = round(hook_words / (WPM / 60.0), 1) if hook_words else 0.0
    if hook_words == 0:
        errors.append("Thiếu lời đọc Hook.")
    elif hook_words > 65:
        errors.append(f"Hook quá dài ({hook_words} tiếng, ~{hook_sec}s > 15s). Cần cắt gọn dưới 60 tiếng để giữ chân 15s đầu.")
    elif hook_words > 58:
        warnings.append(f"Hook hơi sát trần ({hook_words} tiếng, ~{hook_sec}s). Nên rút gọn thêm 5-8 tiếng.")

    # 5. Kiểm Intro
    intro = parts["intro"]
    if intro:
        if MANDATORY_GREETING.lower() not in intro.lower():
            errors.append(f'Mở đầu thiếu câu chào bắt buộc: "{MANDATORY_GREETING}".')
        intro_sents = _count_sentences(intro)
        if intro_sents > 4:
            errors.append(f"Mở đầu quá dài ({intro_sents} câu > 4 câu). Người xem sẽ bỏ đi trước khi vào chuyện.")
    else:
        errors.append("Thiếu phần Mở đầu (intro).")

    # 6. Kiểm câu mở đầu Phần 1 (chống mở kiểu tiểu sử Wikipedia)
    if parts["sections"]:
        sec1 = parts["sections"][0]["narration"].strip()
        if sec1 and WIKI_OPENER_RE.search(sec1):
            errors.append(
                "Phần 1 mở đầu kiểu tiểu sử Wikipedia ('sinh ở/sinh năm...'). "
                "Đoạn 30-60s đầu phải vào thẳng xung đột/cao trào (in medias res) rồi mới kể ngược bối cảnh."
            )

    # 7. Kiểm thuật ngữ Trọng quy định (cảnh báo nhẹ để biên tập viên xem)
    for bad, good in (("người trong cuộc", "insider"), ("nhỏ lẻ", "retail")):
        if bad in nar_low:
            warnings.append(f'Nên thay "{bad}" bằng "{good}" theo quy tắc từ ngữ của kênh.')

    # 8. Nếu là JSON approved, kiểm đủ trường bắt buộc cho story_long
    if parts["kind"] == "json" and isinstance(parts["data"], dict):
        data = parts["data"]
        missing = [k for k in REQUIRED_JSON_KEYS if k not in data]
        if missing:
            errors.append(f"Thiếu trường JSON bắt buộc cho dựng video: {', '.join(missing)}.")
        if not data.get("sections"):
            errors.append("Mảng sections rỗng.")

    total_words = _count_words(nar)
    est_min = round(total_words / WPM, 1) if total_words else 0.0

    return {
        "ok": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
        "stats": {
            "kind": parts["kind"],
            "hook_words": hook_words,
            "hook_est_sec": hook_sec,
            "sections": len(parts["sections"]),
            "total_words": total_words,
            "est_minutes": est_min,
        },
    }


REVIEW_PROMPT = """Bạn là TỔNG BIÊN TẬP KỊCH BẢN cực kỳ khó tính của kênh YouTube "Smart Penguin Insights" (tài chính, crypto, kinh tế, tiếng Việt, khuôn kể chuyện story_long 16:9).
Nhiệm vụ của bạn giống bot chấm khung hình `story_review.py`: SOI TỪNG CÂU, CHẤM THẲNG TAY, KHÔNG NỂ NANG. Mục tiêu tối thượng là GIỮ CHÂN NGƯỜI XEM (đặc biệt 60 giây đầu) và mang lại GIÁ TRỊ THẬT.

Chấm 1 đến 10 (cho phép số thập phân) cho 7 tiêu chí sau, ÁP DỤNG NGHIÊM LUẬT CỨNG CHẶN TRẦN ĐIỂM:

1. `hook_15s` (0-15 giây đầu, QUAN TRỌNG NHẤT):
   - 3 giây đầu phải đập ngay con số gây sốc, nghịch lý mạnh hoặc xung đột sống còn; tạo ngay một "vòng lặp tò mò" (open loop) khiến người xem không thể bấm tắt.
   - LUẬT CỨNG:
     + Mở bằng tiểu sử, lời chào, hoặc câu chung chung ("hôm nay chúng ta sẽ tìm hiểu..."): tối đa 5.
     + Dài quá 15 giây (>60 tiếng) hoặc chỉ liệt kê khô khan mà không đặt cược cảm xúc: tối đa 6.

2. `giu_chan_60s` (15-60 giây đầu, ĐOẠN GIỮ CHÂN SỐNG CÒN):
   - Intro giữ câu chào bắt buộc "Chào mừng mọi người đã quay trở lại với Smart Penguin Insights", nhưng NGAY SAU ĐÓ phải đẩy kịch tính / đặt câu hỏi sinh tử, KHÔNG đọc mục lục khô kiểu "hôm nay gồm 3 chặng A, B, C".
   - Phần 1 PHẢI vào thẳng một cảnh kịch tính hoặc cú tương phản mạnh (in medias res), KHÔNG mở đầu kiểu sách giáo khoa / Wikipedia ("Ông X sinh năm 1963 tại...").
   - LUẬT CỨNG:
     + Intro đọc mục lục khô như thuyết trình: tối đa 6.
     + Phần 1 mở kiểu tiểu sử Wikipedia: tối đa 5.

3. `nhip_do` (Nhịp kể & chống nhàm suốt video):
   - Cứ 45-60 giây phải có một cú ngoặt, câu móc chuyển phần, hoặc tương phản mới.
   - Không trôi tuột như mì ăn liền: chỗ có bài học/số liệu quan trọng phải có nhịp dừng ("Vậy thì sao?", bảng so sánh, biểu đồ) để người xem đọng lại >20% giá trị.
   - LUẬT CỨNG: có đoạn dài >90 giây chỉ kể sự kiện phẳng lì không có cao trào/câu hỏi: tối đa 6.

4. `dang_xem` (LUẬT GIÁ TRỊ, Trọng 27/11):
   - Mỗi câu lời đọc phải mang lại 1 điều MỚI (con số mới, bối cảnh, nguyên nhân, hệ quả, hành động cụ thể).
   - LUẬT CỨNG: còn 1 câu đệm/lặp số/sáo rỗng thì tối đa 6; từ 2 câu trở lên thì tối đa 4. Chỉ rõ từng câu trong `fixes`.

5. `so_lieu_realtime` (Số liệu thật & tính thời sự):
   - Số liệu lớn, giá, vốn hoá, sự kiện gần nhất phải có mốc thời gian rõ ràng, hợp lý, không bỏ sót góc thời sự đắt nhất.

6. `goc_nhin` (Góc nhìn riêng Smart Penguin & chống thiên kiến):
   - Có luận điểm riêng của kênh (khớp `kho_loi.md` nếu phù hợp), có phản ví dụ (chống thiên kiến kẻ sống sót), có bài học áp dụng được ngay cho túi tiền người xem.

7. `quy_tac` (Quy tắc kênh):
   - Không dấu gạch ngang dài (em/en dash).
   - Không đọc câu "không phải lời khuyên đầu tư" trong lời đọc (màn cuối đã hiện).
   - Câu ngắn gọn, đọc to tự nhiên bằng giọng máy Ludo@kol (~226 tiếng/phút).
   - Các short cắt ra có hook gây sốc ngay giây đầu, không mở bằng tên tác giả.

KHO LÕI GÓC NHÌN KÊNH (`qc/kho_loi.md`):
{kho_loi}

VÍ DỤ TRỌNG ĐÃ CHÊ (`qc/qc_script.md`):
{qc_script}

LỖI LINT TỰ ĐỘNG ĐÃ PHÁT HIỆN:
{lint_summary}

KỊCH BẢN CẦN CHẤM:
{draft}

Tính `score` = trung bình cộng 7 tiêu chí (làm tròn 1 chữ số thập phân).
Chỉ trả về DUY NHẤT JSON hợp lệ:
{{
  "score": 8.6,
  "scores": {{
    "hook_15s": 8.8,
    "giu_chan_60s": 8.6,
    "nhip_do": 8.5,
    "dang_xem": 8.5,
    "so_lieu_realtime": 9.0,
    "goc_nhin": 8.5,
    "quy_tac": 9.0
  }},
  "fixes": [
    "Phần/câu cụ thể -> lý do yếu -> sửa thành gì"
  ],
  "rewrites": {{
    "hook": "đề xuất viết lại hook nếu hook_15s < 8.5, không thì để trống",
    "intro": "đề xuất viết lại intro nếu giu_chan_60s < 8.5, không thì để trống",
    "section_1_open": "đề xuất 2-3 câu mở Phần 1 nếu đang mở kiểu Wikipedia, không thì để trống"
  }},
  "nhan_xet": "2 câu tổng kết thẳng thắn"
}}"""


COOK_PROMPT = """Bạn là BIÊN KỊCH CHỦ LỰC của kênh YouTube "Smart Penguin Insights".
Hãy viết lại (cook lại) kịch bản dưới đây để VƯỢT QUA tổng biên tập khó tính ở mức >= 8.5/10, ĐẶC BIỆT LÀ 60 GIÂY ĐẦU GIỮ CHÂN NGƯỜI XEM CỰC MẠNH.

YÊU CẦU BẮT BUỘC:
1. Sửa triệt để TẤT CẢ lỗi lint và góp ý trong phần PHẢN HỒI bên dưới.
2. 0-15 giây đầu (`hook`): dưới 56 tiếng, đập thẳng nghịch lý / con số sốc / đặt cược lớn, mở vòng lặp tò mò.
3. 15-60 giây đầu (`intro` + mở Phần 1):
   - Giữ đúng câu "Chào mừng mọi người đã quay trở lại với Smart Penguin Insights."
   - Không đọc mục lục khô; thay bằng 1-2 câu đẩy kịch tính và hứa giá trị cụ thể.
   - Phần 1 vào thẳng cảnh cao trào / tương phản (in medias res), tuyệt đối không mở kiểu "X sinh năm ... tại ...".
4. Không dùng dấu gạch ngang dài (em/en dash). Không đọc "không phải lời khuyên đầu tư" trong lời đọc.
5. Giữ nguyên định dạng gốc của kịch bản (nếu đầu vào là JSON thì trả về JSON hợp lệ đủ các trường; nếu đầu vào là Markdown thì trả về Markdown đúng cấu trúc).

LỖI LINT:
{lint_summary}

PHẢN HỒI CỦA TỔNG BIÊN TẬP:
{review_json}

GHI CHÚ THÊM CỦA CHỦ KÊNH:
{note}

KỊCH BẢN HIỆN TẠI:
{draft}

Chỉ trả về TOÀN BỘ kịch bản đã viết lại (không kèm lời giải thích bên ngoài)."""


def first_json(text: str):
    dec = json.JSONDecoder()
    for m in re.finditer(r"\{", text or ""):
        try:
            obj, _ = dec.raw_decode(text, m.start())
        except ValueError:
            continue
        if isinstance(obj, dict):
            return obj
    return None


def _run_claude(prompt: str, expect_json: bool = True, turns: int = 4, timeout: int = 600) -> str:
    tok = re.sub(r"\s+", "", os.getenv("CLAUDE_CODE_OAUTH_TOKEN", ""))
    env = {k: v for k, v in os.environ.items() if k != "ANTHROPIC_API_KEY"}
    if tok:
        env["CLAUDE_CODE_OAUTH_TOKEN"] = tok
    model = os.getenv("SCRIPT_BOT_MODEL", os.getenv("SCRIPT_REVIEW_MODEL", "sonnet"))
    tail = "\n\nChỉ in ra JSON hợp lệ, không thêm chữ nào khác." if expect_json else ""
    cmd = ["claude", "-p", prompt + tail, "--max-turns", str(turns), "--model", model, "--output-format", "text"]
    r = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=timeout)
    if r.returncode != 0 and not (r.stdout or "").strip():
        raise RuntimeError(f"Claude lỗi (exit {r.returncode}): {(r.stderr or '')[:300]}")
    return (r.stdout or "").strip()


def evaluate_pass(scores: dict, lint_res: dict) -> tuple[bool, float, list[str]]:
    """Áp dụng cổng duyệt khắt khe ngang bot đạo diễn."""
    reasons: list[str] = []
    if not lint_res.get("ok"):
        reasons.append(f"Còn {len(lint_res.get('errors') or [])} lỗi lint cứng")

    vals = [float(v) for v in (scores or {}).values() if isinstance(v, (int, float))]
    total = round(sum(vals) / len(vals), 1) if vals else 0.0

    if total < PASS_TOTAL:
        reasons.append(f"Điểm tổng {total} < {PASS_TOTAL}")
    if float((scores or {}).get("hook_15s", 0)) < PASS_HOOK:
        reasons.append(f"hook_15s {scores.get('hook_15s', 0)} < {PASS_HOOK}")
    if float((scores or {}).get("giu_chan_60s", 0)) < PASS_OPENING:
        reasons.append(f"giu_chan_60s {scores.get('giu_chan_60s', 0)} < {PASS_OPENING}")
    if float((scores or {}).get("dang_xem", 0)) < PASS_VALUE:
        reasons.append(f"dang_xem {scores.get('dang_xem', 0)} < {PASS_VALUE}")
    if float((scores or {}).get("quy_tac", 0)) < PASS_RULES:
        reasons.append(f"quy_tac {scores.get('quy_tac', 0)} < {PASS_RULES}")

    return (len(reasons) == 0), total, reasons


def review_script(draft: str) -> dict:
    """Chạy lint cứng + Claude tổng biên tập chấm điểm."""
    lint_res = lint_script(draft)
    lint_summary = json.dumps(lint_res, ensure_ascii=False, indent=2)
    prompt = REVIEW_PROMPT.format(
        kho_loi=_load_text_if_exists(KHO_LOI) or "(chưa có)",
        qc_script=_load_text_if_exists(QC_SCRIPT) or "(chưa có)",
        lint_summary=lint_summary,
        draft=draft,
    )
    out = _run_claude(prompt, expect_json=True)
    rv = first_json(out)
    if rv is None:
        raise RuntimeError(f"Claude không trả JSON hợp lệ: {out[:300]}")
    sc = rv.get("scores") or {}
    passed, total, reasons = evaluate_pass(sc, lint_res)
    rv["score"] = total
    rv["pass"] = passed
    rv["fail_reasons"] = reasons
    rv["lint"] = lint_res
    return rv


def cook_script(draft: str, note: str = "", rounds: int = MAX_ROUNDS) -> tuple[str, dict, list[dict]]:
    """Vòng lặp tự cook & tự kiểm duyệt (tối đa `rounds` vòng), luôn giữ bản điểm cao hơn."""
    best_draft = draft
    best_rv = review_script(draft)
    history = [best_rv]

    for r in range(1, rounds + 1):
        if best_rv.get("pass"):
            break
        prompt = COOK_PROMPT.format(
            lint_summary=json.dumps(best_rv.get("lint") or {}, ensure_ascii=False, indent=2),
            review_json=json.dumps(
                {k: best_rv.get(k) for k in ("score", "scores", "fail_reasons", "fixes", "rewrites", "nhan_xet")},
                ensure_ascii=False,
                indent=2,
            ),
            note=note or "Đoạn đầu 0-60 giây phải cực kỳ hấp dẫn để giữ chân người xem.",
            draft=best_draft,
        )
        candidate = _run_claude(prompt, expect_json=False, turns=4, timeout=600)
        if best_rv.get("lint", {}).get("stats", {}).get("kind") == "json":
            parsed = first_json(candidate)
            if parsed is None:
                continue
            candidate = json.dumps(parsed, ensure_ascii=False, indent=1)
        cand_rv = review_script(candidate)
        history.append(cand_rv)
        # Chỉ nhận bản mới nếu pass hoặc điểm tổng cao hơn (hoặc ít lỗi lint hơn khi cùng điểm)
        better_pass = cand_rv.get("pass") and not best_rv.get("pass")
        better_score = float(cand_rv.get("score") or 0) > float(best_rv.get("score") or 0)
        fewer_lint = (
            float(cand_rv.get("score") or 0) == float(best_rv.get("score") or 0)
            and len((cand_rv.get("lint") or {}).get("errors") or [])
            < len((best_rv.get("lint") or {}).get("errors") or [])
        )
        if better_pass or better_score or fewer_lint:
            best_draft = candidate
            best_rv = cand_rv

    return best_draft, best_rv, history


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Bot biên kịch & kiểm duyệt kịch bản Smart Penguin Insights")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_lint = sub.add_parser("lint", help="Chạy kiểm tra luật cứng (0 token)")
    p_lint.add_argument("file", help="Đường dẫn file kịch bản (.md hoặc .json)")

    p_rev = sub.add_parser("review", help="Chấm kịch bản bằng bot tổng biên tập khó tính")
    p_rev.add_argument("file", help="Đường dẫn file kịch bản (.md hoặc .json)")

    p_cook = sub.add_parser("cook", help="Cook lại kịch bản qua vòng lặp tự chấm & tự sửa")
    p_cook.add_argument("file", help="Đường dẫn file kịch bản đầu vào")
    p_cook.add_argument("--out", default="", help="Đường dẫn lưu bản đã cook")
    p_cook.add_argument("--note", default="", help="Ghi chú thêm của chủ kênh")
    p_cook.add_argument("--rounds", type=int, default=MAX_ROUNDS, help="Số vòng sửa tối đa")

    args = ap.parse_args(argv)
    raw = Path(args.file).read_text(encoding="utf-8")

    if args.cmd == "lint":
        res = lint_script(raw)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0 if res["ok"] else 1

    if args.cmd == "review":
        rv = review_script(raw)
        print(json.dumps(rv, ensure_ascii=False, indent=2))
        return 0 if rv.get("pass") else 1

    if args.cmd == "cook":
        best_draft, best_rv, history = cook_script(raw, note=args.note, rounds=args.rounds)
        if args.out:
            Path(args.out).write_text(best_draft, encoding="utf-8")
        print(
            json.dumps(
                {
                    "rounds_run": len(history),
                    "pass": best_rv.get("pass"),
                    "score": best_rv.get("score"),
                    "scores": best_rv.get("scores"),
                    "fail_reasons": best_rv.get("fail_reasons"),
                    "out": args.out,
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return 0 if best_rv.get("pass") else 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
