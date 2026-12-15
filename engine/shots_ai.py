"""Cinematic documentary cards (dark, themed): chapter cards and tech info cards. Added for the AI-war documentary.

chapter   chapter card that lives inside the silence already present in the voice track: n, text (title), sub ("الفصل الأول"), en (optional English),
          theme (world|rise|us|cn|chip|energy|globe|end), icons [names] drawn small at the sides. Animates inside the card unit's own time window.
techcard  dark infographic card: headline {text, en, at}, icons [{name, label, en, at}], theme, meters [{label, en, frac, at}] (frac = bar fill 0-1, no numbers shown),
          note (small line under).
"""
import math
import skia
from .kit import *
from .sets import SETS
from .shots import Shot, colr
from .fx import typed
from .props import draw_prop

THEMES = dict(
    world=('#050B1A', '#10264F', '#5FC8FF'), rise=('#070B18', '#1A1F4A', '#9B6BFF'), us=('#050A1C', '#14306B', '#E5384B'), cn=('#14060A', '#4A0F14', '#F2C14E'),
    chip=('#04070F', '#0A2A4A', '#2FE0FF'), energy=('#050A14', '#0B3A4A', '#37E6C8'), globe=('#050914', '#121C48', '#6FA8FF'), end=('#04060E', '#161A3A', '#F2C14E'),
    tech=('#050914', '#0D1F45', '#33D6FF'), dc=('#030812', '#0A2448', '#4FB8FF'), lab=('#06101A', '#103A4A', '#7DF0D8'))


def _bg(c, theme, seed=0):
    a, b, acc = THEMES.get(theme, THEMES['tech'])
    c.drawRect(skia.Rect(-W, -H, 2 * W, 2 * H), sp(linear(0, 0, 0, H, [hx(a), hx(b), hx(a)], [0, .55, 1])))
    c.drawRect(skia.Rect(-W, -H, 2 * W, 2 * H), sp(radial(960, 520, 900, [hx(acc, 70), hx(acc, 0)])))
    for i in range(-2, 24):  # perspective-free grid
        c.drawLine(i * 100, -100, i * 100, H + 100, ink(1.5, acc, 26)); c.drawLine(-100, i * 100 - 40, W + 100, i * 100 - 40, ink(1.5, acc, 20))


def _data_lines(c, t, theme, n=14):
    acc = THEMES.get(theme, THEMES['tech'])[2]
    for i in range(n):
        y = 90 + i * 74 + 18 * math.sin(i * 1.7); sp_ = 140 + 40 * (i % 4); x = (t * sp_ + i * 233) % (W + 600) - 300
        c.drawLine(x, y, x + 150 + 40 * (i % 3), y, ink(3, acc, 70)); circ(c, x + 150 + 40 * (i % 3), y, 5, acc, 0)


class Chapter(Shot):
    kind = "chapter"; card = True

    def __init__(self, *a):
        super().__init__(*a); self.setname = "void"; self.night = False
        if self.sh["sents"]: self.w0, self.w1 = self.tl.sent_span(self.sh["sents"][0])
        else: self.w0, self.w1 = self.t0 + .1, self.t0 + 2.6
        self.events.append(("whoosh", self.w0)); self.events.append(("whoosh", self.w1 - .3))

    def build_bg(self, c): _bg(c, self.spec.get("theme", "world")); self.info = {}

    def world(self, c, t):
        th = self.spec.get("theme", "world"); acc = THEMES.get(th, THEMES['world'])[2]; self.draw_bg(c); _data_lines(c, t, th)
        w0, w1 = self.w0, self.w1; u_in = K(t, w0 - .05, .55); u_out = K(t, w1 - .40, .40); vis = ease(u_in) * (1 - ease(u_out))
        if t < w0 - .05 or vis <= 0: return
        sl = (1 - ease_out(u_in)) * 80 - ease(u_out) * 60  # slides up in, drifts up out
        for i, nm in enumerate(self.spec.get("icons", [])[:4]):
            side = -1 if i % 2 == 0 else 1; row = i // 2; x = 960 + side * (700 - row * 60); y = 330 + row * 400 + sl
            c.save(); c.translate(x, y); c.scale(.55, .55); c.translate(-x, -y)
            c.saveLayerAlpha(None, int(150 * vis)); draw_prop(c, nm, x, y, 1.0, t); c.restore(); c.restore()
        # number ring
        r = 92 * back(u_in, 1.6); cx, cy = 960, 300 + sl
        if r > 4:
            circ(c, cx, cy, r, '#0B1530', 0); c.drawCircle(cx, cy, r, ink(8, acc, int(255 * vis)))
            c.drawArc(skia.Rect(cx - r - 18, cy - r - 18, cx + r + 18, cy + r + 18), -90, 360 * ease(K(t, w0, 1.2)), False, ink(4, '#FFFFFF', int(200 * vis)))
            label(c, str(self.spec.get("n", 1)), cx, cy + 34, 110, '#FFFFFF', font=MARKER, align='center', skew=0, alpha=vis)
        sub = self.spec.get("sub", "")
        label(c, sub, 960, 505 + sl, 64, acc, font=KALAM, align='center', skew=0, alpha=vis)
        title = self.spec.get("text", ""); size = fit_size(title, 150, 1500, FONT_HAND)
        label(c, title, 960, 680 + sl, size, '#FFFFFF', font=FONT_HAND, align='center', skew=0, alpha=vis, stroke=0)
        wl = (text_w(title, size, FONT_HAND) + 80) * ease(K(t, w0 + .15, .6))
        c.drawLine(960 - wl / 2, 725 + sl, 960 + wl / 2, 725 + sl, ink(6, acc, int(255 * vis)))
        en = self.spec.get("en")
        if en: label(c, en, 960, 820 + sl, fit_size(en, 62, 1400, KALAM), '#CFE8FF', font=KALAM, align='center', skew=0, alpha=vis * K(t, w0 + .3, .4))

    def default_zoom(self): return 1.04


