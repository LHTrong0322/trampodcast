"""Trọng 04/12 (luật cứng): dự án nào được NHẮC trong lời đọc thì trên hình phải có LOGO của dự án đó,
kể cả coin (BTC, ETH, HYPE...) lẫn cổ phiếu truyền thống (Nvidia, Strategy, Coinbase...) và chỉ số (S&P 500).

    mentions(text)   -> các dự án được nhắc trong câu: [(mã, tên hiện, cụm chữ nguyên văn trong câu)]
    logo_file(mã)    -> file logo (kho assets/logos, thiếu thì tải 1 lần rồi lưu lại cho mọi video sau)

Nguồn logo giống khuôn insight cũ (insight_lab): coin lấy từ CoinGecko, cổ phiếu từ kho logo công ty, chỉ số từ logo Trọng gửi.
Chỉ nhận tên/mã nằm trong danh sách biết trước (hoặc viết kiểu $ABC), để không nhận nhầm chữ thường ("AI", "ETF", "Fed").
"""
from __future__ import annotations

import re
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent
LOGOS = ROOT / "assets" / "logos"

# coin phổ biến: tên đọc -> mã. Mã viết hoa trong câu (BTC, ETH...) cũng nhận.
COINS = {"bitcoin": "BTC", "ethereum": "ETH", "ether": "ETH", "solana": "SOL", "ripple": "XRP", "dogecoin": "DOGE",
         "cardano": "ADA", "toncoin": "TON", "tron": "TRX", "avalanche": "AVAX", "chainlink": "LINK", "polkadot": "DOT",
         "hyperliquid": "HYPE", "uniswap": "UNI", "aave": "AAVE", "ethena": "ENA", "pendle": "PENDLE", "arbitrum": "ARB",
         "optimism": "OP", "celestia": "TIA", "virtuals": "VIRTUAL", "tether": "USDT", "binance": "BNB", "litecoin": "LTC",
         "jupiter": "JUP", "pepe": "PEPE", "shiba": "SHIB", "near": "NEAR", "aptos": "APT", "monad": "MON"}
COIN_TICKERS = set(COINS.values()) | {"BTC", "ETH", "SOL", "XRP", "BNB", "DOGE", "ADA", "SUI", "USDC", "WLD", "ONDO", "ENA"}
# tên viết hoa chữ đầu mới tính (chữ thường dễ trùng nghĩa thường: "strategy", "circle", "meta"...)
CAPITAL_ONLY = {"strategy", "circle", "meta", "near", "tron", "pepe", "optimism", "jupiter", "apple", "oracle"}
NOT_PROJECT = {"AI", "ETF", "FED", "USD", "CEO", "IPO", "NSA", "SEC", "GDP", "CPI", "FOMC", "TVL", "FDV", "DCA", "ATH",
               "VC", "KOL", "DEX", "CEX", "APY", "TGE", "PMF", "FUD", "FOMO", "OK", "VN", "US", "EU", "UK"}


# Trọng 04/12: chỉ số, sàn Việt Nam (logo chỉ lấy file Trọng gửi vào assets/logos, không tra mạng)
VN_INDEX = {"vn30": "VN30", "vn-index": "VNINDEX", "vnindex": "VNINDEX", "hose": "HOSE", "hnx": "HNX",
            "vndiamond": "VNDIAMOND", "vnfinlead": "VNFINLEAD"}
# Trọng 04/12: chỉ số, sàn VN KHÔNG có logo -> ghi tên bằng chữ, không báo thiếu, bot chấm không trừ điểm
NO_LOGO = set(VN_INDEX.values())


def _tables():
    import insight_lab as L   # cùng danh sách cổ phiếu, chỉ số với khuôn cũ
    names = {**{k: v for k, v in L.NAME_TICKER.items()}, **COINS, "strategy": "MSTR", "circle": "CRCL", "meta": "META",
             "intel": "INTC", "netflix": "NFLX", "tsmc": "TSM", "amd": "AMD", "s&p 500": "SPX", "nasdaq": "NDX",
             **VN_INDEX}
    stocks = dict(L.STOCKS)
    return names, stocks, set(L.INDEXES), dict(L.INDEX_NAMES)


def display_name(t: str) -> str:
    names, stocks, _, idx = _tables()
    if t in stocks:
        return stocks[t]
    if t in idx:
        return idx[t]
    coin = {"BTC": "Bitcoin", "ETH": "Ethereum", "SOL": "Solana", "BNB": "BNB", "HYPE": "Hyperliquid", "XRP": "XRP",
            "DOGE": "Dogecoin", "USDT": "Tether", "USDC": "USDC"}
    return coin.get(t) or next((k.title() for k, v in COINS.items() if v == t and len(k) <= 12), t)


def mentions(text: str) -> list[tuple[str, str, str]]:
    """Dự án được nhắc, theo thứ tự xuất hiện, mỗi dự án 1 lần: (mã, tên hiện, cụm chữ nguyên văn để làm mốc 'at')."""
    names, stocks, indexes, _ = _tables()
    known = COIN_TICKERS | set(stocks) | indexes | set(names.values())
    hits: dict[str, tuple[int, str]] = {}
    for name, t in names.items():
        for m in re.finditer(rf"(?<![\w$]){re.escape(name)}(?!\w)", text, re.I):
            word = m.group(0)
            if name in CAPITAL_ONLY and not word[:1].isupper():
                continue
            if t not in hits or m.start() < hits[t][0]:
                hits[t] = (m.start(), word)
            break
    for m in re.finditer(r"(?<![\w])\$?([A-Z][A-Z0-9]{1,7})(?![\w])", text):
        t = m.group(1)
        if t in NOT_PROJECT:
            continue
        if (m.group(0).startswith("$") or t in known) and (t not in hits or m.start() < hits[t][0]):
            hits[t] = (m.start(), m.group(0).lstrip("$"))
    return [(t, display_name(t), w) for t, (_, w) in sorted(hits.items(), key=lambda kv: kv[1][0])]


def _save(url: str, dst: Path) -> bool:
    try:
        r = requests.get(url, timeout=20, headers={"User-Agent": "SmartPenguinVideo/1.0"})
        if r.ok and r.headers.get("content-type", "").startswith("image") and len(r.content) > 400:
            dst.write_bytes(r.content)
            return True
    except Exception:
        pass
    return False


def logo_file(t: str) -> Path | None:
    """Logo của 1 mã: có trong kho thì dùng, chưa có thì tải 1 lần (cổ phiếu: kho logo công ty; coin: CoinGecko) rồi lưu kho."""
    t = t.lstrip("$").upper()
    LOGOS.mkdir(parents=True, exist_ok=True)
    f = LOGOS / f"{'SPX' if t == 'S&P' else t}.png"
    if f.exists():
        return f
    _, stocks, indexes, _ = _tables()
    if t in indexes or t in VN_INDEX.values():
        return None   # chỉ số: chỉ dùng logo Trọng gửi (assets/logos), không tra CoinGecko (dễ ra token trùng tên)
    if t in stocks:
        for url in (f"https://financialmodelingprep.com/image-stock/{t}.png", f"https://assets.parqet.com/logos/symbol/{t}?format=png"):
            if _save(url, f):
                return f
        return None
    try:
        import insight_lab as L
        info = L._cg_search(t)
        if info and info.get("large") and _save(info["large"], f):
            return f
    except Exception:
        pass
    return None
