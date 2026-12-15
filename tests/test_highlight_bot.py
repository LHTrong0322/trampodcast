"""highlight_bot chọn theo CÂU kịch bản đã duyệt và nối vào render_shorts; nhap giữ khung đúng loại (10/12)."""
import json
import sys
import types

import highlight_bot as HB
import nhap

LONG_SENT = "Đây là một câu khá dài có khoảng mười lăm chữ để ước thời lượng cho dễ tính nhé bạn."   # khoảng 6 giây


def _plan(n_per_sec=12):
    return {"title": "Thử", "hook": "Vì sao người giàu không tiết kiệm?",
            "sections": [{"heading": f"Phần {i}", "narration": " ".join([LONG_SENT] * n_per_sec)} for i in range(3)]}


def _item(ranges, score=9):
    return {"headline": "Hook", "ranges": ranges,
            "scores": {"hook_3s": score, "de_hieu": score, "gia_tri": score, "giu_chan": score}}


def test_sentences_numbered_from_hook_then_sections():
    s = HB.sentences(_plan(2))
    assert s[0]["text"].startswith("Vì sao") and s[0]["id"] == 1
    assert len(s) == 1 + 3 * 2 and s[-1]["section"] == 2


def test_assemble_uses_exact_approved_sentences():
    sents = HB.sentences(_plan())
    sh = HB.assemble(sents, _item([[2, 7], [9, 10]]))
    assert sh and sh["ids"] == [2, 3, 4, 5, 6, 7, 9, 10]
    assert sh["text"] == " ".join([LONG_SENT] * 8)
    assert sh["section"] == 0


def test_assemble_rejects_bad_ranges_and_length():
    sents = HB.sentences(_plan())
    assert HB.assemble(sents, _item([[7, 2]])) is None          # ngược
    assert HB.assemble(sents, _item([[2, 5], [4, 9]])) is None  # chồng nhau
    assert HB.assemble(sents, _item([[2, 999]])) is None        # câu không có thật
    assert HB.assemble(sents, _item([[2, 3]])) is None          # quá ngắn (dưới 30 giây)
    assert HB.assemble(sents, _item([[1, 37]])) is None         # quá dài (trên 150 giây)


def test_filter_drops_low_score_and_overlap():
    sents = HB.sentences(_plan())
    kept = HB.filter_approved(sents, [_item([[2, 8]], 9), _item([[5, 11]], 9.5), _item([[14, 20]], 7.9),
                                      _item([[26, 32]], 8)])
    assert [k["ids"][0] for k in kept] == [5, 26]   # điểm cao nhất trước, bỏ chồng câu và bỏ dưới 8


def test_pick_and_apply_with_fake_ask():
    plan = _plan()
    plan["highlight"] = True
    calls = []

    def ask(prompt):
        calls.append(prompt)
        return {"shorts": [_item([[14, 20]])]}

    picked = HB.pick(plan, ask=ask)
    assert len(calls) == 1 and "14." in calls[0]
    HB.apply(plan, picked)
    assert plan["shorts"] == [1] and plan["short_titles"] == ["Hook"] and len(plan["short_scripts"]) == 1


