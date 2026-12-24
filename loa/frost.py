"""LAST ONE ALIVE - Episode 02 locations: the frozen forest, the cabin (outside and inside), snow, wind, fire and light.

One fixed cabin plan is used by every shot (interior world x): back door -400, storage room -60, fireplace 380,
window 980, cabinets/sink 1390, front door 1760. Floor line y = 900, the hero stands at y ~ 960.
"""
import math, random
import numpy as np, skia
from . import char as C
from .char import col, fill, stroke, shape, log, _poly, LINE
from .world import W, H, K, ease, lerp, lgrad, rgrad, blur

FL = 900
S1 = lambda t, f, p=0.0: math.sin(t * f + p)


def plus(p): p.setBlendMode(skia.BlendMode.kPlus); return p


# ------------------------------------------------------------------ light
def light(c, amb, lamps=(), area=(-3000, -2000, 5000, 3200)):
    """Real light: everything drawn so far is multiplied by an ambient colour plus the pools of light (x, y, r, colour, strength)."""
    r = skia.Rect(*area); p = skia.Paint(); p.setBlendMode(skia.BlendMode.kMultiply); c.saveLayer(None, p)
    c.drawRect(r, fill(amb))
    for (x, y, rad, cl, k) in lamps:
        if k <= 0: continue
        q = rgrad(x, y, rad, [(cl, int(min(1, k) * 255)), (cl, int(min(1, k) * 120)), (cl, 0)], [0, .45, 1]); c.drawCircle(x, y, rad, plus(q))
    c.restore()


def glow(c, x, y, r, cl, a): c.drawCircle(x, y, r, plus(rgrad(x, y, r, [(cl, int(a)), (cl, 0)])))


# ------------------------------------------------------------------ snow (screen space)
_FL = {}


def _flakes(seed, n):
    if (seed, n) not in _FL: _FL[(seed, n)] = np.random.default_rng(seed).random((n, 4))
    return _FL[(seed, n)]


def snow(c, t, k=.5, wind=.4, d=-1, front=True, seed=1, a=1.0, w=W, h=H):
    """Falling snow in three depths. k = amount 0..1, wind 0..1 turns flakes into streaks, d = wind direction."""
    m = 200
    for li, (n, sp, sz, al) in enumerate(((420, 150, 2.4, 120), (260, 270, 4.2, 170), (70, 470, 8.0, 190))):
        if li == 2 and not front: continue
        n = int(n * (.25 + 1.1 * k)); f = _flakes(seed * 10 + li, n)
        vy = sp * (.7 + .7 * wind); vx = d * sp * (0.15 + 4.2 * wind)
        x = (f[:, 0] * (w + 2 * m) + vx * t * (.8 + .4 * f[:, 2]) + (1 - wind) * 26 * np.sin(t * 1.3 + f[:, 3] * 6.3)) % (w + 2 * m) - m
        y = (f[:, 1] * (h + 2 * m) + vy * t * (.8 + .4 * f[:, 3]) + wind * 30 * np.sin(t * 5 + f[:, 2] * 9)) % (h + 2 * m) - m
        L = .012 + .02 * wind; pts = []
        for i in range(n): pts += [skia.Point(float(x[i]), float(y[i])), skia.Point(float(x[i] - vx * L), float(y[i] - vy * L))]
        p = stroke(sz, '#FFFFFF', int(al * a))
        if li == 2: blur(p, 3)
        c.drawPoints(skia.Canvas.kLines_PointMode, pts, p)


def gusts(c, t, k=.5, d=-1, colr='#E8EEF6'):
    """Sheets of blown snow crossing the frame."""
    for i in range(5):
        sp = 700 + 260 * i; x = ((i * 733 + d * sp * t) % (W + 1800)) - 900; y = 160 + i * 190 + 50 * S1(t, .9, i)
        c.save(); c.translate(x, y); c.scale(1, .22); c.drawCircle(0, 0, 760, rgrad(0, 0, 760, [(colr, int(105 * k)), (colr, 0)])); c.restore()


def whiteout(c, a, colr='#EEF2F8'): c.drawRect(skia.Rect(-10, -10, W + 10, H + 10), fill(colr, int(255 * max(0, min(1, a)))))


def breath(c, x, y, d, t, k=1.0, period=2.6, s=1.0):
    """Visible breath: a soft cloud leaving the mouth and drifting away."""
    for j in range(2):
        q = ((t + j * period) % (2 * period)) / period
        if q > 1: continue
        a = math.sin(math.pi * min(1, q * 1.15)) if q < .87 else 0
        for i in range(4):
            r = (16 + 54 * q + i * 7) * s; xx = x + d * (14 + 120 * q + i * 16) * s; yy = y - (26 * q * i * .6) * s + 6 * S1(t, 3, i)
            c.drawCircle(xx, yy, r, rgrad(xx, yy, r, [('#F4F8FF', int(95 * a * k)), ('#F4F8FF', 0)]))


# ------------------------------------------------------------------ forest
_TREES = [[(random.Random(100 * L + i)).uniform(-1, 1) for i in range(60)] for L in range(3)]


def pine(c, x, y, h, bend, t, seed, body='#33473F', snowc='#E6EDF5', load=.8, lw=0):
    """A pine whose trunk really bends: each tier is shifted by the bend at its height, and sways."""
    sway = bend * (1 + .16 * S1(t, 2.3 + seed % 1, seed * 7) + .07 * S1(t, 6.1, seed * 3)); w = h * .25
    X = lambda q: x + sway * h * .42 * q * q
    c.drawPath(_poly([(x - h * .02, y), (X(.5) - h * .012, y - h * .5), (X(1), y - h), (X(.5) + h * .012, y - h * .5), (x + h * .02, y)]), fill('#3A2F28'))
    for i in range(6):
        q0 = .1 + i * .145; q1 = q0 + .27; ww = w * (1 - i * .145); xa, xb = X(q0), X(min(1.0, q1)); ya, yb = y - h * q0, y - h * min(1.0, q1); dr = h * .03 + sway * h * .02
        p = _poly([(xb, yb), (xb + (xa + ww - xb) * .45, (ya + yb) / 2 - 2, xa + ww, ya + dr), (xa + ww * .4, ya - h * .008), (xa, ya + h * .022), (xa - ww * .4, ya - h * .008), (xa - ww, ya + dr), (xb + (xa - ww - xb) * .45, (ya + yb) / 2 - 2, xb, yb)])
        c.drawPath(p, fill(body))
        if lw: c.drawPath(p, stroke(lw))
        if load > 0:
            s = _poly([(xb, yb), (xb + (xa + ww - xb) * .45, (ya + yb) / 2 - 2, xa + ww, ya + dr), (xa + ww * .5, ya - h * .05, xa + ww * .12, yb + h * (.09 + .05 * load)), (xa - ww * .35, ya - h * .035, xa - ww, ya + dr), (xb + (xa - ww - xb) * .45, (ya + yb) / 2 - 2, xb, yb)])
            c.drawPath(s, fill(snowc, int(255 * min(1, .35 + load * .65))))


SKY = dict(dusk=(['#5C6B82', '#8C9BB0', '#C2CAD4'], '#93A1B4'), night=(['#0E1626', '#1D2A42', '#35435E'], '#2B3852'), storm=(['#59657A', '#8794A8', '#AEB9C8'], '#8896AA'), dawn=(['#7E96B8', '#D9BFB4', '#F6DDB4'], '#A9B4C8'))


