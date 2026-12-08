"""Unit tests cho script_bot.py (lint cứng và cổng duyệt khắt khe)."""
import json
import unittest

import script_bot as SB


def _good_json_script() -> str:
    return json.dumps(
        {
            "title": "Toàn bộ lịch sử của đế chế NVIDIA trong 12 phút",
            "video_series": "Từ số 0 đến nghìn tỷ",
            "hook": (
                "1.000 đô mua cổ phiếu Nvidia năm 1999 giờ đáng hơn 5,2 triệu đô. "
                "Nhưng ngay lúc này, hơn 2,6 nghìn tỷ đô vốn hoá vừa bốc hơi trong 2 tháng. "
                "Và 99% người mua năm đó đã bán sạch trước khi tới đích."
            ),
            "intro": (
                "Chào mừng mọi người đã quay trở lại với Smart Penguin Insights. "
                "Làm sao một công ty từng chỉ còn 30 ngày là phá sản lại trở thành đế chế công nghệ lớn nhất hành tinh, "
                "và liệu bạn có giữ nổi qua 5 cú sập để cầm về 5,2 triệu đô?"
            ),
            "sections": [
                {
                    "heading": "30 ngày trước khi phá sản và cái bàn ở Denny's",
                    "narration": (
                        "Năm 1993, tại một quán ăn bình dân ở San Jose, 3 kỹ sư đặt 40 nghìn đô lên bàn để làm chip đồ hoạ 3D. "
                        "Với ngành bán dẫn, 40 nghìn đô gần như bằng không."
                    ),
                }
            ],
            "outro": "Tóm lại, Nvidia sống đủ lâu để may mắn tìm tới. Bạn sẽ bán ở cú sập nào?",
            "pinned_comment": "Bạn sẽ bán ở cú sập nào?",
            "shorts": [0],
            "short_hooks": {"0": "Còn 30 ngày là phá sản"},
        },
        ensure_ascii=False,
    )


class TestScriptBot(unittest.TestCase):
    def test_good_script_passes_lint(self):
        res = SB.lint_script(_good_json_script())
        self.assertTrue(res["ok"], res["errors"])
        self.assertEqual(res["errors"], [])

    def test_catches_em_dash_and_disclaimer_and_wiki_opener(self):
        data = json.loads(_good_json_script())
        data["sections"][0]["narration"] = "Jensen Huang sinh ở Đài Loan năm 1963 — sau đó sang Mỹ."
        data["outro"] = "Đây là nội dung giáo dục, không phải lời khuyên đầu tư."
        res = SB.lint_script(json.dumps(data, ensure_ascii=False))
        self.assertFalse(res["ok"])
        joined = "\n".join(res["errors"])
        self.assertIn("gạch ngang dài", joined)
        self.assertIn("không phải lời khuyên đầu tư", joined)
        self.assertIn("Wikipedia", joined)

    def test_catches_long_hook(self):
        data = json.loads(_good_json_script())
        data["hook"] = " ".join(["từ"] * 75)
        res = SB.lint_script(json.dumps(data, ensure_ascii=False))
        self.assertFalse(res["ok"])
        self.assertTrue(any("Hook quá dài" in e for e in res["errors"]))

    def test_evaluate_pass_strict_gate(self):
        lint_ok = {"ok": True, "errors": []}
        # Điểm tổng cao nhưng hook_15s dưới 8.5 -> vẫn trượt
        scores = {
            "hook_15s": 8.0,
            "giu_chan_60s": 9.0,
            "nhip_do": 9.0,
            "dang_xem": 9.0,
            "so_lieu_realtime": 9.0,
            "goc_nhin": 9.0,
            "quy_tac": 9.0,
        }
        passed, total, reasons = SB.evaluate_pass(scores, lint_ok)
        self.assertFalse(passed)
        self.assertGreaterEqual(total, 8.5)
        self.assertTrue(any("hook_15s" in r for r in reasons))

        # Đủ mọi ngưỡng -> đạt
        scores["hook_15s"] = 8.7
        passed2, total2, reasons2 = SB.evaluate_pass(scores, lint_ok)
        self.assertTrue(passed2, reasons2)
        self.assertGreaterEqual(total2, 8.5)


if __name__ == "__main__":
    unittest.main()
