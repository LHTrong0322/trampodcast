"""Đường gọi Gemini dùng chung cho các bot cố vấn (video dài, Short).

Trọng 26/12: "bot cố vấn dài và short là tách biệt đừng học nhầm ông này cắm ông nọ nhé", "đây là 2 cố vấn độc lập".
File này CHỈ là ống gọi Gemini (xoay key, thử lần lượt danh sách model). Không chứa sổ tay, luật, dữ liệu đo hay bài học
của bot nào. Mỗi bot giữ kiến thức riêng: video dài ở scripts/long-advisor/, Short ở scripts/short-cuts/_co-van/.
Bot này không được import bot kia (có test chặn: tests/test_advisor_tach_biet.py).
"""
from __future__ import annotations

import json
import os
import re


def ask_json(prompt: str) -> dict:
    """Hỏi Gemini bằng chữ, trả JSON (bộ Gemini chung của dự án: highlight_bot xoay key, model theo cấu hình)."""
    import highlight_bot as HB
    return HB._gemini_ask(prompt)


def video_json(url: str, prompt: str, extra_part: dict | None = None, gen: dict | None = None, timeout: int = 240) -> dict:
    """Gemini xem video YouTube công khai và trả JSON. models.text trong cấu hình là DANH SÁCH model dự phòng:
    thử lần lượt (Gemini._try_models), mỗi video 1 phiên Gemini mới để 1 video lỗi không làm "chết" model cho video sau."""
    import podcast as P
    import video as V
    key = (os.getenv("GEMINI_API_KEY") or os.getenv("INSIGHT_GEMINI_API_KEY") or "").strip()
    gem, models = P.Gemini(key), V.load_cfg()["models"]["text"]
    models = [models] if isinstance(models, str) else list(models)
    part = {"file_data": {"file_uri": url}, **(extra_part or {})}
    cfg = {"responseMimeType": "application/json", "temperature": 0.4, **(gen or {})}

    def call(m):
        res = gem._post(m, {"contents": [{"role": "user", "parts": [part, {"text": prompt}]}], "generationConfig": cfg},
                        timeout=timeout)
        txt = "".join(x.get("text", "") for x in res["candidates"][0]["content"]["parts"] if not x.get("thought"))
        if not txt.strip():
            raise RuntimeError("model trả về rỗng")
        data = json.loads(re.sub(r"^```(?:json)?|```$", "", txt.strip(), flags=re.M))
        if isinstance(data, list):
            data = next((x for x in data if isinstance(x, dict)), {"items": data})
        return P.nodash(data)
    return gem._try_models(models, call)


def image_json(data: bytes, prompt: str, mime: str = "image/jpeg", timeout: int = 180) -> dict:
    """Gemini xem 1 ảnh (vd ảnh bìa video) kèm lời dặn, trả JSON. Thử lần lượt danh sách model như video_json."""
    import base64
    import podcast as P
    import video as V
    key = (os.getenv("GEMINI_API_KEY") or os.getenv("INSIGHT_GEMINI_API_KEY") or "").strip()
    gem, models = P.Gemini(key), V.load_cfg()["models"]["text"]
    models = [models] if isinstance(models, str) else list(models)
    part = {"inline_data": {"mime_type": mime, "data": base64.b64encode(data).decode()}}

    def call(m):
        res = gem._post(m, {"contents": [{"role": "user", "parts": [part, {"text": prompt}]}],
                            "generationConfig": {"responseMimeType": "application/json", "temperature": 0.3}}, timeout=timeout)
        txt = "".join(x.get("text", "") for x in res["candidates"][0]["content"]["parts"] if not x.get("thought"))
        if not txt.strip():
            raise RuntimeError("model trả về rỗng")
        out = json.loads(re.sub(r"^```(?:json)?|```$", "", txt.strip(), flags=re.M))
        if isinstance(out, list):
            out = next((x for x in out if isinstance(x, dict)), {"items": out})
        return P.nodash(out)
    return gem._try_models(models, call)