def sky(c, mood):
    cs, _ = SKY[mood]; c.drawRect(skia.Rect(-3000, -2400, 5000, 1000), lgrad(0, -300, 0, 760, cs))


def mountains(c, mood, cx=0.0):
    cl = {'dusk': ('#8593A8', '#6E7D94'), 'night': ('#26324C', '#1F2A42'), 'storm': ('#8391A6', '#717F95'), 'dawn': ('#A9A6BC', '#8D93B0')}[mood]
    sn = {'dusk': '#D7DEE8', 'night': '#44526E', 'storm': '#A9B4C4', 'dawn': '#FBE6D2'}[mood]
    for L, (base, amp, st) in enumerate(((560, 330, 420), (640, 240, 330))):
        r = random.Random(40 + L); x = -2400 + cx * (.06 + .05 * L)
        while x < 4200:
            hh = amp * r.uniform(.6, 1.15); w_ = st * r.uniform(.9, 1.4); c.drawPath(_poly([(x - w_, base + 200), (x - w_ * .3, base - hh * .55), (x, base - hh), (x + w_ * .4, base - hh * .5), (x + w_, base + 200)]), fill(cl[L]))
            c.drawPath(_poly([(x - w_ * .3, base - hh * .55), (x, base - hh), (x + w_ * .4, base - hh * .5), (x + w_ * .18, base - hh * .56), (x + w_ * .05, base - hh * .42), (x - w_ * .1, base - hh * .6)]), fill(sn)); x += st


def trees(c, t, mood, L, bend=.15, cx=0.0, n=None, y=None, hh=None, skip=None):
    """One depth layer of forest: 0 = far, 1 = middle, 2 = near."""
    base = (740, 830, 930)[L] if y is None else y; h0 = (270, 430, 700)[L] if hh is None else hh; gap = (90, 165, 330)[L]
    fog = {'dusk': ('#76879A', '#4F6470', '#34474A'), 'night': ('#1E2B40', '#18253A', '#111C2C'), 'storm': ('#8593A6', '#5F7080', '#43545E'), 'dawn': ('#8F9DB2', '#5F7688', '#3C5560')}[mood][L]
    sn = {'dusk': ('#A9B6C6', '#CBD5E0', '#E6ECF3'), 'night': ('#31405A', '#4A5B78', '#667894'), 'storm': ('#A3AFBF', '#C3CDD9', '#DDE4EC'), 'dawn': ('#D9CBCB', '#F2DCCB', '#FFEBD6')}[mood][L]
    rs = _TREES[L]; k = (.18, .45, .8)[L]
    for i in range(-14, 34):
        x = i * gap + rs[i % 60] * gap * .4 + cx * k
        if x < -1500 or x > 3500 or (skip and skip[0] < x < skip[1]): continue
        pine(c, x, base + rs[(i * 7) % 60] * 16, h0 * (1 + .28 * rs[(i * 3) % 60]), bend * (1.0 + .3 * rs[(i * 5) % 60]), t, i * .73 + L, fog, sn, load=.8)


def ground(c, mood, y=900, h=1600):
    cl = {'dusk': ('#E9EEF4', '#B4C0D0'), 'night': ('#5E6E8C', '#33415C'), 'storm': ('#DDE4EC', '#A4B0C1'), 'dawn': ('#FFF1E0', '#B9C0D6')}[mood]
    p = _poly([(-3000, y + 20), (-1200, y - 40, 200, y), (1300, y + 26, 2300, y - 14), (3600, y - 40, 5000, y + 10), (5000, y + h), (-3000, y + h)]); c.drawPath(p, lgrad(0, y, 0, y + 420, [cl[0], cl[1]]))
    for i in range(9):
        x = -900 + i * 420; yy = y + 70 + (i * 97) % 220; c.drawPath(_poly([(x, yy), (x + 160, yy - 18, x + 330, yy + 4), (x + 160, yy - 4, x, yy)]), fill('#FFFFFF' if mood != 'night' else '#7D8DAA', 90))


def forest(c, t, mood='dusk', bend=.15, cx=0.0, near=True, skip=None):
    sky(c, mood); mountains(c, mood, cx); trees(c, t, mood, 0, bend, cx)
    c.drawRect(skia.Rect(-3000, 560, 5000, 900), lgrad(0, 560, 0, 860, [(SKY[mood][1], 0), (SKY[mood][1], 150)]))
    trees(c, t, mood, 1, bend, cx, skip=skip); ground(c, mood)
    if near: trees(c, t, mood, 2, bend, cx, skip=skip or (260, 1700))


# ------------------------------------------------------------------ cabin from outside (seen from the front: the plan is mirrored)
LOGC = ('#8A6442', '#7C5839'); STONE = ('#7F8288', '#6C6F76', '#8F9298')


def logs_wall(c, x0, y0, x1, y1, step=58, cl=LOGC, lw=6):
    y = y0; i = 0
    while y < y1:
        r = skia.Rect(x0, y, x1, min(y1, y + step)); c.drawRect(r, fill(cl[i % 2])); c.drawRect(skia.Rect(x0, y, x1, y + 9), fill('#B08860', 110)); c.drawRect(skia.Rect(x0, r.bottom() - 14, x1, r.bottom()), fill('#3A2616', 120))
        c.drawLine(x0, y, x1, y, stroke(lw, '#2B1C12')); y += step; i += 1


