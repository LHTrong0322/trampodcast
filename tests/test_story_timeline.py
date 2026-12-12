import story as S


def test_thanh_moc_nam_bat_theo_thu_tu_va_bo_qua_khi_khong_co():
    lines = [{"text": "Mở đầu không có năm.", "shots": []}, {"text": "Năm 1993, họ mở công ty.", "shots": []},
             {"text": "Rồi năm 2012, AI tới.", "shots": []}]
    durs = [2.0, 2.0, 2.0]
    assert S.project_timeline({}, lines, durs, None) is None
    tl = S.project_timeline({"timeline": [{"year": 1993, "at": "Năm 1993"}, {"year": 2012, "at": "năm 2012"},
                                          {"year": 2026, "at": "không có cụm này"}]}, lines, durs, None)
    assert tl["years"] == [1993, 2012, 2026]
    assert [m["year"] for m in tl["marks"]] == [1993, 2012]
    assert tl["marks"][0]["t"] < tl["marks"][1]["t"]


def test_intro_thuong_hieu_bat_dung_cau_chao_va_bo_qua_khi_khong_ghi():
    lines = [{"text": "Năm 1993, họ mở công ty.", "shots": []},
             {"text": "Tên ông là Jensen Huang. Chào mừng mọi người đã quay trở lại với Smart Penguin Insights.", "shots": []}]
    assert S.project_brand_intro({}, lines, [2.0, 5.0], None, True) is None
    bi = S.project_brand_intro({"brand_intro": "phu-thuy-B"}, lines, [2.0, 5.0], None, True)
    assert bi["src"].endswith("intro-phu-thuy-B-16x9.mp4")
    assert 2.25 < bi["t"] < 7.25   # nằm trong câu chào, sau chữ "Jensen Huang"
    assert S.project_brand_intro({"brand_intro": "khong-co"}, lines, [2.0, 5.0], None, True) is None


def test_cong_chat_luong_khong_chan_nhap_giong_free():
    import story_long as SL
    assert SL.free_voice("vieneu:Hải Đăng")
    assert SL.free_voice("vieneu_clone:abc")
    assert not SL.free_voice("")
    assert not SL.free_voice("gemini:Ludo@kol")
