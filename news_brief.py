"""BẢN TIN NÓNG TELEGRAM (Trọng 13/12/2026)

Thay cho bot lọc tin nóng làm video (news_flash.py pick, đã tắt).
Mỗi lượt (news-brief.yml, 3 lần/ngày):
  gom tin mới (cùng nguồn với podcast) → Gemini chọn vài tin nóng nhất, gộp tin trùng
  → viết thành bản tin ngắn kiểu update kênh Telegram (mỗi tin 1 tiêu đề + 1, 2 câu + nguồn).
  Không có tin đủ nóng thì thôi, không đăng cho có.

Chỉ dùng Gemini (không dùng Claude cho đỡ tốn credit).

Gửi đi đâu (sources.yaml news_brief.post_to):
  để trống  → chỉ gửi BẢN XEM TRƯỚC vào chat riêng của Trọng (TELEGRAM_CHAT_ID), KHÔNG đăng kênh.
  có giá trị → đăng thật lên kênh/nhóm đó (vd "@ten_kenh" hoặc "-100xxxxxxxxxx"); bot phải là admin ở đó.
"""
from __future__ import annotations

import argparse
import html
import json
import os
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import podcast as P

SYSTEM = """Bạn là biên tập viên kênh Telegram tin crypto tiếng Việt "Smart Penguin Insights" (người đọc: nhà đầu tư,
nhiều người mới). Mỗi lượt bạn xem tin thô mới (tiếng Anh/Việt, nhiều nguồn, có trùng lặp) và viết một bản tin
ngắn kiểu update trên kênh Telegram: đọc lướt 30 giây là nắm được chuyện gì đang nóng.

CHỌN TIN NÓNG (ưu tiên): biến động giá lớn KÈM nguyên nhân; pháp lý, chính sách (SEC, CFTC, Fed, Mỹ, Việt Nam, châu Á);
dòng tiền ETF, tổ chức, quỹ, doanh nghiệp mua bán lớn; hack, exploit, depeg, sự cố sàn (kèm số tiền); listing/delisting
sàn lớn, unlock lớn, buyback, airdrop lớn, mainnet/upgrade quan trọng; tin vĩ mô tác động thị trường.
LOẠI BỎ: quảng cáo, shill, giveaway, dự đoán giá vô căn cứ, tin dự án nhỏ ít người quan tâm, tin đã đăng (danh sách bên dưới)
trừ khi có diễn biến mới đáng kể. Gộp các tin cùng một sự kiện thành 1 mục. Không cố chọn cho đủ số lượng.

CÁCH VIẾT:
- Tiêu đề: tối đa 12 từ, nói thẳng chuyện gì xảy ra, có con số nếu có. Không giật tít sai sự thật.
- Nội dung: 1 đến 2 câu ngắn, tổng tối đa khoảng 45 từ: chuyện gì + vì sao nhà đầu tư cần để ý.
- Số tiền viết kiểu tiếng Anh: $1.2B, $400M, +8%, 10M HYPE.
- Giữ nguyên thuật ngữ crypto tiếng Anh (crypto, stablecoin, token, ETF, spot, futures, long, short, leverage,
  liquidation, staking, airdrop, unlock, TGE, listing, mainnet, DEX, CEX, TVL, market cap, whale, on-chain, RWA,
  buyback, revenue, tokenomics...). Viết tắt quen thuộc (FDV, DCA, TVL, VC...) để nguyên, không giải thích.
- Dùng "insider" thay cho "người trong cuộc", "retail" thay cho "nhỏ lẻ", "unlock" thay cho "mở khoá",
  "revenue" thay cho "lợi nhuận".
- Văn tin tức, trung lập, không kêu gọi mua bán, không hashtag, không markdown.
- TUYỆT ĐỐI không dùng dấu gạch ngang dài (em dash, en dash). Dùng dấu phẩy hoặc dấu hai chấm."""

PROMPT = """TIN ĐÃ ĐĂNG GẦN ĐÂY (không đăng lại, trừ khi có diễn biến mới đáng kể):
{done}

TIN THÔ MỚI (mỗi tin có số [id]):
{items}

Chọn tối đa {max_items} tin nóng nhất, xếp tin quan trọng nhất lên đầu. Trả về DUY NHẤT JSON:
{{"items": [
  {{"emoji": "1 emoji hợp nội dung (🚨 tin rất nóng, 📈 📉 giá, 🏛 pháp lý, 💰 dòng tiền, 🔓 unlock, 🛡 hack, 🌐 vĩ mô...)",
    "headline": "tiêu đề ngắn",
    "body": "1 đến 2 câu",
    "importance": điểm quan trọng 0-10,
    "ids": [id các tin thô dùng cho mục này, tin chính đứng đầu]}}
 ],
 "why_none": "nếu items rỗng: 1 câu vì sao lần này không có tin đủ nóng"}}"""