def cabin(c, t, x=960, y=930, s=1.0, bury=0.0, window=1.0, smoke=1.0, lamp=1.0, door=0.0, back=False, roof=.35, mood='dusk', inner=None):
    """Unit cabin 1300 wide. bury 0..1 = snow drift against the walls (1 = up to the eaves); roof = snow depth on the roof."""
    c.save(); c.translate(x, y); c.scale(s, s); snowc = '#EEF3F8' if mood != 'night' else '#8E9DB8'
    # chimney (right, because the fireplace is on the left inside)
    c.drawRect(skia.Rect(330, -1230, 470, -760), fill(STONE[1])); r = random.Random(3)
    for j in range(8):
        for i in range(3): c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(332 + i * 46 + (j % 2) * 10 - 8, -1226 + j * 58, 372 + i * 46 + (j % 2) * 10 - 6, -1174 + j * 58), 10, 10), fill(STONE[r.randrange(3)]))
    c.drawRect(skia.Rect(330, -1230, 470, -760), stroke(8)); shape(c, _poly([(316, -1230), (320, -1230 - 60 * roof - 14, 400, -1236 - 70 * roof), (480, -1230 - 60 * roof - 14, 484, -1230)]), snowc, 6)
    if smoke > 0:
        for i in range(9):
            q = ((t * .22 + i / 9) % 1); xx = 400 - q * q * 900 + 20 * S1(t, 1.4, i); yy = -1250 - q * 330; rr = 40 + 150 * q; c.drawCircle(xx, yy, rr, rgrad(xx, yy, rr, [('#D8DCE4', int(110 * smoke * (1 - q))), ('#D8DCE4', 0)]))
    # walls
    logs_wall(c, -620, -700, 620, 0); c.drawPath(_poly([(-620, -700), (0, -1130), (620, -700)]), fill('#74522F'))
    c.save(); c.clipPath(_poly([(-620, -700), (0, -1130), (620, -700)])); logs_wall(c, -620, -1140, 620, -700, cl=('#80592F', '#735029')); c.restore()
    for sx in (-1, 1):
        for j in range(12): c.drawCircle(sx * 622, -30 - j * 58, 27, fill('#C79C68')); c.drawCircle(sx * 622, -30 - j * 58, 27, stroke(5)); c.drawCircle(sx * 622, -30 - j * 58, 12, stroke(3, '#8F6A40'))
    c.drawRect(skia.Rect(-620, -700, 620, 0), stroke(9))
    c.drawRect(skia.Rect(-620, -700, 620, -640), lgrad(0, -700, 0, -620, [('#1A1008', 170), ('#1A1008', 0)]))
    if not back:
        wr = skia.Rect(-60, -560, 320, -250); c.drawRect(wr, fill('#3A4656')); 
        if window > 0:
            c.drawRect(wr, lgrad(0, -560, 0, -250, [('#FFC56A', int(255 * window)), ('#FF9A3E', int(255 * window))]))
            if inner: c.save(); c.clipRect(wr); inner(c); c.restore()
        c.drawRect(wr, stroke(20, '#5A3F28')); c.drawRect(wr, stroke(8)); inner or (c.drawLine(130, -560, 130, -250, stroke(12, '#5A3F28')), c.drawLine(-60, -405, 320, -405, stroke(12, '#5A3F28')))
        shape(c, _poly([(-86, -240), (-60, -268, 130, -270), (300, -270, 346, -240), (346, -228), (-86, -228)]), snowc, 6)
        dx0, dx1 = -500, -230
        if door > 0:
            c.drawRect(skia.Rect(dx0, -640, dx1, 0), fill('#FFB45E' if window > 0 else '#141A26')); w_ = (dx1 - dx0) * (1 - .8 * door); c.save(); c.clipRect(skia.Rect(dx0, -640, dx0 + w_, 0)); 
        else: c.save()
        c.drawRect(skia.Rect(dx0, -640, dx1, 0), fill('#5E3F27'))
        for i in range(1, 5): c.drawLine(dx0 + i * 54, -640, dx0 + i * 54, 0, stroke(5, '#3A2616'))
        c.drawRect(skia.Rect(dx0, -520, dx1, -490), fill('#3A2A1C')); c.drawRect(skia.Rect(dx0, -160, dx1, -130), fill('#3A2A1C')); c.drawCircle(dx1 - 34, -320, 14, fill('#C9A24A')); c.restore()
        c.drawRect(skia.Rect(dx0, -640, dx1, 0), stroke(16, '#4A3220')); c.drawRect(skia.Rect(dx0, -640, dx1, 0), stroke(7))
        sw = 12 * S1(t, 3.4); c.save(); c.translate(-160, -640); c.rotate(sw); c.drawLine(0, 0, 0, 60, stroke(6)); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-22, 60, 22, 120), 8, 8), fill('#FFD98A' if lamp > 0 else '#4A5160')); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-22, 60, 22, 120), 8, 8), stroke(6)); c.restore()
    else:
        dx0, dx1 = -140, 130; c.drawRect(skia.Rect(dx0, -640, dx1, 0), fill('#0D131F')); w_ = (dx1 - dx0) * (1 - .3 * door)
        c.save(); c.clipRect(skia.Rect(dx0, -640, dx0 + w_, 0)); c.drawRect(skia.Rect(dx0, -640, dx1, 0), fill('#5E3F27'))
        for i in range(1, 5): c.drawLine(dx0 + i * 54, -640, dx0 + i * 54, 0, stroke(5, '#3A2616'))
        c.drawRect(skia.Rect(dx0, -520, dx1, -490), fill('#3A2A1C')); c.restore(); c.drawRect(skia.Rect(dx0, -640, dx1, 0), stroke(14, '#4A3220')); c.drawRect(skia.Rect(dx0, -640, dx1, 0), stroke(7))
    # roof with its load of snow
    for sx in (-1, 1): shape(c, _poly([(0, -1180), (sx * 760, -660), (sx * 736, -618), (0, -1120)]), '#4A3422', 8)
    d_ = 40 + 190 * roof
    shape(c, _poly([(-768, -650), (-740, -700 - d_ * .5, -560, -790 - d_ * .8), (-260, -1010 - d_ * .8, 0, -1180 - d_ * .7), (260, -1010 - d_ * .8, 560, -790 - d_ * .8), (740, -700 - d_ * .5, 768, -650), (740, -628), (380, -870, 0, -1148), (-380, -870, -740, -628)]), snowc, 8)
    if bury < .8:
        for i in range(9): x_ = -700 + i * 52 + (i > 4) * 930 - (i > 4) * 0; ln = 30 + (i * 37) % 60; yy = -640 + (0 if i < 5 else 0); 
        for i in range(12): ang = i / 11; x_ = lerp(-720, -60, ang) if i < 6 else lerp(60, 720, ang); yy = -1120 + abs(x_) * .66; ln = 34 + (i * 41) % 60; c.drawPath(_poly([(x_ - 9, yy + 4), (x_ + 9, yy + 4), (x_, yy + ln)]), fill('#D8ECFA', 220))
    # drift against the wall: soft, wide, no hard base line
    hb = 720 * bury; ln_ = lambda k: [(-1500, 70), (-1050, 40 - hb * .1 * k, -820, -hb * .55 * k), (-640, -hb * 1.0 * k - 6, -420, -hb * 1.06 * k - 10), (-200, -hb * 1.08 * k - 8, 20, -hb * .86 * k - 6), (260, -hb * .74 * k, 470, -hb * .9 * k - 8), (720, -hb * .98 * k, 860, -hb * .5 * k), (1050, 40 - hb * .1 * k, 1500, 70)]
    c.drawPath(_poly(ln_(1.0)), lgrad(0, -hb - 10, 0, 80, [snowc, '#C3CEDD' if mood != 'night' else '#5F7090', '#DFE6EE' if mood != 'night' else '#5E6E8C']))
    if bury > .1: c.save(); c.clipRect(skia.Rect(-840, -900, 880, 30 - hb * .3)); c.drawPath(_poly(ln_(1.0), False), stroke(6)); c.restore()
    c.restore()


def cabin_light(c, x, y, s, k=1.0, lamp=1.0):
    """Warm spill from the window and the porch lamp (draw after the light pass)."""
    glow(c, x + 130 * s, y - 405 * s, 520 * s, '#FF9A3E', 95 * k); glow(c, x - 160 * s, y - 550 * s, 260 * s, '#FFC870', 120 * lamp)


def woodpile(c, x, y, taken=0, s=1.0, snowy=1.0):
    c.save(); c.translate(x, y); c.scale(s, s); n = 0; tot = 6 + 6 + 5 + 4
    for row, m in enumerate((6, 6, 5, 4)):
        for i in range(m):
            if n + taken >= tot + 0 and row == 3: n += 1; continue
            xx = -230 + i * 86 + row * 22; yy = -40 - row * 74; c.drawCircle(xx, yy, 42, fill('#7A5434')); c.drawCircle(xx, yy, 42, stroke(7)); c.drawCircle(xx, yy, 31, fill('#D9B27C')); c.drawCircle(xx, yy, 17, stroke(3, '#A87C48')); n += 1
    if snowy > 0: shape(c, _poly([(-232, -262), (-226, -330, -150, -336), (-20, -376, 100, -340), (190, -336, 196, -262), (150, -286, 110, -268), (60, -248, 10, -270), (-60, -292, -110, -266), (-170, -246, -232, -262)]), '#EEF3F8', 6)
    c.drawPath(_poly([(-420, 20), (-200, -60, 0, -34), (240, -60, 430, 20)]), fill('#EEF3F8')); c.restore()


