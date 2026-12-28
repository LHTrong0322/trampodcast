"""Bot cố vấn quản trị Short (Trọng duyệt 25/12, theo bản "Cố vấn cắt Short cho Smart Penguin Insights").

Lý do: Short của kênh chỉ giữ khoảng 35 đến 45% người xem qua 2 giây đầu (Short tốt giữ trên 70%). Short thắng mở bằng
1 nghịch lý có con số ("tỷ phú 150 tỷ đô, bữa sáng chưa quá 3,17 đô"); Short yếu mở bằng câu cần ngữ cảnh ("Đúng lúc đó...",
"Nhưng...") và hình chỉ chiếm khoảng 40% khung dọc. Bot này gom 6 đề xuất Trọng đã duyệt:

  1. Hình lấp đầy khung dọc: plan "v": 2 tự dùng bố cục "fill" trong short_cut.py (cần rig-spec.json).
  2. Mở bằng câu chốt trước: "cold_open": [a, b] đưa câu gây sốc nhất lên 2 giây đầu (giọng gốc).
  3. Phụ đề to hơn, cao hơn, tô màu con số: short_cut.py (SHORT_SUB_SIZE, SUB_MARGIN_V, hl_numbers).
  4. Lọc đoạn bằng 5 câu hỏi: check_plan() là cửa bắt buộc trước khi cắt plan v2; advise() nhờ Gemini chọn đoạn.
  5. Câu mở cài sẵn trong kịch bản video dài: QUY-TRINH-CHUNG mục kịch bản (luật viết, không phải code).
  6. Đo lại Short sau 48 giờ: measure() đọc YouTube Analytics, báo Short nào dưới 60% người ở lại. Chỉ đo Short do bot cắt
     ("advisor_cut": true trong plan đăng, Trọng 26/12); Short cũ chưa phải dữ liệu kiểm chứng bot.
  0. ĐỘC LẬP với bot cố vấn video dài (Trọng 26/12: "đây là 2 cố vấn độc lập"): kho riêng scripts/short-cuts/_co-van/, chỉ
     học từ Short (Short thành công ngoài thị trường + Short do chính bot cắt), không import long_advisor, không đọc
     scripts/long-advisor/. Đường ống Gemini chung nằm ở advisor_gemini.py (không giữ dữ liệu).
  7. Xem thử trên điện thoại (Trọng 26/12: "bạn chỉ cắt sơ sài mà chưa tính đến hiển thị thực tế"): mỗi Short, mỗi ảnh
     bìa phải qua phone_preview.py trước khi gửi Trọng: chữ, logo nằm ngoài vùng giao diện YouTube Shorts, TikTok, Reels che;
     chữ bìa nằm trọn ô vuông giữa để lưới kênh cắt 3:4, 4:5, vuông vẫn còn đủ. short-cut.yml tự làm ảnh xem thử và gửi kèm.

Lệnh:
  python short_advisor.py advise --align scripts/short-cuts/<tag>-align.json --tag <tag> [--spec work/rig-spec.json] \\
      [--chapters work/chapters.txt] --out scripts/short-cuts/<tag>.json
  python short_advisor.py check --align scripts/short-cuts/<tag>-align.json --plan scripts/short-cuts/<tag>.json
  python short_advisor.py measure [--hours-min 48 --hours-max 96] [--telegram]
  python short_advisor.py preview --shorts out/shorts --covers out/covers --out out/previews

5 câu hỏi chọn đoạn (thiếu 1 là bỏ):
  1. Câu đầu tự đứng được (không "Nhưng", "Đúng lúc đó", "Thứ hai", tên người xem chưa biết...).
  2. Câu đầu có con số, nghịch lý hoặc câu hỏi.
  3. Đủ 3 nhịp: mở (câu hỏi), giữa (chi tiết bất ngờ), chốt (đáp án hoặc bài học 1 câu).
  4. Hình 2 giây đầu có chuyển động (không mở trên slide chữ, thẻ chương, nền trống).
  5. Người mới hiểu được (thuật ngữ cần cho cú chốt phải được giải thích ngay trong Short).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

HOOK_TYPES = {
    "so_nguoc_doi": "con số ngược đời (Tỷ phú 150 tỷ đô, bữa sáng chưa từng quá 3,17 đô)",
    "cau_hoi": "câu hỏi có đáp án ngay trong Short (Vì sao Buffett chịu mua đắt gấp 3 lần?)",
    "ket_qua_truoc": "kết quả trước, chuyện sau (Một quyết định vì 12,5 xu tốn của Buffett 200 tỷ đô)",
    "doi_dau": "đối đầu (Làm công ăn lương hay buôn bán nhỏ, ai giàu hơn sau 10 năm?)",
    "goi_nguoi_xem": "gọi thẳng người xem (Nếu bạn đưa Buffett 1.000 đô năm 1965, giờ bạn có bao nhiêu?)",
}
MAX_SHORTS = 7            # khoảng 5 đến 7 Short cho 1 video dài 15 phút: ít mà chất (Trọng 22/12 và 25/12)
MIN_SEC = 12.0
SOFT_SEC = 45.0           # Short 1 ý: nhắm 20 đến 40 giây, quá 45 giây thì cảnh báo
MAX_SEC = 90.0            # quá 90 giây chỉ khi "story": true (trọn 1 câu chuyện có lời hứa ở câu đầu)
STORY_MAX_SEC = 175.0     # YouTube Shorts tối đa 3 phút
STAY_OK = 0.60            # đo sau 48 giờ: dưới 60% người ở lại thì xem lại câu mở

# câu mở cần ngữ cảnh: người lướt feed chưa biết "lúc đó" là lúc nào nên vuốt đi
WEAK_OPEN = re.compile(
    r"^\s*(nhưng|và|còn|rồi|vậy|vậy nên|thế nên|thế là|vì vậy|vì thế|do đó|bởi vậy|chính vì|nên|mà|thì|cũng|"
    r"đúng lúc đó|lúc đó|khi đó|sau đó|ngay sau đó|từ đó|tiếp theo|tiếp đó|ngoài ra|thêm nữa|"
    r"thứ nhất|thứ hai|thứ ba|thứ tư|thứ năm|thứ sáu|thứ bảy|đầu tiên là|cuối cùng là|"
    r"điều đó|việc đó|chuyện đó|cái đó|ông ấy|bà ấy|anh ấy|cô ấy|ông ta|họ|nó|như đã nói|như phần trước|quay lại)\b[\s,:]",
    re.IGNORECASE)
HOOKY = re.compile(r"\d|\?|\b(bạn|nhưng|vẫn|lại|chỉ|không hề|chưa từng|chưa bao giờ|ngược|thay vì|vì sao|tại sao|bao nhiêu|"
                   r"sai lầm|bí mật|sự thật|tỷ|triệu)\b", re.IGNORECASE)
# câu chỉ hợp video dài (lời hứa "hết video", chào kênh, kêu gọi bình luận, nhắc phần sau): trong Short là hứa mà không trả
LONG_ONLY = re.compile(r"hết video|trong video này|video này|chào mừng|đăng ký kênh|nhấn like|bấm like|phần bình luận|bình luận bên dưới|"
                       r"xuống phần bình luận|ngay sau đây|phần tiếp theo|ở phần sau|tóm lại", re.IGNORECASE)
END_OK = re.compile(r"[.!?…\"”')\]]\s*$")


def _ranges(sh: dict) -> list[tuple[int, int]]:
    rs = [tuple(int(x) for x in r) for r in sh.get("lines", [])]
    co = sh.get("cold_open")
    if co:
        a, b = int(co[0]), int(co[1])
        rest = []
        for x, y in rs:
            if y < a or x > b:
                rest.append((x, y)); continue
            if x < a:
                rest.append((x, a - 1))
            if y > b:
                rest.append((b + 1, y))
        rs = [(a, b)] + rest
    return rs


def _text(A: list[dict], plan: dict, i: int) -> str:
    t = A[i]["text"]
    tr = (plan.get("trim") or {}).get(str(i))
    return " ".join(t.split()[int(tr[1]):]) if tr else t


def duration(A: list[dict], sh: dict) -> float:
    return round(sum(max(0.0, A[b]["end"] - A[a]["start"]) for a, b in _ranges(sh)), 1)


def check_plan(plan: dict, A: list[dict]) -> list[tuple[int, str, str]]:
    """Cửa soát plan theo 5 câu hỏi + luật độ dài, kết, trùng câu. Trả [(số Short, "LỖI"|"CẢNH BÁO", lời)].
    Số Short 0 là lỗi chung của cả plan. Plan "v": 2 có LỖI thì short_cut.py không cắt."""
    out: list[tuple[int, str, str]] = []
    v2 = int(plan.get("v", 1)) >= 2
    shorts = [({} if sh.get("drop") else sh) for sh in plan.get("shorts", [])]   # Short Trọng bỏ: không soát
    if sum(1 for x in shorts if x) > MAX_SHORTS:
        out.append((0, "CẢNH BÁO", f"{sum(1 for x in shorts if x)} Short, nhiều hơn {MAX_SHORTS}: chỉ giữ đoạn thật sự mạnh"))
    used: dict[int, int] = {}
    shared: dict[tuple[int, int], float] = {}
    for k, sh in enumerate(shorts, 1):
        if not sh:
            continue
        try:
            rs = _ranges(sh)
        except (TypeError, ValueError, IndexError):
            out.append((k, "LỖI", "khoảng câu sai định dạng")); continue
        bad = [r for r in rs if r[0] > r[1] or r[0] < 0 or r[1] >= len(A)]
        if not rs or bad:
            out.append((k, "LỖI", f"khoảng câu không có trong align: {bad or 'trống'}")); continue
        for a, b in rs:
            for i in range(a, b + 1):
                if i in used and used[i] != k:   # 1 câu dẫn ngắn (giới thiệu nhân vật) dùng lại ở nhiều Short thì được
                    key = (used[i], k)
                    shared[key] = shared.get(key, 0.0) + (A[i]["end"] - A[i]["start"])
                else:
                    used[i] = k
    for (k0, k1), sec in shared.items():
        if sec > 6.0:
            out.append((k1, "LỖI", f"trùng {sec:.0f} giây lời với Short {k0}: mỗi Short phải là 1 nội dung riêng"))
        else:
            out.append((k1, "CẢNH BÁO", f"dùng lại {sec:.0f} giây câu dẫn của Short {k0} (được, nếu chỉ để giới thiệu nhân vật)"))
    for k, sh in enumerate(shorts, 1):
        if not sh:
            continue
        try:
            rs = _ranges(sh)
        except (TypeError, ValueError, IndexError):
            continue
        if not rs or any(r[0] > r[1] or r[0] < 0 or r[1] >= len(A) for r in rs):
            continue
        first = _text(A, plan, rs[0][0])
        if WEAK_OPEN.match(first + " "):
            out.append((k, "LỖI", f"câu mở cần ngữ cảnh, người lướt feed sẽ vuốt đi: \"{first[:60]}\" "
                                  "(bắt đầu ở câu khác, dùng trim bỏ chữ đầu, hoặc cold_open)"))
        elif not HOOKY.search(first):
            out.append((k, "CẢNH BÁO", f"câu mở thiếu con số, câu hỏi hay nghịch lý: \"{first[:60]}\""))
        for a, b in rs:
            for i in range(a, b + 1):
                m = LONG_ONLY.search(_text(A, plan, i))
                if m:
                    out.append((k, "LỖI", f"câu {i} chỉ hợp video dài (\"{m.group(0)}\"): trong Short thành lời hứa không trả hoặc kêu gọi lạc chỗ"))
        last = _text(A, plan, rs[-1][1])
        if not END_OK.search(last):
            out.append((k, "LỖI", f"dừng giữa ý, câu cuối chưa khép: \"{last[-50:]}\""))
        d = duration(A, sh)
        story = bool(sh.get("story"))
        if d < MIN_SEC:
            out.append((k, "LỖI", f"quá ngắn ({d} giây), chưa đủ mở, giữa, chốt"))
        elif story and d > STORY_MAX_SEC:
            out.append((k, "LỖI", f"{d} giây, quá giới hạn 3 phút của Shorts"))
        elif not story and d > MAX_SEC:
            out.append((k, "LỖI", f"{d} giây: Short 1 ý nhắm 20 đến 40 giây; trọn câu chuyện thì đặt \"story\": true"))
        elif not story and d > SOFT_SEC:
            out.append((k, "CẢNH BÁO", f"{d} giây: phần giữa thường dài hơn cần, bỏ bớt 1 câu phụ trước cú chốt"))
        if sh.get("next") and not sh.get("part"):
            out.append((k, "CẢNH BÁO", "có dòng XEM PHẦN SAU nhưng không có PHẦN: chỉ dùng khi Short thật sự là 1 phần series"))
        words = len(str(sh.get("title", "")).replace("\\N", " ").split())
        if words > 10:
            out.append((k, "CẢNH BÁO", f"chữ tiêu đề trên khung {words} chữ, nên 6 đến 8 chữ"))
        cv = sh.get("cover") or {}
        fr = cv.get("frame", 3)
        if not (isinstance(fr, str) and fr.startswith("L")):
            try:
                ok = 0.5 <= float(fr) <= 6.5
            except (TypeError, ValueError):
                ok = False
            if not ok:   # 29/12: frame=8 (tưởng là giây) làm bước ảnh bìa chết giữa chừng sau khi đã cắt xong Short
                out.append((k, "LỖI", f"cover.frame {fr!r} sai: số 1 đến 6 là phần sáu của Short (1 = đầu, 6 = cuối), "
                                      "hoặc \"L<giây video dài>:<px>\""))
        for key, cap in (("white", 22), ("yellow", 20), ("label", 16)):   # Trọng 26/12: chữ bìa dài thì phải thu nhỏ,
            for ln in str(cv.get(key, "")).split("\n"):                     # lên lưới kênh điện thoại sẽ khó đọc
                if len(ln) > cap:
                    out.append((k, "CẢNH BÁO", f"chữ bìa \"{ln}\" {len(ln)} ký tự, nên dưới {cap} để đọc được trên lưới kênh"))
        if v2:
            if sh.get("hook_type") not in HOOK_TYPES:
                out.append((k, "LỖI", f"thiếu hook_type (1 trong: {', '.join(HOOK_TYPES)})"))
            if not str(sh.get("payoff", "")).strip():
                out.append((k, "LỖI", "thiếu payoff: câu chốt người xem mang về sau Short"))
    return out


# ---------------------------------------------------------------- advise: nhờ Gemini chọn đoạn theo 5 câu hỏi

CO_VAN = Path(__file__).resolve().parent / "scripts/short-cuts/_co-van"

# Trọng 27/12: "bot cố vấn short nhớ tách biệt từng kênh nha, đừng gộp kênh này với kênh kia dễ nhầm nhé vì nội dung tuỳ quốc gia
# sẽ khác nhau". Mỗi kênh của Trọng có kho riêng scripts/short-cuts/_co-van/<kênh>/ (sổ tay, Short đã xem, số đo), chỉ research
# Short cùng thị trường (quốc gia, ngôn ngữ) của kênh đó, chỉ đo Short của chính kênh đó (plan đăng ghi "channel").
# Ghi chú Short thành công giữ theo từng KÊNH NGUỒN, không trộn mẫu của kênh nguồn này vào kênh nguồn kia.
CHANNELS = {
    "smart-penguin-insights": {
        "name": "Smart Penguin Insights", "market": "VN", "lang": "vi",
        "queries": [("tỷ phú giàu cỡ nào", 30000), ("bài học làm giàu", 30000), ("tài chính cá nhân người trẻ", 30000),
                    ("kinh doanh nhỏ vốn ít", 30000), ("đầu tư cho người mới", 30000), ("câu chuyện công ty tỷ đô", 30000),
                    ("làm giàu từ hai bàn tay trắng", 30000), ("quản lý tiền lương", 30000)],
    },
}
DEFAULT_CHANNEL = "smart-penguin-insights"
CHANNEL = DEFAULT_CHANNEL
PLAYBOOK = CO_VAN / CHANNEL / "playbook.md"    # thuật toán, hành vi người xem, mẫu Short thành công, kết quả kênh
RESEARCH = CO_VAN / CHANNEL / "research.json"  # Short đã xem (không xem lại), kết quả đo của kênh


def set_channel(key: str | None) -> str:
    """Chọn kênh cho mọi bước sau (sổ tay, research, đo). Kênh lạ thì dừng, không đoán."""
    global CHANNEL, PLAYBOOK, RESEARCH
    key = key or DEFAULT_CHANNEL
    if key not in CHANNELS:
        raise SystemExit(f"Kênh {key} chưa có trong CHANNELS của short_advisor.py: thêm kênh (thị trường, ngôn ngữ, truy vấn) trước")
    CHANNEL, PLAYBOOK, RESEARCH = key, CO_VAN / key / "playbook.md", CO_VAN / key / "research.json"
    return key


def playbook() -> str:
    return PLAYBOOK.read_text(encoding="utf-8") if PLAYBOOK.exists() else ""


ADVISE_PROMPT = """Bạn là cố vấn quản trị Short cho kênh YouTube "Smart Penguin Insights" (giáo dục tài chính cho người mới và
Gen Z Việt, hoạt hình chim cánh cụt kể chuyện). Short được CẮT THẲNG từ video dài, dùng nguyên giọng đọc: bạn chỉ chọn số câu,
không viết lời mới.

