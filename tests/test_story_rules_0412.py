"""Trọng 04/12: không đọc câu miễn trừ, VN30/HOSE/VNDiamond không có logo, không giới hạn món vẽ."""
import draw_kit as DK
import project_logos as PL
import story_auto as SA
import story_bot as SB


def test_bo_cau_khong_phai_loi_khuyen_dau_tu():
    assert SA.strip_not_advice("Tóm lại, index fund rẻ. Đây không phải lời khuyên đầu tư, mọi người nhớ tự nghiên cứu kỹ nhé.") \
        == "Tóm lại, index fund rẻ."
    assert SA.strip_not_advice("Bài học là đừng all-in, và đây không phải lời khuyên đầu tư.") == "Bài học là đừng all-in."
    assert SA.strip_not_advice("Đây không phải lời khuyên đầu tư đâu nha, cả nhà tự nghiên cứu kỹ nhé.") == ""
    assert SA.strip_not_advice("Tóm lại, quỹ rẻ nhất. Đây là nội dung giáo dục, không phải lời khuyên đầu tư.") == "Tóm lại, quỹ rẻ nhất."
    assert SA.strip_not_advice("Giá giảm 5 phần trăm.") == "Giá giảm 5 phần trăm."


def test_man_dang_ky_van_hien_dong_mien_tru():
    assert "lời khuyên đầu tư" in SA.cta_line()["shots"][0]["note"]


def test_chi_so_vn_khong_co_logo_khong_bao_thieu():
    SB.MISSING_LOGOS.clear()
    note = SB.logo_note(["Quỹ VN30 và VNDiamond niêm yết trên HOSE"])
    assert "KHÔNG có logo" in note and not SB.MISSING_LOGOS
    assert {"VN30", "HOSE", "VNDIAMOND"} <= PL.NO_LOGO


def test_khong_gioi_han_mon_ve():
    assert DK.MAX_NEW >= 1000


def test_first_json_ignores_trailing_text():
    import script_review as SR
    assert SR.first_json('ok {"a": 1}\n\n{"b": 2} xong') == {"a": 1}
    assert SR.first_json('{"a": {"b": [1, 2]}} ghi chú') == {"a": {"b": [1, 2]}}
    assert SR.first_json("không có json") is None


def test_no_corner_badge_for_vn_index():
    import inspect, story
    assert "if tk in PL.NO_LOGO:" in inspect.getsource(story)


def test_spoken_numbers_skip_small_counts_and_index_names():
    import story_bot as SB
    got = [t for t, _ in SB.spoken_numbers("Hôm nay có 3 điều, 1 công ty, VN30 và S&P 500 tăng 10% từ 1957, bỏ $10K.")]
    assert got == ["10%", "1957", "$10K"]


def test_ensure_numbers_adds_board_for_missing_numbers():
    import story_bot as SB
    t = "Có năm giảm sâu, như năm 2008 giảm khoảng 37%, nhưng thị trường đã hồi phục và lập đỉnh mới."
    st = {"lines": [{"text": t, "shots": [{"kind": "scene", "labels": [{"text": "Tim đập chân run"}]},
                                           {"kind": "scene", "at": "hồi phục", "labels": [{"text": "Qua bão rồi"}]}]}]}
    assert SB.ensure_numbers(st) == ["2008", "37%"]
    shots = st["lines"][0]["shots"]
    assert [s["kind"] for s in shots] == ["scene", "board", "scene"]   # bảng số nằm đúng giữa, trước "hồi phục"
    assert shots[1]["at"] == "2008" and shots[1]["items"][1]["at"] == "37%"
    assert shots[1]["items"][1]["color"] == "#E2504C"


def test_ensure_numbers_keeps_line_when_numbers_shown():
    import story_bot as SB
    t = "Sau 30 năm, bạn bỏ ra tổng cộng $300K, nhưng tài khoản có thể lên khoảng $1.6M."
    st = {"lines": [{"text": t, "shots": [{"kind": "board", "items": [{"big": "30"}, {"big": "$300K"}, {"big": "$1.6M"}]}]}]}
    assert SB.ensure_numbers(st) == []
    assert len(st["lines"][0]["shots"]) == 1


