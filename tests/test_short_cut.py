"""Cắt Short thẳng từ video dài (short_cut.py): dò mốc câu theo chỗ nghỉ giọng, chia phụ đề 1 hàng."""
import short_cut as SC


def test_align_khop_cau_vao_cho_nghi():
    # 3 câu, mỗi câu 8 chữ (khoảng 2,1 giây ở 3,75 chữ/giây), nghỉ 0,5 giây giữa các câu
    lines = ["một hai ba bốn năm sáu bảy tám"] * 3
    sil = [(2.1, 2.6), (2.9, 2.95), (4.7, 5.2), (7.3, 7.8)]   # (2.9, 2.95) là chỗ ngắt hơi giả giữa câu
    res = SC.align(lines, sil, cuts=[], audio_end=8.0)
    assert [r["start"] for r in res] == [0.0, 2.6, 5.2]
    assert [r["end"] for r in res] == [2.1, 4.7, 7.3]


def test_align_anchor_ep_cau():
    lines = ["một hai ba bốn năm sáu bảy tám"] * 2
    sil = [(2.1, 2.6), (4.7, 5.2), (7.3, 7.8)]
    assert SC.align(lines, sil, cuts=[], audio_end=8.0)[1]["start"] == 2.6
    # máy dò lệch thì ép câu 1 bắt đầu gần giây 5: chỉ còn chỗ nghỉ kết thúc ở 5,2 hợp lệ
    res = SC.align(lines, sil, cuts=[], audio_end=8.0, anchors={1: 5.0})
    assert res[1]["start"] == 5.2


def test_chunks_moi_cum_mot_hang():
    text = "Năm 1965 Buffett mua lại nhà máy dệt Berkshire Hathaway, rồi biến nó thành tập đoàn đầu tư lớn nhất nước Mỹ."
    cs = SC.chunks(text)
    assert " ".join(cs) == text
    assert all(SC._sub_font().getlength(c) <= 1350 or len(c.split()) < 4 for c in cs)


def test_ts():
    assert SC.ts(65.5) == "0:01:05.50"


def test_from_spec_lay_moc_bang_phan_canh():
    shots = [{"start": 0.0, "dur": 3.0, "line": "Câu một."},
             {"start": 3.0, "dur": 2.0, "line": ""},   # cảnh không lời (thẻ, video chèn) bị bỏ
             {"start": 5.0, "dur": 4.0, "line": "Câu hai dài,"},
             {"start": 9.0, "dur": 3.0, "line": "và hết."}]
    sil = [(2.6, 3.1), (6.0, 6.3), (8.7, 9.05)]   # (6.0, 6.3) là chỗ lấy hơi giữa câu hai, không được cắt ở đó
    res = SC.from_spec(shots, sil, audio_end=12.0)
    assert [r["text"] for r in res] == ["Câu một.", "Câu hai dài,", "và hết."]
    assert res[1]["end"] == 8.7 and res[2]["start"] == 9.05
    assert res[0]["end"] == 2.6   # hết ở chỗ nghỉ cuối cảnh của nó, không kéo sang cảnh thẻ không lời


def test_video_dai_dung_dung_cong_thuc_phu_de_short():
    # Trọng 19/12: phụ đề video dài "y hệt sub của short, không được khác chút nào"
    import short_cut as S
    assert S.sub_style(S.SUB_MARGIN_V).replace(str(S.SUB_MARGIN_V), "M") == S.sub_style(S.LONG_SUB_MARGIN_V).replace(str(S.LONG_SUB_MARGIN_V), "M")
    cues = S.line_cues(2.0, 6.0, "Bà Ba bán cơm sườn trước cổng khu công nghiệp, mỗi tháng lãi 31 triệu.")
    assert [c for _, _, c in cues] == S.chunks("Bà Ba bán cơm sườn trước cổng khu công nghiệp, mỗi tháng lãi 31 triệu.")
    assert cues[0][0] == 2.0 and abs(cues[-1][1] - 6.0) < 1e-9
