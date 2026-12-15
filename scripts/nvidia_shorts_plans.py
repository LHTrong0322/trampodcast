"""Tạo kế hoạch đăng 7 Short Nvidia (18:00 giờ VN mỗi ngày trống từ 30/12/2026 đến 05/01/2027).
Đồng bộ YouTube + Facebook + TikTok (tiêu đề TikTok khớp YouTube), bình luận Telegram sau 5 phút, ảnh bìa thumb_late.
"""
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

REPO = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
LONG = "https://youtu.be/h6yhkb-05O4"
TG = "https://t.me/SmartPanda0322"
VN = timezone(timedelta(hours=7))
START = datetime(2026, 12, 30, 18, 0, tzinfo=VN)
BASE_TAGS = [
    "nvidia", "jensen huang", "cổ phiếu nvidia", "nvda", "chip ai",
    "đầu tư chứng khoán", "tư duy làm giàu", "bài học đầu tư", "kiến thức tài chính",
]

# (file_slug, tiêu đề YouTube, đoạn mở mô tả, thẻ riêng, hashtag riêng, câu Facebook/TikTok, câu hỏi bình luận)
S = [
    ("01-con-30-ngay-pha-san",
     "Còn 30 ngày phá sản, Nvidia làm gì để sống sót? #Shorts",
     "Khi chỉ còn khoảng 30 ngày là phá sản và phải cắt xuống còn 35 người, Jensen Huang bay sang gặp Sega nói thẳng con chip họ hứa sẽ không chạy được. Thay vì sĩ diện ôm sản phẩm lỗi, Nvidia thừa nhận sai, bỏ mặt cong quay về tam giác và tung ra RIVA 128 bán hơn 1 triệu chiếc. Cứng đầu với tầm nhìn thì tốt, cứng đầu với sản phẩm thất bại chỉ là sĩ diện.",
     ["nvidia phá sản", "jensen huang sega", "riva 128"], ["#nvidia", "#jensenhuang"],
     "Chỉ còn 30 ngày phá sản, Jensen Huang nói thẳng với Sega con chip hứa sẽ không chạy được 🐧 Thay vì sĩ diện, Nvidia giết nhanh ý tưởng tồi và sống sót ngoạn mục.",
     "Bạn từng phải cắt bỏ một dự án hay khoản đầu tư sai lầm để làm lại chưa? Comment cho mình biết nhé 👇"),
    ("02-con-hao-cuda-10-nam",
     "Bị chê đốt tiền 10 năm cho CUDA, Nvidia tạo moat AI nghìn tỷ #Shorts",
     "Năm 2007, Nvidia tung CUDA và nhét phần cứng vào cả card game giá rẻ khiến margin mỏng đi, bị Phố Wall chê đốt tiền vào dự án sở thích. Nhưng Jensen Huang đang đào một con hào (moat): mọi lập trình viên và trường đại học gắn chặt vào CUDA. Năm 2012, AlexNet dùng 2 card game Nvidia thắng áp đảo ImageNet và mở ra kỷ nguyên AI.",
     ["cuda nvidia", "moat nvidia", "alexnet nvidia"], ["#nvidia", "#cuda"],
     "Bị Phố Wall chê đốt tiền suốt 10 năm cho CUDA, nhưng chính thứ đó đã tạo nên moat AI không đối thủ của Nvidia 🐧 Đôi khi lợi thế lớn nhất nằm ở thứ người khác chê hôm nay.",
     "Theo bạn đâu là moat lớn nhất của một công ty công nghệ? Comment cho mình biết nhé 👇"),
    ("03-cu-sap-3-rui-ro-that",
     "Nvidia mất 2,7 nghìn tỷ đô: 3 rủi ro thật cổ đông phải soi #Shorts",
     "Vốn hoá Nvidia trượt từ gần 5,8 nghìn tỷ xuống khoảng 3,1 nghìn tỷ đô sau biến cố của Jensen Huang. Nhìn lại lịch sử, cú sập hơn một nửa không lạ với Nvidia, nhưng cổ đông cần soi kỹ 3 rủi ro: phụ thuộc hoàn toàn vào TSMC Đài Loan, luật xuất khẩu sang Trung Quốc, và việc AMD cùng chính Google, Amazon tự làm chip AI.",
     ["rủi ro nvidia", "cổ phiếu nvda", "tsmc nvidia"], ["#nvidia", "#dautuchungkhoan"],
     "Nvidia bốc hơi từ 5,8 nghìn tỷ xuống 3,1 nghìn tỷ đô 🐧 Không đoán giá ngày mai, đây là 3 rủi ro thật và 3 câu hỏi cổ đông phải tự soi trước khi quyết định.",
     "Theo bạn rủi ro nào đáng lo nhất với Nvidia lúc này? Comment cho mình biết nhé 👇"),
    ("04-tu-co-toilet-den-nvidia",
     "Từ cậu bé cọ toilet đến CEO đế chế chip AI Nvidia #Shorts",
     "Năm 9 tuổi sang Mỹ, cậu bé Jensen Huang bị đưa vào trường nội trú khắc nghiệt ở Kentucky và việc hằng ngày là cọ nhà vệ sinh. Từng rửa bát ở quán Denny's, năm 1993 ông cùng 2 kỹ sư gom 40 nghìn đô ngay tại quán ăn đó lập nên Nvidia, đặt tên theo chữ Latin nghĩa là ghen tị.",
     ["tiểu sử jensen huang", "jensen huang denny's", "lịch sử nvidia"], ["#jensenhuang", "#tuduylamgiau"],
     "Từng cọ nhà vệ sinh ở trường nội trú và rửa bát quán Denny's, Jensen Huang khởi nghiệp Nvidia với 40 nghìn đô tiền ăn trưa 🐧 Mục tiêu từ ngày đầu: khiến cả ngành phải ghen tị.",
     "Chi tiết nào trong hành trình của Jensen Huang làm bạn ấn tượng nhất? Comment cho mình biết nhé 👇"),
    ("05-dat-ten-gpu-ha-guc-3dfx",
     "Chiến lược của Nvidia: đặt tên GPU và hạ gục đối thủ số 1 #Shorts",
     "Năm 1999 Nvidia lên sàn ở giá 12 đô và tung GeForce 256. Không phải chip đồ hoạ đầu tiên về mặt kỹ thuật, nhưng Nvidia nghĩ ra cái tên GPU, in lên vỏ hộp và đặt tên cho cả một ngành. Cộng thêm nhịp ra chip mới 6 tháng một lần, Nvidia đánh bại 3dfx và thắng hợp đồng Xbox đầu tiên.",
     ["geforce 256", "gpu đầu tiên", "nvidia vs 3dfx"], ["#nvidia", "#kinhdoanh"],
     "GeForce 256 không phải chip đồ hoạ đầu tiên, nhưng Nvidia đặt tên GPU lên vỏ hộp và định danh cả một ngành 🐧 Cộng thêm nhịp ra chip 6 tháng/lần khiến đối thủ số 1 gục ngã.",
     "Bạn thấy chiến lược đặt tên danh mục hay tốc độ sản phẩm quan trọng hơn? Comment cho mình biết nhé 👇"),
    ("06-hai-lan-sap-hon-50",
     "Trước khi lên 5,8 nghìn tỷ, Nvidia từng 2 lần chia đôi cổ phiếu #Shorts",
     "Ngay cả khi đã có moat CUDA, Nvidia vẫn không tránh khỏi những cú ngã: năm 2018 crypto sập khiến kho card tồn chất đống, cổ phiếu mất hơn một nửa; năm 2022 thương vụ mua Arm giá 40 tỷ đô đổ bể, cổ phiếu lại sập hơn một nửa. Xem Phần 7: cơn sóng ChatGPT thay đổi tất cả.",
     ["nvidia sập 50%", "nvidia arm 40 tỷ", "lịch sử cổ phiếu nvidia"], ["#nvidia", "#chungkhoan"],
     "Trước khi chạm đỉnh 5,8 nghìn tỷ đô, cổ phiếu Nvidia từng 2 lần sập hơn một nửa vào năm 2018 và 2022 🐧 Xem Phần 7: cơn sóng ChatGPT biến đổi công ty này ra sao.",
     "Bạn có đủ lì để giữ một cổ phiếu tăng trưởng qua 2 lần chia đôi không? Comment cho mình biết nhé 👇"),
    ("07-con-song-chatgpt-5800-ty",
     "Cơn sóng ChatGPT đưa Nvidia thành đế chế 5,8 nghìn tỷ đô #Shorts",
     "Tháng 11/2022 OpenAI tung ChatGPT, cả hành tinh xếp hàng mua chip H100 của Nvidia. Từ 1 nghìn tỷ đô tháng 5/2023 lên 2 nghìn tỷ, 3 nghìn tỷ rồi gần 5,8 nghìn tỷ đô. Bài học lớn nhất: Nvidia không đoán trước được ChatGPT, họ chỉ sống đủ lâu và đứng sẵn đúng chỗ khi cơn sóng tới.",
     ["nvidia chatgpt", "chip h100", "nvidia 5 nghìn tỷ"], ["#nvidia", "#ai"],
     "Nvidia không đoán trước được ChatGPT, họ chỉ sống đủ lâu và đứng sẵn đúng chỗ khi cơn sóng tới 🐧 Từ 40 nghìn đô quán Denny's thành đế chế gần 5,8 nghìn tỷ đô.",
     "Theo bạn cơ hội lớn tiếp theo trong làn sóng AI nằm ở đâu? Comment cho mình biết nhé 👇"),
]

