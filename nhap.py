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


# Trường KHÔNG ảnh hưởng hình và giọng: sửa sau bản nháp vẫn giữ khung nháp (10/12)
NON_VISUAL_KEYS = {"seo_tags", "seo_description", "seo_takeaways", "hashtags", "highlight", "pinned_comment", "description",
                   "music_level", "outro_love"}   # 15/12: độ to nhạc nền không đổi hình, không bắt duyệt lại bảng


def _legacy_fingerprint(script: str | Path) -> str:
    return hashlib.sha1(Path(script).read_bytes()).hexdigest()[:16]


def fingerprint(script: str | Path) -> str:
    """Dấu của kịch bản: sửa lời hoặc trường ảnh hưởng hình thì dấu đổi, khung nháp cũ không dùng được nữa.
    10/12: bỏ qua các trường SEO (thêm thẻ, mô tả sau bản nháp không bắt đạo diễn lại)."""
    try:
        d = json.loads(Path(script).read_text(encoding="utf-8"))
    except Exception:
        return _legacy_fingerprint(script)
    if not isinstance(d, dict):
        return _legacy_fingerprint(script)
    core = {k: v for k, v in d.items() if k not in NON_VISUAL_KEYS}
    return "v2" + hashlib.sha1(json.dumps(core, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:14]


def save(script: str | Path, out_dir: Path, visual: str = "") -> Path | None:
    """Chép khung hình bản nháp (hinh-long.json, hinh-short*.json, hinh.json) vào drafts/<tên>/."""
    files = sorted(out_dir.glob("hinh-*.json"))
    if not files and (out_dir / "hinh.json").exists():
        files = [out_dir / "hinh.json"]
    if not files:
        return None
    d = folder(script)
    d.mkdir(parents=True, exist_ok=True)
    # 10/12: chỉ thay khung CÙNG loại. Trước đây chạy nháp short (sau nháp video dài) xoá luôn hinh-long.json,
    # bản chính video dài phải đạo diễn lại, lệch bản Trọng đã duyệt.
    kinds = {("short" if f.name.startswith("hinh-short") else f.name) for f in files}
    for old in d.glob("*.json"):
        k = "short" if old.name.startswith("hinh-short") else old.name
        if k in kinds or old.name == "meta.json":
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
    if meta.get("fingerprint") not in (fingerprint(script), _legacy_fingerprint(script)):   # nhận cả dấu kiểu cũ trước 10/12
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
