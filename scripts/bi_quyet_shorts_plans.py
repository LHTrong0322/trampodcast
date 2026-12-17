"""Tạo kế hoạch đăng 7 Short 7 bí quyết làm giàu của người Nhật (và xếp lại lịch toàn bộ 34 Short sắp đăng theo thứ tự video dài, 2 Short/ngày lúc 11:00 và 18:00 VN từ 18/12/2026).
Đồng bộ YouTube + Facebook + TikTok (tiêu đề TikTok khớp YouTube), bình luận Telegram sau 5 phút, ảnh bìa thumb_late.
"""
import json
import shutil
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

REPO = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
LONG = "https://youtu.be/TaAKKE3FdOU"
TG = "https://t.me/SmartPanda0322"
VN = timezone(timedelta(hours=7))
BASE_TAGS = [
    "bí quyết làm giàu", "người nhật", "lương thấp", "tiết kiệm tiền",
    "quản lý chi tiêu", "tài chính cá nhân", "đầu tư tài chính", "tư duy làm giàu",
    "tự do tài chính", "kiến thức tài chính",
]

# (file_slug, tiêu đề YouTube, đoạn mở mô tả, thẻ riêng, hashtag riêng, câu Facebook/TikTok, câu hỏi bình luận)
S = [
    ("kakeibo-ghi-tay-de-thay-dau",
     "7 bí quyết làm giàu của người Nhật (P1): Kakeibo ghi tay để thấy đau #Shorts",
     "Video giải thích bí quyết Kakeibo, phương pháp quản lý chi tiêu gia đình bằng sổ tay có từ năm 1904 của người Nhật giúp người lương 12 triệu kiểm soát dòng tiền. Thay vì dùng app rồi lướt qua con số vô cảm, việc viết tay từng khoản chi giúp não chậm lại và cảm nhận thật sự cảm giác mất tiền, từ đó phát hiện hơn 2 triệu đồng rò rỉ mỗi tháng từ đặt đồ ăn, mua sắm online và subscription không dùng tới. Nội dung nhấn mạnh thứ tự đúng: ghi tiền để dành trước, tiền tiêu sau. Phù hợp cho người đi làm lương thấp, Gen Z hay hết tiền cuối tháng và người mới học tài chính cá nhân.",
     ["kakeibo", "quản lý chi tiêu cá nhân", "sổ chi tiêu"], ["#taichinhcanhan", "#kakeibo"],
     "Viết tay từng khoản chi vào cuốn sổ 15 nghìn, Khoa phát hiện hơn 2 triệu mỗi tháng đang bốc hơi vào đồ ăn app và gói đăng ký không dùng tới 🐧",
     "Bạn có đang ghi chép chi tiêu hằng ngày hay cứ hết tháng mới giật mình? Comment cho mình biết nhé 👇"),

    ("hara-hachi-bu-chi-tieu-80",
     "7 bí quyết làm giàu của người Nhật (P2): Hara hachi bu chỉ tiêu 80% #Shorts",
     "Video phân tích cách người Nhật áp dụng triết lý Hara hachi bu của đảo Okinawa, chỉ ăn tới khi no 80% để sống thọ, vào việc quản lý đồng lương hằng tháng. Thay vì tiêu 100% thu nhập tới khi rỗng ví, bạn đặt luật chỉ tiêu tối đa 80% và chuyển ngay 20% sang tài khoản riêng ngay ngày mùng 1 khi lương vừa về, không đợi tới cuối tháng. Với mức lương 12 triệu, 20% tương đương 2,4 triệu được bảo vệ an toàn trước khi kịp bị tiêu vào những bữa tối ngẫu hứng. Phù hợp cho người muốn hình thành thói quen trích tiết kiệm tự động.",
     ["hara hachi bu", "tiết kiệm 20%", "lương 12 triệu"], ["#taichinhcanhan", "#tietkiemtien"],
     "Người đảo Okinawa chỉ ăn no 80% để sống thọ, còn người giữ tiền giỏi chỉ tiêu 80% lương và cất ngay 20% vào ngày mùng 1 🐧",
     "Lương về bạn thường trích tiết kiệm trước hay tiêu xong cuối tháng còn bao nhiêu mới cất? Comment nhé 👇"),

    ("kaizen-moi-thang-tot-len",
     "7 bí quyết làm giàu của người Nhật (P3): Kaizen mỗi tháng tốt lên 1% #Shorts",
     "Video kể câu chuyện áp dụng triết lý Kaizen, cải tiến nhỏ liên tục của các nhà máy Nhật Bản sau Thế chiến thứ hai, vào hành trình tích luỹ tài chính cá nhân. Khi đặt mục tiêu tiết kiệm quá lớn dễ dẫn đến bỏ cuộc sau một tuần, Kaizen giúp bạn bắt đầu từ con số vừa sức như 1 triệu rồi mỗi tháng chỉ sửa một việc nhỏ: bớt hai đơn đồ ăn, huỷ một gói thuê bao, tăng thêm 200 nghìn để dành. Sau 6 tháng không đau đớn, mức tích luỹ đã tăng gần gấp ba lên 2,8 triệu mỗi tháng. Bài học cốt lõi: quyết tâm lớn thì gãy, thói quen nhỏ thì bền.",
     ["kaizen", "thói quen tài chính", "tiết kiệm tiền hiệu quả"], ["#taichinhcanhan", "#kaizen"],
     "Đặt mục tiêu để dành 5 triệu một tháng rồi bỏ cuộc sau 1 tuần, hay tăng đều 200 nghìn mỗi tháng theo kiểu Kaizen để 6 tháng sau nhân gần gấp 3? 🐧",
     "Tháng này bạn có thể cắt giảm một khoản nhỏ nào (200k) mà không thấy áp lực không? Comment nhé 👇"),

    ("mottainai-dung-phi-thu-dang-co",
     "7 bí quyết làm giàu của người Nhật (P4): Mottainai đừng phí thứ đang có #Shorts",
     "Video phân tích tư duy Mottainai của người Nhật, trân trọng và dùng hết giá trị của đồ vật thay vì chạy theo trào lưu mua mới trả góp 0%. Khi điện thoại vỡ màn hình và laptop chạy chậm, thay vì bỏ 30 triệu mua máy mới, việc thay màn hình và nâng cấp RAM chỉ tốn 2,2 triệu, giúp giữ lại gần 28 triệu đồng tiền mặt; cộng thêm thanh lý đồ cũ không dùng trong tủ để đưa thẳng vào quỹ tiết kiệm. Bài học giàu lên thực tế: phần lớn sự giàu có không chỉ đến từ kiếm nhiều hơn mà từ việc ngừng lãng phí thứ mình đang có.",
     ["mottainai", "sống tối giản", "trả góp 0%"], ["#taichinhcanhan", "#mottainai"],
     "Điện thoại vỡ màn hình, laptop chạy chậm: bỏ 30 triệu mua máy mới trả góp hay sửa 2,2 triệu để giữ lại gần 28 triệu tiền mặt? 🐧",
     "Lần gần nhất bạn sửa đồ cũ hoặc bán thanh lý đồ không dùng để giữ tiền là khi nào? Comment nhé 👇"),

    ("shoshin-tam-nguoi-moi-bat-dau",
     "7 bí quyết làm giàu của người Nhật (P5): Shoshin tâm người mới bắt đầu #Shorts",
     "Video giải thích khái niệm Shoshin trong Thiền Nhật Bản, tâm thế của người mới bắt đầu, giúp nhà đầu tư cá nhân tránh cái bẫy all-in theo tin đồn rồi cắt lỗ trong hoảng loạn. Thay vì nghe lời mách mã cổ phiếu sắp x2 mà không hiểu công ty làm gì, người giữ tâm Shoshin tự hỏi 3 câu trước khi xuống tiền: mình có thật sự hiểu nó không, nếu giảm 20% thì sao, và khi nào cần dùng tới tiền này? Sau 3 tháng học về quỹ mở, quỹ ETF VN30, DCA và lạm phát, họ đầu tư đều đặn 1 triệu mỗi tháng thay vì đánh bạc theo cảm xúc.",
     ["shoshin", "đầu tư cho người mới", "dca quỹ chỉ số"], ["#dautuchungkhoan", "#shoshin"],
     "Nghe mách mã cổ phiếu sắp x2 rồi dồn hết tiền vào, giảm giá 2 tuần là hoảng bán lỗ 🐧 Người giữ tâm Shoshin chỉ hỏi đúng 1 câu: mình có thật sự hiểu nó không?",
     "Trước khi mua một tài sản nào đó, bạn có tự hỏi 3 câu kiểm tra rủi ro không? Comment cho mình biết nhé 👇"),

    ("gaman-ngoi-yen-khi-thi-truong-sap",
     "7 bí quyết làm giàu của người Nhật (P6): Gaman tâm bất biến khi sập #Shorts",
     "Video phân tích sức mạnh của Gaman, sự kiên nhẫn và bản lĩnh giữ phẩm giá trong lúc khó khăn của người Nhật, khi áp dụng vào những đợt thị trường chứng khoán sập gần 20%. Khi tài khoản bốc hơi hơn 3 triệu và bạn bè rủ bán tháo cắt lỗ, người hiểu Gaman mở lại ghi chú mục tiêu 15 năm để nhận ra chỉ có con số trên màn hình thay đổi chứ kế hoạch dài hạn không đổi. Nhờ tiếp tục DCA đều khi quỹ đang rẻ, 2 năm sau khi thị trường hồi phục và vượt đỉnh cũ, người trụ lại là người hưởng trọn thành quả.",
     ["gaman", "tâm lý đầu tư", "thị trường sập"], ["#dautuchungkhoan", "#gaman"],
     "Thị trường sập 20%, nhóm chat hoảng loạn đòi bán sạch, còn người có bản lĩnh Gaman mở lại mục tiêu 15 năm và tiếp tục DCA lúc giá rẻ 🐧",
     "Lúc thị trường đỏ lửa 20%, bạn thường giữ kỷ luật DCA hay bị tâm lý muốn bán tháo? Comment nhé 👇"),

    ("shokunin-gioi-nghe-tang-thu-nhap",
     "7 bí quyết làm giàu của người Nhật (P7): Shokunin giỏi nghề tăng thu nhập #Shorts",
     "Video chia sẻ bí quyết cuối cùng của người Nhật: Shokunin, tinh thần người thợ bậc thầy không ngừng giỏi lên trong nghề để mở rộng đầu vào thu nhập. Tiết kiệm chỉ giúp bạn đi tới một giới hạn nhất định, còn tay nghề mới đưa bạn đi xa: học đều đặn 1 tiếng mỗi tối giúp thu nhập tăng từ 12 triệu lên 18 triệu rồi 26 triệu. Mẹo lặng lẽ của người giàu là khi thu nhập tăng gấp đôi, mức sống vẫn giữ gần mức cũ để toàn bộ phần dư chảy thẳng vào đầu tư, thay vì nâng cấp điện thoại hay trả góp xe đắt tiền.",
     ["shokunin", "tăng thu nhập", "nâng cao tay nghề"], ["#taichinhcanhan", "#shokunin"],
     "Tiết kiệm chỉ đưa bạn tới một mức, tay nghề mới đưa bạn đi xa 🐧 Nhưng mẹo lặng lẽ nhất là: lương tăng từ 12 triệu lên 26 triệu mà mức sống vẫn giữ gần như cũ.",
     "Bạn đang dành bao nhiêu thời gian mỗi ngày để mài sắc kỹ năng kiếm tiền chính của mình? Comment nhé 👇"),
]


