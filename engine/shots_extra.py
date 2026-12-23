"""More shot kinds for history, travel and documentary videos.

scene     a set with full-body characters (same as wide, defaults to a desert; use any set)
caravan   camels (with riders) crossing a set
battle    two armies march in and clash
timeline  a line of dated events that pop in
quote     a big quote card with an author
portrait  a framed bust of a character with a name plate
image     your own picture from <project>/assets/ with a slow zoom (Ken Burns), caption and frame
outro     end card: title + rolling credit lines
"""
import math, os, random
import skia
from .kit import *
from .sets import SETS
from .shots import Shot, Wide, Actor, colr, PADX, PADY
from .fx import poplabel, typed, ring
from .props import draw_prop
from .props_extra import draw_camel
from .i18n import T
from . import i18n


class Scene(Wide):
    kind = "scene"

    def __init__(self, sh, tl, cast, env):
        sh["spec"].setdefault("set", "desert"); super().__init__(sh, tl, cast, env)


# ---------------------------------------------------------------- caravan
class Caravan(Shot):
    kind = "caravan"; vig = .6

    def __init__(self, *a):
        super().__init__(*a); self.setname = self.setname or "desert"; self.n = int(self.spec.get("count", 3)); self.dirn = -1 if self.spec.get("dir") == "left" else 1
        self.riders = [r for r in self.spec.get("riders", []) if r in self.cast]; self.events.append(("caravan", self.t0))
        if NARROW: self.vz = .82

    def light_on(self): return True
    def extra_lights(self): return [('oval', 960, 940, 1200, 300, .9)]

    def world(self, c, t):
        self.draw_bg(c); sc = float(self.spec.get("scale", .85)); gap = float(self.spec.get("gap", 430 if not NARROW else 340)); speed = float(self.spec.get("speed", 150 if not NARROW else 110)); tm = (self.t0 + self.t1) / 2
        ground = (self.info or {}).get("floor", 1010) - 20 + float(self.spec.get("y", 0))
        for i in range(self.n):
            x = 960 + self.dirn * (speed * (t - tm)) - self.dirn * (i - (self.n - 1) / 2) * gap
            y = ground + (i % 2) * 26; k = sc * (1 + (i % 2) * .06)
            ph = i * 1.3
            c.drawOval(skia.Rect(x - 150 * k, y - 8, x + 150 * k, y + 22), fp((0, 0, 0), 70, blur=8))
            for j in range(4):  # dust puffs behind the feet
                u = ((t * 1.3 + j * .27 + i * .1) % 1.0); c.drawCircle(x - self.dirn * (60 + 90 * u) * k, y + 10 - 40 * u, (8 + 22 * u) * k, fp('#D9B98A', 120 * (1 - u)))
            c.save(); c.translate(x, y - 150 * k + 8 * math.sin(t * 4.2 + ph)); c.scale(k, k)
            draw_camel(c, t + ph, True, col=self.spec.get("camel_col", '#C9975A'), flip=self.dirn < 0)
            if i < len(self.riders) or self.spec.get("riders_all"):
                rid = self.riders[i % len(self.riders)] if self.riders else None
                if rid:
                    rs = .46; c.save(); c.translate(-8 * self.dirn, -44 + 128 * rs); draw_char(c, 0, 0, rs, self.cast[rid], face=.4 * self.dirn, eyes='dot', mouth='smile', arms=('down', 'hold'), bob=1.5 * math.sin(t * 4.2 + ph), clock=t, legs=((-30, 8, -12), (30, 8, -12))); c.restore()
            else:  # cargo bundles
                for bx, bc in ((-70, '#8A5A32'), (30, '#B0262E')): rect(c, bx - 34, -80, bx + 34, -20, bc, LW * .8, r=14)
            c.restore()
        self.world_props(c, t)

    def default_zoom(self): return 1.06


