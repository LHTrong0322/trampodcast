"""prompt_review.py: bước TỰ SOÁT VÀ NÂNG CẤP prompt trước khi gửi (Trọng chốt 19/12).

Trọng 19/12: "nghĩ xong promt thì thêm bước review kĩ để tìm cách nâng cấp nó lên rồi mới gửi".
Mọi prompt vẽ hình (Google Flow, Codex, ai_image) và mọi câu gửi đọc giọng (Gemini TTS) phải qua bước này.
Bước này chạy bằng luật trong code + AI đang làm việc tự đọc lại theo CHECKLIST, KHÔNG gọi Gemini, không tốn lượt key.

Hai lớp:
1. AI (Claude, AG) viết prompt tay (vd prompt Flow): viết nháp, đọc lại theo CHECKLIST bên dưới, viết lại cho tốt hơn,
   rồi chạy lệnh dưới đây. Lệnh tự sửa những chỗ sửa được, in cảnh báo những chỗ phải sửa tay, ghi log trước/sau.
   Nâng cấp nằm ở prompt, KHÔNG ở số lần vẽ: Flow mỗi prompt vẽ đúng 1 ảnh (Trọng 19/12, tiết kiệm credit Flow).
2. Code tự sinh prompt (draw_cast.codex_draw, ai_image.generate): gọi upgrade_image() ngay trước khi gửi.
   Tắt khi cần: PROMPT_REVIEW=0.

Lệnh:
  python prompt_review.py hinh "<prompt>" [--kind prop|person|set|thumb] [--body "soft mint green"]
                                          [--currency VND|USD] [--tool flow] [--tag <tên video>]
                                          [--ban-dau "<bản viết lần đầu>"] [--nang-cap "điểm 1; điểm 2; điểm 3"]
      Google Flow (--tool flow): <prompt> là bản ĐÃ deep thinking; ghi bản đầu và các điểm nâng cấp để log có trước/sau.
  python prompt_review.py giong "<câu đọc>" [--style "<lời dặn giọng>"] [--tag <tên video>]
  python prompt_review.py file <prompts.json> [--tag <tên video>]
      prompts.json: [{"id": "...", "loai": "hinh"|"giong", "prompt": "...", "kind": "...", "body": "...", ...}]
In bản đã nâng cấp (dán bản này vào Flow), ghi log vào qc/prompt-log/<tag>.jsonl.
Mã thoát 1 nếu còn cảnh báo phải sửa tay (sửa rồi chạy lại, hoặc ghi lý do giữ nguyên vào log/PHOI-HOP).
"""
from __future__ import annotations

import json
import os
import re
import sys
import time
from dataclasses import dataclass, field, asdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LOG_DIR = ROOT / "qc" / "prompt-log"

