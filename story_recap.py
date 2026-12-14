"""Trọng 14/12 (xem NVDA lượt 9): "phần tổng hợp từng phần của video đang nhạt quá, cần cải thiện code".

Lỗi gốc: kịch bản dặn "Ô số 1 lật mặt ở câu bài học" nhưng đạo diễn làm từng khối riêng nên bỏ qua. Câu "Bài học đầu tiên"
ra cảnh studio hoặc bảng trắng, thẻ chương chỉ là bảng trắng "Phần n/5", đoạn Tóm lại ra cảnh ngẫu nhiên không dính bài học.

Module này chạy SAU khi đạo diễn xong cả video (máy làm, không tốn lượt bot), dựng một mạch tổng hợp xuyên suốt:
- Phần nào có tên "Nước đi (số) n" là một ô trong dải tổng hợp. Mỗi ô có ảnh chủ đạo (món xuất hiện nhiều nhất trong
  phần đó) và câu bài học (lấy từ ý chính "NƯỚC ĐI n: ..." của kịch bản, không có thì từ outro_points hoặc tên phần).
- Thẻ mở chương: phông mờ của chính phần đó + dải ô: ô đã học có dấu ✓, ô sắp học sáng lên với dấu ?, ô sau còn bóng đen.
- Câu "Bài học ..." trong phần: dải ô hiện lại, ô của phần này lật mặt (vòng vàng + ✓ bật ra).
- Đoạn Tóm lại: câu nào đọc lại bài học thì ô tương ứng lật đúng chữ đó, cộng dồn tới khi đủ cả dải.
Các cú hình này ghi "_fixed" (bot chấm không chấm lại, không sửa) và "_recap" (chạy lại module thì làm mới).

Áp cho mọi video dài có phần đặt tên kiểu "Nước đi 1", "Bước 2", "Bài học 3", "Sai lầm 1"... Không có thì chỉ thêm phông
mờ cho thẻ chương. Test: tests/test_story_recap.py.
"""
from __future__ import annotations

import re
import unicodedata
from collections import Counter

# "Nước đi số 1, ...", "Bước 2: ...", "Bài học 3 ...", "Sai lầm số 1", "Bí quyết 2", "Quy tắc 1"
STEP_RE = re.compile(r"^\s*(nước đi|bước|bài học|sai lầm|bí quyết|quy tắc|nguyên tắc|chiến lược|lý do|cách)\s*(?:số\s*)?(\d+)\b",
                     re.I)
LESSON_LINE = re.compile(r"\bbài học\b", re.I)
_STOP = {"và", "để", "thì", "là", "của", "vào", "khi", "cả", "bị", "một", "những", "các", "cho", "với", "đúng", "thật"}


def _toks(s: str) -> list[str]:
    s = unicodedata.normalize("NFC", str(s)).lower()
    return [w for w in re.findall(r"\w+", s) if w not in _STOP]


def _overlap(lesson: str, text: str) -> float:
    a = set(_toks(lesson))
    return len(a & set(_toks(text))) / len(a) if a else 0.0


def _nice(s: str) -> str:
    s = " ".join(str(s).split()).strip(" .:,")
    if s.isupper():
        s = s.lower()
    return s[:1].upper() + s[1:]


def steps(plan: dict) -> list[dict]:
    """[{sec, n, word, lesson}] cho các phần dạng "Nước đi n" theo thứ tự trong kịch bản."""
    out = []
    pts = plan.get("outro_points") or []
    for i, sec in enumerate(plan.get("sections") or []):
        m = STEP_RE.match(sec.get("heading") or "")
        if not m:
            continue
        word, n = m.group(1), int(m.group(2))
        lesson = ""
        for b in sec.get("bullets") or []:   # "NƯỚC ĐI 1: GIẾT NHANH Ý TƯỞNG SAI"
            mb = re.match(rf"^\s*{re.escape(word)}\s*(?:số\s*)?{n}\s*[:.]\s*(.+)$", str(b), re.I)
            if mb:
                lesson = mb.group(1)
                break
        if lesson:   # outro_points thường cùng ý nhưng viết hoa đúng (tên riêng), ưu tiên bản đó
            best = max(pts, key=lambda p: _overlap(lesson, p), default="")
            if best and _overlap(lesson, best) >= 0.6:
                lesson = best
        else:
            rest = (sec.get("heading") or "")[m.end():].strip(" ,:.")
            lesson = rest or f"{word} {n}"
        out.append({"sec": i, "n": n, "word": _nice(word), "lesson": _nice(lesson)})
    return out