# Luật chữ của Trọng (crypto content): sửa lại lần cuối phòng khi AI quên
TERM_FIX = [
    (r"người trong cuộc", "insider"),
    (r"nhà đầu tư nhỏ lẻ", "nhà đầu tư retail"),
    (r"nhỏ lẻ", "retail"),
    (r"mở khoá|mở khóa", "unlock"),
    (r"chốt lợi nhuận", "chốt lời"),
    (r"lợi nhuận", "revenue"),
]


def log(*a):
    print(*a, flush=True)


def bcfg(cfg: dict) -> dict:
    return cfg.get("news_brief") or {}


def now_vn() -> datetime:
    return datetime.now(P.VN_TZ)


def fix_terms(s: str) -> str:
    for pat, rep in TERM_FIX:
        s = re.sub(pat, lambda m, rep=rep: rep[:1].upper() + rep[1:] if m.group(0)[:1].isupper() else rep, s,
                   flags=re.IGNORECASE)
    return P.nodash(s)


# ---------------------------------------------------------------------------
# trạng thái (lưu ở nhánh podcast-data: public/brief/state.json)
# ---------------------------------------------------------------------------
def state_path(out: Path) -> Path:
    return out / "brief" / "state.json"


def load_state(out: Path) -> dict:
    p = state_path(out)
    st = json.loads(p.read_text(encoding="utf-8")) if p.exists() and p.stat().st_size else {}
    st.setdefault("seen", [])
    st.setdefault("sent", [])
    return st


def save_state(out: Path, st: dict):
    p = state_path(out)
    p.parent.mkdir(parents=True, exist_ok=True)
    st["seen"] = st["seen"][-4000:]
    st["sent"] = st["sent"][-60:]
    p.write_text(json.dumps(st, ensure_ascii=False, indent=1), encoding="utf-8")


# Giờ chạy (giờ VN). Trọng 15/12: cron GitHub bỏ gần hết lượt (13/12 đến 15/12 chỉ chạy 1 lần, trễ 6 tiếng),
# nên lượt chính do Worker Cloudflare bấm qua social-schedule.yml (BRIEF_MODE=auto), cron GitHub chỉ còn dự phòng.
SLOTS_DEFAULT = ["07:17", "15:17", "23:17"]


def current_slot(cfg: dict, now: datetime | None = None) -> datetime:
    """Giờ chạy gần nhất đã tới (giờ VN)."""
    now = now or now_vn()
    cands = []
    for d in (0, 1):
        day = (now - timedelta(days=d)).date()
        for s in bcfg(cfg).get("slots") or SLOTS_DEFAULT:
            h, m = (int(x) for x in str(s).split(":"))
            t = datetime(day.year, day.month, day.day, h, m, tzinfo=P.VN_TZ)
            if t <= now:
                cands.append(t)
    return max(cands)


def skip_reason(cfg: dict, st: dict, mode: str, now: datetime | None = None) -> str:
    """Lý do bỏ lượt này ("" = chạy). mode: schedule (cron GitHub), auto (Worker bấm), "" (bấm tay: luôn chạy)."""
    if mode not in ("schedule", "auto"):
        return ""
    now = now or now_vn()
    slot = current_slot(cfg, now)
    if st.get("last_slot") == slot.isoformat():
        return f"lượt {slot:%H:%M %d/%m} đã chạy rồi"
    late = timedelta(minutes=int(bcfg(cfg).get("late_minutes", 120)))
    if mode == "schedule" and now - slot > late:
        return f"cron GitHub chạy trễ (lượt {slot:%H:%M %d/%m}), bỏ để không đăng lệch giờ"
    return ""


def done_list(st: dict, hours: float = 48) -> str:
    cut = (now_vn() - timedelta(hours=hours)).isoformat()
    rows = [s for s in st["sent"] if s.get("time", "") >= cut]
    return "\n".join(f"- {r['time'][:16]}: {h}" for r in rows for h in r.get("headlines", [])) or "(chưa có)"


# ---------------------------------------------------------------------------
# viết bản tin
# ---------------------------------------------------------------------------
def listing(items: list[dict]) -> str:
    return "\n".join(f"[{i}] ({it['source']}, {it['time'].astimezone(P.VN_TZ):%H:%M %d/%m}) {it['title']}\n"
                     f"{P.clean_text(it.get('text', ''), 400)}" for i, it in enumerate(items))


