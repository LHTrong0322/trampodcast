"""Trọng 15/12: "không được phòng thủ nữa nhé, cứ tự tin bung lụa". Lời đọc và chữ trên hình không rào đón."""
import video_lint as V


def test_bat_cau_rao_don():
    assert V.hedge_issues(["Con số đó chỉ là ví dụ minh hoạ, không có gì đảm bảo."])
    assert V.hedge_issues(["Ví dụ minh hoạ, giả định 10% một năm"])


def test_cau_tu_tin_khong_bi_bat():
    assert not V.hedge_issues(["Khoản DCA giờ đã thành hơn 5 tỷ đồng.", "Thị trường hồi lại và vượt luôn đỉnh cũ."])


def test_lint_quet_ca_loi_doc():
    plan = {"hook": "Lương thấp có giàu được không?", "sections": [{"heading": "A", "narration": "Giả sử lãi 10% một năm."}]}
    assert any("phòng thủ" in x for x in V.lint(plan))