PART = {5: "▶ Xem Phần 7 ngay trên kênh Smart Penguin Insights."}


def plans():
    out = []
    for k, (slug, title, desc, tags, hs, fbcap, q) in enumerate(S):
        n = k + 1
        tag = f"nvidia-1412-s{n:02d}"
        when = START + timedelta(days=k)
        at = when.astimezone(timezone.utc)
        cmt_at = (at + timedelta(minutes=5)).strftime("%Y-%m-%dT%H:%M:%SZ")
        seen, tg_list = set(), []
        for t in tags + BASE_TAGS:
            if t.lower() not in seen and sum(len(x) + 1 for x in tg_list) + len(t) <= 460 and len(tg_list) < 15:
                seen.add(t.lower())
                tg_list.append(t)
        hashtags = " ".join(["#Shorts"] + hs + ["#smartpenguininsights"])
        ydesc = (
            desc + "\n\n" + (PART[k] + "\n" if k in PART else "")
            + f"▶ Xem trọn đế chế Nvidia trong 10 phút: {LONG}\n"
            + f"💬 Telegram: {TG}\n\n🐧 Smart Penguin Insights · @Trong0322\n\n{hashtags}\n\n"
            + "Nội dung chia sẻ kiến thức, không phải lời khuyên đầu tư."
        )
        fht = " ".join(hs + ["#taichinhcanhan", "#smartpenguininsights"])
        cap = f"{fbcap}\n\n{q}\n\nKhông phải lời khuyên đầu tư.\n{fht}"
        tt_title = title.replace(" #Shorts", "").strip()
        tt = f"{tt_title}\n\n{fbcap}\n\n{q}\n\nXem bản đầy đủ trên YouTube: Smart Penguin Insights\n\nKhông phải lời khuyên đầu tư.\n{fht}"
        cmt = f"{q}\n🐧 Cả nhà join group Telegram để nhận nhiều insights sớm hơn nhé 👉 {TG}"
        plan = {
            "tag": tag,
            "approved_by": f"Trọng 16/12 (VN): đặt lịch 7 Short Nvidia 18:00 mỗi ngày trống, Short {n:02d} ngày {when:%d/%m}",
            "release": "shorts-nvidia-pudgy-1412",
            "file": f"nvda-short-{n:02d}-{slug}-9x16.mp4",
            "youtube": {
                "item": "short1",
                "publish_at": at.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "playlist": "Shorts insight",
                "title": title,
                "description": ydesc,
                "tags": tg_list,
                "comment": cmt,
                "comment_at": cmt_at,
                "thumb_late": f"scripts/posts/thumbs/{tag}.jpg",
            },
            "facebook": {
                "item": "short1",
                "publish_unix": int(at.timestamp()),
                "caption": cap,
                "comment": cmt,
                "comment_at": cmt_at,
            },
            "tiktok": {"caption": tt},
        }
        out.append(plan)
    return out


if __name__ == "__main__":
    ps = plans()
    for p in ps:
        raw = json.dumps(p, ensure_ascii=False)
        assert "—" not in raw and "–" not in raw
        assert "nhỏ lẻ" not in raw
        assert len(p["youtube"]["title"]) <= 100, p["youtube"]["title"]
        assert "http" not in p["facebook"]["caption"] and "http" not in p["tiktok"]["caption"]
        (REPO / "scripts/posts" / f"{p['tag']}.json").write_text(json.dumps(p, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("ok", len(ps))
