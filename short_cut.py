"""Cắt Short 9:16 THẲNG từ video dài đã dựng (Trọng 12/12): không đọc giọng lại, không dựng lại.

Cách làm đã dùng cho 15 Short Buffett (12/12). Luật Short của Trọng: xem QUY-TRINH-CHUNG.md Bước 7.

4 lệnh, chạy lần lượt:

  1) Dò mốc từng câu trong video dài (theo chỗ nghỉ giọng):
     python short_cut.py align --video long.mp4 --lines drafts/<ten>-approved/hinh-long.json --out work/align.json
  2) Thanh logo kênh (avatar phù thuỷ + chữ Smart Penguin Insights), chỉ cần làm 1 lần:
     python short_cut.py brand --out work/brand.png
  3) Cắt Short theo file kế hoạch (chọn đoạn câu nào, tiêu đề, PHẦN 1/2/3...):
     python short_cut.py cut --video long.mp4 --align work/align.json --plan scripts/short-cuts/<tag>.json \\
         --brand work/brand.png --out out/shorts [--only 1,3]
  4) Ảnh bìa Short (chữ hook trên, khung hình giữa, nhãn đỏ + logo dưới):
     python short_cut.py cover --plan scripts/short-cuts/<tag>.json --shorts out/shorts --brand work/brand.png \\
         --video long.mp4 --out out/covers [--only 1,3]
     Chọn khung đẹp cho ảnh bìa: python short_cut.py sheet --shorts out/shorts --prefix <prefix> --n 3 --out out/sheet03.jpg

Chọn đoạn (Trọng 22/12): chất lượng hơn số lượng, chỉ cắt đoạn tự đứng được, trọn ý, có cú bất ngờ hoặc con số đắt;
phân vân thì không cắt (QUY-TRINH-CHUNG Bước 7).
File kế hoạch mẫu (15 Short Buffett): scripts/short-cuts/warren-buffett-1212.json.
Cần ffmpeg, ffprobe, Pillow. Chạy được trên Mac lẫn GitHub Actions.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent
FONTS = ROOT / "fonts"
W, H = 1080, 1920

# Bố cục khung Short (Trọng 12/12): phụ đề ở TRÊN, logo kênh ngay DƯỚI phụ đề, cả cụm nhích lên khỏi vùng nút của app.
SUB_WRAP_W = 1080 - 140   # bề ngang 1 dòng phụ đề của Short (khung 1080, MarginL 70 + MarginR 70)
# Trọng 26/12 ("bạn chỉ cắt sơ sài mà chưa tính đến hiển thị thực tế"): mọi chữ, logo của Short phải nằm ngoài vùng app che
# (phone_preview.UNSAFE: đỉnh 0..170, đáy từ 1490, cột nút phải x từ 930 khi y 860..1760). Bản trước: logo 1528 nằm dưới
# tên kênh của app, nhãn phần 150 nằm dưới thanh tìm kiếm, dòng "XEM PHẦN 2" nằm dưới chú thích, phụ đề dài chạm cột nút.
SUB_MARGIN_V = 1180   # mép trên dòng phụ đề Short (1 dòng 1180..1275, 2 dòng đến khoảng 1370), vẫn trên logo
SHORT_SUB_LR = 150    # lề trái, phải phụ đề Short: dòng rộng tối đa 780 (x 150..930), không chạm cột nút bên phải
SHORT_WRAP_W = 1080 - 2 * SHORT_SUB_LR
SHORT_SUB_SIZE = 72   # cỡ chữ phụ đề Short (Trọng 25/12, trước 64). Video dài giữ 64.
SUB_HL = "&H003CC9FF&"   # màu vàng cam tô con số trong phụ đề Short (cùng màu tiêu đề)
BRAND_Y = 1400        # mép trên thanh logo (1400..1464): dưới phụ đề, trên vùng tên kênh, chú thích của app (từ 1490)
NEXT_Y = 1040        # mép trên dòng "XEM PHẦN 2", 3,5 giây cuối: ngay trên phụ đề (đáy khung bị chú thích của app che)
PART_Y = 190         # mép trên nhãn "PHẦN 1/2": ngay dưới thanh tìm kiếm, tab của app
TITLE_Y = 262        # mép trên tiêu đề Short
FG_Y = 560            # khung hình 4:3 sắc nét đặt giữa, cao 810
FG_169_H = 608        # khung hình 16:9 đủ chiều ngang (không cắt hai mép), cao 608
FG_169_Y = 540        # dưới tiêu đề 2 dòng (đến khoảng 480), trên phụ đề (1180): 540..1148
# Bố cục "fill" (Trọng 25/12, đề xuất 1 "hình lấp đầy khung dọc"): khung hình chiếm 70% chiều cao (1080x1350, y 330 đến 1680).
# Từng cảnh tự chọn: cảnh có nhân vật thì cắt dọc quanh nhân vật + chữ trên hình (theo rig-spec.json); cảnh bảng chữ,
# cảnh rộng không cắt được thì đặt trọn khung 16:9 giữa vùng đó trên nền mờ. Cần rig-spec.json (video bảng tay).
FILL_W, FILL_H, FILL_Y = 1080, 1350, 330
PRE, POST = 0.12, 0.30   # lấy hụt trước câu đầu và dư sau câu cuối (giây)


def short_ass_head() -> list[str]:
    """Đầu tệp ASS của Short: kiểu tiêu đề, phụ đề, nhãn phần, dòng xem phần sau. Cắt Short và xem thử điện thoại dùng chung."""
    return ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "WrapStyle: 0", "",
            "[V4+ Styles]",
            "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
            f"Style: Title,Anton,96,&H003CC9FF,&H00FFFFFF,&H00261A12,&H80000000,0,0,0,0,100,100,1,0,1,7,3,8,70,70,{TITLE_Y},1",
            sub_style(SUB_MARGIN_V, SHORT_SUB_SIZE, SHORT_SUB_LR),
            f"Style: Part,Be Vietnam Pro ExtraBold,46,&H00261A12,&H00FFFFFF,&H003CC9FF,&H003CC9FF,1,0,0,0,100,100,1,0,3,10,0,8,60,60,{PART_Y},1",
            f"Style: Next,Be Vietnam Pro ExtraBold,54,&H00261A12,&H00FFFFFF,&H003CC9FF,&H003CC9FF,1,0,0,0,100,100,0,0,3,14,0,8,{SHORT_SUB_LR},{SHORT_SUB_LR},{NEXT_Y},1",
            "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]


def short_layout_boxes(brand_w: int = 560, sub_lines: int = 2) -> dict[str, tuple]:
    """Vị trí (x0, y0, x1, y1) các phần chữ, logo của Short trên khung 1080x1920, để phone_preview.safe_issues tự kiểm."""
    sub_h = round(SHORT_SUB_SIZE * 1.3) * sub_lines
    return {"nhãn phần": (300, PART_Y, 780, PART_Y + 62),
            "tiêu đề": (70, TITLE_Y, 1010, TITLE_Y + 2 * 110),
            "dòng xem phần sau": (SHORT_SUB_LR, NEXT_Y, 1080 - SHORT_SUB_LR, NEXT_Y + 84),
            "phụ đề": (SHORT_SUB_LR, SUB_MARGIN_V, 1080 - SHORT_SUB_LR, SUB_MARGIN_V + sub_h),
            "logo kênh": ((1080 - brand_w) // 2, BRAND_Y, (1080 + brand_w) // 2, BRAND_Y + 64)}


def _fg_geom(aspect: str = "4:3") -> tuple[int, int]:
    """Trả về (y, h) của khung hình sắc nét trên nền 1080x1920."""
    if aspect == "fill":
        return (FILL_Y, FILL_H)
    return (FG_169_Y, FG_169_H) if aspect == "16:9" else (FG_Y, 810)


# ---------------------------------------------------------------- 1) dò mốc câu

def _media_dur(path: Path) -> float:
    out = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)])
    return float(out)


def _silences(video: Path, noise: str, min_d: float) -> list[tuple[float, float]]:
    """Các đoạn im lặng (bắt đầu, kết thúc) theo ffmpeg silencedetect."""
    p = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", str(video), "-vn",
                        "-af", f"silencedetect=noise={noise}:d={min_d}", "-f", "null", "-"],
                       capture_output=True, text=True)
    out, start = [], None
    for ln in p.stderr.splitlines():
        m = re.search(r"silence_start: ([\d.]+)", ln)
        if m:
            start = float(m.group(1))
        m = re.search(r"silence_end: ([\d.]+)", ln)
        if m and start is not None:
            out.append((start, float(m.group(1)))); start = None
    return out


def _scene_cuts(video: Path, thresh: float) -> list[float]:
    """Mốc chuyển cảnh trong hình: câu mới hay bắt đầu đúng lúc đổi cảnh, dùng làm gợi ý thêm."""
    p = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", str(video), "-an",
                        "-vf", f"scale=320:-2,select='gt(scene,{thresh})',showinfo", "-f", "null", "-"],
                       capture_output=True, text=True)
    return [float(m.group(1)) for m in re.finditer(r"pts_time:([\d.]+)", p.stderr)]


def load_lines(path: Path) -> list[str]:
    """Nhận hinh-long.json ({"lines": [{"text"}]}), danh sách chuỗi, hoặc danh sách {"text"}."""
    d = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(d, dict):
        d = d.get("lines") or d.get("script") or []
    return [x["text"] if isinstance(x, dict) else str(x) for x in d]


def align(lines: list[str], silences: list[tuple[float, float]], cuts: list[float], audio_end: float,
          rate: float = 3.75, anchors: dict[int, float] | None = None) -> list[dict]:
    """Gán mỗi câu vào 1 khoảng giữa 2 chỗ nghỉ giọng, bằng quy hoạch động.

    Câu dài ước theo số chữ / rate (chữ mỗi giây). Chi phí: lệch so với thời lượng ước (bình phương log),
    thưởng chỗ nghỉ dài, thưởng thêm khi chỗ bắt đầu câu sau trùng mốc chuyển cảnh.
    anchors: {số câu: giây bắt đầu biết chắc} để ép khớp khi máy dò lệch.
    """
    anchors = anchors or {}
    w = [max(1, len(re.findall(r"\w+", x))) for x in lines]
    n = len(lines)
    m: list[tuple[float, float]] = []
    for a, b in silences:   # gộp các chỗ nghỉ dính nhau
        if m and a - m[-1][1] < 0.05:
            m[-1] = (m[-1][0], b)
        else:
            m.append((a, b))
    cand = [(0.0, 1.0, 0.0)] + [(b, b - a, a) for a, b in m]   # (giây bắt đầu nói, độ dài nghỉ, giây bắt đầu nghỉ)
    M = len(cand)

    def nearcut(t: float) -> float:
        return min((abs(t - c) for c in cuts), default=99.0)

    INF = 1e18
    best = [[INF] * M for _ in range(n + 1)]
    back = [[-1] * M for _ in range(n + 1)]
    best[0][0] = 0
    for i in range(n):   # câu i bắt đầu ở cand k, câu sau bắt đầu ở cand j
        e = w[i] / rate
        for k in range(M):
            if best[i][k] >= INF:
                continue
            tk = cand[k][0]
            for j in range(k + 1, M):
                tj, pl, ps = cand[j]
                dur = ps - tk
                if dur < 0.35 * e:
                    continue
                if dur > 2.2 * e + 1:
                    break
                if i + 1 in anchors and not (anchors[i + 1] - 1.0 <= tj <= anchors[i + 1] + 2.0):
                    continue
                c = best[i][k] + 6 * math.log(dur / e) ** 2 - 2.0 * min(pl, 0.9)
                if i + 1 < n and nearcut(tj) < 0.25:
                    c -= 0.6
                if c < best[i + 1][j]:
                    best[i + 1][j] = c; back[i + 1][j] = k
    # câu cuối kết thúc ở 1 chỗ nghỉ gần cuối tiếng (10 giây cuối, chừa đoạn kết nhạc)
    j = min(range(M), key=lambda j: best[n][j] + (0 if cand[j][2] > audio_end - 10 else 1e6))
    if best[n][j] >= 1e6:
        raise SystemExit("Không khớp được kịch bản với video: kiểm tra --lines đúng video chưa, hoặc thử --rate khác (3.5 đến 4.2).")
    seq = [j]
    for i in range(n, 0, -1):
        seq.append(back[i][seq[-1]])
    seq = seq[::-1]
    starts = [cand[k][0] for k in seq[:-1]]
    ends = [cand[k][2] for k in seq[1:]]
    out = [{"i": i, "start": round(starts[i], 2), "end": round(ends[i], 2), "text": lines[i]} for i in range(n)]
    dev = [(o["end"] - o["start"]) / (w[o["i"]] / rate) for o in out]
    print(f"khớp {n} câu, tỉ lệ thời lượng thật / ước: thấp nhất {min(dev):.2f}, cao nhất {max(dev):.2f}")
    return out


def from_spec(shots: list[dict], silences: list[tuple[float, float]], audio_end: float) -> list[dict]:
    """Video dài dựng theo bảng phân cảnh tay (board_long, khuôn RigTest): rig-spec.json đã có mốc từng cảnh theo
    giọng thật (Whisper nghe lại), mỗi cảnh 1 đoạn lời. Lấy thẳng mốc đó, rồi khớp mép vào chỗ nghỉ giọng gần nhất
    để không cắt dính chữ. Một câu dài có thể nằm ở 2 cảnh: chọn khoảng sao cho cảnh cuối kết thúc bằng dấu câu."""
    units = [s for s in shots if str(s.get("line", "")).strip()]
    out = []
    for i, s in enumerate(units):
        st = float(s["start"])
        nxt = min(audio_end, st + float(s["dur"]))   # hết cảnh này (cảnh sau có thể là thẻ không lời)
        # đầu: chỗ hết nghỉ gần mốc cảnh (giọng bắt đầu); cuối: chỗ bắt đầu nghỉ NGAY trước đoạn sau.
        # Không lấy chỗ nghỉ xa hơn 1,2 giây trước đoạn sau: đó thường là chỗ lấy hơi giữa câu, cắt ở đó sẽ mất chữ.
        b = [e for _a, e in silences if st - 0.4 <= e <= st + 0.3]
        if b:
            st = min(b, key=lambda e: abs(e - st))
        a_ = [a for a, _e in silences if max(st + 0.3, nxt - 1.2) < a <= nxt + 0.15]
        en = max(a_) if a_ else nxt
        out.append({"i": i, "start": round(st, 2), "end": round(en, 2), "text": " ".join(str(s["line"]).split())})
    return out


def cmd_align(a):
    video = Path(a.video)
    if a.spec:
        shots = json.loads(Path(a.spec).read_text(encoding="utf-8"))["shots"]
        need = 0.8 * sum(1 for s in shots if str(s.get("line", "")).strip())
        # video kiểu mới có nhạc nền dưới giọng: chỗ nghỉ không im hẳn, nên nâng ngưỡng dần tới khi thấy đủ chỗ nghỉ
        for noise in ([a.noise] if a.noise else ["-35dB", "-30dB", "-26dB", "-23dB", "-21dB", "-19dB"]):
            sil = _silences(video, noise, a.min_silence)
            if len(sil) >= need:
                break
        print(f"ngưỡng im lặng {noise}: {len(sil)} chỗ nghỉ")
        res = from_spec(shots, sil, _media_dur(video))
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(json.dumps(res, ensure_ascii=False, indent=0), encoding="utf-8")
        print(f"{len(res)} đoạn lời lấy từ bảng phân cảnh, {len(sil)} chỗ nghỉ, ghi {a.out}")
        return
    if not a.lines:
        raise SystemExit("Cần --spec (video dựng theo bảng phân cảnh tay) hoặc --lines (lời đã duyệt)")
    lines = load_lines(Path(a.lines))
    sil = _silences(video, a.noise or "-35dB", a.min_silence)
    cuts = [] if a.no_cuts else _scene_cuts(video, a.scene)
    anchors = {int(k): float(v) for k, v in (x.split("=") for x in a.anchor)} if a.anchor else {}
    res = align(lines, sil, cuts, _media_dur(video), a.rate, anchors)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(res, ensure_ascii=False, indent=0), encoding="utf-8")
    print(f"{len(sil)} chỗ nghỉ, {len(cuts)} mốc chuyển cảnh, ghi {a.out}")


# ---------------------------------------------------------------- 2) logo kênh

INK, GOLD = (28, 26, 46), (255, 201, 60)


def avatar_disc(D: int, av_path: Path) -> Image.Image:
    """Huy hiệu tròn như avatar_disc của branding/make_intro_phu_thuy_B.py: viền mực + viền vàng, nền xanh nhạt."""
    av = Image.open(av_path).convert("RGBA")
    S = 4 * D
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((0, 0, S, S), fill=INK)
    g = int(S * 0.035); d.ellipse((g, g, S - g, S - g), fill=GOLD)
    g2 = int(S * 0.085); d.ellipse((g2, g2, S - g2, S - g2), fill=INK)
    g3 = int(S * 0.10); d.ellipse((g3, g3, S - g3, S - g3), fill=(214, 230, 255))
    inner = S - 2 * g3
    a = av.resize((int(inner * 1.08), int(inner * 1.08)), Image.LANCZOS)
    mask = Image.new("L", (S, S), 0); ImageDraw.Draw(mask).ellipse((g3, g3, S - g3, S - g3), fill=255)
    layer = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    layer.paste(a, (g3 - int(inner * 0.04), g3 + int(inner * 0.02)), a)
    layer.putalpha(Image.composite(layer.getchannel("A"), Image.new("L", (S, S), 0), mask))
    im.alpha_composite(layer)
    return im.resize((D, D), Image.LANCZOS)


def make_brand(out: Path, avatar: Path, name: str = "Smart Penguin Insights") -> Path:
    D = 64
    font = ImageFont.truetype(str(FONTS / "BeVietnamPro-ExtraBold.ttf"), 42)
    tw = int(font.getlength(name)) + 12
    im = Image.new("RGBA", (D + 14 + tw + 6, D), (0, 0, 0, 0))
    im.alpha_composite(avatar_disc(D, avatar), (0, 0))
    ImageDraw.Draw(im).text((D + 14, D // 2), name, font=font, fill=(255, 255, 255, 255), anchor="lm",
                            stroke_width=5, stroke_fill=INK)
    out.parent.mkdir(parents=True, exist_ok=True)
    im.save(out)
    return out


def cmd_brand(a):
    print(make_brand(Path(a.out), Path(a.avatar), a.name), "ok")


# ---------------------------------------------------------------- 3) cắt Short

_SF = None


_SFS: dict = {}


def _sub_font(size: int = 64):
    if size not in _SFS:
        _SFS[size] = ImageFont.truetype(str(FONTS / "BeVietnamPro-ExtraBold.ttf"), size)
    return _SFS[size]


# Trọng 19/12 (video Anthropic: phụ đề "lúc đó là VP of Safety &" bị cắt giữa ý): cụm phụ đề không được kết thúc
# bằng từ nối / giới từ / ký hiệu treo, vì người xem đọc thấy câu cụt. Từ treo được đẩy sang đầu cụm sau.
DANGLING = {"&", "+", "-", "=", "và", "của", "là", "thì", "mà", "với", "cho", "để", "những", "các", "một", "hay", "hoặc",
            "nhưng", "rằng", "nếu", "khi", "từ", "ở", "tại", "vào", "lúc", "về", "theo", "trong", "bởi", "do", "vì",
            "tới", "đến", "bằng", "như", "giữa", "qua", "sang", "gồm", "trên", "dưới", "sau", "trước",
            "the", "of", "and", "a", "an", "to", "in", "for", "with", "on", "at", "or", "by", "from"}


def _dangles(w: str) -> bool:
    """Từ cuối cụm còn treo (không có dấu câu khép lại và thuộc nhóm từ nối)."""
    return not re.search(r"[,.:;?!)\]\"']$", w) and w.lower() in DANGLING


def _is_unit(w: str) -> bool:
    return re.sub(r"[,.:;?!]+$", "", w).lower() in _NUM_UNITS


def _num_tail(c: list[str]) -> bool:
    """Cụm kết thúc bằng con số (có thể kèm 1, 2 đơn vị) và chưa khép bằng dấu câu."""
    if not c or re.search(r"[,.:;?!]$", c[-1]):
        return False
    for back in range(1, min(3, len(c)) + 1):
        w = c[-back]
        if re.search(r"\d", w):
            return all(_is_unit(x) for x in c[len(c) - back + 1:])
        if not _is_unit(w):
            return False
    return False


def _num_unit(a, b: str) -> bool:
    """Trọng 25/12: không tách con số khỏi đơn vị của nó ("150 tỷ | đô" thành 2 cụm khó đọc). a: từ hoặc cụm trước."""
    return _num_tail(a if isinstance(a, list) else [a]) and _is_unit(b)


def _fix_dangling(out: list[list[str]]) -> list[list[str]]:
    for i in range(len(out) - 1):
        while len(out[i]) > 1 and _dangles(out[i][-1]):
            out[i + 1].insert(0, out[i].pop())
        while out[i] and out[i + 1] and len(out[i + 1]) > 1 and _num_unit(out[i], out[i + 1][0]):
            out[i].append(out[i + 1].pop(0))
    return [c for c in out if c]


def _split_point(c: list[str], size: int = 64) -> int:
    """Chỗ tách cụm dài: 2 nửa cân bề ngang, ưu tiên ngay sau dấu câu, nửa trái không kết thúc bằng từ treo."""
    best, best_k = None, len(c) // 2
    for k in range(1, len(c)):
        if _dangles(c[k - 1]) or _num_unit(c[:k], c[k]):
            continue
        wl = _sub_font(size).getlength(" ".join(c[:k])); wr = _sub_font(size).getlength(" ".join(c[k:]))
        score = abs(wl - wr) - (250 if re.search(r"[,.:;?!]$", c[k - 1]) else 0)
        if best is None or score < best:
            best, best_k = score, k
    return best_k


def chunks(text: str, n: int = 7, size: int = 64, wrap: int = 0) -> list[str]:
    """Chia câu thành các cụm phụ đề, mỗi cụm 1 hàng (dài quá thì tách đôi, để phụ đề không đè logo bên dưới).
    Short và video dài dùng chung. Không cụm nào kết thúc bằng từ treo (DANGLING). wrap: bề ngang tối đa 1 dòng (0 = SUB_WRAP_W)."""
    wrap = wrap or SUB_WRAP_W
    out, cur = [], []
    for w in text.split():
        cur.append(w)
        if len(cur) >= n or (len(cur) >= 4 and re.search(r"[,.:;?!]$", w)):
            out.append(cur); cur = []
    if cur:
        if out and len(cur) <= 2:
            out[-1] += cur
        else:
            out.append(cur)
    out = _fix_dangling(out)
    res = []

    def fit(c: list[str]):
        # Trọng 19/12: cụm phải vừa ĐÚNG 1 dòng (bề ngang dòng của Short, 940 trên khung 1080). Trước đây ngưỡng 1350
        # lớn hơn bề ngang dòng nên libass tự gãy thành 2 dòng: Short đè logo, video dài đè số/nhãn trên hình.
        if len(c) >= 2 and _sub_font(size).getlength(" ".join(c)) + 12 > wrap:
            k = _split_point(c, size); fit(c[:k]); fit(c[k:])
        else:
            res.append(" ".join(c))
    for c in out:
        fit(c)
    return res


def sub_style(margin_v: int, size: int = 64, lr: int = 70) -> str:
    """Kiểu phụ đề (Trọng 12/12). Trọng 19/12: video dài dùng dòng này, chỉ khác MarginV vì khung 16:9 thấp hơn khung dọc.
    Trọng 25/12: Short dùng cỡ SHORT_SUB_SIZE (to hơn), viền dày theo cỡ; video dài giữ 64."""
    ol = max(6, round(size * 6 / 64))
    return (f"Style: Sub,Be Vietnam Pro ExtraBold,{size},&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,{ol},2,8,"
            f"{lr},{lr},{margin_v},1")


_NUM_UNITS = {"đô", "đồng", "tỷ", "triệu", "nghìn", "ngàn", "lần", "tuổi", "năm", "tháng", "tuần", "ngày", "giờ", "phút", "giây",
              "xu", "usd", "%", "phần", "trăm"}


def hl_numbers(text: str) -> str:
    """Trọng 25/12 (đề xuất 3): tô màu con số trong phụ đề Short cho mắt bắt ngay (vd "3,17 đô", "200 tỷ", "96 tuổi").
    Chỉ thêm mã màu ASS, không đổi chữ nên không đổi bề ngang dòng."""
    ws, out, i = text.split(), [], 0
    while i < len(ws):
        w = ws[i]
        if re.search(r"\d", w):
            j = i + 1
            while j < len(ws) and j - i <= 2 and re.sub(r"[,.:;?!]+$", "", ws[j]).lower() in _NUM_UNITS:
                j += 1
            out.append("{\\c" + SUB_HL + "}" + " ".join(ws[i:j]) + "{\\r}"); i = j
        else:
            out.append(w); i += 1
    return " ".join(out)


def line_cues(ls: float, le: float, text: str, size: int = 64, n: int = 7, wrap: int = 0) -> list[tuple[float, float, str]]:
    """Chia 1 câu thành các cụm phụ đề 1 hàng, chia thời gian câu theo số chữ mỗi cụm. Short và video dài dùng chung."""
    cs = chunks(text, n, size, wrap)
    tot = sum(len(c.split()) for c in cs) or 1
    out, t = [], ls
    for c in cs:
        d = (le - ls) * len(c.split()) / tot
        out.append((t, t + d, c)); t += d
    return out


def ts(t: float) -> str:
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def shot_focus(sh: dict, boxes: list[dict], W: float = 1920, H: float = 1080) -> tuple[str, float, float]:
    """Bố cục fill (Trọng 25/12): mỗi cảnh phóng sát nhất có thể mà KHÔNG cắt mất nhân vật, đồ vật, chữ trên hình.
    Trả (cách đặt, tâm x 0..1, bề ngang cửa sổ cắt / bề ngang khung gốc):
      "crop": nội dung gọn trong khung dọc 1080x1350 (cửa sổ cao trọn khung gốc): hình lấp kín vùng 70% màn hình;
      "zoom": nội dung rộng hơn: cắt cửa sổ vừa ôm nội dung (cao trọn khung gốc), phóng lên bề ngang 1080, nền mờ trên dưới;
      "fit":  cảnh video, thẻ chương, hoặc nội dung trải gần hết bề ngang: đặt trọn khung 16:9.
    Dùng toạ độ chars, props, mg trong rig-spec.json (cách bảng tay của board_kit), không đoán từ ảnh."""
    if sh.get("kind") == "video" or sh.get("bg"):
        return ("fit", 0.5, 1.0)
    cw = H * FILL_W / FILL_H
    s0 = float(sh.get("start", 0)); s1 = s0 + float(sh.get("dur", 0))
    spans = []
    for c in sh.get("chars", []) or []:
        cx, w = float(c.get("x", 0.5)) * W, float(c.get("h", 0.8)) * H * 0.7
        spans.append((cx - w / 2, cx + w / 2))
    for pr in sh.get("props", []) or []:
        cx, w = float(pr.get("x", 0.5)) * W, float(pr.get("h", 0.4)) * H * 0.8
        spans.append((cx - w / 2, cx + w / 2))
    for bx in boxes:
        if bx["t0"] < s1 - 0.05 and bx["t1"] > s0 + 0.05:
            spans.append((bx["box"][0], bx["box"][2]))
    if not spans:
        if sh.get("kind") == "board":
            return ("fit", 0.5, 1.0)
        px = (sh.get("push") or {}).get("x")
        return ("crop", float(px) if px is not None else 0.5, cw / W)
    lo, hi = max(0.0, min(a for a, _ in spans)), min(W, max(b for _, b in spans))
    pad = 0.035 * W
    win = max(cw, hi - lo + 2 * pad)
    if win >= 0.95 * W:
        return ("fit", 0.5, 1.0)
    mid = min(W - win / 2, max(win / 2, (lo + hi) / 2))
    return ("crop" if win <= cw * 1.001 else "zoom", mid / W, win / W)


class Cutter:
    """plan: {"prefix", "shorts": [{"slug","title","lines":[[a,b],...],"part","next"}], "trim": {câu: [giây, số chữ bỏ]},
    "video_from": {câu: giây lấy hình}}. Số câu đếm từ 0, theo align.json."""

    def __init__(self, video: Path, align_json: list[dict], plan: dict, brand: Path, out: Path, src_subs: bool = False,
                 spec: dict | None = None):
        self.src, self.A, self.plan, self.brand, self.out = video, align_json, plan, brand, out
        self.spec = spec
        # 23/12: video dài dựng từ 19/12 đã in sẵn phụ đề kiểu Short ở đáy khung 16:9. Cắt Short từ file đó mà in thêm
        # phụ đề Short sẽ ra 2 lớp chữ. Có file video-nosub.mp4 thì cắt từ đó (in phụ đề Short như thường); chỉ có bản
        # đã in phụ đề thì src_subs=True: không in thêm, giữ phụ đề sẵn trong khung (cùng cỡ chữ Short, nằm trên logo).
        self.src_subs = bool(src_subs or plan.get("src_subs", False))
        # câu mở bị cắt chữ đầu cho hook gọn: câu -> (giây bắt đầu mới, số chữ bỏ khỏi phụ đề)
        self.trim = {int(k): (float(v[0]), int(v[1])) for k, v in plan.get("trim", {}).items()}
        # câu đọc trùng màn chuyển chương của video dài: lấy hình từ chỗ khác (câu -> giây bắt đầu hình)
        self.vid = {int(k): float(v) for k, v in plan.get("video_from", {}).items()}
        self.prefix = plan.get("prefix", "short")
        self.aspect = plan.get("aspect", "4:3")
        # Trọng 25/12 (đề xuất 1): plan "v": 2 mặc định bố cục "fill" (hình lấp 70% khung dọc). Cần rig-spec.json để biết
        # nhân vật, chữ nằm đâu trong từng cảnh; video đã in sẵn phụ đề thì không cắt dọc được (sẽ cắt mất phụ đề in sẵn).
        self.layout = plan.get("layout") or ("fill" if int(plan.get("v", 1)) >= 2 else "band")
        if self.layout == "fill" and (self.src_subs or not self.spec):
            why = "video nguồn đã in sẵn phụ đề" if self.src_subs else "không có rig-spec.json"
            print(f"CẢNH BÁO: bố cục fill cần video không phụ đề + rig-spec.json ({why}): dùng khung 16:9 đủ ngang", flush=True)
            self.layout, self.aspect = "band", "16:9"
        if self.layout == "fill":
            self.aspect = "fill"
            self.vw, self.vh = float(self.spec.get("width", 1920)), float(self.spec.get("height", 1080))
            self.boxes = overlay_boxes(self.spec)
        out.mkdir(parents=True, exist_ok=True)

    def ranges_of(self, sh: dict) -> list[tuple[int, int]]:
        """Trọng 25/12 (đề xuất 2, mở bằng câu chốt): "cold_open": [a, b] đưa câu a..b lên đầu Short (2 giây đầu là câu
        gây sốc nhất), rồi mới kể từ đầu; các câu đó được bỏ khỏi chỗ cũ để không nghe 2 lần. Vẫn là giọng gốc."""
        ranges = [tuple(int(x) for x in r) for r in sh["lines"]]
        co = sh.get("cold_open")
        if not co:
            return ranges
        a, b = int(co[0]), int(co[1])
        rest = []
        for x, y in ranges:
            if y < a or x > b:
                rest.append((x, y)); continue
            if x < a:
                rest.append((x, a - 1))
            if y > b:
                rest.append((b + 1, y))
        return [(a, b)] + rest

    # ---- bố cục fill: chia từng đoạn theo cảnh của rig-spec, mỗi cảnh cắt dọc quanh nội dung hoặc đặt trọn khung ----
    def shot_focus(self, sh: dict) -> tuple[str, float, float]:
        return shot_focus(sh, self.boxes, self.vw, self.vh)

    def pieces(self, vstart: float, dur: float, force: float | None = None) -> list[tuple]:
        """Các khúc (giây trong đoạn, tính từ 0) kèm (cách đặt, tâm x, bề ngang cửa sổ). force: tâm x cố định do plan chọn."""
        cwf = (self.vh * FILL_W / FILL_H) / self.vw
        if force is not None:
            return [(0.0, dur, "crop", float(force), cwf)]
        out = []
        for shot in self.spec.get("shots", []):
            s0 = float(shot.get("start", 0)); s1 = s0 + float(shot.get("dur", 0))
            a, b = max(s0, vstart), min(s1, vstart + dur)
            if b - a <= 0.001:
                continue
            mode, cx, wf = self.shot_focus(shot)
            out.append([a - vstart, b - vstart, mode, cx, wf])
        if not out:
            return [(0.0, dur, "fit", 0.5, 1.0)]
        out[0][0], out[-1][1] = 0.0, dur
        for i in range(1, len(out)):   # lấp khe giữa 2 cảnh (nếu có) bằng cảnh trước
            out[i][0] = out[i - 1][1]
        while len(out) > 1 and out[0][1] - out[0][0] < 0.25:   # khúc đầu quá ngắn (lấy hụt trước câu): nhập vào khúc sau
            out[1][0] = 0.0; out.pop(0)
        merged = [out[0]]
        for p in out[1:]:   # gộp cảnh liền nhau cùng cách đặt, cùng tâm; khúc quá ngắn (<0,25 giây) nhập vào khúc trước
            q = merged[-1]
            if (p[2] == q[2] and abs(p[3] - q[3]) < 0.03 and abs(p[4] - q[4]) < 0.03) or p[1] - p[0] < 0.25:
                q[1] = p[1]
            else:
                merged.append(p)
        return [tuple(m) for m in merged]

    def fill_filter(self, src_label: str, n: int, dur: float, pcs: list) -> str:
        """Filtergraph biến 1 đoạn video 16:9 thành khung 1080x1350 theo từng khúc, ra nhãn [v{n}]."""
        P = len(pcs)
        fc = f"[{src_label}]trim=duration={dur:.3f},setpts=PTS-STARTPTS,split={P}" + "".join(f"[s{n}_{i}]" for i in range(P)) + ";"
        for i, (t0, t1, mode, cx, wf) in enumerate(pcs):
            head = f"[s{n}_{i}]trim=start={t0:.3f}:end={t1:.3f},setpts=PTS-STARTPTS"
            xf = min(1.0, max(0.0, (cx - wf / 2) / max(1e-6, 1 - wf))) if wf < 0.999 else 0.0
            if mode == "crop":
                fc += (f"{head},crop=w=ih*{FILL_W}/{FILL_H}:h=ih:x=(iw-ih*{FILL_W}/{FILL_H})*{xf:.4f}:y=0,"
                       f"scale={FILL_W}:{FILL_H}:flags=lanczos,setsar=1[q{n}_{i}];")
            else:   # zoom (cửa sổ vừa ôm nội dung) hoặc fit (trọn khung): phóng lên bề ngang 1080, nền mờ trên dưới
                if mode == "zoom":
                    head += f",crop=w=iw*{wf:.4f}:h=ih:x=(iw-iw*{wf:.4f})*{xf:.4f}:y=0"
                fc += (f"{head},split[fa{n}_{i}][fb{n}_{i}];"
                       f"[fa{n}_{i}]scale={FILL_W}:{FILL_H}:force_original_aspect_ratio=increase,crop={FILL_W}:{FILL_H},"
                       f"boxblur=28:2,eq=brightness=-0.28:saturation=0.8[fg{n}_{i}];"
                       f"[fb{n}_{i}]scale={FILL_W}:-2:flags=lanczos[ff{n}_{i}];"
                       f"[fg{n}_{i}][ff{n}_{i}]overlay=0:(H-h)/2,setsar=1[q{n}_{i}];")
        fc += "".join(f"[q{n}_{i}]" for i in range(P)) + f"concat=n={P}:v=1:a=0[v{n}];"
        return fc

    def text_of(self, i: int) -> str:
        t = self.A[i]["text"]
        return " ".join(t.split()[self.trim[i][1]:]) if i in self.trim else t

    def start_of(self, i: int) -> float:
        return self.trim[i][0] if i in self.trim else self.A[i]["start"]

    def make(self, k: int, sh: dict) -> dict:
        A, slug, title = self.A, sh["slug"], sh["title"]
        part, nxt = sh.get("part", ""), sh.get("next", "")
        ranges = self.ranges_of(sh)
        segs = []
        for a, b in ranges:
            s = self.trim[a][0] if a in self.trim else max(0, A[a]["start"] - PRE)
            e = A[b]["end"] + POST
            if b + 1 < len(A):
                e = min(e, A[b + 1]["start"] - 0.02)
            segs.append((s, e, a, b))
        ev, off = [], 0.0
        for s, e, a, b in segs:
            for i in range(a, b + 1):
                ls, le = self.start_of(i) - s + off, A[i]["end"] - s + off
                ev += line_cues(ls, le, self.text_of(i), SHORT_SUB_SIZE, 6, SHORT_WRAP_W)
            off += e - s
        dur = off
        ass = self.out / f"{slug}.ass"
        lines = short_ass_head() + [f"Dialogue: 0,{ts(0)},{ts(dur)},Title,,0,0,0,,{title}"]
        if part:
            lines.append(f"Dialogue: 0,{ts(0)},{ts(dur)},Part,,0,0,0,,{part}")
        if nxt:
            lines.append(f"Dialogue: 2,{ts(max(0, dur - 3.5))},{ts(dur)},Next,,0,0,0,,{nxt}")
        if not self.src_subs:
            for a, b, c in ev:
                lines.append(f"Dialogue: 1,{ts(a)},{ts(b)},Sub,,0,0,0,,{hl_numbers(c)}")
        ass.write_text("\n".join(lines) + "\n", encoding="utf-8")

        bw = Image.open(self.brand).size[0]
        cmd = ["ffmpeg", "-nostdin", "-v", "error", "-y"]
        vin, ain, k_in = [], [], 0
        for s, e, a, b in segs:
            cmd += ["-ss", f"{s:.3f}", "-to", f"{e:.3f}", "-i", str(self.src)]; ain.append(k_in); vi = k_in; k_in += 1
            if a in self.vid:
                cmd += ["-ss", f"{self.vid[a]:.3f}", "-t", f"{e - s:.3f}", "-i", str(self.src)]; vi = k_in; k_in += 1
            vin.append(vi)
        cmd += ["-loop", "1", "-i", str(self.brand)]; bi = k_in
        fc, layout_log = "", []
        for n, (s, e, a, _b) in enumerate(segs):
            d = e - s
            if self.layout == "fill":
                pcs = self.pieces(self.vid.get(a, s), d, sh.get("focus"))
                layout_log += [(round(t0, 1), m, round(cx, 2), round(wf, 2)) for t0, _t1, m, cx, wf in pcs]
                fc += self.fill_filter(f"{vin[n]}:v", n, d, pcs)
            else:
                fc += f"[{vin[n]}:v]trim=duration={d:.3f},setpts=PTS-STARTPTS[v{n}];"
            fc += (f"[{ain[n]}:a]asetpts=PTS-STARTPTS,afade=t=in:d={0.03 if a in self.trim else 0.06},"
                   f"afade=t=out:st={d - 0.12:.3f}:d=0.12[a{n}];")
        fc += "".join(f"[v{n}][a{n}]" for n in range(len(segs))) + f"concat=n={len(segs)}:v=1:a=1[cv][ca];"
        # nền: chính hình đó phóng to, làm mờ, tối đi; giữa: khung 4:3 sắc nét; rồi chữ (ass) và logo kênh
        fg_y, fg_h = _fg_geom(self.aspect)
        if self.layout == "fill":   # đoạn đã thành khung 1080x1350, chỉ cần nền mờ phía trên, dưới
            fc += ("[cv]split[x][fg];[x]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
                   "boxblur=28:2,eq=brightness=-0.28:saturation=0.8[bg];")
        else:
            fg_f = f"scale=1080:{fg_h}:flags=lanczos" if self.aspect == "16:9" else f"crop=ih*4/3:ih,scale=1080:{fg_h}:flags=lanczos"
            fc += ("[cv]split[x][y];[x]scale=-2:1920,crop=1080:1920,boxblur=28:2,eq=brightness=-0.28:saturation=0.8[bg];"
                   f"[y]{fg_f}[fg];")
        fc += (f"[bg][fg]overlay=0:{fg_y},"
               f"ass={ass}:fontsdir={FONTS}[t];[t][{bi}:v]overlay={(1080 - bw) // 2}:{BRAND_Y}:shortest=1,format=yuv420p[ov]")
        out = self.out / f"{self.prefix}-{k:02d}-{slug}-9x16.mp4"
        cmd += ["-filter_complex", fc, "-map", "[ov]", "-map", "[ca]", "-r", "30", "-c:v", "libx264", "-preset", "medium",
                "-crf", "20", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out)]
        subprocess.run(cmd, check=True)
        return {"file": out.name, "slug": slug, "title": title.replace("\\N", " "), "lines": [list(r) for r in ranges],
                "src": [[round(s, 2), round(e, 2)] for s, e, *_ in segs], "duration": round(dur, 1),
                "part": part, "next": nxt, "layout": self.layout, "pieces": layout_log,
                "cold_open": sh.get("cold_open"), "hook_type": sh.get("hook_type", ""), "payoff": sh.get("payoff", ""),
                "text": " ".join(self.text_of(i) for a, b in ranges for i in range(a, b + 1))}


# ---------- phụ đề video dài (Trọng 19/12) ----------
# "thêm sub y hệt sub của short ... không được khác chút nào": phụ đề video dài được dàn trên ĐÚNG khung ngang 1080 của
# Short (PlayResX 1080, khung 16:9 cao 608, đúng kích thước khung hình 16:9 trong Short), cùng dòng kiểu chữ sub_style,
# cùng cách chia cụm và chia giờ. libass phóng cả khung lên 1920x1080 nên cỡ chữ, viền, bóng, bề ngang dòng so với
# khung hình giống hệt Short. Khác duy nhất: Short đặt phụ đề ở dải mờ dưới khung hình, video dài không có dải đó nên
# phụ đề nằm sát đáy khung và tự né thẻ tên, nhãn, số, dấu, ghim... đang hiện trên hình (Trọng 19/12: phụ đề đè thẻ
# "Daniela Amodei - VP Safety").
LONG_CANVAS_W, LONG_CANVAS_H = 1080, 608
LONG_SUB_BOTTOM = 20      # khoảng cách mép dưới phụ đề tới đáy khung (đơn vị khung 1080x608)
SUB_LINE_H = 80           # cao 1 dòng chữ 64 kèm viền 6 (đơn vị khung)
_OVF: dict = {}


def _ovf(size: float) -> ImageFont.FreeTypeFont:
    k = max(8, int(round(size)))
    if k not in _OVF:
        _OVF[k] = ImageFont.truetype(str(FONTS / "BeVietnamPro-ExtraBold.ttf"), k)
    return _OVF[k]


def overlay_boxes(spec: dict) -> list[dict]:
    """Ước khung chữ/đồ hoạ đang hiện trên hình (toạ độ px của video) từ rig-spec.json: chip, số đếm, dấu, ghim, thẻ tên,
    thẻ lật, logo, dòng thời gian, mũi tên, thẻ mở phần, nhãn dưới đồ vật. Mỗi khung kèm giờ hiện [t0, t1]."""
    W, H = float(spec.get("width", 1920)), float(spec.get("height", 1080))
    out = []
    for sh in spec.get("shots", []):
        s0 = float(sh.get("start", 0)); s1 = s0 + float(sh.get("dur", 0))
        for m in sh.get("mg", []) or []:
            t0 = float(m.get("t") if m.get("t") is not None else s0)
            t1 = min(s1, float(m["out"])) if m.get("out") is not None else s1
            typ = m.get("type"); x, y = float(m.get("x", 0.5)) * W, float(m.get("y", 0.5)) * H
            box = None
            if typ == "chip":
                sz = float(m.get("size") or 46)
                w = _ovf(sz).getlength(str(m.get("text", ""))) + sz * 1.0
                h = sz * 1.1 + sz * 0.44
                box = (x - w / 2, y - h / 2, x + w / 2, y + h / 2)
            elif typ in ("counter", "bignum"):
                sz = float(m.get("size") or 190)
                txt = f"{m.get('prefix', '')}{m.get('to', '')}{m.get('suffix', '')}"
                w = max(_ovf(sz).getlength(txt), _ovf(float(m.get("labelSize") or 40)).getlength(str(m.get("label", ""))))
                h = sz + ((float(m.get("labelSize") or 40) + 10) if m.get("label") else 0) + (60 if m.get("kicker") else 0)
                if m.get("panel"):
                    w += 80; h += 60
                box = (x - w / 2, y - h / 2, x + w / 2, y + h / 2)
            elif typ == "stamp":
                sz = float(m.get("size") or 130)
                w = _ovf(sz).getlength(str(m.get("text", ""))) + 80; h = sz * 1.3 + 40
                box = (x - w / 2, y - h / 2, x + w / 2, y + h / 2)
            elif typ == "pin":
                sz = float(m.get("size") or 58)
                w = max(_ovf(sz).getlength(str(m.get("title", ""))), _ovf(32).getlength(str(m.get("sub", "")))) + 40
                h = sz * 1.05 + (40 if m.get("sub") else 0) + 70
                box = (x - w / 2, y - h, x + w / 2, y)
            elif typ == "lower":
                w = 18 + 60 + max(_ovf(64).getlength(str(m.get("name", ""))), _ovf(34).getlength(str(m.get("role", ""))))
                box = (90, H - 110 - 150, 90 + w, H - 110)
            elif typ == "cards":
                box = (x - 260, y - 200, x + 260, y + 200)
            elif typ == "logo":
                h = float(m.get("h", 0.14)) * H
                box = (x - h, y - h / 2, x + h, y + h / 2)
            elif typ == "timeline":
                box = (float(m.get("x0", 0.08)) * W - 60, float(m.get("y", 0.12)) * H - 60,
                       float(m.get("x1", 0.72)) * W + 60, float(m.get("y", 0.12)) * H + 60)
            elif typ == "arrow" and m.get("noHead"):
                # 29/12 (video kinh tế VN, cảnh đi trên dây): đường kẻ không đầu mũi tên chỉ là nét trang trí (sợi dây, vạch chia),
                # phụ đề chạy ngang qua nét mảnh vẫn đọc rõ. Né nó thì phụ đề bị đẩy lên đè ngang thân nhân vật: không tính là vật cần né.
                box = None
            elif typ == "arrow":
                (ax, ay), (bx, by) = m.get("a", [0, 0]), m.get("b", [0, 0])
                box = (min(ax, bx) * W - 20, min(ay, by) * H - 20, max(ax, bx) * W + 20, max(ay, by) * H + 20)
            elif typ == "chapter":
                box = (W * 0.1, H * 0.5 - 190, W * 0.9, H * 0.5 + 190)
            if box:
                out.append({"t0": t0, "t1": t1, "box": box, "what": str(m.get("text") or m.get("name") or m.get("title") or typ)})
        for p in sh.get("props", []) or []:   # nhãn chữ dưới đồ vật
            if p.get("label"):
                x, y, h = float(p.get("x", 0.45)) * W, float(p.get("y", 0.55)) * H, float(p.get("h", 0.4)) * H
                w = _ovf(34).getlength(str(p["label"])) + 40
                t0 = float(p.get("t") if p.get("t") is not None else s0)
                t1 = min(s1, float(p["out"])) if p.get("out") is not None else s1
                out.append({"t0": t0, "t1": t1, "box": (x - w / 2, y + h / 2, x + w / 2, y + h / 2 + 60), "what": str(p["label"])})
    return out


def _sub_box(text: str, y_bottom: float, cx: float = LONG_CANVAS_W / 2) -> tuple[float, float, float, float]:
    """Khung phụ đề trên khung 1080x608, giữa ngang ở cx, mép dưới ở y_bottom. Chữ có \\N (xuống dòng tay) thì đo từng dòng."""
    parts = text.split("\\N")
    if len(parts) > 1:
        bw = max(_sub_font().getlength(x) for x in parts) + 12
        n = len(parts)
    else:
        w = _sub_font().getlength(text) + 12
        n = max(1, math.ceil(w / SUB_WRAP_W))
        bw = min(w, SUB_WRAP_W)
    return (cx - bw / 2, y_bottom - n * SUB_LINE_H, cx + bw / 2, y_bottom)


def _wrap2(text: str, maxw: float) -> str | None:
    """Chia cụm phụ đề thành tối đa 2 dòng vừa bề ngang maxw (đơn vị khung 1080). Không vừa thì None."""
    if _sub_font().getlength(text) + 12 <= maxw:
        return text
    ws = text.split()
    best = None
    for i in range(1, len(ws)):
        a, b = " ".join(ws[:i]), " ".join(ws[i:])
        if _dangles(ws[i - 1]):
            continue
        m = max(_sub_font().getlength(a), _sub_font().getlength(b)) + 12
        if m <= maxw and (best is None or m < best[0]):
            best = (m, a + "\\N" + b)
    return best[1] if best else None


def _hit(a, b, pad: float = 6) -> float:
    w = min(a[2], b[2]) - max(a[0], b[0]) + pad
    h = min(a[3], b[3]) - max(a[1], b[1]) + pad
    return w * h if w > 0 and h > 0 else 0.0


# Trọng 01/01/2027 (video 50 nguyên tắc tiền bạc: "rà soát lại ... chữ đè lên nhân vật"): phụ đề video dài không được nằm
# đè lên thân nhân vật (và đồ vật). Đo thân thật (điểm ảnh có màu, board_layout.body_cover), phủ quá 3% khung phụ đề là đè.
CHAR_COVER_MAX = 0.03


def char_actors(spec: dict) -> list[dict]:
    """Nhân vật và đồ vật từng cảnh (hộp ảnh + mặt nạ thân, tính cả máy quay đẩy) kèm giờ hiện, toạ độ px của video 1920x1080."""
    import board_layout as BLY
    out = []
    for sh in spec.get("shots", []):
        if sh.get("kind") == "video":
            continue
        s0 = float(sh.get("start", 0)); s1 = s0 + float(sh.get("dur", 0))
        push = BLY.push_of(sh)
        for c, is_char in [(c, True) for c in sh.get("chars", []) or []] + [(p, False) for p in sh.get("props", []) or []]:
            if not c.get("src"):
                continue
            try:
                act = BLY.actor(c, is_char, push)
            except Exception:
                act = None
            if not act:
                continue
            t0 = float(c.get("t") if c.get("t") is not None else s0)
            t1 = min(s1, float(c["out"])) if c.get("out") is not None else s1
            out.append({"t0": t0, "t1": t1, "act": act, "what": act["name"]})
    return out


def place_cue(text: str, t0: float, t1: float, boxes: list[dict], scale: float,
              chars: list[dict] | None = None) -> tuple[float, list[str], float, str]:
    """Chọn chỗ đặt phụ đề (mép dưới, đơn vị khung 1080x608) không đè chữ/đồ hoạ đang hiện và không đè thân nhân vật.
    Thứ tự thử: sát đáy giữa khung; sát đáy ở khoảng trống bên cạnh nhân vật (chia 2 dòng nếu cần); ngay trên vật đè,
    ngay dưới vật đè, sát đỉnh khung. Trả (y_bottom, các vật vẫn đè, x giữa, chữ đã chia dòng)."""
    import board_layout as BLY
    live = [dict(b, cb=tuple(v / scale for v in b["box"])) for b in boxes if b["t0"] < t1 - 0.05 and b["t1"] > t0 + 0.05]
    acts = [a for a in (chars or []) if a["t0"] < t1 - 0.05 and a["t1"] > t0 + 0.05]
    k = 1920 / LONG_CANVAS_W   # board_layout đo trên khung 1920x1080

    def hits_of(sb):
        hit = sum(_hit(sb, b["cb"]) for b in live)
        names = [b["what"] for b in live if _hit(sb, b["cb"]) > 0]
        for a in acts:
            cov = BLY.body_cover(tuple(v * k for v in sb), a["act"])
            if cov > CHAR_COVER_MAX:
                hit += cov * (sb[2] - sb[0]) * (sb[3] - sb[1])
                names.append(a["what"])
        return hit, names

    # ô trống ngang bên trái / bên phải nhân vật (đơn vị khung 1080)
    xs = []
    if acts:
        x0 = min(a["act"]["box"][0] for a in acts) / k
        x1 = max(a["act"]["box"][2] for a in acts) / k
        for lo, hi in ((16, x0 - 8), (x1 + 8, LONG_CANVAS_W - 16)):
            if hi - lo >= 260:
                xs.append(((lo + hi) / 2, hi - lo))
    bottom = LONG_CANVAS_H - LONG_SUB_BOTTOM
    cand = [(bottom, LONG_CANVAS_W / 2, text)]
    for cx, span in xs:
        t2 = _wrap2(text, span)
        if t2:
            cand.append((bottom, cx, t2))
    h = _sub_box(text, 0)[3] - _sub_box(text, 0)[1]
    for b in sorted(live, key=lambda b: -b["cb"][1]):
        cand.append((b["cb"][1] - 10, LONG_CANVAS_W / 2, text))          # ngay trên vật đè
    for b in sorted(live, key=lambda b: -b["cb"][3]):
        cand.append((b["cb"][3] + 10 + h, LONG_CANVAS_W / 2, text))      # ngay dưới vật đè
    cand.append((LONG_SUB_BOTTOM + h, LONG_CANVAS_W / 2, text))
    best, best_hit, best_names = cand[0], None, []
    for yb, cx, tx in cand:
        sb = _sub_box(tx, yb, cx)
        if sb[1] < 8 or yb > LONG_CANVAS_H - 8:
            continue
        hit, names = hits_of(sb)
        if hit == 0:
            return yb, [], cx, tx
        if best_hit is None or hit < best_hit:
            best, best_hit, best_names = (yb, cx, tx), hit, names
    return best[0], best_names, best[1], best[2]


def sub_check(cues: list[tuple[float, float, str, float, list[str]]]) -> list[str]:
    """Tự kiểm phụ đề trước khi gửi: đè chữ trên hình, cụm kết thúc bằng từ treo, cụm quá 2 dòng."""
    bad = []
    for a, b, c, _y, hits, *_ in cues:
        if hits:
            bad.append(f"{ts(a)} phụ đề \"{c}\" vẫn đè: {', '.join(hits)}")
        ws = c.split()
        if ws and _dangles(ws[-1]):
            bad.append(f"{ts(a)} cụm \"{c}\" kết thúc bằng từ treo \"{ws[-1]}\"")
        if math.ceil((_sub_font().getlength(c) + 12) / SUB_WRAP_W) > 2:
            bad.append(f"{ts(a)} cụm \"{c}\" dài quá 2 dòng")
    return bad


def spec_lines(video: Path, spec_path: Path, noise: str = "", min_silence: float = 0.25) -> list[dict]:
    """Mốc từng đoạn lời của video dựng theo bảng tay: đúng cách cmd_align làm cho Short (nâng ngưỡng im lặng dần)."""
    shots = json.loads(Path(spec_path).read_text(encoding="utf-8"))["shots"]
    need = 0.8 * sum(1 for s in shots if str(s.get("line", "")).strip())
    for nz in ([noise] if noise else ["-35dB", "-30dB", "-26dB", "-23dB", "-21dB", "-19dB"]):
        sil = _silences(video, nz, min_silence)
        if len(sil) >= need:
            break
    return from_spec(shots, sil, _media_dur(video))


def long_sub_ass(A: list[dict], spec: dict) -> tuple[str, list]:
    """Tệp ASS phụ đề video dài + danh sách cụm đã đặt chỗ (để tự kiểm)."""
    scale = float(spec.get("width", 1920)) / LONG_CANVAS_W
    boxes = overlay_boxes(spec)
    lines = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {LONG_CANVAS_W}", f"PlayResY: {LONG_CANVAS_H}", "WrapStyle: 0", "",
             "[V4+ Styles]",
             "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
             sub_style(SUB_MARGIN_V),
             "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    placed = []
    cues = [q for r in A for q in line_cues(float(r["start"]), float(r["end"]), r["text"])]
    # 29/12 (video kinh tế VN cảnh 79: "ngGiá cả leo thangng."): mốc câu dò bằng khoảng lặng có lúc cho câu sau bắt đầu trước khi
    # câu trước hết, 2 cụm in chồng lên nhau. Cụm nào cũng phải tắt trước khi cụm kế tiếp hiện.
    for i in range(len(cues) - 1):
        a, b, c = cues[i]
        if b > cues[i + 1][0]:
            cues[i] = (a, max(a + 0.05, cues[i + 1][0]), c)
    chars = char_actors(spec)
    for a, b, c in cues:
        yb, hits, cx, tx = place_cue(c, a, b, boxes, scale, chars)
        placed.append((a, b, c, yb, hits, cx))
        # \an2 + \pos: mép dưới phụ đề ở yb, giữa ngang ở cx (né nhân vật), mọi thông số chữ giữ nguyên dòng Sub của Short
        lines.append(f"Dialogue: 1,{ts(a)},{ts(b)},Sub,,0,0,0,,{{\\an2\\pos({cx:.0f},{yb:.0f})}}{tx}")
    return "\n".join(lines) + "\n", placed


def burn_long_subs(video: Path, spec_path: Path, out: Path) -> Path:
    """Trọng 19/12 (video Anthropic: "thêm sub y hệt sub của short ... bê công thức bạn lấy sub short y hệt vào video dài"):
    gắn phụ đề cho video dài bằng ĐÚNG công thức phụ đề Short: cùng mốc câu (spec_lines = align của Short), cùng cách chia
    cụm và chia thời gian (line_cues), cùng kiểu chữ (sub_style) trên cùng khung ngang 1080, in bằng ffmpeg + libass.
    Tự né chữ trên hình (place_cue) và tự kiểm (sub_check) trước khi in; lỗi còn lại ghi ra <out>-sub-check.txt."""
    A = spec_lines(Path(video), Path(spec_path))
    spec = json.loads(Path(spec_path).read_text(encoding="utf-8"))
    text, placed = long_sub_ass(A, spec)
    ass = Path(out).with_suffix(".ass")
    ass.write_text(text, encoding="utf-8")
    bad = sub_check(placed)
    moved = sum(1 for p in placed if p[3] != LONG_CANVAS_H - LONG_SUB_BOTTOM or abs(p[5] - LONG_CANVAS_W / 2) > 1)
    rep = Path(out).with_name(Path(out).stem + "-sub-check.txt")
    rep.write_text("\n".join(bad) + ("\n" if bad else ""), encoding="utf-8")
    print(f"KIỂM PHỤ ĐỀ: {len(placed)} cụm, {moved} cụm dời chỗ để né chữ trên hình, {len(bad)} lỗi còn lại", flush=True)
    for x in bad:
        print("  LỖI PHỤ ĐỀ:", x, flush=True)
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(video), "-vf", f"ass={ass}:fontsdir={FONTS}",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
                    "-c:a", "copy", "-movflags", "+faststart", str(out)], check=True)
    print(f"Phụ đề kiểu Short: {len(A)} đoạn lời, {len(placed)} cụm, ghi {out}", flush=True)
    return Path(out)


def _only(s: str | None) -> set[int] | None:
    return {int(x) for x in s.split(",")} if s else None


def cmd_cut(a):
    plan = json.loads(Path(a.plan).read_text(encoding="utf-8"))
    A = json.loads(Path(a.align).read_text(encoding="utf-8"))
    brand = Path(a.brand)
    if not brand.exists():
        make_brand(brand, Path(a.avatar))
    spec = json.loads(Path(a.spec).read_text(encoding="utf-8")) if getattr(a, "spec", None) and Path(a.spec).exists() else None
    if int(plan.get("v", 1)) >= 2 and not getattr(a, "force", False):   # Trọng 25/12: bot cố vấn soát plan trước khi cắt
        import short_advisor as SA
        rep_ = SA.check_plan(plan, A)
        for k, lvl, msg in rep_:
            print(f"  [{lvl}] Short {k}: {msg}", flush=True)
        if any(lvl == "LỖI" for _k, lvl, _m in rep_):
            raise SystemExit("Plan chưa qua bot cố vấn Short (dòng LỖI ở trên). Sửa plan, hoặc --force nếu Trọng duyệt cắt luôn.")
    c = Cutter(Path(a.video), A, plan, brand, Path(a.out), src_subs=getattr(a, "src_subs", False), spec=spec)
    only, res = _only(a.only), []
    for k, sh in enumerate(plan["shorts"], 1):
        if (only and k not in only) or sh.get("drop"):   # "drop": Trọng bỏ Short này (giữ số thứ tự để tên file không đổi)
            continue
        r = c.make(k, sh); res.append(r)
        print(k, r["file"], r["duration"], flush=True)
    sj = Path(a.out) / "shorts.json"
    if only and sj.exists():   # cắt lại vài Short: giữ dòng của các Short khác
        old = [r for r in json.loads(sj.read_text(encoding="utf-8")) if r.get("file") not in {x["file"] for x in res}]
        res = sorted(old + res, key=lambda r: r.get("file", ""))
    sj.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")


# ---------------------------------------------------------------- 4) ảnh bìa Short

YELLOW, RED, WHITE = (255, 214, 0), (226, 35, 35), (255, 255, 255)


def _font(size: int, name: str = "BeVietnamPro-ExtraBold.ttf"):
    return ImageFont.truetype(str(FONTS / name), size)


def _fit(txt: str, maxw: int, start: int):
    s = start
    while _font(s).getlength(txt) > maxw and s > 40:
        s -= 4
    return _font(s)


def _stroke_text(base, xy_center, txt, fnt, fill, stroke, shadow=True):
    d = ImageDraw.Draw(base)
    l, t, r, b = d.textbbox((0, 0), txt, font=fnt, stroke_width=stroke)
    x = xy_center[0] - (r - l) // 2 - l
    y = xy_center[1] - t
    if shadow:
        sh = Image.new("RGBA", base.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((x + 8, y + 12), txt, font=fnt, fill=(0, 0, 0, 200), stroke_width=stroke, stroke_fill=(0, 0, 0, 200))
        base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    d.text((x, y), txt, font=fnt, fill=fill, stroke_width=stroke, stroke_fill=(10, 10, 10))
    return b - t


def _grab(video: Path, t: float, tmp: Path) -> Image.Image:
    p = tmp / f"f{t:.2f}.png"
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", str(video), "-frames:v", "1", str(p)], check=True)
    return Image.open(p).convert("RGB")


def _short_file(shorts: Path, prefix: str, n: int) -> Path:
    return next(shorts.glob(f"{prefix}-{n:02d}-*-9x16.mp4"))


# Ảnh bìa (Trọng 26/12: "bìa vẫn đang to quá kìa, liệu lên short trên điện thoại có hiển thị xấu không"). Ảnh bìa chỉ hiện ở
# lưới kênh, kệ Shorts, kết quả tìm kiếm: YouTube giữ trọn 9:16, TikTok cắt 3:4 (y 240..1680), Facebook cắt 4:5 (285..1635),
# tìm kiếm, gợi ý có chỗ cắt vuông (420..1500), lại có số lượt xem đè góc dưới. Nên mọi chữ, nhãn, khung hình chính nằm trọn
# trong ô vuông giữa COVER_CORE; phần trên, dưới chỉ là nền mờ (logo kênh ở trên, mất khi cắt vuông cũng không sao).
COVER_CORE = (40, 420, 1040, 1500)
COVER_ART_W, COVER_ART_MAXH = 900, 675   # khung hình trên bìa: 900 ngang (x 90..990), 4:3 cao 675, 16:9 cao 506
COVER_LABEL_BOTTOM = 1480                # đáy nhãn đỏ, chừa 20 điểm trước mép ô vuông
COVER_BRAND_Y = 330                      # tâm logo kênh (vùng trên, chỉ lưới YouTube 9:16, TikTok 3:4 còn thấy)


def cover_frame(frame, n: int, shorts: Path, prefix: str, video: Path | None, tmp: Path, aspect: str = "4:3") -> Image.Image:
    """frame là số k (có thể lẻ, ví dụ 2.35): chia Short thành 6 khúc, lấy hình giữa khúc k, cắt vùng sắc nét.
    Hoặc "L<giây>:<x>": lấy thẳng từ video dài ở giây đó, cắt 4:3 rộng bằng chiều cao từ toạ độ x.
    Luôn trả khung 1080x810 (4:3, cả bố cục fill) hoặc 1080x608 (16:9), không kéo dãn."""
    fg_y, fg_h = _fg_geom(aspect)
    if isinstance(frame, str) and frame.startswith("L"):
        if not video:
            raise SystemExit(f"Short {n}: khung {frame} lấy từ video dài, cần --video")
        t, x = frame[1:].split(":")
        im = _grab(video, float(t), tmp); x = int(x); h = im.height
        if aspect == "16:9":
            return im.resize((1080, FG_169_H), Image.LANCZOS)
        w = h * 4 // 3
        x = max(0, min(x, im.width - w))
        # Trọng 26/12: trước đây bố cục fill kéo khung 4:3 này thành 1080x1350 (méo, cao quá, đẩy nhãn đỏ ra khỏi ảnh)
        return im.crop((x, 0, x + w, h)).resize((1080, 810), Image.LANCZOS)
    f = _short_file(shorts, prefix, n)
    pos = min(6.0, max(0.5, float(frame)))   # 29/12: frame là phần sáu của Short (1..6); số ngoài khoảng thì kẹp lại, không chết
    im = _grab(f, _media_dur(f) * (pos - 0.5) / 6, tmp)
    if aspect == "fill":   # dải 4:3 cao 810 giữa khung hình fill (330..1680): 480..1290
        return im.crop((0, 480, 1080, 1290))
    return im.crop((0, fg_y, 1080, fg_y + fg_h))


def _text_block(ls1: list[str], ls2: list[str], avail: int, maxw: int = 960):
    """Chọn cỡ chữ dòng trắng (ls1), dòng vàng (ls2) để cả khối vừa bề ngang maxw và cao avail. Trả (f1, f2, gap, tổng cao)."""
    d = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    s2 = 190 if not ls1 and len(ls2) == 1 else 150
    s1 = 112 if len(ls1) == 1 else 96
    while True:
        f2 = min((_fit(x, maxw, s2) for x in ls2), key=lambda f: f.size)
        f1 = min((_fit(x, maxw, s1) for x in ls1), key=lambda f: f.size) if ls1 else None
        gap = max(14, f2.size // 6)
        hs = [d.textbbox((0, 0), x, font=f1, stroke_width=10)[3] - d.textbbox((0, 0), x, font=f1, stroke_width=10)[1] for x in ls1]
        hs += [d.textbbox((0, 0), x, font=f2, stroke_width=12)[3] - d.textbbox((0, 0), x, font=f2, stroke_width=12)[1] for x in ls2]
        tot = sum(hs) + gap * (len(hs) - 1)
        if tot <= avail or s2 <= 60:
            return f1, f2, gap, tot
        s2 -= 6; s1 -= 4


def make_cover(n: int, cv: dict, art: Image.Image, brand: Path, out: Path) -> Path:
    """cv: {"frame", "white" (dòng trắng, có thể rỗng), "yellow" (dòng vàng hook), "label" (nhãn đỏ)}; xuống dòng bằng \\n.
    Bố cục an toàn trên điện thoại (Trọng 26/12): chữ, khung hình, nhãn đỏ nằm trọn trong COVER_CORE. Vị trí từng phần ghi vào
    make_cover.boxes để phone_preview.cover_issues tự kiểm."""
    l1, l2, tag = cv.get("white", ""), cv["yellow"], cv["label"]
    bg = art.resize((2560, int(2560 * art.height / art.width)), Image.LANCZOS)
    bg = bg.resize((int(bg.width * H / bg.height), H)) if bg.height < H else bg
    bg = bg.crop(((bg.width - W) // 2, (bg.height - H) // 2, (bg.width - W) // 2 + W, (bg.height - H) // 2 + H))
    bg = bg.filter(ImageFilter.GaussianBlur(30))
    bg = Image.blend(bg.convert("RGB"), Image.new("RGB", (W, H), (8, 6, 20)), 0.6).convert("RGBA")
    boxes = {}
    # nhãn đỏ: đo trước để biết khung hình đặt đến đâu
    lines = tag.split("\n")
    ft = _fit(max(lines, key=len), 780, 72 if len(lines) == 1 else 62)
    tw = max(int(ft.getlength(x)) for x in lines)
    lh = int(ft.size * 1.32)
    bh = 116 if len(lines) == 1 else 40 + lh * len(lines)
    # khung hình: rộng COVER_ART_W, giữ tỉ lệ; đáy khung ở giữa nhãn đỏ (nhãn đè lên mép dưới khung)
    aw = COVER_ART_W; ah = min(COVER_ART_MAXH, int(aw * art.height / art.width))
    z = art.resize((int(art.width * 1.06), int(art.height * 1.06)), Image.LANCZOS)   # phóng nhẹ 6% vào giữa
    z = z.crop(((z.width - art.width) // 2, (z.height - art.height) // 2, (z.width + art.width) // 2, (z.height + art.height) // 2))
    z = z.resize((aw, int(aw * art.height / art.width)), Image.LANCZOS)
    z = z.crop((0, (z.height - ah) // 2, aw, (z.height - ah) // 2 + ah))
    by1 = COVER_LABEL_BOTTOM; by0 = by1 - bh
    ay1 = by0 + bh // 2; ay0 = ay1 - ah; ax0 = (W - aw) // 2
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).rounded_rectangle((ax0 - 14, ay0 - 14, ax0 + aw + 14, ay1 + 14), 40, fill=YELLOW + (140,))
    bg.alpha_composite(glow.filter(ImageFilter.GaussianBlur(22)))
    mask = Image.new("L", (aw, ah), 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, aw - 1, ah - 1), 30, fill=255)
    bg.paste(z, (ax0, ay0), mask)
    ImageDraw.Draw(bg).rounded_rectangle((ax0 - 4, ay0 - 4, ax0 + aw + 4, ay1 + 4), 34, outline=YELLOW, width=8)
    boxes["khung hình"] = (ax0 - 4, ay0 - 4, ax0 + aw + 4, ay1 + 4)
    # chữ: khối trắng + vàng căn giữa vùng từ mép trên ô vuông đến trên khung hình
    ls1 = l1.split("\n") if l1 else []
    ls2 = l2.split("\n")
    top, bot = COVER_CORE[1] + 20, ay0 - 34
    f1, f2, gap, tot = _text_block(ls1, ls2, bot - top)
    y = top + (bot - top - tot) // 2
    y0 = y
    for x in ls1:
        y += _stroke_text(bg, (W // 2, y), x, f1, WHITE, 10) + gap
    for x in ls2:
        y += _stroke_text(bg, (W // 2, y), x, f2, YELLOW, 12) + gap
    wmax = max([f2.getlength(x) for x in ls2] + [f1.getlength(x) for x in ls1]) + 24
    boxes["chữ tiêu đề bìa"] = ((W - wmax) / 2, y0, (W + wmax) / 2, y - gap)
    # nhãn đỏ
    bx0 = (W - tw) // 2 - 44
    box = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(box).rounded_rectangle((bx0 + 8, by0 + 12, bx0 + tw + 96, by1 + 12), 26, fill=(0, 0, 0, 170))
    bg.alpha_composite(box.filter(ImageFilter.GaussianBlur(8)))
    d = ImageDraw.Draw(bg)
    d.rounded_rectangle((bx0, by0, bx0 + tw + 88, by1), 26, fill=RED, outline=WHITE, width=5)
    boxes["nhãn đỏ"] = (bx0, by0, bx0 + tw + 88, by1)
    top_y = by0 + bh // 2 - lh * len(lines) // 2
    for i, x in enumerate(lines):
        tb = d.textbbox((0, 0), x, font=ft)
        d.text(((W - (tb[2] - tb[0])) // 2 - tb[0], top_y + lh * i + lh // 2 - (tb[1] + tb[3]) // 2), x, font=ft, fill=WHITE)
    # logo kênh ở vùng trên (ngoài ô vuông, mất khi cắt vuông cũng không sao)
    br = Image.open(brand).convert("RGBA")
    br = br.resize((520, int(br.height * 520 / br.width)), Image.LANCZOS)
    bg.alpha_composite(br, ((W - br.width) // 2, COVER_BRAND_Y - br.height // 2))
    make_cover.boxes = boxes
    out.parent.mkdir(parents=True, exist_ok=True)
    bg.convert("RGB").save(out, quality=90)
    return out


def cmd_cover(a):
    plan = json.loads(Path(a.plan).read_text(encoding="utf-8"))
    prefix, only = plan.get("prefix", "short"), _only(a.only)
    aspect = plan.get("aspect", "4:3")
    sj = Path(a.shorts) / "shorts.json"   # bố cục thật lúc cắt (fill có thể lùi về 16:9 khi video đã in phụ đề)
    done = {r.get("file", ""): r.get("layout") for r in json.loads(sj.read_text(encoding="utf-8"))} if sj.exists() else {}
    brand = Path(a.brand)
    if not brand.exists():
        make_brand(brand, Path(a.avatar))
    with tempfile.TemporaryDirectory() as td:
        for n, sh in enumerate(plan["shorts"], 1):
            cv = sh.get("cover")
            if not cv or (only and n not in only) or sh.get("drop"):
                continue
            lay = next((v for k, v in done.items() if k.startswith(f"{prefix}-{n:02d}-")), None)
            asp = "fill" if lay == "fill" else ("16:9" if lay == "band" and int(plan.get("v", 1)) >= 2 else aspect)
            art = cover_frame(cv.get("frame", 3), n, Path(a.shorts), prefix, Path(a.video) if a.video else None, Path(td), aspect=asp)
            print(make_cover(n, cv, art, brand, Path(a.out) / f"{prefix}-{n:02d}-thumb.jpg"))
            import phone_preview   # Trọng 26/12: tự kiểm bìa trên lưới kênh điện thoại trước khi gửi
            bad = phone_preview.cover_issues(make_cover.boxes)
            if bad:
                raise SystemExit(f"Ảnh bìa Short {n} sẽ bị lưới kênh cắt: " + "; ".join(bad))


def cmd_list(a):
    """In danh sách câu đánh số kèm phút:giây, để đọc trọn kịch bản và chọn khoảng câu cho từng Short."""
    A = json.loads(Path(a.align).read_text(encoding="utf-8"))
    for x in A:
        t = x["start"]
        end = "" if re.search(r"[.!?…:\"”]$", x["text"].strip()) else "   (câu chưa hết, đừng dừng Short ở đây)"
        print(f"{x['i']:>4}  {int(t) // 60:02d}:{t % 60:05.2f}  {x['text']}{end}")


def cmd_sheet(a):
    """Tờ 24 khung nhỏ của 1 Short, ghi số k dưới mỗi khung, để chọn "frame" cho ảnh bìa."""
    f = _short_file(Path(a.shorts), a.prefix, a.n)
    d = _media_dur(f)
    sheet = Image.new("RGB", (6 * 270, 4 * 230), "black"); dr = ImageDraw.Draw(sheet)
    with tempfile.TemporaryDirectory() as td:
        for i in range(24):
            k = 0.6 + i * 0.25
            im = _grab(f, d * (k - 0.5) / 6, Path(td)).crop((0, FG_Y, 1080, FG_Y + 810)).resize((270, 202))
            x, y = (i % 6) * 270, (i // 6) * 230
            sheet.paste(im, (x, y)); dr.text((x + 4, y + 205), f"k={k:.2f}", fill="white")
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    sheet.save(a.out, quality=85); print(a.out)


def main(argv=None):
    p = argparse.ArgumentParser(description="Cắt Short 9:16 thẳng từ video dài")
    sp = p.add_subparsers(dest="cmd", required=True)
    avatar = str(ROOT / "assets/kit/props/pudgy_v_wizard.png")

    x = sp.add_parser("align", help="dò giây bắt đầu, kết thúc của từng câu trong video dài")
    x.add_argument("--video", required=True); x.add_argument("--out", required=True)
    x.add_argument("--spec", help="rig-spec.json của video dài dựng theo bảng tay (ưu tiên, chính xác hơn)")
    x.add_argument("--lines", help="lời đã duyệt (hinh-long.json hoặc danh sách câu) cho video dựng kiểu cũ")
    x.add_argument("--rate", type=float, default=3.75, help="tốc độ đọc ước lượng, chữ mỗi giây")
    x.add_argument("--noise", help="ngưỡng im lặng, mặc định -35dB (--spec: tự dò)"); x.add_argument("--min-silence", type=float, default=0.12)
    x.add_argument("--scene", type=float, default=0.3); x.add_argument("--no-cuts", action="store_true")
    x.add_argument("--anchor", action="append", help="ép câu N bắt đầu gần giây T: --anchor N=T (dùng nhiều lần được)")
    x.set_defaults(fn=cmd_align)

    x = sp.add_parser("list", help="in câu đánh số + phút:giây để chọn đoạn cho Short")
    x.add_argument("--align", required=True); x.set_defaults(fn=cmd_list)

    x = sp.add_parser("brand", help="thanh logo kênh cho Short")
    x.add_argument("--out", required=True); x.add_argument("--avatar", default=avatar)
    x.add_argument("--name", default="Smart Penguin Insights"); x.set_defaults(fn=cmd_brand)

    x = sp.add_parser("cut", help="cắt Short theo file kế hoạch")
    for k in ("video", "align", "plan", "out"):
        x.add_argument(f"--{k}", required=True)
    x.add_argument("--brand", default="out/brand.png"); x.add_argument("--avatar", default=avatar)
    x.add_argument("--only", help="chỉ cắt các Short này, ví dụ 1,3")
    x.add_argument("--src-subs", action="store_true", help="video nguồn đã in phụ đề: không in thêm phụ đề Short")
    x.add_argument("--spec", help="rig-spec.json của video dài (cần cho bố cục fill: hình lấp khung dọc)")
    x.add_argument("--force", action="store_true", help="bỏ qua cửa soát plan của bot cố vấn (chỉ khi Trọng duyệt)")
    x.set_defaults(fn=cmd_cut)

    x = sp.add_parser("cover", help="ảnh bìa Short theo khối cover trong file kế hoạch")
    x.add_argument("--plan", required=True); x.add_argument("--shorts", required=True); x.add_argument("--out", required=True)
    x.add_argument("--brand", default="out/brand.png"); x.add_argument("--avatar", default=avatar)
    x.add_argument("--video", help="video dài, cần khi frame dạng L<giây>:<x>"); x.add_argument("--only")
    x.set_defaults(fn=cmd_cover)

    x = sp.add_parser("sheet", help="tờ khung nhỏ để chọn frame ảnh bìa")
    x.add_argument("--shorts", required=True); x.add_argument("--prefix", required=True)
    x.add_argument("--n", type=int, required=True); x.add_argument("--out", required=True); x.set_defaults(fn=cmd_sheet)

    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
