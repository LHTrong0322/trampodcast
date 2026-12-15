"""Trọng 15/12: sau câu chào kênh, trong cảnh intro thương hiệu nhạc nền phải nổi lên."""
import numpy as np

import rig_test


def test_intro_windows_only_brand_intro():
    shots = [{"start": 0, "dur": 5, "kind": "puppet"},
             {"start": 5, "dur": 6, "kind": "video", "video": "assets/brand/intro-phu-thuy-B-16x9.mp4"},
             {"start": 11, "dur": 3, "kind": "video", "video": "assets/clips/x.mp4"}]
    assert rig_test.intro_windows(shots) == [(5.0, 11.0)]


def test_music_swells_in_intro_pause_only():
    hop = 0.02
    n = int(20 / hop)
    speech = np.ones(n, bool)
    speech[int(8 / hop):int(10 / hop)] = False    # nghỉ sau câu chào, trong cảnh intro
    speech[int(15 / hop):int(16 / hop)] = False   # nghỉ thường, ngoài intro
    tg = rig_test.music_target(speech, hop, 0.6, [(5.0, 11.0)])
    assert tg[int(9 / hop)] == rig_test.SWELL
    assert np.isclose(tg[int(15.5 / hop)], 0.42 * 0.6)
    assert np.isclose(tg[int(6 / hop)], 0.16 * 0.6)    # giọng đang đọc thì nhạc vẫn lùi
    g = rig_test._smooth_gain(tg, hop, 0.08, 0.6)
    assert g[int(9.9 / hop)] > 3 * g[int(7.9 / hop)]   # nhạc nổi rõ lên trong 2 giây nghỉ
