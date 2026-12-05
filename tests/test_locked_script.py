"""Trọng 05/12: kịch bản Trọng duyệt trong chat (setscript + approve) giữ nguyên từng chữ, bot không tự viết lại."""
import news_flash as NF


def test_locked_never_rewrites(monkeypatch):
    monkeypatch.setenv("CLAUDE_CODE_OAUTH_TOKEN", "x")
    monkeypatch.delenv("VALUE_FIX", raising=False)
    assert NF.may_rewrite({"locked": True}) is False
    assert NF.may_rewrite({}) is True


def test_value_fix_off(monkeypatch):
    monkeypatch.setenv("CLAUDE_CODE_OAUTH_TOKEN", "x")
    monkeypatch.setenv("VALUE_FIX", "0")
    assert NF.may_rewrite({}) is False
