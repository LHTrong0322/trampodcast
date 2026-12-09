"""Trọng 04/12: máy TỰ ghép cảnh kiểu Lóng từ kịch bản đối thoại của bot tin nóng.

Trọng chốt: kịch bản + nội dung giữ đúng cách bot tin nóng viết (khuôn đối thoại 8 câu: skit, teach, bignum, versus, end,
bản Trọng duyệt trên Telegram), chỉ phần HÌNH mượn vibe kênh Lóng (bộ đồ nghề assets/kit, story.py).
File này đổi kịch bản đối thoại (format "dialogue") thành kịch bản kể chuyện (kind "story") mà không đụng 1 chữ lời thoại:
    - mỗi câu giữ nguyên người nói (FOMO đọc giọng FOMO, Smart Penguin giọng Ludo)
    - skit/teach: phông + nhân vật đúng tư thế bot chọn + đạo cụ bật ra đúng lúc nói tới từ khoá
    - bignum: bảng số to, rồi cảnh người khác phản ứng
    - versus: màn hình chia đôi 2 phía
    - tranh chèn của bot (market_crash, liquidation...) đổi thành cảnh ghép từ bộ đồ nghề, bật ở đúng cụm "at"
    - cuối video: cảnh kêu gọi like + đăng ký có giá trị (cta_line)
Chỉ dùng món ĐÃ có trong bộ, nên không bao giờ phải vẽ thêm khi dựng.

    python story_auto.py kịch_bản_đối_thoại.json ra_story.json
"""
from __future__ import annotations

import json
import re
import sys
import zlib
from pathlib import Path

import dialogue as D
import story as S