class TechCard(Shot):
    kind = "techcard"; vig = .5

    def __init__(self, *a):
        super().__init__(*a); self.setname = "void"; self.night = False
        ic = self.spec.get("icons", []); n = len(ic); xs = {1: [960], 2: [640, 1280], 3: [440, 960, 1480], 4: [330, 770, 1190, 1590]}.get(n, [960])
        self.icons = [dict(d, t=self.cue(d.get("at"), .08 + .2 * i), x=d.get("x", xs[i] if i < len(xs) else 960), y=d.get("y", 560)) for i, d in enumerate(ic)]
        if NARROW:
            slot = (860 - 440) / max(1, n)
            for i, d in enumerate(self.icons): d["x"] = 960 if n == 1 else 800; d["y"] = 440 + slot * (i + .5) if n > 1 else (690 if self.spec.get("headline") else 560); d["sc"] = min(.55, max(.3, (slot - 20) / 330)) if n > 1 else (.8 if self.spec.get("headline") else .95)
        hd = self.spec.get("headline"); self.hd = dict(hd, t=self.cue(hd.get("at"), .02)) if hd else None
        self.meters = [dict(m, t=self.cue(m.get("at"), .15 + .2 * i)) for i, m in enumerate(self.spec.get("meters", []))]
        st = self.spec.get("stats", []); self.stats = [dict(m, t=self.cue(m.get("at"), .1 + .3 * i)) for i, m in enumerate(st)]
        self.events += [("tick", m["t"]) for m in self.stats]
        pl = self.spec.get("plates", []); n = len(pl); self.plates = []
        for i, d in enumerate(pl):
            per = 3 if n > 4 else 2 if n > 2 else n; row, col_ = divmod(i, per); cnt = per if row == (n - 1) // per and n % per == 0 or row < (n - 1) // per else n - row * per
            if row == (n - 1) // per: cnt = n - row * per
            else: cnt = per
            x = 960 + (col_ - (cnt - 1) / 2) * 540; y = 520 + row * 220 if n > 2 else 600
            if NARROW: x = 960; y = 450 + i * 125
            self.plates.append(dict(d, t=self.cue(d.get("at"), .1 + .25 * i), x=x, y=y))

    def build_bg(self, c): _bg(c, self.spec.get("theme", "tech")); self.info = {}

    def world_n(self, c, t):
        th = self.spec.get("theme", "tech"); acc = THEMES.get(th, THEMES['tech'])[2]; self.draw_bg(c); _data_lines(c, t, th, 10); cw = VW - 70
        if self.hd:
            a = K(t, self.hd["t"], .4)
            if a > 0:
                tx = self.hd["text"]; size = 74; lines = wrap(tx, size, cw)
                while len(lines) > 3 and size > 50: size -= 6; lines = wrap(tx, size, cw)
                for i, ln in enumerate(lines): label(c, ln, 960, 290 + i * size * 1.15 + (1 - ease_out(a)) * 30, size, '#FFFFFF', font=KALAM, align='center', skew=0, alpha=a)
                yy = 290 + (len(lines) - 1) * size * 1.15 + 38
                c.drawLine(960 - 170 * ease(a), yy, 960 + 170 * ease(a), yy, ink(5, acc, int(255 * a)))
                if self.hd.get("en"): label(c, self.hd["en"], 960, yy + 52, fit_size(self.hd["en"], 40, cw, KALAM), '#BFE3FF', font=KALAM, align='center', skew=0, alpha=a)
        for d in self.icons:
            if t < d["t"]: continue
            k = back(K(t, d["t"], .4), 1.6); fl = 6 * math.sin((t - d["t"]) * 2.1); sc = d.get("s", d["sc"]); y = d["y"]
            one = len(self.icons) == 1; ix = 960 if one else 800
            c.drawOval(skia.Rect(ix - 120 * sc, y + 150 * sc, ix + 120 * sc, y + 185 * sc), fp(acc, 40, blur=14))
            draw_prop(c, d["name"], ix, y + fl, sc * k, t, **{x: v for x, v in d.items() if x not in ("name", "x", "y", "s", "sc", "at", "t", "label", "en")})
            lx, ly, lw = (960, y + 150 * sc + 62, cw) if one else (1072, y + 8, 300)
            if d.get("label"): label(c, d["label"], lx, ly, fit_size(d["label"], 62 if one else 54, lw, KALAM), '#FFFFFF', font=KALAM, align='center', skew=0, alpha=K(t, d["t"] + .2, .25))
            if d.get("en"): label(c, d["en"], lx, ly + 46, fit_size(d["en"], 38 if one else 32, lw, KALAM), '#9FD6FF', font=KALAM, align='center', skew=0, alpha=K(t, d["t"] + .3, .25))
        for d in self.plates:
            if t < d["t"]: continue
            k = back(K(t, d["t"], .35), 1.4); c.save(); c.translate(960, d["y"]); c.scale(k, k)
            rect(c, -265, -52, 265, 52, '#0B1B3A', 4, r=20, v=acc); c.drawRect(skia.Rect(-265, -52, -249, 52), fp(acc))
            label(c, d["text"], 8, 12, fit_size(d["text"], 56, 450, KALAM), '#FFFFFF', font=KALAM, align='center', skew=0)
            if d.get("en"): label(c, d["en"], 8, 44, fit_size(d["en"], 30, 450, KALAM), '#9FD6FF', font=KALAM, align='center', skew=0)
            c.restore()
        ns = len(self.stats)
        for i, m in enumerate(self.stats):
            if t < m["t"]: continue
            y0 = 620 if ns == 1 else 520 + i * 240; u = ease_out(K(t, m["t"], m.get("dur", 1.6))); pu = pop(K(t, m["t"], .3)); to = m["to"]; val = to * u
            txt = f"{m.get('prefix', '')}{round(val):,}{m.get('suffix', '')}" if to >= 100 else f"{m.get('prefix', '')}{val:.1f}{m.get('suffix', '')}"
            full = f"{m.get('prefix', '')}{to:,}{m.get('suffix', '')}"; size = fit_size(full, 200, cw, MARKER)
            c.save(); c.translate(960, y0); c.scale(pu, pu); label(c, txt, 0, 0, size, colr(m.get("color"), acc), font=MARKER, align='center', skew=0, stroke=0); c.restore()
            if m.get("label"): label(c, m["label"], 960, y0 + 90, fit_size(m["label"], 52, cw - 60, KALAM), '#FFFFFF', font=KALAM, align='center', skew=0, alpha=K(t, m["t"] + .4, .3))
            if m.get("en"): label(c, m["en"], 960, y0 + 142, fit_size(m["en"], 36, cw, KALAM), '#9FD6FF', font=KALAM, align='center', skew=0, alpha=K(t, m["t"] + .5, .3))

    def world(self, c, t):
        if NARROW: return self.world_n(c, t)
        th = self.spec.get("theme", "tech"); acc = THEMES.get(th, THEMES['tech'])[2]; self.draw_bg(c); _data_lines(c, t, th, 8)
        if self.hd:
            a = K(t, self.hd["t"], .4)
            if a > 0:
                tx = self.hd["text"]; sz = fit_size(tx, 104, 1400, KALAM); label(c, tx, 960, 190 + (1 - ease_out(a)) * 30, sz, '#FFFFFF', font=KALAM, align='center', skew=0, alpha=a)
                c.drawLine(960 - 220 * ease(a), 225, 960 + 220 * ease(a), 225, ink(5, acc, int(255 * a)))
                if self.hd.get("en"): label(c, self.hd["en"], 960, 300, fit_size(self.hd["en"], 52, 1500, KALAM), '#BFE3FF', font=KALAM, align='center', skew=0, alpha=a)
        ny = 560 if not self.meters else 480
        for d in self.icons:
            if t < d["t"]: continue
            k = back(K(t, d["t"], .4), 1.6); fl = 7 * math.sin((t - d["t"]) * 2.1); n = len(self.icons); sc = d.get("s", {1: 1.25, 2: 1.15, 3: 1.0, 4: .8}.get(n, 1.0))
            y = d["y"] if not self.meters else d["y"] - 60
            c.drawOval(skia.Rect(d["x"] - 150 * sc, y + 150 * sc, d["x"] + 150 * sc, y + 190 * sc), fp(acc, 40, blur=14))
            draw_prop(c, d["name"], d["x"], y + fl, sc * k, t, **{x: v for x, v in d.items() if x not in ("name", "x", "y", "s", "at", "t", "label", "en")})
            ly = y + 215 * sc + 50; wmax = {1: 900, 2: 560, 3: 480, 4: 380}.get(n, 480)
            if d.get("label"): label(c, d["label"], d["x"], ly, fit_size(d["label"], 70, wmax, KALAM), '#FFFFFF', font=KALAM, align='center', skew=0, alpha=K(t, d["t"] + .2, .25))
            if d.get("en"): label(c, d["en"], d["x"], ly + 62, fit_size(d["en"], 44, wmax, KALAM), '#9FD6FF', font=KALAM, align='center', skew=0, alpha=K(t, d["t"] + .3, .25))
        for d in self.plates:
            if t < d["t"]: continue
            k = back(K(t, d["t"], .35), 1.4); c.save(); c.translate(d["x"], d["y"]); c.scale(k, k)
            rect(c, -250, -80, 250, 80, '#0B1B3A', 4, r=22, v=acc); c.drawRect(skia.Rect(-250, -80, -232, 80), fp(acc))
            label(c, d["text"], 10, 8, fit_size(d["text"], 66, 470, KALAM), '#FFFFFF', font=KALAM, align='center', skew=0)
            if d.get("en"): label(c, d["en"], 10, 58, fit_size(d["en"], 36, 470, KALAM), '#9FD6FF', font=KALAM, align='center', skew=0)
            c.restore()
        ns = len(self.stats)
        for i, m in enumerate(self.stats):
            if t < m["t"]: continue
            x = 960 if ns == 1 else (520 if i == 0 else 1400); u = ease_out(K(t, m["t"], m.get("dur", 1.6))); pu = pop(K(t, m["t"], .3))
            to = m["to"]; val = to * u; txt = f"{m.get('prefix', '')}{round(val):,}{m.get('suffix', '')}" if to >= 100 else f"{m.get('prefix', '')}{val:.1f}{m.get('suffix', '')}"
            full = f"{m.get('prefix', '')}{to:,}{m.get('suffix', '')}"; size = fit_size(full, 230, 800 if ns > 1 else 1500, MARKER)
            c.save(); c.translate(x, 560); c.scale(pu, pu); label(c, txt, 0, 0, size, colr(m.get("color"), acc), font=MARKER, align='center', skew=0, stroke=0); c.restore()
            if m.get("label"): label(c, m["label"], x, 690, fit_size(m["label"], 68, 800 if ns > 1 else 1400, KALAM), '#FFFFFF', font=KALAM, align='center', skew=0, alpha=K(t, m["t"] + .4, .3))
            if m.get("en"): label(c, m["en"], x, 760, fit_size(m["en"], 44, 800 if ns > 1 else 1400, KALAM), '#9FD6FF', font=KALAM, align='center', skew=0, alpha=K(t, m["t"] + .5, .3))
        for i, m in enumerate(self.meters):
            if t < m["t"]: continue
            y = 780 + i * 110; u = ease_out(K(t, m["t"], 1.0)); w = 1100
            rect(c, 410, y - 34, 410 + w, y + 24, '#0B1530', 3, r=12, v=acc)
            if m.get("frac", .5) * u > 0: rect(c, 414, y - 30, 414 + (w - 8) * m.get("frac", .5) * u, y + 20, colr(m.get("color"), acc), 0, r=10)
            label(c, m["label"], 1500, y + 16, fit_size(m["label"], 52, 400, KALAM), '#FFFFFF', font=KALAM, align='left' if False else 'center', skew=0, alpha=K(t, m["t"], .3))
            if m.get("en"): label(c, m["en"], 220, y + 16, fit_size(m["en"], 40, 300, KALAM), '#9FD6FF', font=KALAM, align='center', skew=0, alpha=K(t, m["t"], .3))
        if self.spec.get("note"): label(c, self.spec["note"], 960, 1010, fit_size(self.spec["note"], 40, 1500, KALAM), '#8FB4D8', font=KALAM, align='center', skew=0, alpha=K(t, self.t0 + .6, .5))

    def default_zoom(self): return 1.05


AI_KINDS = dict(chapter=Chapter, techcard=TechCard)
