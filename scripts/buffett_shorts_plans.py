"""Tạo kế hoạch đăng 15 Short Buffett (YouTube + Facebook Reel qua social_schedule.py, TikTok qua vidIQ).
Trọng 12/12: mỗi ngày 1 Short lúc 18:00 VN, ngày trống, đồng bộ Facebook + TikTok, SEO riêng từng video."""
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

REPO = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/home/claude/trampodcast")
LONG = "https://youtu.be/gRqup_EkP64"
TG = "https://t.me/SmartPanda0322"
VN = timezone(timedelta(hours=7))
START = datetime(2026, 12, 15, 18, 0, tzinfo=VN)
BASE_TAGS = ["warren buffett", "berkshire hathaway", "cuộc đời warren buffett", "warren buffett đầu tư",
             "đầu tư giá trị", "tư duy làm giàu", "bí quyết đầu tư", "đầu tư tài chính", "kiến thức tài chính"]

# (file, tiêu đề YouTube, đoạn mở mô tả, thẻ riêng, hashtag riêng, câu Facebook/TikTok, câu hỏi bình luận)
S = [
 ("01-bua-sang-3-17-do",
  "Tỷ phú 150 tỷ đô ăn sáng 3,17 đô: sự thật về Warren Buffett (P1) #Shorts",
  "Warren Buffett để lại khoảng 150 tỷ đô nhưng cả đời chưa trả quá 3,17 đô cho bữa sáng, món ăn còn tuỳ thị trường xanh hay đỏ. Nhưng nếu bạn tin cụ giàu nhờ ăn sáng 3 đô và cứ mua rồi ngồi yên, bạn đang tin vào phiên bản dễ mất tiền nhất. Phần 2 kể sự thật ít ai nói.",
  ["warren buffett bữa sáng", "warren buffett tiết kiệm", "warren buffett qua đời"], ["#warrenbuffett", "#tuduylamgiau"],
  "Tỷ phú 150 tỷ đô mà bữa sáng chưa bao giờ quá 3,17 đô, còn món gì thì tuỳ thị trường xanh hay đỏ 🐧 Nhưng giàu nhờ ăn sáng 3 đô là phiên bản dễ mất tiền nhất. Xem Phần 2 để biết sự thật.",
  "Bạn nghĩ Buffett giàu nhờ sống tiết kiệm hay nhờ thứ khác? Comment cho mình biết nhé 👇"),
 ("02-khong-chi-ngoi-yen",
  "Warren Buffett không hề chỉ ngồi yên: sự thật ít ai kể (P2) #Shorts",
  "Bữa sáng 3 đô không tạo ra 150 tỷ đô, và Warren Buffett cũng không hề chỉ mua rồi ngồi yên. Cụ cắt sạch cổ phiếu hàng không năm 2020, bán khoảng 2/3 Apple năm 2024, còn lần cố chấp ôm nhà máy dệt Berkshire thì tốn khoảng 200 tỷ đô. Ngồi yên trên con tàu tốt là lãi kép, trên con tàu thủng đáy là tự sát.",
  ["warren buffett bán apple", "lãi kép", "warren buffett ngồi yên"], ["#warrenbuffett", "#laikep"],
  "Buffett không hề chỉ ngồi yên: cụ cắt sạch cổ phiếu hàng không năm 2020 và bán khoảng 2/3 Apple năm 2024 🐧 Ngồi yên trên con tàu tốt là lãi kép, trên con tàu thủng đáy là tự sát.",
  "Bạn đang ngồi yên với con tàu tốt hay con tàu thủng đáy? Comment cho mình biết nhé 👇"),
 ("03-bai-hoc-160-do",
  "Warren Buffett 11 tuổi mất 160 đô vì bán cổ phiếu quá sớm (P1) #Shorts",
  "6 tuổi bán lẻ từng chai Coca-Cola, 11 tuổi mua cổ phiếu đầu tiên rồi hoảng bán ở 40 đô, đứng nhìn nó leo lên gần 200 đô. Bài học đầu đời của Warren Buffett gói gọn trong hai chữ: ngồi yên. Phần 2: hai chữ đó đáng giá bao nhiêu.",
  ["warren buffett cổ phiếu đầu tiên", "warren buffett tuổi thơ", "bài học đầu tư"], ["#warrenbuffett", "#daututaichinh"],
  "11 tuổi, Buffett mua cổ phiếu đầu tiên, hoảng bán ở 40 đô rồi đứng nhìn nó leo lên gần 200 đô 🐧 Bài học đắt giá gói gọn trong hai chữ. Xem Phần 2: hai chữ đó đáng giá bao nhiêu?",
  "Bạn từng bán quá sớm mã nào rồi tiếc chưa? Comment cho mình biết nhé 👇"),
 ("04-1000-do-ngoi-yen",
  "1.000 đô ngồi yên cùng Warren Buffett thành 61 triệu đô (P2) #Shorts",
  "1.000 đô bỏ vào Berkshire Hathaway năm 1965 tới cuối 2025 thành khoảng 61 triệu đô, trong khi cả thị trường chứng khoán Mỹ chỉ thành khoảng 461 nghìn đô. Hơn 99% tài sản của Warren Buffett đến sau tuổi 50: sức mạnh thật của lãi kép và hai chữ ngồi yên.",
  ["sức mạnh lãi kép", "lãi kép", "đầu tư dài hạn"], ["#laikep", "#warrenbuffett"],
  "1.000 đô bỏ vào Berkshire năm 1965 thành khoảng 61 triệu đô, cả thị trường Mỹ chỉ thành 461 nghìn 🐧 Hơn 99% tài sản của Buffett đến sau tuổi 50.",
  "Nếu có 1.000 đô để ngồi yên 10 năm, bạn bỏ vào đâu? Comment cho mình biết nhé 👇"),
 ("05-quy-100-do-xi-ga",
  "Warren Buffett lập quỹ với đúng 100 đô và chiến thuật mẩu xì gà (P1) #Shorts",
  "25 tuổi, Warren Buffett lập quỹ trong phòng ngủ, phần góp của cụ đúng 100 đô. Chiến thuật mẩu xì gà giúp quỹ lãi khoảng 29,5% mỗi năm suốt 13 năm, rồi năm 1969 cụ tự đóng cửa quỹ khi cả thị trường lên cơn sốt. Phần 2: mẩu xì gà không chịu tắt.",
  ["chiến thuật mẩu xì gà", "benjamin graham", "warren buffett quỹ đầu tư"], ["#warrenbuffett", "#dautugiatri"],
  "Buffett lập quỹ trong phòng ngủ, phần góp của cụ đúng 100 đô, rồi lãi khoảng 29,5% mỗi năm suốt 13 năm nhờ chiến thuật mẩu xì gà 🐧 Xem Phần 2: mẩu xì gà không chịu tắt.",
  "Bạn có dám đóng quỹ khi thị trường đang sốt như Buffett không? Comment cho mình biết nhé 👇"),
 ("06-moi-han-12-5-xu",
  "Mối hận 12,5 xu khiến Warren Buffett mất 200 tỷ đô (P2) #Shorts",
  "Chỉ vì bị bớt 12,5 xu mỗi cổ, Warren Buffett gom sạch nhà máy dệt Berkshire Hathaway để trả đũa. Chính cụ gọi đó là quyết định ngu ngốc nhất đời, tự ước tính tốn khoảng 200 tỷ đô. Bài học: đừng mua cả công ty chỉ để thắng một cuộc cãi nhau. Phần 3: người đổi đời Buffett.",
  ["berkshire hathaway nhà máy dệt", "sai lầm của warren buffett", "tâm lý đầu tư"], ["#warrenbuffett", "#berkshirehathaway"],
  "Bị bớt đúng 12,5 xu mỗi cổ, Buffett tức điên mua luôn cả nhà máy dệt Berkshire, và tự ước tính mối hận đó tốn khoảng 200 tỷ đô 🐧 Xem Phần 3: người đổi đời Buffett.",
  "Bạn từng giữ một mã chỉ vì cái tôi chưa? Comment cho mình biết nhé 👇"),
 ("07-mua-dat-gap-3",
  "Vì sao Warren Buffett mua See's Candies đắt gấp 3 lần? (P3) #Shorts",
  "Charlie Munger ghét chiến thuật mẩu xì gà. Năm 1972, ông thuyết phục Warren Buffett trả 25 triệu đô cho See's Candies, đắt gấp 3 lần giá trị sổ sách, và họ đã đúng. Từ đó triết lý đổi hẳn: mua công ty tuyệt vời ở giá hợp lý tốt hơn mua công ty bình thường ở giá rẻ.",
  ["charlie munger", "see's candies", "đầu tư giá trị"], ["#charliemunger", "#warrenbuffett"],
  "Charlie Munger thuyết phục Buffett trả giá gấp 3 lần sổ sách cho một hãng kẹo, và họ đã đúng 🐧 Công ty tuyệt vời giá hợp lý luôn hơn công ty bình thường giá rẻ.",
  "Bạn chọn mua đồ tốt giá hợp lý hay đồ rẻ giá hời? Comment cho mình biết nhé 👇"),
 ("08-cua-khoa-geico",
  "Warren Buffett gõ cửa GEICO bị khoá rồi mua cả công ty #Shorts",
  "Một ngày thứ bảy năm 1951, cậu sinh viên Warren Buffett gõ cửa trụ sở GEICO đang khoá, được nghe giải thích mô hình kinh doanh suốt 4 tiếng và dồn gần hết tiền tiết kiệm vào đó. 45 năm sau, Berkshire Hathaway mua nốt GEICO với khoảng 2,3 tỷ đô.",
  ["warren buffett geico", "geico", "tư duy đầu tư"], ["#warrenbuffett", "#geico"],
  "Năm 1951 cậu sinh viên Buffett gõ cửa GEICO đang khoá, 45 năm sau cụ mua luôn cả công ty với khoảng 2,3 tỷ đô 🐧 Chịu gõ cửa hỏi là một lợi thế đầu tư.",
  "Lần gần nhất bạn chủ động gõ cửa hỏi người giỏi là khi nào? Comment cho mình biết nhé 👇"),
 ("09-tam-bang-100-do",
  "Tấm bằng duy nhất Warren Buffett treo tường chỉ giá 100 đô #Shorts",
  "Không phải bằng Columbia hay Nebraska, tấm bằng duy nhất Warren Buffett treo trong văn phòng là khoá giao tiếp Dale Carnegie giá 100 đô. Từ người sợ nói trước đám đông, cụ tự tin hơn ngay lập tức. Đầu tư vào kỹ năng của bản thân luôn là khoản lời nhất.",
  ["warren buffett dale carnegie", "kỹ năng giao tiếp", "đầu tư vào bản thân"], ["#warrenbuffett", "#dautubanthan"],
  "Tấm bằng duy nhất Buffett treo trong văn phòng không phải Columbia, mà là khoá học ăn nói 100 đô 🐧 Đầu tư vào kỹ năng bản thân là khoản lời nhất.",
  "Kỹ năng nào bạn muốn bỏ 100 đô ra học nhất? Comment cho mình biết nhé 👇"),
 ("10-co-may-float",
  "Float bảo hiểm: vũ khí bí mật giúp Warren Buffett giàu nhanh #Shorts",
  "Năm 1967, Berkshire Hathaway mua National Indemnity với 8,6 triệu đô. Khách đóng phí hôm nay, bồi thường nhiều năm sau, ở giữa Warren Buffett được cầm tiền đem đi đầu tư. Đó là float bảo hiểm, như cả thế giới đưa tiền cho cụ đầu tư miễn phí.",
  ["float bảo hiểm", "warren buffett bảo hiểm", "berkshire hathaway bảo hiểm"], ["#warrenbuffett", "#berkshirehathaway"],
  "Khách đóng phí bảo hiểm hôm nay, bồi thường nhiều năm sau, ở giữa Buffett cầm tiền đó đi đầu tư 🐧 Float: vũ khí bí mật của Berkshire.",
  "Bạn đã từng nghe về float trước video này chưa? Comment cho mình biết nhé 👇"),
 ("11-coca-va-dexter",
  "Warren Buffett thắng lớn với Coca-Cola nhưng thua đau vì Dexter #Shorts",
  "Cậu bé bán lẻ Coca năm 6 tuổi, năm 1988 bỏ hơn 1 tỷ đô mua cổ phiếu Coca-Cola. Nhưng năm 1993 Warren Buffett trả 433 triệu đô cổ phiếu Berkshire cho hãng giày Dexter, rồi Dexter bị giày nhập khẩu xoá sổ. Cụ gọi đó là thương vụ tệ nhất đời mình.",
  ["warren buffett coca cola", "warren buffett dexter", "sai lầm đầu tư"], ["#warrenbuffett", "#cocacola"],
  "Buffett thắng lớn với hơn 1 tỷ đô cổ phiếu Coca-Cola, nhưng thương vụ giày Dexter lại là cú thua tệ nhất đời 🐧 Huyền thoại cũng không chạm đâu hoá vàng đó.",
  "Bạn học được nhiều hơn từ lần thắng hay lần thua? Comment cho mình biết nhé 👇"),
 ("12-bi-che-nam-1999",
  "Năm 1999 cả thế giới chê Warren Buffett, rồi bong bóng dot-com nổ #Shorts",
  "Cuối năm 1999, cơn sốt cổ phiếu internet làm ai cũng giàu nhanh, trừ Warren Buffett vì cụ không mua thứ mình không hiểu. Một tạp chí lớn mỉa mai: có chuyện gì vậy, Warren? Vài tháng sau bong bóng dot-com nổ, còn Berkshire Hathaway vẫn đứng vững.",
  ["bong bóng dot com", "warren buffett 1999", "fomo đầu tư"], ["#warrenbuffett", "#dotcom"],
  "Năm 1999 cả thế giới chê Buffett vì không chịu mua cổ phiếu internet 🐧 Vài tháng sau bong bóng dot-com nổ, Berkshire vẫn đứng vững. Không hiểu thì không mua.",
  "Bạn từng FOMO mua một thứ mình không hiểu chưa? Comment cho mình biết nhé 👇"),
 ("13-cau-noi-2008",
  "Tham lam khi người khác sợ hãi: đừng bắt chước Buffett năm 2008 #Shorts",
  "Năm 2008 Warren Buffett rót 5 tỷ đô vào Goldman Sachs và nói câu nổi tiếng: hãy tham lam khi người khác sợ hãi. Nhưng cụ có float bảo hiểm và deal riêng cổ tức cố định 10% mỗi năm, còn retail thì không. Bắt chước bằng tiền đi vay rất dễ thành bắt dao rơi.",
  ["tham lam khi người khác sợ hãi", "warren buffett 2008", "warren buffett goldman sachs"], ["#warrenbuffett", "#taichinh2008"],
  "Hãy tham lam khi người khác sợ hãi, nhưng năm 2008 Buffett có float và deal riêng cổ tức 10% mỗi năm, còn retail thì không 🐧 Bắt chước bằng tiền đi vay rất dễ thành bắt dao rơi.",
  "Bạn đã từng bắt dao rơi chưa? Comment cho mình biết nhé 👇"),
 ("14-dung-lam-buffett",
  "Warren Buffett khuyên bạn đừng cố làm Warren Buffett #Shorts",
  "Trong di chúc, Warren Buffett dặn đem 90% tiền để lại cho vợ bỏ vào quỹ chỉ số S&P 500 phí thấp. Riêng năm 2025 Berkshire tăng khoảng 11% trong khi S&P 500 tăng gần 18%. Túi tiền càng lớn lợi thế càng hẹp, và chính cụ khuyên phần lớn mọi người đừng cố làm Buffett.",
  ["quỹ chỉ số s&p 500", "đầu tư quỹ chỉ số", "warren buffett di chúc"], ["#sp500", "#warrenbuffett"],
  "Di chúc của Buffett dặn đem 90% tiền để lại cho vợ bỏ vào quỹ chỉ số S&P 500 phí thấp 🐧 Chính huyền thoại khuyên phần lớn mọi người đừng cố làm Buffett.",
  "Bạn đã có quỹ chỉ số nào trong danh mục chưa? Comment cho mình biết nhé 👇"),
 ("15-bitcoin-thuoc-chuot",
  "Warren Buffett gọi Bitcoin là thuốc chuột: anh em crypto học được gì? #Shorts",
  "Warren Buffett từng gọi Bitcoin là thuốc chuột. Anh em crypto không cần đồng ý, nhưng nguyên tắc gốc của cụ đúng ở mọi thị trường: không xuống tiền vào thứ mình không hiểu, đầu tư vào kỹ năng trước, và đừng để bị loại khỏi sân quá sớm.",
  ["warren buffett bitcoin", "bitcoin", "đầu tư crypto"], ["#bitcoin", "#warrenbuffett"],
  "Buffett từng gọi Bitcoin là thuốc chuột 🐧 Không cần đồng ý với cụ, nhưng đừng xuống tiền vào thứ mình không hiểu và đừng để bị loại khỏi sân quá sớm.",
  "Anh em nghĩ sao về câu Bitcoin là thuốc chuột? Comment cho mình biết nhé 👇"),
]

