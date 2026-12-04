#!/usr/bin/env python3
"""
TRẠM INSIGHT, biến các bài X (tweet/thread/research) nhập khi bấm chạy insight.yml thành
video CHIA SẺ INSIGHT / KIẾN THỨC / KINH NGHIỆM: 1 video dài YouTube + video ngắn highlight.

  python insight.py inbox  --out public    # đọc tin nhắn Telegram mới (chỉ lệnh tin nóng; Trọng 23/11 bỏ gom link qua Telegram)
  python insight.py cook   --out public    # đủ link → dựng video, gửi Telegram + GitHub Release
         [--force]                          # dựng ngay dù chưa đủ số link tối thiểu

Gemini key: dùng INSIGHT_GEMINI_API_KEY (project riêng) nếu có, không thì GEMINI_API_KEY.
"""
from __future__ import annotations

import argparse
import html
import json
import math
import os
import re
import tempfile
import time
from datetime import datetime, timedelta
from pathlib import Path

import requests

import podcast as P
import video as V
import motion as M
import music as MU

log = P.log
SR = V.SR
URL_RE = re.compile(r"https?://\S+")
X_RE = re.compile(r"https?://(?:www\.|mobile\.)?(?:x|twitter)\.com/([A-Za-z0-9_]+)/status/(\d+)")


# ---------------------------------------------------------------------------
# kho dữ liệu
# ---------------------------------------------------------------------------
def store_path(out: Path) -> Path:
    return out / "insight" / "store.json"


def load_store(out: Path) -> dict:
    p = store_path(out)
    if p.exists():
        return json.loads(p.read_text(encoding="utf-8"))
    return {"offset": 0, "posts": [], "videos": [], "force": False}


def save_store(out: Path, st: dict):
    p = store_path(out)
    p.parent.mkdir(parents=True, exist_ok=True)
    st["posts"] = st["posts"][-400:]
    p.write_text(json.dumps(st, ensure_ascii=False, indent=1), encoding="utf-8")


def tg(method: str, **data):
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        return None
    r = requests.post(f"https://api.telegram.org/bot{token}/{method}", data=data, timeout=60)
    return r.json() if r.ok else None


# ---------------------------------------------------------------------------
# đọc nội dung bài X (không cần X API): fxtwitter → oEmbed → trang web thường
# ---------------------------------------------------------------------------
def read_x(url: str) -> dict | None:
    m = X_RE.search(url)
    if not m:
        return None
    user, pid = m.group(1), m.group(2)
    try:
        r = requests.get(f"https://api.fxtwitter.com/{user}/status/{pid}", timeout=25,
                         headers={"User-Agent": P.UA})
        if r.ok:
            t = r.json().get("tweet") or {}
            text = (t.get("raw_text") or {}).get("text") or t.get("text") or ""
            art = t.get("article") or {}
            if art:
                text = (art.get("title", "") + "\n" + (art.get("preview_text") or "") + "\n" + text).strip()
            if t.get("quote"):
                text += "\n[Trích dẫn] " + (t["quote"].get("text") or "")
            if text.strip():
                a = t.get("author") or {}
                return {"author": a.get("name") or user, "handle": a.get("screen_name") or user,
                        "text": text.strip()[:6000], "url": url}
    except Exception as ex:
        log(f"   ! fxtwitter lỗi: {ex}")
    try:
        r = requests.get("https://publish.twitter.com/oembed", params={"url": url, "omit_script": 1},
                         timeout=25, headers={"User-Agent": P.UA})
        if r.ok:
            j = r.json()
            text = P.clean_text(re.sub(r"<a [^>]*>pic\.twitter\.com[^<]*</a>", "", j.get("html", "")), 6000)
            text = re.sub(r"— .*$", "", text).strip()
            if text:
                return {"author": j.get("author_name", user), "handle": user, "text": text, "url": url}
    except Exception as ex:
        log(f"   ! oEmbed lỗi: {ex}")
    return None


def read_web(url: str) -> dict | None:
    try:
        r = requests.get(url, timeout=25, headers={"User-Agent": P.UA})
        r.raise_for_status()
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(r.text, "html.parser")
        title = (soup.find("meta", property="og:title") or {}).get("content") or (soup.title.string if soup.title else "")
        paras = " ".join(p.get_text(" ") for p in soup.find_all("p"))
        text = re.sub(r"\s+", " ", f"{title}. {paras}").strip()[:6000]
        host = re.sub(r"^www\.", "", url.split("/")[2])
        return {"author": host, "handle": host, "text": text, "url": url} if len(text) > 200 else None
    except Exception as ex:
        log(f"   ! đọc trang lỗi: {ex}")
        return None


