"""Đọc số tiếng Việt cho giọng máy (Trọng 23/11: phụ đề chữ số, giọng đọc chữ; S&P 500 đọc 'ét en pi năm trăm')."""
import vi_num as N


def test_numbers():
    for x, want in [("94", "chín mươi tư"), ("21", "hai mươi mốt"), ("15", "mười lăm"), ("105", "một trăm lẻ năm"),
                    ("1957", "một nghìn chín trăm năm mươi bảy"), ("2025", "hai nghìn không trăm hai mươi lăm"),
                    ("0.03", "không phẩy không ba"), ("6,910", "sáu nghìn chín trăm mười"), ("1.6", "một phẩy sáu")]:
        assert N.read_number(x) == want


def test_sentence_keeps_codes():
    t = N.say_numbers("S&P 500 tăng 10 phần trăm, VN30 vẫn giữ")
    assert t.startswith("ét en pi năm trăm tăng mười phần trăm") and "VN30" in t


def test_dates_and_vn_0201():
    """Trọng 02/01/2027: "ngày 30/12 phải đọc là ngày 30 tháng 12", "đừng đọc VN" (đọc Việt Nam)."""
    assert N.say_dates("Ngày 24/6/2027 là hạn chót") == "Ngày 24 tháng 6 năm 2027 là hạn chót"
    assert N.say_dates("giấy phép số 01 hôm 24/12, vốn") == "giấy phép số 01 hôm 24 tháng 12, vốn"
    assert N.say_dates("Rồi ngày 30/12, SCEX sửa") == "Rồi ngày 30 tháng 12, SCEX sửa"
    assert N.say_dates("tháng 2/2025, Bybit") == "tháng 2 năm 2025, Bybit"
    assert N.say_dates("bỏ trần 30/12") == "bỏ trần ngày 30 tháng 12"
    assert N.say_dates("một phần 1/7 xuất khẩu") == "một phần 1/7 xuất khẩu"   # phân số giữ nguyên
    assert N.say_dates("sàn VN, VN30 và VN-Index") == "sàn Việt Nam, VN30 và VN-Index"


def test_speakable_dates_0201():
    import voice_ab as VA
    t = VA.speakable("Rồi ngày 30/12, SCEX sửa hợp đồng ở VN.")
    assert "trên" not in t and "ngày ba mươi tháng mười hai" in t and "Việt Nam" in t


def test_brand_logo_warning_0201():
    """Trọng 02/01/2027: câu nhắc sàn, ví crypto nào thì cảnh đó phải có logo thật."""
    import board_long as B
    plan = {"hook": "Gửi sàn SCEX 1 tỷ. Rồi Bybit bị hack.", "sections": []}
    bd = [{"from": "Gửi sàn SCEX", "kind": "board", "mg": [{"type": "logo", "src": "assets/logos/SCEX.png"}]},
          {"from": "Rồi Bybit", "kind": "board", "mg": []}]
    w = B.brand_logo_warnings(plan, bd)
    assert len(w) == 1 and "BYBIT" in w[0]