# ---------------------------------------------------------------- battle
class Battle(Shot):
    kind = "battle"; vig = .62

    def __init__(self, *a):
        super().__init__(*a); self.setname = self.setname or "battlefield"; n = int(self.spec.get("count", 7)); self.n = n; r = random.Random(n + 3)
        cols = self.spec.get("colors", ['#B0262E', '#2F6B9A']); self.units = []
        self.clash = self.cue(self.spec.get("at"), .45); self.events += [("horn", self.t0 + .1), ("clash", self.clash)]; self.shakes.append(self.clash)
        if NARROW: self.vz = .8
        for side in (0, 1):
            for i in range(n):
                row = i % 3; col_i = i // 3
                look = make_look(dict(skin=r.choice(['tan', 'olive', 'brown', 'light']), outfit='armor', color=cols[side], hat='helmet', hat_band=cols[side], item='sword' if i % 3 else 'spear', item_l='shield' if i % 2 == 0 else None, shield=cols[side], hair='none'))
                self.units.append(dict(side=side, row=row, k=col_i, look=look, y=860 + row * 78 + r.uniform(-8, 8), ph=r.uniform(0, 6), s=.86 + row * .08))

    def light_on(self): return True
    def extra_lights(self): return [('oval', 960, 960, 1200, 260, .9)]

    def world(self, c, t):
        self.draw_bg(c); tc = self.clash; d = .9
        for u in sorted(self.units, key=lambda u: u["y"]):
            sd = -1 if u["side"] == 0 else 1; meet = 960 + sd * (46 + u["row"] * 18 + u["k"] * 4); start = 960 + sd * ((1250 if not NARROW else 560) + u["k"] * 130 + u["row"] * 30)
            k = min(1.0, max(0.0, (t - self.t0) / max(.8, tc - self.t0))); x = lerp(start, meet, ease(k)) if t < tc else meet + sd * 6 * math.sin(t * 9 + u["ph"])
            marching = t < tc and k < 1; ph = (t - self.t0) * 10 + u["ph"]; legs = walk_legs(ph, 32, 16) if marching else None
            fight = t >= tc; sw = math.sin(t * 8 + u["ph"]) > 0
            arms = ('down', 'up') if (fight and sw) else ('down', 'hold') if not fight else ('down', 'present')
            c.drawOval(skia.Rect(x - 70 * u["s"], u["y"] - 10, x + 70 * u["s"], u["y"] + 14), fp((0, 0, 0), 90, blur=6))
            draw_char(c, x, u["y"], u["s"], u["look"], face=-sd * .7, eyes='dot', mouth='open' if fight else 'flat', brow=.3, brow_tilt=.9, arms=arms, bob=(5 * abs(math.sin(ph)) if marching else 2 * abs(math.sin(t * 8 + u["ph"]))), legs=legs, clock=t)
        if t >= tc:
            for j in range(10):
                q = ((t - tc) * 1.2 + j * .1) % 1.0; ang = j * 0.628; c.drawCircle(960 + math.cos(ang) * 260 * q, 900 + math.sin(ang) * 70 * q - 60 * q, 16 + 30 * q, fp('#C8A878', 150 * (1 - q)))
            fl = max(0, 1 - (t - tc) / .35)
            if fl > 0:
                c.save(); c.translate(960, 800); c.scale(1 + (1 - fl) * .6, 1 + (1 - fl) * .6)
                p = skia.Path()
                for i in range(24): rr = 150 if i % 2 == 0 else 60; a = i * math.pi / 12; (p.moveTo if i == 0 else p.lineTo)(rr * math.cos(a), rr * math.sin(a))
                p.close(); c.drawPath(p, fp('#FFF3B0', 255 * fl)); c.restore()
        self.world_props(c, t)

    def default_zoom(self): return 1.08


