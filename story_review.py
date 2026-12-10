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
ROUNDS = 5
GATE_LOW = 0.2   # 10/12: hơn 20% câu dưới PASS sau khi sửa = khung CHƯA ĐẠT, báo to trong tin nháp (NVIDIA 10/12: 121/129 câu dưới 8 vẫn báo như thường)
PER_SHEET = 6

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
  + Có nhân vật trong scene mà thiếu nhãn tên phía trên để người xem nhận biết: tối đa 6, phải thêm nhãn tên nhân vật.
  + Nhân vật bị mất đầu, cắt mất mặt, hoặc hình lỗi giải phẫu: tối đa 2 điểm (bắt buộc vẽ lại hoặc đổi ngay).
  + Ghép icon rời rạc vô hồn thay vì cảnh hành động thật (nhắc bữa ăn mà không có nhân vật ngồi ăn, nhắc hẹn hò/xa xỉ mà không có cảnh hẹn hò/penguin nữ thật): tối đa 4 điểm.
  + Dùng nhầm biểu đồ đầu tư đi xuống (candles_down) cho cảnh tiêu xài hết tiền/cháy túi: tối đa 4 điểm (phải dùng ví rỗng, heo vỡ, tiền bay).
  + Đoạn mở đầu/chào kênh dùng phông news_desk bảng trắng trống trơn ("Kênh tiền dễ hiểu") thiếu sức hút: tối đa 4 điểm.
  + Cảnh đời thực (phòng trọ, nhà ở, quán ăn, đường phố, nhà máy) mà dùng phông biểu đồ xanh/trừu tượng (waves, market_bg...): tối đa 4 điểm (phải đổi sang phông bối cảnh đời thực).
  + Cảnh dựng và câu đang đọc CHẢ LIÊN QUAN GÌ VỚI NHAU (sai nhân vật, sai địa điểm, sai tình huống so với kịch bản): tối đa 3 điểm, ép bot đạo diễn sửa lại đúng bối cảnh và hành động.
  Chấm như người xem lần đầu: tắt tiếng mà vẫn hiểu câu đang nói gì thì mới từ 8 điểm.
- GIÁ TRỊ (Trọng 04/12, không tính vào điểm): mỗi khung ghi "value": "high" nếu người xem cần đọc kịp (thẻ số, so sánh, ý chính),
  "low" nếu chỉ minh hoạ phụ hoặc nhắc lại ý khung trước đã có, "none" nếu không thêm gì (vd nhãn chép lại điều vừa nói, cảnh trùng ý
  với thẻ số ngay trước). Máy giữ khung high ít nhất 4 giây, khung low lướt 2,5 giây, khung none bị bỏ.
{no_logo}Từ {pass_} điểm là đạt. Khung dưới {pass_}: ghi "issue" (sai gì, cụ thể) và "fix" (nên đặt hình gì: người, vật, logo/<MÃ>, nhãn chữ gì).
Nếu bộ tranh thiếu hẳn món cần (người, vật cụ thể), ghi vào "need" để máy vẽ thêm.

