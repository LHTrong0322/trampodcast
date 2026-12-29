"""Kế hoạch đăng 7 Short "6 thứ" (6-thu-2812), cắt từ video dài lượt 4 (cùng nội dung bản cuối lượt 5).
Trọng 29/12 15:53 (VN): "thum 5 6 7 short bỏ dòng chữ trắng to giúp tôi, còn lại oke tôi duyệt hết short nhé".
Nối tiếp hàng chờ sau 17/01/2027: thứ 3, 5, 7 một Short (18:00), các ngày còn lại hai Short (12:00 và 18:00).
Short 1 (hộp bánh quy, Phần 1) và Short 2 (bà cụ Thái Bình, Phần 2) cùng ngày. Video dài 12:00 thứ Bảy 02/01 lên trước.
Video: prerelease shorts-6-thu-2812 (Short 1 đến 4) và shorts-6-thu-2812-b (Short 5 đến 7, bìa mới). Bìa scripts/posts/thumbs/<tag>.jpg.
Chạy: python scripts/six_thu_shorts_plans.py
"""
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
TG = "https://t.me/SmartPanda0322"
VN = timezone(timedelta(hours=7))
APPROVED = "Trọng 29/12 15:53 (VN): duyệt 7 Short 6 thứ, bìa 5, 6, 7 bỏ dòng chữ trắng; lịch xen kẽ ngày 1 và ngày 2 Short như cũ"
COMMON = ["tài chính cá nhân", "tự do tài chính", "kiến thức tài chính"]