# từ khoá trong lời thoại (chữ thường, khớp trọn từ) -> đạo cụ trong bộ đồ nghề. Từ khoá dài, cụ thể đứng trước.
PROPS = [
    ("máy tính lượng tử", "quantum_computer"), ("lượng tử", "quantum_computer"),
    ("bitcoin", "btc_coin"), ("btc", "btc_coin"), ("ethereum", "eth_coin"), ("eth", "eth_coin"),
    ("bẻ khoá", "lock"), ("mã hoá", "lock"), ("bảo mật", "shield"), ("chống", "shield"), ("an toàn", "shield"),
    ("thanh lý", "fire"), ("quét sạch", "fire"), ("cháy", "fire"), ("đòn bẩy", "fire"),
    ("mồi", "mouse_trap"), ("bẫy", "mouse_trap"), ("lừa đảo", "mouse_trap"), ("vay", "money_bag"),
    ("ngân hàng", "bank_building"), ("chính phủ", "central_bank"), ("fed", "central_bank"), ("lãi suất", "central_bank"),
    ("cảnh báo", "megaphone"), ("fud", "megaphone"), ("tin đồn", "megaphone"),
    ("nguyên nhân", "magnifier"), ("gốc rễ", "magnifier"), ("tìm hiểu", "magnifier"),
    ("đám đông", "crowd_panic"), ("cá voi", "whale"), ("etf", "etf_basket"), ("vàng", "gold_bars"),
    ("chip", "ai_chip"), ("robot", "robot"), ("dầu", "oil_barrel"), ("tiết kiệm", "piggy_bank"),
    ("kiên nhẫn", "hourglass"), ("dài hạn", "hourglass"), ("phân bổ", "pie_chart"), ("rủi ro", "warning_sign"),
    ("bong bóng", "bubble"), ("hacker", "hacker_mask"), ("hack", "hacker_mask"), ("trộm", "hacker_mask"),
    ("lòng đất", "tombstone"), ("về 0", "tombstone"), ("bảng giá", "phone_down"),
    ("nhà phát triển", "laptop_chart"), ("developer", "laptop_chart"), ("in tiền", "money_printer"),
    ("cổ phiếu", "stock_certificate"), ("altcoin", "coin_stack"), ("bài học", "lightbulb"), ("ví", "wallet"),
    ("mua đuổi", "shopping_cart"), ("lao dốc", "candles_down"), ("bán tháo", "candles_down"), ("sập", "candles_down"),
    ("giảm", "candles_down"), ("đỏ", "candles_down"), ("tăng", "candles_up"), ("bật", "candles_up"),
    ("gấu", "bear"), ("bò", "bull"), ("tên lửa", "rocket"), ("đô", "dollar_stack"),
]
# từ khoá -> phông (khi bot không chọn phông riêng)
SETS = [
    ("ngân hàng", "bank_hall"), ("chính phủ", "fed_hall"), ("fed", "fed_hall"), ("lãi suất", "fed_hall"),
    ("cảnh báo", "news_desk"), ("nhà phát triển", "office"), ("developer", "office"), ("công ty", "office"),
    ("lượng tử", "city_night"), ("thị trường", "trading_floor"), ("sàn", "trading_floor"), ("giá", "trading_floor"),
    ("kiên nhẫn", "park"), ("dài hạn", "park"), ("tui", "home"), ("ví", "home"),
]
# tranh chèn trong kho của bot (assets/cast/insert) -> cảnh ghép từ bộ đồ nghề: (phông, [đạo cụ])
INSERTS = {
    "market_crash": ("trading_floor", ["candles_down", "crowd_panic"]), "moon_rocket": ("city_night", ["rocket", "moon"]),
    "whale": ("beach", ["whale"]), "bank": ("bank_hall", ["safe", "dollar_stack"]),
    "bull_run": ("trading_floor", ["candles_up", "bull"]), "bear_market": ("trading_floor", ["candles_down", "bear"]),
    "fomo_crowd": ("street", ["shopping_cart", "crowd_cheer"]), "rekt": ("trade_night", ["piggy_broken", "skull"]),
    "liquidation": ("trade_night", ["fire", "candles_down"]), "hacker": ("city_night", ["hacker_mask", "wallet"]),
    "regulator": ("fed_hall", ["megaphone", "scale"]), "wall_street": ("street", ["stock_certificate", "bank_building"]),
    "mining": ("office", ["ai_chip", "btc_coin"]), "money_printer": ("fed_hall", ["money_printer", "dollar_stack"]),
    "stablecoin_vault": ("bank_hall", ["shield", "safe"]), "airdrop": ("park", ["gift_box", "coin_stack"]),
    "scam_warning": ("street", ["mouse_trap", "warning_sign"]), "diamond_hands": ("home", ["hourglass", "btc_coin"]),
    "breaking_news": ("news_desk", ["newspaper", "megaphone"]), "fear_greed": ("trading_floor", ["scale", "crowd_panic"]),
    "compound_snowball": ("park", ["snowball", "money_tree"]), "omaha_house": ("street", ["house"]),
    "rat_poison": ("home", ["poison_bottle", "btc_coin"]), "thank_you": ("studio", ["heart"]),
    "berkshire_rise": ("trading_floor", ["candles_up"]), "memorial": ("wood_room", ["heart", "books"]),
    "money_mountain": ("bank_hall", ["gold_bars", "coin_stack"]), "legacy": ("wood_room", ["books", "heart"]),
}
DROP = re.compile(r"sập|giảm|lao dốc|đỏ|thanh lý|quét sạch|cháy|bán tháo|hoảng|mất|lỗ|rekt", re.I)
# món đứng dưới đất (không lơ lửng giữa khung)
GROUND = {"crowd_panic", "crowd_cheer", "safe", "house", "bull", "bear", "whale", "bank_building", "central_bank",
          "shopping_cart", "money_tree", "tombstone", "hacker_mask", "robot", "oil_barrel", "scale"}
RED, GREEN = "#FF6B6B", "#7BE0A0"

# Trọng 04/12: câu kết đúng NGUYÊN VĂN Trọng đưa, mọi video dùng chung (bỏ các bộ lời "tách tin thật khỏi FUD": Trọng chê nhảm).
CTA_TEXT = "Nếu bạn thấy video này hữu ích, đừng quên nhấn like và đăng ký kênh để nhận thêm nhiều video giá trị hơn nhé!"
CTA_TITLE = "THẤY HỮU ÍCH?"

