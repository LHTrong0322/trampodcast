"""Trọng 13/12: NVIDIA bản chính bị cổng chặn vì máy thay món thiếu bằng phông studio trống, chèn bảng trắng chỉ có số
vào đoạn mở đầu, thiếu logo NVDA, câu nhắc Jensen mà hình là mascot. Các test này chặn lỗi quay lại."""
import json
import os

import story as S
import story_bot as SB
import story_review as RV


def test_phong_thieu_khong_ve_studio(monkeypatch):
    monkeypatch.setenv("KIT_ART_STYLE", "vector")
    kit = S.load_kit()
    got = [SB._fallback_set(kit, n) for n in ("set_dennys_diner", "office_v", "zzz_khong_co", "zzz_khong_co_2")]
    assert "studio" not in got
    assert got[0] == "set_dennys_diner" or "diner" in got[0] or "dennys" in got[0]
    assert got[2] != got[3]   # xoay vòng, không dồn về 1 phông


def test_phong_thay_the_khong_lay_canh_sap(monkeypatch):
    monkeypatch.setenv("KIT_ART_STYLE", "vector")
    kit = S.load_kit()
    for n in ("set_exchange_red", "set_exchange_modern", "zzz"):
        assert not SB._toks(SB._fallback_set(kit, n)) & SB._FB_GLOOM


def test_mo_dau_so_thieu_thanh_nhan_khong_phai_bang_trang():
    st = {"lines": [{"text": "Đây là 33 năm của Nvidia trong 10 phút.",
                     "shots": [{"kind": "scene", "set": "set_dennys_diner", "things": [{"id": "pudgy_v_jensen_jacket"}]}]}]}
    SB.ensure_numbers(st, as_label=True)
    shots = st["lines"][0]["shots"]
    assert len(shots) == 1 and shots[0]["kind"] == "scene"
    assert "33" in " ".join(lb["text"] for lb in shots[0]["labels"])
    st2 = {"lines": [{"text": "Đây là 33 năm của Nvidia trong 10 phút.",
                      "shots": [{"kind": "scene", "set": "set_dennys_diner", "things": [{"id": "pudgy_v_jensen_jacket"}]}]}]}
    SB.ensure_numbers(st2)   # ngoài đoạn mở đầu vẫn chèn bảng số như cũ
    assert any(sh["kind"] == "board" for sh in st2["lines"][0]["shots"])


def test_cau_nhac_nvidia_co_logo():
    st = {"lines": [{"text": "Nvidia là công ty đứng sau phần lớn chip AI.",
                     "shots": [{"kind": "scene", "set": "set_dennys_diner", "things": [{"id": "pudgy_v_jensen_jacket"}]}]}]}
    assert SB.ensure_logos(st) == 1
    assert any(t["id"] == "logo/NVDA" for t in st["lines"][0]["shots"][0]["things"])
    assert SB.ensure_logos(st) == 0   # đã có thì không gắn thêm


def test_cau_nhac_jensen_thay_mascot():
    st = {"lines": [{"text": "Tên ông là Jensen Huang.",
                     "shots": [{"kind": "scene", "set": "set_dennys_diner", "things": [{"id": "penguin/wave", "x": 0.5}]}]}]}
    assert SB.ensure_people(st) == 1
    sc = st["lines"][0]["shots"][0]
    assert sc["things"][0]["id"].startswith("pudgy_v_jensen")
    assert any("Jensen Huang" in lb["text"] for lb in sc["labels"])
    st2 = {"lines": [{"text": "Tên ông là Jensen Huang.",
                      "shots": [{"kind": "scene", "things": [{"id": "pudgy_v_nv_ceo_stage"}]}]}]}
    assert SB.ensure_people(st2) == 0   # đã có Jensen (dáng khác) thì giữ nguyên


def test_cu_intro_che_khong_cham():
    assert RV._fixed({"kind": "scene", "_intro": True})
    assert not RV._fixed({"kind": "scene"})


def test_open_numbers_one_label_below_existing():
    """Lượt 3: nhãn số đè lên nhãn có sẵn thành chữ lộn xộn. Gộp thành 1 nhãn, đặt dưới nhãn cũ."""
    st = {"lines": [{"text": "Đây là 33 năm của Nvidia trong 10 phút.", "shots": [
        {"kind": "scene", "set": "set_x", "things": [{"id": "p1", "x": 0.5, "y": 0.6}],
         "labels": [{"text": "LỊCH SỬ NVIDIA", "x": 0.5, "y": 0.2}]}]}]}
    SB.ensure_numbers(st, as_label=True)
    labs = st["lines"][0]["shots"][0]["labels"]
    assert len(labs) == 2
    assert labs[1]["text"] == "33 NĂM · 10 PHÚT"
    assert labs[1]["y"] > labs[0]["y"] + 0.1
    assert "–" not in labs[1]["text"] and "—" not in labs[1]["text"]


