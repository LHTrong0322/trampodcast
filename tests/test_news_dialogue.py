"""Trọng 03/12: bot tin nóng chạy khuôn đối thoại. Kiểm viết kịch bản (AI giả) và công tắc, không gọi AI thật."""
import json

import pytest

import dialogue as D
import news_flash as NF

GOOD = {"title": "BTC sập 10%?", "thumb_text": "BTC SẬP", "caption": "Bình tĩnh.", "hashtags": ["#btc"],
        "sources": [{"value": "10%", "claim": "BTC giảm", "source": "tin"}],
        "lines": [
            {"scene": "skit", "bg": "trade_night", "speaker": "fomo", "pose": "panic", "text": "Anh ơi BTC sập rồi!",
             "with": [{"id": "penguin", "pose": "think"}]},
            {"scene": "bignum", "speaker": "penguin", "pose": "point", "value": "10%", "label": "BTC 24 giờ",
             "text": "Giảm mười phần trăm trong một ngày.", "with": [{"id": "fomo", "pose": "shock"}]},
            {"scene": "end", "speaker": "penguin", "pose": "wave", "text": "Bình tĩnh, theo dõi kênh để không hoảng nhé."}]}


def test_ai_viet_sai_luat_thi_dua_loi_de_viet_lai():
    bad = json.loads(json.dumps(GOOD))
    bad["lines"][0] = {"scene": "teach", "speaker": "penguin", "text": "Chào các bạn, hôm nay nói về BTC."}
    asked = []

    def ask(prompt):
        asked.append(prompt)
        return bad if len(asked) == 1 else GOOD
    plan = D.write_plan("BTC giảm 10%", ask)
    assert plan["format"] == "dialogue" and len(asked) == 2
    assert "BẢN TRƯỚC SAI LUẬT" in asked[1] and "câu 1" in asked[1]


def test_khong_cho_nhan_vat_ngoai_dan_tin_nong():
    guest = json.loads(json.dumps(GOOD))
    guest["lines"][0]["speaker"] = "buffett"
    with pytest.raises(RuntimeError):
        D.write_plan("tin", lambda p: guest)


def test_bo_gach_dai_va_tin_nhan_duyet_co_thoai():
    dashed = json.loads(json.dumps(GOOD))
    dashed["lines"][1]["text"] = "Giảm mười phần trăm — trong một ngày."
    plan = D.write_plan("tin", lambda p: dashed)
    assert "—" not in json.dumps(plan, ensure_ascii=False)
    txt = NF.draft_text({"id": "03121200", "story": "BTC giảm"}, plan)
    assert "ĐỐI THOẠI" in txt and "Anh ơi BTC sập rồi!" in txt


def test_cong_tac_khuon():
    assert NF.is_dialogue({"news_flash": {"format": "dialogue"}})
    assert not NF.is_dialogue({"news_flash": {}})