# Trọng 04/12: KHÔNG đọc/không viết "không phải lời khuyên đầu tư" trong video (lời + chữ), màn đăng ký cuối đã hiện dòng này.
_NOT_ADVICE = re.compile(r"(không\s+phải|chẳng\s+phải|không\s+là)\s+(là\s+)?(lời\s+)?(khuyên|khuyến\s+nghị)\s+(đầu\s+tư|tài\s+chính)", re.I)
_DYOR = re.compile(r"\bDYOR\b|tự\s+(nghiên\s+cứu|tìm\s+hiểu)|cân\s+nhắc\s+kỹ|nội\s+dung\s+(giáo\s+dục|tham\s+khảo)|mang\s+tính\s+(giáo\s+dục|tham\s+khảo)", re.I)


def strip_not_advice(text: str) -> str:
    """Bỏ vế "đây không phải lời khuyên đầu tư" (và vế "tự nghiên cứu kỹ" đi kèm) khỏi lời đọc, giữ phần còn lại của câu."""
    if not text or not _NOT_ADVICE.search(text):
        return text
    out = []
    for sent in re.split(r"(?<=[.!?…])\s+", text.strip()):
        if not _NOT_ADVICE.search(sent):
            out.append(sent)
            continue
        end = sent[-1] if sent[-1:] in ".!?…" else "."
        parts = [p.strip() for p in re.split(r"[,;]|\s+(?:và|nên|vì vậy|nhưng)\s+(?=(?:đây|mọi|cả|bạn|hãy|nhớ|anh)\b)", sent.rstrip(".!?… "))]
        keep = [p for p in parts if p and not _NOT_ADVICE.search(p) and not _DYOR.search(p)]
        rest = ", ".join(keep).strip()
        if len(rest.split()) >= 4:
            out.append(rest[0].upper() + rest[1:] + end)
    return " ".join(out).strip()


def _norm(w: str) -> str:
    return re.sub(r"[^\w%]", "", w.lower())


def find(text: str, kw: str) -> str | None:
    """Cụm chữ NGUYÊN VĂN trong text khớp trọn từ với từ khoá (để làm mốc "at"), không có thì None."""
    words = text.split()
    k = kw.lower().split()
    for i in range(len(words) - len(k) + 1):
        if [_norm(w) for w in words[i:i + len(k)]] == k:
            return " ".join(re.sub(r"^[^\w]+|[^\w%]+$", "", w) for w in words[i:i + len(k)])
    return None


def props_in(text: str, have, limit: int = 2, skip=()) -> list[tuple[str, str]]:
    """Các (đạo cụ, cụm at) theo thứ tự xuất hiện trong lời thoại, không trùng món, chỉ món đã có trong bộ."""
    hits = []
    for kw, pid in PROPS:
        at = find(text, kw)
        if at and pid not in skip and have(pid) and pid not in [p for p, _, _ in hits]:
            hits.append((pid, at, text.lower().find(at.lower())))
    hits.sort(key=lambda h: h[2])
    if len(hits) > limit >= 3:   # nhiều món: giữ món đầu và các món cuối (chỗ chốt ý của câu)
        hits = [hits[0]] + hits[-(limit - 1):]
    return [(p, a) for p, a, _ in hits[:limit]]


def place(th: dict) -> dict:
    """Món đứng đất thì đặt chân sát đáy khung, to hơn chút."""
    if th["id"] in GROUND:
        th["y"], th["h"] = max(th["y"], 0.93), max(th["h"], 0.24)
    return th


def pick_set(text: str, bg: str | None, prev: str | None, has_set) -> str:
    if bg and bg not in ("studio", "wood_room") and has_set(bg):
        return bg
    best = None   # phông theo từ khoá xuất hiện SỚM nhất trong câu
    for kw, sid in SETS:
        at = find(text, kw)
        if at and sid != prev and has_set(sid):
            k = text.lower().find(at.lower())
            if best is None or k < best[0]:
                best = (k, sid)
    if best:
        return best[1]
    for sid in ("street", "home", "trading_floor", "office"):
        if sid != prev and has_set(sid):
            return sid
    return "studio"