# ---------------------------------------------------------------- timeline
class Timeline_(Shot):
    kind = "timeline"; vig = .5

    def __init__(self, *a):
        super().__init__(*a); self.setname = "void"; self.night = False; self.time = "day"
        ev = self.spec.get("events", []); n = max(1, len(ev)); self.rtl = (self.spec.get("dir") == "rtl") or (self.spec.get("dir") is None and i18n.LANG == "ar")
        self.ev = []
        for i, e in enumerate(ev):
            fx = (i + .5) / n; fx = 1 - fx if self.rtl else fx
            self.ev.append(dict(e, t=self.cue(e.get("at"), .08 + .8 * i / n), x=300 + fx * 1320, up=(i % 2 == 0)))
        self.events += [("pop", e["t"]) for e in self.ev]; self.title = self.spec.get("title")

    def build_bg(self, c): self.info = SETS["void"](c, {"color": self.spec.get("color", "#F3E6C8"), "floor": False})

    def _world_v(self, c, t):
        """Phone frame: the line runs top to bottom and every event sits beside it."""
        self.draw_bg(c); n = max(1, len(self.ev)); ax = 960 + (170 if self.rtl else -170); y0, y1 = 250, 880
        if self.title: label(c, self.title, 960, 150, fit_size(self.title, 84, self.cw - 40, FONT_HAND), INK, font=FONT_HAND, align='center', skew=0, alpha=K(t, self.t0 + .1, .3))
        line(c, ax, y0 - 60, ax, y1 + 60, 14, INK); line(c, ax, y0 - 60, ax, y1 + 60, 7, '#8A6A3A')
        ah = skia.Path(); ah.moveTo(ax, y1 + 100); ah.lineTo(ax - 34, y1 + 40); ah.lineTo(ax + 34, y1 + 40); ah.close(); shape(c, ah, '#8A6A3A', LW)
        step = (y1 - y0) / max(1, n - 1) if n > 1 else 0
        for i, e in enumerate(self.ev):
            if t < e["t"]: continue
            k = back(K(t, e["t"], .4), 1.5); yy = y0 + i * step if n > 1 else (y0 + y1) / 2; d = -1 if self.rtl else 1; tx = ax + d * 56; al = 'right' if self.rtl else 'left'
            circ(c, ax, yy, 26 * k, colr(e.get("color"), GOLD), LW); line(c, ax, yy, ax + d * 40 * k, yy, 8)
            yr = str(e.get("year", "")); lb = e.get("label", ""); room = self.cw / 2 - 170 + 150
            if yr: label(c, yr, tx, yy - 6, fit_size(yr, 84, room, MARKER) * k, colr(e.get("color"), RED), font=MARKER, align=al, skew=0)
            for j, ln in enumerate(wrap(lb, 44, room)[:3] if lb else []): label(c, ln, tx, yy + 46 + j * 48, 44 * k, INK, align=al, skew=-0.05)

    def world(self, c, t):
        if NARROW: return self._world_v(c, t)
        self.draw_bg(c); y = 560; xs = [e["x"] for e in self.ev] or [960]; x0, x1 = 120, 1800
        line(c, x0, y, x1, y, 14, INK); line(c, x0, y, x1, y, 7, '#8A6A3A')
        ah = skia.Path(); ex = x0 if self.rtl else x1; d = -1 if self.rtl else 1; ah.moveTo(ex + d * 40, y); ah.lineTo(ex - d * 10, y - 34); ah.lineTo(ex - d * 10, y + 34); ah.close(); shape(c, ah, '#8A6A3A', LW)
        if self.title: label(c, self.title, 960, 150, fit_size(self.title, 90, 1500, FONT_HAND), INK, font=FONT_HAND, align='center', skew=0, alpha=K(t, self.t0 + .1, .3))
        for e in self.ev:
            if t < e["t"]: continue
            k = back(K(t, e["t"], .4), 1.5); sgn = -1 if e["up"] else 1
            line(c, e["x"], y, e["x"], y + sgn * 150 * k, 8, INK); circ(c, e["x"], y, 26 * k, colr(e.get("color"), GOLD), LW)
            yr = str(e.get("year", "")); lb = e.get("label", ""); ys = 118; lh = 58; lines = wrap(lb, 52, 360)[:3] if lb else []
            ay = y + sgn * 150 * k; c.save(); c.translate(e["x"], ay); c.scale(k, k)
            if e["up"]:  # text grows upwards from the stem tip: label lines on top, year just above the stem
                if yr: label(c, yr, 0, -30, fit_size(yr, 110, 340, MARKER), colr(e.get("color"), RED), font=MARKER, align='center', skew=0)
                for j, ln in enumerate(reversed(lines)): label(c, ln, 0, -30 - (ys if yr else 0) - j * lh, 52, INK, align='center', skew=-0.05)
            else:
                if yr: label(c, yr, 0, 100, fit_size(yr, 110, 340, MARKER), colr(e.get("color"), RED), font=MARKER, align='center', skew=0)
                for j, ln in enumerate(lines): label(c, ln, 0, (100 + 70 if yr else 70) + j * lh, 52, INK, align='center', skew=-0.05)
            c.restore()
            if e.get("icon"): draw_prop(c, e["icon"], e["x"], y - sgn * 150, .36 * k, t)

    def label_x(self): return 960
    def default_zoom(self): return 1.04


