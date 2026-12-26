"""Bot cố vấn video dài (Trọng duyệt 25/12 "Áp dụng cả 9"): cửa luật cứng, đọc nháp, nhịp bảng phân cảnh, đo, research."""
import json

import long_advisor as LA


def _plan(**kw):
    base = {
        "title": "Cách Buffett biến 100 đô thành 150 tỷ đô",
        "hook": "Tỷ phú 150 tỷ đô mà bữa sáng chưa từng quá 3,17 đô. Hết video này, bạn sẽ biết 3 quyết định đã làm nên cụ.",
        "intro": "Chào mừng mọi người đã quay trở lại với Smart Penguin Insights.",
        "sections": [
            {"heading": "Cậu bé bán Coca", "narration": "Năm 6 tuổi, Buffett bán Coca lãi 5 xu mỗi chai. "
                                                         "Nhưng thương vụ đầu tiên suýt làm cậu mất trắng?"},
            {"heading": "Mối hận 12,5 xu", "narration": "Một khoản bớt 12,5 xu đã khiến Buffett mất 200 tỷ đô. "
                                                         "Và cái giá thật sự còn lớn hơn thế."},
            {"heading": "Cỗ máy float", "narration": "Tiền bảo hiểm khách đóng hôm nay, cụ cầm đi đầu tư suốt nhiều năm."},
        ],
        "outro": "Bạn sẽ chọn cách nào? Bình luận cho mình biết nhé.",
    }
    base.update(kw)
    return base


def _lv(res, level):
    return [m for l, m in res if l == level]


def test_ke_hoach_tot_qua_cua():
    res = LA.check_plan(_plan())
    assert not _lv(res, LA.LOI), res


def test_hook_dai_truoc_loi_hua_la_loi():
    long_hook = " ".join(["chữ"] * 120) + ". Hết video này, bạn sẽ biết vì sao."
    res = LA.check_plan(_plan(hook="Tỷ phú 150 tỷ đô. " + long_hook))
    assert any("trước lời hứa" in m for m in _lv(res, LA.LOI))


def test_thieu_loi_hua_la_loi_nhung_loi_hua_sau_loi_chao_chi_canh_bao():
    res = LA.check_plan(_plan(hook="Tỷ phú 150 tỷ đô mà bữa sáng chưa từng quá 3,17 đô."))
    assert any("chưa có lời hứa" in m for m in _lv(res, LA.LOI))
    res = LA.check_plan(_plan(hook="Tỷ phú 150 tỷ đô mà bữa sáng chưa từng quá 3,17 đô.",
                              intro="Chào mừng mọi người. Hết video bạn sẽ biết 3 sự thật."))
    assert not any("lời hứa" in m for m in _lv(res, LA.LOI))
    assert any("sau lời chào" in m for m in _lv(res, LA.CB))


def test_mo_bang_boi_canh_nam_canh_bao():
    res = LA.check_plan(_plan(hook="Năm 2022, cả thế giới tin cuộc chơi đã ngã ngũ. Hết video này, bạn sẽ biết vì sao."))
    assert any("bối cảnh thời gian" in m for m in _lv(res, LA.CB))
    ok = LA.check_plan(_plan(hook="Tháng 5 năm 2025, 298 căn hộ mang tên Trump bán sạch trong 1 ngày. Hết video này, bạn sẽ biết."))
    assert not any("bối cảnh thời gian" in m for m in _lv(ok, LA.CB))


def test_so_viet_bang_chu_van_tinh_la_so():
    res = LA.check_plan(_plan(hook="Buffett để lại một trăm năm mươi tỷ đô. Hết video này, bạn sẽ biết vì sao."))
    assert not any("câu đầu chưa có con số" in m for _l, m in res)


def test_tieu_de_tom_tat_loi_dau_hoi_canh_bao():
    res = LA.check_plan(_plan(title="Tóm tắt Nvidia trong 10 phút"))
    assert any("Tóm tắt" in m for m in _lv(res, LA.LOI))
    res = LA.check_plan(_plan(title="Trump trở thành tỷ phú như thế nào?"))
    assert any("dấu hỏi" in m for m in _lv(res, LA.CB))
    res = LA.check_plan(_plan(title="Cách Warren Buffett biến 100 đô thành 150 tỷ đô (bài học cuối cùng)"))
    assert any("bài học" in m for m in _lv(res, LA.LOI))


