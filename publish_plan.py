"""Chuẩn bị gói SEO + kiểm tra trùng lịch + tính Chapters thực tế từ video đã cắt.

Chỉ chạy khi Trọng đã duyệt video và ra lệnh lên lịch:
  python publish_plan.py --tag tiet-kiem-dau-tu-0912 --script scripts/tiet-kiem-dau-tu-approved.json --when "2026-12-10 19:30" --video out/video.mp4
"""
from __future__ import annotations

import argparse
import json
import re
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
    "tài chính cá nhân", "tiết kiệm tiền", "quản lý chi tiêu cá nhân", "quản lý chi tiêu", "đầu tư tài chính",
    "tư duy làm giàu", "tư duy tài chính", "tự do tài chính", "kiến thức tài chính", "bí quyết thành công",
    "thu nhập thụ động", "tư duy đầu tư", "quỹ dự phòng", "quản lý tài chính cá nhân", "làm giàu",
]
# Tag điểm thấp (< 60) đã đo: luật Trọng 07/12 "mọi thẻ, kể cả lớp 1, phải từ 60 điểm", nên loại ở MỌI lớp.
WEAK_TAGS = {
    "smart penguin insights", "làm giàu thông minh", "tiết kiệm hay đầu tư", "đầu tư cho người mới", "lãi suất kép",
    "cách quản lý tiền bạc", "bài học tài chính", "tái đầu tư",
}
NOISE_WORDS = {"remix", "karaoke", "fo4", "fifa", "iphone", "pin", "trái tim", "bánh hoa cuốn"}
TAG_CHARS = 460
MAX_TAGS = 15


def yt_suggest(query: str, limit: int = 6) -> list[str]:
    """Quét gợi ý tìm kiếm YouTube VN (hl=vi&gl=VN) để lấy cụm từ thật người dùng đang gõ."""
    import urllib.parse, urllib.request
    q = str(query or "").strip()
    if not q:
        return []
    url = "https://suggestqueries.google.com/complete/search?client=youtube&ds=yt&hl=vi&gl=VN&q=" + urllib.parse.quote(q)
    try:
        raw = urllib.request.urlopen(url, timeout=6).read().decode("utf-8", "ignore")
        m = re.search(r"\[.*\]", raw)
        if not m:
            return []
        data = json.loads(m.group(0))
        return [str(x[0]).strip() for x in data[1][:limit] if x and str(x[0]).strip()] if len(data) > 1 else []
    except Exception:
        return []


def suggest_tags(plan: dict, fetch=yt_suggest) -> list[str]:
    """Quét YouTube Suggest từ seo_tags/title, chỉ giữ cụm ngắn (2 đến 4 chữ, <= 28 ký tự) có lượng tìm cao,
    tự lọc cụm nhiễu và WEAK_TAGS."""
    seeds = [str(t).strip() for t in (plan.get("seo_tags") or [])[:3] if str(t).strip()]
    if not seeds and plan.get("title"):
        seeds = [" ".join(str(plan["title"]).split()[:4])]
    out, seen = [], set()
    for seed in seeds:
        for cand in fetch(seed):
            lo = cand.lower()
            if lo in seen or lo in WEAK_TAGS or len(cand) > 28 or len(cand.split()) > 4:
                continue
            if any(w in lo for w in NOISE_WORDS):
                continue
            seen.add(lo)
            out.append(cand)
    return out


# Hư từ: cụm 2, 3 chữ cắt từ tiêu đề mà chứa chúng là mảnh câu, không phải từ khoá tìm kiếm (19/12)
EDGE_WORDS = {"hay", "và", "hoặc", "với", "của", "là", "thì", "mà", "cho", "để", "từ", "khi", "trong", "sự", "các",
              "những", "một", "đã", "đang", "sẽ", "có", "không", "nhưng", "nên", "vì", "bị", "được", "ở", "tới", "đến"}