def test_mark_intro_splits_greeting_line():
    """Lượt 3: câu 6 chỉ có 1 cú cho cả câu, phần chào kênh bị chấm. Tách 1 cú ở "Chào mừng" bị intro phủ."""
    st = {"lines": [{"text": "Tên ông là Jensen Huang. Chào mừng mọi người đã quay trở lại với Smart Penguin Insights.",
                     "shots": [{"kind": "scene", "set": "set_a", "things": [{"id": "p", "at": "Jensen"}]}]}]}
    assert SB.mark_intro(st) == 1
    shots = st["lines"][0]["shots"]
    assert len(shots) == 2 and not shots[0].get("_intro")
    assert shots[1]["_intro"] and shots[1]["at"] == "Chào mừng" and "at" not in shots[1]["things"][0]
    assert RV._fixed(shots[1]) and not RV._fixed(shots[0])
    assert SB.mark_intro(st) == 0   # chạy lại không tách thêm


def test_mark_intro_marks_shots_after_greeting():
    st = {"lines": [{"text": "Tên ông là Jensen Huang. Chào mừng mọi người đã quay trở lại.",
                     "shots": [{"kind": "scene", "set": "a"}, {"kind": "scene", "set": "b", "at": "mọi người"}]}]}
    SB.mark_intro(st)
    assert [bool(s.get("_intro")) for s in st["lines"][0]["shots"]] == [False, True]


def test_hints_keep_hook_visual_plan():
    """Vòng sửa mở đầu phải thấy kế hoạch HÌNH của cú móc đã duyệt."""
    plan = {"hook_beats": [{"at": "chip AI", "type": "statement", "text": "HÌNH: Jensen trên sân khấu, logo NVDA"}]}
    assert "Jensen trên sân khấu" in SB.hints_of(plan)


def test_resume_only_when_lines_match_script():
    """Lượt 5: dựng nối tiếp khung lượt trước, nhưng kịch bản đã sửa lời thì phải đạo diễn lại."""
    import story_long as SL
    plan = {"hook": "Nvidia đứng sau phần lớn chip AI.", "intro": "Mọi chuyện bắt đầu ở quán Denny's.",
            "sections": [{"heading": "Phần 1", "narration": "Năm 1993 ba kỹ sư mở công ty."}], "outro": "Tóm lại là vậy."}
    ok = {"lines": [{"text": "Nvidia đứng sau phần lớn chip AI.", "shots": [{"kind": "scene"}]},
                    {"text": "Năm 1993 ba kỹ sư mở công ty.", "shots": [{"kind": "scene"}]}]}
    assert SL.usable_resume(plan, ok)
    bad = {"lines": ok["lines"] + [{"text": "Một câu đã bị sửa khác hẳn kịch bản đang dùng.", "shots": [{"kind": "scene"}]}]}
    assert not SL.usable_resume(plan, bad)
    assert not SL.usable_resume(plan, None)


def test_audience_judges_visuals_not_script():
    """Lượt 4: khán giả chấm hook 5/10 vì lời đọc (đã duyệt, không sửa được), cổng chặn mãi. Chỉ chấm hình."""
    assert "LỜI ĐỌC ĐÃ ĐƯỢC CHỦ KÊNH DUYỆT" in RV.AUD_PROMPT and "KHÔNG trừ điểm vì nội dung" in RV.AUD_PROMPT
    RV.AUD_PROMPT.format(title="x", rows="y")   # vẫn format được


def test_logos_on_split_board_and_chapter_card_lines():
    """Lượt 4: còn 9 khung "nhắc NVDA mà không có logo" vì câu có thẻ chương, cảnh chia đôi hoặc bảng đủ icon."""
    st = {"lines": [
        {"text": "Nvidia ra mắt card đầu tiên.", "shots": [{"kind": "board", "_fixed": True, "items": [{"text": "Phần 1"}]},
                                                        {"kind": "scene", "set": "a", "things": []}]},
        {"text": "Nvidia so với 3dfx.", "shots": [{"kind": "split", "top": {"set": "a", "things": []}, "bottom": {"set": "b"}}]},
        {"text": "Nvidia tăng giá.", "shots": [{"kind": "board", "items": [{"icon": "penguin/point", "big": "1"}]}]},
    ]}
    SB.ensure_logos(st)
    for ln in st["lines"]:
        assert "logo/NVDA" in json.dumps(ln["shots"]), ln["text"]
    assert "logo/NVDA" not in json.dumps(st["lines"][0]["shots"][0])   # thẻ chương giữ nguyên


def test_group_mentioned_gets_whole_group():
    """Lượt 4: "Một trong 3 người, hồi tuổi teen, từng đứng rửa bát" chỉ có Jensen, bị chấm 6. Máy thêm 2 người còn lại."""
    st = {"lines": [{"text": "Một trong 3 người, hồi tuổi teen, từng đứng rửa bát cho chính chuỗi quán ấy.",
                     "shots": [{"kind": "scene", "set": "set_dennys_kitchen", "things": [{"id": "young_jensen_dishwasher", "x": 0.35}]}]}]}
    assert SB.ensure_groups(st, "Tóm tắt Nvidia trong 10 phút") == 1
    sc = st["lines"][0]["shots"][0]
    assert "founders_chris_curtis" in [t["id"] for t in sc["things"]]
    assert any("Chris Malachowsky" in lb["text"] for lb in sc["labels"])
    assert SB.ensure_groups(st, "Tóm tắt Nvidia") == 0   # đã đủ nhóm thì thôi
    other = {"lines": [{"text": "Có 3 người cùng góp vốn.", "shots": [{"kind": "scene", "set": "a", "things": []}]}]}
    assert SB.ensure_groups(other, "Warren Buffett") == 0   # video chủ đề khác không đụng