def source_of(plan: dict, value: str) -> str:
    """Nguồn của 1 con số: tìm trong plan["sources"] mục có cùng con số (bỏ qua nguồn 'minh hoạ')."""
    nums = re.findall(r"\d+(?:[.,]\d+)?", value)
    if not nums:
        return ""
    for x in plan.get("sources") or []:
        got = re.findall(r"\d+(?:[.,]\d+)?", str(x.get("value", "")))
        src = str(x.get("source", "")).strip()
        if src and "minh hoạ" not in src.lower() and nums[0] in got:
            return src
    return ""


def who_id(cid: str, pose: str | None) -> str:
    return f"{cid}/{pose or 'neutral'}"


def cta_line(plan: dict | None = None) -> dict:
    """Câu kết kêu gọi like + sub (Smart Penguin đọc) + cảnh nút đăng ký: like bật ở chữ "like", nút bị bấm ở chữ "sub"."""
    return {"speaker": "penguin", "text": CTA_TEXT,
            "shots": [{"kind": "subscribe", "set": "studio", "zoom": "none", "title": CTA_TITLE,
                       "likeAt": "like", "subAt": "đăng ký kênh",
                       "note": "Không phải lời khuyên đầu tư",
                       "things": [{"id": "penguin/point_right", "x": 0.26, "y": 0.97, "h": 0.34},
                                  {"id": "penguin/thumbs_up", "x": 0.74, "y": 0.97, "h": 0.32, "at": "video giá trị"}]}]}