# ---------------------------------------------------------------------------
# 1. HỘP THƯ: nhận link từ Telegram
# ---------------------------------------------------------------------------
def inbox(out: Path, cfg: dict, extra_links: str = "") -> dict:
    st = load_store(out)
    owner = str(os.getenv("TELEGRAM_CHAT_ID", "")).strip()
    # Trọng 23/11: thêm callback_query để bấm nút Duyệt/Bỏ kịch bản tin nóng (news_flash.py)
    res = tg("getUpdates", offset=st["offset"] + 1, timeout=0, allowed_updates='["message","callback_query"]') or {}
    import news_flash as NF
    if extra_links.strip():   # link nhập trực tiếp khi bấm chạy trên GitHub
        res.setdefault("result", []).append({"update_id": st["offset"], "manual": True,
                                             "message": {"chat": {"id": owner}, "text": extra_links}})
    known = {p["url"] for p in st["posts"]}
    added = 0
    for up in res.get("result", []):
        st["offset"] = max(st["offset"], up["update_id"])
        msg = up.get("message") or (up.get("callback_query") or {}).get("message") or {}
        chat = str((msg.get("chat") or {}).get("id", ""))
        if owner and chat != owner:          # chỉ nhận tin của chủ bot
            continue
        try:   # lệnh/nút duyệt tin nóng: /duyet, /bo, /sua, /tin, trả lời "ok" vào tin nháp
            if NF.on_update(out, cfg, up):
                continue
        except Exception as ex:
            log(f"   ! xử lý lệnh tin nóng lỗi: {ex}")
        if up.get("callback_query"):
            continue
        # Trọng 23/11: BỎ HẲN tính năng gom link X qua Telegram (không nhận link, không /list, /cook, không tự cook buổi tối).
        # Hộp thư chỉ còn phục vụ lệnh tin nóng ở trên. Link chỉ nhận khi nhập trực tiếp lúc bấm chạy insight.yml.
        if not up.get("manual"):
            continue
        text = msg.get("text") or msg.get("caption") or ""
        for url in URL_RE.findall(text):
            url = url.rstrip(").,]")
            url = re.sub(r"\?.*$", "", url) if X_RE.search(url) else url
            if url in known:
                continue
            post = read_x(url) or read_web(url)
            if not post:
                tg("sendMessage", chat_id=chat, text=f"⚠️ Không đọc được nội dung link này (private hoặc bị chặn):\n{url}")
                continue
            post.update(received=datetime.now(P.VN_TZ).isoformat(), used=False, note=URL_RE.sub("", text).strip()[:500])
            st["posts"].append(post)
            known.add(url)
            added += 1
    pend = [p for p in st["posts"] if not p.get("used")]
    save_store(out, st)
    log(f"   Hộp thư: +{added} link, đang chờ {len(pend)}")
    return st


def should_cook(st: dict, cfg: dict, force: bool) -> bool:
    ic = cfg.get("insight") or {}
    pend = [p for p in st["posts"] if not p.get("used")]
    if not pend:
        return False
    if force or st.get("force"):
        return True
    now = datetime.now(P.VN_TZ)
    lo, hi = ic.get("cook_hours", [19, 23])
    last = st["videos"][-1]["date"] if st["videos"] else None
    cooked_today = bool(last) and datetime.fromisoformat(last).date() == now.date()
    return len(pend) >= int(ic.get("min_posts", 3)) and lo <= now.hour <= hi and not cooked_today


# ---------------------------------------------------------------------------
# 2. VIẾT KỊCH BẢN
# ---------------------------------------------------------------------------
SYSTEM = """Bạn là biên kịch cho kênh video tiếng Việt "{name}", chuỗi CHIA SẺ INSIGHT, KIẾN THỨC,
KINH NGHIỆM đầu tư crypto, giọng {host_desc}. Xưng "{self_word}", gọi người xem là "{audience}".
Nguyên liệu là các bài viết/thread chất lượng trên X do chủ kênh chọn. Nhiệm vụ: rút ra bài học,
khung tư duy, kinh nghiệm thực chiến có thể áp dụng; giải thích dễ hiểu (khái niệm khó thì giải
thích ngay bằng lời đơn giản), có ví dụ cụ thể. KHÔNG đọc nguyên văn bài gốc, phải diễn giải lại
bằng lời của mình; luôn ghi nhận ý tưởng thuộc về ai (vd "theo chia sẻ của @abc").
Không hô hào mua bán, không hứa lợi nhuận. Lời văn NÓI, đọc bằng máy: không markdown, không
emoji, không link; số đọc tự nhiên.
Từ ngữ Trọng chốt (21/11): nói "insider", KHÔNG nói "người trong cuộc"; nói "retail", KHÔNG nói "nhỏ lẻ"
(vd "insider biết lịch unlock, còn retail thì không"). Nói "unlock", KHÔNG nói "mở khoá"; nói "revenue" hoặc
"doanh thu", KHÔNG nói "lợi nhuận" (Trọng chốt 21/11 sau video zeroxkyle).
BỘ LỌC GIÁO DỤC (Trọng chốt 21/11): video phải mang tính giáo dục. Tên riêng lạ (quỹ, tổ chức, cơ chế) giải thích 1 câu lần đầu. So sánh hai dự án thì đưa số cụ thể của CẢ HAI bên. Sau mỗi kiến thức phức tạp hoặc insight, cho ngay một ví dụ cụ thể (số thật, coin thật, hoặc phép so sánh đời thường) để người xem hình dung. Từ chuyên ngành (Trọng chốt 21/11): ƯU TIÊN giữ tiếng Anh (buyback, unlock, revenue, tokenomics, holder,
overhang, alignment, low float...), không dịch. Từ viết tắt PHỔ THÔNG trong giới crypto (FDV, DCA, TVL, VC, ETF, ATH,
APY, TGE, DEX, CEX, KOL, PMF...) dùng nguyên, KHÔNG giải thích, cho chuyên nghiệp. CHỈ từ viết tắt DÀI hoặc ÍT GẶP
mới kèm giải thích tiếng Việt ngắn ở lần đầu.
""" + V.TERMS

