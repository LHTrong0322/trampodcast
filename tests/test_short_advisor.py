"""Bot cố vấn quản trị Short (Trọng duyệt 25/12): cửa 5 câu hỏi, câu chốt lên đầu, khung dọc theo rig-spec, phụ đề mới."""
import json
import shutil
import subprocess

import pytest

import short_advisor as SA
import short_cut as SC


def _A(texts, step=5.0):
    return [{"i": i, "start": i * step, "end": i * step + step - 0.3, "text": t} for i, t in enumerate(texts)]


A = _A(["Tỷ phú 150 tỷ đô, bữa sáng chưa từng quá 3,17 đô.",
        "Nhưng cụ không hề chỉ ngồi yên.",
        "Năm 2020 cụ bán sạch cổ phiếu hàng không.",
        "Đúng lúc đó, một luật sư gốc Omaha bước vào.",
        "Vì sao Buffett chịu mua đắt gấp 3 lần?",
        "Câu trả lời nằm ở một thứ gọi là float.",
        "Ngồi yên trên con tàu tốt là lãi kép, trên con tàu thủng là tự sát."])


def _sh(lines, **kw):
    return {"slug": "x", "title": "A\\NB", "lines": lines, "hook_type": "so_nguoc_doi", "payoff": "chốt", **kw}


def test_cua_chan_cau_mo_can_ngu_canh():
    rep = SA.check_plan({"v": 2, "shorts": [_sh([[3, 6]])]}, A)
    assert any(lvl == "LỖI" and "ngữ cảnh" in m for _k, lvl, m in rep)
    rep = SA.check_plan({"v": 2, "shorts": [_sh([[1, 2]])]}, A)   # "Nhưng..."
    assert any(lvl == "LỖI" and "ngữ cảnh" in m for _k, lvl, m in rep)


def test_cua_cho_qua_cau_mo_tot():
    rep = SA.check_plan({"v": 2, "shorts": [_sh([[0, 2]]), _sh([[4, 6]], hook_type="cau_hoi")]}, A)
    assert not [r for r in rep if r[1] == "LỖI"], rep


def test_cua_bat_trung_cau_dung_giua_y_va_thieu_khoa_v2():
    B = A[:5] + [{"i": 5, "start": 25, "end": 29.7, "text": "và thế là cụ"}]
    rep = SA.check_plan({"v": 2, "shorts": [{"slug": "a", "title": "T", "lines": [[0, 5]]},
                                           _sh([[3, 4]]), _sh([[0, 0]], story=True)]}, B)
    msgs = " | ".join(m for _k, _l, m in rep)
    assert "dừng giữa ý" in msgs and "hook_type" in msgs and "payoff" in msgs
    assert any(l == "LỖI" and "trùng" in m for _k, l, m in rep)          # trùng 9 giây lời: 2 Short cùng nội dung
    assert any(l == "CẢNH BÁO" and "câu dẫn" in m for _k, l, m in rep)   # 1 câu dẫn 4,7 giây dùng lại: được


def test_cua_chan_cau_chi_hop_video_dai():
    B = A + [{"i": 7, "start": 35, "end": 39, "text": "Hết video bạn sẽ có phép tính đó."}]
    rep = SA.check_plan({"v": 2, "shorts": [_sh([[0, 0], [7, 7]])]}, B)
    assert any(l == "LỖI" and "video dài" in m for _k, l, m in rep)


def test_cua_do_dai():
    long_A = _A(["Tỷ phú 150 tỷ đô ăn sáng 3 đô."] * 30)
    rep = SA.check_plan({"v": 2, "shorts": [_sh([[0, 19]])]}, long_A)   # khoảng 100 giây
    assert any(l == "LỖI" and "story" in m for _k, l, m in rep)
    rep = SA.check_plan({"v": 2, "shorts": [_sh([[0, 19]], story=True)]}, long_A)
    assert not [r for r in rep if r[1] == "LỖI"]


def test_cold_open_dua_cau_chot_len_dau_khong_lap():
    sh = {"lines": [[0, 6]], "cold_open": [6, 6]}
    assert SA._ranges(sh) == [(6, 6), (0, 5)]
    c = SC.Cutter.__new__(SC.Cutter)
    assert c.ranges_of({"lines": [[2, 8]], "cold_open": [5, 5]}) == [(5, 5), (2, 4), (6, 8)]


