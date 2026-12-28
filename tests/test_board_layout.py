"""Trọng 28/12: thẻ số 6 đè mặt ông Tư, nhân vật to quá khung. Máy soát phải bắt được trước khi gửi bảng phân cảnh."""
import board_layout as BL
from board_kit import C, bd, cards, chip, sc

TU = "ong_tu_appraiser_moss"


def test_six_cards_over_face_and_off_frame():
    sh = bd("Hết video này", [C(TU, 0.8, 0.74)], mg=[cards(6, "món mua trong im lặng", 0.38, 0.4)])
    msgs = [m for m, _ in BL.collisions(sh)]
    assert any("MẶT" in m for m in msgs)
    assert any("ngoài khung" in m for m in msgs)


def test_six_cards_fixed_layout_clean():
    sh = bd("Đây là 6 thứ đó", [C(TU, 0.89, 0.6)], mg=[cards(6, "món mua trong im lặng", 0.41, 0.3, gap=0.13)])
    sh["chars"] = [BL.fit_char(c, BL.push_of(sh))[0] for c in sh["chars"]]
    assert BL.collisions(sh) == []


def test_chips_overlap():
    sh = bd("x", mg=[chip("Một nhãn khá dài ở giữa", 0.5, 0.3), chip("Nhãn thứ hai cũng dài", 0.52, 0.31)])
    assert any("đè lên" in m for m, _ in BL.collisions(sh))


def test_big_character_fitted_into_frame():
    sh = sc("x", "set_tu_appraisal_office", [C(TU, 0.66, 0.95)])
    c, msg = BL.fit_char(sh["chars"][0], BL.push_of(sh))
    assert msg
    t0, t1 = BL._vis(str(BL.ROOT / c["src"]))
    z = 1 + BL.push_of(sh)["z"]
    assert (t1 - t0) * c["h"] * z <= BL.CHAR_MAX + 1e-3
    feet = c["y"] - c["h"] * (1 - t1)
    assert 0.5 + (feet - 0.5) * z <= BL.FEET_MAX + 1e-3