def ask_gemini(cfg: dict, prompt: str) -> dict:
    gem = P.Gemini(os.getenv("GEMINI_API_KEY", ""))
    raw = gem.text(cfg["models"]["text"], SYSTEM, prompt, json_mode=True)
    raw = re.sub(r"^```(?:json)?|```$", "", raw.strip(), flags=re.M)
    data = json.loads(raw)
    if isinstance(data, list):
        data = {"items": data}
    return data


def clean_picks(data: dict, items: list[dict], max_items: int, min_importance: float) -> list[dict]:
    """Giữ mục hợp lệ: có tiêu đề, có nội dung, có ít nhất 1 tin thô đúng số, đủ điểm. Sửa chữ theo luật Trọng."""
    out = []
    for it in data.get("items") or []:
        if not isinstance(it, dict):
            continue
        ids = [i for i in (it.get("ids") or []) if isinstance(i, int) and 0 <= i < len(items)]
        head, body = str(it.get("headline") or "").strip(), str(it.get("body") or "").strip()
        try:
            imp = float(it.get("importance") or 0)
        except (TypeError, ValueError):
            imp = 0
        if not (ids and head and body) or imp < min_importance:
            continue
        srcs, names = [], set()
        for i in ids:   # Trọng 14/12: 1 nguồn chỉ hiện 1 lần (bản 13:30 có "@Fivemincryptoann · @Fivemincryptoann")
            u, name = items[i].get("url", ""), items[i]["source"].replace("Telegram ", "")
            if u and name not in names:
                names.add(name)
                srcs.append({"name": name, "url": u})
        out.append({"emoji": str(it.get("emoji") or "🔹").strip()[:4], "headline": fix_terms(head),
                    "body": fix_terms(body), "importance": imp, "sources": srcs[:2]})
    return out[:max_items]


def render(picks: list[dict], when: datetime, cfg: dict) -> str:
    """Tin nhắn HTML cho Telegram."""
    esc = html.escape
    bc = bcfg(cfg)
    lines = [f"⚡ <b>{esc(bc.get('title', 'CRYPTO UPDATE'))}</b> · {when:%H:%M %d/%m}"]
    for p in picks:
        src = " · ".join(f'<a href="{esc(s["url"])}">{esc(s["name"])}</a>' for s in p.get("sources") or [])
        block = f"{p['emoji']} <b>{esc(p['headline'])}</b>\n{esc(P.no_nfa(p['body']))}"
        if src and bc.get("show_sources", True):
            block += f"\n<i>Nguồn: {src}</i>"
        lines.append(block)
    footer = str(bc.get("footer") or "").strip()
    if footer:
        lines.append(esc(footer))
    return P.nodash("\n\n".join(lines))


# ---------------------------------------------------------------------------
# gửi
# ---------------------------------------------------------------------------
def target(cfg: dict) -> tuple[str, bool]:
    """(chat_id, có đăng thật không). Chưa cấu hình kênh → chỉ xem trước trong chat riêng của Trọng."""
    post_to = str(os.getenv("TELEGRAM_NEWS_CHAT") or bcfg(cfg).get("post_to") or cfg.get("telegram_channel") or "").strip()
    if post_to and os.getenv("BRIEF_PREVIEW") != "1":
        return post_to, True
    return str(os.getenv("TELEGRAM_CHAT_ID", "")).strip(), False


def send(chat: str, text: str) -> bool:
    import requests
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not (token and chat):
        log("   (thiếu TELEGRAM_BOT_TOKEN hoặc chat, không gửi)")
        return False
    r = requests.post(f"https://api.telegram.org/bot{token}/sendMessage", timeout=60, data={
        "chat_id": chat, "text": text[:4000], "parse_mode": "HTML", "disable_web_page_preview": "true"})
    if not r.ok:
        log(f"   ! Telegram lỗi {r.status_code}: {r.text[:300]}")
    return r.ok