# Câu hỏi AI tự hỏi khi đọc lại prompt của mình (in ra cùng kết quả để AG, Claude app, Claude Code cùng một chuẩn).
CHECKLIST = {
    "hinh": [
        "DEEP THINKING (mọi prompt Flow, không riêng penguin): bản viết lần đầu không phải bản gửi; đã ghi ít nhất 3 điểm nâng cấp và viết lại chưa?",
        "Chủ thể, hành động, biểu cảm khớp nghĩa câu chưa; bố cục, góc nhìn, ánh sáng, tông màu đã chọn có chủ ý chưa?",
        "Đúng cảnh trong kịch bản chưa: đúng người, vật, logo, bối cảnh của câu đang đọc (không món na ná)?",
        "Đúng style bản thử 1: vector 2D phẳng, viền đen đều, penguin Pudgy (đầu vòm tròn, mặt trắng, mắt chấm xa nhau, má hồng, mỏ cam)?",
        "Penguin nhiều màu: nhân vật mới có màu thân riêng, ghi rõ 'BODY FEATHER COLOR <màu> (not black, not navy)', mọi dáng của 1 người cùng 1 màu?",
        "Nhân vật nhất quán giữa các cảnh: cùng màu thân, cùng món đặc trưng (mũ, kính...), có đính kèm ảnh mẫu (pudgy_nft_ref.png hoặc dáng cũ)?",
        "Tiền đúng bối cảnh: chuyện ở Việt Nam thì tiền polymer VND (500k, 200k), chuyện Mỹ thì đô; luôn ghi rõ loại tiền?",
        "Không chữ lạ: 'No text, no letters, no numbers, no watermark'; chữ cần hiện để Remotion vẽ, không để AI viết?",
        "Bố cục rõ ở khung nhỏ: 1 chủ thể chính, ở giữa, dáng to rõ, nền sạch (đạo cụ, nhân vật: nền trắng trơn hoặc trong suốt)?",
        "Có chữ mơ hồ (beautiful, nice, high quality, something...) thì đổi thành chi tiết cụ thể: chất liệu, màu, dáng, biểu cảm, góc nhìn?",
        "Đã thử nghĩ 1 cách viết tốt hơn chưa (thêm chi tiết kể chuyện, biểu cảm khớp nghĩa câu, đạo cụ nói lên ý) rồi mới chốt?",
        "Flow: số ảnh mỗi lượt đang là 1 chưa (Outputs per prompt = 1)? Mỗi prompt bấm vẽ đúng 1 lần, không vẽ đôi để so (Trọng 19/12).",
    ],
    "giong": [
        "Lời dặn giọng (phong cách, tốc độ, cảm xúc) nằm ở style, KHÔNG lẫn vào câu đọc (không ngoặc, không 'Director', không 'đọc chậm')?",
        "Câu đọc khớp từng chữ bản Trọng duyệt; chỉ sửa dấu câu, không đổi chữ khi chưa hỏi Trọng?",
        "Không chữ nước ngoài lạ ngoài thuật ngữ crypto quen (buyback, unlock, revenue, tokenomics, FDV, DCA, TVL...)?",
        "Câu không quá dài (Gemini hay vấp câu trên 45 từ); tên phần không đọc một mình (bật group_headings)?",
        "Không giọng phòng thủ (ví dụ minh hoạ, không đảm bảo), không dấu gạch dài?",
    ],
}

DASH = re.compile(r"\s*[\u2012\u2013\u2014\u2015]\s*")
PENGUIN = re.compile(r"\b(penguins?|pudgy|mascot)\b", re.I)
REF_LOCK = re.compile(r"EXACTLY the same|Keep the character|same character as the (attached|reference)", re.I)
COLOR = re.compile(r"(?:BODY FEATHER COLOR|body colou?r|feather colou?r)\s*:?\s*([a-z][a-z \-]{2,40})", re.I)
DARK = re.compile(r"\b(black|navy|dark blue)\b", re.I)
PUDGY_ANCHOR_RX = re.compile(r"pudgy|dot eyes|white face", re.I)
MONEY = re.compile(r"\b(money|cash|banknotes?|bank ?notes?|paper bills|bills|wad|stack of notes|salary envelope)\b", re.I)
CURRENCY = re.compile(r"\b(dong|vnd|vietnamese|dollars?|usd|us bills|yen|euros?|yuan|polymer)\b|\$", re.I)
USD = re.compile(r"\b(dollars?|usd|greenbacks?)\b|\$", re.I)
NO_TEXT = re.compile(r"\bno text\b|\bwithout (any )?text\b", re.I)
WANTS_TEXT = re.compile(r"text (that )?reads|the words? ['\"]|written ['\"]|labell?ed ['\"]|sign (that )?says|headline ['\"]", re.I)
SUBJECT = re.compile(r"\b(ONE|single|centered|centred)\b", re.I)
BG = re.compile(r"transparent|plain (pure )?(white )?background|white background|no background|isolated|no scene", re.I)
EMPTY_SET = re.compile(r"no characters|no people|empty", re.I)
STYLE_CLASH = re.compile(r"\b(photo-?realistic|photograph(ic)?|realistic|3d render(ed)?|cinematic lighting|octane|"
                         r"hyper-?detailed|unreal engine|blender)\b", re.I)
VAGUE = re.compile(r"\b(beautiful|nice|good[- ]looking|high quality|amazing|stunning|awesome|etc\.?|some kind of|something)\b", re.I)

PUDGY_ANCHOR = ("Pudgy Penguin style: smooth round dome head, big white face patch, small black dot eyes set wide apart, "
                "soft pink cheeks, tiny orange beak, thick even black outline, flat 2D vector colors.")
