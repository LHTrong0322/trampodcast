"""Kế hoạch đăng 7 Short do bot cố vấn Short cắt (bộ đầu tiên của bot): 3 Short bà Ba (kinh-doanh-nho-2312 số 1, 2, 6;
Trọng bỏ 3, 4, 5) và 4 Short Anthropic (anthropic-ipo-2312). Trọng 26/12 15:53 (VN): "anthropic tôi duyệt hết nhé. OKay hãy lên
lịch đi, cứ đan xen ngày 1 video và ngày 2 video theo lịch như cũ." Nối tiếp hàng chờ: ngày 2 Short 12:00 và 18:00, ngày 1 Short
18:00, xen kẽ. Mô tả theo Luật mô tả SHORT (24/12). Video từ prerelease shorts-<tag>, bìa scripts/posts/thumbs/<tag>-sNN.jpg.
Chạy: python scripts/kinh_anthropic_shorts_plans.py
"""
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
TG = "https://t.me/SmartPanda0322"
VN = timezone(timedelta(hours=7))
APPROVED = "Trọng 26/12 15:53 (VN): duyệt 4 Short Anthropic + bà Ba 1, 2, 6 (bìa duyệt 15:47), lên lịch xen kẽ ngày 1 và ngày 2 Short theo lịch cũ"
COMMON = ["tài chính cá nhân", "tư duy làm giàu", "kiến thức tài chính", "tự do tài chính"]