# ---------------------------------------------------------------- quote
class Quote(Shot):
    kind = "quote"; card = True

    def build_bg(self, c):
        col = self.spec.get("bg", "#14101A"); c.drawRect(skia.Rect(-W, -H, 2 * W, 2 * H), sp(radial(960, 540, 1300, [hx(shade(col, 1.5)), hx(col), hx(shade(col, .5))], [0, .6, 1])))
        self.info = {}

    def world(self, c, t):
        self.draw_bg(c); txt = self.spec.get("text", ""); au = self.spec.get("author", ""); sub = self.spec.get("sub", "")
        col = colr(self.spec.get("color"), '#FFF6DC'); gold = GOLD
        a = K(t, self.t0 + .1, .5)
        for sx in (0, 1):  # big drawn quotation marks
            px = 200 if sx == 0 else 1720; py = 200 if sx == 0 else 880
            if NARROW: px = 960 - self.cw / 2 + 50 if sx == 0 else 960 + self.cw / 2 - 130
            for k in (0, 1):
                cx = px + k * 70; p = skia.Path(); p.addCircle(cx, py, 26); c.drawPath(p, fp(gold, 255 * a)); q = skia.Path(); q.moveTo(cx - 26, py); q.quadTo(cx - 20, py + 70, cx - 62, py + 90); q.lineTo(cx - 30, py + 4); q.close(); c.drawPath(q, fp(gold, 255 * a))
        if self.sh["sents"]:
            s0, _ = self.tl.sent_span(self.sh["sents"][0]); s1 = self.tl.sent_span(self.sh["sents"][-1])[1]; t0, d = s0, max(.4, s1 - s0 - .2)
        else: t0, d = self.t0 + .2, 1.2
        typed(c, txt, t, t0, d, self.spec.get("size", 96) if not NARROW else min(self.spec.get("size", 96), 78), col, y=H / 2 - (50 if au else 0), max_w=1400 if not NARROW else self.cw - 90)
        if au and t > t0 + d * .8:
            ka = K(t, t0 + d * .8, .4); r_ = is_rtl(au)
            label(c, "— " + au if not r_ else au + " —", 960, 790, fit_size(au, 70, 1200 if not NARROW else self.cw - 50, FONT_HAND), gold, font=FONT_HAND, align='center', skew=0, alpha=ka)
            if sub: label(c, sub, 960, 860, fit_size(sub, 44, 1200 if not NARROW else self.cw - 50), '#C8BE9A', align='center', skew=0, alpha=ka)

    def default_zoom(self): return 1.03