def _section_ranges(marks: list[tuple[int, str]], n_lines: int, plan: dict) -> dict[int, tuple[int, int]]:
    """chỉ số phần -> (câu đầu, câu sau cuối) theo mốc chương của direct_long."""
    heads = [s.get("heading") for s in plan.get("sections") or []]
    out = {}
    for k, (start, name) in enumerate(marks):
        end = marks[k + 1][0] if k + 1 < len(marks) else n_lines
        if name in heads:
            out[heads.index(name)] = (start, end)
    return out


def _scenes(sh: dict) -> list[dict]:
    if sh.get("kind") == "split":
        return [sh.get("top") or {}, sh.get("bottom") or {}]
    return [sh] if sh.get("kind", "scene") == "scene" else []


DULL_SETS = {"studio", "news_desk", "trade_night", "white", "blank"}   # phông trống: không làm phông thẻ chương


def heroes(lines: list[dict], a: int, b: int, taken: set[str] | None = None) -> tuple[str | None, str | None]:
    """Ảnh chủ đạo và phông dùng nhiều nhất trong các câu [a, b). Ưu tiên đạo cụ (card NV1, lâu đài hào nước) hơn
    nhân vật vẽ dạng món (pudgy_v_...), bỏ logo, nhân vật trong cast, phông trống, và món đã làm ảnh cho ô khác."""
    taken = taken or set()
    things, sets = Counter(), Counter()
    for ln in lines[a:b]:
        for sh in ln.get("shots") or []:
            if sh.get("_fixed"):
                continue
            for sc in _scenes(sh):
                if sc.get("set"):
                    sets[sc["set"]] += 1
                for th in sc.get("things") or []:
                    tid = th.get("id", "") if isinstance(th, dict) else ""
                    if tid and "/" not in tid:
                        things[tid] += 1
    for tid in list(things):
        if tid in taken:
            del things[tid]
    props = [t for t, _ in things.most_common() if not t.startswith("pudgy_")]
    hero = props[0] if props else (things.most_common(1)[0][0] if things else None)
    good_sets = [x for x, _ in sets.most_common() if x not in DULL_SETS]
    return hero, (good_sets[0] if good_sets else None)


def _card(st: dict, hero: str | None, state: str, at: str | None = None) -> dict:
    it = {"icon": hero or "penguin/clipboard", "num": st["n"], "state": state,
          "text": st["lesson"] if state in ("done", "new") else f"{st['word']} {st['n']}"}
    if at:
        it["at"] = at
    return it


def _strip(sts: list[dict], hero: dict, said: set[int], new: dict[int, str], now: int | None = None) -> list[dict]:
    out = []
    for st in sts:
        if st["n"] in new:
            out.append(_card(st, hero.get(st["n"]), "new", new[st["n"]] or None))
        elif st["n"] in said:
            out.append(_card(st, hero.get(st["n"]), "done"))
        elif st["n"] == now:
            out.append(_card(st, hero.get(st["n"]), "now"))
        else:
            out.append(_card(st, hero.get(st["n"]), "locked"))
    return out


def _board(title: str, kicker: str, items: list[dict], bg: str | None, at: str | None = None) -> dict:
    b = {"kind": "board", "title": title, "kicker": kicker, "layout": "row", "items": items, "_fixed": True, "_recap": True}
    if bg:
        b["set"] = bg
    if at:
        b["at"] = at
    return b


def _sentences(text: str) -> list[str]:
    return [x.strip() for x in re.split(r"(?<=[.!?])\s+", text) if x.strip()]


def _lead(sentence: str, k: int = 3) -> str:
    """Mốc chữ: vài chữ đầu của câu con, nguyên văn (story.py tìm đúng chữ trong lời đọc)."""
    return " ".join(sentence.split()[:k]).strip(",:;")