PROMPT = """Các bài viết nguồn (mỗi bài có số [id]):
{posts}

Viết 1 tập video dài khoảng {minutes} phút. Có thể gom các bài cùng chủ đề; bỏ bài kém giá trị.
Trả về DUY NHẤT JSON:
{{"title": "tiêu đề YouTube hấp dẫn, đúng chính tả, ≤ 90 ký tự",
  "description": "mô tả 2-3 câu",
  "theme": "chủ đề chung của tập, ≤ 6 từ (vd 'Quản trị rủi ro khi trade')",
  "hook": "câu mở màn ≤ 16 từ gây tò mò mạnh, đọc ~3 giây, không chào hỏi",
  "hook_stat": "con số ngắn hiện chữ to (vd '90%', '\\$1M'); CHỈ điền khi là số liệu thật có trong bài nguồn và người xem hiểu ngay ý nghĩa, nếu không để trống",
  "hook_label": "giải thích ≤ 6 từ",
  "intro": "lời chào + giới thiệu tập (~300 ký tự)",
  "sections": [
    {{"heading": "tên insight ngắn, ≤ 60 ký tự",
      "key_stat": "con số/cụm từ đắt giá nhất phần này (kiểu tiếng Anh: '\\$400M', '3x', '80%'), có thể trống",
      "key_label": "giải thích ≤ 6 từ",
      "narration": "lời giảng 4-7 câu (~450-700 ký tự): insight là gì, vì sao đúng, ví dụ, cách áp dụng",
      "visual_queries": ["4 từ khoá TIẾNG ANH tìm ảnh stock, 2-4 từ, mô tả VẬT/CẢNH CỤ THỂ nhìn thấy được và đúng chủ đề tài chính/công nghệ (vd 'revenue growth chart', 'business handshake contract', 'trader laptop charts'); tránh từ trừu tượng dễ ra ảnh lạc đề"],
      "source_ids": [id bài nguồn]}}
  ],
  "outro": "tổng kết 2-3 ý chính + mời đăng ký (~240 ký tự); KHÔNG nói câu không phải lời khuyên đầu tư, màn cuối đã hiện",
  "shorts": [số thứ tự (bắt đầu từ 0) của 2-3 section hay nhất để cắt video ngắn],
  "short_hooks": {{"số thứ tự section": "câu hook ≤ 12 từ đọc ~2 giây, là HIGHLIGHT đắt nhất của phần (con số sốc, nghịch lý, kết luận bất ngờ), CẤM mở bằng tên tác giả"}},
  "thumb_stat": "1 con số gây sốc làm nhân vật chính ảnh bìa (vd -$6T, 79%, $0), gần như bắt buộc",
  "thumb_text": "câu hỏi/lời hứa ≤ 24 ký tự, viết thường có dấu như câu nói, không IN HOA cả câu, nên kết bằng ? (vd Cú rũ hay sụp đổ?), không lặp y nguyên tiêu đề",
  "thumb_tag": "nhãn nổi ≤ 24 ký tự (vd CÙNG ĐỎ, đúng 1 thứ)", "thumb_kicker": "dòng nhỏ phía trên ≤ 30 ký tự, có thể trống (vd Cổ phiếu, vàng, crypto)"}}
Số section: 3 đến {max_sections}."""


def write_script(gem, cfg: dict, posts: list[dict]) -> dict:
    ic = cfg.get("insight") or {}
    listing = "\n\n".join(f"[{i}] @{p.get('handle', '')} ({p.get('author', '')})"
                          + (f", ghi chú của chủ kênh: {p['note']}" if p.get("note") else "")
                          + f":\n{p['text'][:3500]}" for i, p in enumerate(posts))
    system = SYSTEM.format(name=ic.get("name", "Smart Penguin Insights"), host_desc=ic.get("host_desc", "điềm đạm, sâu sắc, gần gũi"),
                           self_word=ic.get("self_word", "mình"), audience=ic.get("audience", "mọi người"))
    return V.llm_json(gem, cfg, system, PROMPT.format(posts=listing, minutes=ic.get("target_minutes", 7),
                                                      max_sections=ic.get("max_sections", 6)))


def tts_parts(gem, cfg, parts: list[str], max_chars=3600) -> list[bytes]:
    """Đọc nhiều đoạn bằng ít lượt nhất (gộp đến ~3.600 ký tự/lượt), rồi tự cắt lại từng đoạn."""
    out, batch = [], []

    def flush():
        if not batch:
            return
        pcm = V.tts_once(gem, cfg, "\n\n".join(batch))
        for a, b in V.split_points(pcm, batch):
            out.append(V.slice_pcm(pcm, a, b))
        batch.clear()
        if cfg["podcast"].get("tts_provider", "gemini") == "gemini":
            time.sleep(int(cfg["podcast"].get("tts_pause_seconds", 25)))
    for ptxt in parts:
        if batch and sum(map(len, batch)) + len(ptxt) > max_chars:
            flush()
        batch.append(ptxt)
    flush()
    return out