def test_render_shorts_auto_then_reuses_draft(monkeypatch, tmp_path):
    import story_long as SL
    directed, rendered = [], []
    monkeypatch.setattr(SL.SB, "direct", lambda plan, n=0, ask=None, title=None: (
        directed.append((n, title, plan["short_scripts"][n][:20])) or {"kind": "story", "lines": []}))
    monkeypatch.setattr(SL.S, "render", lambda st, sp, **k: rendered.append(sp))
    rv = types.ModuleType("story_review")
    rv.review = lambda plan, st, size, d: st
    rv.summary = lambda st: "ok"
    monkeypatch.setitem(sys.modules, "story_review", rv)
    monkeypatch.setattr(HB, "pick", lambda plan, ask=None: [
        {"text": "A " * 100, "section": 2, "ids": [26], "duration": 40, "title": "Tiêu đề 1", "scores": {}},
        {"text": "B " * 100, "section": 0, "ids": [2], "duration": 40, "title": "Tiêu đề 2", "scores": {}}])
    plan = _plan()
    plan["highlight"] = True
    out = SL.render_shorts(plan, tmp_path, "thu")
    assert [o["title"] for o in out] == ["Tiêu đề 1", "Tiêu đề 2"] and [d[1] for d in directed] == ["Tiêu đề 1", "Tiêu đề 2"]
    saved = json.loads((tmp_path / "hinh-short1.json").read_text(encoding="utf-8"))
    assert saved["_short"] == {"section": 2, "title": "Tiêu đề 1"}

    # bản chính: có khung nháp thì KHÔNG chọn lại highlight, dựng đúng các Short đã nháp
    monkeypatch.setattr(HB, "pick", lambda plan, ask=None: (_ for _ in ()).throw(AssertionError("không được chọn lại")))
    presets = {str(k): json.loads((tmp_path / f"hinh-short{k}.json").read_text(encoding="utf-8")) for k in (1, 2)}
    plan2 = _plan()
    plan2["highlight"] = True
    out2 = SL.render_shorts(plan2, tmp_path / "chinh", "thu", presets=presets)
    assert [o["title"] for o in out2] == ["Tiêu đề 1", "Tiêu đề 2"] and [o["section"] for o in out2] == [2, 0]


def test_nhap_save_shorts_keeps_long_frames(monkeypatch, tmp_path):
    monkeypatch.setattr(nhap, "ROOT", tmp_path / "drafts")
    script = tmp_path / "x-approved.json"
    script.write_text(json.dumps({"title": "x", "sections": []}), encoding="utf-8")
    out = tmp_path / "out"
    out.mkdir()
    (out / "hinh-long.json").write_text('{"lines": [1]}', encoding="utf-8")
    nhap.save(script, out, "long")
    (out / "hinh-long.json").unlink()
    (out / "hinh-short1.json").write_text('{"lines": [2]}', encoding="utf-8")
    nhap.save(script, out, "shorts")
    d = nhap.folder(script)
    assert (d / "hinh-long.json").exists() and (d / "hinh-short1.json").exists()


def test_nhap_fingerprint_ignores_seo_fields(tmp_path):
    script = tmp_path / "y-approved.json"
    script.write_text(json.dumps({"title": "y", "sections": [{"narration": "a"}]}), encoding="utf-8")
    fp = nhap.fingerprint(script)
    script.write_text(json.dumps({"title": "y", "sections": [{"narration": "a"}], "seo_tags": ["t"], "highlight": True}),
                      encoding="utf-8")
    assert nhap.fingerprint(script) == fp
    script.write_text(json.dumps({"title": "y", "sections": [{"narration": "b"}]}), encoding="utf-8")
    assert nhap.fingerprint(script) != fp


def test_assemble_rejects_weak_fluff_opener():
    plan = {"title": "Thử", "hook": "Hôm nay chúng ta cùng tìm hiểu về tiết kiệm nhé bạn ơi.",
            "sections": [{"heading": "Phần 1", "narration": " ".join([LONG_SENT] * 10)}]}
    sents = HB.sentences(plan)
    assert HB.assemble(sents, _item([[1, 8]])) is None
    assert HB.assemble(sents, _item([[2, 8]])) is not None


def test_filter_prefers_higher_hook_and_value_on_tie():
    sents = HB.sentences(_plan())
    c1 = {"headline": "Thấp", "ranges": [[2, 8]],
          "scores": {"hook_3s": 8, "de_hieu": 9, "gia_tri": 8, "giu_chan": 9}}
    c2 = {"headline": "Cao", "ranges": [[2, 8]], "gia_tri_mang_lai": "Công thức 50/30/20",
          "scores": {"hook_3s": 9.5, "de_hieu": 8, "gia_tri": 9.5, "giu_chan": 9}}
    kept = HB.filter_approved(sents, [c1, c2])
    assert len(kept) == 1 and kept[0]["title"] == "Cao" and kept[0]["value"] == "Công thức 50/30/20"
