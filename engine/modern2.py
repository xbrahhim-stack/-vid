"""Modern war kit II (PRO 4.21): a tear-off date calendar, a city bombed at night, a firefight from behind cover, jets and a helicopter,
real flags, a Baghdad skyline, a courtroom, and four close-up inserts (breaking news, the most-wanted cards, a tally of failed raids, an
investigation board with red string). Hooked from modern.setup / draw_pre / draw_post; the calendar from epic.draw_years.

Story keys:
  "dates": [{"at": unit | "12.5s", "date": "2003-03-20", "label": "بداية الحرب"}]   a tear-off calendar, top left (day, month, year; a page
           flips at each new date; "2006" or "2003-12" for a year or a month only).  Shot "date": "2003-04-09" works too.  Replaces "years".
Shot keys:
  "skyline":  {"city": "baghdad", "y": horizon, "night": false, "arch": true, "domes": true, "palms": true, "s": 1.0}
              the Victory Arch (two fists holding crossed swords), domes and minarets, palms and flat roofs, on the horizon
  "bombing":  {"at": cue, "until": cue, "tracers": 5, "missiles": 3, "siren": true, "skyline": true}
              the night a city is bombed: anti-aircraft tracers sweep the sky, missiles fall, blasts light the city, an air-raid siren
  "firefight": {"at": cue, "until": cue, "left": {"role": "us_soldier", "n": 3}, "right": {"role": "iraqi_soldier", "n": 3},
                "cover": "sandbags" | "wall", "s": .5}   soldiers behind cover pop up and fire: muzzle flashes, tracers, gunfire
  "aircraft": [{"type": "jet", "at": cue, "dur": 1.6, "y": 260, "dir": 1, "n": 2, "s": .5},
               {"type": "heli", "x": 960, "y": 330, "at": cue, "until": cue, "enter": true, "light": true, "s": .55}]
              jets cross the sky with contrails; a helicopter flies in and hovers, rotor turning, a searchlight sweeping the ground
  "court":    {"cage": "<actor id>", "judge": "<actor id>", "gavel_at": cue, "room": true}
              wood-panelled courtroom, the defendant in a cage of bars, the judge behind a raised bench, the gavel strikes at the cue
  "flags": [{"design": "usa" | "uk" | "iraq2003" | "iraq", ...}]   real flags (existing flag key); vehicles / convoy "flag": "usa" fly a small one
  "insert": {"type": "news", "headline": "...", "ticker": "...", "who": "bush", "channel": "عاجل"}   a TV with breaking news
            {"type": "cards", "cards": [{"who": "saddam", "rank": "A", "suit": "spade", "name": "صدام حسين"}], "title": "المطلوبون"}
            {"type": "tally", "n": 12, "title": "غارات فاشلة", "dur": 4.0, "hit": null}   boxes crossed out one by one
            {"type": "board", "items": [{"who": "iraqi_man", "label": "السائق"}, {"label": "الدور", "place": true}], "dur": 4.0}"""
import math
import skia
from .kit import (fp, sp, ink, shape, rect, circ, oval, line, label, linear, radial, fit_size, shade, lerp, K, ease, ease_out,
                  W, H, LW, INK, GOLD, NARROW, make_look, draw_char, text_w, HEAD_CY)

MONTHS_AR = ["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو", "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"]
MONTHS_EN = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]


def _vis_half(shot):
    from . import epic as EP; return EP._vis_half(shot)


def _floor(shot): return (getattr(shot, "info", None) or {}).get("floor") or 1010


def back(u, k=1.4):
    from .kit import back as _b; return _b(u, k)


def _look(shot, who):
    """A cast look by actor id or a role name."""
    if not who: return None
    cast = getattr(shot, "cast", None) or {}
    if who in cast: return cast[who]
    for a in getattr(shot, "actors", []):
        if a.d.get("id") == who: return a.look
    try: return make_look({"role": who})
    except Exception: return None


def portrait(c, look, cx, cy, r, bg='#C9D3DC', x0=None, y0=None, x1=None, y1=None):
    """A head-and-shoulders photo of a look in the box (x0, y0, x1, y1) (default: a square of half-side r around cx, cy)."""
    x0 = cx - r if x0 is None else x0; y0 = cy - r if y0 is None else y0; x1 = cx + r if x1 is None else x1; y1 = cy + r if y1 is None else y1
    c.save(); c.clipRect(skia.Rect(x0, y0, x1, y1), doAntiAlias=True); c.drawRect(skia.Rect(x0, y0, x1, y1), fp(bg))
    if look:
        s = (y1 - y0) / 340; hx = (x0 + x1) / 2; hy = y0 + (y1 - y0) * .42
        draw_char(c, hx, hy - HEAD_CY * s, s, look, face=0, eyes='dot', mouth='flat', brow=-.15)
    c.restore()


def _star(cx, cy, r, ri=.42, rot=-90):
    p = skia.Path()
    for i in range(10):
        a = math.radians(rot + i * 36); rr = r if i % 2 == 0 else r * ri; (p.moveTo if i == 0 else p.lineTo)(cx + math.cos(a) * rr, cy + math.sin(a) * rr)
    p.close(); return p


# ================================================================== 1. the date calendar
def parse_date(v):
    """'2003-03-20' -> (2003, 3, 20); '2003-12' -> (2003, 12, None); 2006 -> (2006, None, None)."""
    if isinstance(v, dict): v = v.get("date")
    if isinstance(v, int): return (v, None, None)
    p = [int(x) for x in str(v).replace("/", "-").split("-") if x.strip()]
    return (p[0], p[1] if len(p) > 1 else None, p[2] if len(p) > 2 else None)


def date_spans(tl):
    from . import series as SER
    from .kit import FPS
    out = []
    for d in (tl.story or {}).get("dates", []) or []:
        at = d.get("at", 0); t = float(at[:-1]) if isinstance(at, str) and at.endswith("s") else SER._at(tl, at)
        out.append((t, parse_date(d), d.get("label", "")))
    for s in getattr(tl, "shots", []):
        dv = (s.get("spec") or {}).get("date")
        if dv is not None: out.append((s["f0"] / FPS, parse_date(dv), dv.get("label", "") if isinstance(dv, dict) else ""))
    return sorted(out, key=lambda z: z[0])


def _page(c, x0, y0, w, h, dt, st, ar):
    y, m, d = dt; hd = h * .27
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x0, y0, x0 + w, y0 + h), 12, 12), fp('#F6F2E8'))
    hdr = skia.Path(); hdr.addRRect(skia.RRect.MakeRectXY(skia.Rect(x0, y0, x0 + w, y0 + hd + 12), 12, 12))
    c.save(); c.clipRect(skia.Rect(x0, y0, x0 + w, y0 + hd)); c.drawPath(hdr, fp(st.get("color", "#C2261E"))); c.restore()
    if m and d:
        mt = MONTHS_AR[m - 1] if ar else MONTHS_EN[m - 1]
        label(c, mt, x0 + w / 2, y0 + hd * .74, fit_size(mt, hd * .62, w * .86), '#FFFFFF', align='center', skew=0)
        label(c, str(d), x0 + w / 2, y0 + hd + (h - hd) * .62, (h - hd) * .62, '#1A1A1E', align='center', skew=0)
        label(c, str(y), x0 + w / 2, y0 + h - (h - hd) * .07, (h - hd) * .2, '#5A5A60', align='center', skew=0)
    elif m:
        mt = MONTHS_AR[m - 1] if ar else MONTHS_EN[m - 1]
        label(c, mt, x0 + w / 2, y0 + hd * .74, fit_size(mt, hd * .62, w * .86), '#FFFFFF', align='center', skew=0)
        label(c, str(y), x0 + w / 2, y0 + hd + (h - hd) * .62, fit_size(str(y), (h - hd) * .44, w * .86), '#1A1A1E', align='center', skew=0)
    else:
        label(c, str(y), x0 + w / 2, y0 + hd + (h - hd) * .6, fit_size(str(y), (h - hd) * .5, w * .88), '#1A1A1E', align='center', skew=0)
    for rx in (x0 + w * .28, x0 + w * .72): c.drawCircle(rx, y0 + 4, 7, fp('#2A2A2E')); c.drawLine(rx, y0 - 8, rx, y0 + 4, ink(4, '#8A8A90'))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x0, y0, x0 + w, y0 + h), 12, 12), ink(3, '#1A1A1E'))


def draw_dates(shot, c, t):
    """-> True if the story uses dates (the year chip is then not drawn)."""
    tl = shot.tl; ds = date_spans(tl)
    if not ds: return False
    if shot.spec.get("no_year") or shot.spec.get("no_date") or shot.kind == "outro": return True
    cur = [d for d in ds if d[0] <= t + 1e-6]
    if not cur: return True
    t1, dt, lab = cur[-1]; prev = cur[-2][1] if len(cur) > 1 else None
    st = (tl.story or {}).get("date_card", {}); ar = (tl.story or {}).get("lang", "ar") == "ar"
    w = st.get("w", 132 if NARROW else 150); h = w * 1.18; x0, y0 = 24, 34
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x0 + 6, y0 + 8, x0 + w + 6, y0 + h + 8), 12, 12), fp((0, 0, 0), 90, blur=8))
    u = K(t, t1, .55)
    if prev and u < 1:   # the old page tears off: it folds up and away over the new one
        _page(c, x0, y0, w, h, dt, st, ar)
        k = ease(u); c.save(); c.translate(x0 + w / 2, y0); c.rotate(-18 * k); c.scale(1, max(.02, 1 - k)); c.translate(-(x0 + w / 2), -y0)
        c.saveLayerAlpha(None, int(255 * (1 - k * .6))); _page(c, x0, y0, w, h, prev, st, ar); c.restore(); c.restore()
    else: _page(c, x0, y0, w, h, dt, st, ar)
    if lab:
        sz = w * .2; lw_ = text_w(lab, sz) + 30; lx = x0; ly = y0 + h + 12
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(lx, ly, lx + max(w, lw_), ly + sz * 1.5), 8, 8), fp('#000000', 210))
        label(c, lab, lx + max(w, lw_) / 2, ly + sz * 1.08, sz, '#F2E6C6', align='center', skew=0)
    from . import syria as SY   # 4.23: "day N of 12" under the page (and under the label)
    SY.day_chip(shot, c, t, dt, x0, y0 + h + 12 + ((w * .2 * 1.5 + 8) if lab else 0), w, ar)
    return True