def convert(plan: dict) -> dict:
    kit, cast = S.load_kit(), D.load_cast()
    have = lambda pid: S.asset(kit, cast, pid)[0] is not None
    has_set = lambda sid: S.set_file(kit, sid) is not None
    lines, prev_set, cameos = [], None, 0
    for i, ln in enumerate(plan.get("lines") or []):
        text = strip_not_advice(str(ln.get("text") or ""))
        if not text:
            continue
        sc, sp, pose = ln.get("scene", "skit"), ln.get("speaker", "penguin"), ln.get("pose")
        withs = [w for w in ln.get("with") or [] if w.get("id") in cast["characters"]]
        ins = [x for x in ln.get("inserts") or [] if find(text, " ".join(str(x.get("at", "")).split()).lower()) or
               str(x.get("at", "")).lower() in text.lower()]
        drop = bool(DROP.search(text))
        shots = []

        def actor_scene(set_id, main_pose_id, others, label=None, label_at=None, n_props=2, skip=()):
            things = [{"id": main_pose_id, "x": 0.34, "y": 0.93, "h": 0.44, "anim": "up" if not shots else "pop"}]
            for k, w in enumerate(others[:1]):
                things.append({"id": who_id(w["id"], w.get("pose")), "x": 0.76, "y": 0.94, "h": 0.32})
            spots = [(0.72, 0.58, 0.18), (0.24, 0.5, 0.14)] if others else [(0.72, 0.62, 0.2), (0.72, 0.4, 0.14)]
            for (pid, at), (x, y, h) in zip(props_in(text, have, n_props, skip), spots):
                things.append(place({"id": pid, "x": x, "y": y, "h": h, "at": at}))
            sh = {"kind": "scene", "set": set_id, "focus": [0.5, 0.75], "things": things}
            if label:
                lb = {"text": label.upper(), "x": 0.45, "y": 0.2}
                if label_at:
                    lb["at"] = label_at
                if drop and sc in ("skit", "bignum"):
                    lb["color"] = RED
                sh["labels"] = [lb]
            return sh

        def insert_shot(x):
            at = str(x.get("at", ""))
            if x.get("chart"):   # thẻ số liệu của bot -> bảng chữ
                items = []
                for it in (x.get("items") or [])[:3]:
                    items.append({"big": str(it.get("display") or it.get("label") or ""),
                                  "text": str(it.get("text") or (it.get("label") if it.get("display") else "") or "")})
                return {"at": at, "kind": "board", "title": str(x.get("title") or ""),
                        "layout": "steps" if x["chart"] == "timeline" else ("row" if len(items) == 2 else "list"), "items": items}
            set_id, pids = INSERTS.get(str(x.get("img")), (None, []))
            set_id = set_id if set_id and has_set(set_id) else pick_set(text, None, prev_set, has_set)
            pids = [p for p in pids if have(p)]
            things = []
            if pids:
                things.append({"id": pids[0], "x": 0.5, "y": 0.62, "h": 0.26, "anim": "pop", "idle": "shake" if drop else "float"})
            if len(pids) > 1:
                things.append({"id": pids[1], "x": 0.5, "y": 0.95, "h": 0.26, "anim": "up"})
            lb = {"text": str(x.get("title") or "").upper(), "x": 0.45, "y": 0.2}
            if drop:
                lb["color"] = RED
            return {"at": at, "kind": "scene", "set": set_id, "zoom": "in", "focus": [0.5, 0.6], "things": things,
                    "labels": [lb] if lb["text"] else []}

        if sc == "bignum":
            pid = (props_in(text, have, 1) or [("btc_coin" if have("btc_coin") else None, None)])[0][0]
            item = {"big": str(ln.get("value", "")), "text": "", "color": "#E2504C" if drop else "#2E9D5B"}
            if drop and re.match(r"^\d[\d.,]*\s*%$", item["big"]):   # số giảm: hiện dấu trừ cho rõ
                item["big"] = "-" + item["big"]
            if pid:
                item["icon"] = pid
            if re.match(r"^[+\-]?\d[\d.,]*\s*%?$", item["big"]):
                item["count"] = True
            board = {"kind": "board", "title": str(ln.get("label") or ""), "items": [item]}
            src = source_of(plan, str(ln.get("value", "")))
            if src:   # Trọng 04/12: thẻ số phải có dòng nguồn nhỏ
                board["source"] = src
            shots.append(board)
            if withs:   # người khác phản ứng ở câu sau, hoặc ở tranh chèn
                sent = re.split(r"(?<=[.!?:])\s+", text)
                at = ins[0]["at"] if ins else (sent[1].split()[0] if len(sent) > 1 and sent[1].split() else None)
                if at:
                    rx = withs[0]
                    shots.append({"at": at if not ins else str(ins[0]["at"]), "kind": "scene",
                                  "set": (INSERTS.get(str(ins[0].get("img")), ("trading_floor",))[0] if ins else "trading_floor"),
                                  "focus": [0.5, 0.75],
                                  "things": [{"id": who_id(rx["id"], rx.get("pose")), "x": 0.36, "y": 0.94, "h": 0.42, "idle": "shake" if drop else "breathe"}]
                                  + [{"id": p, "x": 0.72, "y": 0.6, "h": 0.2, "at": a} for p, a in props_in(text, have, 1, skip=(pid,))],
                                  "labels": [{"text": str(ins[0].get("title") or ln.get("label") or "").upper(), "x": 0.45, "y": 0.2,
                                              **({"color": RED} if drop else {})}] if (ins or ln.get("label")) else []})
            ins = []
        elif sc == "versus" and ln.get("left") and ln.get("right"):
            L, R = ln["left"], ln["right"]
            shots.append({"kind": "split",
                          "top": {"set": "trade_night" if L.get("id") == "fomo" else "office", "label": str(L.get("label", "")).upper(),
                                  "labelColor": RED, "things": [{"id": who_id(L["id"], L.get("pose")), "x": 0.5, "y": 0.74, "h": 0.4}]},
                          "bottom": {"set": "office" if R.get("id") == "penguin" else "home", "label": str(R.get("label", "")).upper(),
                                     "labelColor": GREEN, "things": [{"id": who_id(R["id"], R.get("pose")), "x": 0.42, "y": 0.74, "h": 0.4}]}})
            ins = []   # màn hình chia đôi đã đủ hình cho 1 câu hỏi
        elif sc == "end":
            set_id = "studio" if has_set("studio") else pick_set(text, None, prev_set, has_set)
            shots.append(actor_scene(set_id, who_id(sp, pose or "wave"), withs, ln.get("caption") or "Bài học"))
        else:   # skit, teach
            set_id = pick_set(text, ln.get("bg"), prev_set, has_set)
            label, label_at = ln.get("label"), None
            if i == 0:   # khung đầu tiên phải có chữ to (hook), lấy chữ ảnh bìa
                label = plan.get("thumb_text") or label
            elif not label and ins:
                label, label_at = ins[0].get("title"), str(ins[0]["at"])
                ins = ins[1:]
            others = [w for w in withs if w["id"] != sp]
            shots.append(actor_scene(set_id, who_id(sp, pose), others, label, label_at))
        for x in ins[:2]:
            if any(s.get("at") == x.get("at") for s in shots):
                continue
            # tranh chèn ở ngay đầu câu thì đổi luôn cảnh đầu, không chèn cú hình 0 giây
            if text.lower().startswith(str(x.get("at", "")).lower()):
                continue
            shots.append(insert_shot(x))
        # Lóng: câu nhỏ nào cũng có hình riêng. Câu nhỏ (sau dấu . ! ?) chưa có cú hình nào bắt đầu trong nó
        # thì ghép 1 cảnh từ đạo cụ của chính câu nhỏ đó
        pos, starts = 0, []
        for sent in re.split(r"(?<=[.!?])\s+", text):
            starts.append((text.find(sent, pos), sent))
            pos = starts[-1][0] + len(sent)
        used = {text.lower().find(str(x.get("at", "")).lower()) for x in shots[1:]} | {0}
        for k, (st, sent) in enumerate(starts[1:], 1):
            end = starts[k + 1][0] if k + 1 < len(starts) else len(text)
            if any(st <= u < end for u in used) or len(sent.split()) < 6:
                continue
            got = props_in(sent, have, 3)
            if not got:
                continue
            first = re.sub(r"[^\w%]+$", "", sent.split()[0])
            sid = pick_set(sent, None, prev_set, has_set)
            spots = [(0.24, 0.62), (0.5, 0.5), (0.76, 0.62)] if len(got) == 3 else [(0.3, 0.6), (0.7, 0.6)] if len(got) == 2 else [(0.66, 0.6)]
            things = [place({"id": pid, "x": x, "y": y, "h": 0.2, "at": at}) for (pid, at), (x, y) in zip(got, spots)]
            if len(got) == 1:
                things.insert(0, {"id": who_id(sp, pose), "x": 0.32, "y": 0.93, "h": 0.4})
            shots.append({"at": first, "kind": "scene", "set": sid, "zoom": "in", "focus": [0.5, 0.6], "things": things})
        # sắp các cú hình sau theo vị trí cụm "at" trong câu
        head, rest = shots[:1], sorted(shots[1:], key=lambda s: text.lower().find(str(s.get("at", "")).lower()))
        out = {"text": text, "shots": head + rest}
        if sp != "penguin":
            out["speaker"] = sp
        # FOMO kể khổ mà Smart Penguin không có trong khung: penguin thò vào ăn bỏng ngô ở nửa sau câu
        if sc not in ("bignum", "versus", "end") and sp == "fomo" and i > 0 and cameos < 2 \
                and not any(w["id"] == "penguin" for w in withs):
            words = [re.sub(r"[^\w%]+$", "", w) for w in text.split()]
            out["cameo"] = {"at": " ".join(words[len(words) // 2:len(words) // 2 + 2]), "pose": "popcorn", "side": "right", "dur": 2.2}
            cameos += 1
        lines.append(out)
        prev_set = (head[0].get("set") if head else prev_set)
    lines.append(cta_line(plan))
    story = {"kind": "story", "title": plan.get("title", ""), "from_dialogue": True,
             "_note": "Máy tự ghép từ kịch bản đối thoại (story_auto.py). Lời thoại giữ nguyên bản đã duyệt, cuối có cảnh kêu gọi đăng ký.",
             "lines": lines}
    for k in ("thumb_text", "caption", "hashtags", "sources"):
        if k in plan:
            story[k] = plan[k]
    return story


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(__doc__)
        return 2
    plan = json.loads(Path(argv[0]).read_text(encoding="utf-8"))
    story = convert(plan)
    Path(argv[1]).write_text(json.dumps(story, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    err, miss = S.check(story, S.load_kit(), D.load_cast())
    for e in err + [f"thiếu {m}" for m in miss]:
        print("  LỖI:", e)
    print(f"{len(story['lines'])} câu, {sum(len(l['shots']) for l in story['lines'])} cú hình -> {argv[1]}")
    return 1 if err or miss else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