# (tag, release, file, giờ VN, tiêu đề, mô tả Short, thẻ, câu Facebook/TikTok, câu hỏi bình luận, hashtag FB/TikTok)
S = [
    ("anthropic-ipo-2312-s01", "shorts-anthropic-ipo-2312", "anthropic-01-ipo-ky-luc-anthropic-9x16.mp4", (2027, 1, 12, 12),
     "Bị chê thua ChatGPT, rồi IPO lớn nhất lịch sử",
     "Năm 2022 ai cũng tin ChatGPT đã thắng, Anthropic còn dính phốt FTX.\nRồi ngày 19/11/2026, chính Anthropic lập kỷ lục IPO 81 tỷ đô.\nBạn có từng nghĩ cuộc đua AI đã ngã ngũ?\n\n#Shorts #dautuchungkhoan #ai",
     ["anthropic ipo", "cổ phiếu anthropic", "claude ai", "chatgpt", "ipo lớn nhất"],
     "Năm 2022 ai cũng tin ChatGPT đã thắng, Anthropic còn dính phốt 500 triệu đô từ FTX 🐧 Vậy mà ngày 19/11/2026, chính Anthropic lập kỷ lục IPO lớn nhất lịch sử: huy động 81 tỷ đô.",
     "Bạn có từng nghĩ cuộc đua AI đã ngã ngũ khi ChatGPT ra đời không? Comment cho mình biết nhé 👇",
     ["#dautuchungkhoan", "#ai", "#anthropic"]),
    ("kinh-doanh-nho-2312-s01", "shorts-kinh-doanh-nho-2312", "kinh-01-lai-31-trieu-com-suon-9x16.mp4", (2027, 1, 13, 18),
     "Xe cơm sườn lãi hơn lương kỹ sư",
     "Bà Ba bán cơm sườn trước cổng khu công nghiệp, lãi 31 triệu mỗi tháng.\nCậu kỹ sư lương 20 triệu ăn cơm của bà, mất việc chỉ trụ được 6 tuần.\nBạn trụ được bao lâu?\n\n#Shorts #taichinhcanhan #kinhdoanhnho",
     ["bán cơm sườn", "kinh doanh nhỏ", "làm chủ hay làm thuê", "buôn bán nhỏ", "kinh doanh vốn nhỏ"],
     "Bà Ba bán cơm sườn trước cổng khu công nghiệp, mỗi tháng lãi 31 triệu 🐧 Cậu kỹ sư lương 20 triệu ăn cơm của bà mỗi sáng, mất việc là trụ được đúng 6 tuần.",
     "Nếu mai mất việc, bạn trụ được bao nhiêu tuần? Comment cho mình biết nhé 👇",
     ["#taichinhcanhan", "#kinhdoanhnho", "#kinhdoanh"]),
    ("anthropic-ipo-2312-s02", "shorts-anthropic-ipo-2312", "anthropic-02-cha-de-ai-lo-so-9x16.mp4", (2027, 1, 14, 12),
     "Vì sao người làm ra GPT-3 bỏ OpenAI",
     "GPT-3 thông minh gấp 100 lần bản cũ, cả phòng lab ăn mừng.\nChỉ một người thấy lạnh sống lưng, và anh dứt áo ra đi lập Anthropic.\nBạn chọn tốc độ hay an toàn?\n\n#Shorts #kinhdoanh #ai",
     ["dario amodei", "anthropic", "openai", "claude ai", "sam altman"],
     "Năm 2020, GPT-3 thông minh gấp 100 lần GPT-2, cả phòng lab OpenAI ăn mừng 🐧 Riêng Dario Amodei thấy lạnh sống lưng: AI càng mạnh, người tạo ra nó càng không hiểu bên trong đang chạy gì. Năm 2021 anh ra đi lập Anthropic.",
     "Nếu là bạn, bạn chọn đi nhanh như Sam Altman hay cẩn trọng như Dario? Comment cho mình biết nhé 👇",
     ["#kinhdoanh", "#ai", "#anthropic"]),
    ("kinh-doanh-nho-2312-s02", "shorts-kinh-doanh-nho-2312", "kinh-02-mot-gio-300k-hay-90k-9x16.mp4", (2027, 1, 14, 18),
     "Một giờ của bà bán cơm đáng bao nhiêu?",
     "Bà Ba chỉ bán 4 tiếng mỗi sáng, lãi 1 triệu 2 một ngày.\nTính theo giờ, một giờ của bà gấp hơn 3 lần cậu kỹ sư văn phòng.\nMột giờ của bạn đáng bao nhiêu?\n\n#Shorts #taichinhcanhan #kinhdoanhnho",
     ["kinh doanh nhỏ", "làm chủ hay làm thuê", "thu nhập theo giờ", "bán cơm sườn", "đi làm thuê"],
     "Bà Ba bán 120 phần cơm mỗi sáng, trừ hết chi phí còn 1 triệu 2 một ngày, chỉ bán 4 tiếng 🐧 Tính theo giờ, một giờ của bà đáng 300 nghìn. Cậu kỹ sư tính cả kẹt xe chỉ khoảng 90 nghìn.",
     "Bạn đã thử tính một giờ làm việc của mình đáng bao nhiêu chưa? Comment cho mình biết nhé 👇",
     ["#taichinhcanhan", "#kinhdoanhnho", "#kinhdoanh"]),
    ("anthropic-ipo-2312-s03", "shorts-anthropic-ipo-2312", "anthropic-03-claude-code-thay-the-ky-su-9x16.mp4", (2027, 1, 15, 18),
     "Claude Code làm việc của 3 kỹ sư",
     "Việc 3 kỹ sư làm 2 tuần, giờ 1 kỹ sư cùng Claude Code làm trong 2 ngày.\nCác CEO nhìn bảng chi phí là gật đầu, và doanh thu Anthropic bùng nổ.\nBạn đã dùng AI để làm việc chưa?\n\n#Shorts #kinhdoanh #ai",
     ["claude code", "claude ai", "ai thay thế lập trình viên", "anthropic", "lập trình ai"],
     "Một công việc từng cần 3 kỹ sư làm trong 2 tuần, nay chỉ cần 1 kỹ sư ngồi cùng Claude Code trong 2 ngày 🐧 Riêng Claude Code mang về doanh thu quy đổi 2,5 tỷ đô mỗi năm.",
     "Công việc của bạn có phần nào AI làm thay được chưa? Comment cho mình biết nhé 👇",
     ["#kinhdoanh", "#ai", "#claudecode"]),
    ("kinh-doanh-nho-2312-s06", "shorts-kinh-doanh-nho-2312", "kinh-06-cuon-so-3-ty-8-9x16.mp4", (2027, 1, 16, 12),
     "Cuốn sổ của bà bán cơm sau 10 năm",
     "Có hôm bà Ba ở nhà, xe cơm vẫn mở, vẫn lãi.\nSau 10 năm, cuốn sổ của bà ghi một con số mà ít người đi làm thuê có được.\nBạn đang xây thu nhập hay tài sản?\n\n#Shorts #taichinhcanhan #kinhdoanhnho",
     ["tài sản và thu nhập", "kinh doanh nhỏ", "thu nhập thụ động", "bán cơm sườn", "tiết kiệm tiền"],
     "Có hôm bà Ba ở nhà, xe cơm vẫn mở, vẫn lãi 🐧 Sau 10 năm, cuốn sổ của bà ghi 3 tỷ 840 triệu. Thu nhập dừng khi bạn dừng, tài sản chạy cả khi bạn vắng.",
     "Bạn đang xây thu nhập hay đang xây tài sản? Comment cho mình biết nhé 👇",
     ["#taichinhcanhan", "#kinhdoanhnho", "#kinhdoanh"]),
    ("anthropic-ipo-2312-s04", "shorts-anthropic-ipo-2312", "anthropic-04-tu-choi-200-trieu-do-9x16.mp4", (2027, 1, 16, 18),
     "Từ chối 200 triệu đô, Claude lên Top 1",
     "Lầu Năm Góc đòi gỡ mọi giới hạn AI, Anthropic nói không và mất hợp đồng 200 triệu đô.\nTưởng mất trắng, ai ngờ Claude leo thẳng lên Top 1 App Store.\nBạn sẽ giữ nguyên tắc chứ?\n\n#Shorts #kinhdoanh #ai",
     ["anthropic", "claude ai", "dario amodei", "app store", "chatgpt"],
     "Lầu Năm Góc ký 200 triệu đô rồi đòi gỡ mọi giới hạn AI, Dario Amodei giữ nguyên 2 lằn ranh đỏ và mất hợp đồng 🐧 Câu chuyện viral, người dùng ồ ạt tải Claude, đẩy app lên Top 1 App Store, vượt cả ChatGPT.",
     "Nếu là bạn, bạn có từ chối 200 triệu đô để giữ nguyên tắc không? Comment cho mình biết nhé 👇",
     ["#kinhdoanh", "#ai", "#anthropic"]),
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
            "tag": tag, "approved_by": APPROVED, "release": rel, "file": f, "advisor_cut": True, "channel": "smart-penguin-insights",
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
        assert "—" not in raw and "–" not in raw and "nhỏ lẻ" not in raw
        assert len(p["youtube"]["title"]) <= 100
        d = p["youtube"]["description"]
        assert 100 <= len(d) <= 250 and "http" not in d, (p["tag"], len(d))
        assert "http" not in p["facebook"]["caption"] and "http" not in p["tiktok"]["caption"]
        (REPO / "scripts/posts" / f"{p['tag']}.json").write_text(json.dumps(p, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(p["tag"], p["youtube"]["publish_at"], len(d), p["youtube"]["title"])