# ---------------------------------------------------------------------------
# 3. DỰNG VIDEO
# ---------------------------------------------------------------------------
def cook(out: Path, cfg: dict, gem, st: dict) -> dict:
    ic = cfg.get("insight") or {}
    vcfg = cfg.get("video") or {}
    V.BRAND.update(name=ic.get("brand", "SMART PENGUIN INSIGHTS").upper(), title_tag=ic.get("title_tag", "INSIGHT CRYPTO"),
                   outro_line=ic.get("outro_line", "Đăng ký kênh để nhận insight crypto mỗi tuần"),
                   cta_v=ic.get("cta_v", "Xem full trên YouTube · @smartpenguininsights"), thumb_tag="{week}",
                   tg_header="Video Insight: {week}", tag_prefix="insight")
    V.CAT_COLORS.setdefault("Insight", (123, 92, 255))
    posts = [p for p in st["posts"] if not p.get("used")][: int(ic.get("max_posts", 8))]
    log(f"② Viết kịch bản Insight từ {len(posts)} bài")
    plan = write_script(gem, cfg, posts)
    secs = [s for s in plan.get("sections", []) if s.get("narration")][: int(ic.get("max_sections", 6))]
    if not secs:
        raise RuntimeError("AI không trả về nội dung")
    theme = plan.get("theme") or "Insight crypto"
    hook = P.sanitize_script(plan.get("hook", ""))
    intro, outro = P.sanitize_script(plan.get("intro", "")), P.sanitize_script(plan.get("outro", ""))
    narr = [P.sanitize_script(s["narration"]) for s in secs]
    sh_idx = [i for i in plan.get("shorts", []) if isinstance(i, int) and 0 <= i < len(secs)][: int(ic.get("shorts", 3))]
    sh_raw = plan.get("short_hooks") or {}
    sh_lines = {i: P.sanitize_script(str(sh_raw.get(str(i)) or sh_raw.get(i) or "")) for i in sh_idx}

    # 1-2 lượt đọc cho cả tập
    parts = ([hook] if hook else []) + [intro] + narr + [outro] + [sh_lines[i] for i in sh_idx if sh_lines[i]]
    log(f"③ Đọc giọng ({sum(map(len, parts))} ký tự)")
    pcs = tts_parts(gem, cfg, parts)
    hook_pcm = pcs.pop(0) if hook else b""
    intro_pcm = pcs.pop(0)
    sec_pcm = [pcs.pop(0) for _ in narr]
    outro_pcm = pcs.pop(0)
    sh_pcm = {i: pcs.pop(0) for i in sh_idx if sh_lines[i] and pcs}

    now = datetime.now(P.VN_TZ)
    authors = []
    items = []
    for k, (s, pcm) in enumerate(zip(secs, sec_pcm)):
        srcs = [posts[i] for i in s.get("source_ids", []) if isinstance(i, int) and 0 <= i < len(posts)]
        handles = list(dict.fromkeys(f"@{p['handle']}" for p in srcs))
        authors += handles
        items.append({
            "headline": V.en_money(s.get("heading", "")), "key_stat": V.en_money(s.get("key_stat", "")),
            "key_label": V.en_money(s.get("key_label", "")), "narration": narr[k],
            "sub_text": V.en_money(narr[k]), "category": "Insight", "importance": 5, "tickers": [],
            "is_update": False, "date": now.isoformat(),
            "date_text": ("Nguồn: " + ", ".join(handles[:2])) if handles else theme,
            "visual_queries": s.get("visual_queries") or [], "visual_query": theme,
            "pcm": pcm, "speech_dur": len(pcm) / SR / 2, "hook": sh_lines.get(k, ""), "coin_chart": None,
            "sources": [{"name": "@" + p["handle"], "url": p["url"]} for p in srcs]})

    every = float(vcfg.get("image_seconds", 4.0))
    log("   🖼  Tìm ảnh minh hoạ")
    credits = []
    for k, it in enumerate(items):
        n = max(2, min(10, int(math.ceil((it["speech_dur"] + 0.6) / every))))
        it["imgs_h"] = V.find_images(it, "landscape", n)
        it["imgs_v"] = V.find_images(it, "portrait", n) if k in sh_idx else []
        credits += [c for _, c in it["imgs_h"] + it["imgs_v"]]
    intro_imgs = V.find_images({"visual_queries": [theme, "thinking strategy chess", "notebook planning desk"],
                                "category": "Dự án"}, "landscape", 4)
    credits += [c for _, c in intro_imgs]

    tmp = Path(tempfile.mkdtemp())
    rd = out / "insight" / "render"
    rd.mkdir(parents=True, exist_ok=True)
    tag = now.strftime("%Y%m%d-%H%M")
    title = V.en_money(plan.get("title") or theme)
    wl = f"Insight · {theme}"
    T = 0.6
    scenes = []
    if hook_pcm:
        hd = len(hook_pcm) / SR / 2 + 0.35
        scenes.append({"dur": hd, "pcm": hook_pcm + V.gap(0.35), "wipe": False,
                       "draw": V.scene_hook(V.en_money(hook), V.en_money(plan.get("hook_stat", "")),
                                            V.en_money(plan.get("hook_label", "")), hd, intro_imgs)})
    idur = len(intro_pcm) / SR / 2 + T
    scenes.append({"dur": idur, "pcm": intro_pcm + V.gap(T), "wipe": bool(hook_pcm),
                   "draw": V.scene_title(title, theme, cfg["insight"].get("host_name", "") or "", idur, intro_imgs)})
    marks = [(0, "Mở đầu")]
    tcur = sum(s_["dur"] for s_ in scenes)
    for k, it in enumerate(items, 1):
        a_ = it["pcm"] + V.gap(T)
        dur = len(a_) / SR / 2
        marks.append((tcur, it["headline"][:70]))
        scenes.append({"dur": dur, "pcm": a_, "draw": V.scene_story_h(it, k, len(items), wl, dur, it["imgs_h"], every)})
        tcur += dur
    marks.append((tcur, "Tổng kết"))
    o_ = outro_pcm + V.gap(2.5)
    scenes.append({"dur": len(o_) / SR / 2, "pcm": o_, "draw": V.scene_outro()})
    for sc in scenes:
        n = int(round(sc["dur"] * M.FPS))
        sc["pcm"] = (sc["pcm"] + V.gap(1))[: int(n / M.FPS * SR) * 2]
        sc["dur"] = n / M.FPS
    seed = int(now.strftime("%y%j"))
    total_s = sum(s_["dur"] for s_ in scenes)
    log(f"④ Dựng video dài ({total_s / 60:.1f} phút)")
    h_mp4 = M.render(scenes, 1920, 1080, rd / f"insight-{tag}-16x9.mp4", tmp, log=log,
                     watermark=V.watermark_layer(False),
                     music_pcm=MU.make_music(total_s + 1, seed) if vcfg.get("music", True) else None,
                     music_vol=float(vcfg.get("music_volume", 0.22)))

    v_files = []
    speed = float(vcfg.get("shorts_speed", 1.08))
    for n, k in enumerate(sh_idx, 1):
        it = dict(items[k])
        body = P._ffmpeg_pcm(["-f", "s16le", "-ar", str(SR), "-ac", "1"], it["pcm"], f"atempo={speed}")
        sents = [x for x in re.split(r"(?<=[.!?…])\s+", it["narration"]) if x.strip()]
        hk = sh_pcm.get(k, b"")
        budget = float(ic.get("shorts_max_seconds", 45)) - 2.6 - len(hk) / SR / 2 - 0.2
        if len(body) / SR / 2 > budget and len(sents) > 1:
            b_ = V.chunk_bounds({"pcm": body}, [s_.split() for s_ in sents], len(body) / SR / 2)
            keep = max(1, len([1 for a, b in b_ if b <= budget]))
            body = body[: int(b_[keep - 1][1] * SR) * 2]
            sents = sents[:keep]
        text = " ".join(sents)
        it["narration"] = ((sh_lines[k] + " ") if hk else "") + text
        it["sub_text"] = V.en_money(it["narration"])
        it["pcm"] = (hk + V.gap(0.15) if hk else b"") + body
        it["speech_dur"] = len(it["pcm"]) / SR / 2
        a_ = it["pcm"] + V.gap(0.4)
        dur = len(a_) / SR / 2
        vs = [{"dur": dur, "pcm": a_, "draw": V.scene_story_v(it, dur, wl, it["imgs_v"], every * 0.8), "wipe": False},
              {"dur": 2.2, "pcm": V.gap(2.2), "draw": V.scene_outro(vertical=True)}]
        for sc in vs:
            kk = int(round(sc["dur"] * M.FPS))
            sc["pcm"] = (sc["pcm"] + V.gap(1))[: int(kk / M.FPS * SR) * 2]
            sc["dur"] = kk / M.FPS
        tot = sum(s_["dur"] for s_ in vs)
        v = M.render(vs, 1080, 1920, rd / f"insight-short-{tag}-{n}.mp4", tmp, log=lambda *a: None,
                     watermark=V.watermark_layer(True),
                     music_pcm=MU.make_music(tot + 1, seed + n) if vcfg.get("music", True) else None,
                     music_vol=float(vcfg.get("music_volume", 0.22)) * 1.15)
        v_files.append((v, it))
        log(f"   ✓ Short {n}: {tot:.0f}s")

    thumb = rd / f"insight-thumb-{tag}.png"
    bg = items[0]["imgs_h"][0][0] if items[0].get("imgs_h") else (intro_imgs[0][0] if intro_imgs else None)
    V.make_thumbnail(V.en_money(plan.get("thumb_text") or theme), V.en_money(plan.get("thumb_stat", "")),
                     theme.upper(), bg).save(thumb)

    src_lines = "\n".join(f"• @{p['handle']}: {p['url']}" for p in posts)
    desc = (plan.get("description", "") + "\n\n" + V.youtube_chapters(marks)
            + "\n\nÝ tưởng tham khảo từ các bài viết (đã diễn giải lại):\n" + src_lines
            + "\n\nAgent build by @Trong0322 · Nội dung do AI tổng hợp, không phải lời khuyên đầu tư."
            + ("\n\nNguồn ảnh (giấy phép miễn phí): " + "; ".join(dict.fromkeys(credits)) if credits else ""))
    for p in posts:
        p["used"] = True
    st["force"] = False
    st["videos"].append({"date": now.isoformat(), "title": title, "posts": [p["url"] for p in posts]})
    return {"tag": tag, "title": title, "description": desc, "week": theme, "h": h_mp4,
            "shorts": v_files, "thumb": thumb}


