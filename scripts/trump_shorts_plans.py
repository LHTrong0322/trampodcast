"""Kế hoạch đăng 6 Short Trump (Trọng duyệt 22/12): 2 bài/ngày 11:00 và 18:00 giờ VN, 04/01 tới 06/01/2027.
Video từ prerelease shorts-trump-2212 (cắt bằng short-cut.yml), bìa thumb_late scripts/posts/thumbs/trump-2812-sNN.jpg.
Chạy: python scripts/trump_shorts_plans.py <link video dài YouTube>
"""
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
LONG = sys.argv[1] if len(sys.argv) > 1 else "{LONG_URL}"
TG = "https://t.me/SmartPanda0322"
VN = timezone(timedelta(hours=7))
SLOTS = [datetime(2027, 1, 4 + k // 2, 11 if k % 2 == 0 else 18, 0, tzinfo=VN) for k in range(6)]
BASE_TAGS = ["donald trump", "trump tỷ phú", "tài sản trump", "thương hiệu cá nhân", "tư duy làm giàu", "kinh doanh"]

# (slug file, tiêu đề YouTube, mô tả cho AI YouTube, thẻ riêng, hashtag ngách, câu Facebook/TikTok, câu hỏi bình luận)
S = [
    ("298-can-trump-ban-het-1-ngay",
     "298 căn hộ mang tên Trump bán hết trong 1 ngày, nhưng tòa nhà không phải của Trump #Shorts",
     "Video giải thích mô hình cho thuê thương hiệu (licensing) của Donald Trump qua câu chuyện có thật: tháng 5/2025 ở Ấn Độ, 298 căn hộ mang tên Trump bán sạch trong một ngày, thu về 3.250 crore rupee, khoảng 380 triệu đô. Tòa nhà do công ty Ấn Độ Smartworld xây, giống Trump Towers ở Gurgaon do M3M xây và ở Mumbai do Lodha xây; các chủ đầu tư bỏ tiền xây và trả phí để gắn chữ Trump. Bài học cho người làm kinh doanh, bất động sản và xây thương hiệu cá nhân: tiền lớn nhất không đến từ gạch đá mà từ cái tên.",
     ["trump towers ấn độ", "licensing", "bất động sản"], ["#kinhdoanh", "#donaldtrump"],
     "298 căn hộ mang tên Trump bán hết trong 1 ngày, thu về khoảng 380 triệu đô 🐧 Điều lạ là tòa nhà đó không phải của Trump. Ông chỉ cho thuê cái tên.",
     "Nếu được chọn, bạn muốn sở hữu một tòa nhà hay một cái tên người khác trả tiền để dùng? Comment cho mình biết nhé 👇"),
    ("trump-tower-ban-nha-nho-nguoi-noi-tieng",
     "Trump Tower bán căn hộ nhờ người nổi tiếng, không phải nhờ gạch đá #Shorts",
     "Video kể câu chuyện Trump Tower trên Đại lộ 5 ở New York: khởi công năm 1979, khai trương năm 1983, cao 58 tầng, sảnh có thác nước cao 18 mét. Những người nổi tiếng như Johnny Carson, Sophia Loren, Steven Spielberg kéo về ở, và Donald Trump nhận ra căn hộ bán chạy vì người ta muốn sống cạnh người nổi tiếng. Từ đó ông vừa làm ăn vừa marketing chính bản thân mình và trở thành vua bất động sản. Nội dung hữu ích cho người học marketing, xây thương hiệu cá nhân và kinh doanh bất động sản.",
     ["trump tower", "marketing bản thân", "bất động sản"], ["#kinhdoanh", "#donaldtrump"],
     "Trump Tower bán căn hộ không phải vì gạch đá, mà vì người ta muốn sống cạnh Johnny Carson, Sophia Loren, Steven Spielberg 🐧 Trump nhìn ra điều đó và khai thác cả đời.",
     "Bạn có từng mua một thứ chỉ vì người nổi tiếng dùng nó không? Comment cho mình biết nhé 👇"),
    ("the-apprentice-427-trieu-do",
     "The Apprentice mang về cho Trump 427 triệu đô #Shorts",
     "Video phân tích chương trình truyền hình The Apprentice năm 2004 đã thành mỏ vàng của Donald Trump như thế nào. Chương trình cho Trump 2 thứ: sự chú ý của hàng triệu người xem mỗi tuần, và tiền: theo hồ sơ thuế báo New York Times công bố, The Apprentice cùng các hợp đồng cho thuê tên đi kèm mang về 427 triệu đô. Chương trình hồi sinh sự nghiệp của Trump sau các lần casino phá sản, khiến càng nhiều doanh nghiệp muốn mua tên Trump. Bài học về sức mạnh của sự chú ý và thương hiệu cá nhân cho người làm kinh doanh và sáng tạo nội dung.",
     ["the apprentice", "trump truyền hình", "thương hiệu cá nhân"], ["#kinhdoanh", "#donaldtrump"],
     "Một chương trình truyền hình mang về cho Trump 427 triệu đô theo hồ sơ thuế New York Times công bố 🐧 Hàng triệu người xem mỗi tuần, và cái tên Trump sống lại.",
     "Theo bạn, sự chú ý có phải là tài sản đắt nhất thời nay không? Comment cho mình biết nhé 👇"),
    ("bi-khoa-mang-xa-hoi-lam-truth-social",
     "Bị khóa mạng xã hội, Trump làm luôn mạng xã hội riêng tỷ đô #Shorts",
     "Video kể lại năm 2021 khi gần như mọi mạng xã hội lớn khóa tài khoản Donald Trump, và cách ông biến cú đó thành doanh nghiệp mới: mạng xã hội Truth Social. Công ty mẹ Trump Media lên sàn chứng khoán, cuối năm 2024 có vốn hóa khoảng 7,8 tỷ đô, và cùng năm 2024 Trump thắng cử lần thứ hai, quay lại Nhà Trắng. Nội dung phù hợp cho người quan tâm cổ phiếu, kinh doanh và tư duy biến khủng hoảng thành cơ hội.",
     ["truth social", "trump media", "cổ phiếu trump"], ["#kinhdoanh", "#donaldtrump"],
     "Năm 2021 bị gần như mọi mạng xã hội lớn khóa tài khoản, Trump làm luôn mạng xã hội riêng 🐧 Công ty mẹ Trump Media lên sàn, vốn hóa khoảng 7,8 tỷ đô cuối 2024.",
     "Nếu bị khóa hết tài khoản mạng xã hội, bạn sẽ làm gì? Comment cho mình biết nhé 👇"),
    ("memecoin-trump-in-tien-tu-khong-khi",
     "Memecoin TRUMP: in tiền từ không khí, retail lỗ 2 tỷ đô #Shorts",
     "Video giải thích memecoin TRUMP ra mắt ngày 17/1/2025, ba ngày trước lễ nhậm chức của Donald Trump: không gạch, không bê tông, không sản phẩm, chỉ có cái tên. Các công ty liên quan tới Trump giữ khoảng 80% tổng cung, vốn hóa vọt lên hơn 14,5 tỷ đô sau 2 ngày, phí giao dịch mang về gần 100 triệu đô cho phía phát hành chưa tới 2 tuần. Còn retail thì ngược lại: theo Chainalysis, hơn 800 nghìn ví lỗ, tổng cộng khoảng 2 tỷ đô. Bài học cho người mới chơi crypto về tokenomics, tỷ lệ nắm giữ của insider và rủi ro memecoin.",
     ["memecoin trump", "trump coin", "crypto"], ["#crypto", "#memecoin"],
     "Memecoin TRUMP: insider giữ khoảng 80% tổng cung, vốn hóa hơn 14,5 tỷ đô sau 2 ngày 🐧 Theo Chainalysis, hơn 800 nghìn ví retail lỗ khoảng 2 tỷ đô. Đó là in tiền từ không khí.",
     "Bạn có từng mua memecoin vì một cái tên nổi tiếng không? Comment cho mình biết nhé 👇"),
    ("trump-giau-co-nao-7-ty-do",
     "Trump giàu cỡ nào? 7 tỷ đô đến từ đâu #Shorts",
     "Video trả lời câu hỏi Donald Trump giàu cỡ nào: theo Forbes tháng 9/2026, tài sản của Trump là 7 tỷ đô, đứng thứ 245 nước Mỹ. Tiền đến từ khoảng 1,9 tỷ đô tiền mặt và tài sản dễ bán, khoảng 1 tỷ đô cổ phần Trump Media, sân golf ở Mỹ khoảng 705 triệu đô, Mar-a-Lago khoảng 620 triệu đô, và mảng cho thuê tên cùng quản lý khoảng 655 triệu đô. Phù hợp với người tìm hiểu tài sản tỷ phú, đầu tư và thương hiệu cá nhân: cái tên sau mấy chục năm vẫn tự kiếm tiền.",
     ["tài sản trump", "trump giàu cỡ nào", "forbes"], ["#taichinhcanhan", "#donaldtrump"],
     "Theo Forbes tháng 9/2026, Trump có 7 tỷ đô, đứng thứ 245 nước Mỹ 🐧 Tiền mặt, cổ phần Trump Media, sân golf, Mar-a-Lago, và cái tên vẫn đang tự kiếm tiền.",
     "Trong các nguồn tiền của Trump, bạn thấy nguồn nào thông minh nhất? Comment cho mình biết nhé 👇"),
]


def plans():
    out = []
    for k, (slug, title, desc, tags, hs, fbcap, q) in enumerate(S):
        n = k + 1
        tag = f"trump-2812-s{n:02d}"
        at = SLOTS[k].astimezone(timezone.utc)
        cmt_at = (at + timedelta(minutes=5)).strftime("%Y-%m-%dT%H:%M:%SZ")
        seen, tg_list = set(), []
        for t in tags + BASE_TAGS:
            if t.lower() not in seen and sum(len(x) + 1 for x in tg_list) + len(t) <= 460 and len(tg_list) < 15:
                seen.add(t.lower())
                tg_list.append(t)
        ydesc = (desc + "\n\n" + f"▶ Xem trọn câu chuyện Donald Trump phá sản 4 lần vẫn thành tỷ phú: {LONG}\n"
                 + f"💬 Telegram: {TG}\n\n🐧 Smart Penguin Insights\n\n" + " ".join(["#Shorts"] + hs))
        fht = " ".join(hs + ["#tuduylamgiau"])
        tt_title = title.replace(" #Shorts", "").strip()
        cmt = f"{q}\n🐧 Cả nhà join group Telegram để nhận nhiều insights sớm hơn nhé 👉 {TG}"
        out.append({
            "tag": tag,
            "approved_by": f"Trọng 22/12 18:14 (VN): duyệt 6 Short Trump, 2 bài/ngày 11:00 và 18:00 từ 04/01, Short {n:02d}",
            "release": "shorts-trump-2212",
            "file": f"trump-{n:02d}-{slug}-9x16.mp4",
            "youtube": {"item": "short1", "publish_at": at.strftime("%Y-%m-%dT%H:%M:%SZ"), "playlist": "Shorts insight",
                        "title": title, "description": ydesc, "tags": tg_list, "comment": cmt, "comment_at": cmt_at,
                        "thumb_late": f"scripts/posts/thumbs/{tag}.jpg"},
            "facebook": {"item": "short1", "publish_unix": int(at.timestamp()), "caption": f"{fbcap}\n\n{q}\n\n{fht}",
                         "comment": cmt, "comment_at": cmt_at},
            "tiktok": {"caption": f"{tt_title}\n\n{fbcap}\n\n{q}\n\nXem bản đầy đủ trên YouTube: Smart Penguin Insights\n\n{fht}"},
        })
    return out


if __name__ == "__main__":
    for p in plans():
        raw = json.dumps(p, ensure_ascii=False)
        assert "—" not in raw and "–" not in raw and "nhỏ lẻ" not in raw
        assert len(p["youtube"]["title"]) <= 100, p["youtube"]["title"]
        assert "http" not in p["facebook"]["caption"] and "http" not in p["tiktok"]["caption"]
        (REPO / "scripts/posts" / f"{p['tag']}.json").write_text(json.dumps(p, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(p["tag"], p["youtube"]["publish_at"], len(p["youtube"]["title"]))