# ------------------------------------------------------------------ fire
def fire(c, x, y, k, t, s=1.0):
    """Flames at (x, y) = middle of the hearth, k 0..1."""
    c.save(); c.translate(x, y); c.scale(s, s)
    if k > .02:
        for L, (cl, sc, a) in enumerate((('#E8481C', 1.0, 235), ('#FF8A24', .78, 240), ('#FFD04A', .52, 245), ('#FFF3B8', .26, 235))):
            for i in range(5):
                hh = (150 + 60 * S1(t, 7 + i * 1.3, i * 2.1) + 30 * S1(t, 17 + i, i)) * sc * (.25 + k) * (1.15 - abs(i - 2) * .2); xx = (i - 2) * 44 * (.5 + .5 * k); ww = 40 * sc * (.5 + .6 * k); lean = 16 * S1(t, 5.0, i * 1.7)
                c.drawPath(_poly([(xx - ww, 0), (xx - ww * 1.1, -hh * .45, xx + lean, -hh), (xx + ww * 1.1, -hh * .45, xx + ww, 0), (xx, 16, xx - ww, 0)]), fill(cl, a))
        for i in range(12):
            q = (t * (.5 + .05 * i) + i * .37) % 1; c.drawCircle(-80 + (i * 47) % 160 + 30 * S1(t, 3, i), -60 - q * 260 * (.4 + k), 3.4 * (1 - q) + .8, fill('#FFC45A', int(230 * (1 - q) * min(1, k * 1.6))))
    c.restore()


def fire_light(x, y, k, t):
    fl = 1 + .07 * S1(t, 9.1) + .05 * S1(t, 14.3, 1) + .04 * S1(t, 23, 2); return (x, y, 1050 * (.45 + .55 * k) * fl, '#FFA45A', .95 * min(1, k * 1.25) * fl)


# ------------------------------------------------------------------ inside
def _static_room(c):
    logs_wall(c, -1500, -40, 3100, FL, step=72, cl=('#7E5B3C', '#725135'), lw=5)
    r = random.Random(8)
    for _ in range(46): x, y = r.uniform(-650, 2200), r.uniform(0, 880); c.drawOval(skia.Rect(x - 9, y - 5, x + 9, y + 5), stroke(3, '#4E3520'))
    c.drawRect(skia.Rect(-1500, FL, 3100, 1700), fill('#5E432C'))
    for i in range(-24, 42): c.drawLine(780 + (i - 5) * 150, FL, 780 + (i - 5) * 330, 1700, stroke(5, '#3E2A1A'))
    for yy, off in ((960, 0), (1050, 1), (1180, 0), (1350, 1)):
        for i in range(-20, 36, 2): u = (yy - FL) / 800; x0 = 780 + (i + off - 5) * lerp(150, 330, u); c.drawLine(x0, yy, x0 + lerp(150, 330, u), yy, stroke(4, '#3E2A1A'))
    c.drawRect(skia.Rect(-1500, FL - 26, 3100, FL), fill('#4A3220')); c.drawLine(-1500, FL, 3100, FL, stroke(7)); c.drawLine(-1500, FL - 26, 3100, FL - 26, stroke(4))
    for x in (-640, 2120): r_ = skia.Rect(x - 34, -40, x + 34, FL); c.drawRect(r_, fill('#6B4B30')); c.drawRect(r_, stroke(7)); c.drawLine(x - 18, -40, x - 18, FL, stroke(5, '#9A7450'))
    # rug
    rg = _poly([(560, 985), (1420, 985), (1520, 1100), (470, 1100)]); shape(c, rg, '#6A3B34', 6); c.drawPath(_poly([(610, 1000), (1375, 1000), (1450, 1082), (540, 1082)]), stroke(5, '#B58A5A'))
    # fireplace body
    r = random.Random(5); fp = skia.Rect(170, 520, 590, FL); c.drawRect(skia.Rect(210, -40, 550, 520), fill(STONE[1])); c.drawRect(fp, fill(STONE[1]))
    def stones(x0, y0, x1, y1):
        c.save(); c.clipRect(skia.Rect(x0, y0, x1, y1)); y = y0
        while y < y1:
            hh = r.uniform(44, 66); x = x0 - r.uniform(0, 40)
            while x < x1: w_ = r.uniform(60, 120); rr = skia.RRect.MakeRectXY(skia.Rect(x + 3, y + 3, x + w_ - 3, y + hh - 3), 16, 16); c.drawRRect(rr, fill(r.choice(STONE))); c.drawRRect(rr, stroke(4, '#33353B')); x += w_
            y += hh
        c.restore()
    stones(210, -40, 550, 500); stones(170, 540, 590, FL); c.drawRect(skia.Rect(210, -40, 550, 500), stroke(7)); c.drawRect(fp, stroke(8))
    m = skia.Rect(140, 500, 620, 548); c.drawRect(m, fill('#6E4B2E')); c.drawRect(m, stroke(7)); c.drawLine(150, 514, 610, 514, stroke(4, '#96704A'))
    op = _poly([(240, FL - 8), (240, 660), (380, 590, 520, 660), (520, FL - 8)]); c.drawPath(op, fill('#15100D')); c.drawPath(op, stroke(9)); c.drawRect(skia.Rect(150, FL - 14, 610, FL + 14), fill(STONE[2])); c.drawRect(skia.Rect(150, FL - 14, 610, FL + 14), stroke(6))
    # sink counter and cabinets
    c.drawRect(skia.Rect(1220, 706, 1570, FL), fill('#6B4A30')); c.drawRect(skia.Rect(1200, 684, 1590, 712), fill('#8B6644')); c.drawRect(skia.Rect(1200, 684, 1590, 712), stroke(6)); c.drawRect(skia.Rect(1220, 712, 1570, FL), stroke(7))


_pic = None


def crack(c, x, y, L, seed, a0, w=7, colr='#0E0A08', k=1.0):
    r = random.Random(seed); p = skia.Path(); p.moveTo(x, y); a = a0; n = 9
    pts = [(x, y)]
    for i in range(n):
        a += r.uniform(-.7, .7) if i else 0; a = lerp(a, a0, .4); x += math.cos(a) * L / n; y += math.sin(a) * L / n; pts.append((x, y))
    m = max(1, int(n * k)) if k > 0 else 0
    for i in range(m): c.drawLine(*pts[i], *pts[i + 1], stroke(w * (1 - .7 * i / n), colr))
    for i in (3, 5):
        if m > i: aa = a0 + (1 if i % 2 else -1) * .9; c.drawLine(*pts[i], pts[i][0] + math.cos(aa) * L * .16, pts[i][1] + math.sin(aa) * L * .16, stroke(w * .5, colr))