def date_events(shot):
    for t, _, _ in date_spans(shot.tl)[1:]:
        if shot.t0 - 1e-6 <= t < shot.t1: shot.events.append(("paper", t))


# ================================================================== 12. the Baghdad skyline
def victory_arch(c, x, y, s, col='#9A9AA2', night=False):
    """Two forearms rising from the ground, each fist holding a sword; the blades cross high over the road."""
    bronze = '#2A2A30' if night else '#7A5A34'; steel = '#3A3A44' if night else col; ol = '#101014' if night else INK
    for sg in (-1, 1):
        bx = x + sg * 260 * s
        rect(c, bx - 70 * s, y - 60 * s, bx + 70 * s, y, '#2E2E34' if night else '#C8B48A', LW * .6 * s, v=ol)             # plinth
        arm = skia.Path(); arm.moveTo(bx - 46 * s, y - 60 * s); arm.lineTo(bx - 30 * s + sg * -8 * s, y - 330 * s); arm.lineTo(bx + 34 * s + sg * -8 * s, y - 330 * s); arm.lineTo(bx + 50 * s, y - 60 * s); arm.close()
        shape(c, arm, bronze, LW * .6 * s, v=ol)
        circ(c, bx + sg * -8 * s, y - 356 * s, 46 * s, bronze, LW * .6 * s, v=ol)                                             # the fist
        bl = skia.Path(); hx = bx + sg * -8 * s; hy = y - 390 * s
        bl.moveTo(hx, hy); bl.quadTo(hx - sg * 120 * s, y - 760 * s, hx - sg * 420 * s, y - 690 * s)                           # a curved sabre over the road
        c.drawPath(bl, ink(30 * s, ol)); c.drawPath(bl, ink(20 * s, steel))
        c.drawLine(hx - 40 * s, hy + 6 * s, hx + 40 * s, hy + 6 * s, ink(14 * s, '#B8902E' if not night else '#3A3A40'))         # guard


def _palm(c, x, y, s, col, night):
    tr = skia.Path(); tr.moveTo(x - 7 * s, y); tr.quadTo(x + 12 * s, y - 120 * s, x + 4 * s, y - 230 * s); tr.lineTo(x + 14 * s, y - 230 * s); tr.quadTo(x + 22 * s, y - 120 * s, x + 7 * s, y); tr.close()
    c.drawPath(tr, fp('#1A1A1E' if night else '#7A5A3A'))
    for k in range(7):
        a = math.radians(-170 + k * 27); p = skia.Path(); tx, ty = x + 9 * s, y - 232 * s
        ex, ey = tx + math.cos(a) * 110 * s, ty + math.sin(a) * 60 * s + 40 * s
        p.moveTo(tx, ty); p.quadTo((tx + ex) / 2, ty - 30 * s, ex, ey); c.drawPath(p, ink(16 * s, '#141418' if night else col))


def _mosque(c, x, y, s, dome, night, ol):
    wall = '#24242A' if night else '#D9C9A0'
    rect(c, x - 150 * s, y - 150 * s, x + 150 * s, y, wall, LW * .5 * s, v=ol)
    d = skia.Path(); d.moveTo(x - 110 * s, y - 150 * s); d.cubicTo(x - 120 * s, y - 280 * s, x + 120 * s, y - 280 * s, x + 110 * s, y - 150 * s); d.close()
    shape(c, d, '#2A2A30' if night else dome, LW * .5 * s, v=ol); c.drawLine(x, y - 262 * s, x, y - 300 * s, ink(5 * s, ol))
    for mx in (x - 190 * s, x + 190 * s):
        rect(c, mx - 16 * s, y - 360 * s, mx + 16 * s, y, wall, LW * .45 * s, v=ol); rect(c, mx - 24 * s, y - 300 * s, mx + 24 * s, y - 286 * s, wall, LW * .4 * s, v=ol)
        cone = skia.Path(); cone.moveTo(mx - 16 * s, y - 360 * s); cone.lineTo(mx, y - 410 * s); cone.lineTo(mx + 16 * s, y - 360 * s); cone.close(); shape(c, cone, '#2A2A30' if night else dome, LW * .4 * s, v=ol)
    if night:
        for wx in (-90, -30, 30, 90): c.drawRect(skia.Rect(x + (wx - 9) * s, y - 100 * s, x + (wx + 9) * s, y - 70 * s), fp('#E8B860', 200))


def skyline(c, shot, o, t, night=None):
    hw = _vis_half(shot); fl = _floor(shot); y = float(o.get("y", fl - 230)); s = float(o.get("s", .62 if NARROW else 1.0))
    night = o.get("night", getattr(shot, "night", False)) if night is None else night; ol = '#0E0E12' if night else shade('#B8A27A', .55)
    x0, x1 = 960 - hw - 60, 960 + hw + 60; seed = 0
    for i in range(int((x1 - x0) / (70 * s)) + 1):   # flat roofs, a few with water tanks; lit windows at night
        bx = x0 + i * 70 * s; seed = (seed * 37 + 11) % 97; h = (60 + seed % 70) * s; w_ = (60 + seed % 30) * s
        rect(c, bx, y - h, bx + w_, y, '#18181E' if night else ('#CDB990' if i % 2 else '#BFA97E'), LW * .35 * s, v=ol)
        if seed % 3 == 0: rect(c, bx + w_ * .5, y - h - 22 * s, bx + w_ * .5 + 26 * s, y - h, '#22222A' if night else '#9A9AA2', LW * .3 * s, v=ol)
        if night and seed % 2: c.drawRect(skia.Rect(bx + 14 * s, y - h * .6, bx + 26 * s, y - h * .6 + 14 * s), fp('#E8B860', 190))
    if o.get("domes", True): _mosque(c, 960 + hw * .55, y, s * .8, o.get("dome_color", '#2E7FA8'), night, ol)
    if o.get("arch", True): victory_arch(c, 960 - hw * .25, y + 10 * s, s * (.55 if NARROW else .7), night=night)
    if o.get("palms", True):
        for k, px in enumerate((-.92, -.62, .15, .9)): _palm(c, 960 + hw * px, y + 14 * s, s * (.8 + .15 * (k % 2)), '#4E7A3A', night)


# ================================================================== 2. the night bombing
def bombing_plan(shot, o):
    t0 = o["_t"]; t1 = o["_t1"]; n = int(o.get("missiles", 3)); hw = _vis_half(shot)
    out = []
    for i in range(n):
        ti = lerp(t0 + .6, t1 - .4, (i + .5) / max(1, n)); bx = 960 + hw * (-.6 + 1.2 * ((i * .618 + .2) % 1))
        out.append((ti, bx))
    return out


def bombing_draw(c, shot, o, t):
    hw = _vis_half(shot); fl = _floor(shot); hy = float(o.get("y", fl - 230)); t0 = o["_t"]; bk = float(o.get("blast", .5 if NARROW else 1.0))
    if o.get("sky", True):
        c.drawRect(skia.Rect(-2000, -2000, W + 2000, hy + 40), sp(linear(0, 0, 0, hy, [skia.Color(6, 8, 20, 235), skia.Color(30, 22, 30, 220)])))
    flash = 0.0
    for ti, bx in bombing_plan(shot, o):
        if t >= ti: flash = max(flash, math.exp(-(t - ti) * 2.4))
    if flash > .02: c.drawRect(skia.Rect(-2000, -2000, W + 2000, hy + 40), sp(radial(960, hy, 1400, [skia.Color(255, 140, 50, int(150 * flash)), skia.Color(255, 90, 30, 0)]), blend=skia.BlendMode.kPlus))
    # anti-aircraft tracers: dotted streams sweeping the sky, flak bursting at the top
    n = int(o.get("tracers", 5))
    if t >= t0:
        for i in range(n):
            gx = 960 + hw * (-.85 + 1.7 * (i + .5) / n); a = math.radians(-90 + 26 * math.sin(t * .7 + i * 1.9)); ln = hy + 200
            for k in range(14):
                q = ((t - t0) * 1.6 + k / 14 + i * .37) % 1; px = gx + math.cos(a) * ln * q; py = hy + math.sin(a) * ln * q
                c.drawCircle(px, py, 4.5, fp('#FFC24A', int(255 * (1 - q * .6)))); c.drawCircle(px, py, 11, fp('#FF8A20', int(90 * (1 - q)), blur=6))
            ph = ((t - t0) * .9 + i * .41) % 1
            if ph < .25:
                fx, fy = gx + math.cos(a) * ln * .9, hy + math.sin(a) * ln * .9; k = ph / .25
                c.drawCircle(fx, fy, 10 + 40 * k, fp('#FFE08A', int(200 * (1 - k)), blur=4)); c.drawCircle(fx, fy, 30 + 60 * k, fp('#7A6A60', int(120 * (1 - k)), blur=10))
    if o.get("skyline", True): skyline(c, shot, o.get("city_opts", {}), t, night=True)
    for ti, bx in bombing_plan(shot, o):   # missiles fall (a bright head, a smoky trail), then the blast
        if ti - 1.3 <= t < ti:
            u = (t - (ti - 1.3)) / 1.3; sx, sy = bx + 420 * bk, -200; px, py = lerp(sx, bx, u), lerp(sy, hy - 10, u)
            for k in range(10): q = u - k * .03; c.drawCircle(lerp(sx, bx, q), lerp(sy, hy - 10, q), 6 + k * 2.4, fp('#9A9090', int(150 * (1 - k / 10)), blur=4)) if q > 0 else None
            c.drawCircle(px, py, 9, fp('#FFFFFF')); c.drawCircle(px, py, 26, fp('#FFB040', 160, blur=8))
        if t >= ti:
            a = t - ti
            if a < 2.6:
                r = (60 + 260 * (1 - math.exp(-a * 3))) * bk; k = max(0.0, 1 - a / 1.2)
                c.drawCircle(bx, hy - r * .4, r, fp('#FF7A20', int(220 * k), blur=14)); c.drawCircle(bx, hy - r * .4, r * .55, fp('#FFE08A', int(255 * k), blur=6))
            for j in range(6):   # smoke column rising
                g = min(1.0, a / 5.0); c.drawCircle(bx + math.sin(j * 2.1 + a) * 30 * bk, hy - (60 + j * 60 * (.4 + g)) * bk, (60 + j * 22) * (.5 + g) * bk, fp('#3A3438', int(170 * min(1, a * 2) * (1 - g * .3)), blur=12))


