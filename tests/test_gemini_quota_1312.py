"""Trọng 13/12: key hết lượt ngày của 1 model vẫn phải được dùng cho model khác."""
import podcast as P


class R:
    def __init__(self, code, text=""):
        self.status_code, self.text = code, text

    def json(self):
        return {"ok": True}


def test_per_day_quota_is_per_model(monkeypatch):
    P._SKIP_KEYS.clear(); P._SPENT.clear()
    calls = []

    def post(url, json=None, timeout=None, headers=None):
        k = headers["x-goog-api-key"]
        calls.append((url.split("/")[-1].split(":")[0], k))
        if "model-a" in url:
            return R(429, "Quota exceeded PerDay")
        return R(200)

    monkeypatch.setattr(P.requests, "post", post)
    monkeypatch.setattr(P, "log", lambda *a, **k: None)
    for i in range(2, 10):
        monkeypatch.delenv(f"GEMINI_API_KEY{i}", raising=False)
    monkeypatch.setenv("GEMINI_API_KEY", "k2")
    monkeypatch.setenv("GEMINI_API_KEY2", "k3")
    monkeypatch.delenv("INSIGHT_GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("GEMINI_API_KEYS", raising=False)
    g = P.Gemini("k1")
    out = g._try_models(["model-a", "model-b"], lambda m: g._post(m, {}))
    assert out == {"ok": True}
    # model-a thử đủ 3 key, rồi model-b chạy lại từ key đầu (không bị bỏ vì hết lượt model-a)
    assert [c for c in calls if c[0] == "model-a"] == [("model-a", "k1"), ("model-a", "k2"), ("model-a", "k3")]
    assert calls[-1] == ("model-b", "k1")
    assert not P._SKIP_KEYS
    # lần gọi sau không đốt lượt model-a nữa
    calls.clear()
    g2 = P.Gemini("k1")
    g2._try_models(["model-a", "model-b"], lambda m: g2._post(m, {}))
    assert calls == [("model-b", "k1")]
    P._SPENT.clear()
