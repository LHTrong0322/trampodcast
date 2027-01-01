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
    text, _ = S.long_sub_ass([{"start": 2.0, "end": 6.0, "text": "Bà Ba bán cơm sườn"}], {"width": 1920, "height": 1080, "shots": []})
    assert S.sub_style(S.SUB_MARGIN_V) in text and "PlayResX: 1080" in text
    cues = S.line_cues(2.0, 6.0, "Bà Ba bán cơm sườn trước cổng khu công nghiệp, mỗi tháng lãi 31 triệu.")
    assert [c for _, _, c in cues] == S.chunks("Bà Ba bán cơm sườn trước cổng khu công nghiệp, mỗi tháng lãi 31 triệu.")
    assert cues[0][0] == 2.0 and abs(cues[-1][1] - 6.0) < 1e-9


def test_cum_phu_de_khong_ket_thuc_bang_tu_treo():
    """Trọng 19/12: phụ đề "lúc đó là VP of Safety &" bị cắt giữa ý. Không cụm nào được kết thúc bằng từ nối/ký hiệu treo."""
    import short_cut as S
    for t in ["Daniela, lúc đó là VP of Safety & Policy ở OpenAI, cũng rời đi cùng anh trai.",
              "Bà Ba bán cơm sườn trước cổng khu công nghiệp từ 5 giờ tới 9 giờ sáng mỗi ngày",
              "Anh ấy làm việc với những người giỏi nhất của ngành AI và của cả thung lũng Silicon"]:
        cs = S.chunks(t)
        assert " ".join(cs).split() == t.split()
        for c in cs[:-1]:
            assert not S._dangles(c.split()[-1]), c


def test_phu_de_video_dai_ne_the_ten_va_tu_kiem():
    """Trọng 19/12: phụ đề video dài đè thẻ "Daniela Amodei - VP Safety". Phụ đề phải tự né mọi chữ đang hiện trên hình
    và bước tự kiểm (sub_check) không còn lỗi."""
    import short_cut as S
    spec = {"width": 1920, "height": 1080, "shots": [
        {"start": 10, "dur": 8, "mg": [{"type": "chip", "text": "Daniela Amodei - VP Safety", "x": 0.52, "y": 0.88, "t": 11}]},
        {"start": 18, "dur": 5, "mg": [{"type": "lower", "name": "Dario Amodei", "role": "CEO", "t": 18.2}]},
        {"start": 23, "dur": 5, "mg": [{"type": "counter", "to": 61, "suffix": " tỷ đô", "x": 0.5, "y": 0.5, "t": 23.2}]}]}
    A = [{"start": 10.5, "end": 15, "text": "Daniela, lúc đó là VP of Safety & Policy ở OpenAI, cũng rời đi cùng anh trai."},
         {"start": 18.3, "end": 21, "text": "Dario Amodei là người sáng lập Anthropic năm 2021."},
         {"start": 23.3, "end": 26, "text": "Định giá lúc đó đã lên tới 61 tỷ đô."}]
    text, placed = S.long_sub_ass(A, spec)
    assert S.sub_check(placed) == []
    scale = 1920 / S.LONG_CANVAS_W
    boxes = S.overlay_boxes(spec)
    for a, b, c, yb, *_ in placed:
        sb = S._sub_box(c, yb)
        for o in boxes:
            if o["t0"] < b and o["t1"] > a:
                assert S._hit(sb, tuple(v / scale for v in o["box"]), pad=0) == 0, (c, o["what"])
    # cùng khung ngang 1080 và cùng dòng kiểu chữ của Short
    assert "PlayResX: 1080" in text and S.sub_style(S.SUB_MARGIN_V) in text


def test_moi_cum_phu_de_vua_1_dong():
    """Trọng 19/12: cụm phụ đề gãy 2 dòng thì đè số/nhãn (video dài) và đè logo (Short). Mọi cụm phải vừa 1 dòng."""
    import short_cut as S
    for t in ["giá pha loãng hơn 2,3 nghìn tỷ đô la.", "Top 1 App Store, vượt qua cả ChatGPT.",
              "Phần 2: Đánh thẳng điểm mù ChatGPT", "Daniela, lúc đó là VP of Safety & Policy ở OpenAI, cũng rời đi cùng anh trai."]:
        for c in S.chunks(t):
            assert S._sub_font().getlength(c) + 12 <= S.SUB_WRAP_W, c


def test_video_da_in_phu_de_thi_short_khong_in_them(tmp_path):
    """23/12: Short cắt từ video dài đã in phụ đề không được có 2 lớp chữ."""
    import shutil
    import subprocess
    import pytest
    from PIL import Image
    if not shutil.which("ffmpeg"):
        pytest.skip("không có ffmpeg")
    import short_cut as S
    v = tmp_path / "v.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=white:s=320x180:d=3", "-f", "lavfi",
                    "-i", "sine=d=3", "-shortest", "-c:v", "libx264", "-c:a", "aac", str(v)], check=True)
    brand = tmp_path / "b.png"; Image.new("RGBA", (200, 60), (0, 0, 0, 0)).save(brand)
    A = [{"text": "Câu thử số một rất ngắn", "start": 0.3, "end": 2.5}]
    plan = {"prefix": "t", "aspect": "16:9", "shorts": [{"slug": "a", "title": "THỬ", "lines": [[0, 0]]}]}
    S.Cutter(v, A, plan, brand, tmp_path / "o1").make(1, plan["shorts"][0])
    assert ",Sub," in (tmp_path / "o1" / "a.ass").read_text(encoding="utf-8")
    S.Cutter(v, A, plan, brand, tmp_path / "o2", src_subs=True).make(1, plan["shorts"][0])
    assert ",Sub," not in (tmp_path / "o2" / "a.ass").read_text(encoding="utf-8")