# ================================================================== 4. the firefight
def _sandbags(c, x0, x1, y, h, col='#B4A07A'):
    rows = 3; bh = h / rows
    for r in range(rows):
        w = 120; off = (r % 2) * w / 2; yy = y - (r + 1) * bh
        x = x0 - off
        while x < x1:
            a = max(x, x0 - 10); b = min(x + w, x1 + 10)
            if b > a + 20: c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(a, yy, b, yy + bh + 4), bh * .45, bh * .45), fp(col)); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(a, yy, b, yy + bh + 4), bh * .45, bh * .45), ink(LW * .45, shade(col, .55)))
            x += w


def _wall(c, x0, x1, y, h, col='#A8A49A'):
    p = skia.Path(); p.moveTo(x0, y); p.lineTo(x0, y - h * .9); n = 8
    for i in range(1, n + 1): p.lineTo(x0 + (x1 - x0) * i / n, y - h * (.8 + .2 * math.sin(i * 2.7)))
    p.lineTo(x1, y); p.close(); shape(c, p, col, LW * .6)
    for i in range(3): c.drawLine(x0 + (x1 - x0) * (.2 + .3 * i), y - h * .85, x0 + (x1 - x0) * (.24 + .3 * i), y - h * 1.05, ink(4, '#5A4A3A'))


def firefight_soldiers(shot, o):
    hw = _vis_half(shot); out = []
    for side, d in (("left", 1), ("right", -1)):
        g = o.get(side) or {}; n = int(g.get("n", 2 if NARROW else 3)); role = g.get("role", "us_soldier" if side == "left" else "iraqi_soldier")
        for i in range(n):
            x = 960 - d * hw * (.86 - (.3 if NARROW else .42) * i / max(1, n - 1)) if n > 1 else 960 - d * hw * .65
            out.append((side, d, x, role, i))
    return out


def rifleman(c, look, x, y, s, d, t, dy=0.0, flash=False, clip_y=None, pose='point'):
    """A soldier aiming a rifle toward d (clip_y: hide everything below, behind cover). -> the muzzle (world)."""
    c.save()
    if clip_y is not None: c.clipRect(skia.Rect(-4000, -4000, 8000, clip_y))
    c.translate(x, 0); c.scale(d, 1)
    draw_char(c, 0, y, s, look, face=.6, arms=('hold', pose), eyes='half', mouth='flat', brow=-.6, dy=dy, clock=t)
    mx, my = 330 * s, y + (dy - 312) * s
    c.drawLine(40 * s, y + (dy - 270) * s, mx, my, ink(18 * s, '#1E1E22')); c.drawLine(140 * s, y + (dy - 286) * s, 150 * s, y + (dy - 230) * s, ink(14 * s, '#1E1E22'))
    if flash:
        q = skia.Path(); q.addOval(skia.Rect(mx, my - 22 * s, mx + 90 * s, my + 22 * s)); c.drawPath(q, fp('#FFD060', 230)); c.drawCircle(mx + 14 * s, my, 14 * s, fp('#FFFFFF'))
    c.restore(); return x + d * mx, my


def firefight_draw(c, shot, o, t):
    s = float(o.get("s", .3 if NARROW else .5)); y = float(o.get("y", _floor(shot) - 10)); t0, t1 = o["_t"], o["_t1"]
    soldiers = firefight_soldiers(shot, o); muzzles = []
    for side, d, x, role, i in soldiers:
        look = _look(shot, role); seed = i * 1.7 + (0 if d > 0 else 3.1)
        up = .5 + .5 * math.sin((t - t0) * 2.2 + seed); firing = t0 <= t < t1 and up > .55
        dy = (1 - up) * 70
        mx, my = rifleman(c, look, x, y, s, d, t, dy, firing and int(t * 24 + i * 5) % 3 == 0, y - 40 * s)
        if firing: muzzles.append((mx, my, d, i))
    cov = o.get("cover", "sandbags"); ch = 250 * s
    for d in (1, -1):
        xs = [x for _, dd, x, _, _ in soldiers if dd == d]
        if not xs: continue
        a, b = min(xs) - 120 * s, max(xs) + 160 * s
        (_wall if cov == "wall" else _sandbags)(c, a, b, y + 6, ch)
    hw = _vis_half(shot)
    for mx_, my_, d, i in muzzles:   # tracers fly toward the other side
        q = ((t - t0) * 2.6 + i * .29) % 1; L = hw * 1.2; px = mx_ + d * L * q; py = my_ + math.sin(i * 3.3) * 40 * q
        c.drawLine(px - d * 70, py, px, py, ink(5, '#FFD46A', int(255 * (1 - q * .5)))); c.drawLine(px - d * 70, py, px, py, ink(14, '#FF9A30', int(80 * (1 - q))))


# ================================================================== 6. aircraft
def jet_shape(c, col='#8A929C'):
    """A fighter jet side view, ~520 long, nose at +x, origin at the middle."""
    dk = shade(col, .7)
    fu = skia.Path(); fu.moveTo(270, 0); fu.quadTo(200, -26, 80, -30); fu.lineTo(-210, -26); fu.lineTo(-250, -14); fu.lineTo(-250, 14); fu.lineTo(-200, 22); fu.lineTo(120, 20); fu.quadTo(220, 14, 270, 0); fu.close()
    wing = skia.Path(); wing.moveTo(40, 6); wing.lineTo(-150, 70); wing.lineTo(-190, 70); wing.lineTo(-120, 4); wing.close()
    fin = skia.Path(); fin.moveTo(-130, -26); fin.lineTo(-220, -110); fin.lineTo(-252, -110); fin.lineTo(-230, -20); fin.close()
    tp = skia.Path(); tp.moveTo(-170, 10); tp.lineTo(-250, 44); tp.lineTo(-262, 40); tp.lineTo(-236, 6); tp.close()
    shape(c, fin, dk, LW * .6); shape(c, fu, col, LW * .7); shape(c, wing, dk, LW * .6); shape(c, tp, dk, LW * .5)
    cp = skia.Path(); cp.moveTo(150, -20); cp.quadTo(110, -56, 40, -30); cp.close(); shape(c, cp, '#5A7A90', LW * .4)


def heli_shape(c, t, col='#4E5A44'):
    """A utility helicopter side view, nose at +x; rotor mast at (0, -110); ~640 long."""
    dk = shade(col, .7)
    boom = skia.Path(); boom.moveTo(-90, -70); boom.lineTo(-360, -60); boom.lineTo(-360, -36); boom.lineTo(-90, -20); boom.close(); shape(c, boom, col, LW * .6)
    fin = skia.Path(); fin.moveTo(-330, -60); fin.lineTo(-380, -150); fin.lineTo(-350, -150); fin.lineTo(-310, -60); fin.close(); shape(c, fin, dk, LW * .5)
    body = skia.Path(); body.moveTo(-110, -90); body.lineTo(110, -92); body.quadTo(220, -70, 230, 0); body.quadTo(220, 30, 150, 36); body.lineTo(-100, 36); body.quadTo(-140, 0, -110, -90); body.close()
    shape(c, body, col, LW * .7); rect(c, 120, -70, 205, -10, '#6A8AA0', LW * .4, r=10); rect(c, -40, -60, 60, 10, dk, LW * .4, r=6)
    for sx in (-90, 140): c.drawLine(sx, 36, sx - 10, 70, ink(LW * .5, INK))
    c.drawLine(-160, 70, 210, 70, ink(LW * .7, INK))
    rect(c, -20, -130, 20, -90, dk, LW * .4, r=6)
    c.drawOval(skia.Rect(-420, -118, 420, -102), fp('#20242A', 70))   # rotor disc blur
    ph = t * 38; L = 430
    for k in range(2):
        e = math.cos(ph + k * math.pi / 2); c.drawLine(-L * e, -110, L * e, -110, ink(9, '#1A1A1E'))
    tr = abs(math.cos(t * 50)) * 46 + 6; c.drawOval(skia.Rect(-372 - tr * .2, -96 - 46, -372 + tr * .2, -96 + 46), fp('#20242A', 90)); c.drawLine(-372, -96 - tr, -372, -96 + tr, ink(5, '#1A1A1E'))


def _trail(w, xa, xb):
    p = skia.Paint(AntiAlias=True, StrokeWidth=w, Style=skia.Paint.kStroke_Style, StrokeCap=skia.Paint.kRound_Cap)
    p.setShader(linear(xa, 0, xb, 0, [skia.Color(240, 240, 245, 150), skia.Color(240, 240, 245, 0)])); return p


def aircraft_items(shot):
    return getattr(shot, "aircraft_", [])


def heli_pos(shot, a, t):
    hw = _vis_half(shot); d = int(a.get("dir", 1)); x1 = float(a.get("x", 960)); y = float(a.get("y", 330))
    if a.get("enter", True):
        u = ease_out(K(t, a["_t"], float(a.get("in", 2.4)))); x = lerp(960 - d * (hw + 500), x1, u)
    else: x = x1; u = 1.0
    out = K(t, a["_t1"], 2.0) if a.get("leave") else 0.0
    if out > 0: x = lerp(x, 960 + d * (hw + 600), ease(out))
    return x, y + math.sin(t * 2.1) * 10, d, u


