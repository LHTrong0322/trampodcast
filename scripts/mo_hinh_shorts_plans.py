"""Tạo kế hoạch đăng 10 Short 10 mô hình kinh doanh tự động vốn nhỏ (2 Short/ngày: 11:00 và 18:00 giờ VN từ 06/01/2027 đến 10/01/2027).
Đồng bộ YouTube + Facebook + TikTok (tiêu đề TikTok khớp YouTube), bình luận Telegram sau 5 phút, ảnh bìa thumb_late.
"""
import json
import shutil
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

REPO = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
LONG = "https://youtu.be/JOp52WKwA90"
TG = "https://t.me/SmartPanda0322"
VN = timezone(timedelta(hours=7))
BASE_TAGS = [
    "mô hình kinh doanh", "kinh doanh tự động", "vốn nhỏ", "thu nhập thụ động",
    "kinh doanh vốn nhỏ", "tài chính cá nhân", "tư duy làm giàu", "kiến thức tài chính",
    "tự do tài chính", "bí quyết thành công",
]

# (file_slug, tiêu đề YouTube, đoạn mở mô tả, thẻ riêng, hashtag riêng, câu Facebook/TikTok, câu hỏi bình luận)
S = [
    ("may-pha-ca-phe-tu-dong",
     "Mô hình giúp bạn kiếm tiền trong lúc ngủ (P1): Máy pha cà phê tự động #Shorts",
     "Video phân tích mô hình máy pha cà phê hạt tự động đặt tại chung cư, tòa nhà văn phòng, bệnh viện hoặc trường đại học giúp tạo thu nhập thụ động 24/7 mà không cần bỏ 300 đến 500 triệu thuê mặt bằng hay quản lý nhân viên. Khách hàng chỉ cần chọn món, quét mã QR thanh toán và nhận ly cà phê pha máy trong chưa đầy một phút, còn chủ máy chỉ định kỳ 1 đến 2 ngày nạp nguyên liệu và vệ sinh. Nội dung giải thích đòn tâm lý cốt lõi trong kinh doanh dịch vụ: lúc 7 giờ 30 sáng vội đi làm, khách hàng trả tiền cho sự tiện lợi và tốc độ. Phù hợp cho người muốn khởi nghiệp vốn nhỏ và tìm kiếm dòng tiền lặp lại tại Việt Nam.",
     ["máy pha cà phê", "kinh doanh cà phê", "cà phê tự động"], ["#kinhdoanh", "#caphe"],
     "Không cần 300 đến 500 triệu mở quán hay thuê nhân viên, một chiếc máy pha cà phê hạt tự động đặt đúng chỗ có thể bán hàng 24/7 ngay cả khi bạn đang ngủ 🐧",
     "Bạn thấy đặt máy pha cà phê tự động ở chung cư hay tòa nhà văn phòng ngon hơn? Comment cho mình biết nhé 👇"),

    ("in-theo-yeu-cau-pod",
     "Mô hình giúp bạn kiếm tiền trong lúc ngủ (P2): Print on Demand 0 tồn kho #Shorts",
     "Video giải mã mô hình kinh doanh Print-on-Demand (POD), in theo yêu cầu giúp người bán áo thun, ốp lưng hay đồ lưu niệm loại bỏ hoàn toàn rủi ro ôm hàng tồn kho hàng trăm triệu. Bạn chỉ tập trung tạo file thiết kế bắt trúng tâm lý một ngách khách hàng rồi đăng lên Etsy, Amazon, TikTok Shop hoặc kết nối xưởng in trong nước; chiếc áo chỉ được sản xuất và giao đi sau khi khách đã thanh toán. Nội dung làm rõ khái niệm đòn bẩy số: tài sản lớn nhất không phải nhà xưởng mà là thư viện mẫu thiết kế tự động mang về đơn hàng nhiều tháng liền. Phù hợp cho người mới kinh doanh online ít vốn và dân thiết kế.",
     ["print on demand", "bán áo thun online", "kinh doanh online"], ["#kinhdoanh", "#pod"],
     "Sợ bỏ cả trăm triệu ôm 500 cái áo về rồi nằm đắp chiếu? Print-on-Demand giúp chiếc áo chỉ được in sau khi khách đã chuyển khoản 🐧",
     "Bạn từng thử bán hàng theo mô hình Print-on-Demand hay sản phẩm ngách nào chưa? Comment cho mình biết nhé 👇"),

    ("kho-luu-tru-mini",
     "Mô hình giúp bạn kiếm tiền trong lúc ngủ (P3): Kho lưu trữ mini tự quản #Shorts",
     "Video giới thiệu mô hình kho lưu trữ mini tự quản (Self-Storage) nhắm tới cư dân chung cư nội đô chật chội và hàng trăm nghìn chủ shop bán hàng online trên Shopee, TikTok Shop cần chỗ cất hàng gọn gàng giá hợp lý. Bằng cách thuê mặt bằng tầng hầm hoặc hẻm lớn, chia thành các ô kho 2 đến 10 mét vuông gắn camera và khóa điện tử quét mã QR ra vào 24/7, chủ đầu tư tạo ra dòng tiền cho thuê lặp lại mỗi tháng mà không cần nhân viên trực. Đòn tâm lý đắt giá: khi khách đã dọn hàng vào kho, họ rất ngại chuyển đi chỗ khác. Phù hợp cho người tìm mô hình cho thuê tài sản và thu nhập thụ động ổn định.",
     ["kho lưu trữ mini", "self storage", "cho thuê kho"], ["#kinhdoanh", "#thunhapthudong"],
     "Nhà chung cư ngày càng chật, chủ shop online lại cần chỗ cất hàng gọn nhẹ 🐧 Kho lưu trữ mini tự quản quét QR 24/7 giúp bạn thu tiền thuê đều đặn mỗi tháng.",
     "Theo bạn mô hình kho mini này đặt ở quận nào dễ full phòng nhất? Comment cho mình biết nhé 👇"),

    ("ban-template-tai-lieu-so",
     "Mô hình giúp bạn kiếm tiền trong lúc ngủ (P4): Bán Template & tài liệu số #Shorts",
     "Video hướng dẫn mô hình kinh doanh sản phẩm số gần như 0 đồng vốn: tạo một lần bộ template Excel tính giá vốn và lãi lỗ cho chủ shop, bảng Notion quản lý chi tiêu cho sinh viên, hoặc bộ template Canva và hợp đồng cho freelancer rồi bán đi bán lại hàng nghìn lần. Khi gắn thanh toán mã QR tự động gửi link tải qua email hoặc Zalo, người bán không cần kho bãi, không tồn kho và không lo shipper. Nội dung nhấn mạnh tư duy tách thời gian khỏi thu nhập: xây tài sản số một lần để internet tự động phân phối thay bạn. Phù hợp cho sinh viên, dân văn phòng làm thêm ngoài giờ (side hustle) và người mới bắt đầu.",
     ["bán template", "sản phẩm số", "kiếm tiền online"], ["#kinhdoanh", "#sanphamso"],
     "Tạo ra một bộ template Excel, Notion hay Canva thật chỉn chu một lần, rồi bán đi bán lại hàng nghìn lần mà không tốn kho bãi hay shipper 🐧",
     "Bạn đang giỏi làm mẫu Excel, Notion hay Canva để đóng gói thành sản phẩm số? Comment cho mình biết nhé 👇"),

    ("giat-say-ve-sinh-giay-247",
     "Mô hình giúp bạn kiếm tiền trong lúc ngủ (P5): Giặt sấy & vệ sinh giày 24/7 #Shorts",
     "Video phân tích mô hình tiệm giặt sấy tự động 24/7 kết hợp máy vệ sinh giày sneaker và khử khuẩn mũ bảo hiểm đặt ở chân chung cư, khu trọ sinh viên hoặc phòng gym. Vào mùa mưa hoặc mùa nồm ẩm, người trẻ sẵn sàng mang đồ tới bỏ vào máy, quét mã QR thanh toán và đợi 15 đến 45 phút để lấy đồ sạch thơm mà không cần nhân viên ghi phiếu. Bài học kinh doanh cốt lõi: những mô hình tự động bền vững nhất thường bán giải pháp cho những việc người ta cực kỳ lười tự làm nhưng lại muốn bảo vệ món đồ quý. Phù hợp cho nhà đầu tư vốn vừa muốn xây dựng hệ thống dịch vụ tự động hóa.",
     ["giặt sấy tự động", "vệ sinh giày", "tiệm giặt 24/7"], ["#kinhdoanh", "#giatsay"],
     "Mùa mưa quần áo phơi mãi không khô, giày sneaker tiền triệu lại ngại bỏ máy giặt thường 🐧 Tiệm giặt sấy và vệ sinh giày 24/7 quét QR ăn tiền nhờ bán đúng sự tiện lợi.",
     "Bạn đã từng dùng máy giặt sấy hay máy vệ sinh mũ bảo hiểm tự động chưa? Comment trải nghiệm nhé 👇"),

    ("vibe-coding-ban-web-tool",
     "Mô hình giúp bạn kiếm tiền trong lúc ngủ (P6): Vibe Coding bán web & tool #Shorts",
     "Video bóc tách cơ hội kiếm tiền mới từ làn sóng Vibe Coding: dùng công cụ AI lập trình để biến mô tả ý tưởng bằng ngôn ngữ tự nhiên thành website đặt lịch cho spa, nha khoa, trang giới thiệu homestay hoặc tool nhỏ tính giá vốn và tạo báo giá PDF cho chủ shop chỉ trong vài giờ. Bạn có thể đóng gói làm một lần, đổi tên và logo trong 15 phút để bán trọn gói hoặc thu phí duy trì 199 nghìn đến 500 nghìn mỗi tháng cho hàng trăm chủ tiệm cùng ngành. Đòn tâm lý thực tế: chủ doanh nghiệp nhỏ không quan tâm bạn code giỏi cỡ nào, họ chỉ trả tiền nếu công cụ giúp họ tiết kiệm 30 phút mỗi ngày hoặc bán thêm đơn.",
     ["vibe coding", "làm web bằng ai", "bán phần mềm"], ["#kinhdoanh", "#vibecoding"],
     "Không cần học code nhiều năm, với Vibe Coding bạn mô tả bằng tiếng Việt để AI dựng web và tool nhỏ bán cho spa, homestay, chủ shop thu phí mỗi tháng 🐧",
     "Bạn muốn dùng Vibe Coding để làm tool giải quyết nỗi đau nào đầu tiên? Comment cho mình biết nhé 👇"),

    ("rap-chieu-phim-mini-di-dong",
     "Mô hình giúp bạn kiếm tiền trong lúc ngủ (P7): Thuê rạp phim mini di động #Shorts",
     "Video giới thiệu mô hình cho thuê combo rạp chiếu phim mini di động chỉ với số vốn đầu tư ban đầu khoảng 10 đến 20 triệu đồng gồm máy chiếu mini nét cao, màn chiếu xếp gọn, loa Bluetooth và dây đèn decor ấm áp. Đối tượng khách thuê rất rộng: các cặp đôi tổ chức sinh nhật hoặc cầu hôn tại phòng trọ, nhóm bạn đi cắm trại glamping cuối tuần, hay gia đình tổ chức tiệc nhỏ tại nhà với giá thuê 300 đến 600 nghìn mỗi ngày. Đòn tâm lý mua hàng đắt giá: không ai muốn bỏ 20 triệu mua rạp phim chỉ để dùng vài lần một năm, nhưng ai cũng sẵn sàng trả vài trăm nghìn cho một buổi tối đáng nhớ.",
     ["rạp phim mini", "cho thuê máy chiếu", "kinh doanh vốn nhỏ"], ["#kinhdoanh", "#vonnho"],
     "Chỉ với 10 đến 20 triệu đầu tư một bộ máy chiếu mini bỏ gọn cốp xe, cho thuê 300 đến 600 nghìn mỗi tối là vài chục lượt đã hoàn vốn 🐧",
     "Bạn thấy combo rạp phim mini này cho cặp đôi hay nhóm đi camping thuê dễ chốt đơn hơn? Comment nhé 👇"),

    ("ban-ban-do-du-lich-so",
     "Mô hình giúp bạn kiếm tiền trong lúc ngủ (P8): Bán bản đồ du lịch số #Shorts",
     "Video phân tích mô hình bán bản đồ du lịch tương tác và cẩm nang insights địa phương tại các điểm hot như Đà Lạt, Phú Quốc, Hội An hay Sa Pa. Thay vì để du khách mất cả tuần tự lọc homestay thật giả, quán ăn chuẩn gu bản địa hay điểm check-in đáng tiền, bạn tổng hợp thành một bản đồ số chất lượng một lần duy nhất rồi gắn thanh toán mã QR tự động gửi link lúc nửa đêm hay sáng sớm, kèm hoa hồng đặt phòng. Bài học tâm lý: khách hàng không mua bản đồ vì thích địa lý, họ trả vài chục đến vài trăm nghìn để mua sự rõ ràng và cảm giác yên tâm khi đi du lịch.",
     ["bản đồ du lịch", "kinh doanh du lịch", "sản phẩm số"], ["#kinhdoanh", "#dulich"],
     "Khách đi Đà Lạt, Phú Quốc sợ nhất mất thời gian tìm chỗ ăn ngon, ở đẹp 🐧 Gói bộ insights địa phương thành bản đồ số bán tự động qua QR, đính kèm link đặt phòng ăn thêm hoa hồng.",
     "Nếu làm bản đồ du lịch số đầu tiên, bạn sẽ chọn Đà Lạt, Phú Quốc hay thành phố nào? Comment nhé 👇"),

    ("may-kem-keo-bong-robot",
     "Mô hình giúp bạn kiếm tiền trong lúc ngủ (P9): Máy kem & kẹo bông robot #Shorts",
     "Video giải mã sức hút của mô hình máy bán kem tươi và kẹo bông gòn robot tự động đặt tại trung tâm thương mại, phố đi bộ và khu vui chơi trẻ em. Thay vì thuê cửa hàng lớn và trả lương cho 3 đến 4 nhân viên đứng ca, toàn bộ quy trình từ chọn vị kem, chọn topping, tạo hình kẹo bông đến quét QR thanh toán được thu gọn vào chưa đầy 2 mét vuông sàn. Đòn tâm lý ăn tiền: khách hàng vừa được tự chọn theo ý thích vừa được xem cánh tay robot biểu diễn ngay trước mắt, biến một cây kem 30 nghìn thành trải nghiệm giải trí đáng để phụ huynh rút ví và Gen Z quay clip.",
     ["máy bán kem tự động", "máy kẹo bông robot", "kinh doanh tự động"], ["#kinhdoanh", "#tudonghoa"],
     "Gói gọn cả tiệm kem vào chưa đầy 2 mét vuông sàn với cánh tay robot biểu diễn 🐧 Bạn không chỉ bán cây kem 30 nghìn, bạn đang bán một trải nghiệm giải trí.",
     "Bạn có sẵn sàng trả thêm tiền để xem robot tự làm kem hay kẹo bông ngay trước mắt không? Comment nhé 👇"),

    ("cho-thue-thiet-bi-chuyen-dung",
     "Mô hình giúp bạn kiếm tiền trong lúc ngủ (P10): Cho thuê thiết bị chuyên dụng #Shorts",
     "Video phân tích quy luật vàng của ngành cho thuê thiết bị và dụng cụ chuyên dụng: người hiện đại sẵn sàng trả tiền cho quyền sử dụng thay vì quyền sở hữu. Từ đồ cắm trại camping, máy ảnh, gimbal, flycam cho chuyến du lịch cuối tuần đến máy rửa xe cao áp, máy khoan hay máy hút bụi công nghiệp dùng vài ngày sửa nhà, ít ai muốn bỏ 5 đến 100 triệu mua mới để rồi bỏ xó cả năm. Bằng cách đầu tư một ngách hiểu rõ, cho đặt lịch online, thanh toán và đặt cọc qua QR, tài sản sẽ tự thu hồi vốn sau vài chục lượt thuê và tiếp tục tạo dòng tiền lặp lại.",
     ["cho thuê thiết bị", "cho thuê đồ camping", "cho thuê máy ảnh"], ["#kinhdoanh", "#chothue"],
     "Ít ai muốn bỏ cả chục triệu mua đồ camping, flycam hay máy rửa xe cao áp rồi cả năm dùng đúng 2 lần 🐧 Đầu tư một lần cho thuê quay vòng là cách thu tiền lặp lại cực bền.",
     "Trong các món đồ camping, máy ảnh hay máy gia dụng, bạn thấy món nào nhu cầu thuê cao nhất? Comment nhé 👇"),
]


