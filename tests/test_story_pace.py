"""Trọng 04/12: cú hình có giá trị thì giữ lâu, ít giá trị thì lướt nhanh, không giá trị thì bỏ (story.pace)."""
import story as S


def _line(text, shots):
    return {"text": text, "shots": shots}


BOARD = {"kind": "board", "title": "BTC 1 ngày", "at": "năm mươi mốt", "items": [{"big": "-15%", "text": "giảm"}]}
SCENE = {"kind": "scene", "set": "studio", "labels": [{"text": "THẤP NHẤT", "x": 0.5, "y": 0.2}]}
TEXT = ("Bitcoin vừa mất mười lăm phần trăm trong một ngày, xuống quanh năm mươi mốt nghìn đô, "
        "thấp nhất từ tháng tám năm hai nghìn không trăm hai mươi tư.")


def _plan(after):
    return {"kind": "story", "lines": [_line(TEXT, [{"kind": "scene", "set": "studio"}, BOARD, {**SCENE, "at": "thấp nhất", **after}]),
                                       _line("Câu sau.", [{"kind": "scene", "set": "studio"}])]}


def test_the_so_giu_lau_canh_phu_bi_lui_hoac_bo():
    shots = S.build_props(_plan({}))["shots"]
    board = next(s for s in shots if s["kind"] == "board")
    assert board["dur"] >= S.HOLD_HIGH - 0.01


def test_canh_none_bi_bo_han():
    shots = S.build_props(_plan({"value": "none"}))["shots"]
    assert [s["kind"] for s in shots] == ["scene", "board", "scene"]   # còn cảnh mở, thẻ số, câu sau
    assert not any(l["text"] == "THẤP NHẤT" for s in shots for l in s.get("labels", []))


def test_canh_low_chi_luot_nhanh():
    plan = {"kind": "story", "lines": [_line(TEXT, [{"kind": "scene", "set": "studio"}, {**SCENE, "at": "mười lăm", "value": "low"}]),
                                       _line("Câu sau.", [{"kind": "scene", "set": "studio"}])]}
    low = S.build_props(plan)["shots"][1]
    assert low["dur"] <= S.LOW_MAX + S.GAP + 0.01


def test_cau_nao_cung_con_it_nhat_1_hinh_va_bot_cham_thay_du():
    plan = {"kind": "story", "lines": [_line("Một câu ngắn thôi.", [{**SCENE, "value": "none"}])]}
    assert len(S.build_props(plan)["shots"]) == 1
    assert len(S.build_props(_plan({"value": "none"}), pace_shots=False)["shots"]) == 4


def test_doan_gia_tri_mac_dinh():
    assert S.shot_value(BOARD) == "high"
    assert S.shot_value(SCENE) == "mid"
    assert S.shot_value({**SCENE, "value": "low"}) == "low"


def test_the_chuong_va_man_dang_ky_khong_bi_bo():
    chap = {"kind": "board", "title": "Phần 1", "_fixed": True, "value": "none"}
    sub = {"kind": "subscribe", "set": "studio", "value": "none"}
    assert S.shot_value(chap) == "fixed" and S.shot_value(sub) == "high"
    plan = {"kind": "story", "lines": [_line(TEXT, [chap, {**SCENE, "at": "mười lăm"}]),
                                       _line("Nhớ đăng ký kênh nhé.", [sub])]}
    shots = S.build_props(plan)["shots"]
    assert [s["kind"] for s in shots] == ["board", "scene", "subscribe"]


def test_khong_con_tieng_vut_hay_bip(tmp_path, monkeypatch):
    # Trọng 05/12: "fix cái âm thanh huỵt huỵt mỗi lần chữ hiện lên"
    import wave
    monkeypatch.delenv("STORY_WHOOSH", raising=False)
    monkeypatch.delenv("STORY_POP", raising=False)
    f = S.sfx_track([0.5, 1.0, 2.0], [1.0, 3.0], 4.0, tmp_path / "sfx.wav")
    with wave.open(str(f)) as w:
        assert set(w.readframes(w.getnframes())) == {0}
