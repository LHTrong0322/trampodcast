"""Kế hoạch đăng 5 Short Gen Z Trung Quốc (genz-trung-quoc-2612, bot cố vấn Short đề xuất, Claude soát lại).
Trọng 26/12 17:21 (VN): sửa tiêu đề Short 2 ("98 người tranh 1 ghế công chức") và Short 4 ("81 năm lương mới mua nổi nhà ở Việt Nam");
17:21: "okay còn lại short oke tôi duyệt hết, hãy lên lịch như kế hoạch bình thường". Nối tiếp hàng chờ sau 16/01/2027, xen kẽ
ngày 1 Short (18:00) và ngày 2 Short (12:00 và 18:00). Video ở prerelease shorts-genz-trung-quoc-2612, bìa scripts/posts/thumbs/<tag>.jpg.
Chạy: python scripts/genz_shorts_plans.py
"""
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
TG = "https://t.me/SmartPanda0322"
VN = timezone(timedelta(hours=7))
APPROVED = "Trọng 26/12 17:21 (VN): duyệt 5 Short Gen Z (Short 2, 4 sửa tiêu đề theo lời Trọng), lên lịch xen kẽ ngày 1 và ngày 2 Short như cũ"
COMMON = ["gen z", "tài chính cá nhân", "kinh tế trung quốc", "kiến thức tài chính"]
REL = "shorts-genz-trung-quoc-2612"

S = [
    ("genz-trung-quoc-2612-s01", "genz-01-bo-me-tra-luong-9x16.mp4", (2027, 1, 17, 18),
     "Có bằng đại học, bố mẹ trả lương để ở nhà",
     "Ở Trung Quốc, có cử nhân được chính bố mẹ trả 8.000 tệ mỗi tháng để ở nhà nấu cơm, sửa wifi.\nTiền có, cơm có, nhưng 4 năm đại học để làm gì?\n\n#Shorts #genz #kinhte",
     ["con toàn thời gian", "gen z trung quốc", "thất nghiệp trung quốc", "cử nhân thất nghiệp", "bố mẹ trả lương"],
     "Ở Trung Quốc, có những cử nhân được chính bố mẹ trả 8.000 tệ mỗi tháng để ở nhà nấu cơm, lau nhà, sửa wifi 🐧 Họ làm đúng mọi điều người lớn dặn, vậy mà công việc tốt không bao giờ tới.",
     "Nếu là bạn, bạn có nhận lời làm con toàn thời gian không? Comment cho mình biết nhé 👇",
     ["#genz", "#kinhte", "#trungquoc"]),
    ("genz-trung-quoc-2612-s04", "genz-04-81-nam-mua-nha-9x16.mp4", (2027, 1, 18, 12),
     "81 năm lương mới mua nổi nhà ở Việt Nam",
     "Chung cư Hà Nội 128 triệu mỗi mét vuông, căn 70 mét vuông gần 9 tỷ.\nThu nhập bình quân 110 triệu một năm: khoảng 81 năm mới mua nổi.\n\n#Shorts #muanha #taichinhcanhan",
     ["giá nhà hà nội", "mua nhà", "giá chung cư", "81 năm mua nhà", "thu nhập bình quân"],
     "Quý 1 năm 2026, chung cư Hà Nội trung bình 128 triệu mỗi mét vuông, một căn 70 mét vuông gần 9 tỷ 🐧 Thu nhập bình quân khoảng 110 triệu một năm, tức khoảng 81 năm không tiêu đồng nào mới mua nổi.",
     "Bạn định mua nhà năm bao nhiêu tuổi? Comment cho mình biết nhé 👇",
     ["#muanha", "#taichinhcanhan", "#batdongsan"]),
    ("genz-trung-quoc-2612-s03", "genz-03-kenji-lo-mot-nam-9x16.mp4", (2027, 1, 18, 18),
     "Ra trường lỡ 1 năm, mất 20 năm sự nghiệp",
     "Kenji tốt nghiệp năm 1993, đúng lúc Nhật Bản rơi vào kỷ băng hà việc làm.\nLỡ cánh cửa đầu tiên năm 22 tuổi, tới 30 tuổi gần như hết đường quay lại.\n\n#Shorts #genz #kinhte",
     ["thế hệ mất mát", "kỷ băng hà việc làm", "nhật bản 1993", "freeter", "sinh viên mới ra trường"],
     "Kenji tốt nghiệp năm 1993, đúng lúc Nhật Bản rơi vào kỷ băng hà việc làm 🐧 Công ty Nhật chỉ tuyển sinh viên vừa ra trường, lỡ cánh cửa đầu tiên năm 22 tuổi là tới 30 tuổi gần như hết đường quay lại.",
     "Bạn ra trường vào năm thuận lợi hay khó khăn? Comment cho mình biết nhé 👇",
     ["#genz", "#kinhte", "#nhatban"]),
    ("genz-trung-quoc-2612-s02", "genz-02-98-tranh-1-ghe-9x16.mp4", (2027, 1, 19, 18),
     "98 người tranh 1 ghế công chức",
     "Trung Quốc có 12,7 triệu sinh viên tốt nghiệp, 3 ngành hút cử nhân gãy cùng lúc.\nKỳ thi công chức 2026: 3,7 triệu người tranh 38.000 vị trí.\n\n#Shorts #genz #kinhte",
     ["thi công chức", "thi công chức trung quốc", "gen z trung quốc", "thất nghiệp trung quốc", "sinh viên tốt nghiệp"],
     "Năm nay Trung Quốc có 12,7 triệu sinh viên tốt nghiệp, đông nhất lịch sử 🐧 Kỳ thi công chức 2026 có hơn 3,7 triệu người tranh chỉ 38.000 vị trí: cứ 98 người mới có 1 người đậu.",
     "Bạn sẽ thi công chức hay tự tìm đường riêng? Comment cho mình biết nhé 👇",
     ["#genz", "#kinhte", "#trungquoc"]),
    ("genz-trung-quoc-2612-s05", "genz-05-4-viec-gen-z-viet-9x16.mp4", (2027, 1, 20, 12),
     "4 việc Gen Z Việt nên làm ngay",
     "Học thứ thị trường đang khát, đi thực tập từ năm hai, trả góp dưới 1/3 thu nhập, quỹ dự phòng 6 tháng.\nMột năm tồi tệ không được quyết định 30 năm tiếp theo.\n\n#Shorts #genz #taichinhcanhan",
     ["gen z việt nam", "quỹ dự phòng", "kỹ sư bán dẫn", "sinh viên đi thực tập", "kỹ năng nghề"],
     "Một năm tồi tệ không được phép quyết định 30 năm tiếp theo của bạn 🐧 4 việc Gen Z Việt làm ngay: học thứ thị trường đang khát, đi thực tập từ năm hai, giữ trả góp dưới 1/3 thu nhập, có quỹ dự phòng 6 tháng.",
     "Trong 4 việc này, bạn đã làm được việc nào rồi? Comment cho mình biết nhé 👇",
     ["#genz", "#taichinhcanhan", "#kynang"]),
]


