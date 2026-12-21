"""Trọng 21/12: sửa kịch bản (bỏ tên phần, thêm câu nối) vẫn dùng lại cụm giọng cũ còn y nguyên trong kho."""
import dialogue as D


class FakeL:
    def __init__(self, cached):
        self.cached = set(cached)

    def gemini_cached(self, voice, text):
        return text in self.cached


CAST = {"characters": {"a": {"voice": "gemini:Ludo@kol"}}}


def _lines(*ts):
    return [{"speaker": "a", "text": t} for t in ts]


def test_lay_lai_cum_cu_khi_lech_vi_tri():
    # kho cũ có cụm "C. D. E." (trước đây gộp sau câu tên phần); kịch bản mới bỏ tên phần nên cụm lệch đi 1 câu
    L = FakeL({"C. D. E."})
    b = D._plan_batches(_lines("A.", "B.", "C.", "D.", "E.", "F."), CAST, L)
    texts = [" ".join(ln["text"] for _, ln in g) for _, g in b]
    assert "C. D. E." in texts
    assert texts[0] == "A. B."


def test_khong_co_kho_thi_gop_nhu_cu():
    b = D._plan_batches(_lines("A.", "B.", "C.", "D."), CAST, FakeL(set()))
    assert [len(g) for _, g in b] == [3, 1]