def aircraft_draw(c, shot, t):
    hw = _vis_half(shot)
    for a in aircraft_items(shot):
        typ = a.get("type", "jet"); s = float(a.get("s", .45 if NARROW else .55))
        if typ == "jet":
            dur = float(a.get("dur", 1.6)); u = K(t, a["_t"], dur)
            if not (0 < u < 1): continue
            d = int(a.get("dir", 1)); y = float(a.get("y", 260))
            for j in range(int(a.get("n", 2))):
                x = lerp(960 - d * (hw + 400 + j * 260 * s), 960 + d * (hw + 400 - j * 260 * s) + d * 600, u); yy = y + j * 70 * s
                c.drawLine(x - d * 260 * s, yy, x - d * 1160 * s, yy, _trail(10 * s, x - d * 260 * s, x - d * 1160 * s))
                c.save(); c.translate(x, yy); c.scale(s * d, s); jet_shape(c, a.get("color", '#8A929C'))
                c.drawCircle(-262, 0, 16 + 6 * math.sin(t * 60), fp('#FFB040', 220, blur=4)); c.restore()
        elif typ == "cargo":
            from . import syria as SY; SY.cargo_draw(c, shot, a, t)
        else:
            if t < a["_t"]: continue
            x, y, d, u = heli_pos(shot, a, t)
            c.save(); c.translate(x, y); c.rotate(d * (6 * (1 - u) + 1.5 * math.sin(t * 1.3))); c.scale(s * d, s); heli_shape(c, t, a.get("color", '#4E5A44')); c.restore()


def heli_light(c, shot, t):
    fl = _floor(shot)
    for a in aircraft_items(shot):
        if a.get("type") != "heli" or not a.get("light", True) or t < a["_t"]: continue
        x, y, d, u = heli_pos(shot, a, t); s = float(a.get("s", .45 if NARROW else .55))
        sx, sy = x + d * 60 * s, y + 40 * s; gx = sx + math.sin(t * .8) * 260; w_ = 150
        p = skia.Path(); p.moveTo(sx - 12, sy); p.lineTo(gx - w_, fl); p.lineTo(gx + w_, fl); p.lineTo(sx + 12, sy); p.close()
        c.drawPath(p, sp(linear(0, sy, 0, fl, [skia.Color(240, 245, 255, 40), skia.Color(240, 245, 255, 90)]), blend=skia.BlendMode.kPlus))
        c.drawOval(skia.Rect(gx - w_ - 30, fl - 40, gx + w_ + 30, fl + 40), sp(radial(gx, fl, w_ + 30, [skia.Color(255, 255, 240, 120), skia.Color(255, 255, 240, 0)]), blend=skia.BlendMode.kPlus))
        c.drawCircle(sx, sy, 10, fp('#FFFFFF'))


# ================================================================== 8. real flags
def _flag_map(pts_t, pts_b):
    n = len(pts_t) - 1
    def m(u, v):
        f = max(0.0, min(1.0, u)) * n; i = min(n - 1, int(f)); r = f - i
        tx = lerp(pts_t[i][0], pts_t[i + 1][0], r); ty = lerp(pts_t[i][1], pts_t[i + 1][1], r)
        bx = lerp(pts_b[i][0], pts_b[i + 1][0], r); by = lerp(pts_b[i][1], pts_b[i + 1][1], r)
        return lerp(tx, bx, v), lerp(ty, by, v)
    return m


def _uvpoly(c, m, pts, col, k=8):
    p = skia.Path(); first = True
    for j in range(len(pts)):
        (u0, v0), (u1, v1) = pts[j], pts[(j + 1) % len(pts)]
        for q in range(k):
            x, y = m(lerp(u0, u1, q / k), lerp(v0, v1, q / k)); (p.moveTo if first else p.lineTo)(x, y); first = False
    p.close(); c.drawPath(p, fp(col))


def _band(c, m, u0, u1, v0, v1, col): _uvpoly(c, m, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], col)


def _thick(c, m, a, b, w, col):
    """A diagonal / straight bar of half-width w (in v units, aspect-corrected) from a to b in uv space."""
    dx, dy = b[0] - a[0], (b[1] - a[1]) * .62; L = math.hypot(dx, dy) or 1; nx, ny = -dy / L * w, dx / L * w / .62
    _uvpoly(c, m, [(a[0] + nx, a[1] + ny), (b[0] + nx, b[1] + ny), (b[0] - nx, b[1] - ny), (a[0] - nx, a[1] - ny)], col)


FLAG_DESIGNS = ("usa", "uk", "iraq2003", "iraq", "syria", "syria_rev", "russia", "iran", "yemen", "south_yemen", "houthi")   # 4.23: Syria (old), the revolution flag, Russia, Iran; 4.26: Yemen, South Yemen, a plain Houthi banner


def flag_cloth(c, design, pts_t, pts_b, s=1.0):
    """Paint a real flag on the waving cloth whose top / bottom edges are pts_t / pts_b (from the pole outward)."""
    m = _flag_map(pts_t, pts_b); mir = c.getTotalMatrix().getScaleX() < 0
    from . import packs as _PK
    if design in _PK.FLAGS: _PK.draw_flag(c, m, _PK.FLAGS[design], s, _star, _band, _uvpoly); return   # 4.27: a flag from a data pack
    if design == "usa":
        for i in range(13): _band(c, m, 0, 1, i / 13, (i + 1) / 13, '#B22234' if i % 2 == 0 else '#FFFFFF')
        _band(c, m, 0, .4, 0, 7 / 13, '#3C3B6E')
        for r in range(5):
            for q in range(6 - (r % 2)):
                x, y = m(.035 + q * .066 + (r % 2) * .033, .06 + r * .1); c.drawCircle(x, y, 3.2 * s, fp('#FFFFFF'))
    elif design == "uk":
        _band(c, m, 0, 1, 0, 1, '#012169')
        for a, b in (((0, 0), (1, 1)), ((0, 1), (1, 0))): _thick(c, m, a, b, .1, '#FFFFFF')
        for a, b in (((0, 0), (1, 1)), ((0, 1), (1, 0))): _thick(c, m, a, b, .035, '#C8102E')
        _band(c, m, .42, .58, 0, 1, '#FFFFFF'); _band(c, m, 0, 1, .33, .67, '#FFFFFF')
        _band(c, m, .455, .545, 0, 1, '#C8102E'); _band(c, m, 0, 1, .4, .6, '#C8102E')
    elif design in ("iraq2003", "iraq"):
        _band(c, m, 0, 1, 0, 1 / 3, '#CE1126'); _band(c, m, 0, 1, 1 / 3, 2 / 3, '#FFFFFF'); _band(c, m, 0, 1, 2 / 3, 1, '#000000')
        g = '#007A3D'
        if design == "iraq2003":
            for u in (.25, .5, .75): x, y = m(u, .5); c.drawPath(_star(x, y, 16 * s), fp(g))
            wa, wb = m(.375, .52), m(.625, .52); right, left = (wa, wb) if wa[0] > wb[0] else (wb, wa)
            for word, (x, y) in (("الله", right), ("أكبر", left)): _flag_text(c, word, x, y, 26 * s, g, mir)
        else:
            x, y = m(.5, .52); _flag_text(c, "الله أكبر", x, y, 34 * s, g, mir)
    elif design in ("syria", "syria_rev"):   # 4.23
        top, star = ('#CE1126', '#007A3D') if design == "syria" else ('#007A3D', '#CE1126')
        _band(c, m, 0, 1, 0, 1 / 3, top); _band(c, m, 0, 1, 1 / 3, 2 / 3, '#FFFFFF'); _band(c, m, 0, 1, 2 / 3, 1, '#000000')
        for u in ((.33, .67) if design == "syria" else (.25, .5, .75)): x, y = m(u, .5); c.drawPath(_star(x, y, 15 * s), fp(star))
    elif design == "russia":
        _band(c, m, 0, 1, 0, 1 / 3, '#FFFFFF'); _band(c, m, 0, 1, 1 / 3, 2 / 3, '#0039A6'); _band(c, m, 0, 1, 2 / 3, 1, '#D52B1E')
    elif design == "yemen":   # 4.26
        _band(c, m, 0, 1, 0, 1 / 3, '#CE1126'); _band(c, m, 0, 1, 1 / 3, 2 / 3, '#FFFFFF'); _band(c, m, 0, 1, 2 / 3, 1, '#000000')
    elif design == "south_yemen":   # the flag the southern movement flies: stripes and a light-blue triangle with a red star
        _band(c, m, 0, 1, 0, 1 / 3, '#CE1126'); _band(c, m, 0, 1, 1 / 3, 2 / 3, '#FFFFFF'); _band(c, m, 0, 1, 2 / 3, 1, '#000000')
        _uvpoly(c, m, [(0, 0), (.36, .5), (0, 1)], '#4FA3D9'); x, y = m(.12, .5); c.drawPath(_star(x, y, 12 * s), fp('#CE1126'))
    elif design == "houthi":   # a plain banner, no slogan: white with red bands
        _band(c, m, 0, 1, 0, 1, '#F4F1E6'); _band(c, m, 0, 1, 0, .16, '#C8323A'); _band(c, m, 0, 1, .84, 1, '#C8323A')
        _band(c, m, .1, .9, .44, .56, '#C8323A')
    elif design == "iran":
        _band(c, m, 0, 1, 0, 1 / 3, '#239F40'); _band(c, m, 0, 1, 1 / 3, 2 / 3, '#FFFFFF'); _band(c, m, 0, 1, 2 / 3, 1, '#DA0000')
        x, y = m(.5, .5); r = 13 * s; e = skia.Path()   # the emblem, simplified: a red crescent-like tulip
        e.addCircle(x, y, r); c.drawPath(e, ink(4 * s, '#DA0000')); c.drawLine(x, y - r * 1.15, x, y + r * 1.15, ink(4 * s, '#DA0000'))


def _flag_text(c, txt, x, y, size, col, mir):
    c.save(); c.translate(x, y)
    if mir: c.scale(-1, 1)
    label(c, txt, 0, size * .36, size, col, align='center', skew=0); c.restore()