PART = {0: "▶ Xem Phần 2 ngay trên kênh Smart Penguin Insights.", 2: "▶ Xem Phần 2 ngay trên kênh Smart Penguin Insights.",
        4: "▶ Xem Phần 2 ngay trên kênh Smart Penguin Insights.", 5: "▶ Xem Phần 3 ngay trên kênh Smart Penguin Insights."}


def plans():
    out = []
    for k, (slug, title, desc, tags, hs, fbcap, q) in enumerate(S):
        n = k + 1
        tag = f"buffett-1212-s{n:02d}"
        when = START + timedelta(days=k)
        at = when.astimezone(timezone.utc)
        cmt_at = (at + timedelta(minutes=5)).strftime("%Y-%m-%dT%H:%M:%SZ")
        seen, tg_list = set(), []
        for t in tags + BASE_TAGS:
            if t.lower() not in seen and sum(len(x) + 1 for x in tg_list) + len(t) <= 460 and len(tg_list) < 15:
                seen.add(t.lower()); tg_list.append(t)
        hashtags = " ".join(["#Shorts"] + hs + ["#smartpenguininsights"])
        ydesc = (desc + "\n\n" + (PART[k] + "\n" if k in PART else "") + f"▶ Xem trọn cuộc đời Warren Buffett: {LONG}\n"
                 f"💬 Telegram: {TG}\n\n🐧 Smart Penguin Insights · @Trong0322\n\n{hashtags}\n\n"
                 "Nội dung chia sẻ kiến thức, không phải lời khuyên đầu tư.")
        fht = " ".join(hs + ["#taichinhcanhan", "#smartpenguininsights"])
        cap = f"{fbcap}\n\n{q}\n\nKhông phải lời khuyên đầu tư.\n{fht}"
        tt = f"{fbcap}\n\n{q}\n\nXem bản đầy đủ trên YouTube: Smart Penguin Insights\n\nKhông phải lời khuyên đầu tư.\n{fht}"
        cmt = f"{q}\n🐧 Cả nhà join group Telegram để nhận nhiều insights sớm hơn nhé 👉 {TG}"
        plan = {
            "tag": tag,
            "approved_by": f"Trọng 12/12 (VN): đặt lịch 15 Short Buffett 18:00 mỗi ngày, Short {n:02d} ngày {when:%d/%m}",
            "file": f"buffett-short-{slug}-9x16.mp4",
            "youtube": {"item": "short1", "publish_at": at.strftime("%Y-%m-%dT%H:%M:%SZ"), "playlist": "Shorts insight",
                        "title": title, "description": ydesc, "tags": tg_list, "comment": cmt, "comment_at": cmt_at},
            "facebook": {"item": "short1", "publish_unix": int(at.timestamp()), "caption": cap, "comment": cmt, "comment_at": cmt_at},
            "tiktok": {"caption": tt},
        }
        out.append(plan)
    return out