def apply(plan: dict, story: dict, marks: list[tuple[int, str]]) -> int:
    """Dựng mạch tổng hợp lên khung hình đã đạo diễn. Trả số cú hình đã đặt."""
    lines = story.get("lines") or []
    secs = plan.get("sections") or []
    if not lines or not marks:
        return 0
    rng = _section_ranges(marks, len(lines), plan)
    sts = steps(plan)
    hero, bgs = {}, {}
    for i in sorted(rng):
        a, b = rng[i]
        h, s = heroes(lines, a, b, set(hero.values()))
        bgs[i] = s
        for st in sts:
            if st["sec"] == i:
                hero[st["n"]] = h
    put = 0
    title = plan.get("recap_title") or (f"{len(sts)} {sts[0]['word'].lower()} {plan.get('recap_subject', '')}".strip() if sts else "")
    # 1) thẻ mở chương: phông mờ của phần + "Phần i/n"; phần dạng Nước đi thì kèm dải ô
    for i, (a, _b) in rng.items():
        ln = lines[a]
        shots = ln.get("shots") or []
        if not shots or not (shots[0].get("_fixed") and shots[0].get("kind") == "board"):
            continue
        ch = shots[0]
        ch["kicker"] = f"Phần {i + 1}/{len(secs)}"
        if bgs.get(i):
            ch["set"] = bgs[i]
        st = next((x for x in sts if x["sec"] == i), None)
        if st and len(sts) >= 2:
            done = {x["n"] for x in sts if x["sec"] < i}
            ch["items"] = _strip(sts, hero, done, {}, now=st["n"])
            ch["layout"] = "row"
            ch["_recap"] = True
        put += 1
    if len(sts) < 2:
        return put
    # 2) câu "Bài học ..." trong phần: ô của phần này lật mặt
    for st in sts:
        if st["sec"] not in rng:
            continue
        a, b = rng[st["sec"]]
        hit = next((k for k in range(a + 1, b) if LESSON_LINE.search(lines[k].get("text", ""))), None)
        if hit is None:
            continue
        txt = lines[hit]["text"]
        m = LESSON_LINE.search(txt)
        at = " ".join(txt[m.start():].split()[:2])
        done = {x["n"] for x in sts if x["sec"] < st["sec"]}
        lines[hit]["shots"] = [_board(title, f"Bài học {st['n']}/{len(sts)}", _strip(sts, hero, done, {st["n"]: at}), bgs.get(st["sec"]))]
        lines[hit].pop("cameo", None)
        put += 1
    # 3) đoạn Tóm lại: câu đọc lại bài học nào thì ô đó lật đúng chữ đó, cộng dồn
    last = marks[-1][0] if marks and marks[-1][1] not in [s.get("heading") for s in secs] else None
    if last is None:
        return put
    said: set[int] = set()
    first_hit = None
    for k in range(last, len(lines)):
        if any(sh.get("kind") == "subscribe" for sh in lines[k].get("shots") or []):
            continue
        new = {}
        for sen in _sentences(lines[k].get("text", "")):
            for st in sts:
                if st["n"] not in said and st["n"] not in new and _overlap(st["lesson"], sen) >= 0.7:
                    new[st["n"]] = _lead(sen)
        if not new:
            continue
        first_hit = k if first_hit is None else first_hit
        items = _strip(sts, hero, said, new)
        keep = [sh for sh in lines[k]["shots"] if not sh.get("_recap")][:1]
        first_at = next(iter(new.values()))
        line_start = _lead(lines[k]["text"])
        if keep and first_at != line_start:   # câu mở bằng ý khác: giữ cú đầu của đạo diễn, bảng bật đúng chữ bài học
            lines[k]["shots"] = keep + [_board(title, "Tóm lại", items, None, at=first_at)]
            for it in items:   # mốc của ô đầu đã là mốc bảng
                if it.get("at") == first_at:
                    it.pop("at")
        else:
            for it in items:
                if it.get("at") == line_start:
                    it.pop("at")
            lines[k]["shots"] = [_board(title, "Tóm lại", items, None)]
        lines[k].pop("cameo", None)
        said |= set(new)
        put += 1
    # câu ngay trước bài học đầu tiên nhắc "n nước đi": dải ô còn bóng đen bật ra đúng chữ đó, gợi người xem nhớ lại
    if first_hit is not None and first_hit - 1 >= last:
        prev = lines[first_hit - 1]
        for sen in _sentences(prev.get("text", "")):
            if re.search(rf"\b{len(sts)}\s+{re.escape(sts[0]['word'].lower())}", sen.lower()):
                keep = [sh for sh in prev["shots"] if not sh.get("_recap")][:1]
                at = _lead(sen)
                if keep and at != _lead(prev["text"]):
                    prev["shots"] = keep + [_board(title, "Tóm lại", _strip(sts, hero, set(), {}), None, at=at)]
                else:
                    prev["shots"] = [_board(title, "Tóm lại", _strip(sts, hero, set(), {}), None)]
                put += 1
                break
    return put