STANDARD_TAG = "20261120-1915"   # video chuẩn Trọng duyệt 21/11: chất lượng từ đây trở lên


def worse(a: dict, b: dict) -> list:
    """Những điểm mà bản b thua bản a: tổng thấp hơn, hoặc một mục tụt từ 1 điểm trở lên."""
    out = []
    if float(b.get("score") or 0) < float(a.get("score") or 0):
        out.append(f"tổng {a.get('score')} → {b.get('score')}")
    for k, v in (a.get("scores") or {}).items():
        w = (b.get("scores") or {}).get(k)
        if w is not None and float(w) <= float(v) - 1:
            out.append(f"{k} {v} → {w}")
    return out


TARGET = 7.0   # Trọng: mọi mục (nhịp độ, phụ đề, dữ liệu, ảnh bìa, short...) phải đạt ít nhất 7/10


def below(rv: dict) -> list:
    """Các mục chấm dưới chuẩn TARGET, cộng điểm tổng dưới chuẩn và lỗi máy đo bố cục (Trọng 28/11)."""
    out = [f"{k} {v}" for k, v in (rv.get("scores") or {}).items() if float(v) < TARGET]
    if float(rv.get("score") or 0) < TARGET:
        out.append(f"tổng {rv.get('score')}")
    if rv.get("layout_serious"):
        out.append(f"máy đo bố cục còn {rv['layout_serious']} lỗi chữ đè/che/cắt")
    nx = rv.get("nguoi_xem") if isinstance(rv.get("nguoi_xem"), dict) else {}
    if nx and nx.get("dang_xem") is False:
        out.append("vai người xem: không đáng xem")
    return out


