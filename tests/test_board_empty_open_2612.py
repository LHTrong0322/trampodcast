"""Trọng 26/12: cảnh bảng giấy không được trống trơn ở đầu cảnh (video Gen Z giây 16 chỉ có phụ đề)."""
import board_long as B


def test_board_with_all_late_items_gets_one_at_start():
    s = {"start": 10.0, "dur": 8.0, "kind": "board",
         "chars": [{"name": "a", "t": 15.0}], "mg": [{"type": "chip", "t": 12.0}]}
    warn = []
    B._fill_empty_open(s, 2, warn)
    assert "t" not in s["chars"][0]
    assert warn and "cảnh 3" in warn[0]


def test_scene_with_set_or_early_item_untouched():
    s = {"start": 0.0, "dur": 5.0, "kind": "scene", "set": "x.jpg", "chars": [{"name": "a", "t": 3.0}]}
    B._fill_empty_open(s, 0, [])
    assert s["chars"][0]["t"] == 3.0
    s2 = {"start": 0.0, "dur": 5.0, "kind": "board", "chars": [{"name": "a"}], "mg": [{"t": 3.0}]}
    B._fill_empty_open(s2, 0, [])
    assert "t" not in s2["chars"][0] and s2["mg"][0]["t"] == 3.0


def test_board_only_chips_late_moves_first_chip():
    s = {"start": 4.0, "dur": 6.0, "kind": "board", "mg": [{"t": 7.0}, {"t": 9.0}]}
    B._fill_empty_open(s, 0, [])
    assert s["mg"][0]["t"] == 4.3
