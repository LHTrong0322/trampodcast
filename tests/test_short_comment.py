"""Trọng 23/11: short YouTube phải luôn có bình luận."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import social_schedule as S  # noqa: E402


def _w(p: Path, d: dict):
    p.write_text(json.dumps(d), encoding="utf-8")


def test_short_tu_tao_binh_luan_moi_khong_link(tmp_path):
    """Trọng 01/01/2027: bình luận là câu mồi bàn luận, không kéo về Telegram, không link."""
    _w(tmp_path / "a.json", {"tag": "T1", "youtube": {"item": "long", "publish_at": "2026-11-21T12:25:00Z"}})
    _w(tmp_path / "a.state.json", {"yt_id": "LONG123"})
    plan = {"tag": "T1", "youtube": {"item": "short2", "publish_at": "2026-11-23T13:40:00Z"}}
    c = S.short_comment(plan, tmp_path)
    assert "youtu" not in c["comment"]
    assert "t.me" not in c["comment"] and "?" in c["comment"]
    assert c["comment_at"] == "2026-11-23T13:45:00Z"


def test_lam_sach_binh_luan_cu_co_link_youtube():
    from social_upload import yt_comment_text
    t = yt_comment_text("Coin bạn hold qua mấy điều? Comment nhé 👇\n▶ Xem bản đầy đủ: https://youtu.be/MBh0-ZsFOuE")
    assert "youtu" not in t
    assert t == "Coin bạn hold qua mấy điều? Comment nhé 👇"
    assert "{LONG_URL}" not in yt_comment_text("▶ Bản đầy đủ trên YouTube: {LONG_URL}")
    assert yt_comment_text("x") == "x"


def test_khong_ghi_de_binh_luan_co_san_video_dai_cung_co_binh_luan(tmp_path):
    assert S.short_comment({"tag": "T", "youtube": {"item": "short1", "publish_at": "2026-11-23T13:40:00Z", "comment": "x"}}, tmp_path) is None
    assert "?" in S.short_comment({"tag": "T", "youtube": {"item": "long", "publish_at": "2026-11-23T13:40:00Z"}}, tmp_path)["comment"]


def test_short_lay_link_video_dai_cung_ma(tmp_path):
    _w(tmp_path / "v.json", {"tag": "T9", "youtube": {"item": "long"}})
    _w(tmp_path / "v.state.json", {"yt_id": "AAA"})
    _w(tmp_path / "v-s1.json", {"tag": "T9", "youtube": {"item": "short1"}})
    _w(tmp_path / "v-s1.state.json", {"yt_id": "BBB"})
    assert S.long_url("T9", tmp_path) == "https://youtu.be/AAA"
    assert S.long_url("KHAC", tmp_path) is None


CU = "\n🐧 Cả nhà join group Telegram để nhận nhiều insights sớm hơn nhé 👉 https://t.me/SmartPanda0322"


def test_go_cau_telegram_khoi_ke_hoach_cu():
    """Trọng 01/01/2027: câu Telegram còn trong kế hoạch cũ bị gỡ, câu hỏi giữ nguyên."""
    import social_upload as SU
    assert SU.cta_comment("Câu hỏi? 👇" + CU) == "Câu hỏi? 👇"
    assert SU.cta_comment("Hoàng hay Nam? Kể mình nghe nhé. Muốn học tiếp, vào nhóm Telegram: https://t.me/SmartPanda0322") == "Hoàng hay Nam? Kể mình nghe nhé."
    for t in ("", CU, "https://youtu.be/ABC"):
        assert SU.cta_comment(t) == SU.BAIT_COMMENT
    assert SU.fb_link_comment("https://youtu.be/ABC") == SU.BAIT_COMMENT
    assert not any(ch in SU.BAIT_COMMENT for ch in "\u2014\u2013")   # không gạch dài


def test_video_da_len_lich_dang_cau_moi(tmp_path, monkeypatch):
    """Chạy thật comments() với kế hoạch cũ: YouTube và Facebook đều đăng câu hỏi, Facebook trống thì mượn câu YouTube."""
    d = tmp_path / "scripts" / "posts"
    d.mkdir(parents=True)
    gio = "2026-12-01T05:05:00Z"
    _w(d / "a.json", {"tag": "A", "youtube": {"item": "long", "publish_at": "2026-12-01T05:00:00Z", "comment": "Món nào trước?" + CU, "comment_at": gio},
                      "facebook": {"item": "long", "publish_unix": 1796101200, "comment": CU.strip(), "comment_at": gio}})
    _w(d / "a.state.json", {"yt_id": "Y", "fb_id": "F", "fb_caption_clean": True})
    gui = []

    class R:
        ok, text = True, "{}"

        @staticmethod
        def json():
            return {}

    def post(url, **k):
        x = k.get("data")
        gui.append(json.loads(x)["snippet"]["topLevelComment"]["snippet"]["textOriginal"] if "commentThreads" in url else x.get("message"))
        return R

    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("FB_PAGE_TOKEN", "x")
    monkeypatch.setattr(S.SU, "_yt_token", lambda: "x")
    monkeypatch.setattr(S.requests, "post", post)
    monkeypatch.setattr(S, "_tg", lambda m: None)
    S.comments()
    assert [g for g in gui if g] == ["Món nào trước?", "Món nào trước?"]
