"""dialogue.squeeze_gaps / segment_suspect: Trọng 15/12 (kinh doanh nhỏ lượt 1, giây 00:51 mất tiếng)."""
import array

import dialogue as D

SR = 16000


def _loud(sec):
    return array.array("h", [8000, -8000] * int(SR * sec / 2)).tobytes()


def _quiet(sec):
    return b"\x00\x00" * int(SR * sec)


def test_long_gap_inside_is_squeezed():
    pcm = _loud(1) + _quiet(3) + _loud(1)
    out, gaps = D.squeeze_gaps(pcm, SR)
    assert gaps and 2.9 <= gaps[0] <= 3.1
    assert 2.3 <= len(out) / 2 / SR <= 2.6          # 1 + 0,45 + 1


def test_normal_pause_kept():
    pcm = _loud(1) + _quiet(0.8) + _loud(1)
    out, gaps = D.squeeze_gaps(pcm, SR)
    assert out == pcm and gaps == []


def test_edge_silence_untouched():
    pcm = _quiet(2) + _loud(1)
    out, gaps = D.squeeze_gaps(pcm, SR)
    assert out == pcm and gaps == []


def test_suspect_short_and_silent():
    assert D.segment_suspect(_loud(0.5), SR, 12)                 # 12 chữ trong 0,5 giây
    assert D.segment_suspect(_loud(0.3) + _quiet(2), SR, 4)      # gần như im lặng
    assert D.segment_suspect(_loud(3), SR, 12) is None