def test_clone_ha_luat_hook_tieu_de_xuong_canh_bao():
    p = _plan(title="Tóm tắt Nvidia trong 10 phút?", hook="Một câu không có lời hứa.", source_video="abc")
    res = LA.check_plan(p)
    assert not _lv(res, LA.LOI), res
    assert _lv(res, LA.CB)


def test_qua_dai_va_nhieu_doan():
    secs = [{"heading": f"Phần {k}", "narration": " ".join(["chữ"] * 400) + ". Nhưng chưa hết?"} for k in range(12)]
    res = LA.check_plan(_plan(sections=secs))
    assert any("phút" in m for m in _lv(res, LA.LOI))
    assert any("12 đoạn" in m for m in _lv(res, LA.CB))


def test_nguon_bai_hoc_phong_thu_gach_dai_la_loi():
    secs = [{"heading": "A", "narration": "Theo báo cáo của Forbes, tài sản là 7 tỷ đô. Vậy tiền từ đâu?"},
            {"heading": "B", "narration": "Bài học cho người mới: đừng vay quá sức. Còn một chuyện nữa?"},
            {"heading": "C", "narration": "Giả sử bạn có 10 triệu \u2014 mọi thứ khác đi."}]
    res = LA.check_plan(_plan(sections=secs))
    lo = " ".join(_lv(res, LA.LOI))
    assert "nguồn" in lo and "bài học" in lo and "phòng thủ" in lo and "gạch dài" in lo


def test_cau_mo_doan_can_ngu_canh_canh_bao():
    secs = _plan()["sections"][:2] + [{"heading": "C", "narration": "Nhưng rồi mọi thứ đổi chiều. Cụ mua cả công ty."}]
    res = LA.check_plan(_plan(sections=secs))
    assert any("đoạn 3 mở bằng câu cần ngữ cảnh" in m for m in _lv(res, LA.CB))


def test_doc_nhap_md():
    md = """# Kịch bản nháp

- Dạng: video dài
---

## Tiêu đề
Phá sản 4 lần vẫn thành tỷ phú 7 tỷ đô

## Hook + lời hứa (0 đến 15 giây)
Lời đọc: Tòa nhà mang tên Trump bán sạch trong 1 ngày. Hết video này, bạn sẽ biết vì sao.
Chữ trên hình (hook_screen): 298 CĂN

## Mở đầu
Lời đọc: Chào mừng mọi người đã quay trở lại với Smart Penguin Insights.

## Phần 1: Đứa trẻ nhà giàu (khoảng 1 phút)
Lời đọc:
Trump sinh năm 1946 ở Queens.

Cha ông là ông trùm xây nhà. Nhưng Donald muốn nhiều hơn?

Chữ trên hình:
- Thẻ: 1946
"""
    p = LA.parse_draft(md)
    assert p["title"].startswith("Phá sản 4 lần")
    assert "Hết video này" in p["hook"]
    assert p["sections"][0]["heading"] == "Đứa trẻ nhà giàu"
    assert "Nhưng Donald muốn nhiều hơn?" in p["sections"][0]["narration"]
    assert "Thẻ" not in p["sections"][0]["narration"]


def test_nhip_bang_phan_canh():
    plan = _plan(sections=[{"heading": "A", "narration": "Mở đầu cảnh. " + " ".join(["chữ"] * 100) + ". Hết."}])
    board = [{"from": "Tỷ phú 150 tỷ đô", "chars": [], "props": [], "mg": []},
             {"from": "Mở đầu cảnh", "chars": [], "props": [], "mg": []}]
    out = LA.board_issues(plan, board)
    assert any("không đổi hình" in x for x in out)
    board[1]["mg"] = [{"at": "chữ chữ chữ"}]
    plan2 = _plan(sections=[{"heading": "A", "narration": "Mở đầu cảnh. " + " ".join(["một"] * 20) + " mốc " +
                             " ".join(["hai"] * 20) + ". Hết."}])
    board2 = [dict(board[0]), {"from": "Mở đầu cảnh", "chars": [], "props": [], "mg": [{"at": "mốc"}]}]
    assert not [x for x in LA.board_issues(plan2, board2) if "không đổi hình" in x]
    # 26/12: video thành công đổi hình mỗi 2 đến 4 giây, số đọc lên hiện thành nhãn
    assert any("trung bình" in x for x in LA.board_issues(plan2, board2))