def mini_flag(c, design, px, py, t, s=1.0, d=-1, fw=150, fh=95):
    """A small flag on an antenna tip (px, py), flying toward d (in the current coordinates)."""
    n = 10; amp = 8 * s
    pts_t = [(px + d * fw * s * i / n, py + math.sin(t * 6 - i * .6) * amp * (i / n)) for i in range(n + 1)]
    pts_b = [(px + d * fw * s * i / n, py + fh * s + math.sin(t * 6 - i * .6 + .3) * amp * (i / n)) for i in range(n + 1)]
    p = skia.Path(); p.moveTo(*pts_t[0])
    for q in pts_t[1:]: p.lineTo(*q)
    for q in reversed(pts_b): p.lineTo(*q)
    p.close(); flag_cloth(c, design, pts_t, pts_b, s * .7); c.drawPath(p, ink(LW * .4 * s))


# ================================================================== 9. the courtroom
def _actor(shot, aid):
    for a in getattr(shot, "actors", []):
        if a.d.get("id") == aid: x = (a.ov or {}).get("x", a.x) if isinstance(getattr(a, "ov", None), dict) else a.x; return a, x
    return None, None


def court_room(c, shot, o, t):
    fl = _floor(shot)
    c.drawRect(skia.Rect(-2000, -2000, W + 2000, fl - 40), fp('#5A3A24'))
    for i in range(-6, 40): x = i * 120; c.drawRect(skia.Rect(x + 8, 120, x + 112, fl - 120), fp('#6E4A2E')); c.drawRect(skia.Rect(x + 8, 120, x + 112, fl - 120), ink(3, '#3A2414'))
    c.drawRect(skia.Rect(-2000, fl - 40, W + 2000, H + 2000), fp('#3A2A20'))
    c.drawRect(skia.Rect(-2000, fl - 130, W + 2000, fl - 110), fp('#3A2414'))
    a, x = _actor(shot, o.get("judge"))
    if a is not None:   # the emblem behind the judge
        ey = a.y - 820 * a.s
        c.drawCircle(x, ey, 90 * a.s, fp('#C9A227')); c.drawCircle(x, ey, 90 * a.s, ink(5, '#6A5214')); scales(c, x, ey, a.s * .9, '#3A2A10')


def scales(c, x, y, s, col):
    """The scales of justice."""
    c.drawLine(x, y - 60 * s, x, y + 50 * s, ink(7 * s, col)); c.drawLine(x - 34 * s, y + 52 * s, x + 34 * s, y + 52 * s, ink(9 * s, col))
    c.drawLine(x - 58 * s, y - 44 * s, x + 58 * s, y - 44 * s, ink(6 * s, col)); c.drawCircle(x, y - 64 * s, 8 * s, fp(col))
    for sg in (-1, 1):
        px = x + sg * 58 * s; c.drawLine(px, y - 44 * s, px - 22 * s, y, ink(3 * s, col)); c.drawLine(px, y - 44 * s, px + 22 * s, y, ink(3 * s, col))
        p = skia.Path(); p.moveTo(px - 28 * s, y); p.quadTo(px, y + 26 * s, px + 28 * s, y); p.close(); c.drawPath(p, fp(col))


def court_front(c, shot, o, t):
    a, x = _actor(shot, o.get("judge"))
    if a is not None:   # the bench in front of the judge, the gavel on it
        s = a.s; top = a.y - 240 * s; w = 330 * s
        rect(c, x - w, top, x + w, a.y + 6, '#6A4426', LW * .8, r=10); rect(c, x - w - 20 * s, top - 26 * s, x + w + 20 * s, top + 6 * s, '#4A2E18', LW * .7, r=8)
        rect(c, x - w * .7, top + 60 * s, x + w * .7, a.y - 40 * s, '#5A3820', LW * .5, r=6)
        gt = o.get("_gavel"); ang = -30
        if gt is not None:
            for st in (gt, gt + .45):
                if st - .35 <= t < st: ang = lerp(-30, -75, ease((t - st + .35) / .35))
                elif st <= t < st + .12: ang = lerp(-75, 0, (t - st) / .12)
                elif st + .12 <= t < st + .45: ang = lerp(0, -30, (t - st - .12) / .33)
        g = 1.6; bx = x + w * .55; by = top - 26 * s
        rect(c, bx - 50 * s * g, by - 16 * s * g, bx + 50 * s * g, by + 2 * s, '#3A2414', LW * .5, r=6)
        c.save(); c.translate(bx + 130 * s * g, by - 10 * s * g); c.rotate(ang)
        c.drawLine(0, 0, -120 * s * g, 0, ink(14 * s * g, '#2A1A0E')); c.drawLine(0, 0, -120 * s * g, 0, ink(9 * s * g, '#8A5A30'))
        rect(c, -160 * s * g, -30 * s * g, -96 * s * g, 30 * s * g, '#7A4A26', LW * .6, r=8); c.restore()
        if gt is not None and gt <= t < gt + .25: c.drawCircle(bx, by - 10 * s, 70 * s * (t - gt) / .25 + 20 * s, ink(4, '#FFFFFF', int(200 * (1 - (t - gt) / .25))))
    a, x = _actor(shot, o.get("cage"))
    if a is not None:   # the defendant's cage: bars in front of him
        s = a.s; w = 190 * s; top = a.y - 640 * s
        rect(c, x - w, a.y - 230 * s, x + w, a.y + 6, '#2A2A30', LW * .6, r=6)
        for i in range(9):
            bx = x - w + i * (2 * w) / 8; c.drawLine(bx, top, bx, a.y - 230 * s, ink(12 * s + 2, '#1A1A1E')); c.drawLine(bx - 2, top, bx - 2, a.y - 230 * s, ink(4 * s + 1, '#8A8A92'))
        c.drawLine(x - w - 8, top, x + w + 8, top, ink(18 * s + 2, '#1A1A1E')); c.drawLine(x - w - 8, top + (a.y - 230 * s - top) * .45, x + w + 8, top + (a.y - 230 * s - top) * .45, ink(10 * s + 2, '#2A2A30'))


# ================================================================== inserts: 5 news, 7 cards, 10 tally, 11 board
def ins_news(c, ins, t, t_in, shot):
    rect(c, -350, -260, 350, 250, '#141418', LW, r=26); c.drawRect(skia.Rect(-60, 250, 60, 300), fp('#141418')); rect(c, -150, 296, 150, 316, '#141418', LW * .6, r=8)
    x0, y0, x1, y1 = -318, -228, 318, 206
    c.save(); c.clipRect(skia.Rect(x0, y0, x1, y1))
    c.drawRect(skia.Rect(x0, y0, x1, y1), sp(linear(0, y0, 0, y1, [skia.Color(18, 48, 96), skia.Color(8, 20, 46)])))
    for i in range(8): c.drawLine(x0 + i * 100 + (t * 30) % 100, y0, x0 + i * 100 - 200 + (t * 30) % 100, y1, ink(30, '#FFFFFF', 10))
    look = _look(shot, ins.get("who"))
    if look: portrait(c, look, 0, 0, 0, bg='#2A4A7A', x0=-120, y0=-200, x1=200, y1=60)
    else: c.drawPath(_star(40, -70, 90), fp('#C9A227', 120))
    live = ins.get("live", "مباشر")
    rect(c, -300, -210, -300 + text_w(live, 30) + 50, -168, '#C2261E', 0, r=6); c.drawCircle(-286, -189, 7, fp('#FFFFFF', 255 if int(t * 2) % 2 else 80))
    label(c, live, -300 + (text_w(live, 30) + 50) / 2 + 8, -178, 30, '#FFFFFF', align='center', skew=0)
    k = ease_out(K(t, t_in + .35, .4)); ch = ins.get("channel", "عاجل"); hl = ins.get("headline", "")
    by = 70; c.save(); c.translate((1 - k) * 700, 0)
    rect(c, 170, by, 318, by + 66, '#C2261E', 0); label(c, ch, 244, by + 46, fit_size(ch, 40, 130), '#FFFFFF', align='center', skew=0)
    rect(c, x0, by, 170, by + 66, '#F4F4F6', 0); label(c, hl, 160, by + 46, fit_size(hl, 38, 470), '#141418', align='right', skew=0)
    c.restore()
    tk = ins.get("ticker", hl); ty = 156; c.drawRect(skia.Rect(x0, ty, x1, y1), fp('#0A0A0C'))
    tw = text_w(tk, 30) + 120; off = ((t - t_in) * 120) % tw
    for k_ in range(-1, 3): label(c, tk + "  ◆", x0 - tw + off + k_ * tw + tw, ty + 38, 30, '#F2D34A', align='right', skew=0)
    c.restore()
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x0, y0, x1, y1), 6, 6), ink(LW * .6, '#000000'))


SUITS = {"spade": ('♠', '#141418'), "club": ('♣', '#141418'), "heart": ('♥', '#C2261E'), "diamond": ('♦', '#C2261E')}


def suit_path(kind, cx, cy, r):
    p = skia.Path()
    if kind in ("heart", "spade"):
        sg = -1 if kind == "spade" else 1
        p.moveTo(cx, cy + sg * r); p.cubicTo(cx - r * 1.6, cy - sg * r * .2, cx - r * .6, cy - sg * r * 1.2, cx, cy - sg * r * .45)
        p.cubicTo(cx + r * .6, cy - sg * r * 1.2, cx + r * 1.6, cy - sg * r * .2, cx, cy + sg * r); p.close()
        if kind == "spade": q = skia.Path(); q.moveTo(cx, cy + r * .2); q.lineTo(cx - r * .45, cy + r * 1.15); q.lineTo(cx + r * .45, cy + r * 1.15); q.close(); p.addPath(q)
    elif kind == "diamond":
        p.moveTo(cx, cy - r); p.lineTo(cx + r * .7, cy); p.lineTo(cx, cy + r); p.lineTo(cx - r * .7, cy); p.close()
    else:
        for dx, dy in ((0, -.5), (-.5, .2), (.5, .2)): p.addCircle(cx + dx * r, cy + dy * r, r * .48)
        q = skia.Path(); q.moveTo(cx, cy); q.lineTo(cx - r * .4, cy + r * 1.1); q.lineTo(cx + r * .4, cy + r * 1.1); q.close(); p.addPath(q)
    return p