# ---------------------------------------------------------------- portrait
class Portrait(Shot):
    kind = "portrait"; vig = .55

    def __init__(self, *a):
        super().__init__(*a); self.setname = "void"; self.night = False; self.time = "day"; self.t_in = self.cue(self.spec.get("at"), .1); self.events.append(("paper", self.t_in))

    def build_bg(self, c):
        wall = self.spec.get("wall", "#6A2F3A"); c.drawRect(skia.Rect(-W, -H, 2 * W, 2 * H), sp(radial(960, 520, 1200, [hx(shade(wall, 1.35)), hx(wall), hx(shade(wall, .55))], [0, .6, 1])))
        for i in range(-3, 30): c.drawLine(i * 90, -300, i * 90, H + 300, ink(5, shade(wall, .85), 110))
        self.info = {}

    def world(self, c, t):
        self.draw_bg(c); k = back(K(t, self.t_in, .6), 1.3); fx0, fy0, fx1, fy1 = 700, 80, 1220, 590
        if NARROW: k *= .86
        c.save(); c.translate(960, 335); c.scale(k, k); c.translate(-960, -335)
        rect(c, fx0 - 40, fy0 - 40, fx1 + 40, fy1 + 40, '#C9A04A', LW * 1.2); rect(c, fx0 - 14, fy0 - 14, fx1 + 14, fy1 + 14, '#8A6A2A', LW * .8)
        bg = self.spec.get("backdrop", '#C9B88A'); c.drawRect(skia.Rect(fx0, fy0, fx1, fy1), sp(linear(0, fy0, 0, fy1, [hx(shade(bg, 1.15)), hx(shade(bg, .8))])))
        c.save(); c.clipRect(skia.Rect(fx0, fy0, fx1, fy1))
        who = self.spec.get("who")
        if who: draw_char(c, 960, 905, 1.45, self.cast[who], face=-.25, eyes='dot', mouth='smile', arms=('down', 'down'), bob=2 + 2 * math.sin(t * 3), clock=t)
        c.restore(); c.restore()
        name = self.spec.get("name", ""); sub = self.spec.get("sub", ""); dates = self.spec.get("dates", ""); pa = K(t, self.t_in + .5, .35)
        if pa > 0:
            pw = max(text_w(name, 70, FONT_HAND) if name else 0, 560) + 80
            if NARROW: pw = self.cw - 30
            c.save(); c.translate(960, 690); c.scale(pa, pa)
            rect(c, -pw / 2, -64, pw / 2, 112, '#E8C45A', LW, r=14)
            if name: label(c, name, 0, 12, fit_size(name, 76, pw - 60, FONT_HAND), INK, font=FONT_HAND, align='center', skew=0)
            line2 = " · ".join(x for x in (dates, sub) if x)
            if line2: label(c, line2, 0, 76, fit_size(line2, 44, pw - 60), '#5A3A1E', align='center', skew=0)
            c.restore()

    def default_zoom(self): return 1.04


# ---------------------------------------------------------------- image (your own picture)
_IMG = {}