def quality_gate(src, tips, draft: dict, lab, res):
    """Trọng 23/11 ("sao chính còn thua bản nháp?") + 28/11 ("phải ép model nâng cao chất lượng sau mỗi video"):
    bản chính chấm lại (2 lần, lấy trung bình, kèm máy đo bố cục và vai người xem). Thua nháp hoặc còn mục dưới chuẩn
    thì bot sửa theo góp ý của chính bản đó, dựng lại, chấm lại; tối đa insight.fix_rounds vòng (mặc định 2).
    Chọn bản điểm cao nhất. Hết vòng vẫn chưa đạt thì báo rõ "CHƯA ĐẠT", không coi là bản xong."""
    import insight_lab as L
    import insight_render as R
    import insight_publish as PB
    import insight_improve as IM
    d = draft["review"]
    rv = PB.review_draft(lab, res, Path("render_out"), label="Bản chính")
    gate = [f"Nháp: {d.get('score')} · Bản chính: {rv.get('score')} (các lần chấm {rv.get('runs')})"]
    if not worse(d, rv) and not below(rv):
        gate.append(f"✅ ĐẠT: không thua bản nháp, mọi mục từ {TARGET} trở lên, máy đo bố cục sạch, người xem thấy đáng xem")
        return lab, res, rv, gate
    rounds = int((V.load_cfg().get("insight") or {}).get("fix_rounds", 0))
    best = (lab, res, rv)
    for k in range(1, rounds + 1):
        cur_rv = best[2]
        bad, low = worse(d, cur_rv), below(cur_rv)
        if not bad and not low:
            break
        why = (["thua nháp: " + "; ".join(bad)] if bad else []) + (["dưới chuẩn " + str(TARGET) + ": " + "; ".join(low)] if low else [])
        log(f"🚦 Chưa đạt ({' | '.join(why)}), bot sửa vòng {k}/{rounds}")
        gate.append(f"⚠️ Vòng {k}: chưa đạt: " + " | ".join(why))
        if k == 1:
            try:   # Trọng 24/11: xong lượt nào gửi lượt đó, không bắt chờ vòng sửa thêm
                PB.tg_video(Path(res["long"]), f"🎙 LƯỢT 2 XONG: bản CHÍNH, {rv.get('score', '?')} điểm (nháp {d.get('score', '?')}).\n"
                                               f"Chưa đạt ({' | '.join(why)[:300]}), bot đang sửa thêm rồi dựng lại, xong sẽ gửi.")
            except Exception as ex:
                log(f"   ! gửi bản chính lượt 2 lên Telegram lỗi: {ex}")
        try:
            cur = os.getenv("INSIGHT_SCRIPT", "").strip()
            base = json.loads(Path(cur).read_text(encoding="utf-8")) if cur else json.loads((best[0] / "plan.json").read_text(encoding="utf-8"))
            new, changes = IM.improve(base, cur_rv, locked=bool(cur))
            wd = Path(f"lab_sua{k}")
            wd.mkdir(exist_ok=True)
            fx = wd / f"kich-ban-sua-vong-{k + 1}.json"
            fx.write_text(json.dumps(new, ensure_ascii=False, indent=1), encoding="utf-8")
            os.environ["INSIGHT_SCRIPT"] = str(fx)
            lab2 = L.prepare(src, wd, notes=tips)
            res2 = R.render(lab2, Path(f"render_sua{k}"))
            rv2 = PB.review_draft(lab2, res2, Path(f"render_sua{k}"), label=f"Bản sửa vòng {k}")
            gate.append(f"Bản sửa vòng {k}: {rv2.get('score')} (các lần chấm {rv2.get('runs')}), {len(changes)} sửa")
            if float(rv2.get("score") or 0) > float(best[2].get("score") or 0):
                gate.append(f"➡️ Chọn bản sửa vòng {k}")
                best = (lab2, res2, rv2)
            else:
                gate.append(f"➡️ Vòng {k} không tốt hơn, giữ bản trước")
        except Exception as ex:
            log(f"   ! vòng sửa {k} lỗi: {str(ex)[:200]}")
            gate.append(f"! vòng sửa {k} lỗi: {str(ex)[:120]}")
            break
    lab, res, rv = best
    if worse(d, rv):
        gate.append("❗ Vẫn thua bản nháp sau khi sửa, Trọng nên chọn giữa 2 bản (cả 2 đều gửi kèm)")
    if below(rv):
        gate.append("⛔ CHƯA ĐẠT, chưa nên đăng: " + "; ".join(below(rv)) + " (lỗi khuôn dựng thì cần sửa code, xem góp ý)")
        rv["chua_dat"] = True
    else:
        gate.append("✅ ĐẠT sau khi sửa")
    return lab, res, rv, gate