def test_shot_focus_canh_nhan_vat_va_bang_chu():
    scene = {"start": 0, "dur": 4, "kind": "scene", "chars": [{"x": 0.7, "h": 0.8}]}
    mode, cx, wf = SC.shot_focus(scene, [])
    assert mode == "crop" and 0.6 < cx < 0.8 and wf == pytest.approx(0.45)
    assert SC.shot_focus({"start": 0, "dur": 3, "kind": "board"}, []) == ("fit", 0.5, 1.0)
    two = {"start": 0, "dur": 4, "kind": "scene", "chars": [{"x": 0.15, "h": 0.8}, {"x": 0.85, "h": 0.8}]}
    assert SC.shot_focus(two, [])[0] == "fit"   # 2 nhân vật 2 mép: phóng sẽ mất 1 người
    # bảng: nhân vật + đồ vật + chữ trải 2/3 khung: phóng vừa ôm nội dung, không cắt chữ
    board = {"start": 0, "dur": 4, "kind": "board", "chars": [{"x": 0.8, "h": 0.74}], "props": [{"x": 0.36, "h": 0.46}]}
    mode, cx, wf = SC.shot_focus(board, [])
    assert mode == "zoom" and 0.45 < wf < 0.95


def test_phu_de_to_mau_so_va_khong_tach_so_khoi_don_vi():
    assert "{\\c" in SC.hl_numbers("bữa sáng 3,17 đô thôi") and "3,17 đô{\\r}" in SC.hl_numbers("bữa sáng 3,17 đô thôi")
    cs = SC.chunks("Warren Buffett qua đời ở tuổi 96, để lại khoảng 150 tỷ đô nhưng chưa bao giờ trả quá 3,17 đô cho bữa sáng.",
                   6, SC.SHORT_SUB_SIZE)
    assert not any(c.split()[0] in ("đô", "tỷ") for c in cs), cs
    assert all(SC._sub_font(SC.SHORT_SUB_SIZE).getlength(c) + 12 <= SC.SUB_WRAP_W or len(c.split()) < 2 for c in cs)


def test_advise_loc_bang_cua_va_ghi_plan_v2():
    def fake(prompt):
        assert "SỔ TAY" in prompt and "0. [0s" in prompt
        return {"shorts": [
            {"slug": "bua-sang", "title": "BỮA SÁNG 3,17 ĐÔ\\NCỦA TỶ PHÚ", "hook_type": "so_nguoc_doi", "lines": [[0, 2]],
             "payoff": "giàu không nhờ ăn sáng rẻ", "scores": dict.fromkeys(["mo_tu_dung", "hook", "ba_nhip", "hinh_dong", "nguoi_moi"], 9),
             "cover": {"white": "TỶ PHÚ 150 TỶ", "yellow": "ĂN SÁNG 3,17 ĐÔ", "label": "BUFFETT"}},
            {"slug": "luat-su", "title": "X\\NY", "hook_type": "cau_hoi", "lines": [[3, 6]], "payoff": "p",
             "scores": dict.fromkeys(["mo_tu_dung", "hook", "ba_nhip", "hinh_dong", "nguoi_moi"], 9)},
            {"slug": "diem-thap", "title": "X\\NY", "hook_type": "cau_hoi", "lines": [[4, 6]], "payoff": "p",
             "scores": {"mo_tu_dung": 9, "hook": 6, "ba_nhip": 9, "hinh_dong": 9, "nguoi_moi": 9}}]}
    plan, log = SA.advise(A, "warren-buffett-1212", ask=fake)
    assert plan["v"] == 2 and [s["slug"] for s in plan["shorts"]] == ["bua-sang"]
    assert plan["shorts"][0]["cover"]["frame"].startswith("L")
    assert any("ngữ cảnh" in x for x in log) and any("dưới 8" in x for x in log)


def test_update_playbook_giu_muc_nen(tmp_path, monkeypatch):
    pb = tmp_path / "playbook.md"
    pb.write_text("# Sổ tay\n\n## 1. Thuật toán\nnền\n\n## 4. Mẫu\ncũ\n\n## 5. Kết quả\ncũ\n", encoding="utf-8")
    monkeypatch.setattr(SA, "PLAYBOOK", pb)
    assert not SA.update_playbook("sai khung")
    assert SA.update_playbook("## 4. Mẫu\n- mới\n\n## 5. Kết quả\n- mới")
    t = pb.read_text(encoding="utf-8")
    assert "## 1. Thuật toán\nnền" in t and "- mới" in t and "cũ" not in t


