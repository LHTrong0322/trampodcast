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
SUB_MARGIN_V = 1430   # mép trên dòng phụ đề (phụ đề ép 1 dòng, khoảng 1430 đến 1510)
BRAND_Y = 1528        # mép trên thanh logo
NEXT_MARGIN_V = 200   # dòng "XEM PHẦN 2" ở đáy, 3,5 giây cuối
FG_Y = 560            # khung hình 4:3 sắc nét đặt giữa, cao 810
FG_169_H = 608        # khung hình 16:9 đủ chiều ngang (không cắt hai mép), cao 608
FG_169_Y = 661        # đặt giữa khoảng trống (Title ~450, Sub 1430)
PRE, POST = 0.12, 0.30   # lấy hụt trước câu đầu và dư sau câu cuối (giây)


def _fg_geom(aspect: str = "4:3") -> tuple[int, int]:
    """Trả về (y, h) của khung hình sắc nét trên nền 1080x1920."""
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


def _sub_font():
    global _SF
    if _SF is None:
        _SF = ImageFont.truetype(str(FONTS / "BeVietnamPro-ExtraBold.ttf"), 64)
    return _SF


def chunks(text: str, n: int = 7) -> list[str]:
    """Chia câu thành các cụm phụ đề, mỗi cụm 1 hàng (dài quá thì tách đôi, để phụ đề không đè logo bên dưới)."""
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
    res = []
    for c in out:
        if len(c) >= 4 and _sub_font().getlength(" ".join(c)) > 1350:
            h = len(c) // 2; res += [" ".join(c[:h]), " ".join(c[h:])]
        else:
            res.append(" ".join(c))
    return res


def sub_style(margin_v: int) -> str:
    """Kiểu phụ đề Short (Trọng 12/12). Trọng 19/12: video dài dùng ĐÚNG dòng này ("không được khác chút nào"),
    chỉ khác MarginV vì khung 16:9 thấp hơn khung dọc."""
    return (f"Style: Sub,Be Vietnam Pro ExtraBold,64,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,6,2,8,"
            f"70,70,{margin_v},1")


def line_cues(ls: float, le: float, text: str) -> list[tuple[float, float, str]]:
    """Chia 1 câu thành các cụm phụ đề 1 hàng, chia thời gian câu theo số chữ mỗi cụm. Short và video dài dùng chung."""
    cs = chunks(text)
    tot = sum(len(c.split()) for c in cs) or 1
    out, t = [], ls
    for c in cs:
        d = (le - ls) * len(c.split()) / tot
        out.append((t, t + d, c)); t += d
    return out


def ts(t: float) -> str:
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


