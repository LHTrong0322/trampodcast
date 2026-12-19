"""Tạo ảnh AI cho Smart Penguin Insights, chỉ dùng nguồn free hoặc có sẵn trong gói (Trọng chốt 02/12).

Thứ tự thử (đổi được ở sources.yaml, insight.image_providers / insight.mascot_providers):
  cloudflare : Cloudflare Workers AI, free 10,000 neurons/ngày. Cần CLOUDFLARE_ACCOUNT_ID + CLOUDFLARE_API_TOKEN.
               Ảnh thường: flux-1-schnell. Ảnh có mascot: flux-2-klein-9b, gửi kèm ảnh penguin làm mẫu.
  codex      : Codex CLI đăng nhập bằng gói ChatGPT Plus (gpt-image-2). Cần secret CODEX_AUTH_JSON
               (nội dung file ~/.codex/auth.json). Tính vào quota Codex của gói Plus.
  vercel     : Vercel AI Gateway, $5 free mỗi 30 ngày. Cần AI_GATEWAY_API_KEY.
  gemini     : Gemini (key có sẵn). Free tier thường không có quota ảnh, để cuối cùng.

Nguồn nào thiếu key, hết lượt hay lỗi thì bỏ qua, thử nguồn sau. Tất cả đều lỗi thì trả None, không làm hỏng lượt dựng.
Không bao giờ in key ra log.
"""
from __future__ import annotations

import base64
import io
import json
import os
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

import requests

DEFAULT_PROVIDERS = ["cloudflare", "codex", "vercel", "gemini"]
DEFAULT_MASCOT_PROVIDERS = ["codex", "vercel", "cloudflare"]
VERCEL_MODELS = ["spacexai/grok-imagine-image", "xai/grok-imagine-image", "bfl/flux-2-pro"]
CF_BASE = "https://api.cloudflare.com/client/v4/accounts/{acc}/ai/run/"
_DEAD: set[str] = set()   # nguồn đã hết lượt / sai key trong lượt chạy này: không gọi lại
_USED = {"count": 0}


def _log(msg: str):
    print(msg, flush=True)


def _is_image(b: bytes | None) -> bool:
    if not b or len(b) < 64:
        return False
    try:
        from PIL import Image
        Image.open(io.BytesIO(b)).verify()
        return True
    except Exception:
        return False


# ---------------- Cloudflare Workers AI ----------------
def cloudflare(prompt: str, ref: bytes | None = None, size: tuple[int, int] = (1344, 768)) -> bytes | None:
    acc, tok = os.getenv("CLOUDFLARE_ACCOUNT_ID", "").strip(), os.getenv("CLOUDFLARE_API_TOKEN", "").strip()
    if not acc or not tok:
        return None
    h = {"Authorization": f"Bearer {tok}"}
    base = CF_BASE.format(acc=acc)
    if ref is not None:   # flux-2-klein: nhận ảnh mẫu (multipart), giữ đúng nhân vật
        form = {"prompt": (None, prompt), "width": (None, str(size[0])), "height": (None, str(size[1])),
                "input_image_0": ("ref.png", ref, "image/png")}
        r = requests.post(base + "@cf/black-forest-labs/flux-2-klein-9b", headers=h, files=form, timeout=180)
    else:
        r = requests.post(base + "@cf/black-forest-labs/flux-1-schnell", headers=h,
                          json={"prompt": prompt[:2000], "steps": 8}, timeout=180)
    if r.status_code in (401, 403, 429):
        raise PermissionError(f"cloudflare {r.status_code}")
    if not r.ok:
        raise RuntimeError(f"cloudflare {r.status_code}: {r.text[:160]}")
    data = r.json() if "json" in r.headers.get("content-type", "") else None
    if data is None:
        return r.content
    img = (data.get("result") or {}).get("image") or data.get("image")
    return base64.b64decode(img) if img else None


# ---------------- Codex CLI (gói ChatGPT Plus) ----------------
def _codex_ready() -> bool:
    raw = os.getenv("CODEX_AUTH_JSON", "").strip()
    if not raw or not shutil.which("codex"):
        return False
    home = Path.home() / ".codex"
    home.mkdir(exist_ok=True)
    auth = home / "auth.json"
    if not auth.exists():
        auth.write_text(raw, encoding="utf-8")
        auth.chmod(0o600)
    return True


