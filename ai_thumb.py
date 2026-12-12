"""Trọng 12/12: vẽ ảnh nền cho ảnh bìa bằng AI (Gemini kèm ảnh nhân vật mẫu, rồi tới chuỗi nguồn free của ai_image.py).
Dùng: python ai_thumb.py <file_prompts.json> <ảnh_mẫu hoặc ""> <thư_mục_ra>
file_prompts.json: danh sách {"name": "...", "prompt": "..."}. Mỗi prompt ra <thư_mục_ra>/<name>.png.
Chỉ vẽ ảnh, không đăng gì."""
import base64
import json
import os
import sys
from pathlib import Path

import ai_image as AI
import insight_lab as L
import podcast as P


def gemini_ref(gem, models: list[str], prompt: str, ref: bytes | None) -> bytes | None:
    parts = [{"text": prompt}]
    if ref:
        mime = "image/png" if ref[:4] == b"\x89PNG" else "image/jpeg"
        parts.append({"inline_data": {"mime_type": mime, "data": base64.b64encode(ref).decode()}})
    for m in models:
        for cfg in ({"responseModalities": ["IMAGE", "TEXT"], "imageConfig": {"aspectRatio": "16:9"}},
                    {"responseModalities": ["IMAGE", "TEXT"]}):
            try:
                data = gem._post(m, {"contents": [{"role": "user", "parts": parts}], "generationConfig": cfg}, timeout=180)
            except Exception as ex:
                print(f"   ! {m}: {str(ex)[:160]}", flush=True)
                continue
            for c in data.get("candidates") or []:
                for p in (c.get("content") or {}).get("parts") or []:
                    blob = p.get("inline_data") or p.get("inlineData")
                    if blob and blob.get("data"):
                        print(f"   ✓ vẽ bằng {m}", flush=True)
                        return base64.b64decode(blob["data"])
            print(f"   ! {m} không trả ảnh", flush=True)
    return None


def main():
    jobs = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    ref = Path(sys.argv[2]).read_bytes() if len(sys.argv) > 2 and sys.argv[2] else None
    out = Path(sys.argv[3] if len(sys.argv) > 3 else "scripts/posts/thumbs/drafts")
    out.mkdir(parents=True, exist_ok=True)
    gem = P.Gemini(os.getenv("GEMINI_API_KEY", ""))
    models = L._image_models(gem, {})
    print("Model ảnh Gemini:", models, flush=True)
    ok = 0
    for j in jobs:
        print(f"== {j['name']}", flush=True)
        raw, src = gemini_ref(gem, models, j["prompt"], ref), "gemini"
        if not AI._is_image(raw):
            got = AI.generate(j["prompt"], ref=ref, cfg={})
            raw, src = (got if got else (None, ""))
        if AI._is_image(raw):
            (out / f"{j['name']}.png").write_bytes(raw)
            print(f"   ✓ lưu {j['name']}.png (nguồn {src})", flush=True)
            ok += 1
        else:
            print(f"   ✗ không vẽ được {j['name']}", flush=True)
    if not ok:
        sys.exit("Không vẽ được ảnh nào")


if __name__ == "__main__":
    main()
