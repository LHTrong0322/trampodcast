"""Chuẩn bị gói SEO + kiểm tra trùng lịch + tính Chapters thực tế từ video đã cắt.

Chỉ chạy khi Trọng đã duyệt video và ra lệnh lên lịch:
  python publish_plan.py --tag tiet-kiem-dau-tu-0912 --script scripts/tiet-kiem-dau-tu-approved.json --when "2026-12-10 19:30" --video out/video.mp4
"""
from __future__ import annotations

import argparse
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path


def check_schedule_conflicts(when_vn: datetime, posts_dir: Path = Path("scripts/posts")) -> list[str]:
    """Kiểm tra các bài đã đặt lịch xem có bài nào trùng trong vòng +/- 2 tiếng giờ VN không."""
    conflicts = []
    target_utc = when_vn.astimezone(timezone.utc)
    for p in sorted(posts_dir.glob("*.json")):
        if p.name.endswith(".state.json"):
            continue
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            continue
        yt = d.get("youtube") or {}
        pub = yt.get("publish_at")
        if not pub:
            continue
        dt = datetime.fromisoformat(pub.replace("Z", "+00:00"))
        if abs((dt - target_utc).total_seconds()) < 7200:
            vn_str = dt.astimezone(timezone(timedelta(hours=7))).strftime("%d/%m %H:%M")
            conflicts.append(f"{p.name} ({vn_str} VN: {yt.get('title', '')[:40]})")
    return conflicts


def build_chapters(hinh_long: Path | None, duration_sec: float | None = None) -> list[str]:
    """Lấy danh sách mốc chương từ marks trong hinh-long.json (ước tính tỉ lệ nếu chưa có Whisper)."""
    if not hinh_long or not hinh_long.exists():
        return []
    d = json.loads(hinh_long.read_text(encoding="utf-8"))
    lines = d.get("lines") or []
    marks = d.get("marks") or []
    if not lines or not marks:
        return []
    total_chars = sum(len(str(x.get("text", ""))) for x in lines) or 1
    total_sec = duration_sec or max(60.0, total_chars / 14.0)
    out = ["00:00 Mở đầu"]
    acc = 0
    mark_map = {int(k): str(n) for k, n in marks}
    for idx, x in enumerate(lines):
        if idx in mark_map and idx > 0:
            sec = int(total_sec * (acc / total_chars))
            out.append(f"{sec // 60:02d}:{sec % 60:02d} {mark_map[idx]}")
        acc += len(str(x.get("text", "")))
    return out


# Bộ tag "xanh" vidIQ >= 62 điểm cho kênh mới (AG kiểm 10/12). Dùng làm LỚP CHUNG, đứng SAU thẻ riêng của video.
GREEN_TAGS = [
    "làm giàu", "đầu tư tài chính", "tài chính cá nhân", "tiết kiệm tiền", "tư duy làm giàu", "tư duy tài chính",
    "tự do tài chính", "kiến thức tài chính", "bí quyết thành công", "thu nhập thụ động", "tư duy đầu tư",
    "quỹ dự phòng", "quản lý tài chính cá nhân",
]
# Tag điểm thấp (< 60) đã đo: luật Trọng 07/12 "mọi thẻ, kể cả lớp 1, phải từ 60 điểm", nên loại ở MỌI lớp.
WEAK_TAGS = {
    "smart penguin insights", "làm giàu thông minh", "tiết kiệm hay đầu tư", "đầu tư cho người mới", "lãi suất kép",
    "cách quản lý tiền bạc", "bài học tài chính", "tái đầu tư",
}
TAG_CHARS = 460
MAX_TAGS = 15


def build_tags(plan: dict) -> list[str]:
    """Thẻ 3 lớp (Trọng 07/12 + DIEM-CAN-REVIEW B1, 10/12): lớp 1 thẻ riêng đúng chủ đề video (seo_tags trong kịch bản,
    AI đóng gói SEO tự kiểm từ 60 điểm vidIQ), lớp 2 và 3 lấy từ bộ tag xanh. Tag đã đo dưới 60 bị loại ở mọi lớp."""
    own = [str(t).strip() for t in (plan.get("seo_tags") or []) if str(t).strip()]
    seen, out, total = set(), [], 0
    for tg, layer in [(t, "own") for t in own] + [(t, "green") for t in GREEN_TAGS]:
        lo = tg.lower()
        if lo in seen or lo in WEAK_TAGS:
            continue
        if len(out) >= MAX_TAGS or total + len(tg) + 1 > TAG_CHARS:
            break
        seen.add(lo)
        out.append(tg)
        total += len(tg) + 1
    return out


def _clean(t: str) -> str:
    return str(t or "").replace("\u2014", ",").replace("\u2013", ",").strip()


