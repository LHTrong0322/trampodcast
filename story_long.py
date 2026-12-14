"""Trọng 04/12: video dài 16:9 theo khuôn hình kiểu Lóng, NỘI DUNG giữ nguyên cách viết cũ của kênh (như video index fund).

Kế hoạch đã duyệt (lab/plan.json, do insight_lab viết như cũ) -> chia khối: Mở đầu (hook + intro), từng phần, Tóm lại.
Mỗi khối nhờ story_bot làm đạo diễn hình (khung ngang, không đổi 1 chữ lời đọc), mỗi phần mở bằng bảng tên chương.
Sau đó dựng thêm các short 9:16 (plan["shorts"]), mỗi short kết bằng cảnh like + đăng ký kênh.
Trả về res giống insight_render.render để insight_publish đăng như cũ (SEO, ảnh bìa, chương, Release, Telegram).

    python story_long.py stills lab/plan.json out/      # chỉ đạo diễn + xuất ảnh tĩnh khung ngang, kiểm nhanh trên Mac
    python story_long.py render lab/plan.json out/      # dựng thật (chạy trên GitHub, có key giọng đọc)
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import story as S
import story_bot as SB

WIDE = (1920, 1080)
TALL = (1080, 1920)


def _say(t: str) -> str:
    try:
        import podcast as P
        return P.sanitize_script(t)
    except Exception:
        return t


def section_hints(sec: dict) -> str:
    out = []
    if sec.get("key_stat"):
        out.append(f"- số chính của phần: {sec['key_stat']} ({sec.get('key_label', '')})")
    for b in sec.get("beats") or []:
        what = {k: b[k] for k in ("type", "value", "label", "text", "items", "left", "right", "steps", "source") if b.get(k)}
        out.append(f"- \"{b.get('at', '')}\": {json.dumps(what, ensure_ascii=False)[:300]}")
    for x in sec.get("bullets") or []:
        out.append(f"- ý chính: {x}")
    return "\n".join(out[:20]) or "(không có)"


def blocks(plan: dict) -> list[dict]:
    """[{chapter, text, hints, extra, section}] theo đúng thứ tự đọc."""
    secs = plan.get("sections") or []
    out = []
    opening = " ".join(x for x in (plan.get("hook", ""), plan.get("intro", "")) if x and x.strip())
    if opening:
        out.append({"chapter": "Mở đầu", "text": opening, "section": None,
                    "hints": "\n".join(f"- \"{b.get('at', '')}\": {json.dumps(b, ensure_ascii=False)[:300]}"
                                       for b in plan.get("hook_beats") or []) or "(không có)",
                    "extra": "Đây là đoạn MỞ ĐẦU video dài (quan trọng nhất để giữ chân người xem): câu 1 là cú móc, hình phải bật ngay con số hoặc tình huống gây tò mò. "
                             "CẤM dùng phông ghi [VỪA DÙNG...], CẤM dùng studio xanh trống, trade_night hay news_desk cũ; hãy dựng bối cảnh mới, sống động, khớp 100% kịch bản "
                             "(thiếu phông hoặc đạo cụ riêng như bàn ăn sáng, căn nhà 1958 thì khai báo vẽ mới trong new). Mọi scene BẮT BUỘC có nhân vật hoặc đạo cụ trong things. "
                             "Câu giới thiệu các phần thì dùng board layout list, mỗi phần 1 ô.\n"
                             "LUẬT MỞ ĐẦU GẮT (Trọng 10/12: \"đoạn mở đầu thiếu hấp dẫn\", bot chấm cần từ 9 điểm mới đạt): "
                             "(1) câu 1 và câu 2 mỗi câu ÍT NHẤT 2 cú hình, đổi hình mỗi 1,5 đến 3 giây; "
                             "(2) cú đầu tiên của câu 1 là scene (KHÔNG board, KHÔNG logo đứng một mình): nhân vật chính ĐANG HÀNH ĐỘNG + đạo cụ đúng nghĩa + nhãn số to, bật ngay chữ đầu; "
                             "(3) mỗi con số, tên lớn (công ty, người) trong đoạn này bật ra ĐÚNG chữ đó, có logo thật hoặc nhân vật thật; "
                             "(4) có xung đột nhìn thấy được: lên rồi rơi, giàu rồi suýt phá sản, trước và sau (dùng split); "
                             "(5) câu chào kênh: Smart Penguin trong bối cảnh của câu chuyện (không phông trống, không logo trơ trọi), 1 cú hình là đủ."})
    for i, s in enumerate(secs):
        out.append({"chapter": s["heading"], "text": s["narration"], "section": i, "hints": section_hints(s),
                    "extra": f"Đây là PHẦN {i + 1}/{len(secs)} của video dài: \"{s['heading']}\". Máy đã tự chèn bảng tên chương "
                             "ở đầu câu 1, nên cú hình đầu tiên của câu 1 phải có \"at\" (bật sau vài chữ đầu)."})
    outro = plan.get("outro", "")
    import story_auto as SA
    outro = " ".join(outro.replace(SA.CTA_TEXT, " ").split())   # câu like + đăng ký đọc ở màn đăng ký kênh riêng (cta_line)
    if outro:
        out.append({"chapter": "Tóm lại", "text": outro, "section": None, "hints": "(không có)",
                    "extra": "Đây là đoạn TÓM LẠI cuối video dài: câu tóm tắt dùng board layout list các ý chính. "
                             "Máy tự thêm màn like và đăng ký kênh sau đoạn này, không cần làm."})
    return out


def chapter_board(i: int, total: int, heading: str) -> dict:
    """Thẻ mở chương: tên phần làm tiêu đề gạch vàng, Smart Penguin cầm sổ ở giữa, dòng "Phần i/n" bên dưới."""
    return {"kind": "board", "title": S.money(heading), "layout": "single", "_fixed": True,
            "items": [{"icon": "penguin/clipboard", "text": f"Phần {i + 1}/{total}"}]}


def used_note(lines: list[dict]) -> str:
    """Trọng 10/12 (DIEM-CAN-REVIEW F4): đạo diễn từng khối không biết khối trước đã dùng gì nên NVIDIA lặp 30 ảnh quá 3 lần.
    Báo cho khối sau: món đã đủ 3 lần thì CẤM, món đã 2 lần thì hạn chế."""
    seen: dict[str, int] = {}
    for ln in lines:
        for sh in ln.get("shots") or []:
            if sh.get("_fixed"):
                continue
            halves = [sh] + [sh.get(k) or {} for k in ("top", "bottom")]
            for h in halves:
                for aid in ([h["set"]] if h.get("set") else []) + [t["id"] for t in h.get("things") or [] if isinstance(t, dict) and t.get("id")]:
                    seen[aid] = seen.get(aid, 0) + 1
            for it in sh.get("items") or []:
                if it.get("icon"):
                    seen[it["icon"]] = seen.get(it["icon"], 0) + 1
    logos = sorted(k for k, v in seen.items() if v >= 3 and k.startswith("logo/"))   # 11/12: logo NVDA 26 lần, nhưng logo vẫn bắt buộc khi câu nhắc tên
    ban = sorted(k for k, v in seen.items() if v >= 3 and not k.startswith("logo/"))
    lim = sorted(k for k, v in seen.items() if v == 2 and not k.startswith("logo/"))
    out = ""
    if logos:
        out += "\nLOGO ĐÃ HIỆN QUÁ NHIỀU, chỉ đặt lại khi câu đang đọc NÓI RÕ TÊN công ty đó, còn lại dùng cảnh/nhân vật/đạo cụ khác: " + ", ".join(logos)
    if ban:
        out += "\nCÁC KHỐI TRƯỚC ĐÃ DÙNG ĐỦ 3 LẦN, CẤM DÙNG NỮA (bot chấm trừ còn 5 điểm): " + ", ".join(ban)
    if lim:
        out += "\nĐã dùng 2 lần, chỉ dùng thêm khi bắt buộc: " + ", ".join(lim)
    return out


SCRIPT_PLAN_PROMPT = """Bạn là ĐẠO DIỄN HÌNH của một video dài 16:9 trên kênh Smart Penguin Insights (nhân vật vector kiểu Pudgy Penguin).
TRƯỚC KHI dựng từng đoạn, bạn ĐỌC TRỌN kịch bản từ câu đầu tới câu cuối dưới đây và lên KẾ HOẠCH HÌNH CHUNG cho cả video,
để các đoạn sau nối mạch với đoạn trước (cùng nhân vật đúng tuổi đúng thời kỳ, hình ảnh ẩn dụ lặp lại có chủ đích, phần tổng hợp
nhắc lại đúng hình đã gieo). Chưa dựng từng câu, chỉ lên kế hoạch.