def test_nhan_so_luc_doc():
    nar = " ".join(f"Năm {2000 + k} cụ lãi {k + 1} tỷ đô rồi lại tiếp tục làm việc chăm chỉ không ngừng nghỉ." for k in range(10))
    plan = _plan(sections=[{"heading": "A", "narration": "Mở đầu cảnh. " + nar}])
    board = [{"from": "Tỷ phú 150 tỷ đô", "chars": [], "props": [], "mg": []},
             {"from": "Mở đầu cảnh", "chars": [], "props": [], "mg": []}]
    assert any("nhãn số" in x for x in LA.board_issues(plan, board))


def test_intro_at_va_co_canh_bao():
    curve = [(0.0, 1.0), (0.05, 0.7), (0.1, 0.55), (0.5, 0.3), (1.0, 0.1)]
    assert LA.intro_at(curve, 600) == 0.7   # 30 giây / 600 giây = 0,05
    x = {"intro30": 0.5, "avg_pct": 25.0, "traffic": {"SUBSCRIBER": 5, "RELATED_VIDEO": 5, "YT_SEARCH": 10, "EXT_URL": 30}}
    f = LA.flags(x)
    assert len(f) == 3 and x["browse_suggested"] == 0.2


def test_advise_pass_can_diem_va_khong_loi():
    def ask(_p):
        return {"scores": {k: 9 for k in ("hook_30s", "cau_hoi_lon", "cau_noi", "do_dai", "tieu_de_bia", "cum_chu_de")},
                "sua": [], "ab": [{"title": "a"}] * 3}
    rv = LA.advise(_plan(), ask=ask)
    assert rv["pass"] and rv["score"] == 9.0
    rv = LA.advise(_plan(title="Tóm tắt Buffett"), ask=ask)
    assert not rv["pass"]


def test_research_cap_nhat_so_tay(tmp_path, monkeypatch):
    pb = tmp_path / "playbook.md"
    pb.write_text("# Sổ tay\n\n## 1. A\nx\n\n## 2. B\n\n## 3. C\n\n## 4. cũ\ncũ\n\n## 5. cũ\ncũ\n", encoding="utf-8")
    monkeypatch.setattr(LA, "PLAYBOOK", pb)
    monkeypatch.setattr(LA, "RESEARCH", tmp_path / "research.json")
    find = lambda n: [{"id": "v1", "title": "How X built Y", "channel": "C", "views": 900000, "seconds": 660, "outlier": 9}]
    watch = lambda url, prompt: {"vi_sao_thang": "kết quả trước"}
    ask = lambda prompt: {"muc_4_5": "## 4. Mẫu mới\n- a\n\n## 5. Kênh\n- b", "loi_khuyen": ["1", "2", "3", "4"]}
    notes, updated, tips = LA.research(1, watch=watch, ask=ask, find=find)
    assert updated and len(notes) == 1 and tips == ["1", "2", "3"]
    t = pb.read_text(encoding="utf-8")
    assert "## 1. A" in t and "## 4. Mẫu mới" in t and "cũ" not in t
    assert "v1" in json.loads((tmp_path / "research.json").read_text(encoding="utf-8"))["seen"]
    # bản đúc kết sai khung thì giữ sổ tay cũ; thiếu mục 5 thì máy ghi "chờ video đầu tiên" (Trọng 26/12)
    assert not LA.update_playbook("## 3. sai mục")
    assert not LA.update_playbook("## 4. a \u2014 b\n## 5. c")
    assert LA.update_playbook("## 4. chỉ mục 4") and LA.MUC5_WAIT in pb.read_text(encoding="utf-8")


