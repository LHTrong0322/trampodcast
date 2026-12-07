"""Trọng 07/12: giọng đọc nghỉ như người thật, nghỉ theo dấu câu và hết chương."""
import dialogue as D


def test_nghi_theo_dau_cau():
    assert D.natural_pause({"text": "Vì sao bạn vẫn chưa giàu?"}) == D.PAUSE_ASK
    assert D.natural_pause({"text": "Lạm phát lối sống là bẫy đầu tiên."}) == D.PAUSE_STOP
    assert D.natural_pause({"text": "Câu chuyện bắt đầu từ \"anh Hoàng.\""}) == D.PAUSE_STOP
    assert D.natural_pause({"text": "Nam thì khác,"}) == D.PAUSE_COMMA
    assert D.natural_pause({"text": "Anh chọn cách"}) == D.PAUSE_COMMA


def test_het_chuong_nghi_lau_nhat():
    assert D.natural_pause({"text": "Xong phần một.", "pause": 1.1}) == 1.1
    assert D.PAUSE_COMMA < D.PAUSE_STOP < D.PAUSE_ASK < 1.1