class Cutter:
    """plan: {"prefix", "shorts": [{"slug","title","lines":[[a,b],...],"part","next"}], "trim": {câu: [giây, số chữ bỏ]},
    "video_from": {câu: giây lấy hình}}. Số câu đếm từ 0, theo align.json."""

    def __init__(self, video: Path, align_json: list[dict], plan: dict, brand: Path, out: Path):
        self.src, self.A, self.plan, self.brand, self.out = video, align_json, plan, brand, out
        # câu mở bị cắt chữ đầu cho hook gọn: câu -> (giây bắt đầu mới, số chữ bỏ khỏi phụ đề)
        self.trim = {int(k): (float(v[0]), int(v[1])) for k, v in plan.get("trim", {}).items()}
        # câu đọc trùng màn chuyển chương của video dài: lấy hình từ chỗ khác (câu -> giây bắt đầu hình)
        self.vid = {int(k): float(v) for k, v in plan.get("video_from", {}).items()}
        self.prefix = plan.get("prefix", "short")
        self.aspect = plan.get("aspect", "4:3")
        out.mkdir(parents=True, exist_ok=True)

    def text_of(self, i: int) -> str:
        t = self.A[i]["text"]
        return " ".join(t.split()[self.trim[i][1]:]) if i in self.trim else t

    def start_of(self, i: int) -> float:
        return self.trim[i][0] if i in self.trim else self.A[i]["start"]

    def make(self, k: int, sh: dict) -> dict:
        A, slug, title = self.A, sh["slug"], sh["title"]
        part, nxt = sh.get("part", ""), sh.get("next", "")
        ranges = [tuple(r) for r in sh["lines"]]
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
                ev += line_cues(ls, le, self.text_of(i))
            off += e - s
        dur = off
        ass = self.out / f"{slug}.ass"
        lines = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "WrapStyle: 0", "",
                 "[V4+ Styles]",
                 "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
                 "Style: Title,Anton,96,&H003CC9FF,&H00FFFFFF,&H00261A12,&H80000000,0,0,0,0,100,100,1,0,1,7,3,8,60,60,250,1",
                 sub_style(SUB_MARGIN_V),
                 "Style: Part,Be Vietnam Pro ExtraBold,46,&H00261A12,&H00FFFFFF,&H003CC9FF,&H003CC9FF,1,0,0,0,100,100,1,0,3,10,0,8,60,60,150,1",
                 f"Style: Next,Be Vietnam Pro ExtraBold,54,&H00261A12,&H00FFFFFF,&H003CC9FF,&H003CC9FF,1,0,0,0,100,100,0,0,3,14,0,2,70,70,{NEXT_MARGIN_V},1",
                 "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
                 f"Dialogue: 0,{ts(0)},{ts(dur)},Title,,0,0,0,,{title}"]
        if part:
            lines.append(f"Dialogue: 0,{ts(0)},{ts(dur)},Part,,0,0,0,,{part}")
        if nxt:
            lines.append(f"Dialogue: 2,{ts(max(0, dur - 3.5))},{ts(dur)},Next,,0,0,0,,{nxt}")
        for a, b, c in ev:
            lines.append(f"Dialogue: 1,{ts(a)},{ts(b)},Sub,,0,0,0,,{c}")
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
        fc = ""
        for n, (s, e, a, _b) in enumerate(segs):
            d = e - s
            fc += (f"[{vin[n]}:v]trim=duration={d:.3f},setpts=PTS-STARTPTS[v{n}];"
                   f"[{ain[n]}:a]asetpts=PTS-STARTPTS,afade=t=in:d={0.03 if a in self.trim else 0.06},"
                   f"afade=t=out:st={d - 0.12:.3f}:d=0.12[a{n}];")
        fc += "".join(f"[v{n}][a{n}]" for n in range(len(segs))) + f"concat=n={len(segs)}:v=1:a=1[cv][ca];"
        # nền: chính hình đó phóng to, làm mờ, tối đi; giữa: khung 4:3 sắc nét; rồi chữ (ass) và logo kênh
        fg_y, fg_h = _fg_geom(self.aspect)
        fg_f = f"scale=1080:{fg_h}:flags=lanczos" if self.aspect == "16:9" else f"crop=ih*4/3:ih,scale=1080:{fg_h}:flags=lanczos"
        fc += ("[cv]split[x][y];[x]scale=-2:1920,crop=1080:1920,boxblur=28:2,eq=brightness=-0.28:saturation=0.8[bg];"
               f"[y]{fg_f}[fg];[bg][fg]overlay=0:{fg_y},"
               f"ass={ass}:fontsdir={FONTS}[t];[t][{bi}:v]overlay={(1080 - bw) // 2}:{BRAND_Y}:shortest=1,format=yuv420p[ov]")
        out = self.out / f"{self.prefix}-{k:02d}-{slug}-9x16.mp4"
        cmd += ["-filter_complex", fc, "-map", "[ov]", "-map", "[ca]", "-r", "30", "-c:v", "libx264", "-preset", "medium",
                "-crf", "20", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out)]
        subprocess.run(cmd, check=True)
        return {"file": out.name, "slug": slug, "title": title.replace("\\N", " "), "lines": [list(r) for r in ranges],
                "src": [[round(s, 2), round(e, 2)] for s, e, *_ in segs], "duration": round(dur, 1),
                "part": part, "next": nxt,
                "text": " ".join(self.text_of(i) for a, b in ranges for i in range(a, b + 1))}


LONG_SUB_MARGIN_V = 950   # video dài 1920x1080: mép trên dòng phụ đề, sát đáy khung như phụ đề phim


def spec_lines(video: Path, spec_path: Path, noise: str = "", min_silence: float = 0.25) -> list[dict]:
    """Mốc từng đoạn lời của video dựng theo bảng tay: đúng cách cmd_align làm cho Short (nâng ngưỡng im lặng dần)."""
    shots = json.loads(Path(spec_path).read_text(encoding="utf-8"))["shots"]
    need = 0.8 * sum(1 for s in shots if str(s.get("line", "")).strip())
    for nz in ([noise] if noise else ["-35dB", "-30dB", "-26dB", "-23dB", "-21dB", "-19dB"]):
        sil = _silences(video, nz, min_silence)
        if len(sil) >= need:
            break
    return from_spec(shots, sil, _media_dur(video))