def _card(c, card, shot, w=300, h=420):
    rect(c, -w / 2, -h / 2, w / 2, h / 2, '#FBFAF6', LW * .7, r=24)
    kind = card.get("suit", "spade"); col = SUITS.get(kind, SUITS["spade"])[1]; rk = str(card.get("rank", "A"))
    for sg in (1, -1):
        c.save(); c.rotate(0 if sg == 1 else 180)
        label(c, rk, -w / 2 + 34, -h / 2 + 58, 48, col, align='center', skew=0); c.drawPath(suit_path(kind, -w / 2 + 34, -h / 2 + 88, 16), fp(col)); c.restore()
    look = _look(shot, card.get("who"))
    portrait(c, look, 0, 0, 0, bg='#D8D2C4', x0=-w / 2 + 64, y0=-h / 2 + 50, x1=w / 2 - 64, y1=h / 2 - 120)
    c.drawRect(skia.Rect(-w / 2 + 64, -h / 2 + 50, w / 2 - 64, h / 2 - 120), ink(3, '#5A5A60'))
    nm = card.get("name", "")
    if nm: label(c, nm, 0, h / 2 - 72, fit_size(nm, 34, w - 60), '#141418', align='center', skew=0)
    c.drawPath(suit_path(kind, 0, h / 2 - 36, 14), fp(col))


def _card_back(c, w=300, h=420):
    rect(c, -w / 2, -h / 2, w / 2, h / 2, '#FBFAF6', LW * .7, r=24); rect(c, -w / 2 + 18, -h / 2 + 18, w / 2 - 18, h / 2 - 18, '#2A3A6A', LW * .4, r=14)
    for i in range(-8, 9): c.drawLine(-w / 2 + 18, i * 40, w / 2 - 18, i * 40 + 120, ink(3, '#4A5A8A'))


def ins_cards(c, ins, t, t_in, shot):
    cards = ins.get("cards") or [{"who": "saddam", "rank": "A", "suit": "spade", "name": "صدام حسين"}]
    hero = int(ins.get("hero", 0)); n = len(cards); title = ins.get("title", "")
    if title: label(c, title, 0, -330, fit_size(title, 56, 640), '#F4EEDC', align='center', skew=0, stroke=6)
    fan = ease_out(K(t, t_in + .2, .6)); lift = ease(K(t, t_in + 1.0, .6))
    for i in range(n):
        if i == hero and n > 1: continue
        a = (i - (n - 1) / 2) * 24 * fan
        c.save(); c.translate((i - (n - 1) / 2) * 120 * fan, 140); c.rotate(a); c.translate(0, -140); c.translate(0, 20 * lift); c.scale(.8, .8)
        _card(c, cards[i], shot); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-150, -210, 150, 210), 24, 24), fp('#000000', int(110 * lift))); c.restore()
    flip = K(t, t_in + (1.0 if n > 1 else .15), .5); sx = abs(math.cos(math.pi * flip)) if flip < 1 else 1.0
    c.save(); c.translate(0, -30 * lift); c.scale(max(.02, sx) * (.8 + .25 * (lift if n > 1 else 1)), .8 + .25 * (lift if n > 1 else 1)); c.rotate(-3 * lift)
    if flip >= .5: _card(c, cards[hero], shot)
    else: _card_back(c)
    c.restore()


def ins_tally(c, ins, t, t_in, shot):
    n = int(ins.get("n", 12)); cols = int(ins.get("cols", 4)); rows = math.ceil(n / cols); bs = 112; gp = 22
    gw = cols * bs + (cols - 1) * gp; gh = rows * bs + (rows - 1) * gp; ox, oy = -gw / 2, -gh / 2 + 20
    rect(c, ox - 30, oy - 110, ox + gw + 30, oy + gh + 100, '#141416', LW, r=24)
    title = ins.get("title", "غارات فاشلة"); label(c, title, 0, oy - 44, fit_size(title, 52, gw), '#F4EEDC', align='center', skew=0)
    dur = float(ins.get("dur", 4.0)); hit = ins.get("hit"); done = 0
    for i in range(n):
        r, q = divmod(i, cols); x = ox + gw - bs - q * (bs + gp); y = oy + r * (bs + gp)   # right to left
        rect(c, x, y, x + bs, y + bs, '#24242A', LW * .5, r=12); label(c, str(i + 1), x + bs / 2, y + bs * .64, 46, '#8A8A92', align='center', skew=0)
        mt = t_in + .4 + i * dur / n; u = K(t, mt, .22)
        if u <= 0: continue
        done = i + 1
        if hit is not None and int(hit) == i + 1:
            p = skia.Path(); p.moveTo(x + bs * .22, y + bs * .55); p.lineTo(x + bs * .42, y + bs * .75); p.lineTo(x + bs * .8, y + bs * .28)
            c.save(); c.clipRect(skia.Rect(x, y, x + bs * u, y + bs)); c.drawPath(p, ink(14, '#3AC26A')); c.restore(); continue
        m = bs * .2
        c.drawLine(x + m, y + m, lerp(x + m, x + bs - m, min(1, u * 2)), lerp(y + m, y + bs - m, min(1, u * 2)), ink(13, '#E02A22'))
        if u > .5: c.drawLine(x + bs - m, y + m, lerp(x + bs - m, x + m, (u - .5) * 2), lerp(y + m, y + bs - m, (u - .5) * 2), ink(13, '#E02A22'))
    note = ins.get("note", f"{done} / {n}")
    label(c, note, 0, oy + gh + 66, fit_size(note, 44, gw), '#E8B84A', align='center', skew=0)


def board_layout(n):
    out = []
    for i in range(n):
        u = i / max(1, n - 1); x = 230 - 460 * u; y = -150 + (170 if i % 2 else 0) - 20 * (i % 3)
        out.append((x, y))
    return out


def ins_board(c, ins, t, t_in, shot):
    rect(c, -360, -320, 360, 320, '#B0804A', LW, r=14); rect(c, -340, -300, 340, 300, '#C89A62', LW * .4, r=8)
    for i in range(60): c.drawCircle(-330 + (i * 97) % 660, -290 + (i * 53) % 580, 3, fp('#9A6E3E', 140))
    items = ins.get("items") or []; n = len(items); dur = float(ins.get("dur", 4.0)); pos = board_layout(n)
    per = dur / max(1, n); shown = []
    for i, it in enumerate(items):
        ti = t_in + .3 + i * per; k = back(K(t, ti, .3), 1.5)
        if k <= 0: break
        shown.append((i, pos[i], ti))
    for j in range(1, len(shown)):   # red string from the last item to this one
        (_, a, _), (_, b, tb) = shown[j - 1], shown[j]; u = K(t, tb - .1, .45)
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 40; p = skia.Path(); p.moveTo(a[0], a[1] - 70); p.quadTo(mx, my - 70, b[0], b[1] - 70)
        meas = skia.PathMeasure(p, False); L = meas.getLength(); seg = skia.Path(); meas.getSegment(0, L * u, seg, True); c.drawPath(seg, ink(6, '#C2261E'))
    for i, (x, y), ti in shown:
        it = items[i]; k = back(K(t, ti, .3), 1.5); c.save(); c.translate(x, y); c.scale(k, k); c.rotate((-4, 3, -2, 5)[i % 4])
        rect(c, -88, -84, 88, 96, '#FBFAF6', LW * .5, r=4)
        look = _look(shot, it.get("who")) if it.get("who") else None
        if look: portrait(c, look, 0, 0, 0, bg='#B8B2A4', x0=-74, y0=-72, x1=74, y1=50)
        else:
            c.drawRect(skia.Rect(-74, -72, 74, 50), fp('#8A9AA0')); c.drawPath(_pin_shape(0, -6, 34), fp('#C2261E')); c.drawCircle(0, -14, 12, fp('#FFFFFF'))
        lb = it.get("label", ""); label(c, lb, 0, 84, fit_size(lb, 28, 160), '#141418', align='center', skew=0)
        c.drawCircle(0, -70, 11, fp('#D8302A')); c.drawCircle(-3, -73, 4, fp('#FFFFFF', 200)); c.restore()
    if shown and len(shown) == n:
        i, (x, y), ti = shown[-1]; u = K(t, ti + .5, .6)
        if u > 0:
            p = skia.Path(); p.addOval(skia.Rect(x - 130, y - 120, x + 130, y + 140)); meas = skia.PathMeasure(p, False); seg = skia.Path(); meas.getSegment(0, meas.getLength() * u, seg, True)
            c.drawPath(seg, ink(9, '#E02A22'))
    title = ins.get("title", "")
    if title: label(c, title, 0, -340, fit_size(title, 50, 640), '#F4EEDC', align='center', skew=0, stroke=6)


def _pin_shape(cx, cy, r):
    p = skia.Path(); p.moveTo(cx, cy + r * 1.3); p.cubicTo(cx - r * 1.4, cy - r * .2, cx - r * .8, cy - r * 1.3, cx, cy - r * 1.3); p.cubicTo(cx + r * .8, cy - r * 1.3, cx + r * 1.4, cy - r * .2, cx, cy + r * 1.3); p.close(); return p