def ceiling(c, t, sag=0.0, crk=0.0, crk2=0.0):
    """Roof boards and beams; sag bends the middle section down under the snow."""
    X = 960; dy = lambda x: sag * 170 * math.exp(-((x - X) / 420) ** 2) * (1 + .02 * S1(t, 11))
    pts = list(range(-1480, 3081, 60)); p = skia.Path(); p.moveTo(-1480, -900); p.lineTo(3080, -900)
    for x in reversed(pts): p.lineTo(x, 0 + dy(x))
    p.close(); c.drawPath(p, fill('#5B4029')); c.drawPath(p, stroke(8))
    for j, yy in enumerate((-60, -130, -210, -300)):
        q = skia.Path(); q.moveTo(-1480, yy)
        for x in pts: q.lineTo(x, yy + dy(x) * .9)
        c.drawPath(q, stroke(5, '#3E2A1A'))
    b = skia.Path(); b.moveTo(-1480, 4)
    for x in pts: b.lineTo(x, 4 + dy(x))
    c.drawPath(b, stroke(66, LINE)); c.drawPath(b, stroke(52, '#7A573A')); b.offset(0, -14); c.drawPath(b, stroke(6, '#9A7450'))
    for x in (-1000, -420, 90, 700, 1240, 1700, 2150, 2700): y = dy(x); r = skia.Rect(x - 28, -240 + y, x + 28, 40 + y); c.drawRect(r, fill('#6B4B30')); c.drawRect(r, stroke(6))
    if crk > 0: crack(c, X - 150, dy(X) - 18, 420, 5, .06, 12, k=crk); crack(c, X - 30, dy(X) - 30, 260, 9, -1.3, 9, k=crk)
    if crk2 > 0: crack(c, X + 120, dy(X) - 6, 480, 12, 2.9, 11, k=crk2); crack(c, X + 60, dy(X) - 40, 260, 14, -1.9, 9, k=crk2)
    if sag > .35:   # snow pressing through the gap
        c.drawPath(_poly([(X - 90, dy(X) - 40), (X, dy(X) + 16 * sag, X + 100, dy(X) - 44), (X, dy(X) - 10, X - 90, dy(X) - 40)]), fill('#E8EEF6'))


def snowfall_in(c, t, x, y0, y1, k=1.0, w=60, seed=3):
    r = random.Random(seed)
    for i in range(int(46 * k)):
        q = (t * r.uniform(.5, .9) + r.random()) % 1; c.drawCircle(x + r.uniform(-w, w) * (.5 + q) + 10 * S1(t, 4, i), lerp(y0, y1, q * q), r.uniform(2, 6), fill('#EEF3FA', int(230 * (1 - q * .4))))


def window(c, t, out='dusk', frost=0.0, pile=0.0, crk=0.0, wipe=0.0, bend=.2, storm=.4, light_out=0.0, wood_out=0):
    """The front window. out: dusk | night | white | dark; frost creeps from the corners; wipe = clear circle rubbed in the frost."""
    R = skia.Rect(790, 300, 1170, 620); c.save(); c.clipRect(R)
    if out in ('dusk', 'night'):
        c.save(); c.translate(980, 620); c.scale(.42, .42); c.translate(-960, -930); forest(c, t, out, bend, near=False); c.restore()
        if wood_out: woodpile(c, 1010, 640, 0, .5)
    else: c.drawRect(R, fill('#C9D3E0' if out == 'white' else '#0B1220'))
    if light_out > 0: glow(c, 980 + 160 * S1(t, .8), 480, 220, '#FFD9A0', 200 * light_out)
    c.save(); c.translate(780, 290); c.scale(.42, .42); snow(c, t, .4 + .6 * storm, storm, seed=6); c.restore()
    if storm > .7: c.drawRect(R, fill('#D5DDE8', int(70 + 60 * (.5 + .5 * S1(t, 2.7)))) if out != 'dark' else fill('#4A5A78', 70))
    if pile > 0: c.drawPath(_poly([(780, 630), (780, 620 - 200 * pile), (880, 600 - 250 * pile, 980, 612 - 200 * pile), (1090, 620 - 170 * pile, 1180, 610 - 260 * pile), (1180, 630)]), fill('#E2E9F2'))
    if frost > 0:
        c.saveLayer(None, None)
        for (cx, cy) in ((790, 300), (1170, 300), (790, 620), (1170, 620), (980, 620), (980, 300)):
            rr = 330 * frost; c.drawCircle(cx, cy, rr, rgrad(cx, cy, max(1, rr), [('#E9F3FF', 245), ('#DDEBFA', 190), ('#DDEBFA', 0)], [0, .6, 1]))
        r = random.Random(2)
        for i in range(int(90 * frost)):
            a = r.uniform(0, 6.28); side = r.choice(((790, 1), (1170, -1))); x = side[0] + side[1] * r.uniform(0, 190) * frost; y = r.uniform(300, 620); c.drawLine(x, y, x + 34 * math.cos(a), y + 34 * math.sin(a), stroke(2.5, '#FFFFFF', 170))
        if wipe > 0: q = fill('#000000'); q.setBlendMode(skia.BlendMode.kDstOut); blur(q, 5); c.drawCircle(980, 460, 100 * wipe, q)
        c.restore()
    if crk > 0: crack(c, 1040, 520, 170, 4, -2.2, 5, '#F4F9FF', crk); crack(c, 1040, 520, 130, 6, -.6, 4, '#F4F9FF', crk); crack(c, 1040, 520, 90, 7, 1.7, 4, '#F4F9FF', crk)
    c.restore()
    c.drawRect(R, stroke(26, LINE)); c.drawRect(R, stroke(18, '#6A4A2E')); c.drawLine(980, 300, 980, 620, stroke(18, LINE)); c.drawLine(790, 460, 1170, 460, stroke(18, LINE)); c.drawLine(980, 300, 980, 620, stroke(11, '#6A4A2E')); c.drawLine(790, 460, 1170, 460, stroke(11, '#6A4A2E'))
    s = skia.Rect(766, 624, 1194, 650); c.drawRect(s, fill('#7D5A3A')); c.drawRect(s, stroke(6))


def plank_door(c, x0, y0, x1, y1, open_=0.0, behind=None, hinge='r', colr='#6B482C', bulge=0.0, t=0.0):
    r = skia.Rect(x0, y0, x1, y1); c.drawRect(r, fill('#0B111C'))
    if behind and open_ > 0: c.save(); c.clipRect(r); behind(c); c.restore()
    w = (x1 - x0) * (1 - .86 * open_); a, b = (x1 - w, x1) if hinge == 'r' else (x0, x0 + w); sk = 46 * open_; b_ = bulge * 16
    free, hin = (a, b) if hinge == 'r' else (b, a)
    p = _poly([(hin, y0), (hin, y1), (free, y1 + sk), (free - b_, (y0 + y1) / 2, free, y0 - sk * .4)]); shape(c, p, colr, 7); c.save(); c.clipPath(p)
    for i in range(1, 5): xx = lerp(a, b, i / 5); c.drawLine(xx, y0 - 50, xx, y1 + 60, stroke(5, '#3E2919'))
    for yy in (y0 + 90, y1 - 120): c.drawRect(skia.Rect(a, yy, b, yy + 30), fill('#4A3220')); c.drawRect(skia.Rect(a, yy, b, yy + 30), stroke(4))
    c.restore(); kx = free + (24 if free < hin else -24); c.drawCircle(kx, (y0 + y1) / 2 + 30, 13, fill('#C9A24A')); c.drawCircle(kx, (y0 + y1) / 2 + 30, 13, stroke(5))
    c.drawRect(r, stroke(24, LINE)) if False else None
    for (xa, ya, xb, yb) in ((x0 - 12, y0 - 14, x0 - 12, y1), (x1 + 12, y0 - 14, x1 + 12, y1), (x0 - 24, y0 - 14, x1 + 24, y0 - 14)): c.drawLine(xa, ya, xb, yb, stroke(28, LINE, cap=skia.Paint.kButt_Cap)); c.drawLine(xa, ya, xb, yb, stroke(18, '#7D5A3A', cap=skia.Paint.kButt_Cap))