def build_bi_quyet_plans():
    out = []
    thumbs_dir = REPO / "scripts/posts/thumbs"
    thumbs_dir.mkdir(parents=True, exist_ok=True)
    for k, (slug, title, desc, tags, hs, fbcap, q) in enumerate(S):
        n = k + 1
        tag = f"bi-quyet-1512-s{n:02d}"
        seen, tg_list = set(), []
        for t in tags + BASE_TAGS:
            if t.lower() not in seen and sum(len(x) + 1 for x in tg_list) + len(t) <= 460 and len(tg_list) < 15:
                seen.add(t.lower())
                tg_list.append(t)
        hashtags = " ".join(["#Shorts"] + hs[:2])
        ydesc = (
            desc + "\n\n"
            + f"▶ Xem trọn 7 bí quyết làm giàu của người Nhật: {LONG}\n"
            + f"💬 Telegram: {TG}\n\n🐧 Smart Penguin Insights · @Trong0322\n\n{hashtags}"
        )
        fht = " ".join(hs[:2] + ["#lamgiau"])
        cap = f"{fbcap}\n\n{q}\n\n{fht}"
        tt_title = title.replace(" #Shorts", "").strip()
        tt = f"{tt_title}\n\n{fbcap}\n\n{q}\n\nXem bản đầy đủ trên YouTube: Smart Penguin Insights\n\n{fht}"
        cmt = f"{q}\n🐧 Cả nhà join group Telegram để nhận nhiều insights sớm hơn nhé 👉 {TG}"
        plan = {
            "tag": tag,
            "approved_by": f"Trọng 17/12 (VN): đặt lịch 7 Short 7 bí quyết người Nhật 2 bài/ngày (11:00 và 18:00), Short {n:02d}",
            "release": "shorts-7-bi-quyet-1512",
            "file": f"bi-quyet-nhat-{n:02d}-{slug}-9x16.mp4",
            "youtube": {
                "item": "short1",
                "publish_at": "",
                "playlist": "Shorts insight",
                "title": title,
                "description": ydesc,
                "tags": tg_list,
                "comment": cmt,
                "comment_at": "",
                "thumb_late": f"scripts/posts/thumbs/{tag}.jpg",
            },
            "facebook": {
                "item": "short1",
                "publish_unix": 0,
                "caption": cap,
                "comment": cmt,
                "comment_at": "",
            },
            "tiktok": {"caption": tt},
        }
        out.append(plan)
        src_thumb = REPO / f"work/7-bi-quyet/covers/bi-quyet-nhat-{n:02d}-thumb.jpg"
        if src_thumb.exists():
            shutil.copy2(src_thumb, thumbs_dir / f"{tag}.jpg")
    return out


