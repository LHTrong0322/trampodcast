"""Trọng 21/12: video dài không đọc tên phần, không thẻ chapter, không câu bài học cho người mới."""
import board_long as B
import video_lint as V

PLAN = {"hook": "Hook một câu.", "intro": "Chào mừng mọi người.", "outro": "Kết. Bình luận cho mình biết nhé.",
        "sections": [{"heading": "Phần 1: Tuổi thơ", "narration": "Ông sinh năm 1946. Rồi ông lớn lên."},
                     {"heading": "Phần 2: Khách sạn", "narration": "Năm 1976 ông mua khách sạn."}]}


def test_mac_dinh_khong_doc_ten_phan():
    texts = [x["text"] for x in B.spoken_lines(PLAN)]
    assert not any("Tuổi thơ" in t for t in texts)
    assert "Tuổi" not in B.script_words(PLAN)


def test_ke_hoach_cu_van_doc_ten_phan():
    old = dict(PLAN, speak_headings=True)
    assert any("Tuổi thơ" in x["text"] for x in B.spoken_lines(old))


def test_bao_loi_the_chapter_va_cau_bai_hoc():
    bad = dict(PLAN, outro="Bài học cho người mới: giữ tiền. Bình luận cho mình biết nhé.")
    assert V.lesson_issues(bad)
    board = [{"from": "Hook một câu", "kind": "board", "chapter": True, "mg": []}]
    assert any("chapter" in e for e in B.check(PLAN, board))


def test_ten_chuong_youtube_bo_chu_phan():
    assert B.chapter_name("Phần 12: Hôm nay Trump giàu cỡ nào") == "Hôm nay Trump giàu cỡ nào"