def burn_long_subs(video: Path, spec_path: Path, out: Path) -> Path:
    """Trọng 19/12 (video Anthropic: "thêm sub y hệt sub của short ... bê công thức bạn lấy sub short y hệt vào video dài"):
    gắn phụ đề cho video dài bằng ĐÚNG công thức phụ đề Short: cùng mốc câu (spec_lines = align của Short), cùng cách chia
    cụm và chia thời gian (line_cues), cùng kiểu chữ (sub_style), in bằng ffmpeg + libass như Short."""
    A = spec_lines(Path(video), Path(spec_path))
    ass = Path(out).with_suffix(".ass")
    lines = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1920", "PlayResY: 1080", "WrapStyle: 0", "",
             "[V4+ Styles]",
             "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
             sub_style(LONG_SUB_MARGIN_V),
             "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    for r in A:
        for a, b, c in line_cues(float(r["start"]), float(r["end"]), r["text"]):
            lines.append(f"Dialogue: 1,{ts(a)},{ts(b)},Sub,,0,0,0,,{c}")
    ass.write_text("\n".join(lines) + "\n", encoding="utf-8")
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(video), "-vf", f"ass={ass}:fontsdir={FONTS}",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
                    "-c:a", "copy", "-movflags", "+faststart", str(out)], check=True)
    print(f"Phụ đề kiểu Short: {len(A)} đoạn lời, {sum(1 for x in lines if x.startswith('Dialogue'))} cụm, ghi {out}", flush=True)
    return Path(out)


def _only(s: str | None) -> set[int] | None:
    return {int(x) for x in s.split(",")} if s else None


def cmd_cut(a):
    plan = json.loads(Path(a.plan).read_text(encoding="utf-8"))
    A = json.loads(Path(a.align).read_text(encoding="utf-8"))
    brand = Path(a.brand)
    if not brand.exists():
        make_brand(brand, Path(a.avatar))
    c = Cutter(Path(a.video), A, plan, brand, Path(a.out))
    only, res = _only(a.only), []
    for k, sh in enumerate(plan["shorts"], 1):
        if only and k not in only:
            continue
        r = c.make(k, sh); res.append(r)
        print(k, r["file"], r["duration"], flush=True)
    if not only:
        (Path(a.out) / "shorts.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")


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


def cover_frame(frame, n: int, shorts: Path, prefix: str, video: Path | None, tmp: Path, aspect: str = "4:3") -> Image.Image:
    """frame là số k (có thể lẻ, ví dụ 2.35): chia Short thành 6 khúc, lấy hình giữa khúc k, cắt vùng sắc nét.
    Hoặc "L<giây>:<x>": lấy thẳng từ video dài ở giây đó, cắt 4:3 rộng bằng chiều cao từ toạ độ x."""
    fg_y, fg_h = _fg_geom(aspect)
    if isinstance(frame, str) and frame.startswith("L"):
        if not video:
            raise SystemExit(f"Short {n}: khung {frame} lấy từ video dài, cần --video")
        t, x = frame[1:].split(":")
        im = _grab(video, float(t), tmp); x = int(x); h = im.height
        if aspect == "16:9":
            return im.resize((1080, fg_h), Image.LANCZOS)
        w = h * 4 // 3
        return im.crop((x, 0, x + w, h)).resize((1080, fg_h), Image.LANCZOS)
    f = _short_file(shorts, prefix, n)
    return _grab(f, _media_dur(f) * (float(frame) - 0.5) / 6, tmp).crop((0, fg_y, 1080, fg_y + fg_h))