def plans():
    out = []
    start_day = datetime(2027, 1, 6, 0, 0, tzinfo=VN)
    slots = [(11, 0), (18, 0)]
    for k, (slug, title, desc, tags, hs, fbcap, q) in enumerate(S):
        title = title.split(": ", 1)[0] + " #Shorts"   # Trọng 17/12: tiêu đề giống chữ trên ảnh bìa, bỏ phần gợi ý sau dấu hai chấm
        n = k + 1
        tag = f"mo-hinh-1612-s{n:02d}"
        day = start_day + timedelta(days=k // 2)
        hr, mn = slots[k % 2]
        when = day.replace(hour=hr, minute=mn)
        at = when.astimezone(timezone.utc)
        cmt_at = (at + timedelta(minutes=5)).strftime("%Y-%m-%dT%H:%M:%SZ")
        seen, tg_list = set(), []
        for t in tags + BASE_TAGS:
            if t.lower() not in seen and sum(len(x) + 1 for x in tg_list) + len(t) <= 460 and len(tg_list) < 15:
                seen.add(t.lower())
                tg_list.append(t)
        hashtags = " ".join(["#Shorts"] + hs[:2])
        ydesc = (
            desc + "\n\n"
            + f"▶ Xem trọn 10 mô hình kinh doanh tự động vốn nhỏ: {LONG}\n"
            + f"💬 Telegram: {TG}\n\n🐧 Smart Penguin Insights · @Trong0322\n\n{hashtags}"
        )
        fht = " ".join(hs[:2] + ["#taichinhcanhan"])
        cap = f"{fbcap}\n\n{q}\n\n{fht}"
        tt_title = title.replace(" #Shorts", "").strip()
        tt = f"{tt_title}\n\n{fbcap}\n\n{q}\n\nXem bản đầy đủ trên YouTube: Smart Penguin Insights\n\n{fht}"
        cmt = f"{q}\n🐧 Cả nhà join group Telegram để nhận nhiều insights sớm hơn nhé 👉 {TG}"
        plan = {
            "tag": tag,
            "approved_by": f"Trọng 16/12 (VN): đặt lịch 10 Short 10 mô hình 2 bài/ngày (11:00 và 18:00), Short {n:02d} lúc {when:%H:%M %d/%m/%Y}",
            "release": "shorts-10-mo-hinh-1612",
            "file": f"mo-hinh-short-{n:02d}-{slug}-9x16.mp4",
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
    thumbs_dir = REPO / "scripts/posts/thumbs"
    thumbs_dir.mkdir(parents=True, exist_ok=True)
    for k, p in enumerate(ps):
        raw = json.dumps(p, ensure_ascii=False)
        assert "—" not in raw and "–" not in raw
        assert "nhỏ lẻ" not in raw
        assert len(p["youtube"]["title"]) <= 100, p["youtube"]["title"]
        assert "http" not in p["facebook"]["caption"] and "http" not in p["tiktok"]["caption"]
        (REPO / "scripts/posts" / f"{p['tag']}.json").write_text(json.dumps(p, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        src_thumb = REPO / f"work/10-mo-hinh/covers/mo-hinh-short-{k + 1:02d}-thumb.jpg"
        if src_thumb.exists():
            shutil.copy2(src_thumb, thumbs_dir / f"{p['tag']}.jpg")
    print("ok", len(ps))
