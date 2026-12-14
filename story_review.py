"""Trọng 04/12: "bộ đồ nghề vẫn lỗi nhiều chỗ, nội dung và hình ảnh chẳng liên quan gì với nhau (nói vợ Warren thì phải có ảnh vợ ông),
thiếu logo như S&P 500. Cần bot kiểm duyệt chấm điểm từng khung ảnh dựng lên, bảo đảm liên quan kịch bản TRƯỚC khi dựng."

Cách làm (chạy sau đạo diễn hình, trước khi đọc giọng và dựng thật):
  1. Xuất ảnh tĩnh mỗi cú hình (lúc mọi món đã bật ra), ghép 6 khung 1 tờ, đánh số to.
  2. Claude xem từng tờ kèm đúng câu đang đọc, chấm 1 đến 10 từng khung: hình đúng nghĩa câu, có người/vật/logo được nhắc,
     chữ trên hình đúng, bố cục gọn. Khung dưới PASS điểm phải có lý do + cách sửa.
  3. Câu có khung dưới PASS: đạo diễn làm lại đúng câu đó theo góp ý (được khai báo món mới để máy vẽ ngay), chấm lại,
     tối đa ROUNDS vòng. Bản làm lại điểm thấp hơn thì giữ bản cũ.
Lỗi ở bước này (không có Claude, Remotion lỗi...) thì giữ nguyên kịch bản hình và dựng tiếp, không làm hỏng video.

    STORY_ASK=gpt python story_review.py <kế hoạch.json> <kịch bản hình.json> <thư mục làm việc> [wide]   # thử trên Mac
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import dialogue as D
import story as S

PASS = 8
ROUNDS = int(os.getenv("STORY_ROUNDS", "5"))   # 10/12: STORY_ROUNDS=0 = chỉ chấm, không sửa khung (chấm lại khung đã dựng)
GATE_LOW = 0.1   # 10/12: hơn 10% câu dưới PASS sau khi sửa = khung CHƯA ĐẠT (Trọng 10/12 chiều: NVIDIA nháp "quá tệ", siết từ 20% xuống 10%)
PASS_OPEN = 9    # Trọng 10/12: "đoạn mở đầu thiếu hấp dẫn". Câu thuộc đoạn mở đầu (cú móc + lời hứa + lời chào) phải từ 9 điểm
OPEN_SHORT = 3   # short không có thẻ chương: 3 câu đầu là đoạn mở đầu
AUD_MIN = 8      # bot khán giả: hook 3 giây và giữ chân 15 giây dưới 8 thì khung CHƯA ĐẠT
PER_SHEET = 6
REDO_MAX = int(os.getenv("STORY_REDO_MAX", "30"))          # 11/12: mỗi vòng làm lại tối đa 30 câu (NVIDIA 148 câu x 5 vòng quá giờ 330 phút, run bị huỷ)
BUDGET_MIN = float(os.getenv("STORY_REVIEW_MINUTES", "150"))   # 11/12: quá giờ này thì dừng vòng sửa, giữ khung tốt nhất, để kịp đọc giọng + dựng


LINE_TRIES = int(os.getenv("STORY_LINE_TRIES", "3"))   # 13/12: hết vòng chung, mỗi câu còn dưới chuẩn được sửa riêng thêm tối đa 3 lần
AUD_LINE_TRIES = 2   # 14/12: mỗi câu khán giả chê được sửa tối đa 2 lần trong lượt
AUD_MAX = int(os.getenv("STORY_AUD_MAX", "12"))   # 14/12: mỗi lần sửa theo khán giả tối đa 12 câu (mở đầu trước)
LINE_BATCH = 6     # 13/12: mỗi lượt sửa từng câu gom tối đa 6 câu (mỗi câu nhận/bỏ riêng), đỡ tốn lượt gọi bot
AUD_TRIES = int(os.getenv("STORY_AUD_TRIES", "2"))   # 13/12: khán giả chê hook/giữ chân thì sửa riêng câu mở đầu bị chê, tối đa 2 lần
OPEN_ROUNDS = int(os.getenv("STORY_OPEN_ROUNDS", "3"))   # 11/12: lượt sửa RIÊNG đoạn mở đầu (chỉ ~9 câu, rẻ) chạy trước các vòng sửa chung


def pick_redo(story: dict, best: dict[int, float], cap: int = REDO_MAX, only_open: bool = False) -> list[int]:
    """Câu cần làm lại vòng này: câu đoạn mở đầu trước, rồi câu điểm thấp nhất, tối đa cap câu, trả theo thứ tự câu.
    only_open: chỉ câu đoạn mở đầu (lượt sửa riêng)."""
    opn = open_lines(story)
    bad = [li for li, sc in best.items() if sc < need_of(story, li) and (li in opn or not only_open)]
    bad.sort(key=lambda li: (li not in opn, best[li], li))
    return sorted(bad[:max(1, cap)])

PROMPT = """Bạn là BIÊN TẬP VIÊN HÌNH CỰC KỲ KHÓ TÍNH của kênh YouTube "Smart Penguin Insights" (crypto, tài chính, tiếng Việt).
Nhiệm vụ của bạn là PHẢN BIỆN ĐỘC LẬP, tuyệt đối KHÔNG hùa theo hay chấm nương tay cho đạo diễn hình. Phải soi như khán giả khó tính nhất.
Video kể chuyện kiểu Lóng: giọng đọc ngoài khung, mỗi câu có hình minh hoạ ghép từ bộ tranh vẽ tay (phông, đạo cụ, nhân vật penguin),
bảng trắng infographic và logo thật. Bạn đang xem các khung hình TRƯỚC khi dựng thật.