def codex(prompt: str, ref: bytes | None = None, size: tuple[int, int] = (1536, 1024)) -> bytes | None:
    if not _codex_ready():
        return None
    work = Path(tempfile.mkdtemp(prefix="codex-img-"))
    out = work / "out.png"
    args = ["codex", "exec", "--enable", "image_generation", "--skip-git-repo-check", "-s", "workspace-write", "-C", str(work)]
    if ref is not None:
        (work / "ref.png").write_bytes(ref)
        args += ["-i", str(work / "ref.png")]
    ask = (f"Generate ONE image with your image generation tool, landscape {size[0]}x{size[1]}. "
           + ("Keep the character in the attached reference image exactly the same (same face, bandana, sunglasses, coat). " if ref else "")
           + f"Image description: {prompt}\nSave the final image as {out}. Do nothing else.")
    t0 = time.time()
    # "--": nếu không có, cờ -i (ảnh mẫu) nuốt luôn câu lệnh vẽ thành tên ảnh thứ hai, Codex thoát mà không vẽ
    subprocess.run(args + ["--", ask], capture_output=True, text=True, timeout=600)
    if out.exists() and _is_image(out.read_bytes()):
        return out.read_bytes()
    # công cụ ảnh có thể lưu chỗ khác: lấy ảnh mới nhất tạo sau lúc gọi
    cands = [p for d in (work, Path.home() / ".codex") for p in d.rglob("*")
             if p.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp") and p.stat().st_mtime >= t0 and p.name != "ref.png"]
    cands.sort(key=lambda p: p.stat().st_mtime)
    return cands[-1].read_bytes() if cands else None


def codex_text(prompt: str, timeout: int = 600) -> str:
    """Trọng 03/12: dùng gói ChatGPT Plus để VIẾT chữ (dự phòng sau Claude, trước Gemini). Rỗng nếu không dùng được."""
    if not (_codex_ready() or (shutil.which("codex") and (Path.home() / ".codex" / "auth.json").exists())):
        return ""
    work = Path(tempfile.mkdtemp(prefix="codex-txt-"))
    last = work / "last.txt"
    r = subprocess.run(["codex", "exec", "--skip-git-repo-check", "-c", 'approval_policy="never"', "-s", "read-only", "-C", str(work), "-o", str(last), "--", prompt],
                       capture_output=True, text=True, timeout=timeout, stdin=subprocess.DEVNULL)
    txt = last.read_text(encoding="utf-8") if last.exists() else ""
    if not txt.strip():
        txt = r.stdout or ""
    if not txt.strip() and r.stderr:
        _log(f"   ! codex_text stderr: {r.stderr[:250]}")
    return txt


# ---------------- Vercel AI Gateway ----------------
def vercel(prompt: str, ref: bytes | None = None, size: tuple[int, int] = (1536, 1024)) -> bytes | None:
    key = os.getenv("AI_GATEWAY_API_KEY", "").strip()
    if not key:
        return None
    h = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
    for m in VERCEL_MODELS:
        if ref is not None:
            body = {"model": m, "prompt": prompt, "images": [{"image_url": "data:image/png;base64," + base64.b64encode(ref).decode()}]}
            url = "https://ai-gateway.vercel.sh/v1/images/edits"
        else:
            body = {"model": m, "prompt": prompt, "n": 1, "response_format": "b64_json"}
            url = "https://ai-gateway.vercel.sh/v1/images/generations"
        r = requests.post(url, headers=h, json=body, timeout=240)
        if r.status_code in (401, 402, 403):
            raise PermissionError(f"vercel {r.status_code}")
        if not r.ok:
            continue   # model không có trong gói free: thử model sau
        for d in r.json().get("data") or []:
            if d.get("b64_json"):
                return base64.b64decode(d["b64_json"])
            if d.get("url"):
                return requests.get(d["url"], timeout=60).content
    return None


PROVIDERS = {"cloudflare": cloudflare, "codex": codex, "vercel": vercel}


def generate(prompt: str, ref: bytes | None = None, cfg: dict | None = None, gemini_fn=None) -> tuple[bytes, str] | None:
    """Tạo 1 ảnh. Trả (ảnh, tên nguồn) hoặc None. ref = ảnh mẫu nhân vật (mascot)."""
    ic = (cfg or {}).get("insight") or {}
    cap = int(ic.get("max_ai_images", 8))
    if _USED["count"] >= cap:
        _log(f"   ! đã tạo {cap} ảnh AI trong lượt này (insight.max_ai_images), thôi")
        return None
    order = list(ic.get("mascot_providers" if ref is not None else "image_providers")
                 or (DEFAULT_MASCOT_PROVIDERS if ref is not None else DEFAULT_PROVIDERS))
    try:   # Trọng 19/12: soát và nâng cấp prompt trước khi gửi (prompt_review.py, không gọi AI; tắt: PROMPT_REVIEW=0)
        import prompt_review as PR
        prompt = PR.upgrade_image(prompt, {"kind": (cfg or {}).get("prompt_kind"), "locked": ref is not None},
                                   tag="ai_image")
    except Exception as ex:
        _log(f"   ! soát prompt bỏ qua: {str(ex)[:120]}")
    for name in order:
        if name in _DEAD:
            continue
        try:
            if name == "gemini":
                raw = gemini_fn(prompt) if gemini_fn and ref is None else None
            elif name in PROVIDERS:
                raw = PROVIDERS[name](prompt, ref)
            else:
                continue
        except PermissionError as ex:
            _log(f"   ! ảnh AI {name}: hết lượt hoặc sai key ({ex}), bỏ nguồn này")
            _DEAD.add(name)
            continue
        except Exception as ex:
            _log(f"   ! ảnh AI {name} lỗi: {str(ex)[:160]}")
            continue
        if _is_image(raw):
            _USED["count"] += 1
            return raw, name
    return None


CREDIT = {"cloudflare": "Cloudflare Workers AI (FLUX)", "codex": "OpenAI gpt-image-2", "vercel": "Vercel AI Gateway",
          "gemini": "Google Gemini"}


def credit(name: str) -> str:
    return f"Ảnh minh hoạ tạo bằng AI ({CREDIT.get(name, name)})"


def reset():
    _DEAD.clear()
    _USED["count"] = 0


if __name__ == "__main__":   # thử nhanh: python ai_image.py "a penguin reading a chart"
    import sys
    r = generate(sys.argv[1] if len(sys.argv) > 1 else "a cute penguin looking at a crypto price chart, flat illustration")
    if r:
        Path("ai_test.png").write_bytes(r[0])
        print(json.dumps({"ok": True, "provider": r[1]}))
    else:
        print(json.dumps({"ok": False}))
