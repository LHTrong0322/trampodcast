"""Bot cố vấn video dài (Trọng duyệt 25/12 "Áp dụng cả 9", theo bản "Cố vấn video dài cho Smart Penguin Insights").

Trọng 25/12: "tôi cần cả bot cố vấn cho video dài luôn, hãy research những video thành công và so sánh với những video dài
đã push trên kênh, nghiên cứu (cả thuật toán) để đưa ra những lời khuyên cho bot đạo diễn dựng video dài khi cần và cả cho
tôi luôn để nâng cao chất lượng theo thời gian"; "cố vấn này cần hiểu thuật toán, hành vi user và cách đọc + research những
video thành công để đúc kết".

Lý do: video dài giữ chân ổn (xem trung bình 27,7 đến 41,1%) nhưng chỉ 29 đến 374 view: yếu ở tiêu đề (không xung đột, kết
bằng dấu hỏi), hook dài trước lời hứa, chủ đề rời rạc. Cùng khung (không chung kiến thức) với bot cố vấn Short: sổ tay 5 mục,
cửa luật cứng, đo sau khi đăng, research video thành công rồi đúc kết.

Lệnh:
  python long_advisor.py check --script scripts/<tên>-approved.json [--board boards/<tên>.py]   # cửa luật cứng, không cần key
  python long_advisor.py check --draft scripts/<tên>-draft.md                                  # nháp trước khi gửi Trọng
  python long_advisor.py advise --script ... | --draft ... [--board ...] [--out file.json]      # Gemini chấm + 3 cặp tiêu đề, bìa
  python long_advisor.py track --id <yt id> --title "..."       # đưa video dài làm theo bài học vào danh sách đo
  python long_advisor.py measure [--ids a,b] [--telegram]       # đo video trong danh sách sau 48 giờ và 7 ngày (YouTube Analytics)
  python long_advisor.py research [--n 4] [--telegram]          # xem video dài thành công, đúc kết sổ tay, 3 lời khuyên cho Trọng
  python long_advisor.py study --ids a,b                        # mổ xẻ trọn video thành công: kể chuyện, dựng hình, viết kịch bản

Trọng 26/12: "giờ chỉ học từ video thành công và áp dụng, đợi video đầu tiên được áp dụng test thành quả rồi cải tiến tiếp".
Bot KHÔNG chấm, không rút bài học từ video dài cũ của kênh (chưa có data thật kiểm chứng). Chỉ đo video trong
scripts/long-advisor/theo-doi.json (video dài làm theo bài học, thêm bằng lệnh track khi đặt lịch); danh sách trống thì không đo,
không nhắn Telegram, mục 5 sổ tay ghi "chờ video đầu tiên".

Bot chỉ ĐỀ XUẤT: không sửa kịch bản đã duyệt, không đăng, không đổi lịch, không đổi tiêu đề hay bìa trên kênh.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CO_VAN = ROOT / "scripts/long-advisor"
PLAYBOOK = CO_VAN / "playbook.md"      # thuật toán, hành vi người xem, luật Trọng duyệt, mẫu thành công, kết quả kênh
RESEARCH = CO_VAN / "research.json"    # video đã xem (không xem lại), kết quả đo video trong danh sách theo dõi
TRACK = CO_VAN / "theo-doi.json"       # Trọng 26/12: chỉ đo video dài làm theo bài học (thêm bằng lệnh track)

WPS = 3.1                 # giọng Ludo đọc khoảng 3,1 chữ mỗi giây (NVDA 2.120 chữ = 688 giây, Trump 1.842 chữ = 576 giây)
HOOK_MAX_WORDS = 90       # luật 1: lời hứa xong trong khoảng 30 giây
LEN_MIN = 6 * 60          # dưới 6 phút: gợi ý (mục tiêu 8 đến 12 phút)
LEN_SOFT = 12.5 * 60      # quá 12,5 phút: cảnh báo (luật 3)
LEN_MAX = 20 * 60         # quá 20 phút: lỗi (trừ clone)
TITLE_MAX = 70
MAX_SECTIONS = 10         # nhiều đoạn ngang nhau = nhiều quyết định mỏng (Trump 13 đoạn)
PACE_MAX_WORDS = 40       # bảng phân cảnh: hơn khoảng 13 giây không đổi hình hoặc bật món mới thì cảnh báo (26/12: video
                          # thành công đổi cảnh mỗi 2 đến 4 giây, Chú Béo chậm nhất 10 giây)
PACE_AVG_WORDS = 13       # trung bình quá khoảng 4 giây mới có 1 thay đổi hình thì gợi ý dày thêm
NUM_SHOWN = 0.6           # con số đọc lên phải hiện thành nhãn ngay lúc đọc (Atlas Napkin, Chú Béo): dưới 60% thì gợi ý
BANTER_GAP = 120          # thoại chen: 7/10 video thành công có, cứ 45 đến 120 giây một lần
SENT_MAX = 22             # câu dài trung bình quá 22 chữ thì gợi ý cắt (video thành công: câu ngắn, động từ mạnh)
INTRO_OK = 0.60           # đo: còn từ 60% người xem sau 30 giây là ổn
AVG_OK = 30.0             # đo: xem trung bình từ 30% là ổn
PASS = 8.0

LOI, CB, GY = "LỖI", "CẢNH BÁO", "GỢI Ý"

PROMISE = re.compile(r"(hết|cuối|xem hết|xem tới|xem đến)\s+(video|bí quyết|phần)|\b(bạn|các bạn|mọi người|anh em)\s+sẽ\s+"
                     r"(biết|có|hiểu|thấy|nhận|nắm)|\bmình sẽ (kể|chỉ|cho bạn|giải)", re.I)
NUMWORD = re.compile(r"\d|\b(một|hai|ba|bốn|sáu|bảy|tám|chín|mười|mươi|trăm|nghìn|ngàn|triệu|tỷ|phần trăm)\b", re.I)
TIME_OPEN = re.compile(r"^\s*(vào\s+)?((năm|ngày|tháng|hồi|thập niên|thế kỷ)\s+[^\s,]*\d|ngày xưa|ngày xửa|thuở|từ thuở)", re.I)
YEAR = re.compile(r"\b(1[5-9]\d\d|20\d\d)\b")
TITLE_BAD = re.compile(r"^\s*tóm tắt\b|\(\s*bài học", re.I)
SOURCE = re.compile(r"\btheo\s+(bộ|tổng cục|khảo sát|báo cáo|số liệu|nghiên cứu|thống kê|dữ liệu|forbes|bloomberg|reuters|"
                    r"cnbc|wsj|new york times|báo|tạp chí|hồ sơ)\b|\bnguồn\s*:", re.I)
# câu cuối đoạn kéo người xem sang đoạn sau (luật 21/12): câu hỏi, nút thắt, hé chuyện sắp tới
BRIDGE = re.compile(r"[?:]|\b(sau đây|đây mới|đầu tiên|cuối cùng|một thứ|một điều|một điểm|một chữ|mới là|câu trả lời|chưa|"
                    r"sẽ|tiếp|thì sao|xem|nhưng|thế nhưng|vậy mà|chưa ai|không ai ngờ|không ai biết|ít ai biết|điều gì|chuyện gì|sắp|"
                    r"tiếp theo|liệu|bí mật|mới chỉ là|chưa phải|cho tới khi|cho đến khi|đó là lúc|và rồi|rồi một ngày|"
                    r"cái giá|sai lầm|bước ngoặt|lại|vẫn|mới thật sự|thật sự bắt đầu|câu hỏi là)\b", re.I)
# câu mở đoạn cần ngữ cảnh đoạn trước (luật 25/12: đầu đoạn tự đứng được để cắt Short). Bản riêng của bot video dài,
# không import bot Short (Trọng 26/12: "đây là 2 cố vấn độc lập").
WEAK_OPEN = re.compile(
    r"^\s*(nhưng|và|còn|rồi|vậy|vậy nên|thế nên|thế là|vì vậy|vì thế|do đó|bởi vậy|chính vì|nên|mà|thì|cũng|"
    r"đúng lúc đó|lúc đó|khi đó|sau đó|ngay sau đó|từ đó|tiếp theo|tiếp đó|ngoài ra|thêm nữa|"
    r"thứ nhất|thứ hai|thứ ba|thứ tư|thứ năm|thứ sáu|thứ bảy|đầu tiên là|cuối cùng là|"
    r"điều đó|việc đó|chuyện đó|cái đó|ông ấy|bà ấy|anh ấy|cô ấy|ông ta|họ|nó|như đã nói|như phần trước|quay lại)\b[\s,:]",
    re.I)
COMMENT_ASK = re.compile(r"\?|\b(theo bạn|bạn nghĩ|bạn thấy sao|bạn chọn|bạn sẽ chọn)\b", re.I)
QUESTION = re.compile(r"[^.!?…]*\?")
LIST_HEAD = re.compile(r"\b(\d+|ba|bốn|năm|sáu|bảy)\s+(sự thật|điều|bí mật|bài học|lý do|điểm)\b", re.I)
LISTY = re.compile(r"^\s*((bí quyết|mô hình|cách|bước|sai lầm|lý do|điều|nước đi|bài học)\s*(số\s*)?\d+|\d+\s*[.:)])", re.I)

# luật 5: 2 cụm chủ đề đang có tín hiệu (từ khoá thô, chỉ để gợi ý)
CLUSTERS = {
    "huyền thoại đầu tư và tỷ phú": ["buffett", "munger", "trump", "tỷ phú", "musk", "bezos", "rockefeller", "soros", "jensen",
                                    "đế chế", "huyền thoại", "berkshire", "dalio", "lynch", "graham", "tỷ đô", "nghìn tỷ đô"],
    "tiền lương và làm giàu của người trẻ Việt": ["lương", "làm thuê", "kinh doanh nhỏ", "tiết kiệm", "thu nhập", "gen z",
                                                  "người trẻ", "tự do tài chính", "nghỉ hưu", "chi tiêu", "buôn bán", "làm giàu",
                                                  "thụ động", "vốn nhỏ", "mua nhà", "nợ"],
}


# ---------------------------------------------------------------- đọc kịch bản (JSON đã duyệt hoặc nháp .md)

def words(t: str) -> int:
    return len(re.findall(r"\S+", t or ""))


def sentences(t: str) -> list[str]:
    t = re.sub(r"\[NGHỈ[^\]]*\]", " ", t or "")
    return [s.strip() for s in re.split(r"(?<=[.!?…])\s+", t.strip()) if s.strip()]


def parse_draft(md: str) -> dict:
    """Nháp .md theo khuôn Bước 1 (## Tiêu đề, ## Hook + lời hứa, ## Mở đầu, ## Phần n: ..., ## Kết) thành dạng giống JSON.
    Lấy lời trong các khối "Lời đọc:" (tới "Chữ trên hình", "##" hoặc "---")."""
    plan: dict = {"title": "", "hook": "", "intro": "", "sections": [], "outro": ""}
    head, buf, reading = "", [], False
    blocks: list[tuple[str, str, list[str]]] = []   # (tiêu đề mục, lời đọc, các dòng thô)
    raw: list[str] = []

    def flush():
        if head:
            blocks.append((head, " ".join(x.strip() for x in buf if x.strip()), list(raw)))

    for line in md.splitlines():
        s = line.strip()
        if s.startswith("## "):
            flush()
            head, buf, raw, reading = s[3:].strip(), [], [], False
            continue
        raw.append(line)
        if s.startswith("---"):
            reading = False
            continue
        if re.match(r"^(chữ trên hình|hình|ảnh bìa|thẻ|cảnh)\b", s, re.I):
            reading = False
            continue
        m = re.match(r"^lời đọc\s*:\s*(.*)$", s, re.I)
        if m:
            reading = True
            if m.group(1):
                buf.append(m.group(1))
            continue
        if reading and s and not s.startswith("- "):
            buf.append(s)
    flush()
    for h, text, lines in blocks:
        hl = h.lower()
        if hl.startswith("tiêu đề"):
            cand = [re.sub(r"^[-*\d.)\s]+", "", x).strip() for x in lines if x.strip()]
            plan["title"] = cand[0] if cand else ""
        elif "hook" in hl:
            plan["hook"] = text
        elif hl.startswith("mở đầu"):
            plan["intro"] = text
        elif hl.startswith("kết") or "outro" in hl:
            plan["outro"] = text
        elif text and (hl.startswith("phần") or re.match(r"^\d", hl)):
            name = re.sub(r"^phần\s*\d+\s*[:.]\s*", "", h, flags=re.I)
            name = re.sub(r"\s*\((khoảng|~)[^)]*\)\s*$", "", name).strip()
            plan["sections"].append({"heading": name, "narration": text})
    if re.search(r"^\W*(nguồn video|source_video|clone)\b", md, re.I | re.M) or re.search(r"\bdịch sát\b", md, re.I):
        plan["clone"] = True
    return plan


def load(script: str | None = None, draft: str | None = None) -> dict:
    if script:
        return json.loads((ROOT / script).read_text(encoding="utf-8")) if not Path(script).is_absolute() else \
            json.loads(Path(script).read_text(encoding="utf-8"))
    p = Path(draft) if Path(draft).is_absolute() else ROOT / draft
    return parse_draft(p.read_text(encoding="utf-8"))


def all_text(plan: dict) -> str:
    parts = [plan.get("hook", ""), plan.get("intro", "")] + [s.get("narration", "") for s in plan.get("sections") or []]
    return " ".join(p for p in parts + [plan.get("outro", "")] if p)


def est_seconds(plan: dict) -> float:
    return round(words(all_text(plan)) / WPS, 1)


def is_clone(plan: dict) -> bool:
    return bool(plan.get("clone") or plan.get("source_video"))


def clusters(plan: dict) -> list[str]:
    t = " ".join([plan.get("title", ""), plan.get("theme", ""), plan.get("description", ""), plan.get("hook", "")]).lower()
    return [name for name, kws in CLUSTERS.items() if any(k in t for k in kws)]


# ---------------------------------------------------------------- cửa luật cứng (không cần key, AI nào cũng chạy được)

def check_plan(plan: dict, clone: bool | None = None) -> list[tuple[str, str]]:
    """Trả [(mức, lời)]. LỖI = phải sửa trước khi gửi Trọng; CẢNH BÁO = nên sửa; GỢI Ý = cân nhắc.
    Video clone (dịch theo bản gốc) hạ các luật hook, độ dài, tiêu đề xuống cảnh báo vì Trọng chốt bám gốc từng video."""
    clone = is_clone(plan) if clone is None else clone
    soft = CB if clone else LOI
    out: list[tuple[str, str]] = []
    hook = (plan.get("hook") or "").strip()

    # luật 1: hook 30 giây
    if not hook:
        out.append((LOI, "thiếu hook (câu mở + lời hứa)"))
    else:
        m = PROMISE.search(hook)
        if not m:   # 26/12: lời hứa dạng câu hỏi lớn cũng được (Atlas Napkin Buffett 683 nghìn view: "Vậy làm thế nào...?")
            q = next((x for x in QUESTION.finditer(hook) if words(x.group()) >= 6), None)
            m = q
        if not m:
            before = words(hook)
            if PROMISE.search(plan.get("intro") or ""):
                out.append((CB, "lời hứa nằm sau lời chào kênh: đưa lên hook, trước lời chào (luật 1)"))
            else:
                out.append((soft, "hook chưa có lời hứa \"Hết video này, bạn sẽ biết...\" (luật 1)"))
        else:
            before = words(hook[:m.start()])
        if before > HOOK_MAX_WORDS:
            out.append((soft, f"hook dài {before} chữ trước lời hứa (khoảng {before / WPS:.0f} giây), tối đa {HOOK_MAX_WORDS} "
                              "chữ: nói kết quả hoặc nghịch lý có số trước, chi tiết để sau lời hứa (luật 1)"))
        s0 = (sentences(hook) or [""])[0]
        if TIME_OPEN.match(s0) and not NUMWORD.search(YEAR.sub("", TIME_OPEN.sub("", s0, count=1))):
            out.append((CB, f"câu đầu mở bằng bối cảnh thời gian: {s0[:70]!r}. Mở bằng kết quả hoặc nghịch lý có số (luật 1)"))
        elif not NUMWORD.search(s0) and "?" not in s0:
            out.append((CB, f"câu đầu chưa có con số, nghịch lý hay câu hỏi: {s0[:70]!r} (luật 1)"))

    # luật 3: độ dài
    secs = est_seconds(plan)
    if secs > LEN_MAX:
        out.append((soft, f"dài khoảng {secs / 60:.1f} phút, mục tiêu 8 đến 12 phút: cắt đoạn ít giá trị (luật 3)"))
    elif secs > LEN_SOFT:
        out.append((CB, f"dài khoảng {secs / 60:.1f} phút, mục tiêu 8 đến 12 phút: chỉ giữ nếu đoạn nào cũng có lý do (luật 3)"))
    elif 0 < secs < LEN_MIN:
        out.append((GY, f"ngắn khoảng {secs / 60:.1f} phút: kênh cần giờ xem, xem có ý nào đáng kể sâu hơn (luật 3)"))

    # luật 4: tiêu đề
    title = (plan.get("title") or "").strip()
    if not title:
        out.append((CB, "chưa có tiêu đề"))
    else:
        if TITLE_BAD.search(title):
            out.append((soft, f"tiêu đề kiểu \"Tóm tắt...\" hoặc \"(bài học...)\" không cho người xem lý do bấm: {title!r} (luật 4)"))
        if title.rstrip(" .").endswith("?") and not clone:
            out.append((CB, f"tiêu đề kết bằng dấu hỏi (nhóm này chỉ 0,82 lần mức trung bình): {title!r} (luật 4)"))
        if len(title) > TITLE_MAX:
            out.append((CB, f"tiêu đề {len(title)} ký tự, tối đa {TITLE_MAX}"))
        if not re.search(r"\d", title) and not clone:
            out.append((GY, "tiêu đề chưa có con số: thử khung \"tên lớn + động từ mạnh + con số\" (luật 4)"))

    # luật 2: một câu hỏi lớn, không rải nhiều quyết định mỏng
    secs_list = plan.get("sections") or []
    if len(secs_list) > MAX_SECTIONS:
        out.append((CB, f"{len(secs_list)} đoạn: dễ thành nhiều quyết định mỏng ngang nhau, gộp quanh 1 câu hỏi lớn (luật 2)"))
    heads = [s.get("heading", "") for s in secs_list]
    if len(heads) >= 6 and sum(1 for h in heads if LISTY.match(h)) >= 0.6 * len(heads):
        out.append((GY, "video dạng danh sách: cần 1 câu chuyện khung chạy suốt từ hook tới kết (luật 2)"))

    # câu nối cuối đoạn (luật 21/12) và câu mở tự đứng đầu đoạn (luật 25/12, để cắt Short)
    weak = WEAK_OPEN
    no_bridge = []
    for k, s in enumerate(secs_list, 1):
        ss = sentences(s.get("narration", ""))
        if not ss:
            continue
        if k < len(secs_list) and not BRIDGE.search(ss[-1]):
            no_bridge.append(k)
        if weak is not None and weak.match(ss[0]):
            out.append((CB, f"đoạn {k} mở bằng câu cần ngữ cảnh {ss[0][:50]!r}: câu nối để cuối đoạn trước, đầu đoạn là câu tự "
                            "đứng có số hoặc nghịch lý (luật 25/12, để cắt Short)"))
    if no_bridge:   # máy chỉ đoán được câu nối qua từ khoá: nhiều đoạn thiếu mới cảnh báo, ít thì gợi ý (bot advise chấm kỹ)
        lvl = CB if len(no_bridge) > max(1, (len(secs_list) - 1) // 2) else GY
        out.append((lvl, f"đoạn {', '.join(map(str, no_bridge))} kết có vẻ chưa có câu nối kéo sang đoạn sau (câu hỏi, nút thắt, "
                         "\"nhưng...\", hé chuyện sắp tới) (luật 21/12)"))

    # luật đã có: không tóm tắt chương, không câu bài học, không giọng phòng thủ, không nguồn, không gạch dài
    try:
        import video_lint as VL
        if not plan.get("speak_headings"):
            out += [(LOI, x) for x in VL.lesson_issues(plan)]
        out += [(LOI, x) for x in VL.hedge_issues([plan.get("hook", ""), plan.get("intro", ""), plan.get("outro", "")]
                                                  + sentences(" ".join(s.get("narration", "") for s in plan.get("sections") or [])))]
    except Exception as ex:
        out.append((GY, f"bỏ qua soát video_lint: {str(ex)[:80]}"))
    m = SOURCE.search(all_text(plan))
    if m:
        t = all_text(plan)
        out.append((LOI, f"nêu nguồn trong lời đọc {t[max(0, m.start() - 20):m.start() + 50]!r}: Trọng 23/12 bỏ mọi nguồn"))
    if re.search("[\u2013\u2014]", all_text(plan) + title):
        out.append((LOI, "có dấu gạch dài: thay bằng dấu phẩy hoặc dấu hai chấm"))

    # bài học từ 10 video dài thành công (26/12, scripts/long-advisor/study/) và hậu kỳ của chúng (postprod/)
    out += lesson_checks(plan, clone)
    out += post_checks(plan, clone)

    # luật 5: cụm chủ đề
    if not clone and not clusters(plan):
        out.append((GY, "chủ đề chưa thuộc 2 cụm đang có tín hiệu (huyền thoại đầu tư và tỷ phú; tiền lương và làm giàu của người "
                        "trẻ Việt): nhớ có Short cùng chủ đề và playlist để YouTube nối đề xuất (luật 5)"))
    return out


def lesson_checks(plan: dict, clone: bool = False) -> list[tuple[str, str]]:
    """Bài học mổ xẻ từ 10 video dài thành công cùng phân khúc (Trọng 26/12). Chỉ cảnh báo, gợi ý: không chặn kịch bản."""
    out: list[tuple[str, str]] = []
    secs_list = plan.get("sections") or []
    secs = est_seconds(plan)
    # thoại chen: nhân vật phụ hỏi ngây ngô để nhân vật chính giải thích, mỗi 45 đến 120 giây
    text_sents = set(sentences(all_text(plan)))
    vl = [k for k in (plan.get("voice_lines") or {}) if k]
    missing = [k for k in vl if k not in text_sents]
    if missing:
        out.append((CB, f"voice_lines có câu không khớp nguyên văn lời đọc (sẽ đọc nhầm giọng): {missing[0][:60]!r}"))
    if secs >= 6 * 60:
        lvl = GY if clone else CB
        if not vl:
            out.append((lvl, "chưa có thoại chen: 7/10 video dài thành công cùng phân khúc có nhân vật phụ hỏi ngây ngô hoặc phản "
                             "biện cứ 45 đến 120 giây (Atlas Napkin \"Anh trừ thuế cả chiếc xe đạp sao?\", Bò hỏi Gấu). Thêm câu "
                             "vào voice_lines, dùng nó để giải thích thuật ngữ và đổi nhịp"))
        elif secs / len(vl) > BANTER_GAP * 1.5:
            out.append((GY, f"thoại chen thưa (khoảng {secs / len(vl):.0f} giây mới có 1 câu): mục tiêu cứ 45 đến 120 giây một lần"))
    # kết vòng về hook: con số chốt hoặc hình ảnh mở đầu, rồi câu hỏi bình luận cụ thể
    end = " ".join(sentences(" ".join(s.get("narration", "") for s in secs_list[-1:]))[-4:] + [plan.get("outro", "")])
    hook_nums = set(re.findall(r"\d[\d.,]*", plan.get("hook") or ""))
    if secs_list and hook_nums and not hook_nums & set(re.findall(r"\d[\d.,]*", end)):
        out.append((GY, "đoạn kết chưa quay về con số hay hình ảnh ở hook: video thành công kết vòng (Atlas Napkin: 1.000 đô thành "
                        "55 triệu đô, quay lại bữa sáng McDonald's; Chú Béo quay lại ông bán bánh mì)"))
    if secs_list and not COMMENT_ASK.search(end):
        out.append((GY, "kết chưa có câu hỏi bình luận cụ thể, hỏi trải nghiệm thật của người xem (Bò và Gấu: \"Các bác đã dùng "
                        "bao nhiêu sản phẩm của Vin rồi?\")"))
    # mạch kể theo thời gian, không chen đoạn danh sách lạc khỏi chuyện
    if not clone and len(secs_list) >= 3:
        listy = [k for k, s in enumerate(secs_list, 1) if LIST_HEAD.search(s.get("heading", ""))]
        if listy and len(listy) < len(secs_list):
            out.append((GY, f"đoạn {', '.join(map(str, listy))} kiểu \"N sự thật, N điều\" chen giữa câu chuyện: video thành công "
                            "kể liền mạch theo thời gian, ý đó lồng vào đúng mốc chuyện"))
    # câu ngắn
    ss = sentences(all_text(plan))
    if ss:
        avg = sum(words(x) for x in ss) / len(ss)
        if avg > SENT_MAX:
            out.append((GY, f"câu dài trung bình {avg:.0f} chữ: video thành công dùng câu ngắn, động từ mạnh, cắt bớt câu ghép"))
    return out


STOP = {"và", "của", "là", "có", "không", "một", "những", "các", "cho", "với", "được", "đã", "thì", "mà", "này", "the", "a", "of",
        "how", "to", "in", "bạn", "ai", "gì", "nào", "sao", "vì", "để", "tỷ", "triệu", "nghìn", "ngàn", "đô", "đồng", "usd", "tr", "vs",
        "billion", "million", "trillion"}


def post_checks(plan: dict, clone: bool = False) -> list[tuple[str, str]]:
    """Hậu kỳ học từ 10 video dài thành công (Trọng 26/12, scripts/long-advisor/postprod/). Chỉ gợi ý: bìa ít chữ, tiêu đề và
    bìa không lặp chữ, bình luận ghim là câu hỏi lấy từ chuyện, 2 dòng đầu mô tả nhắc nghịch lý có số, tên chương là nhịp chuyện."""
    out: list[tuple[str, str]] = []
    title = (plan.get("title") or "").strip()
    bia = " ".join(str(plan.get(k) or "") for k in ("thumb_stat", "thumb_text", "thumb_tag")).strip()
    if bia and words(bia) > 10:
        out.append((GY, f"chữ trên bìa (nếu đều lên bìa) {words(bia)} chữ ({bia[:60]!r}): bìa video thành công 0 đến 6 chữ, thường 1 đến 4, nổi nhất là 1 "
                        "con số hoặc mốc năm (\"$5.5 BILLION\", \"1930, 2026\", \"$7B, $800B, $???\")"))
    if title and bia and not clone:
        tw = {w for w in re.findall(r"\w+", title.lower()) if w not in STOP and not w.isdigit() and len(w) > 1}
        bw = {w for w in re.findall(r"\w+", bia.lower()) if w not in STOP and not w.isdigit() and len(w) > 1}
        same = sorted(tw & bw)
        if len(same) >= 2:
            out.append((GY, f"tiêu đề và bìa lặp chữ {', '.join(same[:4])}: video thành công cho bìa nói kết quả hoặc con số, tiêu đề "
                            "hé ý khác (luật 23/12)"))
    if title and len(title) > 60 and not clone:
        out.append((GY, f"tiêu đề {len(title)} ký tự: 8/10 video dài thành công dưới 60 ký tự (\"Why Apple Didn't Make Steve Jobs "
                        "Rich\", \"How Rich Is MrBeast Actually?\")"))
    if "pinned_comment" in plan or plan.get("seo_description"):
        pc = (plan.get("pinned_comment") or "").strip()
        if not pc:
            out.append((GY, "chưa có pinned_comment: 6/10 video thành công có bình luận của chính kênh nằm đầu, hỏi người xem chọn "
                            "phe trong chuyện (\"Ai là ông cụ trong nhóm bạn của bạn? Bạn có cho Ryan vay 8.000 đô không?\")"))
        elif "?" not in pc:
            out.append((GY, "pinned_comment chưa có câu hỏi: hỏi người xem chọn 1 trong các lựa chọn có trong video, kèm 1 câu hẹn "
                            "video kế tiếp"))
    desc = (plan.get("seo_description") or "").strip()
    if desc:
        first = " ".join(sentences(desc)[:2])
        if re.match(r"^\s*(trong video|video này|ở video)", desc, re.I) or not NUMWORD.search(first):
            out.append((GY, "2 câu đầu mô tả nên nhắc lại nghịch lý có con số của hook (Atlas Napkin: \"never paid more than $3.17 "
                            "for breakfast\"), không mở bằng \"Trong video này\" (phần hiện trước nút Thêm)"))
    heads = [str(s.get("heading", "")) for s in plan.get("sections") or []]
    long_heads = [h for h in heads if words(h) > 9 or re.match(r"^\s*phần\s*\d", h, re.I)]
    if long_heads and not clone:
        out.append((GY, f"tên chương nên là nhịp chuyện 2 đến 6 chữ như video thành công (\"The Angry Purchase\", \"Bẫy phụ thuộc "
                        f"vào tiền lương\"): {long_heads[0][:50]!r}"))
    return out


def board_issues(plan: dict, board: list[dict]) -> list[str]:
    """Bảng phân cảnh: đoạn quá PACE_MAX_WORDS chữ (khoảng 24 giây) không đổi cảnh, không bật món mới nào."""
    import board_long as BL
    F = BL.Finder(BL.script_words(plan))
    shots, cur = [], 0
    for sh in board:
        i = F.find(sh.get("from", ""), cur)
        if i is None:
            continue
        shots.append((i, sh))
        cur = i + 1
    ev = [i for i, _ in shots]
    for k, (i, sh) in enumerate(shots):
        nxt = shots[k + 1][0] if k + 1 < len(shots) else len(F.n)
        for it in sh.get("chars", []) + sh.get("props", []) + sh.get("mg", []):
            j = F.find(it["at"], i, nxt) if it.get("at") else None
            if j is not None:
                ev.append(j)
    pts = sorted(set(ev)) + [len(F.n)]
    out = []
    for a, b in zip(pts, pts[1:]):
        if b - a > PACE_MAX_WORDS:
            out.append(f"từ chữ {' '.join(F.raw[a:a + 6])!r}: {b - a} chữ (khoảng {(b - a) / WPS:.0f} giây) không đổi hình, không "
                       "bật món mới: thêm cảnh hoặc thẻ số để giữ nhịp (video thành công đổi cảnh mỗi 2 đến 4 giây)")
    if len(pts) > 1 and len(F.n) / (len(pts) - 1) > PACE_AVG_WORDS:
        out.append(f"(gợi ý) trung bình {len(F.n) / (len(pts) - 1):.0f} chữ (khoảng {len(F.n) / (len(pts) - 1) / WPS:.0f} giây) "
                   "mới có 1 thay đổi hình: video thành công cứ 2 đến 4 giây có zoom, cảnh mới hoặc nhãn bật")
    # con số đọc lên hiện thành nhãn ngay lúc đọc (gom số cách nhau dưới 6 chữ thành 1 lần nhắc)
    mg = []
    for k, (i, sh) in enumerate(shots):
        nxt = shots[k + 1][0] if k + 1 < len(shots) else len(F.n)
        for it in sh.get("mg", []):
            j = F.find(it["at"], i, nxt) if it.get("at") else None
            if j is not None:
                mg.append(j)
    nums, last = [], -99
    for k, w in enumerate(F.raw):
        if re.search(r"\d", w):
            if k - last > 6:
                nums.append(k)
            last = k
    bare = [p for p in nums if not any(abs(p - m) <= 6 for m in mg)]
    if len(nums) >= 8 and (len(nums) - len(bare)) / len(nums) < NUM_SHOWN:
        ex = "; ".join(repr(" ".join(F.raw[max(0, p - 2):p + 3])) for p in bare[:3])
        out.append(f"(gợi ý) chỉ {len(nums) - len(bare)}/{len(nums)} lần nhắc số có nhãn số bật ngay lúc đọc: video thành công hiện "
                   f"số thành nhãn kèm tiếng ting, tiền thành chồng xu, biểu đồ. Chưa có nhãn: {ex}")
    return out


# ---------------------------------------------------------------- sổ tay, Gemini

def playbook() -> str:
    return PLAYBOOK.read_text(encoding="utf-8") if PLAYBOOK.exists() else ""


def _db() -> dict:
    return json.loads(RESEARCH.read_text(encoding="utf-8")) if RESEARCH.exists() else {"seen": {}, "own": {}}


def _save_db(db: dict) -> None:
    RESEARCH.parent.mkdir(parents=True, exist_ok=True)
    RESEARCH.write_text(json.dumps(db, ensure_ascii=False, indent=1), encoding="utf-8")


def _ask_gemini(prompt: str) -> dict:
    import advisor_gemini as AG   # chỉ ống gọi Gemini chung, không dùng gì của bot Short (Trọng 26/12: 2 cố vấn độc lập)
    return AG.ask_json(prompt)


def gemini_video_json(url: str, prompt: str, extra_part: dict | None = None, gen: dict | None = None, timeout: int = 240) -> dict:
    import advisor_gemini as AG
    return AG.video_json(url, prompt, extra_part, gen, timeout)


def _gemini_video(url: str, prompt: str, end_sec: int = 150) -> dict:
    """Gemini xem thẳng đoạn đầu video YouTube công khai (file_data + video_metadata) và trả JSON."""
    return gemini_video_json(url, prompt, {"video_metadata": {"start_offset": "0s", "end_offset": f"{end_sec}s"}})


def _script_listing(plan: dict) -> str:
    rows = [f"TIÊU ĐỀ: {plan.get('title', '')}", f"BÌA: {plan.get('thumb_stat', '')} | {plan.get('thumb_text', '')}",
            f"HOOK: {plan.get('hook', '')}", f"MỞ ĐẦU: {plan.get('intro', '')}"]
    for k, s in enumerate(plan.get("sections") or [], 1):
        rows.append(f"ĐOẠN {k} [{s.get('heading', '')}]: {s.get('narration', '')}")
    rows.append(f"KẾT: {plan.get('outro', '')}")
    return "\n".join(rows)


ADVISE_PROMPT = """Bạn là bot cố vấn video dài của kênh YouTube "Smart Penguin Insights" (giáo dục tài chính cho người mới và Gen Z
Việt, hoạt hình chim cánh cụt kể chuyện, giọng AI, kênh nhỏ). Đạo diễn sắp gửi kịch bản này cho Trọng duyệt.

SỔ TAY CỦA BẠN (thuật toán, hành vi người xem, luật Trọng duyệt, mẫu thành công, kết quả video áp dụng bài học).
Chấm đúng theo sổ tay. Không lấy video dài cũ của kênh (đăng trước khi áp dụng bài học) làm chuẩn:

{playbook}

KẾT QUẢ CỬA LUẬT CỨNG (máy soát):
{checks}

KỊCH BẢN (dài khoảng {minutes} phút):
{script}
{board}
Chấm 8 tiêu chí, thang 10:
 hook_30s: 30 giây đầu có kết quả hoặc nghịch lý có số, lời hứa rõ, khớp tiêu đề + bìa.
 cau_hoi_lon: có 1 câu hỏi lớn hoặc quyết định trung tâm kéo tới cuối, các đoạn nối theo nhân quả.
 cau_noi: mỗi đoạn kết bằng câu nối kéo sang đoạn sau, không tóm tắt, không câu bài học.
 do_dai: độ dài hợp (mục tiêu 8 đến 12 phút), không câu đệm, mỗi câu mang 1 điều mới.
 tieu_de_bia: tiêu đề + chữ bìa tạo câu đố buộc phải bấm, đúng khung trong sổ tay.
 cum_chu_de: thuộc cụm chủ đề đang có tín hiệu, có chỗ nối sang video khác của kênh.
 thoai_chen: có nhân vật phụ hỏi ngây ngô hoặc phản biện cứ 45 đến 120 giây, dùng để giải thích thuật ngữ và đổi nhịp (sổ tay mục 4).
 ket_vong: mạch có cú ngã trước khi thắng, kết quay về con số hoặc hình ảnh ở hook, chốt bằng 1 câu hỏi bình luận cụ thể.
Chỉ ra việc sửa CỤ THỂ (câu nào, sửa thành gì). Không bịa số liệu mới, không thêm nguồn, không dấu gạch dài, không giọng phòng thủ.
Viết 3 cặp tiêu đề + chữ bìa khác kiểu nhau để Trọng thử A/B (tiêu đề dưới 70 ký tự, ngắn, ghép với bìa thành câu đố, không lặp
chữ trên bìa; bìa: 1 con số lớn tối đa 12 ký tự + 1 dòng nhỏ tối đa 24 ký tự). Video clone thì cặp 1 giữ bản dịch tiêu đề gốc.
Gợi ý 3 chủ đề video dài kế tiếp trong cùng cụm. Trả DUY NHẤT JSON tiếng Việt:
{{"scores": {{"hook_30s": 0, "cau_hoi_lon": 0, "cau_noi": 0, "do_dai": 0, "tieu_de_bia": 0, "cum_chu_de": 0, "thoai_chen": 0,
 "ket_vong": 0}},
 "sua": ["việc sửa cụ thể"], "ab": [{{"title": "...", "bia_lon": "...", "bia_nho": "...", "vi_sao": "..."}}],
 "chu_de_ke_tiep": ["..."], "nhan_xet": "2 câu"}}"""


def advise(plan: dict, board: list[dict] | None = None, ask=None) -> dict:
    ask = ask or _ask_gemini
    checks = check_plan(plan)
    bl = board_issues(plan, board) if board else []
    prompt = ADVISE_PROMPT.format(
        playbook=playbook(), checks="\n".join(f"[{l}] {m}" for l, m in checks) or "(sạch)",
        minutes=round(est_seconds(plan) / 60, 1), script=_script_listing(plan),
        board=("\nNHỊP BẢNG PHÂN CẢNH (máy soát):\n" + "\n".join(bl) + "\n") if bl else "")
    rv = ask(prompt) or {}
    sc = rv.get("scores") or {}
    vals = [float(v) for v in sc.values() if isinstance(v, (int, float))]
    rv["score"] = round(sum(vals) / len(vals), 1) if vals else 0.0
    rv["checks"] = [{"muc": l, "loi": m} for l, m in checks]
    rv["board"] = bl
    rv["pass"] = (rv["score"] >= PASS and float(sc.get("hook_30s", 0) or 0) >= PASS
                  and not any(l == LOI for l, _ in checks))
    return rv


# ---------------------------------------------------------------- measure: đo video dài sau 48 giờ và 7 ngày

WINDOWS = {"48h": (44, 68), "7d": (162, 186)}   # cửa 24 giờ, workflow chạy mỗi ngày nên mỗi video được đo đúng 1 lần mỗi mốc


def _secs(iso: str) -> int:
    m = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso or "")
    return (int(m.group(1) or 0) * 3600 + int(m.group(2) or 0) * 60 + int(m.group(3) or 0)) if m else 0


def intro_at(curve: list[tuple[float, float]], secs: float, at: float = 30.0) -> float | None:
    """Tỷ lệ người còn xem ở giây `at` từ đường giữ chân [(tỷ lệ thời lượng 0..1, audienceWatchRatio)]."""
    if not curve or secs <= 0:
        return None
    r = min(1.0, at / secs)
    return round(min(curve, key=lambda p: abs(p[0] - r))[1], 3)


def flags(x: dict) -> list[str]:
    out = []
    if x.get("intro30") is not None and x["intro30"] < INTRO_OK:
        out.append(f"30 giây đầu chỉ giữ {round(x['intro30'] * 100)}%: xem lại hook và độ khớp với tiêu đề, bìa")
    if x.get("avg_pct") is not None and x["avg_pct"] < AVG_OK:
        out.append(f"xem trung bình {x['avg_pct']}%: đoạn giữa rơi, soát câu nối và đoạn dài không đổi hình")
    tr = x.get("traffic") or {}
    tot = sum(tr.values())
    if tot >= 30:
        rec = (tr.get("SUBSCRIBER", 0) + tr.get("RELATED_VIDEO", 0) + tr.get("YT_OTHER_PAGE", 0)) / tot
        browse = tr.get("SUBSCRIBER", 0) / tot
        if rec < 0.4:
            out.append(f"Trang chủ + Đề xuất chỉ {round(rec * 100)}% lượt xem: YouTube chưa đẩy, xem lại tiêu đề, bìa và cụm chủ đề")
        x["browse_suggested"] = round(rec, 2)
        x["browse"] = round(browse, 2)
    return out


def tracked() -> dict:
    """Video dài làm theo bài học (Trọng 26/12): {id: {title, added, note}}. Chỉ video trong đây được đo và học."""
    if not TRACK.exists():
        return {}
    return (json.loads(TRACK.read_text(encoding="utf-8")) or {}).get("videos", {})


def track(vid: str, title: str = "", note: str = "") -> dict:
    vids = tracked()
    vids[vid] = {"title": title, "added": datetime.now(timezone.utc).strftime("%Y-%m-%d"), "note": note}
    TRACK.parent.mkdir(parents=True, exist_ok=True)
    TRACK.write_text(json.dumps({"_doc": "Video dài làm theo bài học bot cố vấn (Trọng 26/12). Thêm bằng: python3 long_advisor.py "
                                         "track --id <yt id> --title \"...\" khi đặt lịch. Bot chỉ đo và học từ video trong đây.",
                                 "videos": vids}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return vids


def measure(ids: list[str] | None = None, now: datetime | None = None) -> list[dict]:
    """Video dài (trên 3 phút) trong danh sách theo dõi (theo-doi.json), đăng 44 đến 68 giờ (mốc 48h) hoặc 162 đến 186 giờ
    (mốc 7d) trước; hoặc theo ids (đo tay mọi mốc). Trọng 26/12: không quét video cũ của kênh, danh sách trống thì không đo.
    Lấy lượt xem, lượt xem thật, % xem trung bình, đăng ký mới, % còn xem sau 30 giây, nguồn view. CTR API không trả."""
    pick_all = bool(ids)
    ids = ids or list(tracked())
    if not ids:
        return []
    import requests
    import social_upload as SU
    H = {"Authorization": f"Bearer {SU._yt_token()}"}
    now = now or datetime.now(timezone.utc)
    vs = requests.get("https://www.googleapis.com/youtube/v3/videos", params={"part": "snippet,statistics,contentDetails,status",
                      "id": ",".join(ids[:50])}, headers=H, timeout=60).json().get("items", [])
    rows = []
    for v in vs:
        if v.get("status", {}).get("privacyStatus") != "public":
            continue
        secs = _secs(v["contentDetails"]["duration"])
        if secs <= 180:
            continue
        pub = datetime.fromisoformat(v["snippet"]["publishedAt"].replace("Z", "+00:00"))
        age = (now - pub).total_seconds() / 3600
        mark = next((k for k, (a, b) in WINDOWS.items() if a <= age <= b), None)
        if not mark and not pick_all:
            continue
        rows.append({"id": v["id"], "title": v["snippet"]["title"], "seconds": secs, "hours": round(age),
                     "mark": mark or f"{round(age / 24, 1)}d", "views": int(v.get("statistics", {}).get("viewCount", 0)),
                     "published": v["snippet"]["publishedAt"]})
    if not rows:
        return []
    base = {"ids": "channel==MINE", "startDate": (now - timedelta(days=30)).strftime("%Y-%m-%d"), "endDate": now.strftime("%Y-%m-%d")}
    url = "https://youtubeanalytics.googleapis.com/v2/reports"
    r = requests.get(url, headers=H, timeout=60, params={**base, "dimensions": "video",
                     "filters": "video==" + ",".join(x["id"] for x in rows),
                     "metrics": "views,engagedViews,averageViewDuration,averageViewPercentage,subscribersGained"})
    if not r.ok:
        for x in rows:
            x["note"] = f"chưa có quyền YouTube Analytics ({r.status_code}): chỉ có lượt xem công khai"
        return rows
    got = {row[0]: row for row in r.json().get("rows", [])}
    for x in rows:
        g = got.get(x["id"])
        if g:
            x.update({"an_views": g[1], "engaged": g[2], "avg_sec": g[3], "avg_pct": round(g[4], 1), "subs": g[5]})
        rc = requests.get(url, headers=H, timeout=60, params={**base, "dimensions": "elapsedVideoTimeRatio",
                          "filters": f"video=={x['id']}", "metrics": "audienceWatchRatio"})
        if rc.ok:
            x["intro30"] = intro_at([(float(a), float(b)) for a, b in rc.json().get("rows", [])], x["seconds"])
        rt = requests.get(url, headers=H, timeout=60, params={**base, "dimensions": "insightTrafficSourceType",
                          "filters": f"video=={x['id']}", "metrics": "views"})
        if rt.ok:
            x["traffic"] = {a: int(b) for a, b in rt.json().get("rows", [])}
        x["flags"] = flags(x)
    return rows


def save_results(rows: list[dict]) -> None:
    """Chỉ lưu video trong danh sách theo dõi: đo tay video cũ thì xem được số nhưng bot không học từ nó (Trọng 26/12)."""
    db = _db()
    own = db.setdefault("own", {})
    tr = tracked()
    keep = ("title", "seconds", "views", "engaged", "avg_sec", "avg_pct", "subs", "intro30", "traffic", "browse_suggested", "flags")
    for x in rows:
        if x["id"] in tr and ("avg_pct" in x or "intro30" in x):
            own.setdefault(x["id"], {})[x["mark"]] = {k: x[k] for k in keep if k in x}
    _save_db(db)


def report(rows: list[dict]) -> str:
    if not rows:
        return "🎬 Bot cố vấn video dài: không có video làm theo bài học nào tới mốc 48 giờ hay 7 ngày hôm nay."
    out = ["🎬 Bot cố vấn video dài: đo sau khi đăng"]
    for x in rows:
        if "avg_pct" in x:
            intro = (f", còn {round(x['intro30'] * 100)}% sau 30 giây" if x.get("intro30") is not None
                     else ", đường giữ chân chưa có (YouTube Analytics trễ 1 đến 2 ngày, cần thêm lượt xem)")
            src = f", Trang chủ + Đề xuất {round(x['browse_suggested'] * 100)}%" if "browse_suggested" in x else ""
            out.append(f"• [{x['mark']}] {x['title'][:60]}: {x['views']} view, xem trung bình {x['avg_pct']}% "
                       f"({round(x['avg_sec'] / 60, 1)} phút){intro}{src}, +{x.get('subs', 0)} đăng ký")
            out += [f"   ⚠️ {f}" for f in x.get("flags", [])]
        else:
            out.append(f"• [{x['mark']}] {x['title'][:60]}: {x['views']} view ({x.get('note', 'chưa có số liệu sâu')})")
    out.append(f"Mốc: còn từ {round(INTRO_OK * 100)}% sau 30 giây và xem trung bình từ {AVG_OK:.0f}% là ổn. Tỷ lệ bấm (CTR) "
               "YouTube API không trả: xem trong Studio.")
    return "\n".join(out)


# ---------------------------------------------------------------- research: tự xem video dài thành công rồi đúc kết

QUERIES = [  # xoay vòng 3 truy vấn mỗi lần (search.list tốn 100 đơn vị quota YouTube mỗi lần)
    ("tỷ phú giàu như thế nào", "VN", "vi", 50000), ("câu chuyện doanh nhân thành công", "VN", "vi", 50000),
    ("kinh doanh nhỏ hay đi làm thuê", "VN", "vi", 50000), ("tài chính cá nhân người trẻ", "VN", "vi", 50000),
    ("bí quyết làm giàu", "VN", "vi", 50000), ("đế chế tỷ đô sụp đổ", "VN", "vi", 50000),
    ("how billionaire built empire", "US", "en", 300000), ("company rise and fall documentary", "US", "en", 300000),
    ("personal finance explained animated", "US", "en", 300000), ("warren buffett story", "US", "en", 300000),
]

WATCH_PROMPT = """Bạn là nhà nghiên cứu video dài YouTube. Đây là {sec} giây đầu của 1 video dài đã đạt {views} lượt xem
(gấp {outlier} lần số người đăng ký kênh {channel}). Tiêu đề: "{title}". Dài {minutes} phút. Mô tả và mục lục:
{desc}

Mổ xẻ vì sao nó được bấm và giữ người xem. Trả DUY NHẤT JSON tiếng Việt, không dấu gạch dài:
{{"tieu_de_khung": "khung tiêu đề (vd tên lớn + động từ + con số, biến X thành Y, không ai biết, câu hỏi...)",
 "hook_loi": "nguyên văn 1 đến 2 câu đầu", "giay_toi_loi_hua": 0, "mo_kieu": "kết quả trước | nghịch lý | câu hỏi | cảnh hành động | khác",
 "nhip_hinh": "bao lâu đổi hình 1 lần, kiểu hình", "cau_truc": "khung video từ mục lục và đoạn đầu: câu hỏi lớn là gì, các nhịp",
 "cau_noi": "cách họ kéo người xem sang đoạn sau", "vi_sao_thang": "2 đến 3 ý, gắn thuật toán và hành vi người xem",
 "ap_dung": "1 đến 2 ý kênh Smart Penguin Insights (hoạt hình chim cánh cụt, giọng AI, tiếng Việt) áp dụng được"}}"""

SYNTH_PROMPT = """Bạn là bot cố vấn video dài của kênh Smart Penguin Insights. Đây là sổ tay hiện tại:
{playbook}

Ghi chú mới từ các video dài thành công vừa xem (JSON):
{notes}

Kết quả video dài LÀM THEO BÀI HỌC đo sau 48 giờ và 7 ngày (avg_pct = % xem trung bình, intro30 = tỷ lệ còn xem sau 30 giây,
traffic = lượt xem theo nguồn: SUBSCRIBER là Trang chủ/đăng ký, RELATED_VIDEO là Đề xuất, YT_SEARCH là Tìm kiếm):
{own}

Trọng 26/12: chỉ học từ video thành công và áp dụng; KHÔNG chấm, không rút bài học từ video dài cũ của kênh (đăng trước khi áp
dụng bài học, chưa có data thật kiểm chứng). Chờ video đầu tiên làm theo bài học có số liệu rồi mới cải tiến theo số liệu đó.
1. Viết lại mục 4 của sổ tay, giữ nguyên tên mục "## 4. Mẫu rút từ video dài thành công cùng phân khúc (bot research cập nhật)".
Đúc kết thành NGUYÊN TẮC dùng được khi viết kịch bản, tiêu đề, bìa và bảng phân cảnh, mỗi nguyên tắc kèm 1 đến 2 ví dụ thật (tên kênh,
số view); giữ mẫu cũ còn đúng, bỏ mẫu bị dữ liệu mới bác bỏ.
2. {muc5}
3. Viết 3 lời khuyên cho Trọng tuần này: cụ thể, làm được ngay ở video dài kế tiếp, mỗi lời 1 đến 2 câu, dựa trên video thành
công ở trên{own_tip}. Không chê video cũ của kênh.
Tổng dưới 5.000 ký tự, tiếng Việt dễ hiểu, gạch đầu dòng, không dấu gạch dài, không bịa số liệu.
Không đề xuất đổi luật Trọng đã duyệt ở mục 3: thấy luật nên đổi thì ghi vào lời khuyên để Trọng quyết.
Trả DUY NHẤT JSON: {{"muc_4": "markdown, bắt đầu bằng ## 4.", "muc_5": "markdown, bắt đầu bằng ## 5. (hoặc rỗng)",
 "loi_khuyen": ["...", "...", "..."]}}"""

MUC5_TITLE = "## 5. Kết quả video làm theo bài học (bot measure cập nhật)"
MUC5_WAIT = (MUC5_TITLE + "\n\n- Chưa có video dài nào làm theo bài học được đo. Trọng 26/12: không chấm video dài cũ của kênh "
             "(chưa có data thật kiểm chứng). Video đầu tiên làm theo bài học lên kênh thì thêm vào danh sách theo dõi "
             "(`python3 long_advisor.py track --id <yt id>`), bot đo sau 48 giờ và 7 ngày rồi ghi bài học vào đây.")


def find_winners(n: int = 4, days: int = 120, tok: str | None = None) -> list[dict]:
    """Tìm video dài (4 đến 20 phút) cùng phân khúc có view vượt xa số người đăng ký kênh, chưa xem lần nào."""
    import requests
    import social_upload as SU
    H = {"Authorization": f"Bearer {tok or SU._yt_token()}"}
    seen = _db().get("seen", {})
    week = datetime.now(timezone.utc).isocalendar()[1]
    qs = [QUERIES[(week * 3 + i) % len(QUERIES)] for i in range(3)]
    after = (datetime.now(timezone.utc) - timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ")
    cands: dict[str, dict] = {}
    for q, region, lang, min_views in qs:
        r = requests.get("https://www.googleapis.com/youtube/v3/search", headers=H, timeout=60, params={
            "part": "snippet", "q": q, "type": "video", "videoDuration": "medium", "order": "viewCount", "maxResults": 15,
            "publishedAfter": after, "regionCode": region, "relevanceLanguage": lang})
        if not r.ok:
            print("   tìm video dài lỗi:", r.status_code, r.text[:160]); continue
        ids = [i["id"]["videoId"] for i in r.json().get("items", []) if i["id"].get("videoId") not in seen]
        if not ids:
            continue
        vs = requests.get("https://www.googleapis.com/youtube/v3/videos", headers=H, timeout=60, params={
            "part": "snippet,statistics,contentDetails", "id": ",".join(ids)}).json().get("items", [])
        chs = {v["snippet"]["channelId"] for v in vs}
        subs = {}
        if chs:
            cr = requests.get("https://www.googleapis.com/youtube/v3/channels", headers=H, timeout=60,
                              params={"part": "statistics", "id": ",".join(chs)}).json().get("items", [])
            subs = {c["id"]: int(c.get("statistics", {}).get("subscriberCount", 0) or 0) for c in cr}
        for v in vs:
            secs = _secs(v["contentDetails"]["duration"])
            views = int(v.get("statistics", {}).get("viewCount", 0))
            sub = max(subs.get(v["snippet"]["channelId"], 0), 1000)
            if 240 <= secs <= 1500 and views >= min_views:
                cands[v["id"]] = {"id": v["id"], "title": v["snippet"]["title"], "channel": v["snippet"]["channelTitle"],
                                  "views": views, "seconds": secs, "outlier": round(views / sub, 1), "q": q,
                                  "desc": (v["snippet"].get("description") or "")[:1500]}
    return sorted(cands.values(), key=lambda x: (-x["outlier"], -x["views"]))[:n]


def update_playbook(new4: str, new5: str | None = None) -> bool:
    """Thay mục 4 và 5, giữ nguyên mục 1 đến 3. new5 rỗng: mục 5 ghi "chờ video đầu tiên" (Trọng 26/12).
    Bản cũ truyền cả 2 mục trong new4 vẫn nhận. Bỏ qua nếu bản mới sai khung, quá dài hoặc có gạch dài."""
    new4 = (new4 or "").strip()
    if new4.startswith("## 4.") and "## 5." not in new4:
        new4 = new4 + "\n\n" + ((new5 or "").strip() if (new5 or "").strip().startswith("## 5.") else MUC5_WAIT)
    new45 = new4
    if not new45.startswith("## 4.") or "## 5." not in new45 or len(new45) > 7000 or re.search("[\u2013\u2014]", new45):
        print("   bản đúc kết mới không đúng khung, giữ sổ tay cũ")
        return False
    pb = playbook()
    head = pb.split("\n## 4.")[0].rstrip() if "\n## 4." in pb else pb.rstrip()
    PLAYBOOK.write_text(head + "\n\n" + new45 + "\n", encoding="utf-8")
    return True


def research(n: int = 4, watch=None, ask=None, find=None) -> tuple[list[dict], bool, list[str]]:
    """Xem n video dài thành công mới, đúc kết lại mục 4, 5, viết 3 lời khuyên. Trả (ghi chú, đã cập nhật sổ tay, lời khuyên)."""
    watch, ask, find = watch or _gemini_video, ask or _ask_gemini, find or find_winners
    db = _db()
    notes = []
    for c in find(n):
        try:
            note = watch(f"https://www.youtube.com/watch?v={c['id']}", WATCH_PROMPT.format(
                sec=150, views=c["views"], outlier=c.get("outlier", "?"), channel=c["channel"], title=c["title"],
                minutes=round(c["seconds"] / 60, 1), desc=c.get("desc", "")[:1200]))
        except Exception as ex:
            print(f"   không xem được {c['id']}: {str(ex)[:120]}"); continue
        notes.append({**{k: c[k] for k in ("title", "channel", "views", "seconds") if k in c},
                      "outlier": c.get("outlier"), **(note or {})})
        db.setdefault("seen", {})[c["id"]] = {"title": c["title"], "channel": c["channel"], "views": c["views"],
                                              "at": datetime.now(timezone.utc).strftime("%Y-%m-%d")}
    _save_db(db)
    tr = tracked()
    own = {k: v for k, v in (db.get("own") or {}).items() if k in tr}   # chỉ video làm theo bài học (Trọng 26/12)
    if not notes and not own:
        return notes, False, []
    muc5 = (f"Viết lại mục 5, giữ nguyên tên mục \"{MUC5_TITLE}\": video làm theo bài học nào đạt, chưa đạt mốc nào và vì sao, "
            "2 đến 4 bài học để chỉnh quy trình." if own else
            "Chưa có video làm theo bài học nào có số liệu: để muc_5 rỗng, máy tự ghi \"chờ video đầu tiên\".")
    rv = ask(SYNTH_PROMPT.format(playbook=playbook(), notes=json.dumps(notes, ensure_ascii=False, indent=1),
                                 own=json.dumps(own, ensure_ascii=False, indent=1) if own else "(chưa có)", muc5=muc5,
                                 own_tip=" và kết quả video làm theo bài học" if own else "")) or {}
    tips = [str(t) for t in (rv.get("loi_khuyen") or [])][:3]
    new4 = rv.get("muc_4") or rv.get("muc_4_5", "")
    return notes, update_playbook(new4, rv.get("muc_5") if own else None), tips


# ---------------------------------------------------------------- study: mổ xẻ trọn 1 video dài thành công (kể, dựng, viết)
# Trọng 26/12: "research các video dài cùng chủ đề, cùng phân khúc xem cách họ kể truyện, dựng ảnh, viết kịch bản như nào để
# thành công rồi học lại và áp dụng cho quy trình hiện tại của mình". Gemini xem TRỌN video (độ phân giải thấp để đỡ tốn lượt)
# rồi ghi lại nhịp đổi cảnh, kiểu hình, chữ trên hình, thoại chen, câu nối, khung kịch bản theo mốc giây.

STUDY_DIR = CO_VAN / "study"

STUDY_PROMPT = """Bạn là đạo diễn kiêm biên kịch phim tài liệu hoạt hình YouTube. Xem TRỌN video này (kênh {channel}, "{title}",
{views} lượt xem, dài {minutes} phút{outlier}) và mổ xẻ chi tiết cách họ KỂ CHUYỆN, DỰNG HÌNH và VIẾT KỊCH BẢN để kênh
Smart Penguin Insights (hoạt hình 2D chim cánh cụt, giọng AI tiếng Việt, tài chính cho người mới và Gen Z) học lại.
Ghi mốc giây thật (mm:ss). Không bịa: chỗ nào không chắc ghi "không rõ". Tiếng Việt, không dấu gạch dài. Trả DUY NHẤT JSON:
{{"hook": {{"0_30s": "chuyện gì diễn ra 30 giây đầu, nguyên văn câu mở", "loi_hua_giay": 0, "kieu_loi_hua": "câu hỏi | hết video bạn sẽ biết | khác",
  "chao_kenh_giay": 0, "hinh_mo": "hình 5 giây đầu"}},
 "mach": [{{"tu": "mm:ss", "den": "mm:ss", "nhip": "tên nhịp (bối cảnh, quyết định, hệ quả, cú ngã, cao trào, kết...)", "noi_dung": "1 câu"}}],
 "cau_hoi_lon": "câu hỏi hoặc mâu thuẫn trung tâm kéo người xem tới cuối", "cau_noi": ["3 đến 6 câu nối nguyên văn giữa các đoạn"],
 "thoai_chen": {{"co": true, "bao_lau_1_lan_giay": 0, "kieu": "ai chen, chen để làm gì (hỏi ngây ngô, đùa, phản bác)", "vi_du": ["2 đến 4 cặp thoại nguyên văn"]}},
 "hinh": {{"doi_canh_giay": 0, "kieu_hinh": ["các kiểu hình dùng nhiều nhất, tỷ lệ ước"], "nhan_vat": "nhân vật vẽ thế nào, có cử động, biểu cảm",
  "chu_tren_hinh": "chữ, số, nhãn trên hình: bao nhiêu, to nhỏ, khi nào", "chuyen_dong": "zoom, pan, bật món, chuyển cảnh",
  "minh_hoa_so": "cách họ biến con số thành hình", "am_thanh": "nhạc, hiệu ứng tiếng"}},
 "kich_ban": {{"giong": "giọng kể (trang trọng, đời thường, hài...)", "cau": "câu dài ngắn thế nào", "so_lieu": "cách đưa số (bao nhiêu số, so sánh gì)",
  "thuat_ngu": "cách giải thích thuật ngữ", "ket": "kết thế nào (con số chốt, nhắc lại hook, câu hỏi bình luận)", "chu_moi_phut": 0}},
 "vi_sao_thanh_cong": ["3 đến 5 lý do gắn thuật toán và hành vi người xem"],
 "hoc_lai": ["5 đến 8 việc Smart Penguin làm được ngay trong kịch bản, bảng phân cảnh, tiêu đề + bìa (cụ thể, đo được)"]}}"""


def _gemini_video_full(url: str, prompt: str) -> dict:
    return gemini_video_json(url, prompt, gen={"temperature": 0.3, "mediaResolution": "MEDIA_RESOLUTION_LOW"}, timeout=600)


def video_meta(ids: list[str], tok: str | None = None) -> list[dict]:
    import requests
    import social_upload as SU
    H = {"Authorization": f"Bearer {tok or SU._yt_token()}"}
    vs = requests.get("https://www.googleapis.com/youtube/v3/videos", headers=H, timeout=60, params={
        "part": "snippet,statistics,contentDetails", "id": ",".join(ids[:50])}).json().get("items", [])
    chs = {v["snippet"]["channelId"] for v in vs}
    subs = {}
    if chs:
        cr = requests.get("https://www.googleapis.com/youtube/v3/channels", headers=H, timeout=60,
                          params={"part": "statistics", "id": ",".join(chs)}).json().get("items", [])
        subs = {c["id"]: int(c.get("statistics", {}).get("subscriberCount", 0) or 0) for c in cr}
    out = []
    for v in vs:
        views = int(v.get("statistics", {}).get("viewCount", 0))
        sub = subs.get(v["snippet"]["channelId"], 0)
        out.append({"id": v["id"], "title": v["snippet"]["title"], "channel": v["snippet"]["channelTitle"], "views": views,
                    "seconds": _secs(v["contentDetails"]["duration"]), "subs": sub,
                    "outlier": round(views / max(sub, 1000), 1)})
    return out


def study(ids: list[str], watch=None, meta=None) -> list[dict]:
    """Mổ xẻ trọn từng video, lưu scripts/long-advisor/study/<id>.json. Video đã mổ rồi thì bỏ qua."""
    watch, meta = watch or _gemini_video_full, meta or video_meta
    STUDY_DIR.mkdir(parents=True, exist_ok=True)
    todo = [i for i in ids if not (STUDY_DIR / f"{i}.json").exists()]
    out = []
    for c in (meta(todo) if todo else []):
        try:
            note = watch(f"https://www.youtube.com/watch?v={c['id']}", STUDY_PROMPT.format(
                channel=c["channel"], title=c["title"], views=f"{c['views']:,}", minutes=round(c["seconds"] / 60, 1),
                outlier=f", gấp {c['outlier']} lần số người đăng ký kênh" if c.get("outlier") else ""))
        except Exception as ex:
            print(f"   không mổ được {c['id']}: {str(ex)[:160]}")
            continue
        rec = {**c, "at": datetime.now(timezone.utc).strftime("%Y-%m-%d"), "study": note}
        (STUDY_DIR / f"{c['id']}.json").write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
        out.append(rec)
        print(f"✓ {c['title'][:70]} ({c['channel']}, {c['views']:,} view)")
    return out


# ---------------------------------------------------------------- postprod: học hậu kỳ của video dài thành công
# Trọng 26/12: "học cả cách hậu kì của các video dài đã thành công luôn nha". Đọc tiêu đề, mô tả, chương, thẻ (tags), giờ đăng,
# nhịp đăng của kênh, bình luận của chính kênh (thường là bình luận ghim) qua YouTube Data API; Gemini xem ảnh bìa và 30 giây cuối
# (màn hình kết thúc). Màn hình kết thúc và Related video API không trả: chỉ đoán được qua khoảng trống cuối video.
# Chỉ video dài thành công bên ngoài, lưu scripts/long-advisor/postprod/ (tách hẳn bot Short).

POST_DIR = CO_VAN / "postprod"
CHAPTER = re.compile(r"^\s*(?:\(?)(\d{1,2}:\d{2}(?::\d{2})?)\)?\s*[-:|.]?\s*(.+)$", re.M)
LINK = re.compile(r"https?://\S+")

THUMB_PROMPT = """Bạn là chuyên gia ảnh bìa YouTube. Đây là ảnh bìa video dài "{title}" (kênh {channel}, {views} lượt xem, gấp
{outlier} lần số người đăng ký). Mổ xẻ vì sao ảnh bìa + tiêu đề này được bấm, để kênh Smart Penguin Insights (hoạt hình 2D chim
cánh cụt, tài chính cho người mới và Gen Z Việt) học lại. Không bịa: không chắc ghi "không rõ". Tiếng Việt, không dấu gạch dài.
Trả DUY NHẤT JSON:
{{"chu_tren_bia": "nguyên văn chữ trên bìa (rỗng nếu không có)", "so_chu": 0, "bo_cuc": "chủ thể ở đâu, mấy chủ thể, khoảng trống",
 "nhan_vat": "ai, biểu cảm gì, nhìn về đâu", "mau": "tông màu chính, độ tương phản", "con_so_hay_vat": "con số, đồ vật, logo nổi bật",
 "ghep_tieu_de": "bìa và tiêu đề nói 2 ý khác nhau thế nào để tạo tò mò, có lặp chữ không",
 "doc_o_khung_nho": "nhìn ở cỡ điện thoại có đọc được không", "hoc_lai": ["2 đến 3 ý kênh mình áp dụng được"]}}"""

END_PROMPT = """Đây là 30 giây cuối video dài "{title}" (kênh {channel}). Mô tả cách họ KẾT VIDEO để giữ người xem ở lại kênh:
câu cuối nói gì, có kêu gọi xem video khác, đăng ký, bình luận không (nguyên văn), có để khoảng trống cho màn hình kết thúc (end
screen) không, dài bao nhiêu giây, hình nền lúc đó thế nào. Không bịa. Tiếng Việt, không dấu gạch dài. Trả DUY NHẤT JSON:
{{"cau_cuoi": "nguyên văn", "keu_goi": ["..."], "khoang_trong_end_screen_giay": 0, "nen_end_screen": "...",
 "chuyen_sang_video_khac": "có nhắc video cụ thể nào để xem tiếp không", "hoc_lai": ["1 đến 2 ý"]}}"""


def desc_stats(desc: str, secs: int = 0) -> dict:
    """Đếm phần mô tả: dòng đầu, số chương có mốc giờ, link, hashtag, độ dài."""
    desc = desc or ""
    lines = [x.strip() for x in desc.splitlines() if x.strip()]
    chaps = [(m.group(1), m.group(2).strip()) for m in CHAPTER.finditer(desc)]
    return {"len": len(desc), "dong_dau": lines[:2], "chuong": len(chaps), "chuong_mau": chaps[:12],
            "chuong_moi_phut": round(len(chaps) / max(secs / 60, 1), 2) if secs else None,
            "link": len(LINK.findall(desc)), "hashtag": re.findall(r"#\w+", desc)[:10],
            "co_chuong_0": bool(chaps and chaps[0][0] in ("0:00", "00:00"))}


def post_meta(ids: list[str], tok: str | None = None) -> list[dict]:
    """Tiêu đề, mô tả, thẻ, giờ đăng, nhịp đăng 10 video gần nhất của kênh, bình luận của chính kênh (thường là bình luận ghim)."""
    import requests
    import social_upload as SU
    H = {"Authorization": f"Bearer {tok or SU._yt_token()}"}
    api = "https://www.googleapis.com/youtube/v3/"
    vs = requests.get(api + "videos", headers=H, timeout=60, params={
        "part": "snippet,statistics,contentDetails,topicDetails", "id": ",".join(ids[:50])}).json().get("items", [])
    out = []
    for v in vs:
        sn, st = v["snippet"], v.get("statistics", {})
        secs = _secs(v["contentDetails"]["duration"])
        ch = requests.get(api + "channels", headers=H, timeout=60, params={"part": "statistics,contentDetails,snippet",
                          "id": sn["channelId"]}).json().get("items", [{}])[0]
        subs = int(ch.get("statistics", {}).get("subscriberCount", 0) or 0)
        up = ch.get("contentDetails", {}).get("relatedPlaylists", {}).get("uploads")
        recent = []
        if up:
            it = requests.get(api + "playlistItems", headers=H, timeout=60, params={"part": "contentDetails", "playlistId": up,
                              "maxResults": 10}).json().get("items", [])
            recent = [i["contentDetails"].get("videoPublishedAt") for i in it if i["contentDetails"].get("videoPublishedAt")]
        cm = requests.get(api + "commentThreads", headers=H, timeout=60, params={"part": "snippet", "videoId": v["id"],
                          "order": "relevance", "maxResults": 20, "textFormat": "plainText"})
        own, top = [], []
        for k, t in enumerate(cm.json().get("items", []) if cm.ok else []):
            c = t["snippet"]["topLevelComment"]["snippet"]
            row = {"vi_tri": k + 1, "text": c.get("textDisplay", "")[:600], "likes": c.get("likeCount", 0),
                   "replies": t["snippet"].get("totalReplyCount", 0)}
            if (c.get("authorChannelId") or {}).get("value") == sn["channelId"]:
                own.append(row)
            elif len(top) < 5:
                top.append(row)
        thumbs = sn.get("thumbnails", {})
        views = int(st.get("viewCount", 0))
        out.append({"id": v["id"], "title": sn["title"], "channel": sn["channelTitle"], "country": ch.get("snippet", {}).get("country"),
                    "views": views, "likes": int(st.get("likeCount", 0) or 0), "comments": int(st.get("commentCount", 0) or 0),
                    "subs": subs, "outlier": round(views / max(subs, 1000), 1), "seconds": secs,
                    "published": sn["publishedAt"], "recent_uploads": recent, "tags": sn.get("tags", []),
                    "category": sn.get("categoryId"), "lang": sn.get("defaultAudioLanguage") or sn.get("defaultLanguage"),
                    "topics": (v.get("topicDetails") or {}).get("topicCategories", []),
                    "description": (sn.get("description") or "")[:5000], "desc": desc_stats(sn.get("description", ""), secs),
                    "thumb_url": (thumbs.get("maxres") or thumbs.get("standard") or thumbs.get("high") or {}).get("url"),
                    "own_comments": own, "top_comments": top})
    return out


def _thumb_look(m: dict) -> dict:
    import requests
    import advisor_gemini as AG
    if not m.get("thumb_url"):
        return {}
    img = requests.get(m["thumb_url"], timeout=60).content
    return AG.image_json(img, THUMB_PROMPT.format(title=m["title"], channel=m["channel"], views=f"{m['views']:,}",
                                                  outlier=m.get("outlier", "?")))


def _end_look(m: dict) -> dict:
    a = max(0, m["seconds"] - 30)
    return gemini_video_json(f"https://www.youtube.com/watch?v={m['id']}", END_PROMPT.format(title=m["title"], channel=m["channel"]),
                             {"video_metadata": {"start_offset": f"{a}s", "end_offset": f"{m['seconds']}s"}},
                             gen={"temperature": 0.3, "mediaResolution": "MEDIA_RESOLUTION_LOW"}, timeout=300)


def postprod(ids: list[str], meta=None, thumb=None, end=None) -> list[dict]:
    """Học hậu kỳ từng video, lưu scripts/long-advisor/postprod/<id>.json. Video đã học rồi thì bỏ qua."""
    meta, thumb, end = meta or post_meta, thumb or _thumb_look, end or _end_look
    POST_DIR.mkdir(parents=True, exist_ok=True)
    todo = [i for i in ids if not (POST_DIR / f"{i}.json").exists()]
    out = []
    for m in (meta(todo) if todo else []):
        rec = {**m, "at": datetime.now(timezone.utc).strftime("%Y-%m-%d")}
        for k, fn in (("bia", thumb), ("ket", end)):
            try:
                rec[k] = fn(m)
            except Exception as ex:
                rec[k] = {"loi": str(ex)[:200]}
                print(f"   {m['id']} {k}: {str(ex)[:160]}")
        (POST_DIR / f"{m['id']}.json").write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
        out.append(rec)
        print(f"✓ hậu kỳ {m['title'][:60]} ({m['channel']}): {m['desc']['chuong']} chương, {len(m['tags'])} thẻ, "
              f"{len(m['own_comments'])} bình luận của kênh, đăng {m['published']}")
    return out


# ---------------------------------------------------------------- dòng lệnh

def _print_checks(res: list[tuple[str, str]]) -> None:
    for lvl, msg in res:
        print(f"[{lvl}] {msg}")


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Bot cố vấn video dài")
    sp = p.add_subparsers(dest="cmd", required=True)
    for name, hp in (("check", "cửa luật cứng cho kịch bản (và bảng phân cảnh)"), ("advise", "Gemini chấm + 3 cặp tiêu đề, bìa")):
        x = sp.add_parser(name, help=hp)
        g = x.add_mutually_exclusive_group(required=True)
        g.add_argument("--script"); g.add_argument("--draft")
        x.add_argument("--board"); x.add_argument("--clone", action="store_true")
        if name == "advise":
            x.add_argument("--out"); x.add_argument("--telegram", action="store_true")
    x = sp.add_parser("measure", help="đo video làm theo bài học sau 48 giờ và 7 ngày")
    x.add_argument("--ids"); x.add_argument("--telegram", action="store_true")
    x = sp.add_parser("track", help="đưa video dài làm theo bài học vào danh sách đo (Trọng 26/12)")
    x.add_argument("--id", required=True); x.add_argument("--title", default=""); x.add_argument("--note", default="")
    x = sp.add_parser("study", help="mổ xẻ trọn video dài thành công: kể chuyện, dựng hình, viết kịch bản")
    x.add_argument("--ids", required=True, help="id video YouTube cách nhau dấu phẩy")
    x = sp.add_parser("postprod", help="học hậu kỳ video dài thành công: tiêu đề, bìa, mô tả, chương, thẻ, bình luận, giờ đăng")
    x.add_argument("--ids", required=True, help="id video YouTube cách nhau dấu phẩy")
    x = sp.add_parser("research", help="xem video dài thành công, đúc kết sổ tay, 3 lời khuyên")
    x.add_argument("--n", type=int, default=4); x.add_argument("--telegram", action="store_true")
    a = p.parse_args(argv)

    def send(msg: str) -> None:
        print(msg)
        if getattr(a, "telegram", False):
            import insight_publish as PB
            PB.tg_text(msg)

    if a.cmd == "track":
        vids = track(a.id.strip(), a.title, a.note)
        print(f"Đã thêm {a.id} vào danh sách theo dõi ({len(vids)} video). Bot đo sau 48 giờ và 7 ngày kể từ giờ đăng.")
        return 0
    if a.cmd == "measure":
        if not a.ids and not tracked():   # Trọng 26/12: chưa có video làm theo bài học thì không đo, không nhắn
            print("Chưa có video dài nào làm theo bài học trong danh sách theo dõi: không đo, không nhắn Telegram.")
            return 0
        rows = measure(a.ids.split(",") if a.ids else None)
        save_results(rows)
        if rows:
            send(report(rows))
        else:   # không video nào tới mốc hôm nay: chỉ in log, không nhắn Telegram mỗi ngày
            print(report(rows))
        return 0
    if a.cmd == "study":
        done = study([i.strip() for i in a.ids.split(",") if i.strip()])
        print(f"Mổ xẻ xong {len(done)} video, lưu ở {STUDY_DIR.relative_to(ROOT)}/")
        return 0 if done else 1
    if a.cmd == "postprod":
        done = postprod([i.strip() for i in a.ids.split(",") if i.strip()])
        print(f"Học hậu kỳ xong {len(done)} video, lưu ở {POST_DIR.relative_to(ROOT)}/")
        return 0 if done else 1
    if a.cmd == "research":
        notes, updated, tips = research(a.n)
        lines = [f"🔎 Bot cố vấn video dài đã xem {len(notes)} video dài thành công cùng phân khúc"
                 + (", sổ tay đã cập nhật." if updated else ", sổ tay giữ nguyên.")]
        lines += [f"• {x['title'][:60]} ({x['channel']}, {x['views']:,} view): {str(x.get('vi_sao_thang', ''))[:140]}" for x in notes]
        if tips:
            lines += ["", "3 lời khuyên cho video dài tuần này:"] + [f"{k}. {t}" for k, t in enumerate(tips, 1)]
        send("\n".join(lines))
        return 0

    plan = load(a.script, a.draft)
    if a.clone:
        plan["clone"] = True
    board = None
    if a.board:
        import board_long as BL
        board = BL.load_board(a.board)
    if a.cmd == "check":
        res = check_plan(plan)
        _print_checks(res)
        for w in (board_issues(plan, board) if board else []):
            lvl = GY if w.startswith("(gợi ý)") else CB
            print(f"[{lvl}] nhịp: {w.removeprefix('(gợi ý) ')}")
        print(f"Dài khoảng {est_seconds(plan) / 60:.1f} phút. " + ("QUA CỬA" if not any(l == LOI for l, _ in res) else "CHƯA QUA CỬA"))
        return 1 if any(l == LOI for l, _ in res) else 0
    rv = advise(plan, board)
    print(json.dumps(rv, ensure_ascii=False, indent=1))
    if a.out:
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(json.dumps(rv, ensure_ascii=False, indent=1), encoding="utf-8")
    if a.telegram:
        ab = "\n".join(f"{k}. {x.get('title', '')} | bìa: {x.get('bia_lon', '')} / {x.get('bia_nho', '')}"
                       for k, x in enumerate(rv.get("ab") or [], 1))
        import insight_publish as PB
        PB.tg_text(f"🎬 Cố vấn video dài: {plan.get('title', '')}\nĐiểm {rv['score']}/10, "
                   f"{'ĐẠT' if rv['pass'] else 'CHƯA ĐẠT'}.\nSửa:\n" + "\n".join(f"• {s}" for s in (rv.get("sua") or [])[:6])
                   + (f"\n3 cặp tiêu đề + bìa để thử A/B:\n{ab}" if ab else ""))
    return 0 if rv["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
