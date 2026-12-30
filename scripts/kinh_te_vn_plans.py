"""Kế hoạch đăng video dài "Mặt tối của kinh tế Việt Nam" (kinh-te-vn-2912) và 4 Short cắt từ nó.
Trọng 30/12 17:40 (VN): "Duyệt, đặt lịch đi" (đã chọn bìa A, bìa Short 1 làm lại bỏ cốc chanh 10k).
Video dài 12:00 thứ Ba 05/01/2027 (lịch thứ 3, 5, 7). Short nối tiếp sau bài cuối đang hẹn (6 thứ s07 12:00 22/01):
thứ 3, 5, 7 một Short 18:00, các ngày còn lại hai Short 12:00 và 18:00.
Video lấy từ Artifacts (repo công khai, không dùng Release): dài = run dựng 52491028917, Short 2..4 = short-cut 52714926094,
Short 1 = short-cut 52731637574 (bìa mới). Artifacts hết hạn 12 và 13/01: đặt lịch ngay để file lên YouTube/Facebook trước hạn.
Chạy: python scripts/kinh_te_vn_plans.py
"""
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
TG = "https://t.me/SmartPanda0322"
VN = timezone(timedelta(hours=7))
APPROVED = "Trọng 30/12 17:40 (VN): \"Duyệt, đặt lịch đi\"; bìa A video dài, 4 Short (bìa Short 1 bản mới); video dài 12:00 thứ Ba 05/01"
CUT = "short-cut-kinh-te-vn-2912"
COMMON = ["kinh tế việt nam", "tài chính cá nhân", "kiến thức tài chính"]
AUD = "#kinhte #kinhdoanh #taichinhcanhan #taichinh #dautu"

S = [
    ("kinh-te-vn-2912-s01", 52731637574, "kinhte-01-5-do-4-do-nuoc-ngoai-9x16.mp4", (2027, 1, 22, 18),
     "Cứ 5 đô xuất khẩu, 4 đô là của nước ngoài",
     "#Shorts #kinhtevietnam #xuatkhau #fdi #samsung " + AUD,
     ["xuất khẩu", "FDI", "Samsung", "Made in Vietnam", "doanh nghiệp FDI"],
     "Cứ 5 đô hàng Made in Vietnam rời cảng thì 4 đô mang tên một công ty Hàn Quốc, Singapore, Nhật Bản hay Trung Quốc 🐧 Riêng Samsung gánh khoảng 14 đến 15% xuất khẩu cả nước, và một chiếc điện thoại chỉ khoảng 10 đến 20% giá trị được làm ra ở Việt Nam.",
     "Bạn có biết món hàng nào do doanh nghiệp Việt tự làm từ đầu đến cuối không? Comment cho mình biết nhé 👇"),
    ("kinh-te-vn-2912-s02", 52714926094, "kinhte-02-kiem-140-ty-tra-trung-quoc-9x16.mp4", (2027, 1, 23, 18),
     "Kiếm 140 tỷ đô từ Mỹ, rồi trả lại cho Trung Quốc",
     "#Shorts #kinhtevietnam #xuatkhau #thuongmai #trungquoc #my " + AUD,
     ["xuất siêu", "nhập siêu", "Trung Quốc", "thuế quan", "thương mại Mỹ"],
     "Trong 10 tháng, Việt Nam xuất siêu sang Mỹ 140 tỷ đô, rồi nhập siêu từ Trung Quốc gần 135 tỷ đô để mua linh kiện 🐧 Tiền vào cửa trước, lại ra cửa sau, và mình đứng kẹt giữa hai siêu cường.",
     "Theo bạn Việt Nam nên nghiêng về Mỹ hay Trung Quốc? Comment cho mình biết nhé 👇"),
    ("kinh-te-vn-2912-s03", 52714926094, "kinhte-03-6-tren-10-khong-hop-dong-9x16.mp4", (2027, 1, 24, 12),
     "6/10 người Việt đi làm không có hợp đồng",
     "#Shorts #kinhtevietnam #baohiemxahoi #quyduphong #luonghuu " + AUD,
     ["lao động phi chính thức", "bảo hiểm xã hội", "quỹ dự phòng", "lương hưu", "hợp đồng lao động"],
     "Cứ 10 người Việt đi làm, khoảng 6 người không có hợp đồng, không có bảo hiểm xã hội 🐧 Ốm một ngày là mất tiền ngày đó, về già cũng không có lương hưu. Không ai trải lưới cho bạn thì bạn tự trải: quỹ dự phòng 3 đến 6 tháng chi tiêu và bảo hiểm xã hội tự nguyện.",
     "Bạn đang đi làm có hợp đồng và bảo hiểm không? Comment cho mình biết nhé 👇"),
    ("kinh-te-vn-2912-s04", 52714926094, "kinhte-04-gia-truoc-khi-giau-9x16.mp4", (2027, 1, 24, 18),
     "Việt Nam đang già trước khi kịp giàu",
     "#Shorts #kinhtevietnam #danso #giahoadanso #luonghuu " + AUD,
     ["già hoá dân số", "mức sinh", "dân số Việt Nam", "lương hưu", "lao động trẻ"],
     "Năm 2026, mức sinh chỉ còn 1,9 con mỗi phụ nữ, thấp nhất trong 65 năm 🐧 Nếu dân số già đi trước khi mình kịp xây những ngành lương cao, Việt Nam mất lá bài mạnh nhất: nhân công trẻ và rẻ.",
     "Bạn đã bắt đầu tự lo khoản lương hưu thứ hai cho mình chưa? Comment cho mình biết nhé 👇"),
]


