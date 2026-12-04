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
