"""13/12: Trọng "có lỗi thì vẫn ra file", "fix từng cái một", "bot đạo diễn + bot chấm phải cùng ngồi lên kế hoạch"."""
import json
from pathlib import Path

import story_review as RV


def _story(n=6):
    lines = []
    for i in range(n):
        shots = [{"kind": "scene", "set": "office", "things": [{"id": "penguin/ceo"}]}]
        if i == 3:   # thẻ chương: câu 1-3 là đoạn mở đầu
            shots = [{"kind": "board", "_fixed": True, "items": []}] + shots
        lines.append({"text": f"cau {i + 1}", "shots": shots})
    return {"title": "t", "lines": lines}


def _fake_score(scores):
    """scores: {line: [điểm lần chấm 0, lần 1, ...]} (hết danh sách thì lấy số cuối)."""
    calls = {}

    def score(story, size, work, only=None):
        items = []
        for li in range(len(story["lines"])):
            if only is not None and li not in only:
                continue
            k = calls.get(li, 0)
            calls[li] = k + 1
            seq = scores.get(li, [10])
            items.append({"k": li + 1, "line": li, "shot": 0, "score": float(seq[min(k, len(seq) - 1)]),
                          "issue": "", "fix": ""})
        return items, []
    return score


def _setup(monkeypatch, scores, aud_seq):
    monkeypatch.setattr(RV, "score", _fake_score(scores))
    monkeypatch.setattr(RV, "_redo", lambda plan, story, bad, items, need, wide: {li: dict(story["lines"][li]) for li in bad})
    monkeypatch.setattr(RV, "audience_pass", lambda plan, story: {})
    seq = list(aud_seq)
    monkeypatch.setattr(RV, "audience_review", lambda plan, story: seq.pop(0) if len(seq) > 1 else seq[0])
    monkeypatch.setattr(RV.S, "check", lambda *a, **k: ([], []))
    monkeypatch.setattr(RV.S, "load_kit", lambda: {})
    monkeypatch.setattr(RV.D, "load_cast", lambda: {})
    import bai_hoc
    monkeypatch.setattr(bai_hoc, "record", lambda *a, **k: False)


def test_sua_tung_cau_sau_het_vong_chung(monkeypatch, tmp_path):
    # câu 5 (không thuộc mở đầu) chỉ lên chuẩn ở lần chấm thứ 4: 1 vòng chung không đủ, phải sửa tiếp từng câu
    _setup(monkeypatch, {4: [5, 6, 7, 9]}, [{"hook_3s": 9, "giu_15s": 9}])
    plan = {"review_budget": {"rounds": 1, "open_rounds": 0}}
    st = RV.review(plan, _story(), (1920, 1080), tmp_path)
    assert st["review"]["low_lines"] == 0
    assert RV.gate(st)[0]


def test_cau_khong_cuu_duoc_van_ra_danh_sach(monkeypatch, tmp_path):
    _setup(monkeypatch, {4: [5]}, [{"hook_3s": 9, "giu_15s": 9}])
    st = RV.review({"review_budget": {"rounds": 1, "open_rounds": 0}}, _story(), (1920, 1080), tmp_path)
    assert st["review"]["low_list"] == [5]
    assert "câu 5" in RV.summary(st)


def test_khan_gia_che_hook_thi_sua_cau_mo_man(monkeypatch, tmp_path):
    redone = []
    _setup(monkeypatch, {}, [{"hook_3s": 6, "giu_15s": 9, "luot_qua": []}, {"hook_3s": 9, "giu_15s": 9}])

    def redo(plan, story, bad, items, need, wide):
        redone.append(list(bad))
        return {li: dict(story["lines"][li]) for li in bad}
    monkeypatch.setattr(RV, "_redo", redo)
    st = RV.review({"review_budget": {"rounds": 1, "open_rounds": 0}}, _story(), (1920, 1080), tmp_path)
    assert [0] in redone          # câu 1 được sửa theo lời khán giả
    assert RV.gate(st)[0]         # khán giả xem lại thấy hook đạt


def test_cong_khong_chan_xuat_video():
    src = Path("story_long.py").read_text(encoding="utf-8")
    assert "CỔNG CHẤT LƯỢNG CHẶN XUẤT VIDEO" not in src
    assert "VẪN XUẤT VIDEO" in src


def test_bot_cham_phai_ghi_ly_do_khung_mo_dau_8_diem():
    assert "Khung [MỞ ĐẦU] được 8 thì phải nói rõ còn thiếu gì" in RV.PROMPT


