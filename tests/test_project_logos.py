"""Trọng 04/12 (luật cứng): dự án nào được nhắc trong lời đọc thì video phải có logo dự án đó (coin lẫn cổ phiếu)."""
import project_logos as PL
import story as S


def _tickers(text):
    return [t for t, _, _ in PL.mentions(text)]


def test_do_ra_coin_va_co_phieu():
    assert _tickers("Bitcoin vừa mất mười lăm phần trăm") == ["BTC"]
    assert _tickers("bẻ khoá được BTC thật") == ["BTC"]
    assert _tickers("Strategy lỗ nặng, Nvidia và Coinbase giảm") == ["MSTR", "NVDA", "COIN"]
    assert _tickers("$HYPE tăng mạnh") == ["HYPE"]
    assert _tickers("S&P 500 và Ethereum") == ["SPX", "ETH"]


def test_khong_nhan_nham_tu_thuong():
    assert _tickers("AI và ETF, Fed họp, NSA cảnh báo, FUD lan") == []
    assert _tickers("chiến lược strategy của tôi") == []


def test_video_co_lop_logo_dung_luc_nhac(monkeypatch):
    monkeypatch.setattr(PL, "logo_file", lambda t: None)   # không tải mạng trong test
    plan = {"kind": "story", "lines": [
        {"text": "Hôm nay thị trường đỏ. Nvidia giảm mạnh.", "shots": [{"kind": "scene", "set": "studio"}]},
        {"text": "Còn Bitcoin thì đi ngang.", "shots": [{"kind": "scene", "set": "studio"}]}]}
    logos = S.build_props(plan)["logos"]
    assert [lg["ticker"] for lg in logos] == ["NVDA", "BTC"]
    assert logos[0]["t"] > 0.5 and logos[1]["t"] > logos[0]["t"]
    assert "src" not in logos[0]   # thiếu file thì hiện huy hiệu chữ, không làm hỏng video


def test_huy_hieu_logo_khong_bi_chu_thich_nuot_mat_bo_cuc():
    # lỗi 04/12: 1 dòng chú thích "//" chèn giữa dòng style làm mất display flex, logo và tên dự án chồng lên nhau
    import re
    from pathlib import Path
    src = Path(__file__).resolve().parent.parent / "remotion" / "src" / "Story.tsx"
    view = re.search(r"const LogoView.*?\n};", src.read_text(encoding="utf-8"), re.S).group(0)
    assert not any("//" in ln and "display" in ln.split("//", 1)[1] for ln in view.splitlines())
    assert "display: 'flex'" in view