S = [
    ("6-thu-2812-s01", "shorts-6-thu-2812", "6-01-hop-banh-quy-240-trieu-9x16.mp4", (2027, 1, 18, 12),
     "20 năm cất 240 triệu trong hộp bánh, mất hơn một nửa (P1)",
     "Bà cụ bán tạp hoá ở Nam Định, 20 năm tháng nào cũng cất 1 triệu vào hộp bánh quy.\nTổng 240 triệu, nhưng sức mua còn chưa tới một nửa.\n\n#Shorts #taichinhcanhan #lamphat",
     ["lạm phát", "sức mua", "cất tiền mặt", "tiết kiệm", "hộp bánh quy"],
     "Bà cụ bán tạp hoá ở Nam Định, 20 năm tháng nào cũng cất 1 triệu vào hộp bánh quy, tổng cộng 240 triệu 🐧 Nhưng tính theo sức mua, cái hộp chỉ còn giữ được chưa tới một nửa.",
     "Bạn đang để tiền dư ở đâu: tủ, ngân hàng hay đầu tư? Comment cho mình biết nhé 👇",
     ["#taichinhcanhan", "#lamphat", "#tietkiem"]),
    ("6-thu-2812-s02", "shorts-6-thu-2812", "6-02-ba-cu-thai-binh-1-ty-9x16.mp4", (2027, 1, 18, 18),
     "Bà cụ mặc đồ bộ âm thầm có hơn 1 tỷ (P2)",
     "Chồng bà làm bưu tá 31 năm, tháng nào cũng bỏ 500 nghìn vào cổ phiếu lớn.\nGiấy tờ trong túi ni lông trên nóc tủ: hơn 1 tỷ, cả xóm không ai biết.\n\n#Shorts #dautu #taichinhcanhan",
     ["đầu tư cổ phiếu", "tích sản", "đầu tư dài hạn", "giàu thầm lặng", "bưu tá"],
     "Chồng bà làm bưu tá 31 năm, từ năm 2001 tháng nào cũng bỏ 500 nghìn vào vài mã cổ phiếu lớn 🐧 Giấy tờ bà cất trong túi ni lông trên nóc tủ: hơn 1 tỷ đồng, cả xóm không ai biết.",
     "Bạn muốn trông có tiền, hay có tiền thật? Comment cho mình biết nhé 👇",
     ["#dautu", "#taichinhcanhan", "#tichsan"]),
    ("6-thu-2812-s03", "shorts-6-thu-2812", "6-03-thue-si-dien-9x16.mp4", (2027, 1, 19, 18),
     "Bạn đang đóng thuế sĩ diện mà không biết?",
     "Vừa tăng lương, 3 tháng sau là có xe mới, đồng hồ mới, điện thoại đời mới.\nGen Z gọi là flex, người lớn gọi là làm màu, còn ví tiền gọi đó là đóng thuế.\n\n#Shorts #taichinhcanhan #flex",
     ["thuế sĩ diện", "flex", "làm màu", "tự thưởng", "tiêu tiền"],
     "Vừa được tăng lương, chưa tới 3 tháng sau, một thứ ai cũng nhìn thấy xuất hiện: chiếc xe, chiếc đồng hồ, cái điện thoại đời mới 🐧 Cái tôi gọi đó là ăn mừng. Còn ví tiền gọi đó là đóng thuế.",
     "Lần gần nhất bạn mua một thứ để người khác nhìn thấy là khi nào? Comment cho mình biết nhé 👇",
     ["#taichinhcanhan", "#flex", "#tietkiem"]),
    ("6-thu-2812-s04", "shorts-6-thu-2812", "6-04-cau-noi-800-trieu-9x16.mp4", (2027, 1, 20, 12),
     "1 câu nói của bố vợ lấy của tôi 800 triệu",
     "Năm 1995, bố vợ hỏi bao giờ mới có nhà. 11 tuần sau tôi mua chiếc Dream bằng gần 6 cây vàng.\n6 cây vàng ấy hôm nay hơn 800 triệu.\n\n#Shorts #taichinhcanhan #sidien",
     ["chiếc dream", "6 cây vàng", "sĩ diện", "mua xe", "bài học tiền bạc"],
     "Năm 1995, bố vợ gắp cho tôi miếng thịt rồi hỏi bao giờ mới có nhà của mình 🐧 11 tuần sau tôi mua chiếc Dream bằng gần 6 cây vàng. Để nguyên số vàng ấy, hôm nay đã hơn 800 triệu.",
     "Bạn từng mua gì chỉ để chứng minh với một người? Comment cho mình biết nhé 👇",
     ["#taichinhcanhan", "#sidien", "#baihoc"]),
    ("6-thu-2812-s05", "shorts-6-thu-2812-b", "6-05-quy-chi-so-vn30-9x16.mp4", (2027, 1, 20, 18),
     "Vài triệu đồng làm chủ 30 doanh nghiệp lớn nhất sàn",
     "Quỹ chỉ số ETF VN30 mua sẵn đủ 30 công ty lớn nhất sàn, phí chưa tới 1% mỗi năm.\nLời 9% thì khoảng 8 năm tiền gấp đôi, khúc đẹp nhất nằm ở cuối.\n\n#Shorts #dautu #etf",
     ["quỹ chỉ số", "ETF VN30", "VN-Index", "lãi kép", "đầu tư cho người mới"],
     "Với vài triệu đồng, bạn có thể làm chủ một phần nhỏ của 30 doanh nghiệp lớn nhất sàn chứng khoán Việt Nam 🐧 Quỹ chỉ số ETF VN30 phí chưa tới 1% mỗi năm, và bạn không phải tự chọn cổ phiếu.",
     "Bạn đã từng mua chứng chỉ quỹ chưa? Comment cho mình biết nhé 👇",
     ["#dautu", "#etf", "#taichinhcanhan"]),
    ("6-thu-2812-s06", "shorts-6-thu-2812-b", "6-06-no-the-lai-30-9x16.mp4", (2027, 1, 21, 18),
     "Trả nợ thẻ là khoản lời 30% chắc chắn",
     "Trả hết khoản nợ thẻ lãi 30% không phải trả hoá đơn, đó là khoản lời 30% không quỹ nào dám hứa.\nTrả khoản lãi cao nhất trước, không phải khoản to nhất.\n\n#Shorts #taichinhcanhan #nothe",
     ["nợ thẻ tín dụng", "lãi thẻ tín dụng", "trả nợ", "trả tối thiểu", "quản lý nợ"],
     "Trả hết một khoản nợ thẻ lãi 30% không phải là trả hoá đơn 🐧 Đó là khoản lời 30% chắc chắn, không rủi ro, mà không quỹ nào dám hứa với bạn. Số dư là độ to của vết thương, lãi suất là tốc độ chảy máu.",
     "Bạn đang trả nợ to nhất trước hay lãi cao nhất trước? Comment cho mình biết nhé 👇",
     ["#taichinhcanhan", "#nothe", "#tranno"]),
    ("6-thu-2812-s07", "shorts-6-thu-2812-b", "6-07-mua-lai-thoi-gian-9x16.mp4", (2027, 1, 22, 12),
     "Tự dọn nhà là lỗ 120 nghìn mỗi giờ",
     "Kiếm 200 nghìn một giờ mà tự dọn nhà, thuê người chỉ 80 nghìn, là bạn đang lỗ 120 nghìn mỗi giờ.\nMua giờ với giá 80, bán lại với giá 200.\n\n#Shorts #taichinhcanhan #thoigian",
     ["mua lại thời gian", "chi phí cơ hội", "thuê dọn nhà", "giá trị thời gian", "năng suất"],
     "Kiếm 200 nghìn một giờ mà tự dọn nhà là bạn đang lỗ 120 nghìn mỗi giờ 🐧 Thuê người dọn khoảng 80 nghìn một giờ, để dành giờ của mình cho việc chỉ mình làm được. Mua giờ với giá 80, bán lại với giá 200.",
     "Việc gì bạn đang tự làm mà đáng ra nên thuê người? Comment cho mình biết nhé 👇",
     ["#taichinhcanhan", "#thoigian", "#nangsuat"]),
]


def plans():
    out = []
    for tag, rel, f, (y, mo, d, h), title, desc, tags, cap, q, hs in S:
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
            "tag": tag, "approved_by": APPROVED, "release": rel, "file": f, "advisor_cut": True,
            "youtube": {"item": "short1", "publish_at": at.strftime("%Y-%m-%dT%H:%M:%SZ"), "playlist": "Shorts insight",
                        "title": title + " #Shorts", "description": desc, "tags": tl, "comment": cmt, "comment_at": cmt_at, "thumb_late": thumb},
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
