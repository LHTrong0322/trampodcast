"""Trọng 14/12: mạch tổng hợp từng phần (story_recap.py) và kế hoạch đọc trọn kịch bản (story_long.script_plan)."""
import story_recap as RC
import story_long as SL


def _plan():
    return {"title": "Tóm tắt X", "hook": "Câu móc.", "intro": "Chào mừng mọi người.",
            "sections": [
                {"heading": "Tuổi thơ", "narration": "Kể chuyện tuổi thơ.", "bullets": []},
                {"heading": "Nước đi số 1, giết con chip tồi", "narration": "a", "bullets": ["NƯỚC ĐI 1: GIẾT NHANH Ý TƯỞNG SAI"]},
                {"heading": "Nước đi số 2, cược dài", "narration": "b", "bullets": ["NƯỚC ĐI 2: CƯỢC DÀI VÀO THỨ MÌNH HIỂU"]},
            ],
            "outro_points": ["Giết nhanh ý tưởng sai", "Cược dài vào thứ mình hiểu"],
            "outro": "x"}


def _shot(set_, *things):
    return {"kind": "scene", "set": set_, "things": [{"id": t} for t in things]}


def _ch(h):
    return {"text": h + ".", "shots": [SL.chapter_board(0, 3, h)]}


def _story():
    L = [
        {"text": "Câu móc.", "shots": [_shot("street", "penguin/wave")]},
        _ch("Tuổi thơ"),
        {"text": "Kể chuyện tuổi thơ.", "shots": [_shot("school", "prop_brush")]},
        _ch("Nước đi số 1, giết con chip tồi"),
        {"text": "Con chip NV1 thất bại.", "shots": [_shot("studio", "prop_nv1_card"), _shot("lab", "prop_nv1_card", "logo/NVDA")]},
        {"text": "Bài học đầu tiên: cứng đầu với sản phẩm thất bại là sĩ diện.", "shots": [_shot("studio", "pudgy_v_x")]},
        _ch("Nước đi số 2, cược dài"),
        {"text": "CUDA ra đời.", "shots": [_shot("castle", "prop_cuda", "prop_nv1_card")]},
        {"text": "Bài học thứ 2: kiên nhẫn.", "shots": [_shot("studio", "pudgy_v_x")]},
        {"text": "Đó là 10 năm. Nvidia sống nhờ 2 nước đi.", "shots": [_shot("studio", "pudgy_v_x")]},
        {"text": "Giết thật nhanh ý tưởng sai. Và cược dài vào thứ mình hiểu.", "shots": [_shot("samurai_dojo", "pudgy_v_samurai")]},
        {"text": "Còn bạn thì sao?", "shots": [_shot("studio", "pudgy_v_x")]},
    ]
    marks = [(0, "Mở đầu"), (1, "Tuổi thơ"), (3, "Nước đi số 1, giết con chip tồi"), (6, "Nước đi số 2, cược dài"), (9, "Tóm lại")]
    return {"lines": L}, marks


def test_steps_from_bullets_and_outro_points():
    st = RC.steps(_plan())
    assert [(x["n"], x["lesson"]) for x in st] == [(1, "Giết nhanh ý tưởng sai"), (2, "Cược dài vào thứ mình hiểu")]


def test_chapter_board_gets_set_kicker_and_progress_strip():
    story, marks = _story()
    RC.apply(_plan(), story, marks)
    ch1 = story["lines"][1]["shots"][0]
    assert ch1["kicker"] == "Phần 1/3" and ch1["set"] == "school"
    ch2 = story["lines"][3]["shots"][0]
    assert ch2["set"] == "lab"   # phông trống studio không làm phông thẻ chương
    assert [i["state"] for i in ch2["items"]] == ["now", "locked"]
    assert ch2["items"][0]["icon"] == "prop_nv1_card"   # đạo cụ dùng nhiều nhất trong phần
    ch3 = story["lines"][6]["shots"][0]
    assert [i["state"] for i in ch3["items"]] == ["done", "now"]
    assert ch3["items"][1]["icon"] == "prop_cuda"   # không lấy lại ảnh đã làm ô 1