Mở TỪNG ảnh tờ duyệt (mỗi tờ {per} khung, số #k ghi trên dải đỏ phía TRÊN mỗi khung, dải đó không thuộc video):
{files}

Danh sách khung: số khung, câu đang đọc lúc khung đó hiện, máy định đặt gì trên hình:
{frames}

CHẤM từng khung 1 đến 10:
- LIÊN QUAN (quan trọng nhất): hình phải minh hoạ ĐÚNG nghĩa câu đang đọc. Câu nói tới ai thì hình có người đó (vd "vợ cụ Buffett"
  thì phải có nhân vật bà vợ, không phải trái tim). Câu nói tới công ty, chỉ số, coin (S&P 500, Apple, Bitcoin, VN30...) thì phải có
  LOGO THẬT của nó. Thiếu người, vật, logo được nhắc: tối đa 5 điểm. Món lạc đề, vô nghĩa với câu (tấm bằng khen thay cho Apple,
  bình cầu thuỷ tinh không ai hiểu): tối đa 4 điểm.
- CHỮ: số trên hình khớp số trong câu, nhãn ngắn có nghĩa, đúng chính tả tiếng Việt, không bị che, tràn, cắt.
- BỐ CỤC: món không đè nhau, nhân vật không bị cắt mất mặt, khung không trống trơn, logo không đè chữ.
- LUẬT CỨNG (Trọng 04/12, lần 4b bị chê "hình không khớp nội dung"), mỗi lỗi sau chặn trần điểm:
  + Câu có con số (%, $, năm, số liệu) mà khung không hiện con số đó: tối đa 5.
  + Khung hoặc 1 nửa khung chia đôi chỉ có phông trống, không nhân vật, không đạo cụ, không chữ: tối đa 4.
  + Khung NHẠT (Trọng 05/12): hơn nửa khung là nền trắng trống, chỉ 1 con số hay 1 dòng chữ lơ lửng, không nhân vật, không đạo cụ,
    không logo: tối đa 4. Con số đó đã hiện ở khung ngay trước (lặp lại): tối đa 3, fix = bỏ khung hoặc gộp vào bảng trước.
  + Biểu cảm nhân vật ngược nghĩa câu (khóc, hoảng ở câu trung tính hay tin tốt; cười ở câu tin xấu): tối đa 5.
  + Câu giải thích khái niệm, cách làm, con số mà chỉ có nhân vật đứng làm dáng, không chữ nào nói ý của câu: tối đa 5.
  + Hình còn kể ý của câu TRƯỚC, chưa sang ý câu đang đọc: tối đa 5.
  + Câu tóm tắt ("Tóm lại...") mà không có bảng liệt kê đủ các ý: tối đa 4.
  + Lặp lại 1 ảnh (phông, đạo cụ hay tư thế) quá 3 lần trong cả video: tối đa 5, phải đổi sang ảnh/phông khác khớp kịch bản.
  + Nhân vật ngoài luồng (vd fomo/*) không có trong kịch bản xuất hiện trong khung (trừ mascot thương hiệu penguin/* và cụ Buffett buffett/* khi nói về tư duy đầu tư): tối đa 3, phải xoá hoặc thay bằng đúng nhân vật của kịch bản.
  + Người thật (vd Jensen Huang) ở đoạn [MỞ ĐẦU] hoặc lần đầu xuất hiện trong video, hay 2 nhân vật đứng cạnh nhau, mà thiếu nhãn tên phía trên: tối đa 6, phải thêm nhãn tên. Mascot penguin, hoặc người đứng một mình đã có nhãn ở lần xuất hiện trước, thì không cần nhãn (14/12: luật này khớp với luật của đạo diễn).
  + Nhân vật bị mất đầu, cắt mất mặt, hoặc hình lỗi giải phẫu: tối đa 2 điểm (bắt buộc vẽ lại hoặc đổi ngay).
  + Ghép icon rời rạc vô hồn thay vì cảnh hành động thật (nhắc bữa ăn mà không có nhân vật ngồi ăn, nhắc hẹn hò/xa xỉ mà không có cảnh hẹn hò/penguin nữ thật): tối đa 4 điểm.
  + Dùng nhầm biểu đồ đầu tư đi xuống (candles_down) cho cảnh tiêu xài hết tiền/cháy túi: tối đa 4 điểm (phải dùng ví rỗng, heo vỡ, tiền bay).
  + Đoạn mở đầu/chào kênh dùng phông news_desk bảng trắng trống trơn ("Kênh tiền dễ hiểu") thiếu sức hút: tối đa 4 điểm.
  + Cảnh đời thực (phòng trọ, nhà ở, quán ăn, đường phố, nhà máy) mà dùng phông biểu đồ xanh/trừu tượng (waves, market_bg...): tối đa 4 điểm (phải đổi sang phông bối cảnh đời thực).
  + Cảnh dựng và câu đang đọc CHẢ LIÊN QUAN GÌ VỚI NHAU (sai nhân vật, sai địa điểm, sai tình huống so với kịch bản): tối đa 3 điểm, ép bot đạo diễn sửa lại đúng bối cảnh và hành động.
  + Câu nhắc công ty, chỉ số, coin có logo mà khung không có LOGO THẬT đó: tối đa 5 (máy cũng tự kiểm).
  + Nhìn khung mà KHÔNG đoán ra được câu đang đọc nói về ai, cái gì, ở đâu (hình chung chung, đúng chủ đề nhưng sai ý câu): tối đa 4.
  Chấm như người xem lần đầu: tắt tiếng mà vẫn hiểu câu đang nói gì thì mới từ 8 điểm.
- ĐOẠN MỞ ĐẦU (khung ghi [MỞ ĐẦU], Trọng 10/12: "đoạn mở đầu thiếu hấp dẫn"): chuẩn đạt là {pass_open} điểm, chấm gắt gấp đôi.
  Khung mở đầu phải khiến người lướt qua DỪNG LẠI: có nhân vật đang hành động + đạo cụ đúng nghĩa + con số/nghịch lý to rõ,
  bối cảnh mới lạ, kịch tính. Bảng trắng, logo đứng một mình, mascot vẫy tay trên phông trống, cảnh tĩnh không có xung đột: tối đa 5.
  Khung mở đầu mà hình không bật ra đúng chữ đắt nhất của câu (con số, tên lớn): tối đa 6.
- GIÁ TRỊ (Trọng 04/12, không tính vào điểm): mỗi khung ghi "value": "high" nếu người xem cần đọc kịp (thẻ số, so sánh, ý chính),
  "low" nếu chỉ minh hoạ phụ hoặc nhắc lại ý khung trước đã có, "none" nếu không thêm gì (vd nhãn chép lại điều vừa nói, cảnh trùng ý
  với thẻ số ngay trước). Máy giữ khung high ít nhất 4 giây, khung low lướt 2,5 giây, khung none bị bỏ.
{no_logo}Từ {pass_} điểm là đạt (khung [MỞ ĐẦU] từ {pass_open}). MỌI khung dưới chuẩn của nó (khung [MỞ ĐẦU] dưới {pass_open}, khung khác dưới {pass_}) BẮT BUỘC ghi "issue" (thiếu gì, sai gì, cụ thể) và "fix" (thêm hoặc đổi đúng món gì: người, vật, logo/<MÃ>, nhãn chữ gì). Khung [MỞ ĐẦU] được 8 thì phải nói rõ còn thiếu gì để lên 9, không được để trống.
Nếu bộ tranh thiếu hẳn món cần (người, vật cụ thể), ghi vào "need" để máy vẽ thêm.

Chỉ in ra JSON: {{"frames": [{{"k": 1, "score": 8, "value": "high", "issue": "", "fix": ""}}], "need": [{{"id": "buffett_wife", "kind": "person|prop", "vi": "...", "en": "..."}}]}}
Phải đủ {n} khung."""


def log(*a):
    print(*a, flush=True)


def open_lines(story: dict) -> set[int]:
    """Chỉ số các câu thuộc đoạn mở đầu: video dài là mọi câu trước thẻ chương đầu tiên, short là OPEN_SHORT câu đầu."""
    lines = story.get("lines") or []
    for li, ln in enumerate(lines):
        if any(sh.get("_fixed") and sh.get("kind") == "board" for sh in ln.get("shots") or []):
            return set(range(li))
    return set(range(min(OPEN_SHORT, len(lines))))


def need_of(story: dict, li: int) -> float:
    return float(PASS_OPEN) if li in open_lines(story) else float(PASS)


def _fixed(sh: dict) -> bool:
    """Cú hình máy tự đặt (thẻ chương, màn đăng ký kênh): không chấm, không sửa."""
    # 13/12: cú hình đúng lúc câu chào kênh bị intro thương hiệu (avatar phù thuỷ) phủ kín, người xem không thấy, không chấm
    return bool(sh.get("_fixed")) or bool(sh.get("_intro")) or sh.get("kind") == "subscribe"


def _what(sh: dict) -> str:
    k = sh.get("kind", "scene")
    if k == "board":
        its = "; ".join(" ".join(str(x) for x in (it.get("icon", ""), it.get("big", ""), it.get("text", "")) if x)
                        for it in sh.get("items") or [])
        return f"bảng trắng \"{sh.get('title', '')}\": {its}"
    if k == "split":
        half = lambda h: f"{h.get('set', '')} [{', '.join(str(t.get('id')) for t in h.get('things') or [])}] nhãn \"{h.get('label', '')}\""
        return f"chia đôi: {half(sh.get('top') or {})} | {half(sh.get('bottom') or {})}"
    things = ", ".join(str(t.get("id")) for t in sh.get("things") or [])
    labels = ", ".join(f"\"{lb.get('text', '')}\"" for lb in sh.get("labels") or [])
    return f"cảnh {sh.get('set', '')}: {things}" + (f"; nhãn {labels}" if labels else "")


def _last_pop(o) -> float:
    """Giây (tính từ đầu cú hình) món cuối cùng bật ra: chụp sau mốc này để thấy đủ món (vd vợ cụ Buffett bật ở chữ cuối câu)."""
    best = 0.0
    if isinstance(o, dict):
        for k, v in o.items():
            if k in ("t", "labelT", "likeT", "subT") and isinstance(v, (int, float)):
                best = max(best, float(v))
            elif isinstance(v, (dict, list)):
                best = max(best, _last_pop(v))
    elif isinstance(o, list):
        for v in o:
            best = max(best, _last_pop(v))
    return best


def _stills(story: dict, size: tuple[int, int], work: Path, only: set[int] | None = None) -> list[dict]:
    """Ảnh tĩnh mỗi cú hình. Trả [{k, line, shot, t, png}] (k đánh số từ 1 theo cả video)."""
    props = S.build_props(story, size=size, pace_shots=False)   # chấm đủ mọi cú, kể cả cú sẽ bị bỏ vì ít giá trị
    props.pop("_pops", None), props.pop("_cuts", None)
    items, k = [], 0
    for li, ln in enumerate(story["lines"]):
        for si, sh in enumerate(ln["shots"]):
            if k >= len(props["shots"]):
                break
            ps = props["shots"][k]
            k += 1
            if _fixed(sh) or (only is not None and li not in only):
                continue
            at = min(ps["dur"] - 0.08, max(ps["dur"] * 0.85, _last_pop(ps) + 0.6))
            items.append({"k": k, "line": li, "shot": si, "t": round(ps["start"] + max(0.0, at), 2)})
    if not items:
        return []
    work.mkdir(parents=True, exist_ok=True)
    for old in work.glob("rv-f*.png"):
        old.unlink()
    D._remotion(props, work / "rv.mp4", ",".join(str(x["t"]) for x in items))
    pngs = {}
    for p in work.glob("rv-f*.png"):
        try:
            pngs[round(float(p.stem[4:]), 2)] = p
        except ValueError:
            pass
    out = []
    for x in items:
        if x["t"] in pngs:
            out.append({**x, "png": pngs[x["t"]]})
    return out


def _sheets(items: list[dict], work: Path, wide: bool) -> list[Path]:
    from PIL import Image, ImageDraw, ImageFont
    w, h = (640, 360) if wide else (360, 640)
    cols, bar = 3, 56   # số khung nằm trên dải riêng phía trên ảnh, không che hình
    try:
        font = ImageFont.truetype(str(S.ROOT / "remotion" / "public" / "fonts" / "BeVietnamPro-Bold.ttf"), 44)
    except Exception:
        font = ImageFont.load_default()
    out = []
    for n in range(0, len(items), PER_SHEET):
        part = items[n:n + PER_SHEET]
        rows = (len(part) + cols - 1) // cols
        sh = Image.new("RGB", (w * cols + 8 * (cols - 1), (h + bar) * rows + 8 * (rows - 1)), "white")
        d = ImageDraw.Draw(sh)
        for i, x in enumerate(part):
            px, py = (i % cols) * (w + 8), (i // cols) * (h + bar + 8)
            d.rectangle([px, py, px + w, py + bar - 4], fill="#E2504C")
            d.text((px + 10, py + 2), f"#{x['k']}", fill="white", font=font)
            sh.paste(Image.open(x["png"]).convert("RGB").resize((w, h)), (px, py + bar))
        f = work / f"to-duyet-{n // PER_SHEET + 1}.jpg"
        sh.save(f, quality=84)
        out.append(f)
    return out


def _gemini_look(prompt: str, files: list[Path]) -> dict:
    """Dự phòng chấm ảnh bằng Gemini Vision (chia lô 3 tờ duyệt mỗi lần để không quá tải payload)."""
    import base64
    import time
    import urllib.error
    import urllib.request
    keys = []
    for k in ("GEMINI_API_KEY", "INSIGHT_GEMINI_API_KEY", *(f"GEMINI_API_KEY{i}" for i in range(2, 10))):
        v = os.getenv(k, "").strip()
        if v and v not in keys:
            keys.append(v)
    for raw in os.getenv("GEMINI_API_KEYS", "").replace("\n", ",").split(","):
        v = raw.strip()
        if v and v not in keys:
            keys.append(v)
    if not keys:
        raise RuntimeError("không có GEMINI_API_KEY")
    # 11/12 (Trọng chốt): ưu tiên Gemini Vision xoay vòng đủ model mới -> cũ qua toàn bộ 10 key
    models = [m.strip() for m in os.getenv("STORY_VISION_MODELS", "gemini-3-flash-preview,gemini-3.8-flash,gemini-2.5-flash,gemini-2.5-flash-lite").split(",") if m.strip()]
    all_frames, all_need = [], []
    key_idx = 0
    for start in range(0, len(files), 3):
        batch = files[start:start + 3]
        parts = [{"text": prompt + "\n\nLƯU Ý: Chỉ chấm và trả về JSON cho các khung #k có mặt trong các ảnh đính kèm lượt này. Chỉ trả về JSON hợp lệ."}]
        for f in batch:
            parts.append({"inline_data": {"mime_type": "image/jpeg", "data": base64.b64encode(f.read_bytes()).decode("ascii")}})
        body = json.dumps({"contents": [{"parts": parts}],
                           "generationConfig": {"responseMimeType": "application/json", "temperature": 0.2}}).encode("utf-8")
        ok = False
        last_err = ""
        for model in models:
            for step in range(len(keys)):
                key = keys[(key_idx + step) % len(keys)]
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}"
                req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
                try:
                    with urllib.request.urlopen(req, timeout=180) as resp:
                        data = json.loads(resp.read().decode("utf-8"))
                    txt = "".join(p.get("text", "") for c in data.get("candidates") or []
                                  for p in (c.get("content") or {}).get("parts") or [])
                    m = re.search(r"\{.*\}", txt, re.S)
                    if m:
                        got = json.loads(m.group(0))
                        all_frames.extend(got.get("frames") or [])
                        all_need.extend(got.get("need") or [])
                        key_idx = (key_idx + step) % len(keys)
                        models = [model] + [x for x in models if x != model]   # lô sau thử model vừa chạy được trước
                        ok = True
                        break
                    last_err = f"{model} không trả JSON: {txt[:100]}"
                except urllib.error.HTTPError as ex:   # 10/12: in mã lỗi + lời Google, không chỉ "HTTP Error 404"
                    try:
                        msg = json.loads(ex.read().decode("utf-8")).get("error", {}).get("message", "")
                    except Exception:
                        msg = ""
                    last_err = f"{model} {ex.code}: {msg[:100]}"
                    if ex.code == 503:
                        time.sleep(5)
                except Exception as ex:
                    last_err = f"{model}: {str(ex)[:100]}"
            if ok:
                break
        if not ok:
            raise RuntimeError(f"Gemini Vision (lô {start // 3 + 1}): {last_err}")
    return {"frames": all_frames, "need": all_need}


def _cli_err(*outs: str) -> str:
    """10/12: Codex in banner (model, workdir...) trước, lỗi thật ("hit your usage limit") nằm cuối. Lấy dòng lỗi, bỏ banner."""
    text = "\n".join(o for o in outs if o)
    hits = [ln.strip() for ln in text.splitlines() if re.search(r"error|limit|lượt|quota|denied|unauthor", ln, re.I)]
    out = hits[-1] if hits else (text.strip().splitlines() or [""])[-1]
    return re.sub(r"\s+", " ", out)[:160]


def _look(prompt: str, files: list[Path]) -> dict:
    """Mô hình có mắt chấm ảnh (Trọng 11/12): ưu tiên Claude -> Gemini Vision (xoay 10 key) -> Codex GPT. Trả JSON."""
    errs = []
    gem_first = os.getenv("AI_GEMINI_FIRST") == "1"   # Trọng 13/12: Gemini (xoay cả loạt key) trước, Claude sau cùng
    if gem_first:
        try:
            return _gemini_look(prompt, files)
        except Exception as ex:
            errs.append(str(ex)[:220])
            print("   ! Hết lượt cả loạt key Gemini Vision, chuyển sang Claude", flush=True)
    if os.getenv("STORY_ASK") != "gpt" and shutil.which("claude"):
        try:
            import preflight as PF
            return PF._claude(prompt, len(files))
        except Exception as ex:
            errs.append(f"Claude: {_cli_err(str(ex))}")
    if not gem_first:
        try:
            return _gemini_look(prompt, files)
        except Exception as ex:
            errs.append(str(ex)[:220])
    if shutil.which("codex"):
        work = Path(tempfile.mkdtemp(prefix="codex-look-"))
        last = work / "last.txt"
        args = ["codex", "exec", "--skip-git-repo-check", "-c", 'approval_policy="never"', "-s", "read-only", "-C", str(work), "-o", str(last)]
        for f in files:
            args += ["-i", str(f)]
        r = subprocess.run(args + ["--", prompt + "\n\nCác tờ duyệt đã đính kèm sẵn bằng cờ -i, KHÔNG gọi tool đọc file. Chỉ in ra JSON hợp lệ."],
                           capture_output=True, text=True, timeout=600, stdin=subprocess.DEVNULL)
        txt = last.read_text(encoding="utf-8") if last.exists() else r.stdout
        m = re.search(r"\{.*\}", txt or "", re.S)
        if m:
            return json.loads(m.group(0))
        errs.append(f"GPT: {_cli_err(txt, r.stderr)}")
    msg = "không có mô hình chấm ảnh: " + "; ".join(errs)
    try:
        import insight_publish as PB
        PB.tg_text(f"⚠️ Bot chấm khung đã thử hết cả Claude, Gemini Vision và Codex nhưng đều lỗi:\n{msg[:350]}\n\n"
                   "Đề xuất: kiểm tra lại key Gemini (key-check.yml) hoặc chờ mốc reset Claude rồi chạy lại để khung hình được chấm kỹ.")
    except Exception:
        pass
    raise RuntimeError(msg)


def score(story: dict, size: tuple[int, int], work: Path, only: set[int] | None = None) -> tuple[list[dict], list[dict]]:
    """Chấm các khung (chỉ các câu trong only nếu có). Trả (khung kèm điểm, món cần vẽ)."""
    wide = size[0] > size[1]
    items = _stills(story, size, work, only)
    if not items:
        return [], []
    sheets = _sheets(items, work, wide)
    opn = open_lines(story)
    frames = "\n".join(f"#{x['k']}{' [MỞ ĐẦU]' if x['line'] in opn else ''}: câu \"{story['lines'][x['line']]['text']}\" | đặt: "
                       f"{_what(story['lines'][x['line']]['shots'][x['shot']])}" for x in items)
    import story_bot as SB
    import project_logos as PL
    said = " ".join(ln["text"] for ln in story["lines"])
    none = list(SB.MISSING_LOGOS) + [t for t, _, _ in PL.mentions(said) if t in PL.NO_LOGO and t not in SB.MISSING_LOGOS]
    no_logo = (f"- Các tên sau KHÔNG có logo: {', '.join(none)}. Không trừ điểm vì thiếu logo, "
               "miễn tên được ghi rõ bằng chữ.\n") if none else ""
    prompt = PROMPT.format(per=PER_SHEET, no_logo=no_logo, files="\n".join(str(f.resolve()) for f in sheets), frames=frames,
                           pass_=PASS, pass_open=PASS_OPEN, n=len(items))
    import qc_vidu   # Trọng 07/12: ví dụ khung Trọng đã chê (qc/qc_hinh.md)
    prompt += qc_vidu.block("qc_hinh", "Khung")
    res = _look(prompt, sheets)
    got = {int(f.get("k", -1)): f for f in res.get("frames") or [] if str(f.get("k", "")).lstrip("-").isdigit()}
    for x in items:
        f = got.get(x["k"]) or {}
        try:
            x["score"] = float(f.get("score"))
        except (TypeError, ValueError):
            x["score"] = float(PASS)   # không chấm khung này thì coi như đạt, không sửa mò
        x["issue"], x["fix"] = str(f.get("issue") or ""), str(f.get("fix") or "")
        # 13/12 (NVIDIA lượt 5): khung mở đầu 8 điểm mà không có lý do, đạo diễn sửa mò, 3 vòng sửa mở đầu không cứu được câu nào
        if not x["issue"].strip() and x["score"] < need_of(story, x["line"]):
            x["issue"] = "Chưa đủ sức hút cho đoạn mở đầu (bot chấm không ghi lý do)"
            x["fix"] = x["fix"] or ("giữ khung này, làm chữ đắt nhất của câu (con số, tên lớn) to rõ hơn, nhân vật chính đang hành động, "
                                    "đủ logo và nhãn tên; bớt chữ phụ cho gọn")
        v = str(f.get("value") or "").lower()
        if v in ("high", "low", "none"):   # ghi mức giá trị vào cú hình: lúc dựng máy giữ lâu, lướt nhanh hoặc bỏ theo đó
            story["lines"][x["line"]]["shots"][x["shot"]]["value"] = v
    # Trọng 10/12 ("cảnh dựng nhiều đoạn chưa liên quan tới nội dung"): câu nhắc công ty/coin có logo mà cả câu không có logo đó
    capped: set[int] = set()
    for x in items:
        li = x["line"]
        if li in capped:
            continue
        ln = story["lines"][li]
        blob = json.dumps(ln.get("shots") or [], ensure_ascii=False)
        miss = [t for t, _, _ in PL.mentions(ln.get("text", "")) if t not in none and f"logo/{t}" not in blob]
        if miss:
            capped.add(li)
            x["score"] = min(x["score"], 5.0)
            x["issue"] = (x["issue"] + f"; Câu nhắc {', '.join(miss)} mà hình không có logo thật").strip("; ")
            x["fix"] = (x["fix"] + "; thêm " + ", ".join(f"logo/{t}" for t in miss) + " vào đúng lúc đọc tới tên").strip("; ")
    # Trọng 08/12 + 09/12: kiểm cứng cảnh trống, đoạn mở đầu cũ/trống và chống lặp ảnh quá 3 lần
    seen: dict[str, int] = {}
    for x in items:
        sh = story["lines"][x["line"]]["shots"][x["shot"]]
        if sh.get("kind", "scene") == "scene" and not sh.get("things"):
            x["score"] = min(x["score"], 2.0)
            x["issue"] = (x["issue"] + "; Cảnh trống trơn không có nhân vật hay đạo cụ nào").strip("; ")
            x["fix"] = (x["fix"] + "; bổ sung nhân vật và đạo cụ khớp câu đang đọc").strip("; ")
        elif sh.get("kind") == "split":
            for hk in ("top", "bottom"):
                if not (sh.get(hk) or {}).get("things"):
                    x["score"] = min(x["score"], 2.0)
                    x["issue"] = (x["issue"] + f"; Nửa {hk} của cảnh chia đôi bị trống trơn").strip("; ")
                    x["fix"] = (x["fix"] + "; thêm nhân vật/đạo cụ cho cả 2 nửa").strip("; ")
        if x["line"] < 12 and sh.get("kind", "scene") == "scene" and sh.get("set") in ("studio", "trade_night", "news_desk"):
            x["score"] = min(x["score"], 4.0)
            x["issue"] = (x["issue"] + f"; Đoạn mở đầu dùng phông cũ/trống ({sh.get('set')}) kém cuốn hút").strip("; ")
            x["fix"] = (x["fix"] + "; đổi sang phông mới sống động đúng bối cảnh câu chuyện").strip("; ")
        ids = ([sh["set"]] if sh.get("set") else []) + [t["id"] for t in sh.get("things") or [] if isinstance(t, dict) and t.get("id")]
        over = []
        for aid in ids:
            if aid.startswith("logo/"):   # 13/12: logo bắt buộc mỗi khi câu nhắc tên (luật ngay trên), không tính là lặp ảnh
                continue
            seen[aid] = seen.get(aid, 0) + 1
            if seen[aid] > 3:
                over.append(aid)
        if over:
            x["score"] = min(x["score"], 5.0)
            msg = f"Ảnh {', '.join(over)} lặp quá 3 lần trong video"
            x["issue"] = (x["issue"] + "; " + msg).strip("; ")
            x["fix"] = (x["fix"] + "; đổi sang ảnh/phông khác khớp kịch bản").strip("; ")
    return items, [n for n in res.get("need") or [] if isinstance(n, dict)]


def _why(story: dict, items: list[dict]) -> None:
    """13/12: in lý do khung bị chấm thấp ra log (run lỗi không còn tờ duyệt để xem): lỗi hay gặp nhất + từng khung mở đầu."""
    try:
        from collections import Counter
        opn = open_lines(story)
        c = Counter(p.strip()[:80] for x in items if x["score"] < PASS for p in (x.get("issue") or "").split(";") if p.strip())
        for msg, n in c.most_common(8):
            log(f"     · {n} khung: {msg}")
        for x in items:
            if x["line"] in opn and x["score"] < PASS_OPEN:
                log(f"     · mở đầu câu {x['line'] + 1} ({x['score']:.0f}đ): {(x.get('issue') or '')[:220]}")
    except Exception as ex:
        log(f"   ! không in được lý do chấm ({str(ex)[:120]})")


def _line_score(items: list[dict], li: int) -> float:
    s = [x["score"] for x in items if x["line"] == li]
    return min(s) if s else 10.0


COUNCIL_PLAN = """Bạn là ĐẠO DIỄN HÌNH của kênh "Smart Penguin Insights" (video kể chuyện bằng tranh penguin vẽ tay, giọng đọc ngoài khung).
Các câu dưới đây bị BIÊN TẬP VIÊN HÌNH (bot chấm) và khán giả chấm CHƯA ĐẠT. Lời đọc đã duyệt, không sửa được, chỉ sửa HÌNH.
TRƯỚC KHI DỰNG LẠI, hãy suy nghĩ và LÊN KẾ HOẠCH cho từng câu, để bot chấm duyệt trước:
{notes}
{talk}
Phông có sẵn trong kho (dùng đúng mã): {sets}
Mỗi kế hoạch nói rõ: phông (mã có sẵn, hoặc phông MỚI cần vẽ nếu kho không có bối cảnh đúng), nhân vật nào đang LÀM GÌ, đạo cụ,
logo thật (logo/<MÃ>), chữ to trên hình (con số, tên lớn), và vì sao kế hoạch này sửa đúng lời chê. Không lặp lại cảnh cũ bị chê.
Phông, người, vật chưa có trong kho thì ghi vào "need" (kind: set, person hoặc prop) để máy vẽ mới trước khi dựng.
Chỉ in JSON: {{"plans": [{{"n": 1, "set": "...", "action": "...", "things": ["..."], "big_text": "...", "why": "..."}}],
"need": [{{"id": "set_dennys_booth", "kind": "set", "vi": "...", "en": "..."}}]}}"""

COUNCIL_CHECK = """Bạn là BIÊN TẬP VIÊN HÌNH CỰC KỲ KHÓ TÍNH đã chấm các câu này chưa đạt. Đạo diễn vừa đưa kế hoạch sửa. Duyệt TỪNG kế hoạch
theo đúng luật chấm của bạn (đúng nghĩa câu, đủ người/logo/con số được nhắc, cảnh có nhân vật hành động, không nhạt, không lặp,
không nhồi chữ ở 3 giây đầu). Kế hoạch chưa đủ để lên chuẩn thì "ok": false và ghi "note" cụ thể cần đổi gì.
Lời chê ban đầu:
{notes}
Kế hoạch của đạo diễn:
{plans}
Chỉ in JSON: {{"review": [{{"n": 1, "ok": true, "note": ""}}]}}"""

COUNCIL_TALKS = int(os.getenv("STORY_COUNCIL_TALKS", "2"))   # số lần đạo diễn và bot chấm trao đổi kế hoạch trước khi dựng lại


def council(plan: dict, notes: list[str], wide: bool) -> str:
    """Trọng 13/12: "bot đạo diễn + bot chấm điểm phải có liên kết với nhau, sau đoạn bị lỗi phải cùng ngồi với nhau đề feedback
    + lên kế hoạch để cùng nhau done task đó". Đạo diễn lên kế hoạch từng câu chưa đạt, bot chấm duyệt và góp ý (bằng chữ, rẻ),
    tối đa COUNCIL_TALKS lần; món/phông mới trong kế hoạch được vẽ trước. Trả đoạn dặn đạo diễn dựng theo kế hoạch đã chốt
    ("" nếu không họp được, vòng sửa chạy như cũ)."""
    if not notes or COUNCIL_TALKS <= 0 or os.getenv("STORY_COUNCIL", "1") == "0":
        return ""
    import story_bot as SB
    try:
        sets = ", ".join(sorted(S.load_kit().get("sets") or {})[:220])
    except Exception:
        sets = ""
    txt = "\n".join(notes)
    talk, plans, need, agreed = "", [], [], False
    try:
        for t in range(COUNCIL_TALKS):
            res = SB.ask_director(COUNCIL_PLAN.format(notes=txt, talk=talk, sets=sets))
            plans = [x for x in (res or {}).get("plans") or [] if isinstance(x, dict)]
            need = [x for x in (res or {}).get("need") or [] if isinstance(x, dict) and x.get("id")]
            if not plans:
                return ""
            chk = SB._ask(COUNCIL_CHECK.format(notes=txt, plans=json.dumps(plans, ensure_ascii=False)[:6000]))
            bad = [r for r in (chk or {}).get("review") or [] if isinstance(r, dict) and r.get("ok") is False]
            log(f"   Họp đạo diễn + bot chấm (lần {t + 1}): {len(plans)} kế hoạch, bot chấm duyệt {len(plans) - len(bad)}"
                + (f", góp ý câu {', '.join(str(r.get('n')) for r in bad)}" if bad else ""))
            if not bad:
                agreed = True
                break
            talk = ("BOT CHẤM ĐÃ ĐỌC KẾ HOẠCH TRƯỚC CỦA BẠN VÀ GÓP Ý, sửa kế hoạch theo góp ý này:\n"
                    + "\n".join(f"Câu {r.get('n')}: {r.get('note', '')}" for r in bad)
                    + "\nKế hoạch trước: " + json.dumps(plans, ensure_ascii=False)[:4000])
    except Exception as ex:
        log(f"   ! họp đạo diễn + bot chấm lỗi ({str(ex)[:200]}), sửa như cũ")
        return ""
    if need:
        try:
            drawn = SB.draw_wanted(need, wide=wide)
            if drawn:
                log(f"   Vẽ mới theo kế hoạch: {', '.join(drawn)}")
            else:
                log(f"   Món cần vẽ thêm bằng Google Flow (lượt sau): {', '.join(str(n.get('id')) for n in need)}")
        except Exception as ex:
            log(f"   ! không vẽ được món mới theo kế hoạch ({str(ex)[:120]})")
    return ("\nKẾ HOẠCH ĐÃ " + ("CHỐT VỚI BOT CHẤM" if agreed else "BÀN VỚI BOT CHẤM (theo bản cuối)")
            + ", DỰNG ĐÚNG THEO KẾ HOẠCH NÀY cho từng câu (số câu như danh sách trên):\n"
            + json.dumps(plans, ensure_ascii=False)[:6000])


def _redo(plan: dict, story: dict, bad: list[int], items: list[dict], need: list[dict], wide: bool) -> dict[int, dict]:
    """Đạo diễn làm lại đúng các câu bad theo góp ý. Trả {chỉ số câu: câu mới}."""
    import story_bot as SB
    if need:
        SB.draw_wanted(need, wide=wide)
    notes = []
    for n, li in enumerate(bad, 1):
        ln = story["lines"][li]
        for x in items:
            if x["line"] == li and x["score"] < need_of(story, li):
                notes.append(f"Câu {n}, cú hình cũ \"{_what(ln['shots'][x['shot']])}\" bị chấm {x['score']:.0f}/10: "
                             f"{x['issue']} Nên: {x['fix']}")
        sc = _line_score(items, li)
        if sc >= PASS:   # 13/12: khung đã khá (chỉ thiếu để lên chuẩn mở đầu), làm lại từ đầu thường tệ hơn (lượt 5)
            old_shots = [sh for sh in ln["shots"] if not _fixed(sh)]
            notes.append(f"Câu {n} đã được {sc:.0f}/10, chỉ còn thiếu chút: GIỮ NGUYÊN khung cũ dưới đây (cùng phông, nhân vật, bố cục), "
                         f"chỉ thêm hoặc đổi đúng món bị chê: {json.dumps(old_shots, ensure_ascii=False)[:1500]}")
    extra = ("BIÊN TẬP VIÊN HÌNH CHẤM CÁC CÂU NÀY CHƯA ĐẠT, làm lại hình cho đúng nghĩa từng câu:\n" + "\n".join(notes)
             + "\nGiữ nguyên các cú hình đã đúng nghĩa, thay các cú bị chấm thấp.")
    # 11/12: chống lặp ngay trong vòng sửa (NVIDIA nháp 3: 27 ảnh lặp quá 3 lần dù used_note chặn giữa các phần)
    try:
        from story_long import used_note
        extra += used_note([ln for i, ln in enumerate(story["lines"]) if i not in set(bad)])
    except Exception as ex:
        log(f"   ! không tạo được danh sách món đã dùng ({str(ex)[:120]})")
    if all(li in open_lines(story) for li in bad):
        extra += ("\nĐÂY LÀ ĐOẠN MỞ ĐẦU, 15 giây quyết định người xem ở lại hay lướt. Mỗi câu BẮT BUỘC: đủ nhân vật chính được nhắc trong câu "
                  "(vd 3 nhà sáng lập, Jensen Huang) đang HÀNH ĐỘNG, đạo cụ đúng nghĩa to rõ, con số hoặc chữ đắt nhất của câu hiện to trên hình, "
                  "phông bối cảnh đời thực có chiều sâu. CẤM phông studio/bảng trống, CẤM logo đứng một mình, CẤM cảnh không có người. "
                  "Câu dưới 8 điểm: làm cảnh mới, không dùng lại cú hình cũ. Câu đã từ 8 điểm: giữ khung cũ, chỉ thêm đúng món thiếu. "
                  "Câu mở màn video (3 giây đầu): 1 cảnh rõ, 1 con số hoặc chữ to, nhân vật chính và logo, không nhồi nhiều nhãn chữ nhỏ.")
    try:   # Trọng 14/12: vòng sửa cũng theo kế hoạch hình chung đạo diễn đã lên khi đọc trọn kịch bản
        from story_long import plan_note
        extra += plan_note(story.get("script_plan"))
    except Exception as ex:
        log(f"   ! không đọc được kế hoạch hình chung ({str(ex)[:120]})")
    said = [f'Câu {n} đọc: "{story["lines"][li]["text"]}"' for n, li in enumerate(bad, 1)]
    extra += council(plan, said + notes, wide)   # Trọng 13/12: đạo diễn và bot chấm họp, chốt kế hoạch trước khi dựng lại
    new = SB.direct(plan, lines=[story["lines"][li]["text"] for li in bad], wide=wide, cta=False, extra=extra,
                    title=story.get("title") or plan.get("title", ""),
                    open_block=all(li in open_lines(story) for li in bad))
    out = {}
    for li, nl in zip(bad, new["lines"]):
        old = story["lines"][li]
        keep = [sh for sh in old["shots"] if _fixed(sh) and not sh.get("_intro")]
        shots = keep + (nl.get("shots") or [])
        if keep and len(shots) > len(keep) and not shots[len(keep)].get("at"):   # cú sau thẻ chương phải có mốc chữ
            ws = old["text"].split()
            k = min(max(2, len(ws) // 3), max(0, len(ws) - 2))
            shots[len(keep)]["at"] = " ".join(ws[k:k + 2])
        out[li] = {**old, "shots": shots, **({"cameo": nl["cameo"]} if nl.get("cameo") else {})}
        if plan.get("brand_intro"):   # 13/12: cú bị intro thương hiệu phủ, không chấm (tách cú nếu cần)
            SB.mark_intro({"lines": [out[li]]})
    return out


def review(plan: dict, story: dict, size: tuple[int, int] = (1080, 1920), work: Path = Path("story_review")) -> dict:
    """Chấm + sửa kịch bản hình trước khi dựng. Trả kịch bản hình (đã sửa nếu được), ghi kết quả vào story["review"]."""
    if os.getenv("STORY_REVIEW", "1") == "0":
        return story
    wide = size[0] > size[1]
    story = json.loads(json.dumps(story))
    try:
        items, need = score(story, size, work / "v0")
    except Exception as ex:
        log(f"   ! bot chấm khung lỗi ({str(ex)[:700]}), dựng tiếp bản đạo diễn")
        story["review"] = {"error": str(ex)[:700]}   # 10/12: 300 ký tự cắt mất lỗi Gemini (nhánh thứ 3)
        return story
    if not items:
        return story
    first = sum(x["score"] for x in items) / len(items)
    log(f"   Chấm khung vòng 0: {len(items)} khung, trung bình {first:.1f}, dưới {PASS}: {sum(x['score'] < PASS for x in items)}")
    _why(story, items)
    aud0 = audience_pass(plan, story)   # Trọng 10/12: bot khán giả soi TRƯỚC vòng sửa, câu bị chê đi vào vòng sửa luôn
    for x in _apply_audience(story, items, aud0):
        log(f"   Khán giả chê câu {x}")
    best = {li: _line_score(items, li) for li in {x["line"] for x in items}}
    history = [{"round": 0, "avg": round(first, 2), "low": [{"k": x["k"], "score": x["score"], "issue": x["issue"]}
                                                          for x in items if x["score"] < PASS]}]
    history[0]["aud"] = [str(f.get("why") or "") for f in aud0.get("luot_qua") or [] if isinstance(f, dict)]
    import time
    t0 = time.monotonic()
    # 11/12: OPEN_ROUNDS lượt đầu chỉ sửa đoạn mở đầu, rồi mới tới ROUNDS vòng sửa chung (bỏ lượt mở đầu nếu ROUNDS=0 = chỉ chấm)
    # Trọng 13/12: kịch bản ghi "review_budget" (vd {"rounds": 2, "open_rounds": 3, "redo_max": 20}) để bớt vòng sửa,
    # đỡ tốn credit Claude trước khi video dài dựng xong. Không ghi thì giữ mặc định ở trên.
    bud = plan.get("review_budget") or {}
    rounds = int(bud.get("rounds", ROUNDS))
    open_rounds = int(bud.get("open_rounds", OPEN_ROUNDS))
    cap = int(bud.get("redo_max", REDO_MAX))
    if bud:
        log(f"   Ngân sách chấm khung: {open_rounds} lượt mở đầu + {rounds} vòng chung, tối đa {cap} câu mỗi vòng")
    sched = ([True] * open_rounds if rounds > 0 else []) + [False] * rounds
    st = {"items": items, "need": need}

    def one_round(rnd: int, bad: list[int], accept=None) -> int:
        """Làm lại các câu bad, chấm lại, chỉ nhận câu tốt hơn. Trả số câu tốt hơn (lỗi thì ném lên)."""
        fixed = _redo(plan, story, bad, st["items"], st["need"], wide)
        trial = json.loads(json.dumps(story))
        for li, ln in fixed.items():
            trial["lines"][li] = ln
        err, miss = S.check(trial, S.load_kit(), D.load_cast())
        import story_bot as SB
        if err or miss:
            trial, _ = SB._clean(trial)
        try:   # 14/12: nhãn tên người thật (mở đầu, lần đầu xuất hiện) và vùng an toàn, tính trên toàn bộ khung
            SB.polish(trial, wide)
        except Exception as ex:
            log(f"   ! không chỉnh được nhãn tên/vùng an toàn ({str(ex)[:120]})")
        items2, st["need"] = score(trial, size, work / f"v{rnd}", only=set(bad))
        better, took = 0, set()
        for li in bad:
            sc = _line_score(items2, li)
            if (accept(li, sc) if accept else sc > best[li]):   # chỉ nhận câu làm lại tốt hơn
                story["lines"][li] = trial["lines"][li]
                best[li] = sc
                better += 1
                took.add(li)
        # câu không nhận bản làm lại thì giữ lời chấm của hình cũ (lời chấm bản mới trỏ sai số thứ tự cú hình: lỗi 05/12)
        st["items"] = [x for x in st["items"] if x["line"] not in took] + [x for x in items2 if x["line"] in took]
        _why(story, items2)
        history.append({"round": rnd, "redo": len(bad), "better": better,
                        "low": [{"k": x["k"], "score": x["score"], "issue": x["issue"]} for x in items2 if x["score"] < PASS]})
        return better

    def over_time(rnd: int) -> bool:
        if (time.monotonic() - t0) / 60 > BUDGET_MIN:
            log(f"   Hết giờ chấm khung ({BUDGET_MIN:.0f} phút), dừng ở vòng {rnd - 1}, giữ khung tốt nhất")
            history.append({"round": rnd, "error": f"hết giờ chấm khung {BUDGET_MIN:.0f} phút"})
            return True
        return False

    def low_now() -> int:
        return sum(1 for li, v in best.items() if v < need_of(story, li))

    rnd = 0
    for rnd, only_open in enumerate(sched, 1):
        bad = pick_redo(story, best, cap=cap, only_open=only_open)
        if not bad:
            if only_open:
                continue   # mở đầu đã đạt, sang vòng chung
            break
        if over_time(rnd):
            break
        try:
            better = one_round(rnd, bad)
        except Exception as ex:
            log(f"   ! vòng sửa {rnd} lỗi ({str(ex)[:300]}), giữ bản trước")
            history.append({"round": rnd, "error": str(ex)[:200]})
            break
        log(f"   Chấm khung vòng {rnd}: làm lại {len(bad)} câu, tốt hơn {better}, còn dưới chuẩn: {low_now()} câu")
    # Trọng 13/12 ("tôi muốn quy trình fix từng cái một, tại sao lại bị lỗi rồi dừng?"): hết các vòng chung mà còn câu dưới chuẩn
    # thì SỬA TIẾP TỪNG CÂU, mỗi câu tối đa LINE_TRIES lần nữa, câu mở đầu trước, tới khi đạt hoặc hết lượt/hết giờ.
    tries: dict[int, int] = {}
    if rounds > 0:
        while not history[-1].get("error"):
            left = [li for li, v in best.items() if v < need_of(story, li) and tries.get(li, 0) < LINE_TRIES]
            if not left:
                break
            opn = open_lines(story)
            left.sort(key=lambda li: (li not in opn, best[li], li))
            bad = sorted(left[:LINE_BATCH])
            rnd += 1
            if over_time(rnd):
                break
            for li in bad:
                tries[li] = tries.get(li, 0) + 1
            try:
                better = one_round(rnd, bad)
            except Exception as ex:
                log(f"   ! lượt sửa từng câu {rnd} lỗi ({str(ex)[:300]}), giữ bản trước")
                history.append({"round": rnd, "error": str(ex)[:200]})
                break
            log(f"   Sửa từng câu (vòng {rnd}): câu {', '.join(str(li + 1) for li in bad)}, tốt hơn {better}, "
                f"còn dưới chuẩn: {low_now()} câu")
    items, need = st["items"], st["need"]
    def put_review() -> None:
        opn = open_lines(story)
        low = sorted(li + 1 for li, v in best.items() if v < need_of(story, li))
        story["review"] = {"pass": PASS, "pass_open": PASS_OPEN, "lines": len(best), "low_lines": len(low), "low_list": low,
                           "open_low": sorted(li + 1 for li, v in best.items() if li in opn and v < PASS_OPEN),
                           "min": min(best.values()), "history": history}

    put_review()
    story["audience_review"] = audience_review(plan, story)
    # Trọng 13/12: khán giả chê hook 3 giây / giữ chân 15 giây thì sửa riêng câu mở đầu bị chê rồi cho khán giả xem lại.
    # Trọng 14/12 ("Bot khán giả chấm sao không fix ngay lúc đó luôn"): lượt 8 khán giả chê 8 câu (1, 2, 9, 37, 57, 93, 102, 124)
    # mà vòng này chỉ nhận câu mở đầu, còn lại bỏ qua. Nay MỌI câu khán giả muốn lướt đều được sửa ngay trong lượt (mở đầu trước),
    # tối đa AUD_TRIES lần, mỗi lần tối đa AUD_BATCH câu; nhận bản mới khi bot chấm khung không chấm tệ hơn.
    aud_tries: dict[int, int] = {}
    for a in range(AUD_TRIES if rounds > 0 else 0):
        ar = story["audience_review"]
        weak = [k for k in ("hook_3s", "giu_15s") if ar.get(k, 10) < AUD_MIN]
        if history and history[-1].get("error"):
            break
        lq = aud_fixes(story, ar, best, weak)
        lq = [f for f in lq if aud_tries.get(int(f["n"]) - 1, 0) < AUD_LINE_TRIES]
        if not lq:
            break
        bad = sorted({int(f["n"]) - 1 for f in lq})
        for li in bad:
            aud_tries[li] = aud_tries.get(li, 0) + 1
        _apply_audience(story, st["items"], {"luot_qua": lq})
        better = 0
        for k in range(0, len(bad), LINE_BATCH):
            part = bad[k:k + LINE_BATCH]
            rnd += 1
            if over_time(rnd):
                break
            try:   # nhận bản mới nếu bot chấm khung không chấm tệ hơn (khán giả đã chê bản cũ)
                got = one_round(rnd, part, accept=lambda li, sc: sc >= min(best[li], need_of(story, li)))
            except Exception as ex:
                log(f"   ! lượt sửa theo khán giả lỗi ({str(ex)[:300]}), giữ bản trước")
                history.append({"round": rnd, "error": str(ex)[:200]})
                break
            better += got
            log(f"   Sửa theo khán giả (lần {a + 1}): câu {', '.join(str(li + 1) for li in part)}, nhận {got} câu mới")
        if not better or (history and history[-1].get("error")):
            continue
        put_review()
        story["audience_review"] = audience_review(plan, story)
    items, need = st["items"], st["need"]
    try:   # Trọng 13/12: sổ bài học, lỗi vòng 0 của lượt này để bot đạo diễn tránh ở video sau
        import bai_hoc as BH
        if BH.record(story, plan.get("title", "")):
            log("   Đã ghi sổ bài học (qc/bai_hoc_hinh.json)")
    except Exception as ex:
        log(f"   ! không ghi được sổ bài học ({str(ex)[:120]})")
    ok, why = gate(story)
    story["review"]["gate"] = "ĐẠT" if ok else "CHƯA ĐẠT"
    if not ok:
        log(f"   ⛔ {why}")
    return story


AUD_PROMPT = """Bạn là KHÁN GIẢ YOUTUBE CỰC KỲ KHÓ TÍNH, ngón tay luôn sẵn sàng lướt qua. Bạn KHÔNG nể đạo diễn, KHÔNG chấm nương tay.
Video "{title}" của kênh Smart Penguin Insights (đầu tư dễ hiểu cho người mới), kể chuyện bằng tranh penguin vẽ tay, giọng đọc ngoài khung.
Dưới đây là TỪNG CÂU đọc kèm thứ hiện trên màn hình lúc đó. Câu ghi [MỞ ĐẦU] là 15 giây quyết định bạn ở lại hay lướt đi.

{rows}

LỜI ĐỌC ĐÃ ĐƯỢC CHỦ KÊNH DUYỆT, KHÔNG SỬA ĐƯỢC. Bạn chỉ chấm PHẦN HÌNH: hình có làm đúng lời đọc đó hấp dẫn, dễ hiểu, giữ chân hơn không.
KHÔNG trừ điểm vì nội dung, câu chữ hay độ dài của lời đọc; câu nào muốn lướt chỉ vì lời đọc thì không ghi vào "luot_qua".

Chấm 1 đến 10, gắt như người xem thật:
- hook_3s: HÌNH câu 1 (đi cùng lời đọc câu 1) có làm bạn DỪNG LƯỚT không (con số sốc, nghịch lý, xung đột thấy ngay trên hình). Mở bằng bảng chữ, logo đứng một mình, lời chào: tối đa 4.
- giu_15s: hết đoạn [MỞ ĐẦU] bạn có biết rõ mình sẽ nhận được gì và có muốn xem tiếp không.
- lien_quan: hình có minh hoạ ĐÚNG câu đang đọc không (đúng người, vật, logo, địa điểm). Mỗi câu hình lạc đề trừ thẳng tay.
- nhip: có đoạn nào hình lặp, đứng yên, khô như sách giáo khoa làm bạn muốn bỏ đi không.
Liệt kê MỌI câu làm bạn muốn lướt đi hoặc thấy hình chẳng liên quan ("luot_qua"), ghi số câu n, lý do ngắn, và hình nên thay bằng gì (người, vật, logo/<MÃ>, nhãn chữ).
Chỉ in JSON: {{"hook_3s": 0, "giu_15s": 0, "lien_quan": 0, "nhip": 0, "luot_qua": [{{"n": 1, "why": "...", "fix": "..."}}], "nhan_xet": "1 câu"}}"""


BOARD_WORDS = ("bảng trắng", "bang trang", "board", "bảng chữ", "bang chu", "slide", "sách giáo khoa", "sach giao khoa", "đi học", "di hoc")
BOARD_SHARE = 0.15   # 14/12: tối đa khoảng 15% số câu chỉ có bảng trắng
BOARD_FIX = ("KHÔNG dùng bảng trắng (board) cho câu này: dựng scene đời thực có nhân vật đang hành động, đạo cụ đúng nghĩa "
             "và con số/chữ đắt nhất thành nhãn to trên cảnh")


def aud_fixes(story: dict, ar: dict, best: dict[int, float], weak: list[str]) -> list[dict]:
    """14/12: danh sách câu cần sửa theo khán giả: mọi câu khán giả muốn lướt qua (mở đầu trước, tối đa AUD_MAX),
    cộng câu mở màn nếu hook 3 giây yếu, cộng 3 câu mở đầu điểm thấp nhất nếu giữ chân yếu mà khán giả không chỉ câu.
    Câu bị chê vì bảng trắng thì dặn đạo diễn bỏ bảng, dựng cảnh."""
    lines = story.get("lines") or []
    opn = open_lines(story)

    def ok(li: int) -> bool:   # câu có khung chấm được (không phải chỉ thẻ chương, màn đăng ký)
        return li in best and 0 <= li < len(lines)
    lq: dict[int, dict] = {}
    for f in ar.get("luot_qua") or []:
        if not isinstance(f, dict) or not str(f.get("n", "")).isdigit():
            continue
        li = int(f["n"]) - 1
        if not ok(li):
            continue
        g = {"n": li + 1, "why": str(f.get("why") or ""), "fix": str(f.get("fix") or "")}
        if any(w in (g["why"] + " " + g["fix"]).lower() for w in BOARD_WORDS):
            g["fix"] = (g["fix"] + "; " + BOARD_FIX).strip("; ")
        lq[li] = g
    mine = sorted(li for li in best if li in opn)
    if "hook_3s" in weak and mine and mine[0] not in lq:
        lq[mine[0]] = {"n": mine[0] + 1, "why": f"hook 3 giây chỉ {ar['hook_3s']:.0f}/10, hình câu 1 chưa làm người xem dừng lướt",
                       "fix": "1 cảnh rõ, con số hoặc tên lớn to giữa khung, nhân vật chính đang hành động có nhãn tên, logo, bớt chữ phụ"}
    if "giu_15s" in weak and not any(li in opn for li in lq):
        for li in sorted(mine, key=lambda li: best[li])[:3]:
            lq[li] = {"n": li + 1, "why": f"giữ chân 15 giây chỉ {ar.get('giu_15s', 0):.0f}/10", "fix": "cảnh kịch tính hơn, chữ đắt nhất to rõ"}
    boards = [li for li in board_lines(story) if ok(li)]
    allow = max(3, int(len(best) * BOARD_SHARE))
    if len(boards) > allow:   # quá nhiều câu chỉ có bảng trắng: đổi bớt các câu bảng điểm thấp nhất sang cảnh
        for li in sorted((li for li in boards if li not in lq), key=lambda li: (best[li], li))[:min(6, len(boards) - allow)]:
            lq[li] = {"n": li + 1, "why": f"video có {len(boards)} câu chỉ có bảng trắng, người xem thấy như đi học", "fix": BOARD_FIX}
    order = sorted(lq, key=lambda li: (li not in opn, li))[:AUD_MAX]
    return [lq[li] for li in order]


def audience_pass(plan: dict, story: dict) -> dict:
    """Trọng 10/12: bot khán giả khó tính bằng mô hình (đọc chữ, không xem ảnh): chấm hook 3 giây, giữ chân 15 giây,
    độ liên quan hình với lời, nhịp; chỉ ra câu muốn lướt đi. Lỗi thì trả {} (không làm hỏng lượt dựng)."""
    if os.getenv("STORY_AUDIENCE", "1") == "0":
        return {}
    opn = open_lines(story)
    rows = []
    for li, ln in enumerate(story.get("lines") or []):
        shots = [sh for sh in ln.get("shots") or [] if not _fixed(sh)]
        if not shots:
            continue
        rows.append(f"{li + 1}.{' [MỞ ĐẦU]' if li in opn else ''} \"{ln.get('text', '')}\" | hình: " + " / ".join(_what(sh) for sh in shots))
    try:
        import story_bot as SB
        res = SB._ask(AUD_PROMPT.format(title=story.get("title") or plan.get("title", ""), rows="\n".join(rows)))
        return res if isinstance(res, dict) else {}
    except Exception as ex:
        log(f"   ! bot khán giả lỗi ({str(ex)[:200]})")
        return {"error": str(ex)[:200]}


def _apply_audience(story: dict, items: list[dict], aud: dict) -> list[int]:
    """Câu khán giả muốn lướt qua: hạ trần điểm khung để vòng sửa làm lại, kèm lý do và cách sửa của khán giả."""
    hit = []
    for f in aud.get("luot_qua") or []:
        try:
            li = int(f.get("n")) - 1
        except (TypeError, ValueError):
            continue
        xs = [x for x in items if x["line"] == li]
        if not xs:
            continue
        cap = 6.0 if li in open_lines(story) else 5.0
        x = min(xs, key=lambda y: y["score"])
        x["score"] = min(x["score"], cap)
        x["issue"] = (x["issue"] + f"; Khán giả muốn lướt qua: {f.get('why', '')}").strip("; ")
        x["fix"] = (x["fix"] + f"; {f.get('fix', '')}").strip("; ")
        hit.append(li + 1)
    return hit


def board_lines(story: dict) -> list[int]:
    """Câu mà mọi cú hình chấm được đều là bảng trắng (không có cảnh nào), trừ câu tóm tắt cuối liệt kê ý."""
    out = []
    lines = story.get("lines") or []
    for li, ln in enumerate(lines):
        shots = [sh for sh in ln.get("shots") or [] if not _fixed(sh)]
        if not shots or any(sh.get("kind", "scene") != "board" for sh in shots):
            continue
        low = str(ln.get("text", "")).lower()
        if li >= len(lines) - 3 and any(w in low for w in ("tóm lại", "điều", "bình luận")):
            continue
        out.append(li)
    return out


def audience_review(plan: dict, story: dict) -> dict:
    """Bot đóng vai khán giả khó tính chấm tổng thể video: nhân vật ngoài luồng, nhãn tên, chống lặp và mức độ đọng giá trị,
    cộng điểm khán giả bằng mô hình (hook 3 giây, giữ chân 15 giây, liên quan, nhịp) trên khung CUỐI."""
    full_text = " ".join(ln.get("text", "") for ln in story.get("lines") or []).lower()
    off_script = []
    seen: dict[str, int] = {}
    for li, ln in enumerate(story.get("lines") or []):
        for sh in ln.get("shots") or []:
            for aid in ([sh["set"]] if sh.get("set") else []) + [t["id"] for t in sh.get("things") or [] if isinstance(t, dict) and t.get("id")]:
                seen[aid] = seen.get(aid, 0) + 1
                if aid.startswith("fomo/") and "fomo" not in full_text:
                    off_script.append((li, aid))
    repeats = {k: v for k, v in seen.items() if v > 3}
    issues = []
    if off_script:
        issues.append(f"Có {len(off_script)} cảnh dùng nhân vật ngoài luồng ({off_script[0][1]})")
    if repeats:
        issues.append(f"Có {len(repeats)} ảnh lặp quá 3 lần")
    score = 10.0 - min(4.0, len(off_script) * 0.8) - min(5.0, len(repeats) * 0.5)
    # 14/12 (lượt 8 khán giả: "lạm dụng bảng trắng khiến hành trình kịch tính thành tiết học"): đếm câu chỉ có bảng trắng
    boards = board_lines(story)
    if boards:
        issues.append(f"Có {len(boards)} câu chỉ có bảng trắng (câu {', '.join(str(li + 1) for li in boards[:10])})")
    out = {"off_script": len(off_script), "repeats": len(repeats), "boards": len(boards), "issues": issues}
    aud = audience_pass(plan, story) if story.get("lines") else {}
    for k in ("hook_3s", "giu_15s", "lien_quan", "nhip"):
        try:
            out[k] = float(aud[k])
        except (KeyError, TypeError, ValueError):
            pass
    if out.get("hook_3s") is not None:
        score = min(score, out["hook_3s"], out.get("giu_15s", 10), out.get("lien_quan", 10), out.get("nhip", 10))
        lq = [int(f["n"]) for f in aud.get("luot_qua") or [] if str(f.get("n", "")).isdigit()]
        for f in (aud.get("luot_qua") or [])[:8]:   # 13/12: in lý do khán giả chê ra log (trước đây chỉ có số câu)
            if isinstance(f, dict):
                log(f"     · khán giả chê câu {f.get('n')}: {str(f.get('why') or '')[:160]} | nên: {str(f.get('fix') or '')[:120]}")
        if aud.get("nhan_xet"):
            log(f"     · khán giả nhận xét: {str(aud['nhan_xet'])[:200]}")
        # 14/12 (lượt 9): trước đây chỉ in ra log mà không trả về, nên vòng sửa theo khán giả không thấy câu nào bị chê
        # ngoài câu mở màn (lượt 8, 9 đều chỉ sửa câu 1). Trả nguyên danh sách để aud_fixes đưa vào vòng sửa.
        out["luot_qua"] = [f for f in aud.get("luot_qua") or [] if isinstance(f, dict)]
        if aud.get("nhan_xet"):
            out["nhan_xet"] = str(aud["nhan_xet"])[:300]
        if lq:
            issues.append(f"Muốn lướt qua ở câu {', '.join(map(str, lq[:12]))}")
        for k, nm in (("hook_3s", "hook 3 giây"), ("giu_15s", "giữ chân 15 giây")):
            if out.get(k, 10) < AUD_MIN:
                issues.append(f"{nm} chỉ {out[k]:.0f}/10")
    elif aud.get("error"):
        issues.append("bot khán giả không chạy được")
    out["score"] = round(max(1.0, score), 1)
    return out


def gate(story: dict) -> tuple[bool, str]:
    """Khung có đủ chuẩn để Trọng duyệt nháp không. Không chặn dựng (nháp free), chỉ báo to để không ai đề nghị "duyệt nháp" mò."""
    rv = story.get("review") or {}
    if not rv or rv.get("error"):
        return False, "KHUNG CHƯA ĐƯỢC CHẤM (bot chấm khung không chạy): xem kỹ từng khung trước khi duyệt"
    n, low = rv.get("lines") or 0, rv.get("low_lines") or 0
    errs = [h["error"] for h in rv.get("history") or [] if h.get("error")]
    if rv.get("open_low"):
        return False, (f"ĐOẠN MỞ ĐẦU CHƯA ĐẠT: câu {', '.join(map(str, rv['open_low']))} dưới {rv.get('pass_open', PASS_OPEN)} điểm. "
                       f"Đừng duyệt nháp: chạy nháp lại với \"fresh\": true hoặc sửa khung mở đầu")
    ar = story.get("audience_review") or {}
    weak = [nm for k, nm in (("hook_3s", "hook 3 giây"), ("giu_15s", "giữ chân 15 giây")) if ar.get(k, 10) < AUD_MIN]
    if weak:
        return False, f"KHÁN GIẢ CHÊ: {', '.join(f'{nm} {ar[k]:.0f}/10' for k, nm in (('hook_3s', 'hook 3 giây'), ('giu_15s', 'giữ chân 15 giây')) if nm in weak)}. Đừng duyệt nháp"
    if n and low / n > GATE_LOW:
        reason = f"; vòng sửa bị lỗi: {errs[0][:100]}" if errs else ""
        return False, (f"KHUNG CHƯA ĐẠT: {low}/{n} câu dưới {rv.get('pass', PASS)} điểm (ngưỡng {int(GATE_LOW * 100)}%){reason}. "
                       f"Đừng duyệt nháp: chạy nháp lại với \"fresh\": true khi Claude còn lượt, hoặc sửa khung")
    return True, ""


def summary(story: dict) -> str:
    rv = story.get("review") or {}
    if not rv or rv.get("error"):
        return "⛔ Bot chấm khung: không chạy được, KHUNG CHƯA ĐƯỢC CHẤM" + (f" ({rv['error'][:120]})" if rv.get("error") else "")
    h = rv["history"]
    import story_bot as SB
    miss = f". THIẾU LOGO: {', '.join(SB.MISSING_LOGOS)} (gửi PNG vào assets/logos)" if SB.MISSING_LOGOS else ""
    drawn = f". Máy vẽ thêm: {', '.join(SB._DRAWN)}" if SB._DRAWN else ""
    try:
        fw = Path("out") / SB.FLOW_WANT
        n_flow = len(json.loads(fw.read_text(encoding="utf-8"))) if fw.exists() else 0
    except Exception:
        n_flow = 0
    drawn += f". Cần vẽ bằng Google Flow: {n_flow} món" if n_flow else ""
    ar = story.get("audience_review") or {}
    ar_txt = f". Khán giả khó tính: {ar.get('score', '?')}/10" + (f" ({'; '.join(ar['issues'])})" if ar.get("issues") else " (đạt)")
    done = [x for x in h[1:] if not x.get("error")]
    err = next((x["error"] for x in h[1:] if x.get("error")), "")
    ok, why = gate(story)
    head = "" if ok else f"⛔ {why}. "
    return (f"{head}Bot chấm khung: vòng đầu trung bình {h[0]['avg']}/10, sửa {len(done)} vòng"
            + (f" (dừng vì lỗi: {err[:80]})" if err else "")
            + f", còn {rv['low_lines']}/{rv['lines']} câu dưới chuẩn"
            + (f" (câu {', '.join(map(str, rv['low_list'][:15]))}{'...' if len(rv['low_list']) > 15 else ''})" if rv.get("low_list") else "")
            + f"{drawn}{miss}{ar_txt}")


def main(argv: list[str]) -> int:
    if len(argv) < 3:
        print(__doc__)
        return 2
    plan = json.loads(Path(argv[0]).read_text(encoding="utf-8"))
    story = json.loads(Path(argv[1]).read_text(encoding="utf-8"))
    size = (1920, 1080) if len(argv) > 3 and argv[3] == "wide" else (1080, 1920)
    if os.getenv("STORY_ASK") == "gpt":
        import story_bot as SB
        SB._ask = _gpt_ask
    out = review(plan, story, size, Path(argv[2]))
    Path(argv[2], "da-duyet.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(summary(out))
    return 0


def _gpt_ask(p: str) -> dict:
    import ai_image as AI
    m = re.search(r"\{.*\}", AI.codex_text(p + "\n\nChỉ in ra JSON hợp lệ, không thêm chữ nào khác."), re.S)
    return json.loads(m.group(0)) if m else {}


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
