"""Tiêu đề ngắn + số tập + mô tả YouTube của Trạm Podcast (Trọng 23/12)."""
import json, sys, time, xml.dom.minidom
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import podcast as P

ED = {"summary": "Tóm tắt.", "market_mood": "Cẩn trọng"}
ST = [{"headline": "Bitmine", "detail": "x", "why_it_matters": "y"}]
GOOD = {"title": "Bitmine gom 5% Ethereum", "opening": "Podcast tin crypto.", "about": "Bitmine mua ETH.",
        "lesson": "Theo dõi dòng tiền.", "topics": ["tin crypto hôm nay", "#Ethereum"], "mood": "thận trọng", "audience": "Người mới."}


class Fake:
    def __init__(self, out, wait=0): self.out, self.wait = out, wait
    def text(self, *a, **k):
        time.sleep(self.wait)
        if isinstance(self.out, Exception): raise self.out
        return self.out


def test_seo_ok():
    s = P.build_seo(Fake("```json\n" + json.dumps(GOOD) + "\n```"), ["m"], ED, ST)
    assert s["title"] == "Bitmine gom 5% Ethereum"
    assert "Tập này nói về: Bitmine mua ETH." in s["description"] and "Chủ đề: tin crypto hôm nay, Ethereum." in s["description"]


def test_seo_fail_never_breaks():
    assert P.build_seo(Fake(RuntimeError("429")), ["m"], ED, ST) == {}
    assert P.build_seo(Fake("hỏng"), ["m"], ED, ST) == {}
    assert P.build_seo(Fake("{}"), ["m"], ED, ST) == {}
    low = {**GOOD, "title": "thượng viện mỹ"}
    assert P.build_seo(Fake(json.dumps(low)), ["m"], ED, ST) == {}
    assert P.build_seo(Fake("{}", 3), ["m"], ED, ST, timeout=1) == {}


def test_short_title():
    for t in ["Bitmine gom đủ 5% cung Ethereum; Strategy mua thêm 1.500 Bitcoin",
              "Bitcoin chạm $47,000, ETF đón dòng tiền trở lại và bước ngoặt pháp lý cho Tokenization",
              "Cập nhật: Strategy mua thêm", "", None]:
        s = P.short_title(t)
        assert len(s) <= 45 and ";" not in s
    assert P.short_title("Bitcoin chạm $47,000, ETF đón dòng tiền trở lại và bước ngoặt") == "Bitcoin chạm $47,000"


def test_number():
    cfg = {"podcast": {"next_episode": 19}}
    assert P.next_number(cfg, [{"title": "cũ"}]) == 19
    assert P.next_number(cfg, [{"number": 19}, {"title": "cũ"}]) == 20


def test_feed(tmp_path):
    base = {"date": "2026-12-23T05:00:00+07:00", "audio": "audio/a.mp3", "size": 1, "duration": 1, "summary": "Cũ & gọn"}
    eps = [{**base, "id": "2", "title": "A | Tập 19", "description": "Mới <b>"}, {**base, "id": "1", "title": "B"}]
    P.write_feed(tmp_path, {"podcast": {"name": "T", "about_line": "Kênh", "hashtags": "#viral #foryou"}}, eps, "https://x")
    d = [n.firstChild.data for n in xml.dom.minidom.parse(str(tmp_path / "feed.xml")).getElementsByTagName("description")]
    assert d[1] == "Mới <b>\n\nKênh\n\n#viral #foryou" and d[2] == "Cũ & gọn"