if __name__ == "__main__":
    ps = plans()
    for p in ps:
        assert "—" not in json.dumps(p, ensure_ascii=False) and "–" not in json.dumps(p, ensure_ascii=False)
        assert "nhỏ lẻ" not in json.dumps(p, ensure_ascii=False)
        assert len(p["youtube"]["title"]) <= 100, p["youtube"]["title"]
        assert "http" not in p["facebook"]["caption"] and "http" not in p["tiktok"]["caption"]
        (REPO / "scripts/posts" / f"{p['tag']}.json").write_text(json.dumps(p, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    md = ["# Lịch đăng 15 Short Warren Buffett (18:00 giờ VN mỗi ngày)\n",
          "YouTube Shorts + Facebook Reel + TikTok cùng giờ. Bình luận Telegram tự đăng 5 phút sau giờ công khai (YouTube, Facebook).\n"]
    thu = ["Thứ 2", "Thứ 3", "Thứ 4", "Thứ 5", "Thứ 6", "Thứ 7", "Chủ nhật"]
    for p in ps:
        w = datetime.fromtimestamp(p["facebook"]["publish_unix"], VN)
        md += [f"\n## {thu[w.weekday()]} {w:%d/%m} 18:00 · {p['file']}\n",
               f"**Tiêu đề YouTube:** {p['youtube']['title']}\n",
               "**Mô tả YouTube:**\n```\n" + p["youtube"]["description"] + "\n```\n",
               "**Thẻ:** " + ", ".join(p["youtube"]["tags"]) + "\n",
               "**Caption Facebook Reel:**\n```\n" + p["facebook"]["caption"] + "\n```\n",
               "**Caption TikTok:**\n```\n" + p["tiktok"]["caption"] + "\n```\n",
               "**Bình luận đầu (YouTube, Facebook):**\n```\n" + p["youtube"]["comment"] + "\n```\n"]
    Path(sys.argv[2] if len(sys.argv) > 2 else "/tmp/lich.md").write_text("".join(md), encoding="utf-8")
    print("ok", len(ps))