def plans():
    out = []
    for tag, f, (y, mo, d, h), title, desc, tags, cap, q, hs in S:
        at = datetime(y, mo, d, h, 0, tzinfo=VN).astimezone(timezone.utc)
        cmt_at = (at + timedelta(minutes=5)).strftime("%Y-%m-%dT%H:%M:%SZ")
        seen, tl = set(), []
        for t in tags + COMMON:
            if t.lower() not in seen and sum(len(x) + 1 for x in tl) + len(t) <= 460 and len(tl) < 15:
                seen.add(t.lower()); tl.append(t)
        cmt = f"{q}\n🐧 Cả nhà join group Telegram để nhận nhiều insights sớm hơn nhé 👉 {TG}"
        fht = " ".join(hs)
        thumb = f"scripts/posts/thumbs/{tag}.jpg"
        out.append({
            "tag": tag, "approved_by": APPROVED, "release": REL, "file": f, "advisor_cut": True,
            "youtube": {"item": "short1", "publish_at": at.strftime("%Y-%m-%dT%H:%M:%SZ"), "playlist": "Shorts insight",
                        "title": title, "description": desc, "tags": tl, "comment": cmt, "comment_at": cmt_at, "thumb_late": thumb},
            "facebook": {"item": "short1", "publish_unix": int(at.timestamp()), "caption": f"{cap}\n\n{q}\n\n{fht}",
                         "comment": cmt, "comment_at": cmt_at, "thumb_late": thumb},
            "tiktok": {"caption": f"{title}\n\n{cap}\n\n{q}\n\nXem bản đầy đủ trên YouTube: Smart Penguin Insights\n\n{fht}"},
        })
    return out


if __name__ == "__main__":
    for p in plans():
        raw = json.dumps(p, ensure_ascii=False)
        assert "—" not in raw and "–" not in raw
        assert len(p["youtube"]["title"]) <= 100
        d = p["youtube"]["description"]
        assert 100 <= len(d) <= 250 and "http" not in d, (p["tag"], len(d))
        assert "http" not in p["facebook"]["caption"] and "http" not in p["tiktok"]["caption"]
        (REPO / "scripts/posts" / f"{p['tag']}.json").write_text(json.dumps(p, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(p["tag"], p["youtube"]["publish_at"], len(d), p["youtube"]["title"])
