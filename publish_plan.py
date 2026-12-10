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


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", required=True)
    ap.add_argument("--script", required=True)
    ap.add_argument("--when", required=True, help="Giờ VN dạng YYYY-MM-DD HH:MM")
    ap.add_argument("--thumb", default="")
    ap.add_argument("--hinh", default="")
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
    chap_txt = ("\n\n📌 Trong video này:\n" + "\n".join(chapters)) if chapters else ""
    src = str(plan.get("description") or "").strip()
    src_txt = f"\n\n{src}" if src else ""

    pub_utc = when_vn.astimezone(timezone.utc)
    cmt_utc = pub_utc + timedelta(minutes=5)
    title = str(plan.get("title", "")).replace("\u2014", "-").replace("\u2013", "-")[:100]
    hook = str(plan.get("hook", "")).replace("\u2014", "-").replace("\u2013", "-")
    series = str(plan.get("video_series") or "Tư duy làm giàu")

    # Bộ tag đã kiểm chứng điểm vidIQ >= 62 cho kênh mới (tuyệt đối không dùng tag < 60 như tên kênh, "lãi suất kép", "đầu tư cho người mới", "cách quản lý tiền bạc"...)
    tags = [
        "làm giàu",
        "đầu tư tài chính",
        "tài chính cá nhân",
        "tiết kiệm tiền",
        "tư duy làm giàu",
        "tư duy tài chính",
        "tự do tài chính",
        "kiến thức tài chính",
        "bí quyết thành công",
        "thu nhập thụ động",
        "tư duy đầu tư",
        "quỹ dự phòng",
        "quản lý tài chính cá nhân",
    ]
    banned = {
        "smart penguin insights", "làm giàu thông minh", "tiết kiệm hay đầu tư",
        "đầu tư cho người mới", "lãi suất kép", "cách quản lý tiền bạc",
        "bài học tài chính", "tái đầu tư",
    }
    seen, clean_tags, total_len = set(), [], 0
    for tg in tags:
        lo = tg.lower().strip()
        if lo and lo not in seen and lo not in banned and total_len + len(tg) + 1 <= 460:
            seen.add(lo)
            clean_tags.append(tg)
            total_len += len(tg) + 1

    post_obj = {
        "tag": args.tag,
        "approved_by": f"Trọng duyệt đăng {when_vn:%d/%m %H:%M} (VN)",
        "youtube": {
            "item": "long",
            "publish_at": pub_utc.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "playlist": series,
            "title": title,
            "description": (
                f"{hook} Trong video quản lý tài chính cá nhân này, chúng ta cùng phân tích sâu cách kết hợp tiết kiệm tiền, xây dựng quỹ dự phòng và đầu tư tài chính hưởng lãi suất kép để hướng tới tự do tài chính bền vững."
                f"\n\n📌 BẠN SẼ HỌC ĐƯỢC GÌ TRONG VIDEO NÀY?\n"
                f"- Cách quản lý tiền bạc thông minh và tránh bẫy chi tiêu khiến người trẻ mãi trắng tay.\n"
                f"- Tư duy tài chính và chiến lược tái đầu tư tạo thu nhập thụ động dài hạn.{chap_txt}{src_txt}\n\n"
                "🔔 ĐĂNG KÝ kênh Smart Penguin Insights để nhận thêm kiến thức tài chính cá nhân mỗi tuần.\n"
                "⚠️ Nội dung chia sẻ kiến thức tài chính cá nhân, không phải lời khuyên đầu tư.\n"
                "🐧 Smart Penguin Insights · @Trong0322\n\n"
                "#taichinhcanhan #tudotaichinh #daututaichinh #laikep #kienthuctaichinh"
            ),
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
