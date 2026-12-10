"""Cửa khung (10/12): NVIDIA nháp 121/129 câu dưới 8 điểm vẫn báo như thường. Giờ phải báo CHƯA ĐẠT."""
import story_review as RV


def _st(low, n=100, err=None):
    h = [{"round": 0, "avg": 5.2, "low": []}]
    if err:
        h.append({"round": 1, "error": err})
    return {"review": {"pass": 8, "lines": n, "low_lines": low, "min": 3, "history": h}}


def test_gate_fails_when_many_low_and_says_why():
    ok, why = RV.gate(_st(94, 100, "không có mô hình chấm ảnh: hết lượt"))
    assert not ok and "94/100" in why and "hết lượt" in why
    s = RV.summary(_st(94, 100, "không có mô hình chấm ảnh: hết lượt"))
    assert s.startswith("⛔") and "sửa 0 vòng (dừng vì lỗi" in s


def test_gate_passes_when_few_low():
    ok, _ = RV.gate(_st(10, 100))
    assert ok and not RV.summary(_st(10, 100)).startswith("⛔")


def test_gate_fails_when_not_reviewed():
    assert not RV.gate({"review": {"error": "x"}})[0]
    assert RV.summary({}).startswith("⛔")


# Trọng 10/12 chiều: NVIDIA "quá tệ", mở đầu thiếu hấp dẫn, cảnh chưa liên quan: siết bot chấm + bot khán giả
def _story_with_chapter():
    sh = {"kind": "scene", "set": "x", "things": [{"id": "a"}]}
    ch = {"kind": "board", "_fixed": True, "items": []}
    return {"lines": [{"text": "a", "shots": [sh]}, {"text": "b", "shots": [sh]}, {"text": "Phần 1.", "shots": [ch]},
                      {"text": "c", "shots": [sh]}]}


def test_open_lines_long_and_short():
    assert RV.open_lines(_story_with_chapter()) == {0, 1}
    st = {"lines": [{"text": str(i), "shots": []} for i in range(6)]}
    assert RV.open_lines(st) == {0, 1, 2}
    assert RV.need_of(_story_with_chapter(), 0) == RV.PASS_OPEN and RV.need_of(_story_with_chapter(), 3) == RV.PASS


def test_gate_fails_on_weak_opening():
    st = _st(1, 100)
    st["review"]["open_low"] = [1]
    ok, why = RV.gate(st)
    assert not ok and "MỞ ĐẦU" in why


def test_gate_fails_when_audience_hook_weak():
    st = _st(1, 100)
    st["audience_review"] = {"hook_3s": 6, "giu_15s": 9}
    ok, why = RV.gate(st)
    assert not ok and "hook 3 giây 6/10" in why


def test_gate_stricter_10_percent():
    assert not RV.gate(_st(11, 100))[0]


def test_audience_flags_push_lines_into_redo():
    st = _story_with_chapter()
    items = [{"k": 1, "line": 0, "shot": 0, "score": 9.0, "issue": "", "fix": ""},
             {"k": 4, "line": 3, "shot": 0, "score": 9.0, "issue": "", "fix": ""}]
    hit = RV._apply_audience(st, items, {"luot_qua": [{"n": 1, "why": "logo đứng một mình", "fix": "Jensen + chip"},
                                                       {"n": 4, "why": "lạc đề", "fix": "logo/NVDA"}]})
    assert hit == [1, 4] and items[0]["score"] == 6.0 and items[1]["score"] == 5.0
    assert "lướt qua" in items[0]["issue"] and "Jensen" in items[0]["fix"]
