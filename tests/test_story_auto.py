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


def test_luon_ket_bang_cau_like_sub_cua_trong():
    st = SA.convert(json.loads(json.dumps(GOOD)))
    cta = st["lines"][-1]
    assert cta["shots"][0]["kind"] == "subscribe"
    assert cta["text"] == "Nếu bạn thấy video này hữu ích, đừng quên nhấn like và đăng ký kênh để nhận thêm nhiều video giá trị hơn nhé!"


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


def test_tien_tren_hinh_luon_kieu_2B():
    # Trọng: luật cứng tiền trên hình là $2B, không "2 tỷ $" (04/12 video vẫn ra "2+ tỷ $")
    assert S.money("2+ tỷ $") == "$2B+"
    assert S.money("hơn 2 tỷ đô") == "hơn $2B"
    assert S.money("~51.000 $") == "~$51K"
    assert S.money("THẤP NHẤT TỪ 8/2024") == "THẤP NHẤT TỪ 8/2024"
    plan = {"kind": "story", "lines": [{"text": "Hơn hai tỷ đô bị thanh lý.", "shots": [
        {"kind": "board", "title": "Thanh lý", "items": [{"big": "2+ tỷ $", "text": "bị quét"}]}]}]}
    props = S.build_props(plan)
    assert props["shots"][0]["items"][0]["big"] == "$2B+"


def test_the_so_co_dong_nguon():
    st = SA.convert(json.loads(json.dumps(GOOD)))
    boards = [s for ln in st["lines"] for s in ln["shots"] if s["kind"] == "board"]
    assert boards and boards[0].get("source") == "tin"