KHO ĐỒ NGHỀ (chỉ chọn tên có trong kho; thiếu thì ghi "cần vẽ: mô tả"):
{kit}

KỊCH BẢN ĐẦY ĐỦ:
{script}

Trả JSON đúng dạng:
{{"through_line": "1 câu: mạch hình xuyên suốt video",
 "characters": [{{"who": "tên nhân vật", "looks": "ngoại hình/tuổi theo từng giai đoạn, phần nào dùng bản nào (vd bản nhí CHỈ ở tuổi thơ)"}}],
 "motifs": ["hình ẩn dụ lặp lại và ý nghĩa, vd: lâu đài có hào nước = lợi thế cạnh tranh, mỗi lần nhắc con hào thì quay lại hình này"],
 "sections": [{{"chapter": "tên phần đúng như kịch bản", "arc": "mở bằng hình gì, cao trào ở câu nào, kết bằng hình gì",
               "hero_set": "phông chủ đạo trong kho", "hero_things": ["món chủ đạo trong kho"], "avoid": "điều cần tránh"}}],
 "callbacks": ["câu ở phần sau nhắc lại hình nào đã gieo ở phần trước"]}}"""


def script_plan(plan: dict, ask=None) -> dict:
    """Trọng 14/12 ("bot đạo diễn đọc kịch bản full từ đầu đến cuối trước khi dựng"): 1 lượt đạo diễn đọc trọn kịch bản,
    lên kế hoạch hình chung. Kế hoạch được dặn vào từng khối (direct_long) và vòng sửa của bot chấm (story_review._redo).
    Tắt: STORY_SCRIPT_PLAN=0. Lỗi thì dựng như cũ (từng khối), không dừng lượt dựng."""
    if os.environ.get("STORY_SCRIPT_PLAN", "1") == "0":
        return {}
    bl = blocks(plan)
    script = "\n\n".join(f"[{b['chapter']}]\n{_say(b['text'])}\nGợi ý hình của kịch bản:\n{b['hints']}" for b in bl)
    try:
        res = (ask or SB.ask_director)(SCRIPT_PLAN_PROMPT.format(kit=SB.kit_catalog(script), script=script))
    except Exception as ex:
        print(f"   ! đạo diễn chưa lên được kế hoạch chung ({str(ex)[:120]}), dựng từng khối như cũ", flush=True)
        return {}
    if not isinstance(res, dict) or not (res.get("sections") or res.get("through_line")):
        return {}
    print(f"Đạo diễn đã đọc trọn kịch bản, kế hoạch chung: {str(res.get('through_line', ''))[:160]}", flush=True)
    return res


def plan_note(sp: dict | None, chapter: str | None = None) -> str:
    """Kế hoạch chung -> lời dặn cho 1 khối (chapter) hoặc cả video (None, dùng ở vòng sửa)."""
    if not sp:
        return ""
    out = ["\nKẾ HOẠCH HÌNH CHUNG (đạo diễn đã đọc trọn kịch bản, PHẢI theo để các đoạn nối mạch):"]
    if sp.get("through_line"):
        out.append(f"- Mạch xuyên suốt: {sp['through_line']}")
    for c in sp.get("characters") or []:
        if isinstance(c, dict):
            out.append(f"- Nhân vật {c.get('who', '')}: {c.get('looks', '')}")
    for m in sp.get("motifs") or []:
        out.append(f"- Hình lặp có chủ đích: {m}")
    for sec in sp.get("sections") or []:
        if not isinstance(sec, dict) or (chapter is not None and sec.get("chapter", "").strip().lower() != chapter.strip().lower()):
            continue
        things = ", ".join(str(x) for x in sec.get("hero_things") or [])
        out.append(f"- Phần \"{sec.get('chapter', '')}\": {sec.get('arc', '')}"
                   + (f" Phông chủ đạo: {sec['hero_set']}." if sec.get("hero_set") else "")
                   + (f" Món chủ đạo: {things}." if things else "") + (f" Tránh: {sec['avoid']}." if sec.get("avoid") else ""))
    for cb in sp.get("callbacks") or []:
        out.append(f"- Nhắc lại hình: {cb}")
    return "\n".join(out)[:2500] if len(out) > 1 else ""


def direct_long(plan: dict, ask=None) -> tuple[dict, list[tuple[int, str]]]:
    """Kịch bản hình cả video dài + [(chỉ số câu bắt đầu, tên chương)]."""
    lines, marks, wish, dropped = [], [], [], []
    if plan.get("art_style"):   # Trọng 12/12: "art_style": "vector" -> đạo diễn chỉ dùng món vector, món vẽ mới cùng nét vector
        os.environ["KIT_ART_STYLE"] = str(plan["art_style"])
    secs = plan.get("sections") or []
    bl = blocks(plan)
    sp = script_plan(plan, ask)   # Trọng 14/12: đọc trọn kịch bản trước, rồi mới dựng từng khối
    for b in bl:
        story = SB.direct(plan, text=_say(b["text"]), ask=ask, wide=True, hints=b["hints"], title=b["chapter"],
                          cta=b is bl[-1], extra=b["extra"] + plan_note(sp, b["chapter"]) + used_note(lines),
                          open_block=b is bl[0])   # khối cuối kết bằng màn like + đăng ký kênh
        if b["section"] is not None and story["lines"]:
            # Trọng 09/12: bảng mở chương phải hiện đủ lâu (~2.5-3s) để người xem kịp đọc, không lướt qua dưới 1s
            ch_line = {"text": f"{b['chapter']}.", "pause": 1.4, "shots": [chapter_board(b["section"], len(secs), b["chapter"])]}
            story["lines"].insert(0, ch_line)
        marks.append((len(lines), b["chapter"]))
        lines += story["lines"]
        wish += story.get("wish") or []
        dropped += story.get("dropped") or []
    out = {"kind": "story", "title": plan.get("title", ""), "lines": lines, "wish": wish, "dropped": dropped,
            "label_style": plan.get("label_style") or "clean",
            # Trọng 12/12: "motion": "3d" -> Story.tsx dựng chuyển động 3D đầy đủ (chỉ video ghi cờ này)
            "motion": plan.get("motion") or "", "art_style": plan.get("art_style") or "",
            "timeline": plan.get("timeline") or []}
    if sp:
        out["script_plan"] = sp
    recap(plan, out, marks)
    return out, marks


def recap(plan: dict, story: dict, marks: list[tuple[int, str]]) -> None:
    """Trọng 14/12: mạch tổng hợp từng phần (dải ô bài học lật dần), máy làm, không tốn lượt bot. Xem story_recap.py."""
    try:
        import story_recap as RC
        put = RC.apply(plan, story, marks)
        if put:
            print(f"   + máy dựng mạch tổng hợp (thẻ chương, ô bài học, tóm lại): {put} cú hình", flush=True)
    except Exception as ex:
        print(f"   ! không dựng được mạch tổng hợp ({str(ex)[:120]})", flush=True)


def free_voice(voice: str) -> bool:
    """Giọng free (nháp Hải Đăng, VieNeu clone, ElevenLabs thử): đọc không tốn lượt Gemini, nên cổng chất lượng
    không chặn xuất (Trọng cần xem nháp; bước lưu khung nháp chỉ chạy khi dựng thành công)."""
    return (voice or "").startswith(("vieneu:", "vieneu_clone:", "elevenlabs:"))


def usable_resume(plan: dict, resume: dict | None) -> bool:
    """13/12: khung của lượt trước dùng nối tiếp được không: có câu, và mọi câu đều nằm nguyên văn trong kịch bản hiện tại
    (kịch bản đã sửa lời sau lượt đó thì khung lệch lời, phải đạo diễn lại)."""
    if not resume or not resume.get("lines"):
        return False
    import re
    norm = lambda x: re.sub(r"\s+", " ", str(x)).strip().lower()
    full = norm(" ".join(_say(b["text"]) for b in blocks(plan)) + " " + " ".join(b["text"] for b in blocks(plan)))
    heads = {norm(f"{b['chapter']}.") for b in blocks(plan)} | {norm(b["chapter"]) for b in blocks(plan)}
    for ln in resume["lines"]:
        t = norm(ln.get("text", ""))
        shots = ln.get("shots") or []
        if not t or any(sh.get("kind") == "subscribe" for sh in shots):
            continue   # màn đăng ký kênh cuối do máy viết, không có trong kịch bản
        # 13/12 (lượt 5 và 6 không nối tiếp được): câu thẻ chương do máy viết ("Phần 1: ...") không có trong lời kịch bản
        if t in heads or (shots and all(sh.get("_fixed") and sh.get("kind") == "board" for sh in shots)):
            continue
        if t[:60] not in full and t[-60:] not in full:
            print(f"   Câu khung cũ không có trong kịch bản: {t[:80]}", flush=True)
            return False
    return True


def render(lab: Path, out_dir: Path, voice: str = "", shorts: bool = True, ask=None, preset: dict | None = None,
           resume: dict | None = None, storyboard_only: bool = False) -> dict:
    """preset (Trọng 07/12): khung hình của bản nháp giọng free đã duyệt (nhap.py). Có thì dựng đúng khung đó,
    không đạo diễn hay chấm lại, để bản giọng chính giống hệt bản nháp Trọng đã xem.
    storyboard_only (Trọng 14/12): chỉ đạo diễn + chấm khung + xuất bảng phân cảnh (storyboard.py) để Trọng duyệt,
    KHÔNG đọc giọng, KHÔNG dựng video. Duyệt xong mới chạy nháp/bản chính trên đúng khung này (drafts/<tên>/)."""
    plan = json.loads((lab / "plan.json").read_text(encoding="utf-8"))
    data = json.loads((lab / "data.json").read_text(encoding="utf-8")) if (lab / "data.json").exists() else {}
    out_dir.mkdir(parents=True, exist_ok=True)
    tag = lab.name
    plan.setdefault("tag", tag)   # Trọng 05/12: mã video để nhật ký cảnh biết bản nào được đăng công khai
    if preset and preset.get("lines"):
        story = preset
        if plan.get("motion"):   # 12/12: cờ chuyển động 3D lấy theo kịch bản, kể cả khung nháp cũ chưa ghi
            story["motion"] = plan["motion"]
        if plan.get("timeline"):   # 12/12: thanh mốc năm lấy theo kịch bản
            story["timeline"] = plan["timeline"]
        marks = [(int(k), str(n)) for k, n in preset.get("marks") or []]
        print(f"Dùng khung hình bản nháp đã duyệt ({len(story['lines'])} câu), không đạo diễn lại", flush=True)
    else:
        if usable_resume(plan, resume):
            # 13/12 (NVIDIA lượt 4 chỉ còn 1 câu mở đầu dưới 9): dùng lại khung đã chấm của lượt trước, chấm và sửa tiếp
            # đúng chỗ hỏng, không đạo diễn lại 118 câu (đạo diễn lại thì câu đã đạt có thể hỏng lại, tốn thêm lượt)
            story = {k: v for k, v in resume.items() if k not in ("review", "audience_review")}
            marks = [(int(k), str(n)) for k, n in resume.get("marks") or []]
            for k in ("motion", "timeline"):
                if plan.get(k):
                    story[k] = plan[k]
            print(f"Dựng nối tiếp khung lượt trước ({len(story['lines'])} câu), chỉ chấm và sửa câu chưa đạt", flush=True)
            recap(plan, story, marks)   # 14/12: khung lượt trước cũng có mạch tổng hợp mới
            try:   # luật máy mới (logo, người, nhóm người) áp luôn lên khung cũ, không cần đạo diễn lại
                put = SB.ensure_people(story) + SB.ensure_groups(story, plan.get("title", "")) + SB.ensure_logos(story)
                if put:
                    print(f"   + máy gắn nhân vật/nhóm/logo còn thiếu trên khung cũ: {put} chỗ", flush=True)
            except Exception as ex:
                print(f"   ! không gắn được nhân vật/logo trên khung cũ ({str(ex)[:120]})", flush=True)
        else:
            if resume:
                print("Khung lượt trước lệch lời kịch bản hiện tại, đạo diễn lại từ đầu", flush=True)
            story, marks = direct_long(plan, ask)
        if plan.get("brand_intro"):   # 13/12: cú hình bị intro thương hiệu phủ, bot chấm bỏ qua (NVIDIA câu 6 bị chấm 4 oan)
            SB.mark_intro(story)
        try:   # 14/12: nhãn tên người thật ở mở đầu + lần đầu xuất hiện, logo/nhãn trong vùng an toàn (áp cả lên khung lượt trước)
            put = SB.polish(story, wide=True)
            if put:
                print(f"   + máy gắn nhãn tên / dời logo, nhãn vào vùng an toàn: {put} chỗ", flush=True)
        except Exception as ex:
            print(f"   ! không chỉnh được nhãn tên/vùng an toàn ({str(ex)[:120]})", flush=True)
        voice_err = ""
        if (os.environ.get("STORY_PREVOICE", "1") != "0" and not voice.startswith(("vieneu", "elevenlabs"))
                and not storyboard_only):
            # Trọng 13/12 (lượt 7 chấm khung 2 tiếng rồi mới hết lượt giọng ở câu 123/125): đọc giọng TRƯỚC, vào kho tts-cache
            try:
                print("Đọc giọng trước khi chấm khung (lời không đổi khi chấm, dựng thật dùng lại kho, không tốn thêm lượt)", flush=True)
                S.prevoice(story, voice, workdir=Path("story_long_voice"))
            except Exception as ex:
                voice_err = str(ex)[:300]
                print(f"   ⚠ Chưa đọc đủ giọng ({voice_err}). Vẫn chấm và sửa khung, lưu khung để lượt sau chỉ đọc nốt giọng", flush=True)
        import story_review as RV   # Trọng 04/12: chấm điểm từng khung, sửa khung lạc nghĩa TRƯỚC khi đọc giọng và dựng
        story = RV.review(plan, story, WIDE, out_dir / "review-long")
        print(RV.summary(story), flush=True)
        story["marks"] = [[k, n] for k, n in marks]   # lưu mốc chương để bản giọng chính dùng lại
        ok_gate, why_gate = RV.gate(story)
        # Trọng 13/12 ("có lỗi thì vẫn ra file như cũ nhé để tôi xem lại"): cổng KHÔNG chặn nữa. Máy đã sửa từng câu hết lượt
        # (story_review.review), câu nào vẫn chưa đạt thì vẫn đọc giọng, xuất video, kèm danh sách câu còn thấp gửi Telegram.
        if not ok_gate:
            print(f"   ⚠ Còn câu chưa đạt sau khi sửa hết lượt, VẪN XUẤT VIDEO để Trọng xem: {why_gate}", flush=True)
    for k, _name in marks:   # Trọng 07/12: hết một phần thì nghỉ lâu hơn trước khi sang chương mới
        if 0 < k <= len(story["lines"]):
            story["lines"][k - 1]["pause"] = 1.1
    if plan.get("brand_intro"):   # Trọng 12/12: intro avatar phù thuỷ phát đúng câu chào kênh, giọng chờ intro chạy xong
        story["brand_intro"] = plan["brand_intro"]
        for ln in story["lines"]:
            if "chào mừng mọi người" in ln["text"].lower():
                ln["pause"] = max(float(ln.get("pause") or 0), 2.2)
                break
    (out_dir / "hinh-long.json").write_text(json.dumps(story, ensure_ascii=False, indent=1), encoding="utf-8")
    if storyboard_only:
        import storyboard as SBD
        story.setdefault("marks", [[k, n] for k, n in marks])
        sheets = SBD.make(story, out_dir / "storyboard", WIDE, marks=story["marks"], title=plan.get("title", ""))
        print(f"Bảng phân cảnh: {len(sheets)} tờ, {sum(len(ln.get('shots') or []) for ln in story['lines'])} cú hình, "
              "CHƯA đọc giọng, CHƯA dựng video. Chờ Trọng duyệt.", flush=True)
        return {"storyboard": sheets, "story": story, "chapters": [(0.0, n) for _, n in marks], "plan": plan}
    long_path = out_dir / f"smart-penguin-{tag}-16x9.mp4"
    patch_file = Path("patch_cut_url.txt")
    if patch_file.exists():
        import urllib.request
        url = patch_file.read_text(encoding="utf-8").strip()
        print(f"Tải bản video đã cắt sẵn lỗi âm thanh: {url}", flush=True)
        urllib.request.urlretrieve(url, long_path)
        return {"long": long_path, "shorts": [], "chapters": [(0.0, n) for _, n in marks], "duration": 625.78,
                "voice": voice or "story", "plan": plan, "data": data, "scenes": [], "story": story}
    print(f"Dựng video dài khuôn kể chuyện · {len(story['lines'])} câu", flush=True)
    try:
        r = S.render(story, long_path, voice=voice, workdir=Path("story_long_voice"), size=WIDE)
    except Exception as ex:
        if "hết lượt" in str(ex):
            raise RuntimeError("HẾT LƯỢT GIỌNG Gemini trong ngày, chưa đọc đủ lời nên chưa xuất được video. Khung đã chấm "
                               "(hinh-long.json) và giọng đã đọc đều được lưu: chạy lại sau 15:00 giờ VN với resume_run = mã run "
                               f"này, chỉ tốn vài lượt giọng còn thiếu. Lỗi: {str(ex)[:300]}") from ex
        raise
    try:
        import tts_qa
        glitches = tts_qa.clean_video_glitches(str(long_path))
        if glitches:
            print(f"Đã tự động cắt {len(glitches)} đoạn vấp/ực âm thanh: {glitches}", flush=True)
    except Exception as ex:
        print(f"Bỏ qua bước tự cắt âm thanh: {ex}", flush=True)
    try:
        import viral_thumbs
        thumbs = viral_thumbs.make_3_thumbs(plan, out_dir, tag, story=story, video_path=long_path)
        if thumbs:
            print(f"Đã dựng {len(thumbs)} mẫu thumbnail viral 1080p: {[t.name for t in thumbs]}", flush=True)
    except Exception as ex:
        print(f"Bỏ qua bước dựng bộ 3 thumbnail viral: {ex}", flush=True)
    chapters = [(round(r["starts"][k], 2) if k < len(r["starts"]) else 0.0, name) for k, name in marks]
    if chapters:
        chapters[0] = (0.0, chapters[0][1])
    res = {"long": long_path, "shorts": [], "chapters": chapters, "duration": r["duration"], "voice": voice or "story",
           "plan": plan, "data": data, "scenes": [], "story": story}
    if not shorts:
        return res
    res["shorts"] = render_shorts(plan, out_dir, tag, voice, ask, presets=(preset or {}).get("shorts"))
    return res


def render_shorts(plan: dict, out_dir: Path, tag: str, voice: str = "", ask=None,
                  presets: dict | None = None) -> list[dict]:
    """Các short 9:16 của kế hoạch (plan["shorts"]), mỗi short chấm khung rồi dựng, kết bằng màn like + đăng ký kênh.
    Trọng 05/12: dựng riêng short (không dựng video dài) để thay short cũ đã lên lịch."""
    import story_review as RV
    out_dir.mkdir(parents=True, exist_ok=True)
    import highlight_bot as HB
    if HB.wants_auto(plan):
        # 10/12: "highlight": true = bot khán giả khó tính chọn câu ghép Short từ lời đã duyệt.
        # Đã có khung nháp thì dùng đúng các Short của bản nháp (bản chính khớp 100% bản Trọng đã xem), không chọn lại.
        if presets:
            keys = sorted(presets, key=lambda k: int(k) if str(k).isdigit() else 99)
            plan["shorts"] = [int((presets[k].get("_short") or {}).get("section", 0)) for k in keys]
            plan["short_titles"] = [str((presets[k].get("_short") or {}).get("title", "")) for k in keys]
        else:
            picked = HB.pick(plan, ask=ask)
            if not picked:
                raise RuntimeError("highlight_bot: không Short nào đạt từ 8 điểm ở cả 4 tiêu chí, không dựng")
            HB.apply(plan, picked)
            for k, x in enumerate(picked, 1):
                print(f"Highlight Short {k}: câu {x['ids'][0]} đến {x['ids'][-1]}, khoảng {x['duration']} giây, "
                      f"điểm {x['scores']}: {x['title']}", flush=True)
    shr = plan.get("short_hooks") or {}
    titles = plan.get("short_titles") or []
    out = []
    if plan.get("art_style"):
        os.environ["KIT_ART_STYLE"] = str(plan["art_style"])
    for n, i in enumerate(plan.get("shorts") or []):
        try:
            title = str((titles[n] if n < len(titles) else "") or shr.get(str(i)) or shr.get(i) or plan["sections"][i]["heading"])
            st = (presets or {}).get(str(n + 1))   # khung hình bản nháp đã duyệt (nhap.py)
            if st:
                print(f"Short {n + 1}: dùng khung hình bản nháp đã duyệt", flush=True)
            else:
                st = SB.direct(plan, n=n, ask=ask, title=title if n < len(titles) else None)
                st = RV.review(plan, st, TALL, out_dir / f"review-short{n + 1}")
                print(f"Short {n + 1}: " + RV.summary(st), flush=True)
                ok_s, why_s = RV.gate(st)
                if not ok_s:   # Trọng 13/12: không bỏ short nữa, vẫn xuất kèm danh sách câu còn thấp
                    print(f"   ⚠ Short {n + 1} còn câu chưa đạt ({why_s}), vẫn xuất để Trọng xem", flush=True)
            st["_short"] = {"section": i, "title": title}   # để bản chính dựng lại đúng Short này
            for k in ("motion", "label_style"):   # 12/12: short cùng kiểu chuyển động, kiểu nhãn với video dài
                if plan.get(k):
                    st[k] = plan[k]
            (out_dir / f"hinh-short{n + 1}.json").write_text(json.dumps(st, ensure_ascii=False, indent=1), encoding="utf-8")
            sp = out_dir / f"smart-penguin-{tag}-short{n + 1}-9x16.mp4"
            S.render(st, sp, voice=voice, workdir=Path(f"story_short{n + 1}_voice"), size=TALL)
            out.append({"path": sp, "section": i, "title": S.money(title)})
        except Exception as ex:   # 1 short lỗi không làm mất các phần khác
            print(f"   ! short {n + 1} lỗi: {str(ex)[:300]}", flush=True)
    return out


def main(argv: list[str]) -> int:
    if len(argv) < 3 or argv[0] not in ("stills", "render"):
        print(__doc__)
        return 1
    plan_path, out = Path(argv[1]), Path(argv[2])
    out.mkdir(parents=True, exist_ok=True)
    if argv[0] == "render":
        lab = plan_path.parent
        res = render(lab, out)
        print(json.dumps({k: str(v) for k, v in res.items() if k in ("long", "shorts", "chapters", "duration")}, ensure_ascii=False))
        return 0
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    ask = None
    if os.getenv("STORY_ASK") == "gpt":   # trên Mac claude -p hay lỗi đăng nhập: thử bằng GPT qua Codex
        import re
        import ai_image as AI

        def ask(p: str) -> dict:
            m = re.search(r"\{.*\}", AI.codex_text(p + "\n\nChỉ in ra JSON hợp lệ, không thêm chữ nào khác."), re.S)
            return json.loads(m.group(0)) if m else {}
    elif os.getenv("STORY_ASK") == "claude":   # 10/12: Claude CI hết lượt tuần thì dùng Claude đăng nhập sẵn trên Mac (claude -p)
        import script_review as SR

        def ask(p: str) -> dict:
            return SR.run_claude(p, turns=8, timeout=1500)
    if ask:
        SB._ask = ask
    story, marks = direct_long(plan, ask)
    if os.getenv("STORY_REVIEW", "1") != "0":
        import story_review as RV
        story = RV.review(plan, story, WIDE, out / "review")
        print(RV.summary(story))
    (out / "hinh-long.json").write_text(json.dumps(story, ensure_ascii=False, indent=1), encoding="utf-8")
    print("Chương:", marks)
    os.environ["STORY_WIDE"] = "1"
    return S.main(["stills", str(out / "hinh-long.json"), str(out)])


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
