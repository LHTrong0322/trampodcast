"""Trọng 02/12: ảnh AI thử lần lượt các nguồn free, nguồn hết lượt thì bỏ, lỗi hết thì trả None."""
import io

from PIL import Image

import ai_image as A


def _png():
    b = io.BytesIO()
    Image.new("RGB", (64, 36), "navy").save(b, "PNG")
    return b.getvalue()


def test_nguon_dau_het_luot_thi_sang_nguon_sau(monkeypatch):
    A.reset()
    calls = []

    def dead(p, ref=None):
        calls.append("cf")
        raise PermissionError("429")

    monkeypatch.setitem(A.PROVIDERS, "cloudflare", dead)
    monkeypatch.setitem(A.PROVIDERS, "codex", lambda p, ref=None: None)
    monkeypatch.setitem(A.PROVIDERS, "vercel", lambda p, ref=None: _png())
    raw, src = A.generate("x", cfg={})
    assert src == "vercel" and raw
    A.generate("y", cfg={})
    assert calls == ["cf"]   # đã hết lượt thì không gọi lại trong cùng lượt chạy


def test_khong_co_nguon_nao_thi_none(monkeypatch):
    A.reset()
    for k in ("cloudflare", "codex", "vercel"):
        monkeypatch.setitem(A.PROVIDERS, k, lambda p, ref=None: None)
    assert A.generate("x", cfg={}) is None


def test_gioi_han_so_anh(monkeypatch):
    A.reset()
    monkeypatch.setitem(A.PROVIDERS, "cloudflare", lambda p, ref=None: _png())
    cfg = {"insight": {"max_ai_images": 1}}
    assert A.generate("a", cfg=cfg) and A.generate("b", cfg=cfg) is None


def test_mascot_khong_dung_gemini(monkeypatch):
    A.reset()
    for k in ("cloudflare", "codex", "vercel"):
        monkeypatch.setitem(A.PROVIDERS, k, lambda p, ref=None: None)
    assert A.generate("x", ref=b"r", cfg={}, gemini_fn=lambda p: _png()) is None