def run(out: Path, cfg: dict):
    bc = bcfg(cfg)
    if not bc.get("enabled", True):
        log("Bản tin Telegram đang tắt (sources.yaml news_brief.enabled)")
        return
    st = load_state(out)
    mode = os.getenv("BRIEF_MODE", "").strip()
    why = skip_reason(cfg, st, mode)
    if why:
        log(f"Bỏ lượt này: {why}")
        return
    if mode in ("schedule", "auto"):
        st["last_slot"] = current_slot(cfg).isoformat()
    now = datetime.now(timezone.utc)
    since = now - timedelta(hours=float(bc.get("lookback_hours", 9)))
    if st.get("last_run"):
        since = max(since, datetime.fromisoformat(st["last_run"]) - timedelta(minutes=30))
    seen = set(st["seen"])
    log(f"① Gom tin từ {since.astimezone(P.VN_TZ):%d/%m %H:%M} (giờ VN)")
    items = P.collect(cfg, since, seen)[:150]
    st["seen"] = list(seen)
    st["last_run"] = now.isoformat()
    log(f"   {len(items)} tin mới")
    if not items:
        return save_state(out, st)
    log("② Gemini chọn tin nóng và viết bản tin")
    data = ask_gemini(cfg, PROMPT.format(done=done_list(st), items=listing(items),
                                         max_items=int(bc.get("max_items", 5))))
    picks = clean_picks(data, items, int(bc.get("max_items", 5)), float(bc.get("min_importance", 6)))
    if len(picks) < int(bc.get("min_items", 1)):
        log(f"   Không có tin đủ nóng, lần này không đăng. {data.get('why_none', '')}")
        return save_state(out, st)
    when = now_vn()
    text = render(picks, when, cfg)
    chat, live = target(cfg)
    if not live:
        text = "👀 <b>BẢN XEM TRƯỚC</b> (chưa đăng kênh, chỉ gửi anh xem)\n\n" + text
    log("③ " + ("Đăng lên kênh " + chat if live else "Gửi bản xem trước cho Trọng"))
    log(text)
    if send(chat, text):
        st["sent"].append({"time": when.isoformat(), "live": live, "headlines": [p["headline"] for p in picks]})
    save_state(out, st)


def tg_get(method: str, **data) -> dict:
    import requests
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        return {}
    r = requests.post(f"https://api.telegram.org/bot{token}/{method}", data=data, timeout=30)
    return r.json() if r.headers.get("content-type", "").startswith("application/json") else {}


def find_chat(candidates: list[str]):
    """Chỉ đọc: tìm kênh Telegram bot đang ở (qua getUpdates, không xoá tin) và kiểm tra các username gợi ý.
    In id, tên, username và quyền của bot, để điền sources.yaml telegram_channel."""
    me = (tg_get("getMe").get("result") or {})
    bot_id = me.get("id")
    log(f"Bot: @{me.get('username', '?')}")
    chats = {}
    ups = tg_get("getUpdates", timeout=0, allowed_updates='["my_chat_member","channel_post","message"]')
    for u in ups.get("result") or []:
        for k in ("my_chat_member", "channel_post", "message"):
            c = (u.get(k) or {}).get("chat") or {}
            if c.get("type") in ("channel", "supergroup", "group"):
                chats[str(c["id"])] = c
    for name in candidates:
        c = tg_get("getChat", chat_id=name).get("result")
        if c:
            chats[str(c["id"])] = c
        else:
            log(f"   {name}: không tìm thấy (kênh private hoặc sai tên)")
    for cid, c in chats.items():
        m = (tg_get("getChatMember", chat_id=cid, user_id=bot_id).get("result") or {}) if bot_id else {}
        log(f"   KÊNH id={cid} · tên={c.get('title', '')} · @{c.get('username', '')} · loại={c.get('type')} · "
            f"bot={m.get('status', '?')} · được đăng bài={m.get('can_post_messages', '?')}")


def post_file(cfg: dict, path: Path):
    """Đăng nguyên văn 1 bản tin soạn sẵn (HTML) lên kênh. Chỉ dùng khi Trọng bảo đăng một bản cụ thể."""
    chat, live = target(cfg)
    if not live:
        raise SystemExit("Chưa cấu hình kênh (telegram_channel), không đăng.")
    text = P.nodash(path.read_text(encoding="utf-8").strip())
    log(f"Đăng {path} lên kênh {chat}")
    if not send(chat, text):
        raise SystemExit("Telegram từ chối, xem lỗi ở trên.")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="public")
    ap.add_argument("--find-chat", nargs="*", default=None, help="chỉ đọc: tìm id kênh Telegram")
    ap.add_argument("--post-file", default="", help="đăng nguyên văn file HTML này lên kênh")
    a = ap.parse_args()
    cfg = P.yaml.safe_load((Path(__file__).resolve().parent / "sources.yaml").read_text(encoding="utf-8"))
    if a.find_chat is not None:
        return find_chat(a.find_chat)
    if a.post_file:
        return post_file(cfg, Path(a.post_file))
    run(Path(a.out), cfg)


if __name__ == "__main__":
    sys.exit(main())
