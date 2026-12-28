"""29/12: cover.frame là phần sáu của Short (1..6). Số ngoài khoảng phải bị cửa soát chặn trước khi cắt."""
import short_advisor as SA

A = [{"i": i, "start": i * 5.0, "end": i * 5.0 + 5.0, "text": f"Câu số {i} có 1 con số."} for i in range(10)]


def _plan(frame):
    return {"v": 2, "shorts": [{"slug": "a", "title": "CÂU HỎI\\NCÓ 1 SỐ", "lines": [[0, 5]], "hook_type": "so_nguoc_doi",
                                "payoff": "x", "cover": {"frame": frame, "white": "A", "yellow": "B", "label": "C"}}]}


def _errs(frame):
    return [m for k, lvl, m in SA.check_plan(_plan(frame), A) if lvl == "LỖI" and "cover.frame" in m]


def test_frame_trong_khoang_qua():
    assert not _errs(3) and not _errs(1.5) and not _errs("L384.89:212")


def test_frame_ngoai_khoang_bi_chan():
    assert _errs(8) and _errs(0) and _errs("abc")