# Trọng chốt lại 10/12 (sau phản biện của AG): thêm 1 dòng miễn trừ NHỎ ở cuối mô tả. Vẫn KHÔNG đọc lên trong video.
DISCLAIMER_LINE = "Nội dung chia sẻ kiến thức, không phải lời khuyên đầu tư."


def build_description(plan: dict, chapters: list[str]) -> str:
    """Mô tả YouTube theo TỪNG video (trước 10/12 bị viết cứng nội dung video tiết kiệm cho mọi video).
    Kịch bản có seo_description / seo_takeaways / hashtags thì dùng; thiếu thì lấy hook, mô tả, tiêu đề các phần.
    Luật 16/12: seo_description viết giàu ngữ cảnh tự nhiên như train cho Gemini bên YouTube phân phối rộng nhất.
    Cuối mô tả có 1 dòng miễn trừ nhỏ (DISCLAIMER_LINE), không đọc lên trong video."""
    lead = _clean(plan.get("seo_description")) or " ".join(x for x in (_clean(plan.get("hook")), _clean(plan.get("description"))) if x)
    takeaways = [_clean(x) for x in (plan.get("seo_takeaways") or []) if _clean(x)] or \
        [_clean(s.get("heading")) for s in plan.get("sections") or [] if isinstance(s, dict) and _clean(s.get("heading"))]
    tags = [h if str(h).startswith("#") else "#" + str(h) for h in (plan.get("hashtags") or [])] or \
        ["#taichinhcanhan", "#kienthuctaichinh", "#smartpenguin"]
    parts = [lead]
    if takeaways:
        parts.append("📌 BẠN SẼ HỌC ĐƯỢC GÌ TRONG VIDEO NÀY?\n" + "\n".join(f"- {x}" for x in takeaways[:6]))
    if chapters:
        parts.append("⏱ MỤC LỤC VIDEO:\n" + "\n".join(chapters))
    parts.append("🔔 ĐĂNG KÝ kênh Smart Penguin Insights để nhận thêm kiến thức đầu tư dễ hiểu mỗi tuần.\n"
                 "🐧 Smart Penguin Insights · @Trong0322")
    parts.append(" ".join(tags[:5]))
    body = "\n\n".join(p for p in parts if p)
    return body[:4900 - len(DISCLAIMER_LINE) - 2] + "\n\n" + DISCLAIMER_LINE


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", required=True)
    ap.add_argument("--script", required=True)
    ap.add_argument("--when", required=True, help="Giờ VN dạng YYYY-MM-DD HH:MM")
    ap.add_argument("--thumb", default="")
    ap.add_argument("--hinh", default="")
    ap.add_argument("--chapters", default="", help="15/12: file chapters.txt của video dựng theo bảng phân cảnh tay (board_long.py)")
    args = ap.parse_args()

    vn = timezone(timedelta(hours=7))
    when_vn = datetime.strptime(args.when, "%Y-%m-%d %H:%M").replace(tzinfo=vn)
    conflicts = check_schedule_conflicts(when_vn)
    if conflicts:
        print("CẢNH BÁO TRÙNG LỊCH:")
        for c in conflicts:
            print(" -", c)

    plan = json.loads(Path(args.script).read_text(encoding="utf-8"))
    chapters = build_chapters(Path(args.hinh)) if args.hinh else []
    if args.chapters:   # mốc chương đo theo giọng thật (chính xác hơn ước theo độ dài chữ)
        chapters = [x.strip() for x in Path(args.chapters).read_text(encoding="utf-8").splitlines() if x.strip()]

    pub_utc = when_vn.astimezone(timezone.utc)
    cmt_utc = pub_utc + timedelta(minutes=5)
    title = _clean(plan.get("title"))[:100]
    series = str(plan.get("video_series") or "Tư duy làm giàu")

    clean_tags = build_tags(plan)
    if not plan.get("seo_tags"):
        print("NHẮC: kịch bản chưa có seo_tags (3 đến 5 thẻ riêng đúng chủ đề), thẻ chỉ còn lớp chung.")

    post_obj = {
        "tag": args.tag,
        "approved_by": f"Trọng duyệt đăng {when_vn:%d/%m %H:%M} (VN)",
        "youtube": {
            "item": "long",
            "publish_at": pub_utc.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "playlist": series,
            "title": title,
            "description": build_description(plan, chapters),
            "tags": clean_tags,
            "thumb": args.thumb or f"scripts/posts/thumbs/{args.tag}.jpg",
            "comment_at": cmt_utc.strftime("%Y-%m-%dT%H:%M:%SZ"),
        },
    }
    out = Path("scripts/posts") / f"{args.tag}.json"
    out.write_text(json.dumps(post_obj, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("Đã tạo file lịch:", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