SỔ TAY CỦA BẠN (thuật toán Shorts, TikTok, Reels; hành vi người xem; mẫu rút từ Short thành công; kết quả Short của kênh).
Đọc kỹ và chọn đoạn theo đúng những gì sổ tay đúc kết:
{playbook}

Toàn bộ lời đọc video dài, đánh số từng đoạn, kèm giây bắt đầu, độ dài và loại cảnh (scene: có nhân vật; board: bảng chữ):
{listing}

Mục lục chương (nếu có):
{chapters}

DỮ LIỆU KÊNH: Short chỉ giữ 35 đến 45% người xem qua 2 giây đầu (tốt là trên 70%). Short thắng mở bằng nghịch lý có con số.
Short yếu mở bằng câu cần ngữ cảnh ("Đúng lúc đó", "Nhưng", "Thứ hai"), hoặc kể dài ở giữa trước khi tới cú chốt.

Hãy chọn tối đa {max_shorts} Short MẠNH NHẤT (thường 4 đến 6). Ít mà chất: phân vân thì KHÔNG chọn.
Mỗi đoạn phải qua đủ 5 câu hỏi:
 1. Câu đầu tự đứng được, không cần nghe đoạn trước.
 2. Câu đầu có con số, nghịch lý hoặc câu hỏi.
 3. Đủ 3 nhịp: mở (câu hỏi), giữa (chi tiết bất ngờ), chốt (đáp án hoặc bài học 1 câu). Đoạn chỉ có thông tin thì bỏ.
 4. Hình 2 giây đầu có nhân vật (ưu tiên câu mở rơi vào cảnh "scene", tránh "board").
 5. Người mới hiểu được: thuật ngữ cần cho cú chốt phải được giải thích trong chính đoạn đó.
