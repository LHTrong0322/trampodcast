"""Trọng 14/12: lớp chữ và số liệu cho bản thử 2 (Blender 2.5D + Manim), vẽ bằng Manim (thư viện miễn phí của kênh 3Blue1Brown).
Đọc mục "mg" của bảng phân cảnh hybrid-test/rig-nvda60.json, vẽ ra 1 lớp nền trong suốt dài đúng 58,3 giây:
bộ đếm số chạy, dòng thời gian vẽ dần, 3 lá bài, mũi tên và đường bay vẽ dần, ghim địa điểm rơi xuống, nhãn tên, thẻ chương, dấu mộc.
style2_combine.py đặt lớp này lên hình Blender.

Chạy: python manim_mg.py --spec hybrid-test/rig-nvda60.json --out out/mg  (ghi out/mg/mg.mov, nền trong suốt)
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent

INK = "#1C1A2E"
GOLD = "#FFC93C"
GREEN = "#2E9D5B"
RED = "#E2504C"
WHITE = "#FFFFFF"
FONT = "Be Vietnam Pro"


def vn_num(v: float, dec: int = 0) -> str:
    s = f"{v:,.{dec}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def build_scene(spec: dict):
    from manim import (DOWN, LEFT, RIGHT, UP, Arc, Circle, Create, CubicBezier, Dot, FadeIn, FadeOut, GrowFromCenter, ImageMobject,
                       Line, MoveAlongPath, Polygon, RoundedRectangle, Scene, Text, ValueTracker, VGroup, always_redraw, linear,
                       rate_functions, smooth)
    from manim import config

    fw, fh = config.frame_width, config.frame_height

    def P(x: float, y: float):
        return [(x - 0.5) * fw, (0.5 - y) * fh, 0]

    def px(n: float) -> float:          # điểm ảnh (khung 1080) sang đơn vị Manim
        return n * fh / 1080

    def T(s: str, size: float, color: str = INK, weight: str = "HEAVY"):
        t = Text(s, font=FONT, weight=weight, color=color)
        t.scale_to_fit_height(px(size) * 0.74)
        # chữ có dấu cao hơn: đo theo chiều cao chữ "Hg" cùng cỡ để mọi chữ cùng cỡ
        ref = Text("Hg", font=FONT, weight=weight)
        ref.scale_to_fit_height(px(size) * 0.74)
        k = ref.height / max(1e-6, Text("Hg", font=FONT, weight=weight).height)
        t2 = Text(s, font=FONT, weight=weight, color=color).scale(k)
        return t2

    def pill(s: str, color: str = INK, size: float = 44, light: bool = False):
        t = T(s, size, INK if light else WHITE)
        box = RoundedRectangle(corner_radius=px(size * 0.4), width=t.width + px(size), height=t.height + px(size * 0.62),
                               fill_color=WHITE if light else color, fill_opacity=1,
                               stroke_color=color if light else color, stroke_width=4 if light else 0)
        shadow = box.copy().set_fill(INK, 0.22).set_stroke(width=0).shift([px(4), -px(8), 0])
        return VGroup(shadow, box, t.move_to(box))

    class MG(Scene):
        def construct(self):
            # Mọi món là 1 sự kiện vào (hiện) và 1 sự kiện ra (mờ đi). Các sự kiện chồng giờ nhau được gộp thành 1 cụm
            # chơi song song (mỗi món chờ đúng giờ của nó trong cụm), nên dòng thời gian và bộ đếm có thể chạy cùng lúc.
            from manim import AnimationGroup, Succession, Wait
            ev = []
            for s in spec["shots"]:
                end = s["start"] + s["dur"]
                for m in s.get("mg", []):
                    mob, anim, run = self.make(m)
                    ev.append((m["t"], anim, run))
                    out = m.get("out")
                    t_out = (out if out is not None else end) - 0.2
                    ev.append((t_out, FadeOut(mob, run_time=0.2), 0.2))
            ev.sort(key=lambda e: e[0])
            now = lambda: self.renderer.time
            i = 0
            while i < len(ev):
                t0 = ev[i][0]
                cl = [ev[i]]
                fin = t0 + ev[i][2]
                j = i + 1
                while j < len(ev) and ev[j][0] < fin - 1e-6:
                    cl.append(ev[j])
                    fin = max(fin, ev[j][0] + ev[j][2])
                    j += 1
                if t0 > now() + 1e-3:
                    self.wait(t0 - now())
                base = now()
                parts = []
                for t, anim, run in cl:
                    d = max(0.0, t - base)
                    parts.append(Succession(Wait(d), anim) if d > 1e-3 else anim)
                self.play(AnimationGroup(*parts), run_time=max(1 / 30, fin - base))
                i = j
            if spec["duration"] > now() + 1e-3:
                self.wait(spec["duration"] - now())

        def make(self, m: dict):
            typ = m["type"]
            if typ == "chip":
                g = pill(m["text"], m.get("color", INK), m.get("size", 46), m.get("light", False)).move_to(P(m["x"], m["y"]))
                return g, FadeIn(g, shift=DOWN * px(30), scale=0.8, run_time=0.35), 0.35
            if typ == "logo":
                im = ImageMobject(str(ROOT / m["src"]))
                im.height = m["h"] * fh
                box = RoundedRectangle(corner_radius=px(30), width=im.width + px(44), height=im.height + px(44), fill_color=WHITE,
                                       fill_opacity=1, stroke_width=0)
                g = __import__("manim").Group(box, im).move_to(P(m["x"], m["y"]))
                return g, FadeIn(g, scale=0.6, run_time=0.4), 0.4
            if typ == "counter":
                vt = ValueTracker(m.get("from", 0))
                size = m.get("size", 190)
                color = m.get("color", GREEN)
                center = P(m["x"], m["y"])

                def num():
                    t = T(f"{m.get('prefix', '')}{vn_num(vt.get_value(), m.get('dec', 0))}{m.get('suffix', '')}", size, color)
                    return t.move_to(center)
                n = always_redraw(num)
                parts = []
                final = num()
                final_txt = T(f"{m.get('prefix', '')}{vn_num(m['to'], m.get('dec', 0))}{m.get('suffix', '')}", size, color)
                if m.get("panel"):
                    panel = RoundedRectangle(corner_radius=px(28), width=final_txt.width + px(70), height=final_txt.height + px(46),
                                             fill_color=WHITE, fill_opacity=1, stroke_width=0).move_to(center)
                    parts.append(panel.copy().set_fill(INK, 0.2).shift([px(6), -px(12), 0]))
                    parts.append(panel)
                top = center[1] + final_txt.height / 2 + px(46 if m.get("panel") else 20)
                if m.get("kicker"):
                    k = pill(m["kicker"], color, 34)
                    k.move_to([center[0], top + k.height / 2, 0])
                    parts.append(k)
                if m.get("label"):
                    lb = T(m["label"], m.get("labelSize", 40), INK, "BOLD")
                    lb.move_to([center[0], center[1] - final_txt.height / 2 - px(46 if m.get("panel") else 20) - lb.height / 2 - px(10), 0])
                    if m.get("panel"):
                        bg = RoundedRectangle(corner_radius=px(12), width=lb.width + px(32), height=lb.height + px(18), fill_color=WHITE,
                                              fill_opacity=0.92, stroke_width=0).move_to(lb)
                        parts.append(VGroup(bg, lb))
                    else:
                        parts.append(lb)
                g = VGroup(*parts, n)
                from manim import AnimationGroup, Succession
                dur = m.get("dur", 1.2)
                anim = Succession(AnimationGroup(FadeIn(VGroup(*parts), scale=0.85), FadeIn(n), run_time=0.3),
                                  vt.animate(run_time=dur, rate_func=rate_functions.ease_out_cubic).set_value(m["to"]))
                return g, anim, 0.3 + dur
            if typ == "timeline":
                y = (0.5 - m["y"]) * fh
                x0, x1 = (m["x0"] - 0.5) * fw, (m["x1"] - 0.5) * fw
                yrs = m["years"]
                line = Line([x0, y, 0], [x1, y, 0], stroke_width=10, color=INK)
                marks = []
                for i, yy in enumerate(yrs):
                    fx = x0 + (x1 - x0) * (yy - yrs[0]) / (yrs[-1] - yrs[0])
                    end = i in (0, len(yrs) - 1)
                    d = Circle(radius=px(20 if end else 12), fill_color=GOLD if end else WHITE, fill_opacity=1, stroke_color=INK,
                               stroke_width=6).move_to([fx, y, 0])
                    lb = T(str(yy), 50 if end else 34, INK, "HEAVY" if end else "BOLD").next_to(d, DOWN, buff=px(12))
                    marks.append(VGroup(d, lb))
                g = VGroup(line, *marks)
                from manim import LaggedStart
                d = m.get("dur", 1.4)
                from manim import AnimationGroup
                return g, AnimationGroup(Create(line, rate_func=rate_functions.ease_out_cubic, run_time=d),
                                         LaggedStart(*[GrowFromCenter(k) for k in marks], lag_ratio=0.35, run_time=d)), d
            if typ == "cards":
                from manim import LaggedStart
                nn = m.get("n", 3)
                gap = m.get("gap", 0.16) * fw
                cards = []
                for i in range(nn):
                    c = RoundedRectangle(corner_radius=px(26), width=px(230), height=px(310), fill_color=INK, fill_opacity=1,
                                         stroke_color=GOLD, stroke_width=8)
                    q = T("?", 150, GOLD).move_to(c)
                    b = Circle(radius=px(38), fill_color=GOLD, fill_opacity=1, stroke_color=INK, stroke_width=6)
                    b.move_to(c.get_corner(UP + LEFT))
                    bn = T(str(i + 1), 46, INK).move_to(b)
                    card = VGroup(c, q, b, bn).move_to([P(m["x"], m["y"])[0] + (i - (nn - 1) / 2) * gap, P(m["x"], m["y"])[1], 0])
                    card.rotate((i - (nn - 1) / 2) * 0.06)
                    cards.append(card)
                parts = list(cards)
                anims = [LaggedStart(*[FadeIn(k, shift=UP * px(500)) for k in cards], lag_ratio=0.3, run_time=0.9)]
                if m.get("label"):
                    lb = pill(m["label"], GREEN, 44).move_to(P(m["x"], m["y"] + 0.23))
                    parts.append(lb)
                    anims.append(FadeIn(lb, scale=0.8, run_time=0.9))
                from manim import AnimationGroup
                return VGroup(*parts), AnimationGroup(*anims), 0.9
            if typ == "arrow":
                a, b = P(*m["a"]), P(*m["b"])
                c = [(a[0] + b[0]) / 2, max(a[1], b[1]) + m.get("bend", 0.12) * fh, 0]
                h1 = [a[0] + (c[0] - a[0]) * 2 / 3, a[1] + (c[1] - a[1]) * 2 / 3, 0]
                h2 = [b[0] + (c[0] - b[0]) * 2 / 3, b[1] + (c[1] - b[1]) * 2 / 3, 0]
                curve = CubicBezier(a, h1, h2, b, stroke_width=12, color=m.get("color", INK))
                parts = [curve]
                d = m.get("dur", 0.8)
                anims = [Create(curve, rate_func=rate_functions.ease_out_cubic, run_time=d)]
                if m.get("dot"):
                    dot = Circle(radius=px(26), fill_color=GOLD, fill_opacity=1, stroke_color=INK, stroke_width=7).move_to(a)
                    parts.append(dot)
                    anims.append(MoveAlongPath(dot, curve.copy(), rate_func=rate_functions.ease_out_cubic, run_time=d))
                if not m.get("noHead"):
                    end = Dot(b, radius=px(18), color=m.get("color", INK))
                    parts.append(end)
                    anims.append(FadeIn(end, run_time=d))
                from manim import AnimationGroup
                return VGroup(*parts), AnimationGroup(*anims), d
            if typ == "pin":
                title = T(m["title"], m.get("size", 58), m.get("color", RED))
                lines = [title]
                if m.get("sub"):
                    lines.append(T(m["sub"], 32, INK, "BOLD"))
                txt = VGroup(*lines).arrange(DOWN, buff=px(6))
                box = RoundedRectangle(corner_radius=px(22), width=txt.width + px(56), height=txt.height + px(28), fill_color=WHITE,
                                       fill_opacity=1, stroke_color=INK, stroke_width=5)
                txt.move_to(box)
                head = Circle(radius=px(31), fill_color=m.get("color", RED), fill_opacity=1, stroke_color=INK, stroke_width=6)
                tip = Polygon([-px(26), -px(14), 0], [px(26), -px(14), 0], [0, -px(62), 0], fill_color=m.get("color", RED), fill_opacity=1,
                              stroke_color=INK, stroke_width=6)
                hole = Circle(radius=px(11), fill_color=WHITE, fill_opacity=1, stroke_width=0)
                pin = VGroup(tip, head, hole)
                pin.next_to(box, DOWN, buff=px(2))
                g = VGroup(box.copy().set_fill(INK, 0.22).set_stroke(width=0).shift([px(5), -px(10), 0]), box, txt, pin)
                tipxy = P(m["x"], m["y"])
                g.shift([tipxy[0] - pin.get_bottom()[0], tipxy[1] - pin.get_bottom()[1], 0])
                g.shift(UP * fh * 0.45)
                return g, g.animate(rate_func=rate_functions.ease_out_bounce, run_time=0.7).shift(DOWN * fh * 0.45), 0.7
            if typ == "lower":
                name = T(m["name"], 64, WHITE)
                bar = RoundedRectangle(corner_radius=px(12), width=name.width + px(60), height=name.height + px(34), fill_color=INK,
                                       fill_opacity=1, stroke_width=0)
                acc = RoundedRectangle(corner_radius=px(6), width=px(18), height=bar.height, fill_color=GOLD, fill_opacity=1, stroke_width=0)
                acc.next_to(bar, LEFT, buff=0)
                name.move_to(bar)
                role = T(m["role"], 34, INK, "BOLD")
                rb = RoundedRectangle(corner_radius=px(10), width=role.width + px(40), height=role.height + px(18), fill_color=WHITE,
                                      fill_opacity=1, stroke_width=0)
                role.move_to(rb)
                top = VGroup(acc, bar, name)
                bot = VGroup(rb, role).next_to(top, DOWN, buff=px(8), aligned_edge=LEFT).shift(RIGHT * px(18))
                g = VGroup(top, bot)
                g.move_to([-fw / 2 + px(90) + g.width / 2, -fh / 2 + px(110) + g.height / 2, 0])
                from manim import AnimationGroup
                return g, AnimationGroup(FadeIn(top, shift=RIGHT * px(500)), FadeIn(bot, shift=RIGHT * px(500)), run_time=0.45), 0.45
            if typ == "chapter":
                k = pill(m["kicker"], GREEN, 46)
                title = T(m["title"], 104, INK)
                under = Line(title.get_corner(DOWN + LEFT), title.get_corner(DOWN + RIGHT), stroke_width=14, color=GOLD).shift(DOWN * px(16))
                dots = VGroup(*[RoundedRectangle(corner_radius=px(13), width=px(70 if i + 1 == m.get("part", 1) else 26), height=px(26),
                                                 fill_color=GREEN if i + 1 == m.get("part", 1) else "#D8D1BF", fill_opacity=1, stroke_width=0)
                                for i in range(m.get("total", 5))]).arrange(RIGHT, buff=px(22))
                g = VGroup(k, VGroup(title, under), dots).arrange(DOWN, buff=px(48)).move_to([0, 0, 0])
                from manim import AnimationGroup
                return g, AnimationGroup(FadeIn(k, scale=0.6), FadeIn(title, shift=UP * px(60)), Create(under), FadeIn(dots, lag_ratio=0.2), run_time=0.8), 0.8
            if typ == "stamp":
                color = m.get("color", RED)
                t = T(m["text"], m.get("size", 130), color)
                box = RoundedRectangle(corner_radius=px(24), width=t.width + px(80), height=t.height + px(40), fill_color=WHITE,
                                       fill_opacity=0.88, stroke_color=color, stroke_width=12)
                t.move_to(box)
                g = VGroup(box, t).move_to(P(m["x"], m["y"])).rotate(-0.157)
                g.scale(2.4)
                return g, g.animate(rate_func=rate_functions.ease_out_back, run_time=0.3).scale(1 / 2.4), 0.3
            raise ValueError(typ)

    return MG


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", default="hybrid-test/rig-nvda60.json")
    ap.add_argument("--out", default="out/mg")
    ap.add_argument("--quality", default="1080")
    a = ap.parse_args()
    spec = json.loads((ROOT / a.spec).read_text(encoding="utf-8"))
    out = Path(a.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    from manim import config, tempconfig
    from manim.utils.file_ops import guarantee_existence  # noqa: F401
    import manimpango
    for f in ("BeVietnamPro-ExtraBold.ttf", "BeVietnamPro-Bold.ttf"):
        manimpango.register_font(str(ROOT / "fonts" / f))
    h = int(a.quality)
    with tempconfig({"pixel_height": h, "pixel_width": h * 16 // 9, "frame_rate": spec["fps"], "transparent": True,
                     "format": "mov", "media_dir": str(out / "media"), "output_file": "mg", "disable_caching": True,
                     "background_opacity": 0.0, "verbosity": "WARNING", "progress_bar": "none"}):
        MG = build_scene(spec)
        sc = MG()
        sc.render()
        mov = Path(config.output_file if False else "")
        found = sorted((out / "media").rglob("mg.mov"))
        if not found:
            print("Không thấy mg.mov", file=sys.stderr)
            return 1
        shutil.copy(found[-1], out / "mg.mov")
    print("Xong lớp Manim:", out / "mg.mov")
    return 0


if __name__ == "__main__":
    sys.exit(main())