CURRENCY_CLAUSE = {
    "VND": "Any money shown is Vietnamese dong polymer banknotes (cyan-blue 500,000 and reddish-brown 200,000 VND notes), "
           "no US dollars, no foreign-looking bills.",
    "USD": "Any money shown is green US dollar bills.",
}
NO_TEXT_CLAUSE = "No text, no letters, no numbers, no watermark."
SUBJECT_CLAUSE = "ONE clear main subject, centered, bold simple silhouette that still reads at small size."

# Giọng: chữ nước ngoài quen trong kênh (Trọng 19/12 và luật từ ngữ mục 3). Viết thường.
VOICE_OK = {
    "buyback", "connector", "economy", "flex", "flycam", "wifi", "freeter", "logistics", "japanification", "gen", "unlock", "revenue", "tokenomics", "fdv", "dca", "tvl", "vc", "etf", "ai", "ipo", "crypto", "bitcoin",
    "ethereum", "insider", "retail", "token", "tokens", "coin", "altcoin", "memecoin", "stablecoin", "defi", "nft",
    "chip", "chips", "startup", "marketing", "online", "website", "app", "video", "youtube", "tiktok", "facebook",
    "telegram", "smart", "penguin", "penguins", "insights", "pudgy", "like", "subscribe", "ok", "oke", "cpu", "gpu",
    "cuda", "gaming", "data", "center", "server", "hedge", "fund", "index", "staking", "airdrop", "wallet", "layer",
    "mindset", "deal", "trend", "check", "list", "top", "fomo", "fud", "hodl", "shark", "short", "long", "trader",
    "trading", "holder", "whale", "freelancer", "freelance", "shipper", "grab", "voucher", "sale", "combo", "kpi",
    "email", "web", "lab", "viral", "golf", "podcast", "livestream", "ceo", "cfo", "fed", "cpi", "gdp", "usd", "vnd", "s&p", "nasdaq", "dow", "game", "games", "chatbot", "robot",
    "hack", "hacker", "holders", "user", "cash", "binance", "bybit", "scex",
}
INSTR = re.compile(r"[\[\]{}]|\((?:[^()]*\b(?:đọc|giọng|nhấn|ngừng|pause|read|tone|voice)\b[^()]*)\)|"
                   r"\b(director'?s? notes?|audio profile|read (this|all|slowly)|speak(ing)? (slowly|fast)|"
                   r"giọng\s*:|đọc chậm|đọc nhanh|nhấn mạnh vào)\b", re.I)
HEADING = re.compile(r"^(phần|chương)\s[^:.!?]{1,25}:", re.I)
WORD = re.compile(r"[A-Za-zÀ-ỹ&]+")
VN_FINAL_OK = re.compile(r"(c|ch|m|n|ng|nh|p|t|[aeiouy])$", re.I)


@dataclass
class Review:
    kind: str
    before: str
    after: str
    fixes: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    @property
    def score_before(self) -> int:
        return max(0, 10 - len(self.fixes) - len(self.warnings))

    @property
    def score_after(self) -> int:
        return max(0, 10 - len(self.warnings))

    def as_dict(self) -> dict:
        d = asdict(self)
        d.update(score_before=self.score_before, score_after=self.score_after)
        return d


def enabled() -> bool:
    return os.getenv("PROMPT_REVIEW", "1") != "0"


def _found(rx: re.Pattern, text: str) -> str | None:
    """Có nhắc tới (bỏ qua chỗ phủ định kiểu 'NOT a realistic human', 'no photo')."""
    for m in rx.finditer(text):
        before = text[max(0, m.start() - 8):m.start()].lower()
        if re.search(r"\b(not|no|non|never|avoid)\W*(an?\W+)?$", before):
            continue
        return m.group(0)
    return None


def _norm_kind(kind: str | None, text: str) -> str:
    k = (kind or "").lower().rstrip("s")
    k = {"bg": "set", "wide": "set", "cameo": "person", "character": "person", "char": "person"}.get(k, k)
    if k in ("prop", "person", "set", "thumb", "news"):
        return k
    return "image"   # chưa ghi loại: không tự thêm nền trắng/bố cục (có thể là cảnh có phông), chỉ soát nhân vật, tiền, chữ