def _tripled_from_title(plan: dict) -> list[str]:
    """Lấy tối đa 3 cụm ngắn (2 đến 3 chữ, <= 26 ký tự) nằm trên Tiêu đề và Mô tả để tránh tag dài điểm thấp."""
    title = _clean(plan.get("title")).lower()
    desc = " ".join(str(plan.get(k) or "") for k in ("seo_description", "description", "hook")).lower()
    if not title or not desc:
        return []
    out, seen = [], set()
    own = " | ".join(str(t).lower() for t in (plan.get("seo_tags") or []))
    for part in re.split(r"[:|,()\-–—]+", title):
        ws = [w for w in part.split() if len(w) > 1]
        for size in (3, 2):
            for i in range(max(0, len(ws) - size + 1)):
                cand = " ".join(ws[i:i + size])
                # 19/12 (bà Ba: máy ra thẻ "làm thuê hay", "thuê hay buôn"): cụm 2, 3 chữ có hư từ là mảnh câu, không phải
                # từ khoá người ta tìm; cụm đã nằm trong thẻ riêng thì thừa
                if any(w in EDGE_WORDS for w in cand.split()) or cand in own:
                    continue
                if len(cand) <= 26 and cand in desc and cand not in seen and cand not in WEAK_TAGS and not any(n in cand for n in NOISE_WORDS):
                    seen.add(cand); out.append(cand)
                    if len(out) >= 3:
                        return out
    return out


def build_tags(plan: dict, suggest: bool = False, fetch=yt_suggest) -> list[str]:
    """Thẻ 3 lớp (Trọng 07/12 + DIEM-CAN-REVIEW B1, 10/12): lớp 1 thẻ riêng đúng chủ đề video (seo_tags trong kịch bản,
    tự bổ sung tripled keywords từ Tiêu đề + Mô tả, tùy chọn quét YouTube Suggest khi suggest=True), lớp 2 và 3 lấy từ bộ tag xanh."""
    own = [str(t).strip() for t in (plan.get("seo_tags") or []) if str(t).strip()]
    own = own + _tripled_from_title(plan)
    if suggest:
        own = own + suggest_tags(plan, fetch=fetch)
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


# Trọng 16/12: bỏ dòng "không phải lời khuyên đầu tư" và bỏ dòng "Nguồn:" khỏi mô tả video.
DISCLAIMER_LINE = ""


def build_description(plan: dict, chapters: list[str]) -> str:
    """Mô tả YouTube theo TỪNG video (trước 10/12 bị viết cứng nội dung video tiết kiệm cho mọi video).
    Kịch bản có seo_description / seo_takeaways / hashtags thì dùng; thiếu thì lấy hook, mô tả, tiêu đề các phần.
    Luật 16/12: seo_description viết giàu ngữ cảnh tự nhiên như train cho Gemini bên YouTube phân phối rộng nhất."""
    lead = _clean(plan.get("seo_description")) or " ".join(x for x in (_clean(plan.get("hook")), _clean(plan.get("description"))) if x)
    takeaways = [_clean(x) for x in (plan.get("seo_takeaways") or []) if _clean(x)] or \
        [_clean(s.get("heading")) for s in plan.get("sections") or [] if isinstance(s, dict) and _clean(s.get("heading"))]
    tags = [h if str(h).startswith("#") else "#" + str(h) for h in (plan.get("hashtags") or [])] or \
        ["#taichinhcanhan", "#daututaichinh", "#tuduylamgiau"]
    parts = [lead]
    if takeaways:
        parts.append("📌 BẠN SẼ HỌC ĐƯỢC GÌ TRONG VIDEO NÀY?\n" + "\n".join(f"- {x}" for x in takeaways[:6]))
    if chapters:
        parts.append("⏱ MỤC LỤC VIDEO:\n" + "\n".join(chapters))
    parts.append("🔔 ĐĂNG KÝ kênh Smart Penguin Insights để nhận thêm kiến thức đầu tư dễ hiểu mỗi tuần.\n"
                 "🐧 Smart Penguin Insights · @Trong0322")
    parts.append(" ".join(tags[:3]))
    body = "\n\n".join(p for p in parts if p)
    return body[:4900]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", required=True)
    ap.add_argument("--script", required=True)
    ap.add_argument("--when", required=True, help="Giờ VN dạng YYYY-MM-DD HH:MM")
    ap.add_argument("--thumb", default="")
    ap.add_argument("--hinh", default="")
    ap.add_argument("--chapters", default="", help="15/12: file chapters.txt của video dựng theo bảng phân cảnh tay (board_long.py)")
    ap.add_argument("--suggest", action="store_true", help="Quét thêm cụm từ YouTube Suggest VN vào lớp thẻ riêng")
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

    clean_tags = build_tags(plan, suggest=args.suggest)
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