def test_lesson_line_flips_its_card_on_the_words_bai_hoc():
    story, marks = _story()
    RC.apply(_plan(), story, marks)
    b = story["lines"][5]["shots"][0]
    assert b["_fixed"] and b["_recap"] and b["kind"] == "board"
    assert [i["state"] for i in b["items"]] == ["new", "locked"]
    assert b["items"][0]["at"] == "Bài học" and b["items"][0]["text"] == "Giết nhanh ý tưởng sai"


def test_outro_reveals_each_lesson_on_its_words_and_teaser_before():
    story, marks = _story()
    RC.apply(_plan(), story, marks)
    teaser = story["lines"][9]["shots"]
    assert teaser[-1]["at"] == "Nvidia sống nhờ" and all(i["state"] == "locked" for i in teaser[-1]["items"])
    both = story["lines"][10]["shots"]
    assert len(both) == 1 and [i["state"] for i in both[0]["items"]] == ["new", "new"]
    assert "at" not in both[0]["items"][0] and both[0]["items"][1]["at"] == "Và cược dài"
    assert story["lines"][11]["shots"][0].get("_recap") is None   # câu không nhắc bài học giữ nguyên


def test_apply_twice_is_stable_and_text_is_valid_for_story_check():
    story, marks = _story()
    RC.apply(_plan(), story, marks)
    import json
    a = json.dumps(story, ensure_ascii=False, sort_keys=True)
    RC.apply(_plan(), story, marks)
    assert json.dumps(story, ensure_ascii=False, sort_keys=True) == a
    for ln in story["lines"]:   # mọi "at" là chữ nguyên văn trong câu đọc
        for sh in ln["shots"]:
            for at in [sh.get("at")] + [i.get("at") for i in sh.get("items") or []]:
                assert not at or at.lower() in ln["text"].lower()


def test_no_step_sections_only_adds_set_and_kicker():
    p = _plan()
    p["sections"] = [p["sections"][0]]
    story = {"lines": [_ch("Tuổi thơ"), {"text": "Kể.", "shots": [_shot("school", "prop_brush")]}]}
    RC.apply(p, story, [(0, "Tuổi thơ")])
    assert story["lines"][0]["shots"][0]["set"] == "school"
    assert story["lines"][1]["shots"][0]["kind"] == "scene"


def test_script_plan_note_and_off_switch(monkeypatch):
    seen = {}

    def ask(prompt):
        seen["p"] = prompt
        return {"through_line": "chú chim cánh cụt lớn dần", "characters": [{"who": "Jensen", "looks": "bản nhí chỉ ở tuổi thơ"}],
                "sections": [{"chapter": "Tuổi thơ", "arc": "mở trong nhà vệ sinh", "hero_set": "school"}],
                "motifs": ["lâu đài hào nước = lợi thế"], "callbacks": ["tóm lại nhắc lâu đài"]}
    monkeypatch.setattr(SL.SB, "kit_catalog", lambda ctx="": "(kho)")
    sp = SL.script_plan(_plan(), ask)
    assert "Nước đi số 2, cược dài" in seen["p"] and "Tuổi thơ" in seen["p"]   # đọc trọn mọi phần
    note = SL.plan_note(sp, "Tuổi thơ")
    assert "bản nhí" in note and "mở trong nhà vệ sinh" in note and "lâu đài" in note
    assert "mở trong nhà vệ sinh" not in SL.plan_note(sp, "Nước đi số 1, giết con chip tồi")
    monkeypatch.setenv("STORY_SCRIPT_PLAN", "0")
    assert SL.script_plan(_plan(), ask) == {}
    assert SL.plan_note({}) == ""


def test_script_plan_failure_falls_back(monkeypatch):
    def boom(prompt):
        raise RuntimeError("hết key")
    monkeypatch.setattr(SL.SB, "kit_catalog", lambda ctx="": "(kho)")
    assert SL.script_plan(_plan(), boom) == {}
