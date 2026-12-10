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
