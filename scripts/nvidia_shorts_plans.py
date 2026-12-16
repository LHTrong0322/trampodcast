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
     "Video giải thích cách CEO Jensen Huang cứu Nvidia khi công ty chỉ còn khoảng 30 ngày là phá sản và phải cắt giảm còn 35 nhân sự. Thay vì che giấu lỗi kỹ thuật của con chip đầu tiên NV1 hay cố chấp theo đuổi hợp đồng sai hướng với Sega, Jensen Huang chọn nói thẳng sự thật, nhận về 5 triệu đô tiếp sức, bỏ công nghệ mặt cong để chuyển sang chuẩn tam giác DirectX và ra mắt RIVA 128 bán hơn 1 triệu chiếc. Nội dung giúp người làm kinh doanh, startup và nhà đầu tư chứng khoán hiểu bài học cốt lõi: cứng đầu với tầm nhìn là tốt, nhưng cứng đầu với một sản phẩm đang thất bại chỉ là sĩ diện.",
     ["nvidia phá sản", "jensen huang sega", "riva 128"], ["#nvidia", "#jensenhuang"],
     "Chỉ còn 30 ngày phá sản, Jensen Huang nói thẳng với Sega con chip hứa sẽ không chạy được 🐧 Thay vì sĩ diện, Nvidia giết nhanh ý tưởng tồi và sống sót ngoạn mục.",
     "Bạn từng phải cắt bỏ một dự án hay khoản đầu tư sai lầm để làm lại chưa? Comment cho mình biết nhé 👇"),
    ("02-con-hao-cuda-10-nam",
     "Bị chê đốt tiền 10 năm cho CUDA, Nvidia tạo moat AI nghìn tỷ #Shorts",
     "Video phân tích chiến lược xây dựng con hào kinh tế (economic moat) mang tên CUDA giúp Nvidia thống trị kỷ nguyên trí tuệ nhân tạo. Năm 2007, Nvidia đưa phần cứng hỗ trợ tính toán song song vào mọi GPU kể cả card chơi game giá rẻ, khiến biên lợi nhuận giảm và bị giới phân tích Phố Wall chỉ trích đốt tiền sau khủng hoảng 2008. Nhưng việc hàng triệu lập trình viên, trường đại học và phòng thí nghiệm viết phần mềm trên CUDA đã tạo ra hệ sinh thái không thể thay thế, bùng nổ khi AlexNet dùng 2 card game Nvidia thắng cuộc thi ImageNet 2012. Phù hợp cho nhà đầu tư tìm hiểu lợi thế cạnh tranh dài hạn của cổ phiếu công nghệ và NVDA.",
     ["cuda nvidia", "moat nvidia", "alexnet nvidia"], ["#nvidia", "#cuda"],
     "Bị Phố Wall chê đốt tiền suốt 10 năm cho CUDA, nhưng chính thứ đó đã tạo nên moat AI không đối thủ của Nvidia 🐧 Đôi khi lợi thế lớn nhất nằm ở thứ người khác chê hôm nay.",
     "Theo bạn đâu là moat lớn nhất của một công ty công nghệ? Comment cho mình biết nhé 👇"),
    ("03-cu-sap-3-rui-ro-that",
     "Nvidia mất 2,7 nghìn tỷ đô: 3 rủi ro thật cổ đông phải soi #Shorts",
     "Video phân tích cú điều chỉnh vốn hoá của Nvidia từ đỉnh gần 5,8 nghìn tỷ đô xuống khoảng 3,1 nghìn tỷ đô sau biến cố lãnh đạo của Jensen Huang, và đưa ra góc nhìn phân tích cơ bản thay vì đoán giá ngắn hạn. Người xem sẽ nắm được 3 rủi ro lớn nhất của cổ phiếu NVDA: phụ thuộc gia công chip vào TSMC tại Đài Loan, rào cản xuất khẩu chip AI sang Trung Quốc, và cuộc đua tự sản xuất chip của đối thủ AMD cùng chính các khách hàng lớn như Google và Amazon. Đồng thời video nêu 3 chỉ số thực tế cổ đông cần theo dõi: tăng trưởng mảng trung tâm dữ liệu, mức độ gắn bó của lập trình viên với CUDA và sự ổn định bộ máy lãnh đạo.",
     ["rủi ro nvidia", "cổ phiếu nvda", "tsmc nvidia"], ["#nvidia", "#dautuchungkhoan"],
     "Nvidia bốc hơi từ 5,8 nghìn tỷ xuống 3,1 nghìn tỷ đô 🐧 Không đoán giá ngày mai, đây là 3 rủi ro thật và 3 câu hỏi cổ đông phải tự soi trước khi quyết định.",
     "Theo bạn rủi ro nào đáng lo nhất với Nvidia lúc này? Comment cho mình biết nhé 👇"),
    ("04-tu-co-toilet-den-nvidia",
     "Từ cậu bé cọ toilet đến CEO đế chế chip AI Nvidia #Shorts",
     "Video kể câu chuyện xuất thân ít người biết của tỷ phú công nghệ Jensen Huang, nhà sáng lập và CEO Nvidia. Sinh năm 1963 tại Đài Loan và sang Mỹ năm 9 tuổi, ông từng phải sống ở trường nội trú khắc nghiệt tại Kentucky với công việc hằng ngày là cọ nhà vệ sinh, sau đó đi rửa bát tại chuỗi quán ăn bình dân Denny's. Năm 1993, ngay trên bàn ăn quán Denny's ở San Jose, Jensen Huang cùng Chris Malachowsky và Curtis Priem góp 40 nghìn đô thành lập Nvidia, lấy cảm hứng từ chữ Latin invidia nghĩa là ghen tị. Phù hợp với người trẻ, Gen Z và những ai quan tâm câu chuyện khởi nghiệp công nghệ từ con số 0.",
     ["tiểu sử jensen huang", "jensen huang denny's", "lịch sử nvidia"], ["#jensenhuang", "#tuduylamgiau"],
     "Từng cọ nhà vệ sinh ở trường nội trú và rửa bát quán Denny's, Jensen Huang khởi nghiệp Nvidia với 40 nghìn đô tiền ăn trưa 🐧 Mục tiêu từ ngày đầu: khiến cả ngành phải ghen tị.",
     "Chi tiết nào trong hành trình của Jensen Huang làm bạn ấn tượng nhất? Comment cho mình biết nhé 👇"),
    ("05-dat-ten-gpu-ha-guc-3dfx",
     "Chiến lược của Nvidia: đặt tên GPU và hạ gục đối thủ số 1 #Shorts",
     "Video giải mã cách Nvidia vượt mặt đối thủ dẫn đầu thị trường 3dfx để chiếm lĩnh ngành phần cứng đồ hoạ. Năm 1999, Nvidia lên sàn ở mức giá 12 đô mỗi cổ phiếu và ra mắt GeForce 256: tuy không phải con chip đồ hoạ đầu tiên về mặt kỹ thuật, nhưng Nvidia đã nghĩ ra thuật ngữ GPU (bộ xử lý đồ hoạ), in thẳng lên vỏ hộp và định danh cả một ngành công nghiệp. Kết hợp với nhịp độ ra chip mới 6 tháng một lần và hợp đồng làm chip cho máy chơi game Xbox đầu tiên, Nvidia đánh bại 3dfx và tạo thế song mã với AMD. Nội dung hữu ích cho người học chiến lược kinh doanh, định vị thương hiệu và phân tích cạnh tranh.",
     ["geforce 256", "gpu đầu tiên", "nvidia vs 3dfx"], ["#nvidia", "#kinhdoanh"],
     "GeForce 256 không phải chip đồ hoạ đầu tiên, nhưng Nvidia đặt tên GPU lên vỏ hộp và định danh cả một ngành 🐧 Cộng thêm nhịp ra chip 6 tháng/lần khiến đối thủ số 1 gục ngã.",
     "Bạn thấy chiến lược đặt tên danh mục hay tốc độ sản phẩm quan trọng hơn? Comment cho mình biết nhé 👇"),
    ("06-hai-lan-sap-hon-50",
     "Trước khi lên 5,8 nghìn tỷ, Nvidia từng 2 lần chia đôi cổ phiếu #Shorts",
     "Video nhìn lại hai cú sập hơn 50% giá trị cổ phiếu Nvidia ngay cả khi công ty đã sở hữu công nghệ lõi và moat CUDA. Năm 2018, cơn sốt đào coin sụp đổ khiến Nvidia ôm lượng lớn card đồ hoạ tồn kho và cổ phiếu mất hơn một nửa giá trị; năm 2022, thương vụ mua lại Arm trị giá 40 tỷ đô bị cơ quan quản lý toàn cầu chặn đứng khiến cổ phiếu Nvidia tiếp tục chia đôi. Câu chuyện giúp nhà đầu tư chứng khoán và crypto hiểu rằng cổ phiếu tăng trưởng mạnh nhất thập kỷ vẫn trải qua những nhịp giảm sâu trước khi bước vào chu kỳ bùng nổ mới.",
     ["nvidia sập 50%", "nvidia arm 40 tỷ", "lịch sử cổ phiếu nvidia"], ["#nvidia", "#chungkhoan"],
     "Trước khi chạm đỉnh 5,8 nghìn tỷ đô, cổ phiếu Nvidia từng 2 lần sập hơn một nửa vào năm 2018 và 2022 🐧 Xem Phần 7: cơn sóng ChatGPT biến đổi công ty này ra sao.",
     "Bạn có đủ lì để giữ một cổ phiếu tăng trưởng qua 2 lần chia đôi không? Comment cho mình biết nhé 👇"),
    ("07-con-song-chatgpt-5800-ty",
     "Cơn sóng ChatGPT đưa Nvidia thành đế chế 5,8 nghìn tỷ đô #Shorts",
     "Video phân tích bước ngoặt giúp Nvidia từ một hãng chip game trở thành đế chế chip AI trị giá gần 5,8 nghìn tỷ đô. Khi OpenAI ra mắt ChatGPT vào tháng 11/2022 và đạt 100 triệu người dùng sau 2 tháng, nhu cầu chip trung tâm dữ liệu H100 tăng vọt trên toàn cầu, đưa vốn hoá Nvidia vượt mốc 1 nghìn tỷ đô năm 2023 và gần 5,8 nghìn tỷ đô sau đó. Bài học đầu tư và kinh doanh quan trọng rút ra: Nvidia không đoán trước được ChatGPT, nhưng họ sống đủ lâu qua các chu kỳ sập và chuẩn bị sẵn hạ tầng để đứng đúng chỗ khi cơn sóng lớn nhất tới.",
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