def lantern(c, t, swing=.1, on=1.0, x=690, y=36):
    a = (4 + 34 * swing) * S1(t, 2.6 + 1.4 * swing); c.save(); c.translate(x, y); c.rotate(a); c.drawLine(0, 0, 0, 150, stroke(6)); c.drawArc(skia.Rect(-26, 140, 26, 200), 180, 180, False, stroke(6))
    g = skia.RRect.MakeRectXY(skia.Rect(-26, 176, 26, 244), 12, 12); c.drawRRect(g, fill('#FFE09A' if on > .1 else '#4A5364')); c.drawRRect(g, stroke(6)); c.drawRect(skia.Rect(-34, 164, 34, 180), fill('#3A3D44')); c.drawRect(skia.Rect(-34, 164, 34, 180), stroke(5)); c.drawRect(skia.Rect(-34, 240, 34, 260), fill('#3A3D44')); c.drawRect(skia.Rect(-34, 240, 34, 260), stroke(5)); c.restore()
    r = math.radians(a); return x - math.sin(r) * 210, y + math.cos(r) * 210


DEF = dict(out='dusk', fire=1.0, frost=0.0, pile=0.0, storm=.4, bend=.2, sag=0.0, crk=0.0, crk2=0.0, wcrk=0.0, wipe=0.0, swing=.1, lamp=1.0, wood=0, door=0.0, bulge=0.0, cab=0.0, drawer=0.0,
           back=0.0, store=0.0, coat=True, shovel=True, amb='#8C93A4', logs_in=2, floor_snow=0.0, door_snow=0.0, tap=0.0, light_out=0.0, winglow=.35, door_out=None, back_out=None, temp=.7, tapice=0.0, wood_out=0)


def room(c, t, **kw):
    """Draw the cabin interior (unlit). Returns the merged state for light_room()."""
    global _pic
    s = dict(DEF); s.update(kw)
    if _pic is None:
        rec = skia.PictureRecorder(); _static_room(rec.beginRecording(skia.Rect(-1600, -900, 3200, 1800))); _pic = rec.finishRecordingAsPicture()
    c.drawPicture(_pic); window(c, t, s['out'], s['frost'], s['pile'], s['wcrk'], s['wipe'], s['bend'], s['storm'], s['light_out'], s['wood_out'])
    # hearth
    c.drawOval(skia.Rect(262, FL - 34, 498, FL - 4), fill('#3A3432'))
    for i in range(s['logs_in']): log(c, 350 + i * 46, FL - 34 - (i % 2) * 22, 170, (-12, 14, -4)[i % 3], 20)
    if s['logs_in'] == 0: c.drawPath(_poly([(280, FL - 10), (330, FL - 44, 380, FL - 40), (450, FL - 44, 490, FL - 10)]), fill('#6A6664'))
    c.save(); c.clipPath(_poly([(240, FL - 8), (240, 660), (380, 590, 520, 660), (520, FL - 8)])); fire(c, 380, FL - 26, s['fire'], t); c.restore()
    for i in range(s['wood']):   # stack beside the hearth
        row, k = (0, i) if i < 4 else (1, i - 4) if i < 7 else (2, i - 7); x = 650 + k * 52 + row * 26; y = FL + 14 - 26 - row * 46; c.drawCircle(x, y, 26, fill('#7A5434')); c.drawCircle(x, y, 26, stroke(6)); c.drawCircle(x, y, 18, fill('#D9B27C')); c.drawCircle(x, y, 9, stroke(3, '#A87C48'))
    # cabinets, drawers, tap
    o = s['cab']; c.drawRect(skia.Rect(1220, 260, 1570, 470), fill('#2A1C12'))
    c.drawLine(1220, 368, 1570, 368, stroke(10, '#5A3F28'))
    for i in (0, 1):
        x0 = 1220 + i * 175; w_ = 175 * (1 - .8 * o); a, b = (x0, x0 + w_) if i == 0 else (x0 + 175 - w_, x0 + 175); r = skia.Rect(a, 260 - 10 * o, b, 470 + 14 * o); c.drawRect(r, fill('#80593A')); c.drawRect(r, stroke(6)); c.drawRect(skia.Rect(a + 18 * (1 - o) + 3, 284, b - 18 * (1 - o) - 3, 446), stroke(4, '#5A3F28')); c.drawCircle(b - 18 if i == 0 else a + 18, 380, 8, fill('#C9A24A'))
    c.drawRect(skia.Rect(1220, 260, 1570, 470), stroke(7))
    for j in range(3):
        op = s['drawer'] if j == int(t * 1.1) % 3 else 0; r = skia.Rect(1232 - 8 * op, 726 + j * 56 + 10 * op, 1386 + 8 * op, 776 + j * 56 + 16 * op); c.drawRect(r, fill('#80593A')); c.drawRect(r, stroke(5)); c.drawLine(1290, 750 + j * 56 + 13 * op, 1330, 750 + j * 56 + 13 * op, stroke(7, '#C9A24A'))
    r = skia.Rect(1400, 726, 1558, 888); c.drawRect(r, fill('#80593A')); c.drawRect(r, stroke(5))
    c.drawPath(_poly([(1470, 684), (1470, 610), (1470, 588, 1444, 588), (1420, 588, 1420, 612)], False), stroke(18, LINE)); c.drawPath(_poly([(1470, 684), (1470, 610), (1470, 588, 1444, 588), (1420, 588, 1420, 612)], False), stroke(10, '#9AA3AE'))
    if s['tap'] > 0: c.drawLine(1420, 618, 1420 + 3 * S1(t, 30), 690, stroke(9 * s['tap'], '#A8D8F0'))
    # thermometer
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(690, 380, 726, 560), 14, 14), fill('#E9E4D6')); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(690, 380, 726, 560), 14, 14), stroke(5)); c.drawLine(708, 540, 708, lerp(536, 400, s['temp']), stroke(8, '#D23A2E')); c.drawCircle(708, 542, 10, fill('#D23A2E'))
    # doors
    plank_door(c, 1650, 250, 1890, FL, s['door'], s['door_out'], 'r', bulge=s['bulge'], t=t); plank_door(c, -510, 250, -290, FL, s['back'], s['back_out'], 'l', '#624229', t=t)
    plank_door(c, -150, 340, 40, FL, s['store'], lambda c: (c.drawRect(skia.Rect(-150, 340, 40, FL), fill('#2A1D13')), c.drawLine(-150, 520, 40, 520, stroke(14, '#6B4B30')), c.drawLine(-150, 660, 40, 660, stroke(14, '#6B4B30'))), 'l', '#7A5534')
    if s['door_snow'] > 0: c.drawPath(_poly([(1600, FL + 20), (1660, FL - 90 * s['door_snow'], 1770, FL - 110 * s['door_snow']), (1880, FL - 90 * s['door_snow'], 1950, FL + 20)]), fill('#EAF0F7'))
    # hooks: coat and shovel
    c.drawCircle(1612, 400, 8, fill('#C9A24A'))
    if s['coat']: shape(c, _poly([(1592, 410), (1612, 396), (1634, 410), (1642, 640), (1584, 640)]), C.JACKET, 6); c.drawLine(1612, 410, 1612, 636, stroke(4, C.JACKET_L))
    if s['shovel']: c.drawLine(1960, 430, 1960, 780, stroke(20, LINE)); c.drawLine(1960, 430, 1960, 780, stroke(11, '#8A6238')); c.drawLine(1932, 430, 1988, 430, stroke(18, LINE)); shape(c, _poly([(1916, 770), (2004, 770), (2008, 860), (1960, 900), (1912, 860)]), '#8D949C', 6)
    if s['floor_snow'] > 0: k = s['floor_snow']; c.drawPath(_poly([(960 - 260 * k, 965), (960 - 120 * k, 965 - 74 * k, 960, 965 - 80 * k), (960 + 130 * k, 965 - 70 * k, 960 + 270 * k, 965)]), fill('#EAF0F7'))
    ceiling(c, t, s['sag'], s['crk'], s['crk2']); s['lan'] = lantern(c, t, s['swing'], s['lamp'])
    return s