def two_pass_draft(src, tips, ic) -> dict:
    """Lượt nháp: dựng giọng miễn phí, chấm, bot sửa hình, ghi kịch bản đã sửa cho lượt chính (INSIGHT_SCRIPT)."""
    import insight_lab as L
    import insight_render as R
    import insight_publish as PB
    import insight_improve as IM
    main_voice = os.getenv("INSIGHT_VOICE", "")
    approved = os.getenv("INSIGHT_SCRIPT", "").strip()
    dv = ic.get("draft_voice", "vieneu:Hải Đăng")
    log(f"══ LƯỢT 1 (nháp): giọng {dv} ══")
    os.environ["INSIGHT_VOICE"] = dv
    try:
        lab = L.prepare(src, Path("lab_nhap"), notes=tips)
        res = R.render(lab, Path("render_nhap"))
        rv = PB.review_draft(lab, res, Path("render_nhap"))
    finally:
        os.environ["INSIGHT_VOICE"] = main_voice
    # sửa trên kịch bản gốc (kịch bản duyệt còn giữ ô điền số {YTD:...}); AI tự viết thì lấy bản lượt 1
    base = json.loads(Path(approved).read_text(encoding="utf-8")) if approved else json.loads((lab / "plan.json").read_text(encoding="utf-8"))
    if not approved:
        base.setdefault("own_source", (json.loads((lab / "plan.json").read_text(encoding="utf-8"))).get("own_source"))
    new, changes = IM.improve(base, rv, locked=bool(approved))
    fixed = Path("lab_nhap") / "kich-ban-da-sua.json"
    fixed.write_text(json.dumps(new, ensure_ascii=False, indent=1), encoding="utf-8")
    # Trọng 24/11: "xong lượt nào gửi lượt đó trước": gửi bản nháp + điểm + bot sửa gì NGAY, không đợi bản chính dựng xong
    try:
        cuts = (rv or {}).get("can_sua") or []
        PB.tg_video(Path(res["long"]), f"🧪 LƯỢT 1 XONG: bản NHÁP (giọng {dv.split(':')[-1]}), {(rv or {}).get('score', '?')} điểm.\n"
                                       f"Bản chính (giọng {main_voice.split(':')[-1] or 'chính'}) đang dựng tiếp, xong sẽ gửi.")
        for k, sp in enumerate(res.get("shorts") or []):
            PB.tg_video(Path(sp["path"]), f"🧪 Short {k + 1} bản NHÁP")
        msg = ("🧪 BOT REVIEW BẢN NHÁP: các lỗi chính\n\n" + "\n\n".join(f"{i + 1}. {c}" for i, c in enumerate(cuts[:6]))
               + ("\n\n🛠 BOT ĐÃ SỬA CHO BẢN CHÍNH:\n" + "\n".join(changes) if changes else ""))
        for k in range(0, len(msg), 3800):
            PB.tg_text(msg[k:k + 3800])
    except Exception as ex:
        log(f"   ! gửi bản nháp lên Telegram lỗi: {ex}")
    os.environ["INSIGHT_SCRIPT"] = str(fixed)   # lượt chính dựng đúng lời đọc lượt 1 + hình đã sửa
    log(f"══ LƯỢT 2 (bản chính): giọng {main_voice or 'mặc định'}, {len(changes)} sửa hình ══")
    return {"long": str(res["long"]), "shorts": [str(s["path"]) for s in res.get("shorts") or []],
            "review": rv, "changes": changes, "voice": dv.split(":")[-1], "sent": True}


