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


def test_locked_text_has_hook_and_own_ending():
    import json
    import story_bot as SB
    plan = json.load(open("scripts/flash-briefs/05120616-trong.json", encoding="utf-8"))
    t = SB.locked_text(plan)
    assert t.startswith("Chỉ 30 phút, 1,9 tỷ đô")
    assert "100y" in t and "đúng như trong dự báo" in t
    assert t.endswith("Comment cho mình biết với nhé.")
    assert "đăng ký kênh" not in t