class ImageShot(Shot):
    kind = "image"; vig = .5

    def __init__(self, *a):
        super().__init__(*a); self.setname = "void"; self.night = False; self.time = "day"; f = self.spec.get("file", "")
        P = getattr(self.tl, "P", "."); cand = [f, os.path.join(P, f), os.path.join(P, "assets", f)]; self.path = next((p for p in cand if f and os.path.isfile(p)), None)
        if self.path and self.path not in _IMG: _IMG[self.path] = skia.Image.open(self.path)
        self.img = _IMG.get(self.path)
        if not self.img: self.tl.warn.append(f"shot {self.sh['k']}: image '{f}' not found (put it in <project>/assets/): a placeholder is drawn")
        self.cap = self.spec.get("caption")

    def build_bg(self, c): self.info = SETS["void"](c, {"color": self.spec.get("color", "#EBDDBB"), "floor": False})

    def world(self, c, t):
        if self.spec.get("frame") == "archive": return self._archive(c, t)
        self.draw_bg(c); u = K(t, self.t0, max(.5, self.t1 - self.t0)); style = self.spec.get("frame", "polaroid"); pad = 70 if style == "polaroid" else 14 if style == "ink" else 0
        bx0, by0, bx1, by1 = (300, 70, 1620, 770) if self.cap or style == "polaroid" else (160, 70, 1760, 1010)
        if NARROW:
            hw_ = self.cw / 2 - (60 if style == "polaroid" else 20); bx0, bx1 = 960 - hw_, 960 + hw_; by0, by1 = (150, 150 + (hw_ * 2) * 1.12) if (self.cap or style == "polaroid") else (90, 1010)
        z = lerp(1.0, float(self.spec.get("zoom", 1.14)), ease(u)); w_, h_ = bx1 - bx0, by1 - by0
        k = back(K(t, self.t0, .45), 1.2)
        c.save(); c.translate((bx0 + bx1) / 2, (by0 + by1) / 2); c.scale(k, k); c.rotate(float(self.spec.get("tilt", -1.2)) if style == "polaroid" else 0); c.translate(-(bx0 + bx1) / 2, -(by0 + by1) / 2)
        if style in ("polaroid", "ink"):
            for i, a_ in enumerate((40, 30, 20)): c.drawRect(skia.Rect(bx0 - pad + 14 + i * 8, by0 - pad + 14 + i * 8, bx1 + pad + 14 + i * 8, by1 + pad + 84 + i * 8), fp((0, 0, 0), a_))
            c.drawRect(skia.Rect(bx0 - pad, by0 - pad, bx1 + pad, by1 + pad + (70 if style == "polaroid" else 0)), fp('#F9F5E8')); c.drawRect(skia.Rect(bx0 - pad, by0 - pad, bx1 + pad, by1 + pad + (70 if style == "polaroid" else 0)), ink(LW))
        c.save(); c.clipRect(skia.Rect(bx0, by0, bx1, by1))
        if self.img:
            iw, ih = self.img.width(), self.img.height(); sc = max(w_ / iw, h_ / ih) if self.spec.get("fit", "cover") == "cover" else min(w_ / iw, h_ / ih); sc *= z
            px = float(self.spec.get("pan", [0, 0])[0]) * u * 80; py = float(self.spec.get("pan", [0, 0])[1]) * u * 80
            dw, dh = iw * sc, ih * sc; cx, cy = (bx0 + bx1) / 2 + px, (by0 + by1) / 2 + py
            c.drawImageRect(self.img, skia.Rect(cx - dw / 2, cy - dh / 2, cx + dw / 2, cy + dh / 2), skia.SamplingOptions(skia.FilterMode.kLinear))
        else:
            c.drawRect(skia.Rect(bx0, by0, bx1, by1), fp('#BFB59A')); label(c, "IMAGE", 960, 520, 160, '#8A7F66', font=MARKER, align='center', skew=0)
        c.restore(); c.drawRect(skia.Rect(bx0, by0, bx1, by1), ink(LW * .8))
        if self.cap:
            a = K(t, self.t0 + .5, .35); label(c, self.cap, 960, by1 + pad + 18 if style == "polaroid" else by1 + 60, fit_size(self.cap, 76, 1300 if not NARROW else self.cw - 50, FONT_HAND), INK, font=FONT_HAND, align='center', skew=0, alpha=a)
        c.restore()

    def _archive(self, c, t):
        """4.29: a real archive photograph: the picture dimmed behind, the photo framed in the middle with a slow push-in,
        then what happened (with its date) and where the photo comes from, under it ("caption", "credit")."""
        c.drawRect(skia.Rect(-W, -H, 2 * W, 2 * H), fp('#0A0A0C')); u = K(t, self.t0, max(.5, self.t1 - self.t0)); L = skia.SamplingOptions(skia.FilterMode.kLinear)
        a_in = ease(K(t, self.t0, .5))
        if self.img:
            iw, ih = self.img.width(), self.img.height(); sc = max(W / iw, H / ih) * 1.08
            c.drawImageRect(self.img, skia.Rect(960 - iw * sc / 2, 540 - ih * sc / 2, 960 + iw * sc / 2, 540 + ih * sc / 2), L, skia.Paint(Alpha=int(70 * a_in)))
        bx0, by0, bx1, by1 = 200, 56, 1720, 836
        if self.img:   # the frame follows the photo's own shape (no crop of a tall picture)
            r = iw / ih; bw, bh = bx1 - bx0, by1 - by0
            if r < bw / bh: nw = bh * r; bx0, bx1 = 960 - nw / 2, 960 + nw / 2
            else: nh = bw / r; by0, by1 = 446 - nh / 2, 446 + nh / 2
        k = lerp(.94, 1.0, ease_out(K(t, self.t0, .6)))
        c.save(); c.translate(960, 446); c.scale(k, k); c.translate(-960, -446)
        for i, a_ in enumerate((60, 40, 24)): c.drawRect(skia.Rect(bx0 - 14 + 10 + i * 6, by0 - 14 + 12 + i * 6, bx1 + 14 + 10 + i * 6, by1 + 14 + 12 + i * 6), fp((0, 0, 0), int(a_ * a_in)))
        c.drawRect(skia.Rect(bx0 - 14, by0 - 14, bx1 + 14, by1 + 14), fp('#EFE6CF', int(255 * a_in)))
        c.save(); c.clipRect(skia.Rect(bx0, by0, bx1, by1))
        if self.img:
            z = lerp(1.0, float(self.spec.get("zoom", 1.12)), ease(u)); sc = max((bx1 - bx0) / iw, (by1 - by0) / ih) * z
            px, py = (float(v) * u * 60 for v in self.spec.get("pan", [0, 0]))
            cx, cy = (bx0 + bx1) / 2 + px, (by0 + by1) / 2 + py
            c.drawImageRect(self.img, skia.Rect(cx - iw * sc / 2, cy - ih * sc / 2, cx + iw * sc / 2, cy + ih * sc / 2), L, skia.Paint(Alpha=int(255 * a_in)))
        c.restore(); c.restore()
        c.drawRect(skia.Rect(0, 860, W, H), sp(linear(0, 860, 0, 900, [skia.Color(10, 10, 12, 0), skia.Color(10, 10, 12, 235)])))
        if self.cap:
            a = K(t, self.t0 + .45, .4); label(c, self.cap, 960, 948, fit_size(self.cap, 62, 1700), '#FFFFFF', align='center', skew=0, alpha=a)
        src = self.spec.get("credit")
        if src:
            a = K(t, self.t0 + .75, .4); label(c, src, 960, 1022, fit_size(src, 34, 1500), '#B9B1A1', align='center', skew=0, alpha=a)

    def default_zoom(self): return 1.02