def produce_story(src, tips, ic: dict, out: Path) -> dict:
    """Video dài khuôn kể chuyện: viết kịch bản như cũ (insight_lab), story_long dựng hình + giọng, đăng như cũ.
    Khuôn mới chưa được Trọng duyệt nên mặc định KHÔNG tự đăng (insight.story_autopost: true để bật)."""
    import insight_lab as L
    import insight_publish as PB
    import story_long as SL
    had = os.environ.get("INSIGHT_SCRIPT_ONLY")
    os.environ["INSIGHT_SCRIPT_ONLY"] = "1"   # chỉ viết kịch bản, không đọc giọng 2 lần (story_long tự đọc từng câu)
    try:
        lab = L.prepare(src, Path("lab"), notes=tips)
    finally:
        if had is None:
            os.environ.pop("INSIGHT_SCRIPT_ONLY", None)
    plan = json.loads((lab / "plan.json").read_text(encoding="utf-8"))
    plan["posts"] = plan.get("posts") or ([plan["source_post"]] if plan.get("source_post") else [])
    lcta = P.nodash(str(ic.get("long_cta") or "")).strip()
    if lcta and lcta not in plan.get("outro", ""):
        plan["outro"] = (plan.get("outro", "").rstrip() + " " + lcta).strip()
    (lab / "plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=1), encoding="utf-8")
    res = SL.render(lab, Path("render_out"))
    auto = os.environ.get("SOCIAL_AUTOPOST")
    if not ic.get("story_autopost", False):
        os.environ["SOCIAL_AUTOPOST"] = "0"
    try:
        PB.publish(lab, res, Path("render_out"), data_dir=out)
    finally:
        if auto is None:
            os.environ.pop("SOCIAL_AUTOPOST", None)
        else:
            os.environ["SOCIAL_AUTOPOST"] = auto
    return res


def produce(out: Path, cfg: dict, st: dict, links: str = ""):
    """Quy trình chính thức (kiểu video 2): nguyên liệu → dựng Remotion → SEO + Release + Telegram → bot review."""
    import insight_lab as L
    import insight_render as R
    import insight_publish as PB
    ic = cfg.get("insight") or {}
    posts = [p for p in st["posts"] if not p.get("used")][: int(ic.get("max_posts", 8))]
    edu = os.getenv("INSIGHT_SCRIPT", "").strip()
    edu = bool(edu) and bool(json.loads(Path(edu).read_text(encoding="utf-8")).get("source_post"))
    if links.strip():
        src = links
    elif edu:   # video giáo dục tự viết (Trọng 22/11): chỉ cần kịch bản đã duyệt có "source_post", không cần link X
        src = ""
        posts = []
    elif posts:
        src = posts
    else:
        log("Không có link nào đang chờ.")
        return
    # Tự học (Trọng 21/11): bài học gom từ bot review (từ bản chuẩn 1915) + số liệu thật hằng tuần, xem insight_lessons.py
    import insight_lessons as LS
    tips = LS.tips_for_script(out)
    log(f"   Học từ review + số liệu thật: {len(tips)} bài học")
    draft = None
    # Trọng 04/12: khuôn hình kiểu Lóng cho video dài (story_long.py), nội dung vẫn viết như cũ.
    # Bật bằng insight.style: story. Lỗi giữa chừng thì tự quay về cách dựng cũ ngay bên dưới.
    if str(ic.get("style", "")).lower() == "story":
        try:
            res = produce_story(src, tips, ic, out)
            for p in st["posts"]:
                if (links.strip() and p.get("url") and p["url"].split("?")[0] in links) or (not links.strip() and p in posts):
                    p["used"] = True
            st["force"] = False
            st["videos"].append({"date": datetime.now(P.VN_TZ).isoformat(), "title": res["plan"].get("title", ""),
                                 "posts": [p.get("url") for p in res["plan"].get("posts", [])], "style": "story"})
            save_store(out, st)
            return
        except Exception as ex:
            log(f"   ! khuôn kể chuyện lỗi ({str(ex)[:300]}), quay về cách dựng cũ")
    # Trọng 22/11: quy trình 2 lượt. Lượt 1 dựng bằng giọng miễn phí (VieNeu Hải Đăng) → bot review → bot sửa hình
    # → lượt 2 dựng bằng giọng chính. Gửi Telegram cả 2 video để so sánh. Tắt bằng config insight.two_pass: false.
    if ic.get("two_pass", True) and os.getenv("INSIGHT_TWO_PASS", "1") != "0":
        try:
            draft = two_pass_draft(src, tips, ic)
        except Exception as ex:
            log(f"   ! lượt nháp lỗi ({str(ex)[:200]}), dựng thẳng bản chính")
            draft = None
    lab = L.prepare(src, Path("lab"), notes=tips)
    res = R.render(lab, Path("render_out"))
    rv, gate = None, None
    if draft and (draft.get("review") or {}).get("score"):
        lab, res, rv, gate = quality_gate(src, tips, draft, lab, res)
    PB.publish(lab, res, Path("render_out"), data_dir=out, draft=draft, rv=rv, gate=gate)
    for p in st["posts"]:
        if (links.strip() and p.get("url") and p["url"].split("?")[0] in links) or (not links.strip() and p in posts):
            p["used"] = True
    st["force"] = False
    st["videos"].append({"date": datetime.now(P.VN_TZ).isoformat(), "title": res["plan"].get("title", ""),
                         "posts": [p.get("url") for p in res["plan"].get("posts", [])]})
    save_store(out, st)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["inbox", "cook"])
    ap.add_argument("--out", default="public")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--links", default="", help="thêm link trực tiếp (cách nhau bởi dấu cách)")
    ap.add_argument("--voice-provider", default="", help="gemini | vieneu")
    ap.add_argument("--voice-name", default="")
    args = ap.parse_args()
    out = Path(args.out)
    cfg = V.load_cfg()
    if not (cfg.get("insight") or {}).get("enabled", True):
        log("Trạm Insight đang tắt trong sources.yaml")
        return
    if args.mode == "inbox":
        st = inbox(out, cfg, args.links)
        go = should_cook(st, cfg, args.force)
        log(f"   Cook hôm nay: {'CÓ' if go else 'chưa'}")
        if os.getenv("GITHUB_OUTPUT"):
            with open(os.environ["GITHUB_OUTPUT"], "a") as f:
                f.write(f"cook={'true' if go else 'false'}\n")
        return
    st = load_store(out)
    if not should_cook(st, cfg, True if args.force else st.get("force", False)) and not args.force:
        if not [p for p in st["posts"] if not p.get("used")]:
            log("Không có link nào đang chờ.")
            return
    produce(out, cfg, st, args.links)
    log("✓ Xong video Insight!")


if __name__ == "__main__":
    main()
