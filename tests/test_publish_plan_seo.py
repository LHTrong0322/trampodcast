"""publish_plan: mô tả và thẻ theo TỪNG video, thẻ 3 lớp, không có câu miễn trừ trong mô tả (Trọng 10/12)."""
import publish_plan as PP

NVIDIA = {
    "title": "Nvidia lãi khủng nhưng insider đang bán?",
    "hook": "Nvidia vừa báo revenue kỷ lục.",
    "description": "Nguồn: báo cáo quý của Nvidia.",
    "sections": [{"heading": "Revenue tăng nhờ AI"}, {"heading": "Insider bán bao nhiêu"}],
    "seo_tags": ["nvidia", "cổ phiếu nvidia", "lãi suất kép"],
    "hashtags": ["nvidia", "#cophieu"],
}


def test_own_tags_first_then_green():
    tags = PP.build_tags(NVIDIA)
    assert tags[:2] == ["nvidia", "cổ phiếu nvidia"]   # thẻ riêng đứng đầu
    assert "lãi suất kép" not in tags   # luật 07/12: thẻ dưới 60 điểm bị loại cả ở lớp riêng
    assert "tài chính cá nhân" in tags
    assert len(tags) <= PP.MAX_TAGS and sum(len(t) + 1 for t in tags) <= PP.TAG_CHARS


def test_weak_tags_never_added_as_generic():
    tags = PP.build_tags({})
    assert not any(t.lower() in PP.WEAK_TAGS for t in tags)


def test_description_is_per_video_and_ends_with_small_disclaimer():
    d = PP.build_description(NVIDIA, ["00:00 Mở đầu", "01:10 Revenue tăng nhờ AI"])
    assert "Nvidia vừa báo revenue kỷ lục." in d
    assert "- Insider bán bao nhiêu" in d
    assert "01:10 Revenue tăng nhờ AI" in d
    assert "#nvidia #cophieu" in d
    assert "lời khuyên đầu tư" not in d.lower()   # Trọng chốt 16/12: bỏ khỏi mô tả video
    assert "quỹ dự phòng" not in d   # không còn nội dung video tiết kiệm viết cứng
    assert chr(8212) not in d and chr(8211) not in d


def test_suggest_tags_filters_noise():
    fake = lambda q: ["tiết kiệm tiền lẻ", "tiết kiệm pin cho iphone", "người đi làm tim em buồn remix",
                      "cách tiết kiệm tiền hiệu quả nhất năm 2026"]
    tags = PP.build_tags({"seo_tags": ["tiết kiệm"]}, suggest=True, fetch=fake)
    assert "tiết kiệm tiền lẻ" in tags
    assert not any("iphone" in t or "remix" in t for t in tags)
    assert "cách tiết kiệm tiền hiệu quả nhất năm 2026" not in tags


def test_the_tu_tieu_de_khong_ra_manh_cau():
    # 19/12: tiêu đề bà Ba từng sinh thẻ "làm thuê hay", "thuê hay buôn" (mảnh câu, không ai tìm)
    import publish_plan as P
    plan = {"title": "Đi làm thuê hay buôn bán nhỏ (sự thật khó chấp nhận)",
            "seo_description": "Đi làm thuê hay buôn bán nhỏ, làm thuê hay buôn bán", "seo_tags": ["buôn bán nhỏ"]}
    got = P._tripled_from_title(plan)
    assert "làm thuê hay" not in got and "thuê hay buôn" not in got and "buôn bán nhỏ" not in got
    assert all(not any(x in P.EDGE_WORDS for x in w.split()) for w in got)