def _add(text: str, clause: str) -> str:
    text = text.rstrip()
    if text and text[-1] not in ".!?":
        text += "."
    return f"{text} {clause}".strip()


def review_image(prompt: str, ctx: dict | None = None) -> Review:
    """Soát 1 prompt vẽ hình. ctx: kind (prop|person|set|thumb|news), body (màu thân), currency (VND|USD),
    tool ("flow": nền trắng trơn để tách nền; mặc định nền trong suốt), allow_dark (cho phép thân đen/xanh đen),
    locked (vẽ theo ảnh mẫu nhân vật có sẵn, vd linh vật: không chêm màu thân hay nét Pudgy)."""
    ctx = ctx or {}
    r = Review("hinh", prompt, prompt)
    p = prompt
    if DASH.search(p):
        p = DASH.sub(", ", p)
        r.fixes.append("bỏ dấu gạch dài (luật cứng)")
    squeezed = re.sub(r"[ \t]+", " ", re.sub(r"\s*\n\s*", " ", p)).strip()
    if squeezed != p.strip():
        p = squeezed
    kind = _norm_kind(ctx.get("kind"), p)
    locked = bool(REF_LOCK.search(p) or ctx.get("locked"))   # giữ y hệt ảnh mẫu (linh vật, dáng cũ): không chêm màu hay nét khác vào
    # Loại đã ghi rõ (prop, set...) thì tin loại đó: style vector nhắc "Pudgy Penguins NFT art" nhưng vẽ đồ vật.
    is_char = kind == "person" or (kind == "image" and bool(_found(PENGUIN, p)))

    if is_char and not locked:
        need_anchor = not PUDGY_ANCHOR_RX.search(p)   # xét trước khi chêm màu (câu màu có chữ "white face")
        m = COLOR.search(p)
        if not m:
            if ctx.get("body"):
                p = _add(p, f"BODY FEATHER COLOR {ctx['body']} (not black, not navy), white face.")
                r.fixes.append(f"thêm màu thân {ctx['body']} (penguin nhiều màu)")
            else:
                r.warnings.append("nhân vật penguin chưa ghi màu thân: thêm 'BODY FEATHER COLOR <màu> (not black, not navy)', "
                                  "mọi dáng của 1 người cùng 1 màu (draw_cast.body_color)")
        elif DARK.search(m.group(1)) and not re.search(r"not black|not navy", p[m.start():m.start() + 120], re.I) \
                and not ctx.get("allow_dark"):
            r.warnings.append(f"màu thân '{m.group(1).strip()}' là đen/xanh đen: mỗi video tối đa 1 con thân đen, nhân vật mới chọn màu khác")
        if need_anchor:
            p = _add(p, PUDGY_ANCHOR)
            r.fixes.append("thêm nét nhận diện Pudgy (đầu vòm, mặt trắng, mắt chấm, má hồng, viền đen đều)")

    if _found(MONEY, p):
        cur = (ctx.get("currency") or "").upper()
        if cur == "VND" and USD.search(p):
            r.warnings.append("chuyện ở Việt Nam mà prompt có tiền đô: đổi sang tiền polymer VND")
        elif not CURRENCY.search(p):
            if cur in CURRENCY_CLAUSE:
                p = _add(p, CURRENCY_CLAUSE[cur])
                r.fixes.append(f"ghi rõ loại tiền {cur}")
            else:
                r.warnings.append("có tiền mà chưa ghi loại tiền: chuyện Việt thì tiền polymer VND, chuyện Mỹ thì đô (--currency)")

    if WANTS_TEXT.search(p):
        r.warnings.append("prompt nhờ AI viết chữ: AI hay viết chữ méo, để chữ cho Remotion vẽ trên hình")
    elif kind != "thumb" and not NO_TEXT.search(p):
        p = _add(p, NO_TEXT_CLAUSE)
        r.fixes.append("thêm 'không chữ, không số, không watermark'")

    if kind in ("prop", "person") and not locked:
        if not SUBJECT.search(p):
            p = _add(p, SUBJECT_CLAUSE)
            r.fixes.append("thêm bố cục 1 chủ thể ở giữa, rõ ở khung nhỏ")
        if not BG.search(p):
            bg = ("Plain pure white background, no shadow, no scene." if ctx.get("tool") == "flow"
                  else "TRANSPARENT background, no ground shadow, no scene.")
            p = _add(p, bg)
            r.fixes.append("thêm nền sạch để tách nền")
    if kind == "set" and not EMPTY_SET.search(p):
        p = _add(p, "No characters, no people, the floor area left empty.")
        r.fixes.append("phông để trống chỗ cho nhân vật đứng")

    clash = _found(STYLE_CLASH, p)
    if clash and kind != "news":
        r.warnings.append(f"'{clash}' lệch style bản thử 1 (vector 2D phẳng): bỏ hoặc đổi thành flat 2D vector")
    vague = _found(VAGUE, p)
    if vague:
        r.warnings.append(f"chữ mơ hồ '{vague}': thay bằng chi tiết cụ thể (màu, chất liệu, dáng, biểu cảm, góc nhìn)")
    if len(p) > 1800:
        r.warnings.append(f"prompt dài {len(p)} ký tự: Cloudflare cắt ở 2000, gom ý cho gọn")
    if len(prompt.strip()) < 60:
        r.warnings.append("prompt quá ngắn: thêm chủ thể, hành động, biểu cảm, bối cảnh, góc nhìn")
    r.after = p
    return r