# ================================================================== 13. the press conference podium
def podium_back(c, shot, o, t):
    fl = _floor(shot); a, x = _actor(shot, o.get("who"))
    if o.get("backdrop", True):
        c.drawRect(skia.Rect(-2000, -2000, W + 2000, fl - 40), sp(linear(0, 0, 0, fl, [skia.Color(26, 40, 78), skia.Color(14, 22, 46)])))
        for i in range(-10, 40): c.drawLine(i * 70, 0, i * 70, fl - 40, ink(18, '#FFFFFF', 8))
        c.drawRect(skia.Rect(-2000, fl - 40, W + 2000, H + 2000), fp('#2A2A34'))
    if a is None: return
    s = a.s
    for k, dz in enumerate(o.get("flags", ["usa", "usa"]) or []):   # flags on poles behind the speaker
        fx = x + (-1 if k % 2 == 0 else 1) * (250 + 120 * (k // 2)) * s
        from . import epic as EP
        EP.draw_flag(c, {"design": dz, "x": fx, "y": fl - 20, "s": .62 * s, "h": 900, "dir": -1 if fx < x else 1}, t, _NoMap())
    if o.get("banner"):
        bn = o["banner"]; bw = max(text_w(bn, 46 * s) + 80 * s, 300 * s); by = a.y - 900 * s
        rect(c, x - bw / 2, by, x + bw / 2, by + 80 * s, '#0E1630', 0, r=10); label(c, bn, x, by + 56 * s, 46 * s, '#F4EEDC', align='center', skew=0)


class _NoMap:
    def vmap(self, x): return x


def podium_front(c, shot, o, t):
    a, x = _actor(shot, o.get("who"))
    if a is not None:
        s = a.s; top = a.y - 250 * s
        p = skia.Path(); p.moveTo(x - 150 * s, top); p.lineTo(x + 150 * s, top); p.lineTo(x + 120 * s, a.y + 4); p.lineTo(x - 120 * s, a.y + 4); p.close()
        shape(c, p, o.get("color", '#6A4426'), LW * .8); rect(c, x - 170 * s, top - 22 * s, x + 170 * s, top + 4 * s, shade(o.get("color", '#6A4426'), .75), LW * .6, r=6)
        if o.get("seal", True):
            cy = top + 120 * s; c.drawCircle(x, cy, 70 * s, fp('#1E2E5A')); c.drawCircle(x, cy, 70 * s, ink(6 * s, '#C9A227')); c.drawCircle(x, cy, 52 * s, ink(3 * s, '#C9A227'))
            c.drawPath(_star(x, cy, 30 * s), fp('#C9A227'))
        n = int(o.get("mics", 4))
        for i in range(n):   # a bunch of microphones
            mx = x + (i - (n - 1) / 2) * 30 * s; c.drawLine(x, top - 20 * s, mx, top - 60 * s - (i % 2) * 12 * s, ink(6 * s, '#2A2A30'))
            c.drawOval(skia.Rect(mx - 13 * s, top - 86 * s - (i % 2) * 12 * s, mx + 13 * s, top - 52 * s - (i % 2) * 12 * s), fp(('#1A1A1E', '#C2261E', '#2A4A8A', '#1A1A1E')[i % 4]))
    if o.get("flashes", True):   # camera flashes from the press
        hw = _vis_half(shot); fl = _floor(shot)
        for k in range(3):
            ph = (t * 1.7 + k * .37) % 1
            if ph < .08:
                fx = 960 + hw * math.sin(k * 2.3 + int(t * 1.7 + k * .37) * 1.9) * .9; fy = fl - 60 + 30 * math.cos(k + int(t * 1.7))
                r = 260 * (1 - ph / .08) + 40
                c.drawCircle(fx, fy, r, sp(radial(fx, fy, r, [skia.Color(255, 255, 255, 230), skia.Color(255, 255, 255, 0)]), blend=skia.BlendMode.kPlus))


def podium_flash_times(shot):
    out = []; t = shot.t0
    while t < shot.t1:
        for k in range(3):
            ph = (t * 1.7 + k * .37) % 1
            if ph < 1 / 60: out.append(t)
        t += 1 / 60
    return out[:12]


# ================================================================== 14. a house under siege
def siege_geom(shot, o):
    s = float(o.get("s", .42 if NARROW else .8)); x = float(o.get("x", 960)); x = shot.vmap(x) if hasattr(shot, "vmap") else x
    return x, _floor(shot) - 10, s


def siege_blasts(o): return o.get("_blasts", [])


def siege_draw(c, shot, o, t):
    x, y, s = siege_geom(shot, o); t0, t1 = o["_t"], o["_t1"]; p = K(t, t0, max(.5, t1 - t0)); w, h = 380 * s, 560 * s
    wall = o.get("color", '#D8C8A2')
    rect(c, x - w, y - h, x + w, y, wall, LW * .8)                                         # two storeys, a parapet
    rect(c, x - w - 14 * s, y - h - 40 * s, x + w + 14 * s, y - h, shade(wall, .85), LW * .6)
    c.drawLine(x - w, y - h / 2, x + w, y - h / 2, ink(LW * .5, shade(wall, .6)))
    rect(c, x - 50 * s, y - 190 * s, x + 50 * s, y, '#5A3A24', LW * .6, r=6)
    wins = [(x + dx * s, y - yy * s) for yy in (420, 160) for dx in (-260, 0, 260) if not (yy == 160 and dx == 0)]
    hits = [i for i in range(len(wins)) if p > (i + 1) / (len(wins) + 1)]
    for i, (wx, wy) in enumerate(wins):
        rect(c, wx - 56 * s, wy - 70 * s, wx + 56 * s, wy + 70 * s, '#2A2A30', LW * .5, r=4)
        if i in hits:   # fire inside: a flickering glow, black scorch above
            fk = .7 + .3 * math.sin(t * 13 + i * 2)
            c.drawRect(skia.Rect(wx - 52 * s, wy - 66 * s, wx + 52 * s, wy + 66 * s), sp(radial(wx, wy + 30 * s, 90 * s, [skia.Color(255, 220, 120, int(255 * fk)), skia.Color(220, 70, 20, 230)])))
            sc = skia.Path(); sc.moveTo(wx - 56 * s, wy - 70 * s); sc.quadTo(wx, wy - 190 * s, wx + 56 * s, wy - 70 * s); sc.close(); c.drawPath(sc, fp('#1A1614', 150, blur=10 * s))
            for j in range(4):
                g = ((t * .5 + j / 4 + i * .3) % 1); c.drawCircle(wx + math.sin(j * 2 + t) * 20 * s, wy - 80 * s - g * 420 * s, (30 + 90 * g) * s, fp('#3A3438', int(170 * (1 - g)), blur=10 * s))
        else:
            c.drawLine(wx, wy - 70 * s, wx, wy + 70 * s, ink(LW * .4, '#6A6A72')); c.drawLine(wx - 56 * s, wy, wx + 56 * s, wy, ink(LW * .4, '#6A6A72'))
    for k, bt in enumerate(siege_blasts(o)):   # missile strikes punch holes in the wall
        if t < bt: continue
        hx = x + (-1 if k % 2 == 0 else 1) * 150 * s; hy = y - (420 if k % 2 == 0 else 300) * s
        hole = skia.Path()
        for j in range(12):
            a_ = j / 12 * 2 * math.pi; r = (70 + 30 * math.sin(j * 3.7 + k)) * s; (hole.moveTo if j == 0 else hole.lineTo)(hx + math.cos(a_) * r, hy + math.sin(a_) * r)
        hole.close(); c.drawPath(hole, fp('#141214')); c.drawPath(hole, ink(LW * .5, '#3A3028'))
        a = t - bt
        if a < 1.4:
            kk = max(0.0, 1 - a / 1.0); r = (80 + 240 * (1 - math.exp(-a * 4))) * s
            c.drawCircle(hx, hy, r, fp('#FF7A20', int(230 * kk), blur=14 * s)); c.drawCircle(hx, hy, r * .5, fp('#FFE08A', int(255 * kk), blur=6 * s))
            for j in range(8):
                dx_, dy_ = math.cos(j * .8 + k), math.sin(j * .8 + k) - .4; c.drawRect(skia.Rect(hx + dx_ * a * 500 * s, hy + dy_ * a * 400 * s + a * a * 600 * s, hx + dx_ * a * 500 * s + 16 * s, hy + dy_ * a * 400 * s + a * a * 600 * s + 12 * s), fp('#6A5A4A'))
    hw = _vis_half(shot); ss = s * (.75 if NARROW else .55); muz = []
    n = int(o.get("soldiers", 2 if NARROW else 3))
    for i in range(n):   # soldiers on both flanks, firing at the windows
        d = 1 if i % 2 == 0 else -1; sx = 960 - d * hw * (.9 - .12 * (i // 2))
        up = .5 + .5 * math.sin((t - t0) * 2.4 + i * 1.9); firing = t0 <= t < t1 and up > .45
        muz.append((rifleman(c, _look(shot, o.get("role", "us_soldier")), sx, y + 40 * s, ss, d, t, 0, firing and int(t * 24 + i * 5) % 3 == 0), d, i, firing))
    for (mx, my), d, i, firing in muz:
        if not firing or not wins: continue
        wx, wy = wins[i % len(wins)]; q = ((t - t0) * 2.8 + i * .31) % 1
        px, py = lerp(mx, wx, q), lerp(my, wy, q); bx, by = lerp(mx, wx, max(0, q - .08)), lerp(my, wy, max(0, q - .08))
        c.drawLine(bx, by, px, py, ink(5, '#FFD46A')); c.drawLine(bx, by, px, py, ink(14, '#FF9A30', 80))


# ================================================================== 15. a flag draped over the statue's face
def statue_drape(c, o, x, ptop, ss, t):
    """Inside the statue's transform: the head is at (x, ptop + HEAD_CY * ss)."""
    dr = o.get("_drape") or []
    cur = [d for d in dr if t >= d["_t"]]
    if not cur: return
    dd = cur[-1]; u = ease_out(K(t, dd["_t"], .6)); hy = ptop + HEAD_CY * ss; R = 118 * ss
    if dd.get("design") in (None, "none", ""): return
    top = hy - R - 10 * ss; bot = top + (2.25 * R) * u; n = 10
    pts_t = [(x - R * 1.05 + 2.1 * R * i / n, top + math.sin(i / n * math.pi) * -10 * ss) for i in range(n + 1)]
    pts_b = [(x - R * 1.15 + 2.3 * R * i / n, bot + math.sin(t * 3 + i * .9) * 6 * ss * u) for i in range(n + 1)]
    p = skia.Path(); p.moveTo(*pts_t[0])
    for q in pts_t[1:]: p.lineTo(*q)
    for q in reversed(pts_b): p.lineTo(*q)
    p.close(); c.drawPath(p, fp((0, 0, 0), 70, blur=8 * ss)); flag_cloth(c, dd["design"], pts_t, pts_b, ss * 1.2); c.drawPath(p, ink(LW * .6 * ss))


# ================================================================== 16. the medical check (an insert, like the footage)
def ins_medical(c, ins, t, t_in, shot):
    rect(c, -340, -320, 340, 320, '#101012', LW, r=14)
    x0, y0, x1, y1 = -310, -290, 310, 290
    look = _look(shot, ins.get("who", "saddam_captured"))
    c.save(); c.clipRect(skia.Rect(x0, y0, x1, y1)); c.drawRect(skia.Rect(x0, y0, x1, y1), fp('#8C8A86'))
    s = 1.55; hx, hy = -20, -20
    if look: draw_char(c, hx, hy - HEAD_CY * s, s, look, face=.15, eyes='half', mouth='o', brow=.2, clock=t)
    mx, my = hx + 10 * s, hy + 44 * s
    sway = math.sin((t - t_in) * 2.2) * 14
    gx, gy = 250 + sway, 120 + sway * .4   # a gloved hand with a penlight
    glove = '#BFD9E6'
    c.drawLine(gx + 200, gy + 180, gx + 20, gy + 10, ink(96, shade(glove, .6))); c.drawLine(gx + 200, gy + 180, gx + 20, gy + 10, ink(88, glove))
    c.drawOval(skia.Rect(gx - 62, gy - 50, gx + 62, gy + 56), fp(glove)); c.drawOval(skia.Rect(gx - 62, gy - 50, gx + 62, gy + 56), ink(4, shade(glove, .6)))
    for k in range(3): c.drawLine(gx - 40, gy - 30 + k * 26, gx + 10, gy - 30 + k * 26, ink(3, shade(glove, .7)))
    c.save(); c.translate(gx, gy); c.rotate(math.degrees(math.atan2(my - gy, mx - gx)))
    rect(c, -10, -12, 120, 12, '#C8CCD2', 3, r=6); c.restore()
    lx = gx + (mx - gx) * 120 / math.hypot(mx - gx, my - gy); ly = gy + (my - gy) * 120 / math.hypot(mx - gx, my - gy)
    bm = skia.Path(); bm.moveTo(lx, ly - 8); bm.lineTo(mx - 10, my - 40); bm.lineTo(mx - 10, my + 40); bm.lineTo(lx, ly + 8); bm.close()
    c.drawPath(bm, sp(linear(lx, 0, mx, 0, [skia.Color(255, 255, 230, 160), skia.Color(255, 255, 230, 40)]), blend=skia.BlendMode.kPlus))
    c.drawCircle(mx, my, 50, sp(radial(mx, my, 50, [skia.Color(255, 255, 230, 110), skia.Color(255, 255, 230, 0)]), blend=skia.BlendMode.kPlus))
    for i in range(140): c.drawPoint(x0 + (i * 137 + int(t * 30) * 53) % 620, y0 + (i * 71 + int(t * 30) * 29) % 580, skia.Paint(Color=skia.Color(255, 255, 255, 50), StrokeWidth=3))
    c.restore()
    c.drawCircle(x0 + 34, y0 + 34, 11, fp('#E02A22', 255 if int(t * 2) % 2 else 60)); label(c, ins.get("rec", "REC"), x0 + 100, y0 + 46, 34, '#F4F4F4', align='center', skew=0)
    cap = ins.get("caption", "")
    if cap: label(c, cap, 0, y1 - 24, fit_size(cap, 34, 580), '#FFFFFF', align='center', skew=0, stroke=5)



# ================================================================== hooks
def setup(shot):
    sp_ = shot.spec; date_events(shot)
    def on(k):   # {} or true means "on with the defaults"
        v = sp_.get(k); return {} if v is True or v == {} else (v if v else None)
    o = on("bombing")
    shot.bombing = dict(o, _t=shot.cue(o.get("at"), 0.0),
                        _t1=shot.cue(o.get("until"), 1.0)) if o is not None else None
    if shot.bombing is not None:
        b = shot.bombing
        if b.get("siren", True): shot.events.append(("air_raid", b["_t"] + .05))
        shot.events += [("aa", b["_t"] + .3 + i * 2.4) for i in range(max(1, int((b["_t1"] - b["_t"]) / 2.4)))]
        for ti, _ in bombing_plan(shot, b):
            shot.events.append(("missile", max(shot.t0, ti - 1.3)))
            if hasattr(shot, "shakes"): shot.shakes.append(ti)
    o = on("firefight")
    shot.firefight = dict(o, _t=shot.cue(o.get("at"), 0.0), _t1=shot.cue(o.get("until"), 1.0)) if o is not None else None
    if shot.firefight is not None:
        f = shot.firefight; shot.events += [("gunfire", f["_t"] + .1 + i * .9) for i in range(max(1, int((f["_t1"] - f["_t"]) / .9)))][:14]
    shot.aircraft_ = []
    for a in sp_.get("aircraft") or []:
        a = dict(a); a["_t"] = shot.cue(a.get("at"), 0.0); a["_t1"] = shot.cue(a.get("until"), 1.0)
        if a.get("type", "jet") == "jet": shot.events.append(("jet", max(shot.t0, a["_t"] - .4)))
        elif a.get("type") == "cargo": pass   # 4.23: the Syria kit times its drone and lights
        else: shot.events += [("helicopter", a["_t"] + i * 2.9) for i in range(max(1, int((shot.t1 - a["_t"]) / 2.9)))]
        shot.aircraft_.append(a)
    o = on("court")
    shot.court = dict(o) if o is not None else None
    if shot.court is not None:
        g = shot.court.get("gavel_at"); shot.court["_gavel"] = shot.cue(g) if g is not None else None
        if shot.court["_gavel"] is not None:
            shot.events.append(("gavel", shot.court["_gavel"] - .02))
            if hasattr(shot, "shakes"): shot.shakes.append(shot.court["_gavel"])
    o = on("skyline"); shot.skyline = dict(o) if o is not None else None
    o = on("podium"); shot.podium = dict(o) if o is not None else None
    if shot.podium is not None and shot.podium.get("flashes", True): shot.events += [("shutter", tt) for tt in podium_flash_times(shot)]
    o = on("siege")
    shot.siege = dict(o, _t=shot.cue(o.get("at"), 0.0), _t1=shot.cue(o.get("until"), 1.0)) if o is not None else None
    if shot.siege is not None:
        g = shot.siege; bl = g.get("blasts")
        g["_blasts"] = [shot.cue(b) for b in bl] if bl else [lerp(g["_t"], g["_t1"], .4), lerp(g["_t"], g["_t1"], .75)]
        shot.events += [("gunfire", g["_t"] + .1 + i * 1.0) for i in range(max(1, int((g["_t1"] - g["_t"]) / 1.0)))][:12]
        for b in g["_blasts"]:
            shot.events += [("whoosh", b - .35), ("explosion", b)]
            if hasattr(shot, "shakes"): shot.shakes.append(b)
    st = getattr(shot, "statue", None)
    if st and st.get("drape"):
        dr = st["drape"]; dr = [{"design": dr}] if isinstance(dr, str) else dr
        st["_drape"] = [dict(d, _t=shot.cue(d.get("at"), .1 + .2 * k)) for k, d in enumerate(dr)]
        for d in st["_drape"]: shot.events += [("cloth_rustle", d["_t"]), ("cheer", d["_t"] + .4)]
    for i in getattr(shot, "inserts", []):
        typ = i.get("type")
        if typ == "news": shot.events.append(("news", i["_t"] + .05))
        elif typ == "medical": shot.events.append(("click" if "click" in _sfx_names() else "pop", i["_t"] + .3))
        elif typ == "cards": shot.events += [("card", i["_t"] + .2 + k * .06) for k in range(len(i.get("cards") or [1]))] + [("card", i["_t"] + 1.1), ("sting", i["_t"] + 1.5)]
        elif typ == "tally":
            n = int(i.get("n", 12)); dur = float(i.get("dur", 4.0))
            shot.events += [("knock", i["_t"] + .4 + k * dur / n) for k in range(n)] + [("error", i["_t"] + .6 + dur)]
        elif typ == "board":
            n = len(i.get("items") or []); dur = float(i.get("dur", 4.0))
            shot.events += [("pop", i["_t"] + .3 + k * dur / max(1, n)) for k in range(n)] + ([("sting", i["_t"] + .8 + dur)] if n else [])
    from . import syria as SY; SY.setup(shot)   # 4.23: the Syria kit


def _sfx_names():
    from . import audio; return audio.SFX


def draw_pre(shot, c, t):
    from . import syria as SY; SY.draw_pre(shot, c, t)
    if getattr(shot, "podium", None) is not None: podium_back(c, shot, shot.podium, t)
    if getattr(shot, "court", None) is not None and shot.court.get("room", True): court_room(c, shot, shot.court, t)
    if getattr(shot, "skyline", None) is not None: skyline(c, shot, shot.skyline, t)
    if getattr(shot, "bombing", None) is not None: bombing_draw(c, shot, shot.bombing, t)
    if getattr(shot, "aircraft_", None): aircraft_draw(c, shot, t)
    if getattr(shot, "firefight", None) is not None: firefight_draw(c, shot, shot.firefight, t)
    if getattr(shot, "siege", None) is not None: siege_draw(c, shot, shot.siege, t)


def draw_post(shot, c, t):
    if getattr(shot, "court", None) is not None: court_front(c, shot, shot.court, t)
    if getattr(shot, "podium", None) is not None: podium_front(c, shot, shot.podium, t)
    if getattr(shot, "aircraft_", None): heli_light(c, shot, t)
    from . import syria as SY; SY.draw_post(shot, c, t)


def _register():
    from . import epic as EP
    EP._ins_news = ins_news; EP._ins_cards = ins_cards; EP._ins_tally = ins_tally; EP._ins_board = ins_board; EP._ins_medical = ins_medical


_register()
