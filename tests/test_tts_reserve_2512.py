"""Trọng 25/12 ("bạn đã dùng hết key chưa? ... nhiều key đọc được có 9 câu"): lỗi gốc.
Mỗi lần tạo Gemini mới, khối giữ key cho podcast lấy 2 key cuối của danh sách ĐÃ LỌC (bỏ key giữ trước đó),
nên mỗi đối tượng mới lại giấu thêm 2 key. Sau 4 đối tượng, 8/10 key bị giấu, lượt dựng chết sớm.
Đúng: luôn giữ đúng 2 key cuối của KHO ĐẦY ĐỦ, bao nhiêu đối tượng cũng vậy."""
import os
import podcast as P
import dialogue as D


class _R:
    status_code = 200
    text = ""

    def json(self):
        return {"candidates": [{"content": {"parts": [{"inlineData": {"data": ""}}]}, "finishReason": "STOP"}]}


def test_reserve_same_two_keys_across_instances(monkeypatch):
    P._SKIP_KEYS.clear(); P._SPENT.clear()
    for i in range(2, 10):
        monkeypatch.setenv(f"GEMINI_API_KEY{i}", f"k{i}")
    monkeypatch.setenv("GEMINI_API_KEY", "k1")
    monkeypatch.delenv("INSIGHT_GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("GEMINI_API_KEYS", raising=False)
    monkeypatch.setattr(D, "TTS_RESERVE_KEYS", 2)
    monkeypatch.setattr(P.requests, "post", lambda *a, **k: _R())
    D._cap_tts_runaway()
    body = {"contents": [{"role": "user", "parts": [{"text": "## Transcript:\nxin chào"}]}],
            "generationConfig": {"responseModalities": ["AUDIO"], "maxOutputTokens": 10}}
    for _ in range(5):
        g = P.Gemini("k1")
        try:
            P.Gemini._post(g, "m", body)
        except Exception:
            pass
    assert P._SKIP_KEYS == {"k8", "k9"}
    g = P.Gemini("k1")
    assert [k for k in g.keys if k not in P._SKIP_KEYS] == [f"k{i}" for i in range(1, 8)]


def test_default_reserve_is_one_key(monkeypatch):
    """Trọng 25/12: "GIỮ 1 KEY CHO PODCAST THÔI"."""
    monkeypatch.delenv("TTS_RESERVE_KEYS", raising=False)
    monkeypatch.chdir(__import__("tempfile").mkdtemp())
    assert D._reserve_keys() == 1
    P._SKIP_KEYS.clear(); P._SPENT.clear()