def test_chi_hoc_tu_video_lam_theo_bai_hoc(tmp_path, monkeypatch):
    """Trọng 26/12: không chấm video dài cũ; chỉ đo, chỉ học từ video trong danh sách theo dõi."""
    pb = tmp_path / "playbook.md"
    pb.write_text("# Sổ tay\n\n## 1. A\n\n## 2. B\n\n## 3. C\n\n## 4. cũ\n\n## 5. cũ\nvideo cũ\n", encoding="utf-8")
    monkeypatch.setattr(LA, "PLAYBOOK", pb)
    monkeypatch.setattr(LA, "RESEARCH", tmp_path / "research.json")
    monkeypatch.setattr(LA, "TRACK", tmp_path / "theo-doi.json")
    assert LA.tracked() == {} and LA.measure() == []          # danh sách trống: không gọi YouTube
    called = []
    monkeypatch.setattr(LA, "measure", lambda ids=None: called.append(ids) or [])
    assert LA.main(["measure", "--telegram"]) == 0 and not called   # không đo, không nhắn
    # video cũ đo tay thì không lưu để học
    LA.save_results([{"id": "cu1", "mark": "48h", "avg_pct": 30.0, "title": "cũ"}])
    assert LA._db()["own"] == {}
    LA.track("moi1", "Video đầu tiên làm theo bài học")
    LA.save_results([{"id": "moi1", "mark": "48h", "avg_pct": 41.0, "title": "mới"}, {"id": "cu1", "mark": "48h", "avg_pct": 9.0}])
    assert list(LA._db()["own"]) == ["moi1"]
    # research: chưa có số liệu thì mục 5 = chờ video đầu tiên, prompt không có video cũ
    seen = []
    db = LA._db(); db["own"] = {"cu1": {"48h": {"avg_pct": 9.0}}}; LA._save_db(db)
    monkeypatch.setattr(LA, "tracked", lambda: {})
    ask = lambda prompt: seen.append(prompt) or {"muc_4": "## 4. Mới\n- a", "muc_5": "## 5. Kênh\n- cu1 dở", "loi_khuyen": ["x"]}
    find = lambda n: [{"id": "v9", "title": "T", "channel": "C", "views": 900000, "seconds": 660, "outlier": 9}]
    _, updated, _ = LA.research(1, watch=lambda u, p: {"vi_sao_thang": "a"}, ask=ask, find=find)
    t = pb.read_text(encoding="utf-8")
    assert updated and LA.MUC5_WAIT in t and "cu1" not in t and "cu1" not in seen[0]


def test_bai_hoc_video_thanh_cong():
    long_nar = " ".join(["Cụ mua thêm cổ phiếu và giữ yên suốt nhiều năm liền."] * 60)
    plan = _plan(sections=[{"heading": "A", "narration": long_nar + " Nhưng rồi?"}, {"heading": "B", "narration": long_nar}])
    res = LA.check_plan(plan)
    assert any("thoại chen" in m for m in _lv(res, LA.CB))
    plan["voice_lines"] = {"Câu không có trong lời đọc.": "gemini:Puck"}
    assert any("voice_lines" in m for m in _lv(LA.check_plan(plan), LA.CB))
    # kết không quay về số ở hook, không câu hỏi bình luận
    plan2 = _plan(outro="Cảm ơn các bạn đã xem.")
    gy = _lv(LA.check_plan(plan2), LA.GY)
    assert any("quay về con số" in m for m in gy) and any("câu hỏi bình luận" in m for m in gy)
    # lời hứa dạng câu hỏi lớn được nhận (Atlas Napkin)
    plan3 = _plan(hook="Tỷ phú 150 tỷ đô ăn sáng 3 đô. Vậy làm thế nào cậu bé giao báo biến 100 đô thành 150 tỷ đô?")
    assert not any("lời hứa" in m for m in _lv(LA.check_plan(plan3), LA.LOI))


def test_so_tay_that_co_du_5_muc():
    t = LA.playbook()
    for k in range(1, 6):
        assert f"## {k}." in t
    assert "\u2014" not in t and "\u2013" not in t