Độ dài: Short 1 ý 20 đến 40 giây (mặc định). Trọn 1 câu chuyện có lời hứa ngay câu đầu: 60 đến 90 giây, đặt "story": true.
Câu mở: chọn 1 trong 5 dạng {hook_types}.
Nếu câu gây sốc nhất nằm giữa hoặc cuối đoạn, đưa nó lên đầu bằng "cold_open": [từ, tới] (vẫn nằm trong "lines"; máy tự bỏ
câu đó khỏi chỗ cũ). Câu cuối Short phải khép trọn ý; tốt nhất nối được về câu mở để người xem xem lại.
KHÔNG lấy câu chỉ hợp video dài: lời hứa "Hết video bạn sẽ...", câu chào kênh, câu kêu gọi bình luận, like, đăng ký, câu nhắc
"ngay sau đây", "tóm lại". Các Short không trùng nội dung (1 câu dẫn ngắn giới thiệu nhân vật dùng lại được). "lines" là các khoảng câu tăng dần.
Tiêu đề trên khung: 2 dòng in hoa, tổng 6 đến 8 chữ, viết như câu hỏi hoặc nghịch lý (không như tên chương), nhắc lại con số
của câu mở; xuống dòng bằng \\\\N. Ảnh bìa: "white" (dòng trắng ngắn), "yellow" (dòng hook vàng có con số), "label" (nhãn đỏ 2 đến 4 chữ).
Không dùng dấu gạch ngang dài. Không trích nguồn.

