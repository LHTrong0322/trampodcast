"""Bot đóng vai khán giả khó tính để chọn và chấm điểm các đoạn highlight cắt thành Short.

Không cắt ghép lung tung theo cảm tính: mỗi đoạn đề xuất phải qua cửa kiểm duyệt
của bot đóng vai người xem lần đầu trên YouTube Shorts / TikTok (PASS >= 8.0 ở cả 4 tiêu chí):
  - hook_3s:  3 giây đầu có đánh trúng nỗi đau hoặc gây tò mò ngay không?
  - de_hieu:  người chưa từng xem video dài có hiểu trọn vẹn đầu đuôi không?
  - gia_tri:  xem xong có đọng lại kiến thức / công thức áp dụng được ngay không?
  - giu_chan: nhịp nối giữa các đoạn có liền mạch, không nhảy cóc khó hiểu không?
"""
from __future__ import annotations

import json
import os
import re
from pathlib import Path

PASS_SCORE = 8.0

SELECT_PROMPT = """Bạn là Đạo diễn Short + Khán giả khó tính hay lướt YouTube Shorts / TikTok.
Dưới đây là toàn bộ phụ đề kèm mốc giây [start -> end] của một video dài:

{transcript}

Hãy chọn ra tối đa 3 đến 4 đoạn highlight ĐÁNG XEM NHẤT để cắt ghép trực tiếp thành Short 35 đến 58 giây.
LUẬT BẮT BUỘC:
1. 3 giây đầu PHẢI là câu hook mạnh (nỗi đau tiền bạc, nghịch lý, con số cụ thể, hoặc câu hỏi đánh thẳng vào người đi làm).
2. Cấm cắt ghép nhảy cóc kiểu chỉ lấy plot twist mà thiếu nguyên nhân/giải thích khiến người xem ngơ ngác ("không hiểu gì cả").
3. Mỗi Short phải trọn vẹn 1 bài học hoặc 1 công thức tài chính áp dụng được ngay.
4. Trả về JSON danh sách các Short, kèm điểm tự chấm của bot khán giả khó tính (chỉ giữ Short đạt >= 8.0 ở MỌI tiêu chí):
{{
  "shorts": [
    {{
      "slug": "ten-ngan-khong-dau",
      "tag": "NHÃN ĐỎ NGẮN",
      "headline": "TIÊU ĐỀ HOOK LỚN TRÊN KHUNG",
      "cuts": [[start1, end1], [start2, end2]],
      "scores": {{"hook_3s": 9, "de_hieu": 9, "gia_tri": 9, "giu_chan": 8.5}},
      "ly_do_giu_chan": "Giải thích vì sao người xem lần đầu sẽ xem hết và thấy có giá trị"
    }}
  ]
}}"""


def _min_score(scores: dict) -> float:
    vals = [float(scores.get(k, 0)) for k in ("hook_3s", "de_hieu", "gia_tri", "giu_chan")]
    return min(vals) if vals else 0.0


def filter_approved(candidates: list[dict]) -> list[dict]:
    """Chỉ giữ các Short qua cửa >= 8.0 ở tất cả 4 tiêu chí khán giả."""
    kept = []
    for item in candidates:
        sc = item.get("scores") or {}
        if _min_score(sc) < PASS_SCORE:
            continue
        cuts = item.get("cuts") or []
        dur = sum(max(0.0, float(b) - float(a)) for a, b in cuts)
        if 25.0 <= dur <= 60.0:
            item["duration"] = round(dur, 1)
            kept.append(item)
    return kept


def pick_highlights(transcript_lines: list[str]) -> list[dict]:
    """Gọi Gemini đóng vai khán giả khó tính để chọn các đoạn highlight đạt chuẩn."""
    key = (os.getenv("GEMINI_API_KEY") or os.getenv("INSIGHT_GEMINI_API_KEY") or "").strip()
    if not key:
        raise RuntimeError("Thiếu GEMINI_API_KEY để chạy highlight_bot")
    import requests
    prompt = SELECT_PROMPT.format(transcript="\n".join(transcript_lines))
    r = requests.post(
        f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={key}",
        json={"contents": [{"parts": [{"text": prompt}]}],
              "generationConfig": {"responseMimeType": "application/json", "temperature": 0.3}},
        timeout=90,
    )
    r.raise_for_status()
    txt = r.json()["candidates"][0]["content"]["parts"][0]["text"]
    txt = re.sub(r"^```(?:json)?|```$", "", txt.strip(), flags=re.M).strip()
    data = json.loads(txt)
    return filter_approved(data.get("shorts") or [])
