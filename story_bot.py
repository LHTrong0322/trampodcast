"""Trọng 04/12: "bộ rule Lóng ngon khi làm video nhưng đừng học content của Lóng. Content giữ nguyên như video index fund,
những video đã push trên kênh".

Nên chia 2 việc tách bạch:
  1. NỘI DUNG: viết bằng đúng bộ viết cũ của kênh (insight_lab: prompt cũ, Claude chấm kịch bản, luật giá trị), Trọng duyệt
     trên Telegram như trước. File này KHÔNG đụng vào lời đọc.
  2. HÌNH: "đạo diễn hình" (Claude) đọc lời đã duyệt, chọn cảnh trong bộ đồ nghề cố định (assets/kit) theo luật dựng kiểu Lóng,
     ra kịch bản hình cho story.py. Câu chữ giữ nguyên từng chữ (máy ghép lại lời gốc, không lấy lời từ AI).

    python story_bot.py <kế hoạch đã duyệt.json> <ra kịch bản hình.json>     # thử trên máy có Claude
"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

import dialogue as D
import story as S

ROOT = Path(__file__).resolve().parent
MAX_LINE_WORDS = 38   # mỗi lần đọc giọng tối đa khoảng 12 giây, ngắt ở cuối câu
# Trọng 05/12: short index fund có câu dài 3 câu, 12 giây mà chỉ 1 hình. Khuôn kể chuyện: mỗi câu 1 lượt (câu ngắn dưới
# STORY_MIN_WORDS chữ thì gộp với câu sau), để câu nào cũng có hình riêng.
STORY_LINE_WORDS = 22


def _nodash(s: str) -> str:
    return re.sub(r"\s*[\u2013\u2014]\s*", ", ", s)


def short_text(plan: dict, cta: bool = True, n: int = 0) -> str:
    """Lời đọc của short thứ n đúng như khuôn cũ: đoạn tinh tuý của phần (short_spans from..to) + câu kết short_cta."""
    scripts = plan.get("short_scripts") or []
    if n < len(scripts) and str(scripts[n]).strip():   # Trọng 05/12: short = highlight ghép sẵn từ video dài (có cú móc mở đầu)
        cta = str(plan.get("short_cta") or "").strip() if cta else ""
        return _nodash((str(scripts[n]).strip() + (" " + cta if cta else "")).strip())
    i = (plan.get("shorts") or [0])[n]
    sec = (plan.get("sections") or [{}])[i]
    body = str(sec.get("narration") or "").strip()
    spans = plan.get("short_spans") or []
    sp = spans[n] if n < len(spans) else {}
    if isinstance(sp, dict) and sp.get("from"):
        k = body.lower().find(str(sp["from"]).lower())
        if k >= 0:
            body = body[k:]
    if isinstance(sp, dict) and sp.get("to"):
        k = body.lower().find(str(sp["to"]).lower())
        if k >= 0:
            body = body[:k + len(sp["to"])]
            if not re.search(r"[.!?…]$", body):
                body += "."
    cta = str(plan.get("short_cta") or "").strip() if cta else ""
    return _nodash((body + (" " + cta if cta else "")).strip())


def locked_text(plan: dict, n: int = 0) -> str:
    """Lời đọc short của kịch bản đã khoá: câu mở (short_hooks/hook) nếu thân bài chưa có, rồi thân bài và câu kết short_cta."""
    i = (plan.get("shorts") or [0])[n] if plan.get("shorts") else 0
    shr = plan.get("short_hooks") or {}
    hook = str(shr.get(str(i)) or shr.get(i) or plan.get("hook") or "").strip()
    body = short_text(plan, cta=True, n=n)
    if hook and hook.lower()[:40] not in body.lower():
        body = _nodash(hook + " " + body)
    return body


def split_lines(text: str, max_words: int = MAX_LINE_WORDS) -> list[str]:
    """Chia lời đọc thành các lượt đọc giọng: gộp câu liền nhau, mỗi lượt tối đa max_words chữ, không cắt giữa câu."""
    sents = [s.strip() for s in re.split(r"(?<=[.!?…])\s+", text.strip()) if s.strip()]
    out, cur = [], ""
    for s in sents:
        if cur and len((cur + " " + s).split()) > max_words:
            out.append(cur)
            cur = s
        else:
            cur = (cur + " " + s).strip()
    if cur:
        out.append(cur)
    return out


def kit_catalog(context: str = "") -> str:
    kit, cast = S.load_kit(), D.load_cast()
    import mascot as MS
    import draw_kit as DK
    # Trọng 05/12: video cạnh nhau thì hạn chế trùng phông, cách xa thì dùng lại được (không cấm hẳn)
    seen = DK.last_seen()
    ctx_low = context.lower()
    ctx_words = {w for w in re.findall(r"[a-zA-Z0-9À-ỹ]{2,}", ctx_low)} if ctx_low else set()

    def _rel(k: str, v: dict) -> int:
        if not ctx_words:
            return 0
        blob = f"{k.replace('_', ' ')} {v.get('vi', '')} {v.get('en', '')}".lower()
        words = set(re.findall(r"[a-zA-Z0-9À-ỹ]{2,}", blob))
        return len(ctx_words & words)

    def tag(k: str) -> str:
        ago = seen.get(k)
        if not ago:
            return "  [lâu chưa dùng, dùng thoải mái]"
        if ago <= 2:
            return f"  [VỪA DÙNG ở {'video ngay trước' if ago == 1 else '2 video trước'}: hạn chế]"
        return f"  [dùng cách đây {ago} video, dùng lại được]"

    vec = DK.vector_mode()   # Trọng 12/12: video nét vector chỉ được dùng món vector (pudgy_v_* và món vẽ mới cờ vector)

    def is_vec(k: str, v: dict) -> bool:
        return k.startswith("pudgy_v_") or bool(v.get("vector"))

    valid_sets = [(k, v) for k, v in kit["sets"].items() if S.set_file(kit, k) and (not vec or is_vec(k, v))]
    if ctx_words and len(valid_sets) > 45:
        valid_sets.sort(key=lambda kv: (_rel(kv[0], kv[1]) * 3 + (1 if not seen.get(kv[0]) else 0)), reverse=True)
        valid_sets = valid_sets[:45]
    sets = "\n".join(f"  {k}: {v.get('vi', '')}" + tag(k) for k, v in valid_sets)

    all_props = [(k, v) for k, v in kit["props"].items()
                 if not k.startswith("_") and not v.get("hide") and not v.get("person") and (S.KIT / "props" / f"{k}.png").exists()
                 and (not vec or is_vec(k, v))]
    if ctx_words and len(all_props) > 85:
        core = all_props[:25]
        rest = sorted(all_props[25:], key=lambda kv: _rel(kv[0], kv[1]), reverse=True)[:60]
        all_props = core + rest
    props = ", ".join(f"{k} ({v['vi']})" for k, v in all_props)

    ppl = [f"  penguin (Smart Penguin, MC của kênh, kính râm, áo blouse): {', '.join(sorted(MS.poses()))}"]
    for cid, c in cast["characters"].items():
        if cid != "penguin" and c.get("poses") and not vec:
            if not ctx_words or cid in ctx_low or c.get("name", "").lower() in ctx_low:
                ppl.append(f"  {cid} ({c.get('desc', '')[:90]}): {', '.join(c['poses'])}")
    logos = ", ".join(sorted(f"logo/{f.stem}" for f in (ROOT / "assets" / "logos").glob("*.png")))
    all_people = [(k, v) for k, v in kit["props"].items() if v.get("person") and (S.KIT / "props" / f"{k}.png").exists()
                  and (not vec or is_vec(k, v))]
    if ctx_words and len(all_people) > 25:
        all_people.sort(key=lambda kv: _rel(kv[0], kv[1]), reverse=True)
        all_people = all_people[:25]
    people = ", ".join(f"{k} ({v['vi']})" for k, v in all_people)
    vnote = ("NÉT VECTOR (Trọng 12/12): video này CHỈ dùng món trong danh sách dưới (dàn Pudgy vector và món vector). "
             "Thiếu phông hay đạo cụ nào thì KHAI BÁO món mới trong \"new\", máy vẽ ngay cùng nét vector. "
             "Mỗi chương nên có 1 đến 2 phông mới, đạo cụ mới cho từng mốc chuyện quan trọng.\n\n") if vec else ""
    return (vnote + f"PHÔNG (set):\n{sets or '  (chưa có phông vector: khai báo phông mới trong new)'}\n\nĐẠO CỤ (id): {props}\n\nNHÂN VẬT (id/tư thế):\n" + "\n".join(ppl)
            + (f"\n  nhân vật vẽ thêm (dùng như đạo cụ, id): {people}" if people else "")
            + f"\n\nLOGO THẬT (id, làm icon bảng hoặc món trong cảnh): {logos}\n"
            "  Công ty, chỉ số, coin chưa có trong danh sách vẫn ghi được logo/<MÃ> (vd logo/TSLA, logo/ETH), máy tự tải.")


FRAME_PORTRAIT = """TOẠ ĐỘ (tỉ lệ khung, 0 đến 1): x là giữa món, y là CHÂN món, h là chiều cao món.
- Nhân vật đứng: y 0.9 đến 0.95, h 0.32 đến 0.45. 2 nhân vật: x 0.3 và 0.72. 3 nhân vật: 0.17, 0.5, 0.83 với h nhỏ hơn.
- Đạo cụ: h 0.12 đến 0.3, đặt chỗ trống, không đè mặt nhân vật. Nhãn: y 0.15 đến 0.3, x khoảng 0.45.
- Mép phải 12% và đáy 20% bị nút ứng dụng che: không đặt chữ ở đó.
- Trong split, mỗi nửa chỉ thấy phần y 0.25 đến 0.75 của cảnh: nhân vật đặt y 0.74, h 0.4.