def assign_schedule():
    """Xếp lại lịch 34 Short chưa công khai theo thứ tự video dài (Buffett 14/12 -> 10 mô hình 16/12 -> 7 bí quyết 17/12 -> Nvidia 19/12),
    mỗi ngày 2 khung giờ 11:00 và 18:00 VN bắt đầu từ 18/12/2026."""
    bi_quyet = {p["tag"]: p for p in build_bi_quyet_plans()}
    ordered_tags = (
        [f"buffett-1212-s{i:02d}" for i in range(6, 16)]
        + [f"mo-hinh-1612-s{i:02d}" for i in range(1, 11)]
        + [f"bi-quyet-1512-s{i:02d}" for i in range(1, 8)]
        + [f"nvidia-1412-s{i:02d}" for i in range(1, 8)]
    )
    start_day = datetime(2026, 12, 18, 0, 0, tzinfo=VN)
    slots = [(11, 0), (18, 0)]
    for k, tag in enumerate(ordered_tags):
        day = start_day + timedelta(days=k // 2)
        hr, mn = slots[k % 2]
        when = day.replace(hour=hr, minute=mn)
        at = when.astimezone(timezone.utc)
        at_str = at.strftime("%Y-%m-%dT%H:%M:%SZ")
        cmt_str = (at + timedelta(minutes=5)).strftime("%Y-%m-%dT%H:%M:%SZ")
        p_path = REPO / "scripts/posts" / f"{tag}.json"
        plan = bi_quyet[tag] if tag in bi_quyet else json.loads(p_path.read_text(encoding="utf-8"))
        plan["youtube"]["publish_at"] = at_str
        if plan["youtube"].get("comment"):
            plan["youtube"]["comment_at"] = cmt_str
        if plan.get("facebook"):
            plan["facebook"]["publish_unix"] = int(at.timestamp())
            if plan["facebook"].get("comment"):
                plan["facebook"]["comment_at"] = cmt_str
        raw = json.dumps(plan, ensure_ascii=False)
        assert "—" not in raw and "–" not in raw
        assert "nhỏ lẻ" not in raw
        assert len(plan["youtube"]["title"]) <= 100, plan["youtube"]["title"]
        if plan.get("facebook"):
            assert "http" not in plan["facebook"]["caption"]
        if plan.get("tiktok"):
            assert "http" not in plan["tiktok"]["caption"]
        p_path.write_text(json.dumps(plan, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"{when:%Y-%m-%d %H:%M} VN | {tag}")


if __name__ == "__main__":
    assign_schedule()