def test_hop_dao_dien_va_bot_cham(monkeypatch):
    import story_bot as SB
    asks = []
    answers = [
        {"plans": [{"n": 1, "set": "office", "action": "dung yen"}], "need": []},
        {"review": [{"n": 1, "ok": False, "note": "can nhan vat hanh dong"}]},
        {"plans": [{"n": 1, "set": "set_dennys_booth", "action": "3 ky su ngoi ban"}],
         "need": [{"id": "set_dennys_booth", "kind": "set", "vi": "quan", "en": "diner booth"}]},
        {"review": [{"n": 1, "ok": True, "note": ""}]},
    ]

    def ask(prompt):
        asks.append(prompt)
        return answers.pop(0)
    drawn = []
    monkeypatch.setattr(SB, "_ask", ask)
    monkeypatch.setattr(SB, "ask_director", ask)
    monkeypatch.setattr(SB, "draw_wanted", lambda need, wide=False: drawn.extend(n["id"] for n in need) or drawn)
    monkeypatch.setattr(RV.S, "load_kit", lambda: {"sets": {"office": {}}})
    out = RV.council({}, ['Câu 1 đọc: "abc"', "Câu 1 bị chấm 5/10"], True)
    assert "can nhan vat hanh dong" in asks[2]      # đạo diễn nhận góp ý của bot chấm
    assert "CHỐT VỚI BOT CHẤM" in out and "set_dennys_booth" in out
    assert drawn == ["set_dennys_booth"]            # phông mới trong kế hoạch được vẽ trước khi dựng


def test_noi_tiep_bo_qua_cau_the_chuong_may_viet():
    """Lượt 5 và 6 không nối tiếp được vì câu thẻ chương "Phần 1: ..." không có trong lời kịch bản."""
    import story_long as SL
    plan = {"hook": "Nvidia đứng sau phần lớn chip AI.", "intro": "Mọi chuyện bắt đầu ở quán Denny's.",
            "sections": [{"heading": "Ba kỹ sư", "narration": "Năm 1993 ba kỹ sư mở công ty."}], "outro": "Tóm lại là vậy."}
    chap = [b["chapter"] for b in SL.blocks(plan) if b["section"] is not None][0]
    story = {"lines": [{"text": "Nvidia đứng sau phần lớn chip AI.", "shots": [{"kind": "scene"}]},
                       {"text": f"{chap}.", "shots": [SL.chapter_board(0, 1, chap)]},
                       {"text": "Năm 1993 ba kỹ sư mở công ty.", "shots": [{"kind": "scene"}]}]}
    assert SL.usable_resume(plan, story)


def test_dao_dien_khong_dung_claude(monkeypatch):
    """Trọng 13/12: không dùng Claude làm bot đạo diễn (tốn credit). Hết Gemini thì sang GPT, không gọi Claude."""
    import news_flash as NF
    import script_review as SR
    import story_bot as SB
    called = []
    monkeypatch.setenv("CLAUDE_CODE_OAUTH_TOKEN", "x")
    monkeypatch.setenv("AI_GEMINI_FIRST", "1")
    for k in ["INSIGHT_GEMINI_API_KEY", "GEMINI_API_KEY", "GEMINI_API_KEYS"] + [f"GEMINI_API_KEY{i}" for i in range(2, 10)]:
        monkeypatch.delenv(k, raising=False)
    monkeypatch.setattr(SR, "run_claude", lambda *a, **k: called.append("claude") or {"lines": []})
    import ai_image as AI
    monkeypatch.setattr(AI, "codex_text", lambda p: called.append("gpt") or '{"lines": [1]}')
    assert SB.ask_director("x") == {"lines": [1]}
    assert called == ["gpt"]
    assert SB.direct.__defaults__ is not None


def test_mon_thieu_ghi_danh_sach_ve_flow_khong_ve_codex(monkeypatch, tmp_path):
    import story_bot as SB
    import draw_kit as DK
    monkeypatch.chdir(tmp_path)
    (tmp_path / "out").mkdir()
    monkeypatch.delenv("STORY_DRAW_ENGINE", raising=False)
    monkeypatch.setattr(SB.S, "load_kit", lambda: {"props": {"co_san": {}}, "sets": {}})
    monkeypatch.setattr(DK, "draw_new", lambda *a, **k: (_ for _ in ()).throw(AssertionError("không được vẽ Codex")))
    got = SB.draw_wanted([{"id": "set dennys booth", "kind": "set", "vi": "quán", "en": "diner"},
                          {"id": "co_san", "kind": "prop"}])
    assert got == []
    want = json.loads((tmp_path / "out" / SB.FLOW_WANT).read_text(encoding="utf-8"))
    assert [w["id"] for w in want] == ["set_dennys_booth"]
