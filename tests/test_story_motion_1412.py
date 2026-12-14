"""14/12 (NVIDIA lượt 8): Trọng chê nhân vật "như tờ giấy lắc lư như sóng đánh", bot khán giả chê mà không sửa trong lượt.
Test chặn lỗi quay lại: chế độ 3D không xoay/lật/co giãn ảnh phẳng; nhãn tên Jensen ở mở đầu; logo không bị máy quay cắt;
"$3,000B" thành "$3T"; mọi câu khán giả chê đều vào danh sách sửa."""
import re
from pathlib import Path

import story as S
import story_bot as SB
import story_review as RV

TSX = (Path(__file__).resolve().parent.parent / "remotion" / "src" / "Story.tsx").read_text(encoding="utf-8")


def _body(start: str, end: str) -> str:
    a = TSX.index(start)
    return TSX[a:TSX.index(end, a + len(start))]


def test_thing3d_no_paper_wobble():
    body = _body("const Thing3D: React.FC", "const ThingView: React.FC")
    for bad in ("rotateY", "rotateX", "scaleY(", "Extrude", "sway", "perspective("):
        assert bad not in body, bad


def test_3d_layers_and_cuts_do_not_rotate():
    assert "const Extrude" not in TSX
    fade = _body("if (MOTION3D && active)", "return (")
    fade += _body("if (MOTION3D && active)", "</AbsoluteFill>\n    );")
    assert "rotateY" not in fade and "rotateX" not in fade
    # nhánh 3D của lớp phông và lớp tiền cảnh: chỉ trượt + phóng
    for m in re.finditer(r"MOTION3D[^\n]*\n\s*\? `([^`]*)`", TSX):
        assert "rotate" not in m.group(1), m.group(1)
    assert "yaw: MOTION3D ? yaw" not in TSX
    board3d = _body("<AbsoluteFill style={{background: PAPER, ...(MOTION3D ?", "}}>")
    assert "rotate" not in board3d


def test_big_billions_become_trillions():
    assert S.money("$3,000B") == "$3T"
    assert S.money("vốn hoá $1,500B!") == "vốn hoá $1.5T!"
    assert S.money("$500B") == "$500B"
    assert S.money("$3.1T") == "$3.1T"


def _story():
    jensen = {"id": "pudgy_v_jensen_stage", "x": 0.4, "y": 0.92, "h": 0.55}
    return {"lines": [
        {"text": "Nvidia vốn hoá 3 nghìn tỷ đô.", "shots": [{"kind": "scene", "set": "stage", "things": [dict(jensen),
            {"id": "logo/NVDA", "x": 0.88, "y": 0.2, "h": 0.14}]}]},
        {"text": "Chương 1", "shots": [{"kind": "board", "_fixed": True, "items": []}]},
        {"text": "Ông ấy lại lên sân khấu.", "shots": [{"kind": "scene", "set": "stage", "things": [dict(jensen)]}]},
    ]}


def test_label_people_in_opening_only_first_time():
    st = _story()
    assert SB.label_people(st) == 1
    labs = st["lines"][0]["shots"][0]["labels"]
    assert labs[0]["text"] == "Jensen Huang"
    assert labs[0]["y"] < 0.92 - 0.55 + 0.05   # ngay trên đầu
    assert not st["lines"][2]["shots"][0].get("labels")   # lần sau, đứng một mình: không nhãn (luật cũ của Trọng)
    assert SB.label_people(st) == 0   # chạy lại không gắn trùng


def test_logo_kept_inside_zoomed_frame():
    st = _story()
    assert SB.keep_in_frame(st, wide=True) >= 1
    logo = st["lines"][0]["shots"][0]["things"][1]
    fx, fy, z = 0.5, 0.6, SB.ZOOM_MAX
    w = logo["h"] * SB._logo_aspect("logo/NVDA") / (1920 / 1080)
    top = fy + (logo["y"] - logo["h"] - fy) * z
    right = fx + (logo["x"] + w / 2 - fx) * z
    assert top >= SB.SAFE_EDGE - 2e-3 and right <= 1 - SB.SAFE_EDGE + 2e-3


def test_audience_fixes_every_line_opening_first():
    st = {"lines": [{"text": f"câu {i}", "shots": [{"kind": "board", "items": [{"big": "1"}]} if i in (5, 6, 7) else
                                                    {"kind": "scene", "things": [{"id": "x"}]}]} for i in range(10)]}
    best = {i: 8.5 for i in range(10)}
    ar = {"hook_3s": 4, "giu_15s": 6, "luot_qua": [
        {"n": 8, "why": "dùng bảng trắng khô như đi học", "fix": "cảnh Jensen"},
        {"n": 2, "why": "lạc đề", "fix": "thay ảnh"}, {"n": 99, "why": "x", "fix": "y"}]}
    lq = RV.aud_fixes(st, ar, best, ["hook_3s", "giu_15s"])
    ns = [f["n"] for f in lq]
    assert ns[:2] == [1, 2]            # câu mở màn (hook yếu) và câu mở đầu bị chê đi trước
    assert 8 in ns and 99 not in ns    # câu ngoài đoạn mở đầu cũng được sửa (lượt 8 bị bỏ qua)
    assert RV.BOARD_FIX in next(f for f in lq if f["n"] == 8)["fix"]


def test_board_lines():
    st = {"lines": [{"text": "a", "shots": [{"kind": "board"}]}, {"text": "b", "shots": [{"kind": "scene"}, {"kind": "board"}]},
                    {"text": "c", "shots": [{"kind": "board", "_fixed": True}]}]}
    assert RV.board_lines(st) == [0]


def test_audience_review_passes_skips_to_fix_loop(monkeypatch):
    """Lượt 9: audience_review in câu bị chê ra log nhưng không trả về, vòng sửa chỉ thấy câu 1."""
    monkeypatch.setattr(RV, "audience_pass", lambda plan, story: {
        "hook_3s": 6, "giu_15s": 7, "lien_quan": 6, "nhip": 6, "nhan_xet": "x",
        "luot_qua": [{"n": 8, "why": "jensen_kid lạc tuổi", "fix": "Jensen trưởng thành"}, {"n": 3, "why": "a", "fix": "b"}]})
    st = {"lines": [{"text": f"câu {i}", "shots": [{"kind": "scene", "things": [{"id": "x"}]}]} for i in range(10)]}
    ar = RV.audience_review({}, st)
    assert [f["n"] for f in ar["luot_qua"]] == [8, 3]
    lq = RV.aud_fixes(st, ar, {i: 8.5 for i in range(10)}, ["hook_3s"])
    assert {f["n"] for f in lq} >= {1, 3, 8}
