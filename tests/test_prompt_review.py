"""Trọng 19/12: bước tự soát và nâng cấp prompt trước khi gửi (prompt_review.py)."""
import prompt_review as PR


def test_flow_prompt_gets_upgraded():
    rv = PR.review_image("a penguin grandma selling rice \u2014 holding money", {"kind": "person", "body": "peach",
                                                                              "currency": "VND", "tool": "flow"})
    a = rv.after
    assert "\u2014" not in a
    assert "BODY FEATHER COLOR peach (not black, not navy)" in a and "Pudgy Penguin style" in a
    assert "Vietnamese dong" in a and "No text" in a
    assert "Plain pure white background" in a and "ONE clear main subject" in a
    assert rv.score_after > rv.score_before


def test_warnings_for_things_code_cannot_fix():
    rv = PR.review_image("a beautiful photorealistic penguin with a wad of cash in a bank", {})
    w = " ".join(rv.warnings)
    assert "màu thân" in w and "loại tiền" in w and "photorealistic" in w and "beautiful" in w


def test_reference_locked_prompt_untouched_style():
    p = ("Keep the character in the attached reference image EXACTLY the same: same face, blue bandana. "
         "New pose: waving. TRANSPARENT background. No text, no letters.")
    rv = PR.review_image(p, {"kind": "cameos"})
    assert rv.after == p and not rv.warnings


def test_set_and_negation():
    rv = PR.review_image("Flat 2D vector background set: a Saigon alley at dusk, NOT a realistic photo, warm lamps.", {"kind": "sets"})
    assert not any("realistic" in w for w in rv.warnings)
    assert "No characters" in rv.after


def test_vnd_story_with_dollars_warns():
    rv = PR.review_image("ONE stack of dollar bills, centered, white background. No text.", {"kind": "prop", "currency": "VND"})
    assert any("tiền đô" in w for w in rv.warnings)


def test_voice_review_only_fixes_punctuation():
    rv = PR.review_voice("Doanh thu tăng \u2013 nhờ buyback và unlock token.")
    assert rv.after == "Doanh thu tăng, nhờ buyback và unlock token." and not rv.warnings
    assert PR.review_voice("(đọc chậm) Bà Ba bán cơm.").warnings
    assert PR.review_voice("Director's notes. Read all").warnings
    assert any("nước ngoài" in w for w in PR.review_voice("Đây là free shipping cho cả nhà.").warnings)
    assert not PR.review_voice("Trump mua khách sạn ở New York.").warnings
    assert PR.review_voice("Phần một: Đứa trẻ nhà giàu.").warnings
    assert not PR.review_voice("Phần một: Đứa trẻ nhà giàu.", ctx={"keep_with_next": True}).warnings


def test_upgrade_can_be_disabled(monkeypatch):
    monkeypatch.setenv("PROMPT_REVIEW", "0")
    assert PR.upgrade_image("a penguin \u2014 x") == "a penguin \u2014 x"


def test_log_writes_before_after(tmp_path):
    rv = PR.review_image("a cup of coffee on a desk, flat 2D vector", {"kind": "prop"})
    f = PR.log([rv], "t", tmp_path / "x.jsonl")
    line = f.read_text(encoding="utf-8")
    assert '"before"' in line and '"after"' in line and '"score_after"' in line
