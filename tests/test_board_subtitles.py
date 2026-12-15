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