"""

FRAME_WIDE = """TOẠ ĐỘ (tỉ lệ khung, 0 đến 1), khung NGANG 16:9: x là giữa món, y là CHÂN món, h là chiều cao món (theo chiều cao khung).
- Nhân vật đứng: y 0.92 đến 0.96, h 0.5 đến 0.65 (khung ngang thấp, nhân vật phải to). 2 nhân vật: x 0.28 và 0.72. 3 nhân vật: 0.2, 0.5, 0.8.
- Đạo cụ: h 0.2 đến 0.4, đặt chỗ trống 2 bên nhân vật. Nhãn: y 0.12 đến 0.25, x 0.25 đến 0.75.
- Không có nút ứng dụng che, chỉ chừa 5% mỗi mép.
- split ở khung ngang là chia TRÁI/PHẢI: "top" là nửa trái, "bottom" là nửa phải; mỗi nửa chỉ thấy phần x 0.25 đến 0.75 của cảnh, nhân vật đặt x 0.5, y 0.94, h 0.55.
- board ở khung ngang: tối đa 3 ô xếp ngang (layout row hoặc list).
"""

DIRECTOR_PROMPT = """Bạn là đạo diễn hình cho {frame_name} kênh crypto "Smart Penguin Insights".
Lời đọc ĐÃ ĐƯỢC DUYỆT, bạn KHÔNG sửa, KHÔNG thêm, KHÔNG bỏ chữ nào. Việc của bạn chỉ là chọn HÌNH cho từng câu.

CÁCH DỰNG (học cách dựng của kênh Lóng, KHÔNG học nội dung của Lóng):
- Giọng đọc ở ngoài khung. Không bong bóng thoại, không phụ đề. Hình phải tự kể được câu chuyện.
- Câu nào cũng có hình riêng, đổi hình mỗi 2 đến 5 giây. Mỗi món trong hình bật ra ĐÚNG lúc giọng đọc tới chữ đó ("at").
- Mỗi CON SỐ trong lời đọc phải hiện trên hình đúng lúc đọc tới nó, viết theo luật tiền của kênh: tiền đô ghi kiểu "$5B", "$51K", "$1.5M" (máy cũng tự đổi), còn lại đúng như lời đọc (vd "8%", "1958"),
  thường là ô của bảng trắng (board) hoặc nhãn (label) trên cảnh.
- Xen kẽ 3 kiểu cú hình, không 3 cú liền cùng 1 kiểu:
  scene: phông + nhân vật + đạo cụ + tối đa 2 nhãn chữ ngắn (ví von, tình huống, cảm xúc).
  board: bảng trắng infographic: tiêu đề ngắn, 1 đến 3 ô (icon + số to + chú thích ngắn). Bảng có số to thì ghi "source"
         (tên báo, tổ chức, lấy từ gợi ý bên dưới); không biết nguồn thì để trống, máy tự tìm, KHÔNG bịa nguồn.
         layout: single (1 ô to), row (2 ô so sánh), list (3 ô), steps (các bước có mũi tên, cho phép tính, quy trình).
  split: chia trên dưới, 2 cảnh đối lập (người sợ / người tham, trước / sau, retail / cá voi), mỗi nửa 1 nhãn.
