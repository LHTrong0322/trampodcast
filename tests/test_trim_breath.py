"""Trọng 05/12: bỏ tiếng "huỵt" (hít/thở) ở đầu, cuối mỗi câu đọc, vì nó rơi đúng lúc đổi khung hình."""
import array
import math
import random

import dialogue as D

SR = 24000


def _clip(breath=0.4, speech=1.0, after=0.4):
    rnd = random.Random(1)
    a = array.array("h")
    a.extend(0 for _ in range(int(0.2 * SR)))                                         # lặng
    a.extend(int(rnd.uniform(-1, 1) * 1500) for _ in range(int(breath * SR)))         # hít hơi: tiếng xì nhỏ
    a.extend(int(12000 * math.sin(2 * math.pi * 220 * k / SR)) for k in range(int(speech * SR)))   # tiếng nói
    a.extend(int(rnd.uniform(-1, 1) * 1500) for _ in range(int(after * SR)))          # thở ra
    return a.tobytes()


def test_cat_hoi_tho_dau_cuoi_giu_tieng_noi():
    out = D.trim_breath(_clip(), SR)
    secs = len(out) / 2 / SR
    assert 1.0 <= secs <= 1.0 + 0.08 + 0.16 + 0.02   # chỉ còn tiếng nói + chút đệm
    peak = max(abs(x) for x in array.array("h", out))
    assert peak > 10000


def test_doan_qua_ngan_hoac_im_lang_thi_giu_nguyen():
    tiny = array.array("h", [0] * 100).tobytes()
    assert D.trim_breath(tiny, SR) == tiny
    quiet = array.array("h", [0] * SR).tobytes()
    assert D.trim_breath(quiet, SR) == quiet
