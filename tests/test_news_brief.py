"""Bản tin nóng Telegram (news_brief.py): lọc mục hợp lệ, sửa chữ theo luật Trọng, chỉ đăng kênh khi đã cấu hình."""
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import news_brief as NB  # noqa: E402

ITEMS = [{"source": "CoinDesk", "url": "https://a.example/1", "title": "t1", "time": datetime.now(timezone.utc)},
         {"source": "Telegram @WatcherGuru", "url": "https://t.me/WatcherGuru/2", "title": "t2", "time": datetime.now(timezone.utc)}]


def test_term_rules_and_no_dash():
    s = NB.fix_terms("Người trong cuộc bán ra — nhà đầu tư nhỏ lẻ lo lắng vì đợt mở khoá, lợi nhuận giảm")
    assert "—" not in s and "Insider" in s and "retail" in s and "unlock" in s and "revenue" in s


def test_clean_picks_drops_bad_items():
    data = {"items": [
        {"emoji": "🚨", "headline": "BTC giảm 8%", "body": "Thanh lý $1B.", "importance": 9, "ids": [0, 1]},
        {"headline": "Không nguồn", "body": "x", "importance": 9, "ids": [7]},
        {"headline": "Tin nhỏ", "body": "x", "importance": 3, "ids": [0]},
        {"headline": "", "body": "x", "importance": 9, "ids": [0]},
    ]}
    picks = NB.clean_picks(data, ITEMS, 5, 6)
    assert [p["headline"] for p in picks] == ["BTC giảm 8%"]
    assert [s["name"] for s in picks[0]["sources"]] == ["CoinDesk", "@WatcherGuru"]


def test_render_escapes_and_has_footer():
    cfg = {"news_brief": {"footer": "🐧 Smart Penguin Insights"}}
    t = NB.render([{"emoji": "📈", "headline": "ETF <mới>", "body": "A & B", "sources": []}],
                  datetime(2026, 12, 13, 22, 0), cfg)
    assert "&lt;mới&gt;" in t and "A &amp; B" in t and t.endswith("🐧 Smart Penguin Insights")


def test_target_preview_until_channel_set(monkeypatch):
    monkeypatch.setenv("TELEGRAM_CHAT_ID", "111")
    monkeypatch.delenv("TELEGRAM_NEWS_CHAT", raising=False)
    monkeypatch.delenv("BRIEF_PREVIEW", raising=False)
    assert NB.target({"news_brief": {"post_to": ""}}) == ("111", False)
    assert NB.target({"news_brief": {"post_to": "@kenh"}}) == ("@kenh", True)
    monkeypatch.setenv("BRIEF_PREVIEW", "1")
    assert NB.target({"news_brief": {"post_to": "@kenh"}}) == ("111", False)


def test_same_source_shown_once():
    items = [dict(ITEMS[1], url="https://t.me/x/1"), dict(ITEMS[1], url="https://t.me/x/2")]
    data = {"items": [{"headline": "H", "body": "B", "importance": 8, "ids": [0, 1]}]}
    assert len(NB.clean_picks(data, items, 5, 6)[0]["sources"]) == 1


def test_target_falls_back_to_shared_channel(monkeypatch):
    monkeypatch.setenv("TELEGRAM_CHAT_ID", "111")
    monkeypatch.delenv("TELEGRAM_NEWS_CHAT", raising=False)
    monkeypatch.delenv("BRIEF_PREVIEW", raising=False)
    assert NB.target({"telegram_channel": "-100123", "news_brief": {"post_to": ""}}) == ("-100123", True)


def test_no_investment_advice_line():
    assert NB.P.no_nfa("Giá tăng 8%. Đây không phải lời khuyên đầu tư.") == "Giá tăng 8%."


def test_slot_and_skip_rules():
    vn = NB.P.VN_TZ
    cfg = {}
    assert NB.current_slot(cfg, datetime(2026, 12, 15, 3, 0, tzinfo=vn)) == datetime(2026, 12, 14, 23, 17, tzinfo=vn)
    assert NB.current_slot(cfg, datetime(2026, 12, 15, 7, 20, tzinfo=vn)) == datetime(2026, 12, 15, 7, 17, tzinfo=vn)
    at = datetime(2026, 12, 15, 7, 20, tzinfo=vn)
    assert NB.skip_reason(cfg, {}, "auto", at) == ""
    assert NB.skip_reason(cfg, {}, "", at) == ""
    done = {"last_slot": datetime(2026, 12, 15, 7, 17, tzinfo=vn).isoformat()}
    assert "đã chạy" in NB.skip_reason(cfg, done, "auto", at)
    assert NB.skip_reason(cfg, done, "", at) == ""          # bấm tay luôn chạy
    late = datetime(2026, 12, 15, 13, 30, tzinfo=vn)        # cron GitHub trễ 6 tiếng
    assert "trễ" in NB.skip_reason(cfg, {}, "schedule", late)
    assert NB.skip_reason(cfg, {}, "auto", late) == ""      # Worker bấm (kể cả chờ hàng đợi lâu) vẫn chạy
