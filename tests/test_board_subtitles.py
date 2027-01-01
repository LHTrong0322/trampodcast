"""Kiểm tra _build_subtitles trong board_long.py tạo cụm phụ đề đúng mốc thời gian."""
import board_long as BL


def test_build_subtitles_skips_video_and_splits_chunks():
    shots = [
        {"start": 0.0, "dur": 4.0, "kind": "scene", "line": "Một câu dài có khoảng mười hai chữ để chia thành hai cụm ngắn."},
        {"start": 4.0, "dur": 5.0, "kind": "video", "line": "Bỏ qua đoạn video outro"},
    ]
    cues = BL._build_subtitles(shots)
    assert len(cues) >= 2
    assert cues[0]["start"] == 0.0
    assert abs(cues[-1]["end"] - 4.0) < 0.02
    assert all("outro" not in c["text"] for c in cues)


def test_noHead_arrow_does_not_push_subtitle_up():
    """29/12: sợi dây (mũi tên không đầu) ở đáy khung không được đẩy phụ đề lên đè thân nhân vật."""
    import short_cut as S
    spec = {"width": 1920, "height": 1080, "shots": [{"start": 0, "dur": 5, "mg": [
        {"type": "arrow", "a": [0.17, 0.835], "b": [0.85, 0.835], "noHead": True}]}]}
    assert S.overlay_boxes(spec) == []
    spec["shots"][0]["mg"][0].pop("noHead")
    assert len(S.overlay_boxes(spec)) == 1


def test_cues_never_overlap_in_time():
    """29/12 (cảnh 79 "ngGiá cả leo thangng."): câu sau bắt đầu trước khi câu trước hết thì cụm trước phải tắt sớm."""
    import short_cut as S
    A = [{"start": 0.0, "end": 3.0, "text": "Một, chi tiêu hằng ngày yếu hơn kỳ vọng."},
         {"start": 2.6, "end": 5.0, "text": "Giá cả leo thang."}]
    _txt, placed = S.long_sub_ass(A, {"width": 1920, "height": 1080, "shots": []})
    for (a0, b0, *_), (a1, *_r) in zip(placed, placed[1:]):
        assert b0 <= a1 + 1e-9


def test_subtitle_avoids_character_body():
    """01/01/2027 (video 50 nguyên tắc: "chữ đè lên nhân vật"): phụ đề dời sang khoảng trống cạnh nhân vật, không đè thân."""
    import short_cut as S
    import board_layout as BLY
    spec = {"width": 1920, "height": 1080, "shots": [{"start": 0, "dur": 5, "kind": "board",
            "chars": [{"src": "assets/mascot/think.png", "x": 0.82, "y": 1.04, "h": 0.56}]}]}
    A = [{"start": 0.0, "end": 4.0, "text": "Bạn bấm vào video này, nghĩa là 80% đó bạn đi rồi."}]
    _txt, placed = S.long_sub_ass(A, spec)
    acts = S.char_actors(spec)
    for a, b, c, yb, hits, cx in placed:
        assert hits == []
        assert cx < S.LONG_CANVAS_W / 2
    assert acts and all(BLY.body_cover(tuple(v * 1920 / 1080 for v in S._sub_box("x", p[3], p[5])), acts[0]["act"]) <= S.CHAR_COVER_MAX
                        for p in placed)