def long_plan() -> dict:
    d = json.loads((REPO / "scripts/posts/kinh-te-vn-2912.draft.json").read_text(encoding="utf-8"))
    at = datetime(2027, 1, 5, 12, 0, tzinfo=VN).astimezone(timezone.utc)
    cmt_at = (at + timedelta(minutes=5)).strftime("%Y-%m-%dT%H:%M:%SZ")
    y, fb = d["youtube"], d["facebook"]
    y.update(title=d["title_choice"], publish_at=at.strftime("%Y-%m-%dT%H:%M:%SZ"), comment_at=cmt_at, update_seo=True,
             thumb="scripts/posts/thumbs/kinh-te-vn-2912.jpg")
    fb.update(title=d["title_choice"], publish_unix=int(at.timestamp()), comment_at=cmt_at, thumb=y["thumb"])
    return {"tag": "kinh-te-vn-2912", "approved_by": APPROVED, "artifact": d["artifact"], "youtube": y, "facebook": fb,
            "tiktok_caption": d["tiktok_caption"]}


def short_plans() -> list:
    out = []
    for tag, run, f, (yy, mo, dd, h), title, desc, tags, cap, q in S:
        at = datetime(yy, mo, dd, h, 0, tzinfo=VN).astimezone(timezone.utc)
        cmt_at = (at + timedelta(minutes=5)).strftime("%Y-%m-%dT%H:%M:%SZ")
        seen, tl = set(), []
        for t in tags + COMMON:
            if t.lower() not in seen and sum(len(x) + 1 for x in tl) + len(t) <= 460 and len(tl) < 15:
                seen.add(t.lower()); tl.append(t)
        cmt = f"{q}\n🐧 Cả nhà join group Telegram để nhận nhiều insights sớm hơn nhé 👉 {TG}"
        thumb = f"scripts/posts/thumbs/{tag}.jpg"
        out.append({
            "tag": tag, "approved_by": APPROVED, "artifact": {"run_id": run, "name": CUT}, "file": f, "advisor_cut": True,
            "youtube": {"item": "short1", "publish_at": at.strftime("%Y-%m-%dT%H:%M:%SZ"), "playlist": "Shorts insight",
                        "title": title + " #Shorts", "description": desc, "tags": tl, "comment": cmt, "comment_at": cmt_at, "thumb_late": thumb},
            # Facebook: không link, không hashtag (luật 27/12)
            "facebook": {"item": "short1", "publish_unix": int(at.timestamp()), "caption": f"{cap}\n\n{q}",
                         "comment": cmt, "comment_at": cmt_at, "thumb_late": thumb},
            "tiktok": {"caption": f"{title}\n\n{cap}\n\n{q}\n\nXem bản đầy đủ trên YouTube: Smart Penguin Insights\n\n#kinhtevietnam #taichinhcanhan #dautu"},
        })
    return out


if __name__ == "__main__":
    for p in [long_plan()] + short_plans():
        raw = json.dumps(p, ensure_ascii=False)
        assert "—" not in raw and "–" not in raw
        assert len(p["youtube"]["title"]) <= 100
        assert "http" not in p["facebook"]["caption"] and "#" not in p["facebook"]["caption"]
        if p["youtube"]["item"] != "long":
            d = p["youtube"]["description"]
            assert d.startswith("#Shorts") and "\n" not in d and 8 <= d.count("#") <= 12 and "http" not in d, (p["tag"], d)
            assert "http" not in p["tiktok"]["caption"]
        (REPO / "scripts/posts" / f"{p['tag']}.json").write_text(json.dumps(p, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(p["tag"], p["youtube"]["publish_at"], p["youtube"]["title"])