Chỉ in ra JSON: {{"frames": [{{"k": 1, "score": 8, "value": "high", "issue": "", "fix": ""}}], "need": [{{"id": "buffett_wife", "kind": "person|prop", "vi": "...", "en": "..."}}]}}
Phải đủ {n} khung."""


def log(*a):
    print(*a, flush=True)


def _fixed(sh: dict) -> bool:
    """Cú hình máy tự đặt (thẻ chương, màn đăng ký kênh): không chấm, không sửa."""
    return bool(sh.get("_fixed")) or sh.get("kind") == "subscribe"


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
        for step in range(len(keys)):
            key = keys[(key_idx + step) % len(keys)]
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={key}"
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
                    ok = True
                    break
                last_err = f"không trả JSON: {txt[:120]}"
            except Exception as ex:
                last_err = str(ex)[:150]
        if not ok:
            raise RuntimeError(f"Gemini Vision (lô {start // 3 + 1}): {last_err}")
    return {"frames": all_frames, "need": all_need}


def _look(prompt: str, files: list[Path]) -> dict:
    """Mô hình có mắt chấm ảnh: Claude -> Codex GPT -> Gemini Vision. Trả JSON."""
    errs = []
    if os.getenv("STORY_ASK") != "gpt" and shutil.which("claude"):
        try:
            import preflight as PF
            return PF._claude(prompt, len(files))
        except Exception as ex:
            errs.append(f"Claude: {str(ex)[:200]}")
    if shutil.which("codex"):
        work = Path(tempfile.mkdtemp(prefix="codex-look-"))
        last = work / "last.txt"
        args = ["codex", "exec", "--skip-git-repo-check", "-c", 'approval_policy="never"', "-s", "read-only", "-C", str(work), "-o", str(last)]
        for f in files:
            args += ["-i", str(f)]
        r = subprocess.run(args + ["--", prompt + "\n\nCác tờ duyệt đã đính kèm sẵn bằng cờ -i, KHÔNG gọi tool đọc file. Chỉ in ra JSON hợp lệ."],
                           capture_output=True, text=True, timeout=1200, stdin=subprocess.DEVNULL)
        txt = last.read_text(encoding="utf-8") if last.exists() else r.stdout
        m = re.search(r"\{.*\}", txt or "", re.S)
        if m:
            return json.loads(m.group(0))
        errs.append(f"GPT: {(txt or r.stderr)[:200]}")
    try:
        return _gemini_look(prompt, files)
    except Exception as ex:
        errs.append(str(ex)[:200])
    raise RuntimeError("không có mô hình chấm ảnh: " + "; ".join(errs))


def score(story: dict, size: tuple[int, int], work: Path, only: set[int] | None = None) -> tuple[list[dict], list[dict]]:
    """Chấm các khung (chỉ các câu trong only nếu có). Trả (khung kèm điểm, món cần vẽ)."""
    wide = size[0] > size[1]
    items = _stills(story, size, work, only)
    if not items:
        return [], []
    sheets = _sheets(items, work, wide)
    frames = "\n".join(f"#{x['k']}: câu \"{story['lines'][x['line']]['text']}\" | đặt: "
                       f"{_what(story['lines'][x['line']]['shots'][x['shot']])}" for x in items)
    import story_bot as SB
    import project_logos as PL
    said = " ".join(ln["text"] for ln in story["lines"])
    none = list(SB.MISSING_LOGOS) + [t for t, _, _ in PL.mentions(said) if t in PL.NO_LOGO and t not in SB.MISSING_LOGOS]
    no_logo = (f"- Các tên sau KHÔNG có logo: {', '.join(none)}. Không trừ điểm vì thiếu logo, "
               "miễn tên được ghi rõ bằng chữ.\n") if none else ""
    prompt = PROMPT.format(per=PER_SHEET, no_logo=no_logo, files="\n".join(str(f.resolve()) for f in sheets), frames=frames,
                           pass_=PASS, n=len(items))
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
        v = str(f.get("value") or "").lower()
        if v in ("high", "low", "none"):   # ghi mức giá trị vào cú hình: lúc dựng máy giữ lâu, lướt nhanh hoặc bỏ theo đó
            story["lines"][x["line"]]["shots"][x["shot"]]["value"] = v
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
            seen[aid] = seen.get(aid, 0) + 1
            if seen[aid] > 3:
                over.append(aid)
        if over:
            x["score"] = min(x["score"], 5.0)
            msg = f"Ảnh {', '.join(over)} lặp quá 3 lần trong video"
            x["issue"] = (x["issue"] + "; " + msg).strip("; ")
            x["fix"] = (x["fix"] + "; đổi sang ảnh/phông khác khớp kịch bản").strip("; ")
    return items, [n for n in res.get("need") or [] if isinstance(n, dict)]


def _line_score(items: list[dict], li: int) -> float:
    s = [x["score"] for x in items if x["line"] == li]
    return min(s) if s else 10.0


def _redo(plan: dict, story: dict, bad: list[int], items: list[dict], need: list[dict], wide: bool) -> dict[int, dict]:
    """Đạo diễn làm lại đúng các câu bad theo góp ý. Trả {chỉ số câu: câu mới}."""
    import story_bot as SB
    if need:
        SB.draw_wanted(need, wide=wide)
    notes = []
    for n, li in enumerate(bad, 1):
        ln = story["lines"][li]
        for x in items:
            if x["line"] == li and x["score"] < PASS:
                notes.append(f"Câu {n}, cú hình cũ \"{_what(ln['shots'][x['shot']])}\" bị chấm {x['score']:.0f}/10: "
                             f"{x['issue']} Nên: {x['fix']}")
    extra = ("BIÊN TẬP VIÊN HÌNH CHẤM CÁC CÂU NÀY CHƯA ĐẠT, làm lại hình cho đúng nghĩa từng câu:\n" + "\n".join(notes)
             + "\nGiữ nguyên các cú hình đã đúng nghĩa, thay các cú bị chấm thấp.")
    new = SB.direct(plan, lines=[story["lines"][li]["text"] for li in bad], wide=wide, cta=False, extra=extra,
                    title=story.get("title") or plan.get("title", ""))
    out = {}
    for li, nl in zip(bad, new["lines"]):
        old = story["lines"][li]
        keep = [sh for sh in old["shots"] if _fixed(sh)]
        shots = keep + (nl.get("shots") or [])
        if keep and len(shots) > len(keep) and not shots[len(keep)].get("at"):   # cú sau thẻ chương phải có mốc chữ
            ws = old["text"].split()
            k = min(max(2, len(ws) // 3), max(0, len(ws) - 2))
            shots[len(keep)]["at"] = " ".join(ws[k:k + 2])
        out[li] = {**old, "shots": shots, **({"cameo": nl["cameo"]} if nl.get("cameo") else {})}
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
        log(f"   ! bot chấm khung lỗi ({str(ex)[:300]}), dựng tiếp bản đạo diễn")
        story["review"] = {"error": str(ex)[:300]}
        return story
    if not items:
        return story
    first = sum(x["score"] for x in items) / len(items)
    log(f"   Chấm khung vòng 0: {len(items)} khung, trung bình {first:.1f}, dưới {PASS}: {sum(x['score'] < PASS for x in items)}")
    best = {li: _line_score(items, li) for li in {x["line"] for x in items}}
    history = [{"round": 0, "avg": round(first, 2), "low": [{"k": x["k"], "score": x["score"], "issue": x["issue"]}
                                                          for x in items if x["score"] < PASS]}]
    for rnd in range(1, ROUNDS + 1):
        bad = sorted(li for li, sc in best.items() if sc < PASS)
        if not bad:
            break
        try:
            fixed = _redo(plan, story, bad, items, need, wide)
            trial = json.loads(json.dumps(story))
            for li, ln in fixed.items():
                trial["lines"][li] = ln
            err, miss = S.check(trial, S.load_kit(), D.load_cast())
            if err or miss:
                import story_bot as SB
                trial, _ = SB._clean(trial)
            items2, need = score(trial, size, work / f"v{rnd}", only=set(bad))
        except Exception as ex:
            log(f"   ! vòng sửa {rnd} lỗi ({str(ex)[:300]}), giữ bản trước")
            history.append({"round": rnd, "error": str(ex)[:200]})
            break
        better, took = 0, set()
        for li in bad:
            sc = _line_score(items2, li)
            if sc > best[li]:   # chỉ nhận câu làm lại tốt hơn
                story["lines"][li] = trial["lines"][li]
                best[li] = sc
                better += 1
                took.add(li)
        # câu không nhận bản làm lại thì giữ lời chấm của hình cũ (lời chấm bản mới trỏ sai số thứ tự cú hình: lỗi 05/12)
        items = [x for x in items if x["line"] not in took] + [x for x in items2 if x["line"] in took]
        log(f"   Chấm khung vòng {rnd}: làm lại {len(bad)} câu, tốt hơn {better}, "
            f"còn dưới {PASS}: {sum(1 for v in best.values() if v < PASS)} câu")
        history.append({"round": rnd, "redo": len(bad), "better": better,
                        "low": [{"k": x["k"], "score": x["score"], "issue": x["issue"]} for x in items2 if x["score"] < PASS]})
    story["review"] = {"pass": PASS, "lines": len(best), "low_lines": sum(1 for v in best.values() if v < PASS),
                       "min": min(best.values()), "history": history}
    ok, why = gate(story)
    story["review"]["gate"] = "ĐẠT" if ok else "CHƯA ĐẠT"
    if not ok:
        log(f"   ⛔ {why}")
    story["audience_review"] = audience_review(plan, story)
    return story


def audience_review(plan: dict, story: dict) -> dict:
    """Bot đóng vai khán giả khó tính chấm tổng thể video: nhân vật ngoài luồng, nhãn tên, chống lặp và mức độ đọng giá trị."""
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
    score = 10.0 - min(4.0, len(off_script) * 0.8) - min(3.0, len(repeats) * 0.5)
    return {"score": round(max(1.0, score), 1), "off_script": len(off_script), "repeats": len(repeats), "issues": issues}


def gate(story: dict) -> tuple[bool, str]:
    """Khung có đủ chuẩn để Trọng duyệt nháp không. Không chặn dựng (nháp free), chỉ báo to để không ai đề nghị "duyệt nháp" mò."""
    rv = story.get("review") or {}
    if not rv or rv.get("error"):
        return False, "KHUNG CHƯA ĐƯỢC CHẤM (bot chấm khung không chạy): xem kỹ từng khung trước khi duyệt"
    n, low = rv.get("lines") or 0, rv.get("low_lines") or 0
    errs = [h["error"] for h in rv.get("history") or [] if h.get("error")]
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
    ar = story.get("audience_review") or {}
    ar_txt = f". Khán giả khó tính: {ar.get('score', '?')}/10" + (f" ({'; '.join(ar['issues'])})" if ar.get("issues") else " (đạt)")
    done = [x for x in h[1:] if not x.get("error")]
    err = next((x["error"] for x in h[1:] if x.get("error")), "")
    ok, why = gate(story)
    head = "" if ok else f"⛔ {why}. "
    return (f"{head}Bot chấm khung: vòng đầu trung bình {h[0]['avg']}/10, sửa {len(done)} vòng"
            + (f" (dừng vì lỗi: {err[:80]})" if err else "")
            + f", còn {rv['low_lines']}/{rv['lines']} câu dưới {rv['pass']} điểm{drawn}{miss}{ar_txt}")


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
