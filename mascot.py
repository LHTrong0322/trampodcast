"""MC penguin của Smart Penguin Insights (Trọng chốt 02/12).

Thư viện tư thế nằm ở assets/mascot/: mỗi tư thế 1 file PNG nền trong suốt, tên file = tên tư thế (vd happy.png).
Thiếu tư thế nào thì dùng tư thế gần nghĩa, cuối cùng là neutral.png (cắt từ ảnh PFP).
Thêm tư thế mới: chỉ cần thả file PNG đúng tên vào assets/mascot/, không phải sửa code.
Hướng mặt: mặc định penguin nhìn sang TRÁI người xem. File nào nhìn sang phải thì ghi tên vào FACING_RIGHT trong manifest.json.
Tắt mascot: sources.yaml, insight.mascot: false.
"""
from __future__ import annotations

import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DIR = ROOT / "assets" / "mascot"

# tư thế thiếu thì lùi về tư thế gần nghĩa (theo thứ tự), cuối cùng là neutral
FALLBACK = {
    "happy": ["celebrate", "point"], "celebrate": ["happy"], "sad": ["shock", "think"], "shock": ["warn", "sad"],
    "think": ["explain"], "point": ["explain", "point_right"], "point_right": ["point"], "explain": ["point", "think"],
    "warn": ["shock", "point"], "wave": ["happy"], "moon": ["celebrate", "happy"], "rekt": ["sad", "shock"],
    "chart_up": ["happy", "point"], "chart_down": ["sad", "shock"], "coin": ["happy"], "money": ["coin", "happy"],
    "board": ["explain", "point"], "idea": ["think", "happy"], "cool": ["neutral"],
    "facepalm": ["sad", "shock"], "thumbs_up": ["happy", "point"], "shrug": ["think"], "angry": ["warn", "shock"],
    "sleepy": ["neutral"],
}
SCENE_MOOD = {"hook": "shock", "intro": "wave", "outro": "wave"}
_RULES = [   # lời đọc không có "mood" thì đoán theo từ khoá
    ("chart_down", r"\b(sập|dump|giảm sâu|bốc hơi|mất \d|lỗ|thanh lý|liquidat|crash)"),
    ("warn", r"\b(rủi ro|cảnh báo|cẩn thận|bẫy|scam|lừa)"),
    ("chart_up", r"\b(tăng mạnh|pump|x\d+|lập đỉnh|ath|bùng nổ)"),
    ("think", r"(\?|tại sao|vì sao|liệu)"),
    ("explain", r"\b(nghĩa là|tức là|hiểu đơn giản|ví dụ)"),
]


def _manifest() -> dict:
    try:
        return json.loads((DIR / "manifest.json").read_text(encoding="utf-8"))
    except Exception:
        return {}


def poses() -> dict[str, Path]:
    return {p.stem.lower(): p for p in DIR.glob("*.png") if p.stem.lower() != "reference"}


def enabled(cfg: dict | None) -> bool:
    ic = (cfg or {}).get("insight") or {}
    return ic.get("mascot", True) is not False and "neutral" in poses()


def resolve(mood: str | None) -> str:
    """Tên tư thế có thật gần nhất với mood."""
    have = poses()
    seen, queue = set(), [str(mood or "neutral").lower().strip()]
    while queue:
        m = queue.pop(0)
        if m in seen:
            continue
        seen.add(m)
        if m in have:
            return m
        queue += FALLBACK.get(m, [])
    return "neutral"


def guess_mood(text: str) -> str:
    t = (text or "").lower()
    for mood, rx in _RULES:
        if re.search(rx, t):
            return mood
    return "point"


def info(mood: str | None) -> dict:
    name = resolve(mood)
    right = {x.lower() for x in (_manifest().get("FACING_RIGHT") or [])}
    # mood = cảm xúc mong muốn (Remotion đổi kiểu chuyển động theo nó), src = tư thế có thật gần nhất
    return {"src": f"mascot/{name}.png", "mood": str(mood or "neutral").lower(), "facing": "right" if name in right else "left", "wave": resolve("wave")}


def attach(scenes: list[dict], plan: dict, cfg: dict | None) -> list[dict]:
    """Gắn tư thế MC cho từng cảnh (prop "mascot" mà Remotion đọc)."""
    if not enabled(cfg):
        return scenes
    secs = plan.get("sections") or []
    for sc in scenes:
        if sc.get("type") == "section":
            s = secs[sc["idx"] - 1] if 0 < sc.get("idx", 0) <= len(secs) else {}
            mood = s.get("mood") or guess_mood(s.get("narration", ""))
        else:
            mood = SCENE_MOOD.get(sc.get("type", ""), "neutral")
        sc["mascot"] = info(mood)
    return scenes


def copy_public(rd: Path):
    if DIR.exists():
        shutil.copytree(DIR, rd / "mascot", dirs_exist_ok=True)


def reference_bytes() -> bytes | None:
    """Ảnh mẫu nhân vật gửi cho AI vẽ cảnh kể chuyện."""
    p = DIR / "reference.png"
    return p.read_bytes() if p.exists() else None