def light_room(c, t, s, extra=()):
    lx, ly = s['lan']; fl = 1 + .03 * S1(t, 12)
    wl = {'dusk': '#9FB4D0', 'night': '#5B74A8', 'white': '#A9BCD8', 'dark': '#33466E'}[s['out']]
    light(c, s['amb'], [fire_light(380, 780, s['fire'], t), (lx, ly, 760 * fl, '#FFC98A', .62 * s['lamp']), (980, 470, 620, wl, s['winglow'])] + list(extra))
    if s['fire'] > .02: glow(c, 380, 790, 330, '#FF7A24', 105 * s['fire'] * (1 + .1 * S1(t, 11)))
    if s['lamp'] > .1: glow(c, lx, ly, 170, '#FFC870', 130 * s['lamp'])
    if s['light_out'] > 0: glow(c, 980, 460, 420, '#FFD9A0', 110 * s['light_out'])


def table(c, x0=860, x1=1230, y=776):
    for lx in (x0 + 26, x1 - 48): c.drawRect(skia.Rect(lx, y + 24, lx + 22, 985), fill('#6A4A2E')); c.drawRect(skia.Rect(lx, y + 24, lx + 22, 985), stroke(5))
    c.drawRect(skia.Rect(x0 + 10, y + 30, x1 - 10, y + 56), fill('#5E4129')); c.drawRect(skia.Rect(x0 + 10, y + 30, x1 - 10, y + 56), stroke(5)); r = skia.RRect.MakeRectXY(skia.Rect(x0, y, x1, y + 32), 6, 6); c.drawRRect(r, fill('#8F6A46')); c.drawRRect(r, stroke(7)); c.drawLine(x0 + 14, y + 10, x1 - 14, y + 10, stroke(4, '#B08860'))


def thing(c, kind, x, y, s=1.0, v=0.0, t=0.0):
    """Supplies; (x, y) = bottom centre. v = level / state."""
    c.save(); c.translate(x, y); c.scale(s, s)
    if kind == 'can':
        c.drawRect(skia.Rect(-40, -100, 40, 0), fill('#B9BCC2')); c.drawRect(skia.Rect(-40, -82, 40, -20), fill('#A8552B')); c.drawOval(skia.Rect(-22, -70, 0, -36), fill('#E9C48A')); c.drawOval(skia.Rect(2, -64, 24, -30), fill('#E9C48A')); c.drawRect(skia.Rect(-40, -100, 40, 0), stroke(6)); c.drawOval(skia.Rect(-40, -110, 40, -90), fill('#D6D9DE' if v == 0 else '#3A2A20')); c.drawOval(skia.Rect(-40, -110, 40, -90), stroke(5))
    elif kind == 'crackers':
        p = _poly([(-58, 0), (-64, -130), (64, -130), (58, 0)]); shape(c, p, '#D8B06A', 6); c.drawPath(_poly([(-64, -130), (-50, -146), (-32, -130), (-14, -146), (4, -130), (22, -146), (42, -130), (54, -146), (64, -130)]), fill('#C49A54')); r = skia.RRect.MakeRectXY(skia.Rect(-34, -98, 34, -30), 8, 8); c.drawRRect(r, fill('#F0DDB0')); c.drawRRect(r, stroke(4)); [c.drawCircle(-16 + 16 * (i % 3), -80 + 18 * (i // 3), 3, fill('#A87C48')) for i in range(9)]
    elif kind == 'bottle':
        r = skia.RRect.MakeRectXY(skia.Rect(-36, -190, 36, 0), 20, 20); c.drawRRect(r, fill('#CFE6F2', 215)); c.save(); c.clipRRect(r); sl = 7 * S1(t, 6) * (1 if v > .1 else 0); yl = -190 * v; c.drawPath(_poly([(-40, yl + sl), (40, yl - sl), (40, 4), (-40, 4)]), fill('#5FA9D8', 235)); c.restore(); c.drawRRect(r, stroke(6)); c.drawRect(skia.Rect(-16, -222, 16, -190), fill('#2F6FA8')); c.drawRect(skia.Rect(-16, -222, 16, -190), stroke(5)); c.drawLine(-20, -160, -20, -50, stroke(5, '#FFFFFF', 150))
    elif kind in ('pot', 'jar', 'bucket'):
        w_, h_, cl = dict(pot=(90, 100, '#6E737C'), jar=(50, 130, '#CFE6F2'), bucket=(80, 130, '#8D9BA8'))[kind]; p = _poly([(-w_, -h_), (w_, -h_), (w_ * .84, 0), (-w_ * .84, 0)]); shape(c, p, cl, 6)
        if kind == 'jar': c.save(); c.clipPath(p); c.drawRect(skia.Rect(-w_, -h_ * v, w_, 0), fill('#5FA9D8', 235)); c.restore(); c.drawPath(p, stroke(6))
        c.drawOval(skia.Rect(-w_, -h_ - 16, w_, -h_ + 16), fill('#2F3339')); 
        if v > .05: q = .5 + .5 * v; c.drawOval(skia.Rect(-w_ * q, -h_ - 12 * q + 6 * (1 - v), w_ * q, -h_ + 12 * q + 6 * (1 - v)), fill('#5FA9D8'))
        c.drawOval(skia.Rect(-w_, -h_ - 16, w_, -h_ + 16), stroke(6))
        if kind == 'pot': c.drawLine(w_, -h_ + 26, w_ + 70, -h_ + 14, stroke(18)); c.drawLine(w_, -h_ + 26, w_ + 68, -h_ + 14, stroke(9, '#3A3D44'))
    elif kind == 'radio':   # v: dial position; negative = switched off / dead
        on = v >= 0; r = skia.RRect.MakeRectXY(skia.Rect(-130, -150, 130, 0), 16, 16); c.drawRRect(r, fill('#7A4B32')); c.drawRRect(r, stroke(7)); c.drawCircle(-62, -76, 48, fill('#241A14')); [c.drawLine(-104, -108 + k * 13, -20, -108 + k * 13, stroke(4, '#8A6A4C')) for k in range(6)]; c.drawCircle(-62, -76, 48, stroke(6))
        c.drawRect(skia.Rect(8, -128, 112, -90), fill('#FFD98A' if on else '#5E5748')); c.drawRect(skia.Rect(8, -128, 112, -90), stroke(5)); [c.drawLine(18 + k * 14, -126, 18 + k * 14, -114, stroke(3)) for k in range(7)]
        dx = 14 + 92 * abs(v) % 100; c.drawLine(dx, -128, dx, -90, stroke(5, '#D23A2E')); c.drawCircle(40, -48, 20, fill('#2A2420')); c.drawCircle(40, -48, 20, stroke(5)); aa = abs(v) * 7; c.drawLine(40, -48, 40 + 16 * math.cos(aa), -48 + 16 * math.sin(aa), stroke(5, '#D9B27C')); c.drawCircle(92, -48, 9, fill('#FF5A3A' if on else '#4A2420')); c.drawCircle(92, -48, 9, stroke(4)); c.drawLine(100, -150, 176, -310, stroke(8)); c.drawCircle(176, -310, 7, fill(LINE))
        if on: glow(c, 60, -108, 110, '#FFC870', 70)
    elif kind == 'phone': shape(c, _poly([(-62, 2), (-48, -34), (58, -34), (66, 2), (66, 9), (-62, 9)]), '#202024', 5); c.drawPath(_poly([(-51, -3), (-41, -29), (51, -29), (56, -3)]), fill('#A9C6F2'))
    elif kind == 'flashlight': r = skia.RRect.MakeRectXY(skia.Rect(-80, -36, 50, 0), 10, 10); c.drawRRect(r, fill('#2B2B30')); c.drawRRect(r, stroke(6)); shape(c, _poly([(50, -40), (92, -50), (92, 12), (50, 4)]), '#3A3A40', 6)
    elif kind == 'blanket': [(c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-110, -34 * (k + 1), 110, -34 * k), 16, 16), fill(('#7A3B34', '#8A5A3A')[k % 2])), c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-110, -34 * (k + 1), 110, -34 * k), 16, 16), stroke(6))) for k in range(2)]
    c.restore()