def _foreign(word: str) -> bool:
    w = word.lower()
    if w in VOICE_OK or not w.isascii() or len(w) < 3:
        return False
    if word[0].isupper():   # tên riêng (Trump, Nvidia, Anthropic) để nguyên
        return False
    if re.search(r"[fjwz]", w) or re.search(r"(ll|ss|tt|pp|ff|ck|sh|th|tion|ing)$", w):
        return True
    return not VN_FINAL_OK.search(w)


def review_voice(text: str, style: str | None = None, ctx: dict | None = None) -> Review:
    """Soát 1 câu gửi đọc giọng. Chỉ tự sửa dấu câu (không đổi chữ Trọng đã duyệt), còn lại báo cảnh báo."""
    ctx = ctx or {}
    r = Review("giong", text, text)
    t = text
    if DASH.search(t):
        t = DASH.sub(", ", t)
        r.fixes.append("dấu gạch dài thành dấu phẩy")
    squeezed = " ".join(t.split())
    if squeezed != t:
        t = squeezed
    m = INSTR.search(t)
    if m:
        r.warnings.append(f"lời dặn lẫn trong câu đọc ('{m.group(0)}'): chuyển sang style (speechMetadata), câu đọc chỉ có chữ để đọc")
    odd = sorted({w for w in WORD.findall(t) if _foreign(w)})
    if odd:
        r.warnings.append("chữ nước ngoài lạ: " + ", ".join(odd[:6]) + " (đổi sang tiếng Việt, hoặc thêm vào VOICE_OK nếu là thuật ngữ quen)")
    n = len(t.split())
    if n > 45:
        r.warnings.append(f"câu dài {n} từ: Gemini hay vấp, tách câu khi viết kịch bản (hỏi Trọng nếu phải đổi chữ đã duyệt)")
    if HEADING.search(t) and n <= 12 and not ctx.get("keep_with_next"):
        r.warnings.append("tên phần có dấu hai chấm đọc một mình hay bị đọc thừa: bật \"group_headings\" trong kịch bản")
    try:
        import video_lint
        r.warnings += video_lint.hedge_issues([t])
    except Exception:
        pass
    if style:
        if style.strip()[:30].lower() in t.lower():
            r.warnings.append("câu đọc chứa lời dặn giọng: tách style ra khỏi text")
        if len(style) > 800:
            r.warnings.append(f"lời dặn giọng dài {len(style)} ký tự: Gemini dễ đọc to lời dặn, rút gọn")
    r.after = t
    return r


def log(reviews: list[Review], tag: str = "", path: Path | None = None, extra: dict | None = None) -> Path | None:
    """Ghi trước/sau để Trọng xem lại: qc/prompt-log/<tag>.jsonl (mặc định theo ngày)."""
    path = path or LOG_DIR / f"{re.sub(r'[^A-Za-z0-9_.-]+', '-', tag) or time.strftime('%Y-%m-%d')}.jsonl"
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as f:
            for rv in reviews:
                f.write(json.dumps({"at": time.strftime("%Y-%m-%d %H:%M"), "tag": tag, **(extra or {}), **rv.as_dict()},
                                   ensure_ascii=False) + "\n")
        return path
    except Exception:
        return None


