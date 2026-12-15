"""Arrows, marks and signs you can put on ANY shot (or a geomap) to point at things.

In story.json, on any shot:   "arrows": [ { "type": "arrow", "from": [400, 700], "to": [900, 500], "at": "word" }, ... ]
Positions are 1920x1080 design pixels ([x, y]); on a geomap they can also be a city, e.g. "from": "Riyadh", or {"lat":.., "lon":..}.
Every mark takes:  at (cue word, default: right away)  color (name or #hex)  s (scale)  rot (degrees)  text  size  sfx (sound name)

 type            what it is                                              main fields
 arrow           drawn-on arrow, straight or curved                      from, to, bend (0..0.5), style solid|dash|dots, width
 block_arrow     chunky bouncing arrow (points right, rot turns it)      x, y, rot
 circle          marker circle drawn round something                     x, y, r, ry
 underline       wavy underline                                          x, y, w
 box             marker rectangle                                        x, y, w, h
 cross  check    X mark / tick                                           x, y
 star  exclaim  question  burst  heart  bolt  sparkle                    x, y, text (burst / star / number can carry text)
 number          numbered badge                                          x, y, n
 pin             map pin (teardrop)                                      x, y, text
 target          bullseye                                                x, y
 warning         triangle sign with !                                    x, y
 no              prohibition sign (circle + slash)                       x, y
 stop            octagon STOP sign (generic)                             x, y, text
 sign            board on a post                                         x, y, text
 signpost        post with direction boards                              x, y, texts: ["Riyadh 400", "Jeddah 800"]
 flag            pole + waving flag                                      x, y, color
 lens            magnifier ring that zooms in on a spot                  x, y, r
 cursor          mouse pointer that clicks                               x, y
 compass         north arrow                                             x, y
"""
import math
import skia
from .kit import *
from . import geo
from . import i18n

NAMED = {"red": '#E8503A', "green": '#4EC27A', "blue": '#3A8EE8', "yellow": '#FFD54A', "orange": '#FF8A2E', "white": '#FFFFFF', "black": '#1C1B22', "pink": '#FF6FA8',
         "purple": '#8E5AE0', "lime": '#B6F04A', "cyan": '#38D0E8', "gold": '#F2B84A'}
i18n.STR["ar"].update(stop="قف", go="انطلق", mark_here="هنا")
i18n.STR["en"].update(stop="STOP", go="GO", mark_here="HERE")


def col(m, default='#E8503A'):
    v = m.get("color"); return NAMED.get(v, v) if v else default


def _pt(shot, v):
    if v is None: return None
    vm = getattr(shot, "vmap", None) if not hasattr(shot, "view") else None  # narrow frame: x written for 16:9 is mapped like the actors
    if isinstance(v, (list, tuple)): return (vm(float(v[0])) if vm else float(v[0])), float(v[1])
    if isinstance(v, dict) and "x" in v and "y" in v: return (vm(float(v["x"])) if vm else float(v["x"])), float(v["y"])
    view = getattr(shot, "view", None)
    if view is None: raise ValueError(f"arrow position {v!r}: city names only work on a geomap")
    p = geo.resolve_place(v); return view.xy(p["lon"], p["lat"])


def prepare(shot, m):
    m = dict(m); m["_t"] = shot.cue(m.get("at"), .05)
    if "sfx" in m: shot.extra_sfx.append((m["sfx"], m["_t"]))
    else: shot.events.append(("pop" if m.get("type") not in ("arrow",) else "whoosh", m["_t"]))
    for k in ("from", "to"): m["_" + k] = _pt(shot, m.get(k))
    if "city" in m or "lat" in m:
        p = _pt(shot, {k: m[k] for k in ("city", "lat", "lon") if k in m} if "city" not in m else m["city"]); m["x"], m["y"] = p
    elif "x" in m and hasattr(shot, "vmap") and not hasattr(shot, "view"): m["x"] = shot.vmap(float(m["x"]))
    return m


