"""Cửa khung (10/12): NVIDIA nháp 121/129 câu dưới 8 điểm vẫn báo như thường. Giờ phải báo CHƯA ĐẠT."""
import story_review as RV


def _st(low, n=100, err=None):
    h = [{"round": 0, "avg": 5.2, "low": []}]
    if err:
        h.append({"round": 1, "error": err})
    return {"review": {"pass": 8, "lines": n, "low_lines": low, "min": 3, "history": h}}


def test_gate_fails_when_many_low_and_says_why():
    ok, why = RV.gate(_st(94, 100, "không có mô hình chấm ảnh: hết lượt"))
    assert not ok and "94/100" in why and "hết lượt" in why
    s = RV.summary(_st(94, 100, "không có mô hình chấm ảnh: hết lượt"))
    assert s.startswith("⛔") and "sửa 0 vòng (dừng vì lỗi" in s


def test_gate_passes_when_few_low():
    ok, _ = RV.gate(_st(10, 100))
    assert ok and not RV.summary(_st(10, 100)).startswith("⛔")


def test_gate_fails_when_not_reviewed():
    assert not RV.gate({"review": {"error": "x"}})[0]
    assert RV.summary({}).startswith("⛔")


# Trọng 10/12 chiều: NVIDIA "quá tệ", mở đầu thiếu hấp dẫn, cảnh chưa liên quan: siết bot chấm + bot khán giả
def _story_with_chapter():
    sh = {"kind": "scene", "set": "x", "things": [{"id": "a"}]}
    ch = {"kind": "board", "_fixed": True, "items": []}
    return {"lines": [{"text": "a", "shots": [sh]}, {"text": "b", "shots": [sh]}, {"text": "Phần 1.", "shots": [ch]},
                      {"text": "c", "shots": [sh]}]}


def test_open_lines_long_and_short():
    assert RV.open_lines(_story_with_chapter()) == {0, 1}
    st = {"lines": [{"text": str(i), "shots": []} for i in range(6)]}
    assert RV.open_lines(st) == {0, 1, 2}
    assert RV.need_of(_story_with_chapter(), 0) == RV.PASS_OPEN and RV.need_of(_story_with_chapter(), 3) == RV.PASS


def test_gate_fails_on_weak_opening():
    st = _st(1, 100)
    st["review"]["open_low"] = [1]
    ok, why = RV.gate(st)
    assert not ok and "MỞ ĐẦU" in why


def test_gate_fails_when_audience_hook_weak():
    st = _st(1, 100)
    st["audience_review"] = {"hook_3s": 6, "giu_15s": 9}
    ok, why = RV.gate(st)
    assert not ok and "hook 3 giây 6/10" in why


def test_gate_stricter_10_percent():
    assert not RV.gate(_st(11, 100))[0]


def test_audience_flags_push_lines_into_redo():
    st = _story_with_chapter()
    items = [{"k": 1, "line": 0, "shot": 0, "score": 9.0, "issue": "", "fix": ""},
             {"k": 4, "line": 3, "shot": 0, "score": 9.0, "issue": "", "fix": ""}]
    hit = RV._apply_audience(st, items, {"luot_qua": [{"n": 1, "why": "logo đứng một mình", "fix": "Jensen + chip"},
                                                       {"n": 4, "why": "lạc đề", "fix": "logo/NVDA"}]})
    assert hit == [1, 4] and items[0]["score"] == 6.0 and items[1]["score"] == 5.0
    assert "lướt qua" in items[0]["issue"] and "Jensen" in items[0]["fix"]


# 10/12 tối: Buffett ⛔ "GPT: Reading additional input from stdin..." che mất lỗi thật (Codex hết lượt), lỗi Gemini bị cắt mất
def test_cli_err_takes_real_error_not_codex_banner():
    banner = ("Reading additional input from stdin...\nOpenAI Codex v0.175.0\n--------\nworkdir: /tmp/x\nmodel: gpt-6.2-sol\n"
              "--------\nuser\nchấm\nERROR: You’ve hit your usage limit. Try again at Dec 12th, 2026 1:03 PM.\n")
    e = RV._cli_err("", banner)
    assert e.startswith("ERROR: You’ve hit your usage limit") and "workdir" not in e


def test_gemini_look_tries_next_model_and_reports_code(monkeypatch, tmp_path):
    import io, json as _j, urllib.error, urllib.request
    img = tmp_path / "a.jpg"
    img.write_bytes(b"x")
    monkeypatch.setenv("GEMINI_API_KEY", "k1")
    monkeypatch.setenv("STORY_VISION_MODELS", "m-moi,m-cu")
    seen = []

    class R:
        def __init__(self, b): self.b = b
        def read(self): return self.b
        def __enter__(self): return self
        def __exit__(self, *a): return False

    def fake(req, timeout=0):
        seen.append(req.full_url.split("/models/")[1].split(":")[0])
        if "m-moi" in req.full_url:
            raise urllib.error.HTTPError(req.full_url, 404, "nf", {}, io.BytesIO(b'{"error":{"message":"model not found"}}'))
        txt = _j.dumps({"frames": [{"k": 1, "score": 9}], "need": []})
        return R(_j.dumps({"candidates": [{"content": {"parts": [{"text": txt}]}}]}).encode())
    monkeypatch.setattr(urllib.request, "urlopen", fake)
    got = RV._gemini_look("p", [img])
    assert got["frames"][0]["k"] == 1 and seen == ["m-moi", "m-cu"]

    def all404(req, timeout=0):
        raise urllib.error.HTTPError(req.full_url, 404, "nf", {}, io.BytesIO(b'{"error":{"message":"model not found"}}'))
    monkeypatch.setattr(urllib.request, "urlopen", all404)
    try:
        RV._gemini_look("p", [img])
        assert False
    except RuntimeError as ex:
        assert "404: model not found" in str(ex)


def test_pick_redo_opening_first_then_worst_capped():
    st = _story_with_chapter()   # câu 0, 1 là mở đầu (cần 9), câu 3 là thân bài (cần 8)
    best = {0: 8.5, 1: 9.5, 3: 2.0}
    assert RV.pick_redo(st, best, cap=1) == [0]          # mở đầu dưới 9 được ưu tiên dù câu 3 thấp hơn
    assert RV.pick_redo(st, best, cap=5) == [0, 3]
    assert RV.pick_redo(st, {0: 9, 1: 9, 3: 8}, cap=5) == []


def test_pick_redo_only_open():
    import story_review as RV
    story = {"lines": [
        {"text": "a", "shots": []},
        {"text": "b", "shots": [{"_fixed": True, "kind": "board"}]},
        {"text": "c", "shots": []}]}
    best = {0: 5.0, 2: 5.0}
    assert RV.pick_redo(story, best, only_open=True) == [0]
    assert RV.pick_redo(story, best) == [0, 2]
