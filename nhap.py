"""Bản nháp giọng free trước khi đốt lượt Gemini (Trọng duyệt 07/12/2026).

Cách chạy (workflow dialogue-render.yml, đẩy file render-requests/dung.json):
  1. Nháp:  {"script": "scripts/x.json", "visual": "long", "draft": true, "note": "..."}
     Đọc bằng giọng free VieNeu (không tốn lượt Gemini), đạo diễn + chấm khung như thường,
     gửi Telegram, rồi lưu khung hình vào drafts/<tên kịch bản>/ trên main.
  2. Trọng xem bản nháp, chê chỗ nào thì sửa kịch bản rồi chạy nháp lại (không sửa lời thì dùng lại khung cũ,
     thêm "fresh": true để đạo diễn lại).
  3. Duyệt: bỏ "draft" (hoặc "draft": false). Bản chính đọc giọng Gemini trên ĐÚNG khung hình
     của bản nháp, không đạo diễn lại. Muốn đạo diễn lại từ đầu thì thêm "fresh": true.

Sửa lời kịch bản sau khi nháp thì khung cũ lệch lời: máy tự bỏ khung nháp và báo (stale).
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

DRAFT_VOICE = "vieneu:Hải Đăng"
ROOT = Path(__file__).resolve().parent / "drafts"


def folder(script: str | Path) -> Path:
    return ROOT / Path(script).stem


def fingerprint(script: str | Path) -> str:
    """Dấu của kịch bản: sửa lời thì dấu đổi, khung nháp cũ không dùng được nữa."""
    return hashlib.sha1(Path(script).read_bytes()).hexdigest()[:16]


def save(script: str | Path, out_dir: Path, visual: str = "") -> Path | None:
    """Chép khung hình bản nháp (hinh-long.json, hinh-short*.json, hinh.json) vào drafts/<tên>/."""
    files = sorted(out_dir.glob("hinh-*.json"))
    if not files and (out_dir / "hinh.json").exists():
        files = [out_dir / "hinh.json"]
    if not files:
        return None
    d = folder(script)
    d.mkdir(parents=True, exist_ok=True)
    for old in d.glob("*.json"):
        old.unlink()
    for f in files:
        (d / f.name).write_text(f.read_text(encoding="utf-8"), encoding="utf-8")
    (d / "meta.json").write_text(json.dumps({"script": str(script), "fingerprint": fingerprint(script),
                                             "visual": visual}, ensure_ascii=False, indent=1), encoding="utf-8")
    return d


def load(script: str | Path) -> tuple[dict | None, str]:
    """(preset, lý do). preset = {"lines":..., "marks":..., "shorts": {"1": story, ...}, "dialog": story}
    hoặc None nếu chưa có nháp / kịch bản đã sửa sau khi nháp."""
    d = folder(script)
    meta_f = d / "meta.json"
    if not meta_f.exists():
        return None, "chưa có bản nháp"
    meta = json.loads(meta_f.read_text(encoding="utf-8"))
    if meta.get("fingerprint") != fingerprint(script):
        return None, "kịch bản đã sửa sau bản nháp, khung nháp cũ bỏ, đạo diễn lại"
    preset: dict = {}
    if (d / "hinh-long.json").exists():
        preset.update(json.loads((d / "hinh-long.json").read_text(encoding="utf-8")))
    shorts = {f.stem.replace("hinh-short", ""): json.loads(f.read_text(encoding="utf-8"))
              for f in sorted(d.glob("hinh-short*.json"))}
    if shorts:
        preset["shorts"] = shorts
    if (d / "hinh.json").exists():
        preset["dialog"] = json.loads((d / "hinh.json").read_text(encoding="utf-8"))
    return (preset or None), "dùng khung bản nháp đã duyệt"
