"""Trọng 04/12: máy tự ghép cảnh kiểu Lóng từ kịch bản đối thoại tin nóng (story_auto.py)."""
import json
import re

import dialogue as D
import story as S
import story_auto as SA
from tests.test_news_dialogue import GOOD


def test_giu_nguyen_loi_thoai_va_nguoi_noi():
    st = SA.convert(json.loads(json.dumps(GOOD)))
    assert [ln["text"] for ln in st["lines"][:-1]] == [ln["text"] for ln in GOOD["lines"]]
    assert st["lines"][0].get("speaker") == "fomo" and "speaker" not in st["lines"][1]


def test_luon_co_canh_dang_ky_co_gia_tri():
    st = SA.convert(json.loads(json.dumps(GOOD)))
    cta = st["lines"][-1]
    shot = cta["shots"][0]
    assert shot["kind"] == "subscribe" and len(shot["chips"]) == 3
    assert "đăng ký kênh" in cta["text"] and "Like" in cta["text"]
    for c in shot["chips"]:   # thẻ lợi ích bật đúng lúc đọc tới
        assert c["at"].lower() in cta["text"].lower()


def test_tin_sap_dung_loi_keu_goi_ve_hoang_loan():
    assert SA.cta_line(GOOD)["_cta"] == "panic"
    calm = {"title": "ETF mới ra", "lines": [{"text": "Quỹ ETF mới được duyệt."}]}
    assert SA.cta_line(calm)["_cta"] == "news"


def test_chi_dung_mon_co_san_va_dung_luat_kich_ban():
    st = SA.convert(json.loads(json.dumps(GOOD)))
    err, miss = S.check(st, S.load_kit(), D.load_cast())
    assert not err and not miss


def test_khop_tron_tu_khong_khop_giua_chu():
    assert SA.find("Bitcoin đỏ lòm hết rồi!", "đỏ") == "đỏ"
    assert SA.find("Đọc nguyên nhân", "đô") is None
    assert SA.find("tôi lại thấy", "ai") is None


def test_dao_dien_hinh_khuon_cu_ket_bang_canh_dang_ky():
    import story_bot as SB
    plan = {"title": "BTC sập", "short_cta": "Theo dõi kênh nhé!", "shorts": [0],
            "sections": [{"narration": "Bitcoin giảm mười phần trăm trong một ngày. Đám đông hoảng loạn bán tháo."}]}
    assert "Theo dõi" not in SB.short_text(plan, cta=False)

    def fake(prompt):
        n = len([l for l in prompt.splitlines() if re.match(r"^\d+\. ", l)])   # số câu lời đọc đưa cho đạo diễn
        return {"lines": [{"shots": [{"kind": "scene", "set": "street"}]} for _ in range(n)]}
    st = SB.direct(plan, ask=fake)
    assert st["lines"][-1]["shots"][0]["kind"] == "subscribe"
    assert all("Theo dõi kênh" not in ln["text"] for ln in st["lines"])