def _wob(i, a=2.0): return math.sin(i * 1.7) * a


def _stroke(c, pts, w, color, a=255):
    if len(pts) < 2: return
    path = skia.Path.Polygon(pts, False)
    p = ink(w + 9, INK, a); p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join); c.drawPath(path, p)
    q = ink(w, color, a); q.setStrokeCap(skia.Paint.kRound_Cap); q.setStrokeJoin(skia.Paint.kRound_Join); c.drawPath(path, q)


def _head(c, tip, ang, size, color):
    p = skia.Path(); p.moveTo(tip[0], tip[1])
    p.lineTo(tip[0] - size * math.cos(ang - .5), tip[1] - size * math.sin(ang - .5)); p.lineTo(tip[0] - size * .62 * math.cos(ang), tip[1] - size * .62 * math.sin(ang))
    p.lineTo(tip[0] - size * math.cos(ang + .5), tip[1] - size * math.sin(ang + .5)); p.close(); shape(c, p, color, LW * .8)


def _star_path(cx, cy, r, n=5, inner=.45, rot=-90):
    pts = []
    for i in range(n * 2):
        a = math.radians(rot + i * 180 / n); rr = r if i % 2 == 0 else r * inner; pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return pts


def draw(shot, c, t, m):
    ty = m.get("type", "arrow"); u = t - m["_t"]
    if u < 0: return
    col_ = col(m); s = m.get("s", 1.0); rot = m.get("rot", 0)
    k = back(K(t, m["_t"], .35), 1.7)
    x, y = m.get("x", 960), m.get("y", 540)

    def at_(fn, rotate=True):
        c.save(); c.translate(x, y); c.rotate(rot) if rotate else None; c.scale(s * k, s * k); fn(); c.restore()

    if ty in ("arrow", "curved"):
        p0, p1 = m["_from"], m["_to"]
        if p0 is None or p1 is None: raise ValueError("arrow needs 'from' and 'to'")
        d = math.hypot(p1[0] - p0[0], p1[1] - p0[1]) or 1; f = K(t, m["_t"], m.get("dur", .55)); f = ease(f)
        bend = m.get("bend", 0.0); mx, my = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2; nx, ny = (p1[1] - p0[1]) / d, -(p1[0] - p0[0]) / d
        cx, cy = mx + nx * d * bend, my + ny * d * bend
        pts = [((1 - i / 40) ** 2 * p0[0] + 2 * (1 - i / 40) * (i / 40) * cx + (i / 40) ** 2 * p1[0], (1 - i / 40) ** 2 * p0[1] + 2 * (1 - i / 40) * (i / 40) * cy + (i / 40) ** 2 * p1[1]) for i in range(41)]
        n = max(2, int(40 * f) + 1); part = pts[:n]; w = m.get("width", 14) * s; style = m.get("style", "solid")
        head_sz = m.get("head", 54) * s
        if style == "dots":
            for i in range(0, len(part), 2): c.drawCircle(part[i][0], part[i][1], w * .55, fp(col_)); c.drawCircle(part[i][0], part[i][1], w * .55, ink(LW * .5))
        elif style == "dash":
            for i in range(0, len(part) - 1, 3): _stroke(c, [part[i], part[min(i + 1, len(part) - 1)]], w, col_)
        else: _stroke(c, part[:-2] if f >= 1 else part, w, col_)
        if f >= .98 and not m.get("no_head"):
            a, b = pts[-4], pts[-1]; _head(c, b, math.atan2(b[1] - a[1], b[0] - a[0]), head_sz, col_)
        if m.get("text"):
            label(c, m["text"], cx, cy + (-40 if ny < 0 else 70), fit_size(m["text"], m.get("size", 56), 520), col_ if m.get("text_color") is None else m["text_color"], align='center', stroke=9, skew=-.1, alpha=K(t, m["_t"] + .3, .25))
    elif ty == "block_arrow":
        bob = 16 * math.sin(u * 6)
        def f():
            c.translate(bob, 0); poly(c, [(-90, -26), (10, -26), (10, -62), (92, 0), (10, 62), (10, 26), (-90, 26)], col_, LW)
            c.drawPath(skia.Path.Polygon([(-82, -16), (0, -16), (0, -50), (60, -10)], False), ink(5, '#FFFFFF', 120))
        at_(f)
    elif ty == "circle":
        r = m.get("r", 120) * s; ry = m.get("ry", r); f = ease(K(t, m["_t"], .5)); sweep = 380 * f
        c.save(); c.translate(x, y); c.rotate(-18)
        for (w, cc) in ((m.get("width", 12) + 9, INK), (m.get("width", 12), col_)):
            p = ink(w, cc); p.setStrokeCap(skia.Paint.kRound_Cap); c.drawArc(skia.Rect(-r, -ry, r, ry), -60, sweep, False, p)
        c.restore()
        if m.get("text") and f > .6: label(c, m["text"], x, y + ry + 70, fit_size(m["text"], m.get("size", 56), 520), col_, align='center', stroke=9, skew=-.1)
    elif ty == "underline":
        w_ = m.get("w", 400) * s; f = ease(K(t, m["_t"], .4)); n = int(30 * f) + 2
        pts = [(x - w_ / 2 + w_ * i / 30, y + math.sin(i * .9) * 6 + (i / 30) * -8) for i in range(n)]; _stroke(c, pts, m.get("width", 12), col_)
    elif ty == "box":
        w_, h_ = m.get("w", 400) * s, m.get("h", 220) * s; f = ease(K(t, m["_t"], .5)); x0, y0, x1, y1 = x - w_ / 2, y - h_ / 2, x + w_ / 2, y + h_ / 2
        pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0 - 6)]; tot = [math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(4)]; L = sum(tot) * f; out = [pts[0]]; acc = 0
        for i in range(4):
            if acc + tot[i] <= L: out.append(pts[i + 1]); acc += tot[i]
            else:
                r_ = (L - acc) / tot[i]; out.append((pts[i][0] + (pts[i + 1][0] - pts[i][0]) * r_, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * r_)); break
        _stroke(c, out, m.get("width", 12), col_)
    elif ty == "cross":
        def f(): _stroke(c, [(-50, -50), (50, 50)], 22, col if False else '#E8503A' if not m.get("color") else col_); _stroke(c, [(50, -50), (-50, 50)], 22, '#E8503A' if not m.get("color") else col_)
        at_(f)
    elif ty == "check":
        def f(): _stroke(c, [(-56, 4), (-14, 48), (62, -50)], 24, '#4EC27A' if not m.get("color") else col_)
        at_(f)
    elif ty in ("star", "burst", "sparkle"):
        def f():
            if ty == "burst":
                pts = _star_path(0, 0, 150, 12, .72, -90 + math.sin(u * 4) * 3); poly(c, pts, m.get("color") and col_ or '#FFD54A', LW)
                if m.get("text"): label(c, m["text"], 0, 18, fit_size(m["text"], m.get("size", 64), 230), INK, align='center', skew=-.1)
            elif ty == "sparkle":
                p = skia.Path(); p.moveTo(0, -70); p.quadTo(8, -8, 70, 0); p.quadTo(8, 8, 0, 70); p.quadTo(-8, 8, -70, 0); p.quadTo(-8, -8, 0, -70); p.close(); shape(c, p, m.get("color") and col_ or '#FFF3B0', LW * .8)
            else:
                poly(c, _star_path(0, 0, 80), m.get("color") and col_ or '#FFD54A', LW)
                if m.get("text"): label(c, m["text"], 0, 150, fit_size(m["text"], m.get("size", 50), 300), INK, align='center', stroke=8, stroke_col='#FFFFFF', skew=-.1)
        at_(f)
    elif ty in ("exclaim", "question"):
        ch = "!" if ty == "exclaim" else "?"
        def f(): label(c, ch, 0, 70, 220, col_, font=MARKER if 'MARKER' in globals() else None, align='center', stroke=14, skew=-.1)
        at_(f)
    elif ty == "heart":
        def f():
            p = skia.Path(); p.moveTo(0, 60); p.cubicTo(-110, -10, -60, -90, 0, -34); p.cubicTo(60, -90, 110, -10, 0, 60); p.close(); shape(c, p, m.get("color") and col_ or '#FF4F6E', LW)
        at_(f)
    elif ty == "bolt":
        def f(): poly(c, [(10, -90), (-50, 10), (-6, 10), (-24, 90), (50, -16), (4, -16)], m.get("color") and col_ or '#FFD54A', LW)
        at_(f)
    elif ty == "number":
        def f(): circ(c, 0, 0, 60, col_, LW); label(c, str(m.get("n", 1)), 0, 24, 76, '#FFFFFF', align='center', stroke=0, skew=0)
        at_(f)
    elif ty == "pin":
        def f():
            p = skia.Path(); p.moveTo(0, 0); p.cubicTo(-70, -70, -50, -150, 0, -150); p.cubicTo(50, -150, 70, -70, 0, 0); p.close(); shape(c, p, col_, LW); circ(c, 0, -98, 20, '#FFFFFF', LW * .7)
            if m.get("text"): label(c, m["text"], 0, 70, fit_size(m["text"], m.get("size", 50), 360), INK, align='center', stroke=9, stroke_col='#FFFFFF', skew=0)
        at_(f, False)
    elif ty == "target":
        def f():
            for r_, cc in ((100, '#FFFFFF'), (74, '#E8503A'), (48, '#FFFFFF'), (22, '#E8503A')): circ(c, 0, 0, r_, cc, LW * .8)
        at_(f)
    elif ty == "warning":
        def f(): poly(c, [(0, -100), (96, 70), (-96, 70)], '#FFD54A', LW); label(c, "!", 0, 50, 120, INK, align='center', skew=0)
        at_(f)
    elif ty == "no":
        def f(): circ(c, 0, 0, 92, '#FFFFFF', LW); p = ink(24, '#E8503A'); c.drawCircle(0, 0, 76, p) if False else None; c.drawCircle(0, 0, 76, ink(18, '#E8503A', 255)) if False else None; _stroke(c, [(-60, 60), (60, -60)], 20, '#E8503A')
        def f2(): f(); c.drawArc(skia.Rect(-80, -80, 80, 80), 0, 360, False, ink(18, '#E8503A'))
        at_(f2)
    elif ty == "stop":
        def f():
            poly(c, [(math.cos(math.radians(22.5 + i * 45)) * 100, math.sin(math.radians(22.5 + i * 45)) * 100) for i in range(8)], '#C8242C', LW)
            txt = m.get("text", i18n.T("stop")); label(c, txt, 0, 22, fit_size(txt, 64, 160), '#FFFFFF', align='center', skew=0)
        at_(f)
    elif ty == "sign":
        def f():
            rect(c, -14, 0, 14, 240, '#8A6A44', LW * .8); txt = m.get("text", ""); w_ = max(220, len(txt) * 34); rect(c, -w_ / 2, -90, w_ / 2, 10, m.get("color") and col_ or '#2F6B45', LW, r=10)
            label(c, txt, 0, -20, fit_size(txt, 52, w_ - 30), '#FFFFFF', align='center', skew=0)
        at_(f, False)
    elif ty == "signpost":
        def f():
            rect(c, -12, -150, 12, 260, '#8A6A44', LW * .8)
            for i, txt in enumerate(m.get("texts", [])[:5]):
                d_ = -1 if i % 2 else 1; w_ = max(240, len(txt) * 30); y_ = -140 + i * 78
                poly(c, [(-w_ / 2 + 8 * d_ * -1 if False else -w_ / 2 - (30 if d_ < 0 else 0), y_ - 30), (w_ / 2 + (30 if d_ > 0 else 0), y_ - 30), (w_ / 2 + (30 if d_ > 0 else 0) + (0 if d_ > 0 else 0), y_ + 30), (-w_ / 2 - (30 if d_ < 0 else 0), y_ + 30)] if False else
                     ([(-w_ / 2, y_ - 30), (w_ / 2, y_ - 30), (w_ / 2 + 36, y_), (w_ / 2, y_ + 30), (-w_ / 2, y_ + 30)] if d_ > 0 else [(w_ / 2, y_ - 30), (-w_ / 2, y_ - 30), (-w_ / 2 - 36, y_), (-w_ / 2, y_ + 30), (w_ / 2, y_ + 30)]), '#F4E8C0', LW * .8)
                label(c, txt, 0, y_ + 16, fit_size(txt, 40, w_ - 20), INK, align='center', skew=0)
        at_(f, False)
    elif ty == "flag":
        def f():
            rect(c, -6, -200, 6, 40, '#8A6A44', LW * .7); p = skia.Path(); p.moveTo(6, -200)
            for i in range(1, 7): p.lineTo(6 + i * 18, -200 + 7 * math.sin(u * 6 + i))
            for i in range(6, 0, -1): p.lineTo(6 + i * 18, -130 + 7 * math.sin(u * 6 + i))
            p.lineTo(6, -130); p.close(); shape(c, p, col_, LW * .8)
        at_(f, False)
    elif ty == "lens":
        r = m.get("r", 130) * s; f = ease(K(t, m["_t"], .4))
        c.save(); c.translate(x, y); c.scale(f + .001, f + .001); p = skia.Path(); p.addCircle(0, 0, r); c.drawPath(p, fp((200, 235, 255), 70)); c.drawPath(p, ink(16, INK)); c.drawPath(p, ink(9, '#C9A04A'))
        line(c, r * .7, r * .7, r * 1.4, r * 1.4, 26, INK); line(c, r * .7, r * .7, r * 1.4, r * 1.4, 15, '#7A4A2A'); c.drawArc(skia.Rect(-r * .8, -r * .8, r * .8, r * .8), 200, 50, False, ink(8, '#FFFFFF', 200)); c.restore()
    elif ty == "cursor":
        press = (u % 1.6) > 1.1; pos = (0, 0)
        def f():
            c.translate(0, 8 if press else 0); poly(c, [(0, 0), (0, 96), (24, 74), (42, 118), (62, 108), (44, 66), (76, 66)], '#FFFFFF', LW)
            if press:
                for r_ in (50, 80): c.drawCircle(0, 0, r_ * ((u % 1.6) - 1.1) * 2.2, ink(5, '#3A8EE8', 200))
        at_(f, False)
    elif ty == "compass":
        def f():
            circ(c, 0, 0, 62, '#F4EFE2', LW); poly(c, [(0, -50), (14, 0), (0, 10), (-14, 0)], '#C8242C', LW * .6); poly(c, [(0, 50), (14, 0), (0, -10), (-14, 0)], '#2A2A34', LW * .6)
            label(c, "N", 0, -76, 40, INK, align='center', skew=0)
        at_(f)
    else:
        raise ValueError(f"unknown arrow type '{ty}'. Known: arrow, block_arrow, circle, underline, box, cross, check, star, exclaim, question, burst, heart, bolt, sparkle, number, pin, target, warning, no, stop, sign, signpost, flag, lens, cursor, compass")


TYPES = ("arrow", "block_arrow", "circle", "underline", "box", "cross", "check", "star", "exclaim", "question", "burst", "heart", "bolt", "sparkle", "number", "pin", "target",
         "warning", "no", "stop", "sign", "signpost", "flag", "lens", "cursor", "compass")