Trả DUY NHẤT JSON:
{{"shorts": [{{"slug": "ten-ngan-khong-dau", "title": "DÒNG 1\\\\NDÒNG 2", "hook_type": "so_nguoc_doi",
  "lines": [[12, 18]], "cold_open": null, "story": false,
  "payoff": "câu chốt người xem mang về", "why": "vì sao 2 giây đầu giữ được người",
  "scores": {{"mo_tu_dung": 9, "hook": 9, "ba_nhip": 8, "hinh_dong": 8, "nguoi_moi": 9}},
  "cover": {{"white": "VỐN 15 TRIỆU", "yellow": "LÃI 31 TRIỆU/THÁNG", "label": "BÀ BA BÁN CƠM"}}}}]}}"""

PASS = 8.0


def _listing(A: list[dict], spec: dict | None) -> str:
    kinds = []
    if spec:
        shots = [s for s in spec.get("shots", []) if str(s.get("line", "")).strip()]
        kinds = [s.get("kind", "") for s in shots]
    rows = []
    for i, x in enumerate(A):
        k = kinds[i] if i < len(kinds) else ""
        rows.append(f"{i}. [{x['start']:.0f}s, {x['end'] - x['start']:.1f}s{', ' + k if k else ''}] {x['text']}")
    return "\n".join(rows)


def _ask_gemini(prompt: str) -> dict:
    import advisor_gemini as AG   # chỉ đường ống gọi Gemini; bot Short không đọc gì của bot video dài
    return AG.ask_json(prompt)


def norm_title(t: str) -> str:
    """Chữ tiêu đề trên khung: 2 dòng in hoa, xuống dòng bằng \\N (Gemini hay trả "\\n" hoặc 1 dòng)."""
    t = re.sub(r"\\+[nN]|\n", r"\\N", str(t or "")).strip().upper()
    if "\\N" not in t:
        w = t.split()
        if len(w) >= 4:
            best = min(range(1, len(w)), key=lambda k: abs(len(" ".join(w[:k])) - len(" ".join(w[k:]))))
            t = " ".join(w[:best]) + "\\N" + " ".join(w[best:])
    return t


def _cover_frame(A: list[dict], spec: dict | None, sh: dict) -> object:
    """Khung bìa: giữa câu mở (sau khi tính cold_open), lấy thẳng từ video dài, cắt 4:3 quanh nhân vật nếu biết vị trí."""
    a = _ranges(sh)[0][0]
    t = round((A[a]["start"] + A[a]["end"]) / 2, 2)
    x = 240
    if spec:
        import short_cut as SC
        boxes = SC.overlay_boxes(spec)
        for shot in spec.get("shots", []):
            s0 = float(shot.get("start", 0))
            if s0 <= t < s0 + float(shot.get("dur", 0)):
                mode, cx, _wf = SC.shot_focus(shot, boxes, float(spec.get("width", 1920)), float(spec.get("height", 1080)))
                if mode != "fit":
                    x = int(min(1920 - 1440, max(0, cx * 1920 - 720)))
                break
    return f"L{t}:{x}"


def advise(A: list[dict], tag: str, spec: dict | None = None, chapters: str = "", ask=None, tries: int = 2) -> tuple[dict, list]:
    """Gemini đề xuất, rồi cửa check_plan lọc cứng. Trả (plan v2, nhật ký loại)."""
    ask = ask or _ask_gemini
    prompt = ADVISE_PROMPT.format(playbook=playbook() or "(chưa có)",
                                  listing=_listing(A, spec), chapters=chapters.strip() or "(không có)", max_shorts=MAX_SHORTS,
                                  hook_types="; ".join(f"{k}: {v}" for k, v in HOOK_TYPES.items()))
    log, kept, note = [], [], ""
    for _ in range(tries):
        res = ask(prompt + note) or {}
        cands = [c for c in (res.get("shorts") or []) if isinstance(c, dict)]
        kept = []
        for c in cands:
            sc = c.get("scores") or {}
            low = [k for k in ("mo_tu_dung", "hook", "ba_nhip", "hinh_dong", "nguoi_moi") if float(sc.get(k, 0) or 0) < PASS]
            if low:
                log.append(f"{c.get('slug')}: bỏ vì bot tự chấm dưới {PASS:.0f} ở {', '.join(low)}"); continue
            sh = {"slug": re.sub(r"[^a-z0-9-]+", "-", str(c.get("slug", "short")).lower()).strip("-")[:48] or "short",
                  "title": norm_title(c.get("title", "")),
                  "hook_type": c.get("hook_type"), "lines": c.get("lines") or [], "payoff": str(c.get("payoff", "")).strip(),
                  "why": str(c.get("why", "")).strip(), "scores": sc, "part": "", "next": ""}
            if c.get("cold_open"):
                sh["cold_open"] = c["cold_open"]
            if c.get("story"):
                sh["story"] = True
            probe = {"v": 2, "shorts": [*(kept), sh]}
            errs = [m for k, lvl, m in check_plan(probe, A) if lvl == "LỖI" and k == len(kept) + 1]
            if errs:
                log.append(f"{sh['slug']}: bỏ vì {errs[0]}"); continue
            cv = c.get("cover") or {}
            sh["cover"] = {"frame": _cover_frame(A, spec, sh), "white": str(cv.get("white", "")).strip(),
                           "yellow": str(cv.get("yellow") or sh["title"].split("\\N")[-1]).strip(),
                           "label": str(cv.get("label", "SMART PENGUIN")).strip()}
            kept.append(sh)
            if len(kept) >= MAX_SHORTS:
                break
        if kept:
            break
        note = ("\n\nLẦN TRƯỚC KHÔNG ĐOẠN NÀO QUA CỬA: câu mở không được bắt đầu bằng từ nối hay đại từ chỉ đoạn trước, "
                "câu cuối phải khép bằng dấu chấm, độ dài 12 đến 90 giây (story tới 175), số câu có thật, không trùng.")
    plan = {"v": 2, "layout": "fill", "prefix": tag.split("-")[0][:12] or "short",
            "_ghi_chu": f"Bot cố vấn Short đề xuất {datetime.now(timezone.utc):%d/%m/%Y}, chờ Trọng duyệt, chưa đăng.",
            "shorts": kept}
    return plan, log


# ---------------------------------------------------------------- measure: đo lại sau 48 giờ

POSTS = Path(__file__).resolve().parent / "scripts/posts"


def advisor_ids(channel: str | None = None) -> dict[str, str]:
    """Short do chính bot cố vấn cắt (plan đăng có "advisor_cut": true) và đã lên YouTube: {mã video: tag}.
    Trọng 26/12: "Bot cố vấn short chỉ hoạt động khi video đầu tiên do bot cố vấn cắt thôi, còn lại những video từ trước thì chưa
    cần vì chưa có data thật kiểm chứng hiệu quả". Nên bot chỉ đo và rút kinh nghiệm từ các Short này, bỏ qua Short cũ."""
    out = {}
    for f in POSTS.glob("*.json"):
        if f.name.endswith(".state.json"):
            continue
        try:
            plan = json.loads(f.read_text(encoding="utf-8"))
            if not plan.get("advisor_cut") or not str((plan.get("youtube") or {}).get("item", "short")).startswith("short"):
                continue   # chỉ Short: video dài thuộc bot cố vấn video dài (2 cố vấn độc lập, Trọng 26/12)
            if plan.get("channel", DEFAULT_CHANNEL) != (channel or CHANNEL):
                continue   # Short của kênh khác: kênh nào đo kênh nấy (Trọng 27/12)
            st = json.loads(f.with_name(f.stem + ".state.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if st.get("yt_id"):
            out[st["yt_id"]] = plan.get("tag", f.stem)
    return out


def measure(hours_min: float = 48, hours_max: float = 96, ids: list[str] | None = None) -> list[dict]:
    """Đọc Short đã đăng trong khoảng giờ (hoặc theo ids), lấy lượt xem, lượt xem thật (engagedViews), % xem trung bình.
    Tỷ lệ ở lại = engagedViews / views (ước tỷ lệ không vuốt đi). Cần khoá YouTube có quyền yt-analytics.readonly;
    không có thì chỉ có lượt xem công khai, ghi rõ trong báo cáo."""
    import requests
    import social_upload as SU
    tok = SU._yt_token()
    H = {"Authorization": f"Bearer {tok}"}
    now = datetime.now(timezone.utc)
    mine = advisor_ids()   # chỉ Short do bot cắt cho đúng kênh đang đo; Short cũ, Short kênh khác không tính
    ids = [i for i in ids if i in mine] if ids else list(mine)
    if not ids:
        return []
    vs = requests.get("https://www.googleapis.com/youtube/v3/videos", params={"part": "snippet,statistics,contentDetails,status",
                      "id": ",".join(ids[:50])}, headers=H, timeout=60).json().get("items", [])
    rows = []
    for v in vs:
        if v.get("status", {}).get("privacyStatus") != "public":
            continue
        m = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", v["contentDetails"]["duration"])
        secs = (int(m.group(1) or 0) * 3600 + int(m.group(2) or 0) * 60 + int(m.group(3) or 0)) if m else 0
        pub = datetime.fromisoformat(v["snippet"]["publishedAt"].replace("Z", "+00:00"))
        age = (now - pub).total_seconds() / 3600
        if secs > 180 or not (hours_min <= age <= hours_max):
            continue
        rows.append({"id": v["id"], "title": v["snippet"]["title"], "seconds": secs, "hours": round(age),
                     "views": int(v.get("statistics", {}).get("viewCount", 0))})
    if not rows:
        return []
    start = (now - timedelta(days=10)).strftime("%Y-%m-%d")
    r = requests.get("https://youtubeanalytics.googleapis.com/v2/reports", headers=H, timeout=60, params={
        "ids": "channel==MINE", "startDate": start, "endDate": now.strftime("%Y-%m-%d"), "dimensions": "video",
        "filters": "video==" + ",".join(x["id"] for x in rows),
        "metrics": "views,engagedViews,averageViewDuration,averageViewPercentage"})
    if r.ok:
        got = {row[0]: row for row in r.json().get("rows", [])}
        for x in rows:
            g = got.get(x["id"])
            if g and g[1]:
                x.update({"an_views": g[1], "engaged": g[2], "avg_sec": g[3], "avg_pct": round(g[4], 1),
                          "stay": round(g[2] / g[1], 2)})
    else:
        for x in rows:
            x["note"] = f"chưa có quyền YouTube Analytics ({r.status_code}): chỉ có lượt xem công khai"
    return rows


def save_results(rows: list[dict]) -> None:
    """Ghi kết quả đo của kênh vào research.json để lần research sau đúc kết vào sổ tay (mục 5)."""
    db = _db()
    own = db.setdefault("own", {})
    mine = advisor_ids()
    for k in [k for k in own if k not in mine]:   # bỏ số đo Short cũ (trước bot), chưa phải dữ liệu kiểm chứng bot
        own.pop(k)
    for x in rows:
        if "stay" in x:
            own[x["id"]] = {k: x[k] for k in ("title", "seconds", "views", "stay", "avg_sec", "avg_pct", "hours") if k in x}
    _save_db(db)


# ---------------------------------------------------------------- research: tự xem Short thành công rồi đúc kết

WATCH_PROMPT = """Bạn là nhà nghiên cứu Short. Xem kỹ Short này (đã đạt {views} lượt xem, kênh {channel}, tiêu đề "{title}")
và mổ xẻ vì sao nó giữ người xem. Trả DUY NHẤT JSON, viết tiếng Việt, không dấu gạch dài:
{{"hook_loi": "nguyên văn câu nói hoặc chữ 2 giây đầu", "hook_hinh": "hình 2 giây đầu có gì, chuyển động gì",
 "dang_mo": "so_nguoc_doi | cau_hoi | ket_qua_truoc | doi_dau | goi_nguoi_xem | khac",
 "nhip": "bao lâu đổi hình hoặc nhịp 1 lần, các nhịp chính theo thứ tự",
 "cau_truc": "mở, giữa, chốt diễn ra thế nào", "ket": "kết kiểu gì (vòng lặp, câu chốt, treo phần sau)",
 "chu_tren_hinh": "chữ trên khung, phụ đề: to nhỏ, vị trí, tô màu", "do_dai_giay": 0,
 "vi_sao_thang": "2 đến 3 ý, gắn với thuật toán và hành vi người xem",
 "ap_dung": "1 đến 2 ý kênh {target} áp dụng được khi CẮT Short từ video dài hoạt hình chim cánh cụt (giọng gốc, không quay mới)"}}"""

SYNTH_PROMPT = """Bạn là bot cố vấn quản trị Short của kênh {name} (thị trường {market}). Hôm nay {today}. Sổ tay hiện tại:
{playbook}

Ghi chép các Short thành công đã xem, NHÓM THEO KÊNH NGUỒN (cùng thị trường {market}, JSON):
{by_source}

Kết quả Short của chính kênh đo sau 48 giờ (chỉ Short do bot cắt; rỗng = chưa có số đo):
{own}

Viết lại ĐÚNG 2 mục cuối của sổ tay, giữ nguyên tên mục:
"## 4. Mẫu rút từ Short thành công cùng phân khúc (bot research cập nhật)" và
"## 5. Kết quả Short của kênh (bot measure cập nhật)".
Luật tách kênh (Trọng 27/12, nội dung tuỳ quốc gia): mục 4 có 2 phần. "### 4a. Theo từng kênh nguồn": mỗi kênh nguồn 1 gạch riêng
(tên kênh, mẫu của kênh đó, ví dụ có số view), KHÔNG trộn mẫu kênh này vào kênh kia. "### 4b. Nguyên tắc chung": chỉ mẫu lặp lại ở
từ 2 kênh nguồn khác nhau trở lên, ghi rõ kênh nào. Không dùng ví dụ ngoài thị trường {market}. Mục 5 chỉ nói từ số đo ở trên; rỗng
thì ghi chưa có số đo, không suy đoán. Ghi ngày đúng hôm nay. Tổng 2 mục dưới 4.500 ký tự, tiếng Việt dễ hiểu, không dấu gạch
dài, không bịa số liệu. Trả DUY NHẤT JSON: {{"muc_4_5": "nội dung markdown của 2 mục, bắt đầu bằng ## 4."}}"""


def _db() -> dict:
    return json.loads(RESEARCH.read_text(encoding="utf-8")) if RESEARCH.exists() else {"seen": {}, "own": {}}


def _save_db(db: dict) -> None:
    RESEARCH.parent.mkdir(parents=True, exist_ok=True)
    RESEARCH.write_text(json.dumps(db, ensure_ascii=False, indent=1), encoding="utf-8")


def same_market(c: dict) -> bool:
    """Short của kênh nguồn cùng thị trường với kênh đang cố vấn: quốc gia kênh nguồn trùng, hoặc ngôn ngữ trùng và tiêu đề viết
    đúng chữ của ngôn ngữ đó (Short Hindi, Anh lọt vào kết quả tìm ở Việt Nam thì bỏ). Trọng 27/12: nội dung tuỳ quốc gia."""
    ch = CHANNELS[CHANNEL]
    country, lang = (c.get("country") or "").upper(), (c.get("lang") or "").lower()
    if country and country != ch["market"]:
        return False
    if lang and not lang.startswith(ch["lang"]):
        return False
    if ch["lang"] == "vi" and not re.search(r"[ăâđêôơưàáạảãèéẹẻẽìíịỉĩòóọỏõùúụủũỳýỵỷỹ]", (c.get("title") or "").lower()):
        return False   # tiêu đề không có chữ tiếng Việt: không phải Short của thị trường Việt Nam
    return bool(country or lang or ch["lang"] == "vi")


def find_winners(n: int = 6, days: int = 60, tok: str | None = None) -> list[dict]:
    """Tìm Short cùng phân khúc nhiều view (YouTube Data API), chưa xem lần nào."""
    import requests
    import social_upload as SU
    H = {"Authorization": f"Bearer {tok or SU._yt_token()}"}
    seen = _db().get("seen", {})
    ch = CHANNELS[CHANNEL]
    week = datetime.now(timezone.utc).isocalendar()[1]
    qs = [ch["queries"][(week * 4 + i) % len(ch["queries"])] for i in range(4)]
    region, lang = ch["market"], ch["lang"]
    after = (datetime.now(timezone.utc) - timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ")
    cands: dict[str, dict] = {}
    for q, min_views in qs:
        r = requests.get("https://www.googleapis.com/youtube/v3/search", headers=H, timeout=60, params={
            "part": "snippet", "q": q, "type": "video", "videoDuration": "short", "order": "viewCount", "maxResults": 15,
            "publishedAfter": after, "regionCode": region, "relevanceLanguage": lang})
        if not r.ok:
            print("   tìm Short lỗi:", r.status_code, r.text[:160]); continue
        ids = [i["id"]["videoId"] for i in r.json().get("items", []) if i["id"].get("videoId") not in seen]
        if not ids:
            continue
        vs = requests.get("https://www.googleapis.com/youtube/v3/videos", headers=H, timeout=60, params={
            "part": "snippet,statistics,contentDetails", "id": ",".join(ids)}).json().get("items", [])
        cc = {}
        cids = sorted({v["snippet"]["channelId"] for v in vs})
        if cids:
            for c in requests.get("https://www.googleapis.com/youtube/v3/channels", headers=H, timeout=60, params={
                    "part": "snippet", "id": ",".join(cids)}).json().get("items", []):
                cc[c["id"]] = c.get("snippet", {}).get("country", "")
        for v in vs:
            m = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", v["contentDetails"]["duration"])
            secs = (int(m.group(1) or 0) * 3600 + int(m.group(2) or 0) * 60 + int(m.group(3) or 0)) if m else 0
            views = int(v.get("statistics", {}).get("viewCount", 0))
            sn = v["snippet"]
            c = {"id": v["id"], "title": sn["title"], "channel": sn["channelTitle"], "channel_id": sn["channelId"],
                 "country": cc.get(sn["channelId"], ""), "lang": sn.get("defaultAudioLanguage") or sn.get("defaultLanguage") or "",
                 "views": views, "seconds": secs, "q": q}
            if secs <= 180 and views >= min_views and same_market(c):
                cands[v["id"]] = c
    return sorted(cands.values(), key=lambda x: -x["views"])[:n]


def _gemini_video(url: str, prompt: str) -> dict:
    """Gemini xem thẳng video YouTube công khai (file_data) và trả JSON. 26/12 (thread bot video dài): models.text là DANH
    SÁCH model, gọi thẳng bằng cả danh sách lỗi "unhashable type: list"; ống gọi chung advisor_gemini thử lần lượt.
    Trọng 26/12: bot Short và bot video dài là 2 cố vấn độc lập, không import nhau."""
    import advisor_gemini as AG
    return AG.video_json(url, prompt)


def research(n: int = 6, watch=None, ask=None, find=None) -> tuple[list[dict], bool]:
    """Xem n Short thành công mới, đúc kết lại mục 4, 5 của sổ tay. Trả (ghi chú, đã cập nhật sổ tay chưa)."""
    watch, ask, find = watch or _gemini_video, ask or _ask_gemini, find or find_winners
    db = _db()
    notes = []
    for c in find(n):
        try:
            note = watch(f"https://www.youtube.com/watch?v={c['id']}",
                         WATCH_PROMPT.format(views=c["views"], channel=c["channel"], title=c["title"],
                                             target=CHANNELS[CHANNEL]["name"]))
        except Exception as ex:
            print(f"   không xem được {c['id']}: {str(ex)[:120]}"); continue
        note = {**{k: c.get(k, "") for k in ("title", "channel", "channel_id", "country", "views", "seconds")}, **(note or {})}
        notes.append(note)
        db.setdefault("seen", {})[c["id"]] = {"title": c["title"], "channel": c["channel"], "channel_id": c.get("channel_id", ""),
                                              "country": c.get("country", ""), "views": c["views"],
                                              "at": datetime.now(timezone.utc).strftime("%Y-%m-%d")}
        db.setdefault("by_source", {}).setdefault(c.get("channel_id") or c["channel"], {"channel": c["channel"], "notes": []})[
            "notes"].append({k: note.get(k) for k in ("title", "views", "dang_mo", "hook_loi", "nhip", "ket", "vi_sao_thang")})
    _save_db(db)
    mine = advisor_ids()   # mục 5 chỉ dựa trên Short do bot cắt (Trọng 26/12), Short cũ không tính
    own_bot = {k: v for k, v in db.get("own", {}).items() if k in mine}
    if not notes and not own_bot:
        return notes, False
    ch = CHANNELS[CHANNEL]
    pb = playbook()
    out = (ask(SYNTH_PROMPT.format(playbook=pb, name=ch["name"], market=ch["market"],
                                   today=datetime.now(timezone.utc).strftime("%d/%m/%Y"),
                                   by_source=json.dumps(db.get("by_source", {}), ensure_ascii=False, indent=1),
                                   own=json.dumps(own_bot, ensure_ascii=False, indent=1))) or {}).get("muc_4_5", "")
    if not own_bot:   # chưa có số đo thật: mục 5 do máy viết, không để model đoán (lần 27/12 model bịa số và bài học)
        out = out.split("\n## 5.")[0].rstrip() + "\n\n" + section5_empty()
    if not update_playbook(out):
        return notes, False
    return notes, True


def section5_empty() -> str:
    return ("## 5. Kết quả Short của kênh (bot measure cập nhật)\n\n"
            "Luật Trọng 26/12: chỉ đo và rút kinh nghiệm từ Short do CHÍNH BOT cắt cho kênh này. Chưa có Short nào của bot đủ 48 giờ, "
            "nên chưa có số đo và chưa có bài học. Không dùng số Short cũ để chấm.")


def update_playbook(new45: str) -> bool:
    """Thay mục 4 và 5 của sổ tay, giữ nguyên mục 1 đến 3 (nền). Bỏ qua nếu bản mới sai khung hoặc quá dài."""
    new45 = (new45 or "").strip()
    if not new45.startswith("## 4.") or "## 5." not in new45 or len(new45) > 6500 or re.search("[\u2013\u2014]", new45):
        print("   bản đúc kết mới không đúng khung, giữ sổ tay cũ")
        return False
    pb = playbook()
    head = pb.split("\n## 4.")[0].rstrip() if "\n## 4." in pb else pb.rstrip()
    PLAYBOOK.write_text(head + "\n\n" + new45 + "\n", encoding="utf-8")
    return True


def report(rows: list[dict]) -> str:
    if not rows:
        return "🐧 Bot cố vấn Short: chưa có Short nào do bot cắt đăng 48 đến 96 giờ trước (Short cũ không tính, theo luật Trọng 26/12)."
    out = ["🐧 Bot cố vấn Short: đo lại sau 48 giờ"]
    for x in sorted(rows, key=lambda r: r.get("stay", 1)):
        if "stay" in x:
            flag = "✅" if x["stay"] >= STAY_OK else "⚠️ xem lại câu mở"
            out.append(f"{flag} {x['title'][:60]}: {x['views']} lượt xem, {round(x['stay'] * 100)}% ở lại sau giây đầu, "
                       f"xem trung bình {x['avg_sec']} giây ({x['avg_pct']}%)")
        else:
            out.append(f"• {x['title'][:60]}: {x['views']} lượt xem ({x.get('note', 'chưa có số liệu sâu')})")
    out.append(f"Mốc: từ {round(STAY_OK * 100)}% người ở lại là ổn, từ 80% là tốt. Dưới mốc: so câu mở với Short thắng để rút kinh nghiệm.")
    return "\n".join(out)


def preview(shorts: Path, covers: Path, out: Path) -> int:
    """Bước 7: ảnh xem thử trên điện thoại + tự kiểm vùng an toàn. Trả 1 nếu có chữ, logo bị app che."""
    import phone_preview as PP
    import short_cut as SC
    bad = PP.safe_issues(SC.short_layout_boxes())
    for b in bad:
        print("[LỖI] Short:", b)
    cvs = sorted(covers.glob("*.jpg"))
    if cvs:
        print(PP.preview_covers(cvs, out / "00-bia-tren-luoi-kenh.jpg"))
    for f in sorted(shorts.glob("*.mp4")):
        pre = "-".join(f.stem.split("-")[:2])
        print(PP.preview_short(f, out / (f.stem + ".jpg"), next((c for c in cvs if c.stem.startswith(pre)), None), t=1.2))
    return 1 if bad else 0


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Bot cố vấn quản trị Short")
    sp = p.add_subparsers(dest="cmd", required=True)
    x = sp.add_parser("advise", help="đề xuất plan Short v2 từ lời video dài (Gemini + cửa 5 câu hỏi)")
    x.add_argument("--align", required=True); x.add_argument("--tag", required=True); x.add_argument("--out", required=True)
    x.add_argument("--spec"); x.add_argument("--chapters")
    x = sp.add_parser("check", help="soát 1 plan theo 5 câu hỏi")
    x.add_argument("--align", required=True); x.add_argument("--plan", required=True)
    x = sp.add_parser("measure", help="đo lại Short đăng 48 đến 96 giờ trước")
    x.add_argument("--hours-min", type=float, default=48); x.add_argument("--hours-max", type=float, default=96)
    x.add_argument("--ids", help="danh sách id cách nhau dấu phẩy (bỏ qua lọc theo giờ đăng)")
    x.add_argument("--telegram", action="store_true")
    x = sp.add_parser("preview", help="xem thử Short, ảnh bìa trên điện thoại (lưới kênh, giao diện app), tự kiểm vùng an toàn")
    x.add_argument("--shorts", default="out/shorts"); x.add_argument("--covers", default="out/covers"); x.add_argument("--out", default="out/previews")
    x = sp.add_parser("research", help="tự xem Short thành công cùng phân khúc, đúc kết lại sổ tay")
    x.add_argument("--n", type=int, default=6); x.add_argument("--telegram", action="store_true")
    for x in sp.choices.values():
        x.add_argument("--channel", help=f"kênh: {', '.join(CHANNELS)} (đo, research để trống = lần lượt từng kênh, tách riêng)")
    a = p.parse_args(argv)
    chans = [a.channel] if a.channel else list(CHANNELS)
    set_channel(a.channel)

    if a.cmd == "preview":
        return preview(Path(a.shorts), Path(a.covers), Path(a.out))
    if a.cmd == "measure":
        for ck in chans:   # kênh nào đo kênh nấy, ghi vào kho của kênh đó
            set_channel(ck)
            rows = measure(a.hours_min, a.hours_max if not a.ids else 1e9, a.ids.split(",") if a.ids else None)
            save_results(rows)
            msg = f"[{CHANNELS[ck]['name']}] " + report(rows); print(msg)
            if a.telegram and rows:
                import insight_publish as PB
                PB.tg_text(msg)
        return 0
    if a.cmd == "research":
        for ck in chans:   # mỗi kênh chỉ research Short cùng thị trường của nó
            set_channel(ck)
            notes, updated = research(a.n)
            lines = [f"🔎 Bot cố vấn Short [{CHANNELS[ck]['name']}, thị trường {CHANNELS[ck]['market']}] đã xem {len(notes)} Short "
                     "thành công" + (", sổ tay của kênh đã cập nhật." if updated else ", sổ tay giữ nguyên.")]
            lines += [f"• {x['title'][:60]} ({x['channel']}, {x['views']:,} view): {str(x.get('vi_sao_thang', ''))[:140]}" for x in notes]
            msg = "\n".join(lines); print(msg)
            if a.telegram:
                import insight_publish as PB
                PB.tg_text(msg)
        return 0
    A = json.loads(Path(a.align).read_text(encoding="utf-8"))
    if a.cmd == "check":
        plan = json.loads(Path(a.plan).read_text(encoding="utf-8"))
        res = check_plan(plan, A)
        for k, lvl, msg in res:
            print(f"[{lvl}] Short {k}: {msg}")
        print("QUA CỬA" if not any(l == "LỖI" for _k, l, _m in res) else "CHƯA QUA CỬA")
        return 1 if any(l == "LỖI" for _k, l, _m in res) else 0
    spec = json.loads(Path(a.spec).read_text(encoding="utf-8")) if a.spec and Path(a.spec).exists() else None
    chapters = Path(a.chapters).read_text(encoding="utf-8") if a.chapters and Path(a.chapters).exists() else ""
    plan, log = advise(A, a.tag, spec, chapters)
    for line in log:
        print("  loại:", line)
    for k, sh in enumerate(plan["shorts"], 1):
        print(f"{k}. {sh['title'].replace(chr(92) + 'N', ' ')} | {sh['hook_type']} | câu {sh['lines']}"
              f"{' | mở bằng câu ' + str(sh['cold_open']) if sh.get('cold_open') else ''} | {duration(A, sh)} giây | {sh['payoff']}")
    if not plan["shorts"]:
        print("Không đoạn nào qua cửa: không ghi plan.")
        return 1
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(plan, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Ghi {a.out}: {len(plan['shorts'])} Short")
    return 0


if __name__ == "__main__":
    sys.exit(main())