# ---------------------------------------------------------------- outro
class Outro(Shot):
    kind = "outro"; card = True

    def build_bg(self, c):
        col = self.spec.get("bg", "#0B0B12"); c.drawRect(skia.Rect(-W, -H, 2 * W, 2 * H), fp(col)); self.info = {}

    def world(self, c, t):
        self.draw_bg(c); u = t - self.t0; title = self.spec.get("text", ""); lines = self.spec.get("lines", [])
        cm = bool(self.spec.get("comment")); bold = self.spec.get("font") == "bold"   # 4.26: "font": "bold" (Lalezar) for documentaries
        tf = FONT_HAND
        if bold:
            from . import yemen2 as _Y2; tf = _Y2.numf()
        if title:   # 4.26: the title stays inside the frame (it used to slide above the top edge)
            ts = fit_size(title, (130 if not cm else 104) if not NARROW else 96, 1600 if not NARROW else self.cw - 40, tf)
            ty = (240 - min(u * 40, 50)) if lines else 300
            label(c, title, 960, ty, ts, '#FFFFFF', font=tf, align='center', skew=0, alpha=K(t, self.t0, .5))
        y = 460 + (250 if cm else 0)
        for i, ln in enumerate(lines):
            a = K(t, self.t0 + .4 + i * .35, .4); f_ = tf if bold else None
            label(c, str(ln), 960, y + i * 84, fit_size(str(ln), 58, 1500 if not NARROW else self.cw - 40, *( [tf] if bold else [])), colr(self.spec.get("color"), GOLD) if i % 2 == 0 else '#E8E0C8', align='center', skew=0, alpha=a, **({"font": f_} if bold else {}))

        if cm: comment_icon(c, 960, 410, K(t, self.t0 + .2, .5), t)

    def default_zoom(self): return 1.02


def comment_icon(c, x, y, u, t):
    """4.14: a big comment bubble with three typing dots, for the 'write your opinion in the comments' end card."""
    if u <= 0: return
    k = back(u, 1.5); c.save(); c.translate(x, y); c.scale(k, k)
    p = skia.Path(); p.addRRect(skia.RRect.MakeRectXY(skia.Rect(-170, -110, 170, 90), 46, 46))
    tail = skia.Path(); tail.moveTo(-90, 80); tail.lineTo(-130, 150); tail.lineTo(-30, 88); tail.close()
    c.drawPath(tail, fp(GOLD)); c.drawPath(tail, ink(LW * 1.2)); c.drawPath(p, fp(GOLD)); c.drawPath(p, ink(LW * 1.2))
    for i in range(3):
        b = max(0.0, math.sin((t * 5 - i * .7))) * 16; circ(c, -80 + i * 80, -10 - b, 22, '#1A1A22', LW * .5)
    c.restore()


EXTRA_KINDS = dict(scene=Scene, caravan=Caravan, battle=Battle, timeline=Timeline_, quote=Quote, portrait=Portrait, image=ImageShot, outro=Outro)

from .shots_ai import AI_KINDS  # noqa: E402
EXTRA_KINDS.update(AI_KINDS)