def test_study_luu_tung_video_va_bo_qua_video_da_mo(tmp_path, monkeypatch):
    monkeypatch.setattr(LA, "STUDY_DIR", tmp_path / "study")
    meta = lambda ids: [{"id": i, "title": "T", "channel": "C", "views": 1000, "seconds": 600, "outlier": 3} for i in ids]
    calls = []
    watch = lambda url, prompt: calls.append(url) or {"hoc_lai": ["a"]}
    out = LA.study(["a1", "b2"], watch=watch, meta=meta)
    assert len(out) == 2 and (tmp_path / "study" / "a1.json").exists()
    assert LA.study(["a1"], watch=watch, meta=meta) == [] and len(calls) == 2


def test_gemini_video_thu_lan_luot_danh_sach_model(monkeypatch):
    """26/12: models.text là danh sách; gọi thẳng cả danh sách từng lỗi "unhashable type: list"."""
    import podcast as P
    import video as V
    calls = []

    class G:
        def __init__(self, key):
            self.dead = set()

        def _post(self, m, body, timeout=0):
            calls.append(m)
            if m == "a":
                raise RuntimeError("lỗi")
            return {"candidates": [{"content": {"parts": [{"thought": True, "text": "nghĩ"}, {"text": '{"ok": 1}'}]}}]}
        _try_models = P.Gemini._try_models

    monkeypatch.setattr(P, "Gemini", G)
    monkeypatch.setattr(V, "load_cfg", lambda: {"models": {"text": ["a", "b"]}})
    assert LA.gemini_video_json("u", "p") == {"ok": 1} and calls == ["a", "b"]


def test_postprod_dem_mo_ta_va_luu_rieng(tmp_path, monkeypatch):
    """Trọng 26/12: học cả hậu kỳ video dài thành công; lưu ở thư mục riêng của bot video dài."""
    d = LA.desc_stats("Câu chuyện Buffett.\nDòng 2\n\n0:00 Mở đầu\n1:20 Cậu bé bán Coca\n12:05 Kết\n#buffett #taichinh https://x.co",
                      750)
    assert d["chuong"] == 3 and d["co_chuong_0"] and d["link"] == 1 and d["hashtag"] == ["#buffett", "#taichinh"]
    monkeypatch.setattr(LA, "POST_DIR", tmp_path / "postprod")
    meta = lambda ids: [{"id": i, "title": "T", "channel": "C", "desc": {"chuong": 3}, "tags": [], "own_comments": [],
                         "published": "2026-01-01T15:00:00Z", "seconds": 600} for i in ids]
    out = LA.postprod(["a1"], meta=meta, thumb=lambda m: {"chu_tren_bia": "X"}, end=lambda m: (_ for _ in ()).throw(RuntimeError("x")))
    assert out[0]["bia"]["chu_tren_bia"] == "X" and "loi" in out[0]["ket"]
    assert (tmp_path / "postprod" / "a1.json").exists() and LA.postprod(["a1"], meta=meta) == []


def test_hau_ky_goi_y():
    plan = _plan(thumb_stat="150 TỶ ĐÔ", thumb_text="Buffett biến 100 đô thành 150 tỷ đô như thế nào", pinned_comment="Cảm ơn bạn",
                 seo_description="Trong video này mình kể chuyện Buffett.")
    gy = _lv(LA.check_plan(plan), LA.GY)
    assert any("chữ trên bìa" in m for m in gy) and any("lặp chữ" in m for m in gy)
    assert any("pinned_comment chưa có câu hỏi" in m for m in gy) and any("2 câu đầu mô tả" in m for m in gy)
    ok = _plan(thumb_stat="3,17 ĐÔ", thumb_text="bữa sáng tỷ phú", pinned_comment="Bạn sẽ chọn ngồi yên như cụ hay bán? Video sau: Munger.",
               seo_description="Tỷ phú 150 tỷ đô ăn sáng 3,17 đô. Đây là cách Buffett biến 100 đô thành 150 tỷ.")
    assert not [m for m in _lv(LA.check_plan(ok), LA.GY) if "bìa" in m or "pinned" in m or "mô tả" in m]