- 2 cú hình liền nhau KHÔNG dùng cùng phông, cả video dùng ít nhất 3 phông khác nhau. Không lặp lại 1 ảnh (phông, đạo cụ hay tư thế nhân vật) quá 3 lần trong cả video. Hình phải liên quan sát kịch bản và liên tục theo mạch chuyện.
- NHÂN VẬT LIÊN QUAN & NHÃN TÊN (Trọng 08/12): CHỈ dùng nhân vật có trong kịch bản, mascot thương hiệu (penguin/*), và cụ Buffett (buffett/*) khi nói về tư duy đầu tư. CẤM TUYỆT ĐỐI cho nhân vật ngoài luồng (như fomo/*) xuất hiện nếu kịch bản không nhắc tới. CHỈ gắn nhãn tên gọn sạch ở gần sát phía trên đầu nhân vật khi có từ 2 nhân vật đứng cạnh nhau để dễ phân biệt (1 nhân vật đứng riêng thì không cần hiện nhãn tên). Riêng người thật (vd Jensen Huang) ở đoạn mở đầu và lần đầu xuất hiện thì máy tự gắn nhãn tên ngay trên đầu (14/12), đạo diễn không cần thêm.
- CẢNH SỐNG ĐỘNG NHƯ THẬT & TỰ PHẢN BIỆN (Trọng 09/12):
  1. KHÔNG ghép các icon rời rạc vô hồn! Cảnh nào nói về hoạt động thật thì nhân vật PHẢI làm hành động đó như thật (nói bữa ăn -> nhân vật ngồi bàn ăn cùng thức ăn; nói hẹn hò -> nhân vật đi hẹn hò với penguin nữ hoặc nhà hàng xa xỉ thật; nói mất việc -> nhân vật ĐẦY ĐỦ ĐẦU TAY CHÂN ôm thùng đồ trước cổng). Nếu bộ đồ nghề chưa có cảnh/tư thế sống động đó thì khai báo vẽ mới trong "new" (ghi rõ "full-body penguin character WITH HEAD").
  2. KHÔNG dùng chart chứng khoán đi xuống (candles_down) cho cảnh tiêu xài hết tiền hay cháy túi (tiền tiêu hết -> dùng ví rỗng, heo đất vỡ, tiền bay). KHÔNG dùng phông trừu tượng/biểu đồ xanh (như waves, market_bg) cho cảnh đời thực (phòng trọ, nhà ở, quán ăn, đường phố) mà phải dùng đúng phông bối cảnh thật.
  3. ĐOẠN MỞ ĐẦU & LỜI CHÀO: CẤM dùng phông news_desk bảng trắng trống ("Kênh tiền dễ hiểu"), CẤM dùng phông studio xanh trống, CẤM dùng phông cũ ghi [VỪA DÙNG...] trong đoạn Mở đầu! Phải dựng mở đầu bằng bối cảnh mới, thật cuốn hút, kịch tính, khớp sát câu chuyện để giữ chân người xem.
  4. KHÔNG dùng hiệu ứng idle "bounce" hay "shake" gây chóng mặt; dùng "breathe" hoặc "none". KHÔNG đặt "rot" nghiêng cho nhãn chữ (luôn để thẳng 0 độ cho sạch, dễ đọc).
  5. KIỂM SOÁT NGHIÊM NGẶT ĐỘ KHỚP KỊCH BẢN & CẤM CẢNH TRỐNG: MỌI cú scene và cả 2 nửa của split BẮT BUỘC có ít nhất 1 nhân vật hoặc đạo cụ hợp lệ trong "things" (đúng ID có trong BỘ ĐỒ NGHỀ hoặc khai báo vẽ mới trong "new"). CẤM bịa ID không tồn tại rồi để máy xoá thành cảnh trống trơn! CẤM TUYỆT ĐỐI dựng cảnh không liên quan tới câu đang đọc (sai nhân vật, sai địa điểm, sai tình huống). Trước khi trả JSON, tự hỏi: "Cảnh này người xem tắt tiếng nhìn vào có thấy cuốn hút, ĐÚNG ĐỊA ĐIỂM/NHÂN VẬT/HÀNH ĐỘNG của câu đang đọc không?" Nếu chưa đạt -> tự sửa lại ngay, KHÔNG làm qua loa.
- ĐA DẠNG CẢNH (Trọng 05/12: "cứ lặp đi lặp lại vài cảnh quen thuộc cho nhiều video thì user sẽ chán"):
  phông ghi [VỪA DÙNG...] (2 video gần nhất đã dùng) thì hạn chế, tối đa 1 cú hình, không cấm hẳn;
  phông dùng cách đây từ 3 video trở lên hoặc lâu chưa dùng thì dùng lại thoải mái.
  Cảnh hợp nội dung hơn mà bộ chưa có (vd văn phòng sàn Binance, phòng họp Fed, hầm đào coin, nhà máy chip, cửa hàng vàng) thì khai báo phông mới, xem luật vẽ thêm bên dưới.
  Bảng trắng (board) chỉ 1 ô là khung trống trơn, người xem chán: tối đa 2 cái cả video; ý có 1 con số thì ưu tiên scene có nhân vật + đạo cụ + nhãn số to.
- SỐ LIỆU PHẢI CÓ HÌNH MINH HOẠ (Trọng 05/12: "số liệu kèm thêm 1 hình là đạt, còn số trống trơn không có gì minh hoạ là tệ"):
  con số nào hiện trên hình cũng phải đi cùng ít nhất 1 hình đúng nghĩa: trong board thì ô có số BẮT BUỘC có "icon" (đạo cụ, logo, nhân vật đúng ý số đó);
  trong scene thì nhãn số đặt cạnh nhân vật hoặc đạo cụ minh hoạ số đó (vd "< $4" cạnh hamburger, "$5B" cạnh túi tiền + logo Goldman Sachs).
  KHÔNG có khung chỉ có con số trên nền trắng.
- Nhãn chữ trên cảnh phải THÊM ý (kết luận, cảm xúc, con số), không chép lại đúng cụm vừa đọc.
- Smart Penguin thò vào góc (cameo) tối đa 2 lần cả video, đúng lúc có câu đùa, câu bất ngờ hay câu hỏi người xem,
  ưu tiên lúc đang là cảnh (scene), tránh lúc bảng trắng.
- Câu đầu (2 giây đầu) phải có hình mạnh nhất: con số sốc hoặc nghịch lý của câu mở, hiện ngay giây 0.
  Trọng 10/12 ("đoạn mở đầu thiếu hấp dẫn"): bot chấm đòi đoạn mở đầu từ 9 điểm, bot khán giả chấm hook 3 giây. Cú đầu của video là scene
  có nhân vật ĐANG HÀNH ĐỘNG + đạo cụ đúng nghĩa + số to, KHÔNG board, KHÔNG logo đứng một mình, KHÔNG mascot vẫy tay trên phông trống.
- LIÊN QUAN TUYỆT ĐỐI (Trọng 10/12: "cảnh dựng nhiều đoạn chưa liên quan tới nội dung"): trước khi chọn hình mỗi câu, gạch ra 3 thứ của câu:
  AI (người, công ty), CÁI GÌ (vật, con số, sự kiện), Ở ĐÂU (địa điểm, thời điểm). Hình phải có ít nhất 2 trong 3 thứ đó, đúng nguyên văn
  (tên công ty có logo thì phải có logo/<MÃ>). Không có món đúng thì khai báo vẽ mới trong "new", KHÔNG lấy món na ná có sẵn.
- Câu cuối (kêu gọi bình luận, theo dõi): cảnh có Smart Penguin vẫy tay hoặc chỉ tay, hoặc board câu hỏi.
- LUẬT CHỌN KIỂU HÌNH (Trọng 04/12, lần 4b bị chê nhiều cảnh làm dáng không nói gì):
  câu giải thích khái niệm, cách làm, có con số -> board (hoặc scene có nhãn chữ nói đúng ý câu, nhãn số).
  scene nhân vật biểu cảm chỉ cho câu kể chuyện, tình huống, cảm xúc; biểu cảm phải đúng nghĩa câu (không cho nhân vật khóc hay hoảng ở câu trung tính).
  split: CẢ 2 nửa phải có nhân vật hoặc đạo cụ ngay từ đầu, không nửa nào chỉ có phông trống.
  Câu tóm tắt ("Tóm lại", "3 điều") -> board layout list liệt kê đủ các ý, mỗi ý 1 ô bật đúng lúc đọc tới.
- Nhân vật: Smart Penguin (penguin/*) là người dẫn và giải thích, cả video 1 giọng kể Smart Penguin.
  Người thật chỉ dùng khi lời đọc nói về đúng người đó (buffett = Warren Buffett). Không dùng nhân vật ngoài luồng không có trong kịch bản.
  Nhân vật vẽ thêm có tên pudgy_*: penguin Pudgy làm vai phụ, đọc câu "dùng khi nói ..." trong mô tả để chọn đúng con hợp câu đang đọc
  (vd pudgy_v_diver cho mua đáy, pudgy_v_judge cho SEC và phán quyết, pudgy_v_pirate cho hack và lừa đảo). Mỗi video dùng tối đa 2 đến 3 con,
  cho đứng cạnh Smart Penguin hoặc đứng riêng làm minh hoạ. Con ghi "chỉ dùng khi nói" (CEO NVIDIA, Buffett) chỉ dùng khi lời đọc nhắc đúng người đó.
- LUẬT SỐ 1 (Trọng 04/12): hình phải minh hoạ ĐÚNG thứ câu đang nói. Nói tới ai thì hình có người đó, nói tới vật gì thì có vật đó,
  nói tới công ty, chỉ số, coin (S&P 500, Apple, Bitcoin, VN30...) thì có LOGO THẬT của nó (logo/<MÃ>, vd S&P 500 là logo/SPX).
  KHÔNG dùng món "na ná" lạc nghĩa (vd nói vợ cụ Buffett mà vẽ trái tim, nói Apple mà vẽ tấm bằng khen).
- Dùng phông, đạo cụ, nhân vật, tư thế, logo có trong bộ dưới đây. {new_rule}
- GIÁ TRỊ CÚ HÌNH (Trọng 04/12): mỗi cú hình ghi "value": "high" (thẻ số, so sánh, ý chính người xem cần đọc kịp),
  "low" (minh hoạ phụ, nhắc lại ý đã có trên hình), "none" (không thêm gì cho người xem: đừng làm, hoặc ghi none để máy bỏ).
  Máy giữ cú high ít nhất 4 giây (cú low phía sau bị lùi hoặc bỏ), cú low chỉ lướt 2,5 giây. Đặt thẻ số high SỚM trong câu
  (ngay chữ đầu của con số), đừng để ở cuối câu rồi chèn cú low ngay sau. Câu ngắn chỉ cần 1 cú high.
- Chữ trên hình tiếng Việt có dấu, ngắn (nhãn tối đa 18 ký tự, tiêu đề board tối đa 34 ký tự, chú thích ô tối đa 30 ký tự).
  Không dùng dấu gạch ngang dài. Không chép nguyên câu lời đọc lên hình.

{frame_rules}
BỘ ĐỒ NGHỀ:
{kit}

KHUÔN JSON 1 cú hình:
  {{"kind": "scene", "set": "<phông>", "things": [{{"id": "<đạo cụ hoặc nhân vật/tư thế>", "x": 0.5, "y": 0.9, "h": 0.4, "at": "<cụm chữ>",
     "anim": "pop|left|right|up|drop", "idle": "breathe|bounce|shake|float|none", "flip": false}}],
   "labels": [{{"text": "...", "x": 0.45, "y": 0.2, "at": "...", "color": "#FFC93C"}}], "zoom": "in|out|none"}}
  {{"kind": "board", "title": "...", "layout": "single|row|list|steps", "source": "...",
   "items": [{{"at": "...", "icon": "<đạo cụ hoặc nhân vật/tư thế>", "big": "8%", "text": "...", "count": true, "color": "#E2504C"}}], "value": "high"}}
  {{"kind": "split", "top": {{"set": "...", "things": [...], "label": "...", "labelColor": "#7BE0A0", "labelAt": "..."}}, "bottom": {{...}}}}
- Cú hình thứ 2 trở đi trong 1 câu phải có "at" (cú hình bắt đầu khi đọc tới cụm đó).
- MỌI "at" phải là cụm 1 đến 4 chữ có NGUYÊN VĂN trong đúng câu đó (giữ nguyên chữ số, dấu).
- count: true chỉ cho số thuần (vd "8%", "5.502.284%"), không cho khoảng hay số có chữ.
- color số: xanh #2E9D5B cho tăng/tốt, đỏ #E2504C cho giảm/xấu, vàng #FFC93C trung tính.

GỢI Ý TỪ KỊCH BẢN DUYỆT (các thẻ hình khuôn cũ, dùng để biết con số và ý chính, không bắt buộc theo):
{hints}

TIÊU ĐỀ SHORT: {title}

CÁC CÂU ĐỌC (đánh số, giữ đúng thứ tự):
{lines}

Trả về JSON: {{"lines": [{{"n": 1, "shots": [...], "cameo": {{"at": "...", "pose": "<tư thế penguin>", "side": "left|right", "dur": 2.4}} hoặc null}}],
 "new": [{{"id": "buffett_wife", "kind": "person|prop|set", "vi": "vợ cụ Buffett", "en": "an elderly lady in a pearl necklace and cardigan"}}],
 "wish": [{{"id": "...", "vi": "...", "en": "..."}}]}}
Số phần tử "lines" phải đúng bằng số câu đọc."""


def hints_of(plan: dict) -> str:
    # 13/12: giữ cả "text" (kế hoạch HÌNH của cú móc, vd Jensen trên sân khấu + dãy máy chủ + logo NVDA). Trước đây bỏ mất,
    # nên vòng sửa mở đầu (story_review._redo gọi direct không truyền hints) đạo diễn lại mà không thấy kế hoạch đã duyệt.
    out = [f"- \"{b.get('at', '')}\": {json.dumps({k: b[k] for k in ('type', 'value', 'label', 'text', 'source') if b.get(k)}, ensure_ascii=False)[:360]}"
           for b in plan.get("hook_beats") or []]   # short mở bằng cú móc của video dài: cần thẻ số của cú móc
    for sec in plan.get("sections") or []:
        for b in sec.get("beats") or []:
            what = {k: b[k] for k in ("type", "value", "label", "text", "items", "left", "right", "steps", "source") if b.get(k)}
            out.append(f"- \"{b.get('at', '')}\": {json.dumps(what, ensure_ascii=False)[:300]}")
    return "\n".join(out[:24]) or "(không có)"


def _ask(prompt: str) -> dict:
    import news_flash as NF
    return NF.ask_json(prompt)


def ask_director(prompt: str) -> dict:
    """Trọng 13/12: "sau không dùng claude làm bot đạo diễn nữa vì tốn quá nhiều credit": đạo diễn chỉ Gemini (xoay key) rồi GPT."""
    import news_flash as NF
    return NF.ask_json(prompt, claude=False)


_FB_USED: dict[str, int] = {}   # 13/12: đếm phông/món thay thế đã dùng trong lượt dựng, để xoay vòng không lặp
_FB_STOP = {"set", "prop", "v", "the", "a", "of", "and", "with", "pudgy", "new", "old", "big", "small",
            "room", "hall", "interior", "background", "scene", "in", "on", "at", "for"}
_FB_GLOOM = {"crash", "crashing", "burning", "burn", "fire", "collapse", "bankrupt", "falling"}   # Trọng 13/12: mở đầu cấm cảnh sập
_FB_DULL = {"studio", "news_desk", "trade_night"}


def _toks(x: str) -> set[str]:
    import re as _re
    return {t for t in _re.split(r"[^a-z0-9]+", str(x).lower()) if len(t) > 1 and t not in _FB_STOP}


def _near(kit: dict, name: str, kind: str, text: str = "") -> str | None:
    """13/12 (NVIDIA nháp: 183 chỗ bị gỡ, 93 khung thành phông studio trống, bot chấm còn 5 điểm và chặn cổng):
    món/phông đạo diễn đặt tên không có trong bộ thì tìm món CÓ SẴN gần nghĩa nhất (trùng chữ trong mã và mô tả),
    ưu tiên món ít dùng. Không món nào gần nghĩa thì trả None."""
    import draw_kit as DK
    want = _toks(name) | (_toks(text) if text else set())
    if not want:
        return None
    pool = kit["sets"] if kind == "set" else kit["props"]
    vec = DK.vector_mode()
    best, key = None, (0, 0)
    for k, v in pool.items():
        if k.startswith("_") or not isinstance(v, dict) or k in _FB_DULL or (_toks(k) & _FB_GLOOM and not want & _FB_GLOOM):
            continue
        if vec and not v.get("vector"):
            continue
        if kind == "set" and not S.set_file(kit, k):
            continue
        sc = len(want & (_toks(k) | _toks(v.get("en", "")) | _toks(v.get("vi", ""))))
        if sc and (sc, -_FB_USED.get(k, 0)) > key:
            best, key = k, (sc, -_FB_USED.get(k, 0))
    if best:
        _FB_USED[best] = _FB_USED.get(best, 0) + 1
    return best


def _fallback_set(kit: dict, name: str = "", text: str = "") -> str:
    """Phông thay khi phông đạo diễn chọn không có. 13/12: tìm phông có sẵn gần nghĩa nhất trước,
    không được thì xoay vòng phông ít dùng nhất (video vector chỉ lấy phông vector), studio là đường cùng."""
    import draw_kit as DK
    hit = _near(kit, name, "set") or _near(kit, name, "set", text)
    if hit:
        return hit
    cands = [k for k, v in kit["sets"].items() if isinstance(v, dict) and k not in _FB_DULL and not _toks(k) & _FB_GLOOM
             and (v.get("vector") or not DK.vector_mode()) and S.set_file(kit, k)]
    if cands:
        k = min(cands, key=lambda c: (_FB_USED.get(c, 0), c))
        _FB_USED[k] = _FB_USED.get(k, 0) + 1
        return k
    return "studio"


def _clean(story: dict) -> tuple[dict, list[str]]:
    """Gỡ phần sai thay vì bỏ cả video: món không có trong bộ, "at" không có trong câu. Trả (kịch bản, danh sách đã gỡ)."""
    kit, cast = S.load_kit(), D.load_cast()
    dropped = []
    for i, ln in enumerate(story["lines"], 1):
        low = ln["text"].lower()

        def ok_at(o: dict, key: str = "at"):
            if o.get(key) and str(o[key]).lower() not in low:
                dropped.append(f"câu {i}: cụm \"{o[key]}\" không có trong câu")
                o.pop(key)

        def fix_scene(sc: dict):
            if sc.get("set") and not S.set_file(kit, sc["set"]):
                dropped.append(f"câu {i}: phông {sc['set']}")
                sc["set"] = _fallback_set(kit, sc["set"], ln["text"])
                dropped[-1] += f" -> {sc['set']}"
            keep = []
            for th in sc.get("things") or []:
                if not S.asset(kit, cast, str(th.get("id", "")))[0]:
                    alt = _near(kit, str(th.get("id", "")), "prop") if "/" not in str(th.get("id", "")) else None
                    dropped.append(f"câu {i}: món {th.get('id')}" + (f" -> {alt}" if alt else ""))
                    if not alt:
                        continue
                    th["id"] = alt
                ok_at(th)
                ok_at(th, "out")
                keep.append(th)
            sc["things"] = keep
            if not sc["things"]:
                fb = "buffett/explain" if ("buffett" in low or "buffett" in str(story.get("title", "")).lower()) and S.asset(kit, cast, "buffett/explain")[0] else "penguin/explain"
                sc["things"] = [{"id": fb, "x": 0.5, "y": 0.92, "h": 0.52, "anim": "pop", "idle": "breathe"}]
                dropped.append(f"câu {i}: cảnh trống -> gắn {fb}")
            for lb in sc.get("labels") or []:
                ok_at(lb)
            ok_at(sc, "labelAt")

        shots = []
        for j, sh in enumerate(ln.get("shots") or []):
            ok_at(sh)
            if j and not sh.get("at"):   # cú sau mất mốc: bỏ cú đó, không để 2 cú đè cùng lúc
                dropped.append(f"câu {i}: bỏ cú hình {j + 1} (không có mốc)")
                continue
            k = sh.get("kind", "scene")
            if k == "scene":
                fix_scene(sh)
            elif k == "split":
                fix_scene(sh.setdefault("top", {}))
                fix_scene(sh.setdefault("bottom", {}))
            elif k == "board":
                for it in sh.get("items") or []:
                    ok_at(it)
                    if it.get("icon") and not S.asset(kit, cast, str(it["icon"]))[0]:
                        dropped.append(f"câu {i}: icon {it['icon']}")
                        it.pop("icon")
            else:
                dropped.append(f"câu {i}: kiểu {k}")
                continue
            shots.append(sh)
        if not shots:
            shots = [{"kind": "scene", "set": _fallback_set(kit, "", ln["text"]), "things": [{"id": "penguin/explain", "x": 0.5, "y": 0.92, "h": 0.42}]}]
        ln["shots"] = shots
        cm = ln.get("cameo")
        if cm:
            if not S.asset(kit, cast, "penguin/" + str(cm.get("pose", "")))[0]:
                dropped.append(f"câu {i}: cameo {cm.get('pose')}")
                ln.pop("cameo")
            else:
                ok_at(cm)
    return story, dropped


def _beat_source(plan: dict, value: str) -> str:
    """Nguồn ghi sẵn trong thẻ hình khuôn cũ (beat "source") có cùng con số."""
    nums = re.findall(r"\d+(?:[.,]\d+)?", value)
    if not nums:
        return ""
    for sec in plan.get("sections") or []:
        for b in sec.get("beats") or []:
            src = str(b.get("source") or "").strip()
            blob = json.dumps({k: b.get(k) for k in ("value", "label", "text", "items", "left", "right")}, ensure_ascii=False)
            if src and "minh hoạ" not in src.lower() and nums[0] in re.findall(r"\d+(?:[.,]\d+)?", blob):
                return src
    return ""


def add_sources(plan: dict, story: dict) -> int:
    """Trọng 04/12: thẻ số to phải có dòng nguồn nhỏ. Bảng nào đạo diễn chưa ghi nguồn thì máy tìm theo con số
    (plan["sources"], rồi nguồn trong thẻ hình khuôn cũ, rồi báo gốc của tin nóng). Trả số bảng được gắn nguồn."""
    import story_auto as SA
    n = 0
    for ln in story["lines"]:
        for sh in ln["shots"]:
            if sh.get("kind") != "board" or sh.get("source"):
                continue
            for it in sh.get("items") or []:
                big = str(it.get("big") or "")
                if not re.search(r"\d", big):
                    continue
                src = SA.source_of(plan, big) or _beat_source(plan, big) or str(plan.get("source_label") or "").strip()
                if src:
                    sh["source"] = src[:60]
                    n += 1
                    break
    return n


# Trọng 04/12 (lần 4b): đạo diễn hay bỏ rơi con số (10%/năm, 2008 giảm 37%, $10K...) dù prompt đã dặn.
# Máy tự kiểm: số nào đọc lên mà không có trên hình của câu đó thì chèn 1 bảng số đúng lúc đọc tới.
_NUM = re.compile(r"(?<![\w.,])(\$?\d+(?:[.,]\d+)*(?:\s?[%KMBT]\b|%)?)(?![\w])")
_DOWN = ("giảm", "sập", "mất", "thua", "lỗ", "rơi", "phá sản")
_UP = ("tăng", "lãi", "thành", "lên", "hồi phục", "lập đỉnh")


def spoken_numbers(text: str) -> list[tuple[str, int]]:
    """Các con số người xem cần thấy trong 1 câu: [(số như hiện trên hình, vị trí trong câu)].
    Bỏ số đếm nhỏ 1 đến 9 đứng trơn ("3 điều", "1 công ty") và số dính chữ (VN30, S&P 500 vẫn tính 500)."""
    out = []
    for m in _NUM.finditer(text):
        tok = m.group(1).replace(" ", "")
        if not tok.startswith("$") and not tok.endswith("%") and not tok[-1] in "KMBT":
            plain = tok.replace(".", "").replace(",", "")
            if re.fullmatch(r"\d,\d{1,2}", tok) and re.match(r"\s*(tỷ|triệu|nghìn|ngàn)", text[m.end():]):
                pass   # "1,9 tỷ": số thập phân có đơn vị, vẫn cần hiện
            elif not plain.isdigit() or int(plain) < 10:
                continue
        prev = text[:m.start()].split()[-1:] or [""]
        if re.search(r"[A-Z&]", prev[0]) and not tok.startswith("$") and not tok.endswith("%"):   # tên chỉ số: S&P 500, Top 100
            continue
        out.append((S.money(tok), m.start()))
    return out


def _shot_blob(sh: dict) -> str:
    """Toàn bộ chữ người xem thấy trên 1 cú hình (nhãn, tiêu đề, ô bảng, nhãn 2 nửa)."""
    bits = [sh.get("title"), sh.get("label")]
    bits += [lb.get("text") for lb in sh.get("labels") or []]
    for it in sh.get("items") or []:
        bits += [it.get("big"), it.get("text")]
    for half in ("top", "bottom"):
        if isinstance(sh.get(half), dict):
            bits.append(_shot_blob(sh[half]))
    return " ".join(S.money(str(b)) for b in bits if b)


def _has_num(blob: str, tok: str) -> bool:
    """Trọng 05/12: "1,9" đọc là 1 phẩy 9 và "$1.9B" trên bảng là CÙNG số (trước máy coi là thiếu, chèn khung trơn chỉ có số)."""
    core = tok.lstrip("$")
    blob = blob.replace(" %", "%")
    for c in {core, core.replace(",", "."), core.replace(".", ",")}:
        if re.search(r"(?<![\d.,])" + re.escape(c) + r"(?![\d])", blob):
            return True
    return False


_STOP = {"có", "thể", "nhờ", "là", "và", "nhưng", "thì", "mà", "để", "của", "đúng", "với", "cho", "sẽ", "đã", "vừa", "bạn", "nếu"}
_SOFT = {"hơn", "khoảng", "gần", "tới", "đến", "trung", "bình"}


def _caption(text: str, pos: int, tok_len: int) -> str:
    """Chú thích ngắn cho ô số: chữ ngay sau số (cùng vế câu, dừng trước số khác hay chữ nối như "có", "nhờ"),
    không có thì chữ ngay trước (bỏ chữ đệm "khoảng", "hơn"). Năm thì để trống."""
    tok = text[pos:pos + tok_len]
    if re.fullmatch(r"(19|20)\d\d", tok):
        return ""
    rest = text[pos + tok_len:]
    after = []
    for w in rest[:re.search(r"[,.?!:;]|$", rest).start()].split():
        if re.search(r"\d", w) or w.lower() in _STOP or len(after) == 3:
            break
        after.append(w)
    if after:
        return " ".join(after).strip(" ,.")[:30]
    start = max(text.rfind(c, 0, pos) for c in ",.?!:;") + 1
    before = []
    for w in reversed(text[start:pos].split()):
        if re.search(r"\d", w) or w.lower() in _STOP or len(before) == 3:
            break
        before.insert(0, w)
    while before and before[-1].lower() in _SOFT:
        before.pop()
    return " ".join(before).strip(" ,.")[:30]


def no_empty_start(story: dict) -> int:
    """Trọng 05/12 (lần 5): cảnh mở ra mà mọi món đều chờ "at" thì khoảng 1 giây đầu chỉ có phông trống.
    Món đầu tiên (ưu tiên nhân vật) hiện ngay từ đầu cảnh. Trả số cảnh đã sửa."""
    n = 0

    def fix(sc: dict) -> int:
        things = sc.get("things") or []
        if not things or any(not th.get("at") for th in things):
            return 0
        first = next((th for th in things if "/" in str(th.get("id", ""))), things[0])   # nhân vật có dạng id/tư thế
        first.pop("at", None)
        return 1
    for ln in story.get("lines") or []:
        for sh in ln.get("shots") or []:
            if sh.get("kind", "scene") == "scene":
                n += fix(sh)
            elif sh.get("kind") == "split":
                n += sum(fix(sh[h]) for h in ("top", "bottom") if isinstance(sh.get(h), dict))
    return n


def numbers_have_icons(story: dict) -> int:
    """Trọng 05/12: "số trống trơn không có gì minh hoạ là tệ". Ô bảng có số mà đạo diễn quên hình thì máy gắn
    Smart Penguin chỉ vào số (hình tối thiểu). Trả số ô đã gắn."""
    n = 0
    for ln in story.get("lines") or []:
        for sh in ln.get("shots") or []:
            if sh.get("kind") != "board":
                continue
            for it in sh.get("items") or []:
                if it.get("big") and not it.get("icon"):
                    it["icon"] = "penguin/point"
                    n += 1
    return n


def ensure_numbers(story: dict, as_label: bool = False) -> list[str]:
    """Chèn bảng số cho các số bị thiếu trên hình. Trả danh sách số đã chèn (để ghi log).
    as_label (13/12, đoạn mở đầu NVIDIA câu 2 bị chấm 4 vì máy chèn khung bảng trắng chỉ có con số): số thiếu
    thành nhãn to trên chính cảnh đang có, không tạo khung bảng trắng riêng."""
    added = []
    for ln in story.get("lines") or []:
        shots = ln.get("shots") or []
        if not shots or any(sh.get("kind") == "subscribe" for sh in shots):
            continue
        text = ln.get("text", "")
        blob = " ".join(_shot_blob(sh) for sh in shots)
        miss = [(tok, p) for tok, p in spoken_numbers(text) if not _has_num(blob, tok)]
        if not miss:
            continue
        miss = miss[:3]
        low = text.lower()
        items = []
        for k, (tok, p) in enumerate(miss):
            word = text[p:].split()[0].rstrip(",.?!:;")
            near = low[max(0, p - 30):p + 40]
            color = "#E2504C" if any(w in near for w in _DOWN) else "#2E9D5B" if any(w in near for w in _UP) else "#FFC93C"
            it = {"big": tok, "text": _caption(text, p, len(word)), "color": color}
            if k:   # ô thứ 2, 3 bật đúng lúc đọc tới số của nó
                it["at"] = word.strip(",.?!:;")
            items.append(it)
        scene = next((sh for sh in shots if sh.get("kind", "scene") == "scene" and sh.get("things")), None) if as_label else None
        if scene is not None:
            # 13/12 lượt 3: mỗi số một nhãn chồng lên nhãn có sẵn thành chữ lộn xộn ("33 10 phút SỬ", bị chấm 5).
            # Gộp các số thiếu thành MỘT nhãn ngắn (số + chữ đơn vị liền sau), đặt dưới nhãn đã có, không đè.
            labs = scene.setdefault("labels", [])
            parts = []
            for tok, p in miss:
                ws = text[p:].split()
                unit = ws[1].strip(",.?!:;") if len(ws) > 1 and not any(ch.isdigit() for ch in ws[1]) else ""
                parts.append(f"{tok} {unit}".strip())
            ys = [float(lb.get("y", 0.12)) for lb in labs if isinstance(lb, dict)]
            y = 0.14 if not ys else min(0.86, max(ys) + 0.13)
            labs.append({"text": " · ".join(parts)[:30].upper(), "x": 0.5, "y": round(y, 2), "color": items[0]["color"], "_num": True})
            added += [tok for tok, _ in miss]
            continue
        host = next((sh for sh in shots if sh.get("kind") == "board" and len(sh.get("items") or []) + len(items) <= 3), None)
        if host:   # Trọng 05/12 ("hiển thị nhạt quá"): thêm ô vào bảng đã có, không tạo khung chỉ có 1 con số trên nền trắng
            for it in items:
                it.setdefault("at", text[[p for t, p in miss if t == it["big"]][0]:].split()[0].strip(",.?!:;"))
            host["items"] = (host.get("items") or []) + items
            host["layout"] = "row" if len(host["items"]) > 1 else host.get("layout", "single")
            added += [tok for tok, _ in miss]
            continue
        for it in items:   # khung mới: ô nào cũng có hình (Smart Penguin chỉ vào số), không để số trơn giữa nền trắng
            it.setdefault("icon", "penguin/point")
        board = {"kind": "board", "layout": "single" if len(items) == 1 else "row", "items": items, "value": "high",
                 "at": text[miss[0][1]:].split()[0].strip(",.?!:;"), "_num": True}

        def pos_of(sh, j):   # vị trí chữ bắt đầu cú hình trong câu (cú đầu tính từ 0)
            k = low.find(str(sh.get("at") or "").lower()) if j and sh.get("at") else 0
            return max(k, 0)
        idx = max(1, sum(1 for j, sh in enumerate(shots) if pos_of(sh, j) <= miss[0][1]))
        ln["shots"] = shots[:idx] + [board] + shots[idx:]
        added += [tok for tok, _ in miss]
    return added


def mark_intro(story: dict) -> int:
    """13/12: intro thương hiệu (avatar phù thuỷ) phủ kín màn hình từ chữ "Chào mừng mọi người" tới hết câu.
    Đánh dấu _intro các cú hình nằm dưới intro để bot chấm và bot khán giả bỏ qua. Câu có chữ trước lời chào
    (vd "Tên ông là Jensen Huang. Chào mừng...") mà đạo diễn chỉ đặt 1 cú cho cả câu thì tách thêm 1 cú bắt đầu
    ở "Chào mừng" (bản sao cú cuối, bị intro phủ), để cú trước chỉ phải minh hoạ phần chữ trước lời chào.
    NVIDIA lượt 3: câu 6 bị chấm 4 vì cảnh mascot vẫy tay cho cả câu. Trả số cú đã đánh dấu."""
    import copy
    n = 0
    for ln in story.get("lines") or []:
        low = str(ln.get("text") or "").lower()
        g = low.find("chào mừng mọi người")
        if g < 0:
            continue
        shots = ln.get("shots") or []
        if not shots:
            break
        for j, sh in enumerate(shots):
            at = str(sh.get("at") or "").lower()
            pos = 0 if j == 0 else (low.find(at) if at else -1)
            if pos >= g and not sh.get("_intro"):
                sh["_intro"] = True
                n += 1
        if g > 0 and not any(sh.get("_intro") for sh in shots):
            last = copy.deepcopy(next((sh for sh in reversed(shots) if sh.get("kind") != "subscribe"), shots[-1]))
            last.update({"at": "Chào mừng", "_intro": True})
            last.pop("_fixed", None)
            for k in ("things", "labels"):   # mốc chữ bên trong cú gốc nằm trước lời chào, bỏ để không bật ngược thời gian
                for x in last.get(k) or []:
                    if isinstance(x, dict):
                        x.pop("at", None)
            shots.append(last)
            n += 1
        break
    return n


def lessons_note() -> str:
    """Trọng 13/12: sổ bài học (qc/bai_hoc_hinh.json), lỗi bot chấm và khán giả hay trừ ở các video trước. Lỗi thì bỏ qua."""
    try:
        import bai_hoc as BH
        return BH.note()
    except Exception:
        return ""


def direct(plan: dict, text: str | None = None, ask=None, n: int = 0, wide: bool = False, hints: str | None = None,
           title: str | None = None, cta: bool | None = None, extra: str = "", lines: list[str] | None = None,
           open_block: bool = False) -> dict:
    """Kế hoạch đã duyệt (khuôn cũ) -> kịch bản hình kiểu Lóng cho story.py. Lời đọc giữ nguyên từng chữ.
    Mặc định: short thứ n của kế hoạch, khung dọc, kết bằng cảnh like + đăng ký kênh.
    Video dài (story_long.py): truyền text từng phần, wide=True, cta=False, extra = dặn riêng cho phần đó."""
    ask = ask or ask_director
    redo = lines is not None   # bot chấm khung gọi làm lại vài câu: không ghi nhật ký cảnh (đã ghi cả video lúc đầu)
    if cta is None:
        cta = text is None
    # Trọng 04/12: câu kết không đọc short_cta trơn nữa, mà là cảnh kêu gọi like + đăng ký có giá trị (story_auto.cta_line)
    import story_auto as SA   # Trọng 04/12: không đọc "không phải lời khuyên đầu tư", màn đăng ký cuối đã hiện
    vis = plan.get("short_visuals") or []
    if text is None and lines is None and n < len(vis) and vis[n]:   # Trọng 05/12: short dùng lại hình đã duyệt trong video dài
        extra = (extra + "\n" if extra else "") + ("HÌNH ĐÃ DUYỆT TRONG VIDEO DÀI (Trọng ưng, short PHẢI dựng lại đúng các cảnh này, "
                                                   "chuyển sang khung dọc, mỗi câu 2 cú hình như ghi):\n" + str(vis[n]))
    if text is None and lines is None and plan.get("locked"):
        # Trọng 05/12: kịch bản Trọng duyệt trong chat đọc ĐÚNG như bản duyệt: câu mở (hook) + lời đọc + câu kết của Trọng,
        # không thay câu kết bằng cảnh like/đăng ký chung.
        text = locked_text(plan, n)
        cta = False
    lines = [t for t in (SA.strip_not_advice(x) for x in (lines or split_lines(
        text if text is not None else short_text(plan, cta=False, n=n), STORY_LINE_WORDS))) if t]
    shr = plan.get("short_hooks") or {}
    i_sec = (plan.get("shorts") or [0])[n] if plan.get("shorts") else 0
    ctx_text = " ".join([str(title or ""), str(plan.get("title") or ""), *lines])
    prompt = DIRECTOR_PROMPT.format(kit=kit_catalog(ctx_text), hints=hints if hints is not None else hints_of(plan),
                                    frame_name="video dài ngang 16:9" if wide else "short dọc 9:16",
                                    frame_rules=FRAME_WIDE if wide else FRAME_PORTRAIT,
                                    title=title or plan.get("short_title") or shr.get(str(i_sec)) or shr.get(i_sec) or plan.get("title", ""),
                                    new_rule=new_rule(),
                                    lines="\n".join(f"{k}. {t}" for k, t in enumerate(lines, 1))) + logo_note(lines) + people_note(lines) \
        + lessons_note() + (f"\n\nDẶN RIÊNG:\n{extra}" if extra else "")
    err_note = ""
    for attempt in range(5):
        res = ask(prompt + err_note)
        got = res.get("lines") or []
        if len(got) != len(lines):
            if attempt < 4 or not got:
                err_note = f"\n\nLẦN TRƯỚC SAI: trả {len(got)} câu, phải đúng {len(lines)} câu."
                continue
            # Nếu thử 5 lần vẫn lệch 1-2 câu, cân bằng lại để không làm gãy cả lượt dựng
            got = (got + [got[-1]] * len(lines))[:len(lines)]
        want = [x for x in res.get("new") or [] if isinstance(x, dict)]
        if want:
            draw_wanted(want, wide=wide)
        story = {"kind": "story", "title": plan.get("title", ""),
                 "lines": [{"text": t, "shots": g.get("shots") or [], **({"cameo": g["cameo"]} if g.get("cameo") else {})}
                           for t, g in zip(lines, got)]}
        err, miss = S.check(story, S.load_kit(), D.load_cast())
        for idx_ln, ln_obj in enumerate(story["lines"], 1):
            for sh_obj in ln_obj.get("shots") or []:
                if sh_obj.get("kind", "scene") == "scene" and not sh_obj.get("things"):
                    err.append(f"câu {idx_ln}: scene trống trơn (things rỗng), bắt buộc phải có nhân vật hoặc đạo cụ hợp lệ")
                elif sh_obj.get("kind") == "split":
                    for half_k in ("top", "bottom"):
                        if not (sh_obj.get(half_k) or {}).get("things"):
                            err.append(f"câu {idx_ln}: nửa {half_k} của split trống trơn (things rỗng)")
        if (err or miss) and attempt < 4:
            err_note = "\n\nLẦN TRƯỚC SAI, sửa lại:\n" + "\n".join(f"- {e}" for e in err[:12]) + \
                       "".join(f"\n- món không có trong bộ: {m}" for m in miss[:12])
            continue
        story, dropped = _clean(story)
        put = ensure_people(story) + ensure_groups(story, ctx_text) + ensure_logos(story)
        if put:
            print(f"   + máy gắn nhân vật/logo còn thiếu: {put} chỗ", flush=True)
        nums = ensure_numbers(story, as_label=open_block)
        bare = numbers_have_icons(story)
        if bare:
            print(f"   + máy gắn hình cho {bare} ô số đang trống trơn", flush=True)
        no_empty_start(story)
        show_people(story)
        # 14/12: logo/nhãn không bị máy quay cắt. Nhãn tên người thật (label_people) cần nhìn cả video (đoạn mở đầu, lần đầu
        # xuất hiện) nên gắn ở story_long/story_review trên toàn bộ khung, không gắn ở đây (direct chỉ thấy 1 phần hoặc vài câu)
        keep_in_frame(story, wide)
        if nums:
            print(f"   + máy chèn bảng số còn thiếu trên hình: {', '.join(nums)}", flush=True)
        if cta:
            import story_auto as SA
            cta = SA.cta_line(plan)
            story["lines"].append(cta)
        add_sources(plan, story)
        story["wish"] = res.get("wish") or []
        story["dropped"] = dropped
        if not redo:   # mã video: plan["tag"] (tin nóng, video dài), mục: long nếu khung ngang, không thì short n
            _record(story, title or plan.get("title", ""), lines, tag=str(plan.get("tag") or ""),
                    item="long" if wide else f"short{n + 1}")
        return story
    raise RuntimeError("đạo diễn hình trả sai số câu 2 lần")


MISSING_LOGOS: list[str] = []   # dự án được nhắc mà kho chưa có logo: báo Trọng gửi file PNG
_DRAWN: list[str] = []   # món đã vẽ thêm trong lượt chạy này (cả video dài nhiều khối dùng chung hạn mức)


def _record(story: dict, title: str, lines: list[str], tag: str = "", item: str = "") -> None:
    """Trọng 05/12: ghi phông, đạo cụ video này dùng (assets/kit/usage.json) dưới dạng NHÁP. Chỉ khi đặt lịch đăng
    (social_schedule.post -> draw_kit.mark_public) mới thành video công khai và được tính để tránh lặp."""
    import draw_kit as DK
    import os
    if os.getenv("PYTEST_CURRENT_TEST"):   # test gọi đạo diễn giả: không ghi vào nhật ký thật
        return
    sets, props = DK.story_parts(story)
    if not sets:
        return
    import hashlib
    key = hashlib.md5((tag + "|" + item + "|" + title + "|" + (lines[0] if lines else "")).encode()).hexdigest()[:12]
    try:
        DK.record_usage(key, title, sets, props, tag=tag, item=item)
    except Exception as ex:   # ghi nhật ký hỏng không được làm hỏng video
        print("   ! ghi nhật ký cảnh lỗi:", str(ex)[:120], flush=True)


def new_rule() -> str:
    import draw_kit as DK
    left = DK.MAX_NEW - len(_DRAWN)
    if left > 0 and DK.can_draw():
        n_sets = DK.MAX_NEW_SETS - sum(1 for x in _DRAWN if x in S.load_kit()["sets"])
        return ("Người hoặc vật lời đọc nói tới mà bộ CHƯA có món đúng nghĩa (vd vợ cụ Buffett, quỹ Vanguard, cô giáo, ngôi nhà mơ ước): "
                f"KHAI BÁO món mới trong \"new\" (id tiếng Anh viết thường nối bằng _, kind person cho người, "
                "en là mô tả tiếng Anh để vẽ) và DÙNG LUÔN id đó trong hình. Máy vẽ ngay theo đúng nét của bộ. "
                "Người thật vẽ thành penguin kiểu Pudgy thân thiện. Chỉ khai báo khi bộ thật sự không có món nào đúng nghĩa."
                + (f"\n  VẼ THÊM PHÔNG (Trọng 05/12): video này NÊN khai báo 1 đến {n_sets} phông MỚI hợp nội dung (kind set, "
                   "en là mô tả tiếng Anh 1 nơi chốn cụ thể, trống người, sàn trống ở giữa, KHÔNG chữ, KHÔNG logo) và dùng luôn cho 1 đến 2 cú hình, "
                   "để mỗi video có cảnh mới. Chỉ nơi chốn hợp chủ đề kênh (crypto, tiền, chứng khoán, vĩ mô, đầu tư), không trùng phông đã có."
                   if n_sets > 0 else ""))
    return ("Bộ thiếu món đúng nghĩa thì kể bằng board (chữ, số, logo) thay vì dùng món lạc nghĩa, "
            "và ghi món mong muốn vào \"wish\" để lần sau vẽ thêm vào bộ.")


# Trọng 05/12: "đoạn Warren Buffett với vợ là quan trọng nhưng lại bỏ qua luôn". Người được nhắc mà bộ đã có hình thì nhắc
# đạo diễn bắt buộc đặt đúng nhân vật đó (cả 2 người khi câu nói tới cả 2).
PEOPLE = [("buffett_wife", ("buffett", "vợ")), ("buffett", ("buffett",))]
# 13/12: người máy tự đặt vào cảnh khi câu nhắc tên mà hình không có (ensure_people); xoay vòng các dáng để không lặp quá 3 lần
SHOW_PEOPLE = [("pudgy_v_jensen", ("jensen",))]
# 13/12: các dáng khác của cùng 1 người (có 1 dáng trên hình là đủ, không gắn thêm)
PEOPLE_ALIAS = {"pudgy_v_jensen": ("pudgy_v_jensen", "pudgy_v_nv_ceo", "jensen_", "pudgy_v_buffett_jensen")}
PEOPLE_NAME = {"pudgy_v_jensen": "Jensen Huang"}


def _ids_in(sh: dict) -> list[str]:
    out = [str(t.get("id", "")) for t in sh.get("things") or [] if isinstance(t, dict)]
    for h in ("top", "bottom"):
        if isinstance(sh.get(h), dict):
            out += _ids_in(sh[h])
    return out


def ensure_people(story: dict) -> int:
    """13/12 (NVIDIA mở đầu câu 6 bị chấm 4: câu "Tên ông là Jensen Huang" mà hình là mascot vẫy tay):
    câu nhắc người có trong PEOPLE mà không cú hình nào có người đó thì máy đặt người đó vào cảnh đầu tiên,
    thay mascot penguin nếu có, kèm nhãn tên. Trả số câu đã sửa."""
    kit = S.load_kit()
    used: dict[str, int] = {}
    for ln in story.get("lines") or []:
        for sh in ln.get("shots") or []:
            for i in _ids_in(sh):
                used[i] = used.get(i, 0) + 1
    n = 0
    for ln in story.get("lines") or []:
        low = ln.get("text", "").lower()
        for fam, words in SHOW_PEOPLE:
            if not all(w in low for w in words):
                continue
            al = (fam,) + PEOPLE_ALIAS.get(fam, ())
            shots = ln.get("shots") or []
            if any(i.split("/")[0].startswith(al) for sh in shots for i in _ids_in(sh)):
                continue
            poses = sorted(k for k in kit["props"] if k.startswith(fam) and (S.KIT / "props" / f"{k}.png").exists()
                           and not any(w in k for w in ("sad", "anxious", "box")))
            sc = next((sh for sh in shots if sh.get("kind", "scene") == "scene"), None)
            if not poses or sc is None:
                continue
            pid = min(poses, key=lambda k: (used.get(k, 0), k))
            used[pid] = used.get(pid, 0) + 1
            things = sc.setdefault("things", [])
            mas = next((t for t in things if str(t.get("id", "")).startswith("penguin/")), None)
            if mas is not None:
                mas["id"] = pid
                mas.pop("at", None)
                x = float(mas.get("x", 0.5))
            else:
                x = 0.3
                things.insert(0, {"id": pid, "x": x, "y": 0.92, "h": 0.55, "anim": "pop", "idle": "breathe"})
            name = PEOPLE_NAME.get(fam)
            if name and not any(name.lower() in str(lb.get("text", "")).lower() for lb in sc.get("labels") or []):
                sc.setdefault("labels", []).append({"text": name, "x": x, "y": 0.3, "color": "#FFC93C"})
            n += 1
    return n


# 13/12 (NVIDIA lượt 4, mở đầu câu 5 bị chấm 6: "Một trong 3 người..." mà hình chỉ có Jensen):
# câu nhắc cả nhóm người thì hình phải có đủ nhóm. (chủ đề, cụm chữ nhắc nhóm, các món đã đủ nhóm, món thêm vào, nhãn)
SHOW_GROUPS = [
    ("nvidia", ("3 người", "ba người", "3 kỹ sư", "ba kỹ sư", "3 nhà sáng lập", "ba nhà sáng lập", "3 người sáng lập"),
     ("pudgy_v_three_founders", "pudgy_v_founders_3", "nvidia_founders_labeled_trio", "founders_diner_meeting",
      "founders_graphics_prototype", "founders_chris_curtis", "chris_malachowsky", "curtis_priem"),
     ("founders_chris_curtis",), "Chris Malachowsky và Curtis Priem"),
]


def ensure_groups(story: dict, ctx: str = "") -> int:
    """Câu nhắc nhóm người (vd "3 kỹ sư", "một trong 3 người") mà hình không có món nào thể hiện nhóm đó thì máy thêm
    các thành viên còn lại vào cảnh đầu tiên, phía phải, kèm nhãn tên. Chỉ áp khi video đúng chủ đề (ctx hoặc lời có tên chủ đề)."""
    kit = S.load_kit()
    whole = (ctx + " " + " ".join(ln.get("text", "") for ln in story.get("lines") or [])).lower()
    n = 0
    for topic, words, have, add, name in SHOW_GROUPS:
        if topic not in whole:
            continue
        for ln in story.get("lines") or []:
            low = ln.get("text", "").lower()
            if not any(w in low for w in words):
                continue
            shots = ln.get("shots") or []
            if any(i in have for sh in shots for i in _ids_in(sh)):
                continue
            sc = next((sh for sh in shots if sh.get("kind", "scene") == "scene" and not sh.get("_intro")), None)
            ids = [a for a in add if a in kit["props"] and (S.KIT / "props" / f"{a}.png").exists()]
            if sc is None or not ids:
                continue
            things = sc.setdefault("things", [])
            for k, a in enumerate(ids):
                things.append({"id": a, "x": round(0.76 - 0.14 * k, 2), "y": 0.94, "h": 0.5, "anim": "pop", "idle": "breathe"})
            labs = sc.setdefault("labels", [])
            ys = [float(lb.get("y", 0.12)) for lb in labs if isinstance(lb, dict)]
            labs.append({"text": name, "x": 0.76, "y": round(min(0.86, max(ys) + 0.13) if ys else 0.3, 2), "color": "#FFC93C"})
            n += 1
    return n


def ensure_logos(story: dict) -> int:
    """13/12 (NVIDIA: "Câu nhắc NVDA mà hình không có logo thật" bị trần 5 điểm ở nhiều câu, cả câu mở đầu):
    câu nhắc công ty/coin có logo trong kho mà không cú hình nào có logo đó thì máy gắn logo nhỏ ở góc cảnh đầu tiên
    (hoặc làm icon cho ô bảng đầu tiên chưa có icon). Trả số logo đã gắn."""
    import project_logos as PL
    n = 0
    for ln in story.get("lines") or []:
        shots = ln.get("shots") or []
        if not shots or any(sh.get("kind") == "subscribe" for sh in shots):
            continue
        free = [sh for sh in shots if not sh.get("_fixed")]   # 13/12 lượt 4: bỏ qua thẻ chương chứ không bỏ cả câu
        blob = json.dumps(shots, ensure_ascii=False)
        for k, (t, _name, said) in enumerate(PL.mentions(ln.get("text", ""))):
            if t in PL.NO_LOGO or t in MISSING_LOGOS or f"logo/{t}" in blob or not (PL.LOGOS / f"{t}.png").exists():
                continue
            sc = next((sh for sh in free if sh.get("kind", "scene") == "scene"), None)
            if sc is None:   # 13/12 lượt 4: câu chỉ có cảnh chia đôi thì gắn vào nửa trên
                sp = next((sh for sh in free if sh.get("kind") == "split" and isinstance(sh.get("top"), dict)), None)
                if sp is not None:
                    sp["top"].setdefault("things", []).append({"id": f"logo/{t}", "x": 0.88, "y": 0.25, "h": 0.2, "anim": "pop"})
                    n += 1
                    blob = json.dumps(shots, ensure_ascii=False)
                    continue
            if sc is not None:
                th = {"id": f"logo/{t}", "x": 0.88 - 0.14 * k, "y": 0.2, "h": 0.14, "anim": "pop"}
                if said and said.lower() in ln.get("text", "").lower() and shots.index(sc) == 0:
                    th["at"] = said
                sc.setdefault("things", []).append(th)
                n += 1
                continue
            done = False
            for sh in free:
                it = next((x for x in sh.get("items") or [] if not x.get("icon")), None)
                if it is not None:
                    it["icon"] = f"logo/{t}"
                    n += 1
                    done = True
                    break
            if not done:   # 13/12 lượt 4: bảng mà ô nào cũng có icon rồi thì thêm 1 ô logo (bảng tối đa 3 ô)
                bd = next((sh for sh in free if sh.get("kind") == "board" and len(sh.get("items") or []) < 3), None)
                if bd is not None:
                    bd.setdefault("items", []).append({"icon": f"logo/{t}", "text": _name})
                    bd["layout"] = "row"
                    n += 1
            blob = json.dumps(shots, ensure_ascii=False)
    return n


def _open_idx(story: dict) -> set[int]:
    """Đoạn mở đầu: video dài là các câu trước thẻ chương đầu tiên, short là 3 câu đầu (giống story_review.open_lines)."""
    lines = story.get("lines") or []
    for li, ln in enumerate(lines):
        if any(sh.get("_fixed") and sh.get("kind") == "board" for sh in ln.get("shots") or []):
            return set(range(li))
    return set(range(min(3, len(lines))))


def _scenes(sh: dict) -> list[dict]:
    if sh.get("kind", "scene") == "scene":
        return [sh]
    if sh.get("kind") == "split":
        return [sh[h] for h in ("top", "bottom") if isinstance(sh.get(h), dict)]
    return []


def label_people(story: dict) -> int:
    """14/12 (NVIDIA lượt 8, câu mở màn bị chấm 5 hai lần liền vì "thiếu nhãn tên Jensen Huang"): người thật (PEOPLE_NAME)
    ở đoạn mở đầu và lần đầu xuất hiện trong video luôn có nhãn tên ngay trên đầu, kể cả khi đứng một mình,
    để người xem lần đầu biết đó là ai. Các lần sau giữ luật cũ (chỉ gắn khi có từ 2 nhân vật). Trả số nhãn đã gắn."""
    opn = _open_idx(story)
    seen: set[str] = set()
    n = 0
    for li, ln in enumerate(story.get("lines") or []):
        for sh in ln.get("shots") or []:
            if sh.get("_intro"):
                continue
            for sc in _scenes(sh):
                for th in sc.get("things") or []:
                    tid = str(th.get("id", ""))
                    fam = next((f for f, al in PEOPLE_ALIAS.items() if tid.startswith(al) and f in PEOPLE_NAME
                                and "buffett" not in tid), None)
                    if fam is None:
                        continue
                    first = fam not in seen
                    seen.add(fam)
                    if li not in opn and not first:
                        continue
                    name = PEOPLE_NAME[fam]
                    labs = sc.setdefault("labels", [])
                    if any(name.split()[0].lower() in str(lb.get("text", "")).lower() for lb in labs if isinstance(lb, dict)):
                        continue
                    x = float(th.get("x", 0.5))
                    head = float(th.get("y", 0.92)) - float(th.get("h", 0.5))   # mép trên ảnh nhân vật
                    lb = {"text": name, "x": x, "y": round(max(0.1, head + 0.02), 3), "size": 44, "color": "#FFC93C"}
                    if th.get("at"):
                        lb["at"] = th["at"]
                    labs.append(lb)
                    n += 1
    return n


# 14/12 (NVIDIA lượt 8: "logo NVDA ở góc trên bên phải bị cắt mất một phần"): máy quay phóng tới ~1,17 lần quanh điểm nhìn
# (mặc định 0,5 ngang, 0,6 dọc) nên món đặt sát mép trên/phải bị cắt. Giữ logo và nhãn chữ trong vùng an toàn sau khi phóng.
ZOOM_MAX = 1.18
SAFE_EDGE = 0.04


def _logo_aspect(tid: str) -> float:
    try:
        import project_logos as PL
        from PIL import Image
        f = PL.logo_file(tid.split("/", 1)[1].upper())
        if f and Path(f).exists():
            w, h = Image.open(f).size
            return w / max(1, h)
    except Exception:
        pass
    return 1.0


def keep_in_frame(story: dict, wide: bool = True) -> int:
    """Kéo logo (logo/<MÃ>) vào trong khung an toàn có tính cả lúc máy quay phóng to, và nhãn chữ không lòi ra mép.
    Trả số món đã dời."""
    ar = (1920 / 1080) if wide else (1080 / 1920)   # rộng / cao của khung
    n = 0
    for ln in story.get("lines") or []:
        for sh in ln.get("shots") or []:
            for sc in _scenes(sh):
                fx, fy = (sc.get("focus") or [0.5, 0.6])[:2]
                lo_x, hi_x = fx - (fx - SAFE_EDGE) / ZOOM_MAX, fx + (1 - SAFE_EDGE - fx) / ZOOM_MAX
                lo_y, hi_y = fy - (fy - SAFE_EDGE) / ZOOM_MAX, fy + (1 - SAFE_EDGE - fy) / ZOOM_MAX
                for th in sc.get("things") or []:
                    tid = str(th.get("id", ""))
                    if not tid.startswith("logo/"):
                        continue
                    h = min(float(th.get("h", 0.14)), 0.3)
                    w = h * _logo_aspect(tid) / ar
                    x, y = float(th.get("x", 0.5)), float(th.get("y", 0.2))
                    nx = min(max(x, lo_x + w / 2), hi_x - w / 2)
                    ny = min(max(y, lo_y + h), hi_y)
                    if abs(nx - x) > 1e-3 or abs(ny - y) > 1e-3:
                        th["x"], th["y"] = round(nx, 3), round(ny, 3)
                        n += 1
                for lb in sc.get("labels") or []:
                    if not isinstance(lb, dict):
                        continue
                    size = float(lb.get("size") or 58)
                    lw = (len(str(lb.get("text", ""))) * size * 0.56 + 70) / (1920 if wide else 1080)
                    x, y = float(lb.get("x", 0.5)), float(lb.get("y", 0.2))
                    nx = min(max(x, SAFE_EDGE + lw / 2), 1 - SAFE_EDGE - lw / 2) if lw < 0.9 else 0.5
                    ny = min(max(y, 0.08), 0.92)
                    if abs(nx - x) > 1e-3 or abs(ny - y) > 1e-3:
                        lb["x"], lb["y"] = round(nx, 3), round(ny, 3)
                        n += 1
    return n


def polish(story: dict, wide: bool = True) -> int:
    """Các luật máy sửa thẳng trên khung (không cần đạo diễn lại): nhãn tên người thật, logo và nhãn trong vùng an toàn."""
    return label_people(story) + keep_in_frame(story, wide)


def show_people(story: dict) -> int:
    """Trọng 05/12: vợ cụ Buffett có trong kịch bản nhưng bật ở chữ cuối câu ("cho vợ") và cảnh phóng to nên không thấy.
    Người được nhắc (PEOPLE) hiện ngay từ đầu cảnh, cảnh có họ không phóng to. Trả số cảnh đã sửa."""
    n = 0
    for ln in story.get("lines") or []:
        low = ln.get("text", "").lower()
        ids = {pid for pid, words in PEOPLE if all(w in low for w in words)}
        if not ids:
            continue
        for sh in ln.get("shots") or []:
            hit = [th for th in sh.get("things") or [] if str(th.get("id", "")).split("/")[0] in ids]
            if hit:
                for th in hit:
                    th.pop("at", None)
                sh["zoom"] = "none"
                n += 1
    return n


def people_note(lines: list[str]) -> str:
    kit = S.load_kit()
    hits = []
    for k, t in enumerate(lines, 1):
        low = t.lower()
        ids = [pid for pid, words in PEOPLE if all(w in low for w in words) and (S.KIT / "props" / f"{pid}.png").exists()]
        if ids:
            names = ", ".join(f"{pid} ({kit['props'].get(pid, {}).get('vi', '')[:40]})" for pid in ids)
            hits.append(f"câu {k}: BẮT BUỘC có {names} trên hình, đứng cạnh nhau nếu có từ 2 người")
    return ("\n\nNGƯỜI ĐƯỢC NHẮC (thiếu là hỏng câu):\n" + "\n".join(hits)) if hits else ""


def logo_note(lines: list[str]) -> str:
    """Dự án được nhắc trong từng câu: nhắc đạo diễn đặt logo thật đúng câu đó."""
    import project_logos as PL
    hits = []
    for k, t in enumerate(lines, 1):
        for tk, name, said in PL.mentions(t):
            if tk in PL.NO_LOGO:
                hits.append(f"câu {k}: \"{said}\" -> {tk} KHÔNG có logo: ghi tên {name} bằng chữ to rõ trên bảng (big hoặc title)")
            elif PL.logo_file(tk):
                hits.append(f"câu {k}: \"{said}\" -> logo/{tk} ({name})")
            else:
                if tk not in MISSING_LOGOS:
                    MISSING_LOGOS.append(tk)
                hits.append(f"câu {k}: \"{said}\" -> CHƯA CÓ logo {tk}, ghi tên bằng chữ trên bảng")
    return ("\n\nDỰ ÁN ĐƯỢC NHẮC (hình của câu đó phải có logo thật, làm icon bảng hoặc món trong cảnh):\n" + "\n".join(hits[:20])) if hits else ""


FLOW_WANT = "can-ve-flow.json"


def flow_wanted(want: list[dict]) -> list[dict]:
    """Trọng 13/12 ("thiếu cái nào thì vẽ tiếp với google flow nhé, codex tôi thấy vẽ hơi kém"): món thiếu KHÔNG vẽ bằng Codex,
    ghi vào out/can-ve-flow.json để Claude vẽ bằng Google Flow (trên Chrome của Trọng) rồi thêm vào kho cho lượt sau.
    Trả danh sách đã gộp (không trùng id)."""
    out_dir = Path("out") if Path("out").is_dir() else Path(".")
    f = out_dir / FLOW_WANT
    try:
        have = json.loads(f.read_text(encoding="utf-8")) if f.exists() else []
    except Exception:
        have = []
    kit = S.load_kit()
    ids = {str(x.get("id")) for x in have}
    for w in want:
        wid = re.sub(r"[^a-z0-9_]", "", re.sub(r"[\s-]+", "_", str(w.get("id", "")).strip().lower()))[:40]
        if not wid or wid in ids or wid in (kit.get("props") or {}) or wid in (kit.get("sets") or {}):
            continue
        ids.add(wid)
        have.append({"id": wid, "kind": w.get("kind", "prop"), "vi": w.get("vi", ""), "en": w.get("en", "")})
    try:
        f.write_text(json.dumps(have, ensure_ascii=False, indent=1), encoding="utf-8")
    except Exception:
        pass
    return have


def draw_wanted(want: list[dict], wide: bool = False) -> list[str]:
    if os.getenv("STORY_DRAW_ENGINE", "flow") != "codex":   # Trọng 13/12: vẽ bằng Google Flow, không Codex
        if want:
            flow_wanted(want)
        return []
    import draw_kit as DK
    left = DK.MAX_NEW - len(_DRAWN)
    if left <= 0 or not DK.can_draw():
        return []
    kit = S.load_kit()
    todo = [w for w in want if DK._new_id(w.get("id", "")) not in kit["props"] and DK._new_id(w.get("id", "")) not in kit["sets"]][:left]
    done = DK.draw_new(todo, wide=wide) if todo else []
    _DRAWN.extend(done)
    return done


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(__doc__)
        return 2
    plan = json.loads(Path(argv[0]).read_text(encoding="utf-8"))
    st = direct(plan)
    Path(argv[1]).write_text(json.dumps(st, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(st['lines'])} câu, {sum(len(l['shots']) for l in st['lines'])} cú hình, gỡ {len(st['dropped'])} chỗ sai, "
          f"mong muốn thêm {len(st['wish'])} món -> {argv[1]}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