def test_number_caption_drops_linking_words():
    import story_bot as SB
    t = "Bạn có tin $10K mỗi năm có thể thành hơn $1.6M nhờ đúng cái rổ đó?"
    st = {"lines": [{"text": t, "shots": [{"kind": "scene", "labels": [{"text": "Nghe khó tin?"}]}]}]}
    SB.ensure_numbers(st)
    caps = [(i["big"], i["text"]) for i in st["lines"][0]["shots"][1]["items"]]
    assert caps == [("$10K", "mỗi năm"), ("$1.6M", "thành")]


def test_no_empty_start_shows_first_character_at_once():
    import story_bot as SB
    st = {"lines": [{"text": "x", "shots": [
        {"kind": "scene", "things": [{"id": "basket", "at": "cả rổ"}, {"id": "penguin/explain", "at": "mua"}]},
        {"kind": "split", "at": "y", "top": {"things": [{"id": "fomo/cry"}]}, "bottom": {"things": [{"id": "coin", "at": "z"}]}}]}]}
    assert SB.no_empty_start(st) == 2
    sc = st["lines"][0]["shots"][0]["things"]
    assert "at" not in sc[1] and sc[0]["at"] == "cả rổ"


def test_only_one_logo_badge_at_a_time():
    import story as S
    lines = [{"text": "Ví dụ rổ như Apple, Microsoft, Nvidia và nhiều công ty khác nữa trong rổ này."}]
    out = S.project_logos(lines, [6.0], None, [{"start": 0.0, "dur": 6.0, "kind": "scene"}])
    assert len(out) == 1 and out[0]["slot"] == 0


def test_people_note_requires_buffett_and_wife():
    import story_bot as SB
    note = SB.people_note(["Index fund là thứ Warren Buffett dặn dùng cho số tiền ông để lại cho vợ.", "Mua cả rổ."])
    assert "câu 1" in note and "buffett_wife" in note and "buffett (" in note and "câu 2" not in note


def test_story_lines_one_sentence_each():
    import story_bot as SB
    t = "Đầu tiên, index fund là gì? Và vì sao nó được xem là cách đầu tư dài hạn an toàn bậc nhất cho người mới? " \
        "Index fund, hay quỹ chỉ số, không cố chọn cổ phiếu ngon."
    ls = SB.split_lines(t, SB.STORY_LINE_WORDS)
    assert len(ls) >= 2 and all(len(x.split()) <= 25 for x in ls)


def test_hidden_prop_not_offered_to_director():
    import story_bot as SB
    assert "fund_unit_card" not in SB.kit_catalog()


def test_index_fund_shorts_are_verbatim_highlights_with_hook():
    import json, re
    from pathlib import Path
    import story_bot as SB
    plan = json.loads((Path(__file__).resolve().parent.parent / "scripts" / "index-fund-approved.json").read_text(encoding="utf-8"))
    full = " ".join([plan["hook"], plan["intro"]] + [s["narration"] for s in plan["sections"]])
    for n, must in ((0, "79% chuyên gia"), (1, "$10K mỗi năm")):
        t = SB.short_text(plan, cta=False, n=n)
        assert t.startswith(t[:5]) and must in t.split(".")[0] + t.split("?")[0]
        for sent in re.split(r"(?<=[.?!])\s+", t):
            assert sent in full, sent   # câu nào cũng nguyên văn trong video dài
    assert "Buffett" in SB.short_text(plan, cta=False, n=0)


def test_show_people_makes_wife_visible_from_start():
    import story_bot as SB
    st = {"lines": [{"text": "Index fund cũng là thứ Warren Buffett dặn dùng cho chính số tiền ông để lại cho vợ.", "shots": [
        {"kind": "scene", "zoom": "in", "things": [{"id": "buffett/explain"}, {"id": "buffett_wife", "at": "cho vợ"}]}]}]}
    assert SB.show_people(st) == 1
    sh = st["lines"][0]["shots"][0]
    assert "at" not in sh["things"][1] and sh["zoom"] == "none"