def bighand(c, x, y, ang=-90, s=3.0, jacket=False, glove=False, tremble=0.0, t=0.0):
    """Close-up of the hero's hand (white round hand + sleeve). ang = direction the arm comes FROM (degrees)."""
    c.save(); c.translate(x + tremble * S1(t, 47), y + tremble * S1(t, 39, 1)); c.rotate(ang); c.scale(s, s); sl = C.JACKET if jacket else C.OLIVE
    p = skia.Rect(24, -36, 900, 36); c.drawRect(p, fill(sl)); c.drawRect(skia.Rect(24, 14, 900, 36), fill('#000000', 45)); c.drawRect(p, stroke(8)); r = skia.RRect.MakeRectXY(skia.Rect(14, -40, 46, 40), 10, 10); c.drawRRect(r, fill(C.OLIVE_D)); c.drawRRect(r, stroke(7))
    c.drawCircle(0, 0, 36, fill(C.GLOVE if glove else C.WHITE)); c.save(); cp = skia.Path(); cp.addCircle(0, 0, 36); c.clipPath(cp, doAntiAlias=True); 
    if not glove: c.drawPath(skia.Op(cp, skia.Path().addCircle(-6, -8, 36), skia.kDifference_PathOp), fill(C.SHADE))
    c.restore(); c.drawCircle(0, 0, 36, stroke(8)); c.restore()


# ------------------------------------------------------------------ beam and rescue vehicle
def beam(c, x, y, ang, L=1500, w=230, k=1.0, colr='#FFF3CF'):
    c.save(); c.translate(x, y); c.rotate(ang); p = _poly([(0, -14), (L, -w), (L + 90, 0, L, w), (0, 14)])
    for q, a in ((1.0, 60), (.6, 70), (.3, 80)):
        p = _poly([(0, -12), (L, -w * q), (L, w * q), (0, 12)]); g = lgrad(0, 0, L, 0, [(colr, int(a * k * 1.5)), (colr, int(a * k * .5)), (colr, 0)], [0, .5, 1]); c.drawPath(p, plus(blur(g, 8)))
    c.restore(); glow(c, x, y, 90, colr, 190 * k)


def rescue_truck(c, x, y, s, t, d=-1, lights=1.0, moving=1.0, door=0.0):
    """Tracked orange rescue vehicle, side view facing d."""
    c.save(); c.translate(x, y + 4 * moving * S1(t, 17)); c.scale(s * d, s)
    tr = skia.RRect.MakeRectXY(skia.Rect(-560, -210, 500, 0), 100, 100); c.drawRRect(tr, fill('#22242A')); c.drawRRect(tr, stroke(9)); ph = (t * 260 * moving) % 60
    for i in range(18): xx = -520 + i * 60 - ph; (c.drawLine(max(-530, min(470, xx)), -6, max(-530, min(470, xx)), 12, stroke(16)), c.drawLine(max(-530, min(470, xx)), -218, max(-530, min(470, xx)), -204, stroke(14)))
    for i in range(5): xx = -430 + i * 200; c.drawCircle(xx, -104, 68, fill('#4A4E58')); c.drawCircle(xx, -104, 68, stroke(8)); a = t * 5 * moving; [c.drawLine(xx, -104, xx + 54 * math.cos(a + k * 2.09), -104 + 54 * math.sin(a + k * 2.09), stroke(10, '#2B2E36')) for k in range(3)]
    shape(c, _poly([(-600, -230), (-600, -640), (120, -640), (220, -640, 300, -470), (560, -430), (590, -230)]), '#E8701E', 10); c.drawRect(skia.Rect(-600, -330, 584, -290), fill('#F3EFE4')); c.drawRect(skia.Rect(-600, -330, 584, -290), stroke(5))
    shape(c, _poly([(20, -600), (110, -600), (180, -590, 250, -460), (20, -460)]), '#FFE2A8' if lights > 0 else '#3A4656', 8); r = skia.Rect(-220, -600, -20, -240); c.drawRect(r, fill('#D9641A' if door < .5 else '#FFDFA0')); c.drawRect(r, stroke(8)); w_ = skia.Rect(-196, -580, -44, -460); c.drawRect(w_, fill('#FFE2A8')); c.drawRect(w_, stroke(7)); 
    for k in range(2): w_ = skia.Rect(-560 + k * 160, -580, -430 + k * 160, -460); c.drawRect(w_, fill('#FFE2A8')); c.drawRect(w_, stroke(7))
    f = skia.Font(skia.Typeface('DejaVu Sans', skia.FontStyle.Bold()), 58); c.save(); c.translate(-430, -355); c.scale(d, 1); tw = f.measureText('RESCUE'); c.drawString('RESCUE', -tw / 2, 0, f, fill('#FFFFFF')); c.restore()
    c.drawRect(skia.Rect(-600, -664, 130, -634), fill('#3A3D44')); c.drawRect(skia.Rect(-600, -664, 130, -634), stroke(6)); c.drawPath(_poly([(-600, -664), (-420, -720, -230, -700), (0, -710, 130, -664)]), fill('#EEF3F8'))
    c.drawCircle(556, -380, 30, fill('#FFF6DA')); c.drawCircle(556, -380, 30, stroke(7)); b = .5 + .5 * S1(t, 9); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(40, -700, 110, -660), 12, 12), fill('#FFB02E')); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(40, -700, 110, -660), 12, 12), stroke(6)); c.restore()
    glow(c, x + 75 * s * d, y - 690 * s, 240 * s, '#FFA020', 170 * b * lights)


def headlights(c, x, y, k=1.0, gap=60, r=130, colr='#FFE9BE'):
    for sx in (-1, 1): glow(c, x + sx * gap / 2, y, r, colr, 220 * k); c.drawCircle(x + sx * gap / 2, y, max(2, r * .1), fill('#FFFDF2', int(255 * min(1, k))))


RESCUE = dict(OLIVE='#E8701E', OLIVE_D='#C4581A', OLIVE_L='#F28A3C', TROUSER='#3A4252', TROUSER_D='#2B3240', SHOE='#2A2A2E', SHOE_D='#1A1A1E')