def upgrade_image(prompt: str, ctx: dict | None = None, logfile: Path | None = None, tag: str = "") -> str:
    """Code gọi ngay trước khi gửi prompt vẽ. Không bao giờ làm hỏng lượt vẽ: lỗi thì trả prompt cũ."""
    if not enabled():
        return prompt
    try:
        rv = review_image(prompt, ctx)
    except Exception as ex:
        print(f"   ! soát prompt lỗi, giữ prompt cũ: {str(ex)[:120]}", flush=True)
        return prompt
    if rv.fixes or rv.warnings:
        print(f"   soát prompt {tag or ''}: {rv.score_before} -> {rv.score_after}/10; sửa: {'; '.join(rv.fixes) or 'không'}"
              + (f"; còn: {'; '.join(rv.warnings)}" if rv.warnings else ""), flush=True)
    if logfile is not None:
        log([rv], tag, logfile)
    return rv.after


def voice_warnings(lines: list[dict], style: str | None = None) -> list[str]:
    """board_long check: cảnh báo cho từng câu đọc (không chặn dựng)."""
    out = []
    for i, ln in enumerate(lines, 1):
        rv = review_voice(str(ln.get("text", "")), style, ln)
        out += [f"câu {i} ({str(ln.get('text', ''))[:50]!r}): {w}" for w in rv.warnings]
    return out


def _print(rv: Review, show_checklist: bool) -> None:
    print(f"[{rv.kind}] điểm {rv.score_before} -> {rv.score_after}/10")
    for x in rv.fixes:
        print("  ĐÃ SỬA:", x)
    for x in rv.warnings:
        print("  CẦN SỬA TAY:", x)
    print("  BẢN GỬI ĐI:\n" + rv.after)
    if show_checklist:
        print("  TỰ HỎI LẠI TRƯỚC KHI GỬI:")
        for q in CHECKLIST[rv.kind]:
            print("   -", q)


def main(argv: list[str]) -> int:
    if len(argv) < 2 or argv[0] not in ("hinh", "giong", "file"):
        print(__doc__)
        return 2
    opts, rest, i = {}, [], 1
    while i < len(argv):
        if argv[i].startswith("--") and i + 1 < len(argv):
            opts[argv[i][2:].replace("-", "_")] = argv[i + 1]
            i += 2
        else:
            rest.append(argv[i])
            i += 1
    tag = opts.pop("tag", "")
    extra = {k: opts.pop(k) for k in ("ban_dau", "nang_cap") if k in opts}
    if argv[0] == "file":
        items = json.loads(Path(rest[0]).read_text(encoding="utf-8"))
        revs = []
        for it in items:
            if it.get("loai", "hinh") == "giong":
                rv = review_voice(it.get("text") or it.get("prompt", ""), it.get("style"), it)
            else:
                rv = review_image(it.get("prompt", ""), it)
            print(f"== {it.get('id', len(revs) + 1)}")
            _print(rv, False)
            revs.append(rv)
        print("TỰ HỎI LẠI TRƯỚC KHI GỬI:")
        for k in sorted({r.kind for r in revs}):
            for q in CHECKLIST[k]:
                print("  -", q)
    else:
        text = " ".join(rest)
        rv = review_image(text, opts) if argv[0] == "hinh" else review_voice(text, opts.get("style"), opts)
        if argv[0] == "hinh" and opts.get("tool") == "flow" and len([x for x in extra.get("nang_cap", "").split(";") if x.strip()]) < 3:
            rv.warnings.append("Flow: chưa ghi đủ 3 điểm nâng cấp deep thinking (--nang-cap \"điểm 1; điểm 2; điểm 3\", --ban-dau \"<bản đầu>\")")
        _print(rv, True)
        revs = [rv]
    p = log(revs, tag, extra=extra)
    if p:
        print("Log trước/sau:", p.relative_to(ROOT) if p.is_relative_to(ROOT) else p)
    return 1 if any(r.warnings for r in revs) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