def make_cover(n: int, cv: dict, art: Image.Image, brand: Path, out: Path) -> Path:
    """cv: {"frame", "white" (dòng trắng, có thể rỗng), "yellow" (dòng vàng hook), "label" (nhãn đỏ)}; xuống dòng bằng \\n."""
    l1, l2, tag = cv.get("white", ""), cv["yellow"], cv["label"]
    ah = art.height
    bg = art.resize((2560, 1920), Image.LANCZOS)
    bg = bg.crop(((2560 - W) // 2, 0, (2560 - W) // 2 + W, H)).filter(ImageFilter.GaussianBlur(30))
    bg = Image.blend(bg, Image.new("RGB", (W, H), (8, 6, 20)), 0.55).convert("RGBA")
    z = art.resize((int(1080 * 1.08), int(ah * 1.08)), Image.LANCZOS)   # phóng nhẹ 8% vào giữa
    z = z.crop(((z.width - 1080) // 2, (z.height - ah) // 2, (z.width - 1080) // 2 + 1080, (z.height - ah) // 2 + ah))
    PY = 700 + (810 - ah) // 2
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).rectangle((0, PY - 10, W, PY + ah + 10), fill=YELLOW + (150,))
    bg.alpha_composite(glow.filter(ImageFilter.GaussianBlur(26)))
    bg.paste(z, (0, PY))
    d = ImageDraw.Draw(bg)
    d.rectangle((0, PY - 8, W, PY), fill=YELLOW)
    d.rectangle((0, PY + ah, W, PY + ah + 8), fill=YELLOW)
    top = Image.new("RGBA", (W, PY), (0, 0, 0, 0))   # vùng chữ trên: tối thêm cho dễ đọc
    td = ImageDraw.Draw(top)
    for y in range(PY):
        td.line((0, y, W, y), fill=(0, 0, 0, int(120 * (1 - y / PY) + 40)))
    bg.alpha_composite(top)
    if l1:
        f2 = _fit(l2.split("\n")[0], 1010, 170)
        ls1 = l1.split("\n")
        f1 = min((_fit(x, 980, 120 if len(ls1) == 1 else 100) for x in ls1), key=lambda f: f.size)
        y = 190 if len(ls1) == 1 else 110
        for x in ls1:
            y += _stroke_text(bg, (W // 2, y), x, f1, WHITE, 10) + (40 if len(ls1) == 1 else 26)
        if len(ls1) > 1:
            y += 14
        ls2 = l2.split("\n")
        if len(ls2) > 1:
            f2 = min((_fit(x, 1010, 120) for x in ls2), key=lambda f: f.size)
        for x in ls2:
            y += _stroke_text(bg, (W // 2, y), x, f2, YELLOW, 12) + 24
    else:   # chỉ một dòng vàng, to hơn, giữa vùng trên
        ls2 = l2.split("\n")
        f2 = min((_fit(x, 1010, 210 if len(ls2) == 1 else 170) for x in ls2), key=lambda f: f.size)
        hs = [ImageDraw.Draw(bg).textbbox((0, 0), x, font=f2, stroke_width=12) for x in ls2]
        gap = 30
        tot = sum(b - t for _l, t, _r, b in hs) + gap * (len(ls2) - 1)
        y = (PY - tot) // 2 + 20
        for x in ls2:
            y += _stroke_text(bg, (W // 2, y), x, f2, YELLOW, 12) + gap
    lines = tag.split("\n")   # nhãn đỏ dưới mép khung hình
    ft = _fit(max(lines, key=len), 820, 76 if len(lines) == 1 else 68)
    tw = max(int(ft.getlength(x)) for x in lines)
    lh = int(ft.size * 1.34)
    bh = 128 if len(lines) == 1 else 44 + lh * len(lines)
    bx0, by0 = (W - tw) // 2 - 44, PY + ah + 60
    box = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(box).rounded_rectangle((bx0 + 8, by0 + 12, bx0 + tw + 96, by0 + bh + 12), 26, fill=(0, 0, 0, 170))
    bg.alpha_composite(box.filter(ImageFilter.GaussianBlur(8)))
    d = ImageDraw.Draw(bg)
    d.rounded_rectangle((bx0, by0, bx0 + tw + 88, by0 + bh), 26, fill=RED, outline=WHITE, width=5)
    top_y = by0 + bh // 2 - lh * len(lines) // 2
    for i, x in enumerate(lines):
        tb = d.textbbox((0, 0), x, font=ft)
        d.text(((W - (tb[2] - tb[0])) // 2 - tb[0], top_y + lh * i + lh // 2 - (tb[1] + tb[3]) // 2), x, font=ft, fill=WHITE)
    brand_y = 1760 if len(lines) == 1 else by0 + bh + 80
    br = Image.open(brand).convert("RGBA")
    br = br.resize((620, int(br.height * 620 / br.width)), Image.LANCZOS)
    bg.alpha_composite(br, ((W - br.width) // 2, brand_y - br.height // 2))
    out.parent.mkdir(parents=True, exist_ok=True)
    bg.convert("RGB").save(out, quality=90)
    return out


def cmd_cover(a):
    plan = json.loads(Path(a.plan).read_text(encoding="utf-8"))
    prefix, only = plan.get("prefix", "short"), _only(a.only)
    aspect = plan.get("aspect", "4:3")
    brand = Path(a.brand)
    if not brand.exists():
        make_brand(brand, Path(a.avatar))
    with tempfile.TemporaryDirectory() as td:
        for n, sh in enumerate(plan["shorts"], 1):
            cv = sh.get("cover")
            if not cv or (only and n not in only):
                continue
            art = cover_frame(cv.get("frame", 3), n, Path(a.shorts), prefix, Path(a.video) if a.video else None, Path(td), aspect=aspect)
            print(make_cover(n, cv, art, brand, Path(a.out) / f"{prefix}-{n:02d}-thumb.jpg"))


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
    x.add_argument("--only", help="chỉ cắt các Short này, ví dụ 1,3"); x.set_defaults(fn=cmd_cut)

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