def test_research_dung_ghi_chu_va_ket_qua_kenh(tmp_path, monkeypatch):
    pb = tmp_path / "playbook.md"; pb.write_text("# S\n\n## 1. A\nnền\n\n## 4. M\ncũ\n\n## 5. K\ncũ\n", encoding="utf-8")
    monkeypatch.setattr(SA, "PLAYBOOK", pb); monkeypatch.setattr(SA, "RESEARCH", tmp_path / "r.json")
    find = lambda n: [{"id": "abc", "title": "Rich vs Poor", "channel": "C", "views": 4900000, "seconds": 37, "q": "q"}]
    watch = lambda url, prompt: {"vi_sao_thang": "đối đầu", "dang_mo": "doi_dau"}
    ask = lambda prompt: {"muc_4_5": "## 4. M\n- đối đầu giữ người (C, 4,9 triệu)\n\n## 5. K\n- chưa có"} if "đối đầu" in prompt else {}
    notes, ok = SA.research(3, watch=watch, ask=ask, find=find)
    assert ok and notes[0]["views"] == 4900000 and "abc" in json.loads((tmp_path / "r.json").read_text())["seen"]


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="cần ffmpeg")
def test_cat_that_bo_cuc_fill(tmp_path):
    src = tmp_path / "long.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=size=1920x1080:rate=30:duration=10",
                    "-f", "lavfi", "-i", "sine=frequency=300:duration=10", "-shortest", "-c:v", "libx264", "-preset", "ultrafast",
                    "-c:a", "aac", str(src)], check=True)
    AA = [{"i": 0, "start": 0.2, "end": 4.6, "text": "Tỷ phú 150 tỷ đô, bữa sáng chưa từng quá 3,17 đô."},
          {"i": 1, "start": 5.0, "end": 9.5, "text": "Vì sao Buffett chịu mua đắt gấp 3 lần?"}]
    spec = {"width": 1920, "height": 1080, "shots": [
        {"start": 0, "dur": 5, "kind": "scene", "line": "a", "chars": [{"x": 0.7, "h": 0.8}]},
        {"start": 5, "dur": 5, "kind": "board", "line": "b"}]}
    brand = tmp_path / "brand.png"
    from PIL import Image
    Image.new("RGBA", (400, 80), (255, 255, 255, 200)).save(brand)
    plan = {"v": 2, "prefix": "t", "shorts": [_sh([[0, 1]], cold_open=[1, 1])]}
    c = SC.Cutter(src, AA, plan, brand, tmp_path / "out", spec=spec)
    r = c.make(1, plan["shorts"][0])
    assert r["layout"] == "fill" and [p[1] for p in r["pieces"]] == ["fit", "crop"]   # câu chốt (bảng trống) lên trước
    out = tmp_path / "out" / r["file"]
    probe = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                     "stream=width,height", "-of", "csv=p=0", str(out)]).decode().strip()
    assert probe == "1080,1920"
    assert 9.0 < SC._media_dur(out) < 10.5


def test_dropped_short_not_checked():
    import short_advisor as SA
    A = [{"i": i, "start": i * 3.0, "end": i * 3.0 + 2.8, "text": "Câu đủ ý có số 5 tỷ."} for i in range(20)]
    plan = {"v": 1, "shorts": [{"title": "A", "lines": [[0, 4]]}, {"drop": "bỏ", "lines": [[0, 4]]}]}
    assert not any(k == 2 for k, _l, _m in SA.check_plan(plan, A))


def test_advisor_ids_only_bot_cut(tmp_path, monkeypatch):
    import json as J
    import short_advisor as SA
    (tmp_path / "a.json").write_text(J.dumps({"tag": "a", "advisor_cut": True}))
    (tmp_path / "a.state.json").write_text(J.dumps({"yt_id": "AAA"}))
    (tmp_path / "b.json").write_text(J.dumps({"tag": "b"}))
    (tmp_path / "b.state.json").write_text(J.dumps({"yt_id": "BBB"}))
    (tmp_path / "c.json").write_text(J.dumps({"tag": "c", "advisor_cut": True}))   # chưa lên YouTube
    monkeypatch.setattr(SA, "POSTS", tmp_path)
    assert SA.advisor_ids() == {"AAA": "a"}
