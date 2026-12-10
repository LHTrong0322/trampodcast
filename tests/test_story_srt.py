"""Kiểm thử xuất phụ đề mềm .srt tự động trong story.py."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

import story as S


class TestStorySrt(unittest.TestCase):
    def test_fmt_srt_time(self):
        self.assertEqual(S._fmt_srt_time(0.0), "00:00:00,000")
        self.assertEqual(S._fmt_srt_time(65.432), "00:01:05,432")
        self.assertEqual(S._fmt_srt_time(3661.005), "01:01:01,005")

    def test_split_caption_short_and_long(self):
        self.assertEqual(S._split_caption("Câu ngắn gọn."), ["Câu ngắn gọn."])
        long_text = (
            "Đây là một câu rất dài để kiểm tra bộ tách dòng phụ đề tự động "
            "nhằm bảo đảm hiển thị gọn đẹp trên màn hình điện thoại."
        )
        segs = S._split_caption(long_text, max_chars=60)
        self.assertGreaterEqual(len(segs), 2)
        for seg in segs:
            self.assertLessEqual(len(seg), 60)

    def test_write_srt_monotonic_and_clean(self):
        lines = [
            {"text": "Mở đầu bằng con số 150 tỷ đô."},
            {"text": ""},
            {"text": "Câu hai rất ngắn, đủ rõ ràng."},
        ]
        durs = [3.0, 0.5, 2.5]
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "demo.srt"
            S.write_srt(lines, durs, 0.25, out)
            content = out.read_text(encoding="utf-8")
            self.assertIn("00:00:00,000 --> 00:00:03,000", content)
            self.assertIn("00:00:04,000 --> 00:00:06,500", content)
            self.assertNotIn("\u2014", content)
            self.assertNotIn("\u2013", content)
            self.assertIn("1\n", content)
            self.assertIn("2\n", content)


if __name__ == "__main__":
    unittest.main()
