"""LAST ONE ALIVE - Episode 03 locations. One real 3-D set, in metres: X right (the current and the wind run +X), Y up from the
street, Z away from the camera. Every outdoor shot is a camera placed in this set, so the water level, the roof, the platform,
the tank, the bridge and the neighbours always agree with the plan's heights."""
import math, random
import numpy as np, skia
from . import char as C
from . import sets as S
from .char import col, fill, stroke, _poly, LINE
from .frost import S1, light, glow, beam, plus
from .world import W, H, K, ease, lerp, lgrad, rgrad, blur, vignette
from .ep03_plan import level, ROOF, WALL, PLAT, AC, HUT, TANK0, TANK1, NEXT

HM = 1.75 / 1000          # hero units -> metres
E = lambda t, a, d: ease(K(t, a, d))


def hexrgb(h): h = h.lstrip('#'); return [int(h[i:i + 2], 16) for i in (0, 2, 4)]
def mix(a, b, k): k = max(0, min(1, k)); p, q = hexrgb(a), hexrgb(b); return '#%02X%02X%02X' % tuple(int(round(x + (y - x) * k)) for x, y in zip(p, q))
def shade(h, k): return mix(h, '#000000' if k < 1 else '#FFFFFF', 1 - k if k < 1 else k - 1)


# ------------------------------------------------------------------ camera
class Cam:
    def __init__(s, pos, tgt, f=1400, roll=0.0, shake=0.0, t=0.0):
        s.p = np.array(pos, float); d = np.array(tgt, float) - s.p; s.f = f; s.roll = roll; s.t = t
        s.sx = shake * (S1(t, 37) + .6 * S1(t, 61)); s.sy = shake * (S1(t, 43, 1) + .5 * S1(t, 71, 2))
        s.yaw = math.atan2(d[0], d[2]); s.pit = math.atan2(d[1], math.hypot(d[0], d[2])); cy, sy, cp, sp = math.cos(s.yaw), math.sin(s.yaw), math.cos(s.pit), math.sin(s.pit)
        s.R = np.array([[cy, 0, -sy], [-sy * sp, cp, -cy * sp], [sy * cp, sp, cy * cp]])

    def begin(s, c): c.save(); c.translate(W / 2 + s.sx, H / 2 + s.sy); c.rotate(s.roll); c.translate(-W / 2, -H / 2)

    def P(s, X, Y, Z):
        q = s.R @ (np.array([X, Y, Z], float) - s.p); w = max(q[2], .05); return W / 2 + s.f * q[0] / w, H / 2 - s.f * q[1] / w, q[2]

    def ppm(s, X, Y, Z): return s.f / max(.05, (s.R @ (np.array([X, Y, Z], float) - s.p))[2])

    def many(s, A):      # (n,3) -> screen x, y, depth
        q = (A - s.p) @ s.R.T; w = np.maximum(q[:, 2], .05); return W / 2 + s.f * q[:, 0] / w, H / 2 - s.f * q[:, 1] / w, q[:, 2]

    def M(s, O, U, V):
        """Matrix that lets us draw flat art in metres on the plane O + u*U + v*V."""
        a, b, o = s.R @ np.array(U, float), s.R @ np.array(V, float), s.R @ (np.array(O, float) - s.p); f = s.f; m = []
        for r in (0, 1, 2):
            m += [f * q[0] + W / 2 * q[2] if r == 0 else -f * q[1] + H / 2 * q[2] if r == 1 else q[2] for q in (a, b, o)]
        return skia.Matrix(m)

    def on(s, c, O, U, V): c.save(); c.concat(s.M(O, U, V))
    def horizon(s): return H / 2 + s.f * math.tan(s.pit)
    def dist(s, X, Y, Z): return float(np.linalg.norm(np.array([X, Y, Z]) - s.p))


def track(u, k, t=0.0, shake=0.0, roll=0.0, e=True):
    """k = (px,py,pz, tx,ty,tz, f) or two of them: a camera move over the shot."""
    a = k[0] if isinstance(k[0], (tuple, list)) else k; b = k[1] if isinstance(k[0], (tuple, list)) else k; q = ease(u) if e else u
    v = [lerp(x, y, q) for x, y in zip(a, b)]; return Cam(v[:3], v[3:6], v[6], roll, shake, t)


# ------------------------------------------------------------------ sky, light mood, rain
MOODS = dict(  # sky top, middle, horizon | water near, far | ambient light on people and things
    dawn=('#4A5660', '#7B8A8E', '#A7B2AC', '#6A6B55', '#8E978C', '#B9C4C2'), storm=('#39434C', '#66737A', '#9FAAA6', '#6B6C56', '#8A948A', '#B9C4C6'),
    dark=('#20272E', '#3C474F', '#76847F', '#50533F', '#6C776C', '#98A6AC'), noon=('#2E3840', '#5C6A72', '#98A5A3', '#64674F', '#838E84', '#B2BEC2'),
    clear=('#46525C', '#8C8E88', '#E2B878', '#5F5E4C', '#A99A78', '#C9BCA4'), gold=('#5A5F74', '#C08A66', '#FFCE82', '#6E6048', '#D8A66A', '#EBC9A0'), grey2=('#434955', '#7F7C7C', '#B79C82', '#5B5748', '#8F8877', '#B8AEA6'))


def mood(m):
    if isinstance(m, str): return MOODS[m]
    a, b, k = m; return tuple(mix(x, y, k) for x, y in zip(MOODS[a], MOODS[b]))


_CL = [(random.Random(i).random(), random.Random(i + 50).random(), random.Random(i + 90).random()) for i in range(26)]


def sky(c, cam, t, m, speed=1.0, sun=None, cloud=1.0):
    hy = cam.horizon(); c.drawRect(skia.Rect(-400, -600, W + 400, max(hy + 4, 0)), lgrad(0, hy - 1150, 0, hy, [m[0], m[1], m[2]], [0, .6, 1]))
    if sun: x, y, k = sun; x, y, _ = cam.P(x, y, 900); glow(c, x, y, 620, '#FFB45E', 150 * k); glow(c, x, y, 130, '#FFE9B8', 255 * k)
    px = -cam.yaw * cam.f
    for i, (a, b, r) in enumerate(_CL):
        h = (b ** 1.4) * 820; sc = .35 + 1.1 * h / 820; x = (a * 3400 + px + t * speed * (14 + 40 * r) * sc) % 3400 - 740; y = hy - 60 - h; w = (260 + 320 * r) * (.5 + sc)
        dk = mix(m[0], '#0A0D10', .25); c.save(); c.translate(x, y); c.scale(1, .3)
        for q, (dx, rr) in enumerate(((-.55, .55), (0, .8), (.5, .6))): c.drawCircle(dx * w, 0, rr * w, rgrad(dx * w, 0, rr * w, [(dk, int(150 * cloud)), (dk, int(80 * cloud)), (dk, 0)], [0, .55, 1])); c.drawCircle(dx * w, -rr * w * .5, rr * w * .7, rgrad(dx * w, -rr * w * .5, rr * w * .7, [(m[2], int(44 * cloud)), (m[2], 0)]))
        c.restore()


_RN = {}


def rain(c, t, k=.6, wind=.5, a=1.0, seed=1, colr='#D5E0E4'):
    """Rain in three depths; wind bends the streaks towards screen right."""
    if k <= 0: return
    m = 240
    for li, (n, sp, sz, al, L) in enumerate(((420, 1500, 1.5, 80, .022), (260, 2300, 2.4, 105, .024), (70, 3300, 4.6, 80, .026))):
        n = int(n * (.15 + 1.1 * k)); key = (seed * 10 + li, n)
        if key not in _RN: _RN[key] = np.random.default_rng(key[0]).random((n, 4))
        f = _RN[key]; vy = sp * (1 - .35 * wind); vx = sp * 1.15 * wind; g = .85 + .3 * f[:, 2]
        x = (f[:, 0] * (W + 2 * m) + vx * t * g) % (W + 2 * m) - m; y = (f[:, 1] * (H + 2 * m) + vy * t * g) % (H + 2 * m) - m; pts = []
        for i in range(n): pts += [skia.Point(float(x[i]), float(y[i])), skia.Point(float(x[i] - vx * L), float(y[i] - vy * L))]
        c.drawPoints(skia.Canvas.kLines_PointMode, pts, stroke(sz, colr, int(al * a)))


def spray(c, t, k=.5, colr='#DDE6E4'):
    """Sheets of blown spray crossing left to right."""
    for i in range(5):
        x = ((i * 733 + (900 + 300 * i) * t) % (W + 1800)) - 900; y = 220 + i * 190 + 50 * S1(t, .9, i)
        c.save(); c.translate(x, y); c.scale(1, .2); c.drawCircle(0, 0, 760, rgrad(0, 0, 760, [(colr, int(95 * k)), (colr, 0)])); c.restore()


def bolt(c, x, y, L, seed, a=1.0, cl='#F2F6FF'):
    r = random.Random(seed); p = skia.Path(); p.moveTo(x, y); yy = y
    while yy < y + L: yy += r.uniform(30, 70); x += r.uniform(-46, 46); p.lineTo(x, yy)
    c.drawPath(p, plus(blur(stroke(20, '#9FB6E8', int(150 * a)), 10))); c.drawPath(p, stroke(5, cl, int(255 * a)))


def flash(c, a, cl='#E6EEFF'):
    if a > .01: c.drawRect(skia.Rect(-10, -10, W + 10, H + 10), fill(cl, int(255 * min(1, a))))


# ------------------------------------------------------------------ water surface
_WV = [np.random.default_rng(70 + i).random((n, 5)) for i, n in enumerate((900, 1000, 900))]


def sea(c, cam, t, L, m, chop=1.0, speed=1.6, gold=0.0, clip=None):
    """The flood seen from above its surface: colour, moving crests carried to the right, light on the horizon."""
    hy = cam.horizon()
    if hy > H + 300: return
    n, fr = m[3], m[4]; y0 = max(hy, -400); c.save()
    if clip is not None: c.clipPath(clip, doAntiAlias=True)
    c.drawRect(skia.Rect(-400, y0, W + 400, H + 500), lgrad(0, hy, 0, hy + 900, [fr, mix(fr, n, .6), n, shade(n, .82)], [0, .12, .5, 1]))
    if gold: c.drawRect(skia.Rect(-400, y0, W + 400, hy + 500), lgrad(0, hy, 0, hy + 500, [('#FFC873', int(150 * gold)), ('#FFC873', 0)]))
    ca = np.array([cam.p[0], 0, cam.p[2]]); fw = np.array([math.sin(cam.yaw), 0, math.cos(cam.yaw)])
    for q, (S_, ln, wd) in enumerate(((70, .9, .05), (280, 3.4, .14), (1300, 15, .5))):
        w = _WV[q]; cx, cz = ca[0] + fw[0] * S_ * .42, ca[2] + fw[2] * S_ * .42
        X = (w[:, 0] * S_ + speed * (.8 + .5 * w[:, 3]) * t * (1 + q * .8) - cx + S_ / 2) % S_ - S_ / 2 + cx; Z = (w[:, 1] * S_ - cz + S_ / 2) % S_ - S_ / 2 + cz
        dy = .10 * chop * (1 + q) * np.sin(t * 1.7 + w[:, 2] * 40 + X * .4); half = ln * (.35 + .8 * w[:, 4]) * (.75 + .25 * np.sin(t * 1.3 + w[:, 2] * 20)); Y = np.full(len(X), L)
        A = np.stack([X - half, Y + dy * .3, Z], 1); B = np.stack([X, Y + dy + .02, Z + half * .12], 1); D_ = np.stack([X + half, Y + dy * .3, Z], 1)
        ax, ay, ad = cam.many(A); bx, by, bd = cam.many(B); dx, dyy, dd = cam.many(D_); ok = (ad > .8) & (dd > .8) & (bx > -300) & (bx < W + 300) & (by < H + 200); far = bd > S_ * .72
        ok &= ~far; near = bd < (0 if q == 0 else S_ / 9); ok &= ~near
        for cl, al, sel in ((mix(fr, '#F2F3E6', .55), 125, w[:, 2] < .5), (shade(n, .55), 105, w[:, 2] >= .5)):
            for lo, hi in ((.8, 6), (6, 18), (18, 60), (60, 200), (200, 1300)):
                g = np.nonzero(ok & sel & (bd >= lo) & (bd < hi))[0]
                if not len(g): continue
                pts = []
                for i in g: b_ = skia.Point(float(bx[i]), float(by[i])); pts += [skia.Point(float(ax[i]), float(ay[i])), b_, b_, skia.Point(float(dx[i]), float(dyy[i]))]
                c.drawPoints(skia.Canvas.kLines_PointMode, pts, stroke(max(1.1, min(9, wd * cam.f / ((lo + hi) / 2) * 1.3)), cl, int(al * (.6 + .4 * min(1, chop)))))
    c.restore()


def foam_line(c, cam, a, b, L, t, k=1.0, w=.16, seed=0):
    """White water where a wall meets the flood, from (x,z) a to b."""
    n = max(4, int(math.hypot(b[0] - a[0], b[1] - a[1]) / .7)); r = [i / n for i in range(n + 1)]; P = []
    for i in r:
        x, z = lerp(a[0], b[0], i), lerp(a[1], b[1], i); y = L + (.06 + .12 * k) * S1(t, 3.1, i * n * 1.3 + seed) * S1(t, 1.7, i * 5) + .05; P.append(cam.P(x, y, z))
    if min(p[2] for p in P) < .3: return
    p = skia.Path(); p.moveTo(P[0][0], P[0][1]); [p.lineTo(q[0], q[1]) for q in P[1:]]; px = cam.f / max(1, sum(q[2] for q in P) / len(P))
    c.drawPath(p, stroke(max(1.5, w * px * 1.9), '#4B4D40', 120)); c.drawPath(p, stroke(max(1.2, w * px), '#E9ECE2', int(200 * min(1, .6 + .4 * k))))


# ------------------------------------------------------------------ solids
def quad(c, cam, pts, paint, line=None):
    q = [cam.P(*p) for p in pts]
    if min(x[2] for x in q) < .1: return
    p = _poly([(x[0], x[1]) for x in q]); c.drawPath(p, paint)
    if line: c.drawPath(p, line)


def lw(cam, d, m=.05, lo=1.4, hi=9): return max(lo, min(hi, m * cam.f / max(.5, d)))


def box(c, cam, x0, x1, y0, y1, z0, z1, cl, edge=.05, art=None, sh=(1.0, .78, 1.12), L=None, haze=None):
    """Axis-aligned box; only the faces turned to the camera. art[side](c, w, h) draws in metres on that face (y up)."""
    if L is not None:
        if y1 <= L: return
        y0 = max(y0, L)
    px, py, pz = cam.p; d = cam.dist(max(x0, min(px, x1)), max(y0, min(py, y1)), max(z0, min(pz, z1))); hz = lambda q: mix(q, haze[0], haze[1](d)) if haze else q; e = stroke(1, LINE); fs = []
    if pz < z0: fs.append(('front', (x0, y0, z0), (1, 0, 0), (0, 1, 0), x1 - x0, y1 - y0, sh[0]))
    if pz > z1: fs.append(('back', (x1, y0, z1), (-1, 0, 0), (0, 1, 0), x1 - x0, y1 - y0, sh[0]))
    if px < x0: fs.append(('left', (x0, y0, z1), (0, 0, -1), (0, 1, 0), z1 - z0, y1 - y0, sh[1]))
    if px > x1: fs.append(('right', (x1, y0, z0), (0, 0, 1), (0, 1, 0), z1 - z0, y1 - y0, sh[1] * .94))
    if py > y1: fs.append(('top', (x0, y1, z0), (1, 0, 0), (0, 0, 1), x1 - x0, z1 - z0, sh[2]))
    if py < y0: fs.append(('bottom', (x0, y0, z1), (1, 0, 0), (0, 0, -1), x1 - x0, z1 - z0, .5))
    w_ = max(edge * .5, 1.4 * d / cam.f)
    for nm, O, U, V, w, h, k in fs:
        cam.on(c, O, U, V); r = skia.Rect(0, 0, w, h); c.drawRect(r, fill(hz(shade(cl, k))))
        if art and nm in art: c.save(); c.clipRect(r, doAntiAlias=True); art[nm](c, w, h, y0, k, hz); c.restore()
        c.drawRect(r, stroke(w_, hz(LINE))); c.restore()


def obox(c, cam, ctr, size, yaw=0.0, tilt=0.0, pitch=0.0, cl='#888888', art=None, edge=.04):
    """Oriented box: ctr = centre, size = (length along local x, height, depth)."""
    a, b, g = math.radians(yaw), math.radians(tilt), math.radians(pitch); Ry = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]); Rz = np.array([[math.cos(b), -math.sin(b), 0], [math.sin(b), math.cos(b), 0], [0, 0, 1]]); Rx = np.array([[1, 0, 0], [0, math.cos(g), -math.sin(g)], [0, math.sin(g), math.cos(g)]])
    R = Ry @ Rz @ Rx; o = np.array(ctr, float); l, h, w = (q / 2 for q in size); ex, ey, ez = R[:, 0], R[:, 1], R[:, 2]; d = cam.dist(*o); w_ = max(edge * .5, 1.4 * d / cam.f)
    for nm, n, O, U, V, fw, fh, k in (('side', -ez, o - ex * l - ey * h - ez * w, ex, ey, 2 * l, 2 * h, 1.0), ('side2', ez, o + ex * l - ey * h + ez * w, -ex, ey, 2 * l, 2 * h, .95), ('nose', ex, o + ex * l - ey * h - ez * w, ez, ey, 2 * w, 2 * h, .8), ('tail', -ex, o - ex * l - ey * h + ez * w, -ez, ey, 2 * w, 2 * h, .8), ('top', ey, o - ex * l + ey * h - ez * w, ex, ez, 2 * l, 2 * w, 1.12), ('bottom', -ey, o - ex * l - ey * h + ez * w, ex, -ez, 2 * l, 2 * w, .5)):
        if n @ (cam.p - (o + n * (h if nm in ('top', 'bottom') else l if nm in ('nose', 'tail') else w))) <= 0: continue
        cam.on(c, O, U, V); r = skia.Rect(0, 0, fw, fh); c.drawRect(r, fill(shade(cl, k)))
        if art and nm in art: art[nm](c, fw, fh, k)
        c.drawRect(r, stroke(w_)); c.restore()


def cyl(c, cam, X, Z, r, y0, y1, cl, bands=(), L=None, line=.05):
    if L is not None:
        if y1 <= L: return
        y0 = max(y0, L)
    a, b = cam.P(X, y0, Z), cam.P(X, y1, Z)
    if a[2] < .3: return
    p0, p1 = cam.f / a[2], cam.f / max(.3, b[2]); dh = math.hypot(cam.p[0] - X, cam.p[2] - Z) + .01; e = lambda y: max(-.95, min(.95, (cam.p[1] - y) / math.hypot(dh, cam.p[1] - y)))
    r0, r1 = r * p0, r * p1; e0, e1 = r0 * e(y0), r1 * e(y1); lw_ = stroke(max(1.6, line * p1)); p = skia.Path(); p.moveTo(b[0] - r1, b[1]); p.lineTo(a[0] - r0, a[1])
    p.arcTo(skia.Rect(a[0] - r0, a[1] - abs(e0), a[0] + r0, a[1] + abs(e0)), 180, -180 if e0 >= 0 else 180, False); p.lineTo(b[0] + r1, b[1]); p.arcTo(skia.Rect(b[0] - r1, b[1] - abs(e1), b[0] + r1, b[1] + abs(e1)), 0, 180 if e1 >= 0 else -180, False); p.close()
    c.drawPath(p, lgrad(a[0] - r0, 0, a[0] + r0, 0, [shade(cl, .8), shade(cl, 1.08), cl, shade(cl, .55)], [0, .3, .6, 1]))
    for v in bands:
        if L is not None and v < L: continue
        q = cam.P(X, v, Z); rr = r * cam.f / q[2]; ee = rr * e(v); c.drawArc(skia.Rect(q[0] - rr, q[1] - abs(ee), q[0] + rr, q[1] + abs(ee)), 0, 180 if ee >= 0 else -180, False, stroke(max(1.4, .05 * p1), shade(cl, .5)))
    c.drawPath(p, lw_); q = b if e1 > 0 else a; rr, ee = (r1, e1) if e1 > 0 else (r0, abs(e0)); o = skia.Rect(q[0] - rr, q[1] - ee, q[0] + rr, q[1] + ee); c.drawOval(o, fill(shade(cl, 1.1 if e1 > 0 else .4))); c.drawOval(o, lw_)


def rod(c, cam, a, b, r=.04, cl='#5A5F64', L=None):
    if L is not None:
        if max(a[1], b[1]) <= L: return
        if min(a[1], b[1]) < L:
            lo, hi = (a, b) if a[1] < b[1] else (b, a); k = (L - lo[1]) / (hi[1] - lo[1]); a, b = tuple(l + (h - l) * k for l, h in zip(lo, hi)), hi
    p, q = cam.P(*a), cam.P(*b)
    if min(p[2], q[2]) < .25: return
    w = max(1.6, 2 * r * cam.f / ((p[2] + q[2]) / 2)); c.drawLine(p[0], p[1], q[0], q[1], stroke(w + max(1.6, w * .4))); c.drawLine(p[0], p[1], q[0], q[1], stroke(w, cl))


# ------------------------------------------------------------------ people in the set
WET = {}


def pal(k):
    """k = 0 dry .. 1 soaked: the same clothes, one shade darker."""
    q = 1 - .24 * k; return dict(OLIVE=shade('#4F5A2C', q), OLIVE_D=shade('#3C4521', q), OLIVE_L=shade('#5E6A36', q), TROUSER=shade('#2A2A2D', q), TROUSER_D=shade('#1D1D20', q), SHOE=shade('#5B3F27', q), SHOE_D=shade('#47301D', q))


def wet(t): return .15 * K(t, 73, 2) + .85 * K(t, 123, 20) - .35 * K(t, 328, 12)


def blinkf(t, ph=0.0): return 1.0 if (t + ph) % 3.7 < .12 else 0.0
def walk(ph, st=1.0): l, b, s = C.walk_frame(ph, st); return dict(legs=l, bob=b, swing=s)


def turn(lean, d, v): a = math.radians(-lean * d); return v[0] * math.cos(a) - v[1] * math.sin(a), v[0] * math.sin(a) + v[1] * math.cos(a)


def pose(t, **kw):
    """Defaults for the hero; wh = hands given in upright directions even when the body leans."""
    d = dict(view='front', dir=1, blink=blinkf(t), bob=4 * S1(t, 2.1), feat=dict(hood=1) if t > 123.9 else {}, pack=t > 64.6, t=t, pal=pal(wet(t)), dirt=.25 * K(t, 121, 2) + .45 * K(t, 178, 1)); d.update(kw)
    if d.get('wh'): d['hands'] = tuple(None if h is None else turn(d.get('lean', 0), d['dir'], h) for h in d.pop('wh'))
    return d


def under(c, y, draw, a=.34, x0=-4000, x1=6000):
    """Draw something standing in water: normal above screen height y, dim below it."""
    c.save(); c.clipRect(skia.Rect(x0, -4000, x1, y)); draw(c); c.restore(); c.save(); c.clipRect(skia.Rect(x0, y, x1, 6000)); c.saveLayerAlpha(None, int(255 * a)); draw(c); c.restore(); c.restore()


def ring(c, x, y, r, t, a=1.0, n=3):
    for i in range(n): q = (t * .8 + i / n) % 1; rr = r * (.5 + .9 * q); c.drawOval(skia.Rect(x - rr, y - rr * .22, x + rr, y + rr * .22), stroke(max(1.5, r * .035), '#E6EAE0', int(190 * a * (1 - q))))


def man(c, cam, X, Y, Z, t, L=None, over=None, **kw):
    """The hero (or anyone, with pal=) with his feet at X, Y, Z. L: water level around his legs. over(c) draws in his own units on top."""
    x, y, d = cam.P(X, Y, Z)
    if d < .3: return
    s = HM * cam.f / d; p = pose(t, **kw)
    def dr(c):
        C.draw(c, x, y, s, p)
        if over: c.save(); c.translate(x, y); c.rotate(p.get('rot', 0)); c.scale(s, s); c.translate(0, -p['bob'] + p.get('crouch', 0) + (p.get('sit', 0) or 0)); c.rotate(p.get('lean', 0) * p['dir'], 0, C.HIP_Y); over(c); c.restore()
    if L is not None and L > Y + .02: yl = cam.P(X, L, Z)[1]; under(c, yl, dr); ring(c, x, yl, 210 * s, t)
    else: dr(c)
    return x, y, s


def other(t, pal_, **kw): return dict(dict(pal=pal_, pack=False, feat={}, dirt=0, blink=blinkf(t, 1.3)), **kw)
CREW = dict(OLIVE='#E8701E', OLIVE_D='#C4581A', OLIVE_L='#F28A3C', TROUSER='#E0661A', TROUSER_D='#B8521A', SHOE='#2A2A2E', SHOE_D='#1A1A1E')
def crew(t, **kw): return other(t, CREW, **dict(dict(feat=dict(hood=1, gloves=1, vest=0), expr='determined'), **kw))


def harness(c, k=1.0, buckle=1.0, view='front', d=1):
    """Orange rescue sling round the chest, under the arms and under the pack. k: how far the ends have met, buckle 0 open .. 1 closed."""
    y = -640; w = 116 if view == 'front' else 104 if view == 'q' else 74
    for sx in (-1, 1): x0, x1 = sx * w, sx * lerp(70, 16, k); c.drawLine(x0, y + 14, x1, y, stroke(44)); c.drawLine(x0, y + 14, x1, y, stroke(30, '#F07A1E')); c.drawLine(x0, y + 14, x1, y, stroke(5, '#FFE3A8'))
    g = lerp(26, 9, buckle)
    for sx in (-1, 1): r = skia.RRect.MakeRectXY(skia.Rect(min(sx * g, sx * (g + 30)), y - 26, max(sx * g, sx * (g + 30)), y + 26), 7, 7); c.drawRRect(r, fill('#C9CED2')); c.drawRRect(r, stroke(6))
    if buckle > .9: c.drawRect(skia.Rect(-12, y - 11, 12, y + 11), fill('#E03A2E')); c.drawRect(skia.Rect(-12, y - 11, 12, y + 11), stroke(5))


def blanket(c, t, slip=0.0, wind=.3, view='front', d=1):
    """Short grey rescue blanket over the shoulders, open at the front, the pack stays free behind it."""
    fl = 10 * S1(t, 7) * wind; o = slip * 150
    for sx in (-1, 1):
        p = _poly([(sx * 18, -752 + o), (sx * 80, -790 + o, sx * 138, -742 + o), (sx * 178, -660 + o, sx * 176 + fl, -520 + o * 1.2), (sx * 120 + fl, -500 + o * 1.2, sx * 66 + fl * .6, -512 + o * 1.2), (sx * 74, -640 + o, sx * 18, -752 + o)]); c.drawPath(p, fill('#8D949B')); c.drawPath(p, stroke(8))
        c.drawPath(_poly([(sx * 172 + fl, -548 + o * 1.2), (sx * 118 + fl, -530 + o * 1.2, sx * 70 + fl * .6, -540 + o * 1.2)], False), stroke(10, '#C9CED2')); c.drawLine(sx * 120, -720 + o, sx * 130 + fl * .6, -560 + o, stroke(4, '#6C737A'))


# ------------------------------------------------------------------ the city
def _facade(seed, w, h, shop=False, fl=3.0):
    r = random.Random(seed); n = max(2, int(w / r.uniform(2.3, 3.0))); st = w / n; ww = st * r.uniform(.42, .58); wh = 1.35; g = []; rows = int(h / fl)
    for j in range(rows):
        if j == 0 and shop: continue
        for i in range(n): g.append((i * st + (st - ww) / 2, j * fl + .95, ww, wh, j, r.random()))
    return dict(win=g, n=n, st=st, rows=rows, fl=fl, shop=shop, ledge=r.random() < .6, seed=seed)


class B:
    def __init__(s, x0, x1, z0, z1, h, cl, seed, shop=False, roof=1): s.__dict__.update(x0=x0, x1=x1, z0=z0, z1=z1, h=h, cl=cl, seed=seed, roof=roof); s.f = {'front': _facade(seed, x1 - x0, h, shop), 'back': _facade(seed, x1 - x0, h, shop), 'left': _facade(seed + 1, z1 - z0, h), 'right': _facade(seed + 2, z1 - z0, h)}


CLS = ['#8B8377', '#7A7F80', '#94806C', '#6F7A7C', '#877268', '#9A9384', '#737868', '#8C8F92']
SHOPS = [('MARKET', '#B2402E'), ('PHARMACY', '#2E7D5B'), ('CAFE', '#A8742A'), ('BOOKS', '#3A5D92'), ('BAKERY', '#A85A2E'), ('LAUNDRY', '#4E6E86')]


def _city():
    r = random.Random(11); L = [B(-36, -21, 0, 14, 28.4, '#8A7466', 501), B(23, 42, 0, 14, NEXT, '#8E8B80', 502), B(-62, -42, 0, 14, 33.0, '#75797A', 503), B(48, 66, 0, 14, 31.0, '#7F7468', 504)]
    x = -150
    while x < 190:     # the row across the street, with shops
        w = r.uniform(13, 21); h = r.choice([16, 18, 31.5, 33, 27.4, 36, 21, 39]); L.append(B(x, x + w, 32 + r.uniform(0, 2), 46, h, r.choice(CLS), r.randrange(9999), shop=True)); x += w + r.choice([1.5, 2.5, 9, 13])
    for z, n in ((64, 16), (104, 15), (160, 15), (240, 16), (360, 18)):
        x = -z * 2.0 - 40
        while x < z * 2.4 + 160:
            w = r.uniform(14, 28) * (1 + z / 400); h = max(9, r.gauss(30, 13)) * (1 + z / 500)
            if not (150 < x + w / 2 < 200 and 60 < z < 130): L.append(B(x, x + w, z, z + r.uniform(14, 26), h, r.choice(CLS), r.randrange(9999), roof=r.randrange(3)))
            x += w + r.uniform(4, 26) * (1 + z / 300)
    for z, n in ((-86, 0), (-140, 0), (-210, 0), (-320, 0)):     # the far side, seen when the camera looks back over the roof
        x = z * 2.0
        while x < -z * 2.0 + 60: w = r.uniform(14, 28) * (1 - z / 400); h = max(16, r.gauss(33, 9)) * (1 - z / 600); L.append(B(x, x + w, z - 18, z, h, r.choice(CLS), r.randrange(9999), roof=r.randrange(3))); x += w + r.uniform(5, 26) * (1 - z / 300)
    return L


CITY = _city(); TOWER = (150, 172, 84, 106, 44.0)
HERO_B = B(-11, 11, 0, 14, ROOF, '#A39A8A', 77)


def _art(b, side, t, L, lit, broken=0.0):
    f = b.f[side]; seed = f['seed']
    def a(c, w, h, y0, k, hz):
        gl, li, cu = skia.Path(), skia.Path(), skia.Path()
        for (x, y, ww, wh, j, q) in f['win']:
            if y + wh < y0: continue
            r = skia.Rect(x, y - y0, x + ww, y - y0 + wh); on = lit(b, j, q); (li if on else gl).addRect(r)
            if q > .72 and not on: cu.addRect(skia.Rect(x, y - y0 + wh * .35, x + ww * .45, y - y0 + wh))
        c.drawPath(gl, fill(hz(shade('#33424C', k)))); c.drawPath(cu, fill(hz(shade('#8D8674', k * .8)))); c.drawPath(li, fill('#FFD694')); pw = stroke(.09, hz('#22282B')); c.drawPath(gl, pw); c.drawPath(li, pw)
        for j in range(1, f['rows'] + 1):
            yy = j * f['fl'] - y0
            if yy > 0: c.drawLine(0, yy, w, yy, stroke(.12, hz(shade(b.cl, .72 * k))))
        c.drawRect(skia.Rect(0, 0, w, 1.1), fill('#2C3027', 120))    # wet line above the water
        if b.seed == 501 and side in ('right', 'back') and t > 238.2:
            k_ = K(t, 238.3, .5); c.save(); c.translate(0, -y0); side == 'back' and (c.translate(w, 0), c.scale(-1, 1)); p = _poly([(w + .1, 28.5), (w - 5.2 * k_, 28.5), (w - 4.1 * k_, 26.6), (w - 6.4 * k_, 25.2), (w - 4.9 * k_, 23.4), (w - 6.0 * k_, 21), (w + .1, 20)]); c.drawPath(p, fill(hz('#24211F'))); c.save(); c.clipPath(p); [c.drawRect(skia.Rect(w - 7, yy, w, yy + .35), fill(hz('#6E655A'))) for yy in (21, 24, 27)]; [c.drawLine(w - 5 + i * 1.3, 27, w - 5.3 + i * 1.3, 25.6, stroke(.06, hz('#A06A4A'))) for i in range(4)]; c.restore(); c.drawPath(p, stroke(.14, hz(LINE))); c.restore()
        if f['shop'] and y0 < 3.2:
            n = max(1, int(w / 7)); sw = w / n
            for i in range(n):
                nm, sc = SHOPS[(seed + i) % 6]; x = i * sw + .5; ww = sw - 1; off = lit(b, -1, i / n) is False; c.drawRect(skia.Rect(x, -y0, x + ww, 2.5 - y0), fill(hz('#26323A' if off else '#FFDFA0'))); c.drawRect(skia.Rect(x, -y0, x + ww, 2.5 - y0), stroke(.1, hz(LINE)))
                c.drawRect(skia.Rect(x - .2, 2.5 - y0, x + ww + .2, 3.4 - y0), fill(hz(sc if not off else shade(sc, .6)))); c.drawRect(skia.Rect(x - .2, 2.5 - y0, x + ww + .2, 3.4 - y0), stroke(.1, hz(LINE)))
                c.save(); c.translate(x + ww / 2, 2.73 - y0); c.scale(.01, -.01); S.text(c, nm, 0, 0, 52, '#F4EFE0' if not off else '#8A8678'); c.restore()
    return a


def nolight(b, j, q): return False
def daylight(b, j, q): return (q * 7.77 + j * .37) % 1 < .16 or j == -1


def building(c, cam, b, t, L, m, lit=nolight, haze=True, collapse=0.0):
    if b.h <= L: return
    d = cam.dist((b.x0 + b.x1) / 2, L, (b.z0 + b.z1) / 2); hz = (m[2], lambda q: 1 - math.exp(-max(0, q - 14) / 230)) if haze else None
    y0 = max(0, L)      # reflection
    if cam.p[1] > L and cam.p[2] < b.z0: quad(c, cam, [(b.x0, L, b.z0), (b.x1, L, b.z0), (b.x1 + 1, L, b.z0 - min(9, (b.h - L) * .5)), (b.x0 + 1, L, b.z0 - min(9, (b.h - L) * .5))], fill(shade(m[3], .45), 40))
    box(c, cam, b.x0, b.x1, 0, b.h, b.z0, b.z1, b.cl, .08, {k: _art(b, k, t, L, lit) for k in ('front', 'back', 'left', 'right')}, L=y0, haze=hz)
    if b.roof and b.h > L:
        q = lambda *a, cl: box(c, cam, *a, cl, .06, haze=hz, L=L); w, z = b.x1 - b.x0, b.z1 - b.z0
        if b.roof == 1: q(b.x0 + w * .15, b.x0 + w * .4, b.h, b.h + 2.4, b.z0 + z * .4, b.z0 + z * .8, cl=shade(b.cl, .85))
        else: q(b.x0 + w * .55, b.x0 + w * .7, b.h, b.h + 1.4, b.z0 + z * .3, b.z0 + z * .5, cl='#8A8F92')
    if cam.p[1] > L and d < 260:
        if cam.p[2] < b.z0: foam_line(c, cam, (b.x0, b.z0 - .05), (b.x1, b.z0 - .05), L, t, .6, seed=b.seed)
        elif cam.p[2] > b.z1: foam_line(c, cam, (b.x0, b.z1 + .05), (b.x1, b.z1 + .05), L, t, .6, seed=b.seed)
        if cam.p[0] < b.x0: foam_line(c, cam, (b.x0 - .05, b.z0), (b.x0 - .05, b.z1), L, t, 1.0, seed=b.seed)
        elif cam.p[0] > b.x1: foam_line(c, cam, (b.x1 + .05, b.z0), (b.x1 + .05, b.z1), L, t, .5, seed=b.seed)


def tower(c, cam, t, L, m, lamps=1.0):
    x0, x1, z0, z1, h = TOWER; d = cam.dist(161, h, 95); hz = (m[2], lambda q: .7 * (1 - math.exp(-q / 260))); b = B.__new__(B); b.__dict__.update(x0=x0, x1=x1, z0=z0, z1=z1, h=h, cl='#A9A596', seed=900, roof=0, f=TF)
    box(c, cam, x0, x1, 0, h, z0, z1, '#A9A596', .1, {k: _art(b, k, t, L, nolight) for k in ('front', 'back', 'left', 'right')}, L=L, haze=hz); box(c, cam, x0, x1, h - 1.4, h - .2, z0 - .3, z1, '#D8611E', .1, haze=hz)
    if lamps:
        for i in range(5):
            x, y, dd = cam.P(lerp(x0 + 1, x1 - 1, i / 4), h + .4, z0)
            if dd > 1: s = cam.f / dd; k = .55 + .45 * S1(t, 4, i); c.drawCircle(x, y, max(2.5, .4 * s), fill('#FFB24A')); glow(c, x, y, max(20, 1.7 * s), '#FF9A2E', 190 * k * lamps)


TF = {'front': _facade(900, 22, 44), 'back': _facade(903, 22, 44), 'left': _facade(901, 22, 44), 'right': _facade(902, 22, 44)}


# ------------------------------------------------------------------ his rooftop
AX = (-3.4, -1.2); PX = (.6, 4.0); TX, TZ, TR = 6.1, 6.2, 1.7; HX = (-9.6, -6.2); BZ = 5.2     # AC, platform, tank, stair hut, bridge line
LADX, LADZ = 4.35, 4.7


def roof_things(cam, t, L, hut_open=0.0, sway=0.0, pipe=True, door_shake=0.0):
    """(z, draw) list so people can be sorted between the objects."""
    dp = lambda c: L if L > ROOF else None; out = []; sub = L > ROOF
    hut_open = hut_open or float(t > 121.6)
    def hut(c):
        def door(c, w, h, y0, k, hz):
            o = .0; c.save(); c.translate(w * .55, -(y0 - ROOF)); r = skia.Rect(0, 0, 1.0, 2.1); c.drawRect(r, fill('#1A1E20')); 
            if hut_open < .5: c.drawRect(r, fill('#6B7276')); c.drawRect(skia.Rect(.75, .95, .9, 1.1), fill('#C9CED2'))
            c.drawRect(r, stroke(.07)); c.restore()
        box(c, cam, *HX, ROOF, HUT, 4.0, 8.0, '#9B9384', art=dict(front=door), L=dp(c))
        x, y, d = cam.P(-8.7, HUT, 5)
        if L < HUT and d > .5: s = cam.f / d; c.save(); c.translate(x, y); c.scale(s, s); c.drawLine(0, 0, 0, -.8, stroke(.09)); [c.drawLine(0, -.8, .45 * math.cos(t * 13 + a), -.8 + .14 * math.sin(t * 13 + a), stroke(.09)) for a in (0, 2.1, 4.2)]; c.restore()
    def ac(c):
        def grill(c, w, h, y0, k, hz):
            o = y0 - ROOF; c.save(); c.translate(0, -o)
            for i in range(2): cx = w * (.28 + .44 * i); c.drawCircle(cx, .78, .42, fill('#2E3538')); [c.drawLine(cx, .78, cx + .38 * math.cos(t * 5 + a), .78 + .38 * math.sin(t * 5 + a), stroke(.07, '#6E777B')) for a in (0, 1.57, 3.14, 4.71)]; c.drawCircle(cx, .78, .42, stroke(.06))
            c.drawLine(0, .2, w, .2, stroke(.04)); c.restore()
        box(c, cam, *AX, ROOF, AC, 4.4, 6.0, '#A9B0B2', art=dict(front=grill), L=dp(c))
    def plat(c): box(c, cam, *PX, ROOF, PLAT, 3.9, 6.6, '#8F8B80', L=dp(c))
    def tank(c):
        X = TX + sway
        for (dx, dz) in ((-1.15, 1.1), (1.15, 1.1), (-1.15, -1.1), (1.15, -1.1)): rod(c, cam, (TX + dx, ROOF, TZ + dz), (X + dx, TANK0 + .05, TZ + dz), .09, '#4E5559', dp(c))
        if L < 25.6: rod(c, cam, (TX - 1.15, 24.4, TZ - 1.1), (TX + 1.15, 26.6, TZ - 1.1), .04, '#4E5559', dp(c)); rod(c, cam, (TX + 1.15, 24.4, TZ - 1.1), (TX - 1.15, 26.6, TZ - 1.1), .04, '#4E5559', dp(c))
        for y in np.arange(PLAT + .1, TANK1 + .5, .32):
            if y > L: rod(c, cam, (LADX + sway * K(y, 25, 4), y, LADZ), (LADX + .5 + sway * K(y, 25, 4), y, LADZ), .025, '#9AA3A6')
        cyl(c, cam, X, TZ, TR, TANK0, TANK1, '#8C6F55', (27.5, 28.25, 29.0), L)
        for dx in (0, .5): rod(c, cam, (LADX + dx, PLAT, LADZ), (LADX + dx + sway, TANK1 + .55, LADZ), .035, '#9AA3A6', dp(c))
    def rail(c): 
        X = TX + sway; q = [(X + 1.5 * math.cos(a), TZ + 1.5 * math.sin(a)) for a in np.linspace(.3, math.pi - .3, 7)]
        for a, b in zip(q, q[1:]): rod(c, cam, (a[0], TANK1 + .55, a[1]), (b[0], TANK1 + .55, b[1]), .04, '#B4BCBF')
        for a in q[::2]: rod(c, cam, (a[0], TANK1, a[1]), (a[0], TANK1 + .55, a[1]), .035, '#B4BCBF')
    out += [((-7.9, 6.0), hut), ((-2.3, 5.2), ac), ((2.3, 5.25), plat), ((TX, TZ), tank), ((TX, TZ + 1.6 if cam.p[2] < TZ else TZ - .1), rail)]
    if pipe and L < ROOF + .45: out.append(((-.6, 3.4), lambda c: (rod(c, cam, (AX[1] - .6, ROOF + .22, 3.5), (PX[0] + .4, ROOF + .22, 3.5), .08, '#7E8589'), [rod(c, cam, (x, ROOF, 3.5), (x, ROOF + .22, 3.5), .05, '#7E8589') for x in (-1.5, -.4, .7)]))); out.append(((-1.8, 2.0), lambda c: (rod(c, cam, (AX[1] - .6, ROOF + .22, 3.5), (AX[1] - .6, ROOF + .22, .5), .08, '#7E8589'), rod(c, cam, (AX[1] - .6, ROOF, .5), (AX[1] - .6, ROOF + .22, .5), .08, '#7E8589'))))
    return out


def roof(c, cam, t, L, m, act=(), lit=nolight, bridge=1.0, front=True, things=True, hide=(), **kw):
    """His building with everything on it. act: [(z, draw)] people placed between the objects."""
    low = cam.p[1] < ROOF; own = lambda: building(c, cam, _HB, t, L, m, lit, haze=cam.dist(0, ROOF, 0) > 40) if L < ROOF else None
    if not low: own()
    base = c.getTotalMatrix(); c.save()
    if L > ROOF: c.concat(cam.M((-11, L, 0), (1, 0, 0), (0, 0, 1))); c.clipRect(skia.Rect(-.3, -.3, 22.3, 14.3), doAntiAlias=True); c.setMatrix(base)
    c.concat(cam.M((-11, ROOF, 0), (1, 0, 0), (0, 0, 1)))
    if cam.p[1] > ROOF:
        c.drawRect(skia.Rect(0, 0, 22, 14), fill('#8A877D')); r = random.Random(5)
        for i in range(1, 8): c.drawLine(i * 2.75, 0, i * 2.75, 14, stroke(.05, '#6E6C64'))
        for i in range(1, 5): c.drawLine(0, i * 2.8, 22, i * 2.8, stroke(.05, '#6E6C64'))
        for _ in range(16): x, z, q = r.uniform(1, 21), r.uniform(.8, 13), r.uniform(.4, 1.5); c.drawOval(skia.Rect(x - q, z - q * .5, x + q, z + q * .5), fill('#6D7675' if t > 100 else '#7C7A72', 120))
    c.restore()
    if L > ROOF and cam.p[1] > L: cam.on(c, (-11, L, 0), (1, 0, 0), (0, 0, 1)); c.drawRect(skia.Rect(-.3, -.3, 22.3, 14.3), fill(m[3], int(255 * min(.9, .5 + (L - ROOF) * 1.1)))); c.restore(); roofwaves(c, cam, t, L, m)
    P = []
    def wall(*a): P.append((('w', 1 if (0 < cam.p[2] if a[5] < 1 else cam.p[2] < 14) else -1), lambda c: box(c, cam, *a, '#A29A8B', .05, L=L if L > ROOF else None)))
    if L < WALL:
        wall(-11, 11, ROOF, WALL, 13.7, 14)
        if front: wall(-11, 11, ROOF, WALL, 0, .3)
        P.append((('w', 1 if cam.p[0] > -11 else -1), lambda c: box(c, cam, -11, -10.7, ROOF, WALL, .3, 13.7, '#A29A8B', .05, L=L if L > ROOF else None))); P.append((('w', 1 if cam.p[0] < 11 else -1), lambda c: [box(c, cam, 10.7, 11, ROOF, WALL, a, b, '#A29A8B', .05, L=L if L > ROOF else None) for a, b in ((BZ + .6, 13.7), (.3, BZ - .6))]))
    if things: P += roof_things(cam, t, L, **kw)
    if bridge is not None: P.append(((17, BZ), lambda c: bridge_draw(c, cam, t, L, bridge)))
    fx, fz = math.sin(cam.yaw), math.cos(cam.yaw); D = lambda q: q[0][1] * 1e4 if isinstance(q[0], tuple) and q[0][0] == 'w' else q[0][0] * fx + q[0][1] * fz if isinstance(q[0], tuple) else q[0] * fz
    for z, f in sorted(P + list(act), key=lambda q: -D(q)): f(c)
    if low: own()


_HB = B(-11, 11, 0, 14, ROOF, '#A39A8A', 77, roof=0)
_RW = np.random.default_rng(5).random((420, 4))


def roofwaves(c, cam, t, L, m):
    X = (_RW[:, 0] * 22 + (1.0 + _RW[:, 2]) * t) % 22 - 11; Z = _RW[:, 1] * 14; h = .18 + .45 * _RW[:, 3]; pts, dk = [], []
    ax, ay, ad = cam.many(np.stack([X - h, np.full(420, L), Z], 1)); bx, by, bd = cam.many(np.stack([X + h, np.full(420, L), Z], 1))
    for i in range(420):
        if ad[i] > .5 and bd[i] > .5: (pts if i % 2 else dk).extend([skia.Point(float(ax[i]), float(ay[i])), skia.Point(float(bx[i]), float(by[i]))])
    w = max(1.4, min(6, .045 * cam.f / cam.dist(0, L, 6))); c.drawPoints(skia.Canvas.kLines_PointMode, pts, stroke(w, mix(m[4], '#FFFFFF', .5), 150)); c.drawPoints(skia.Canvas.kLines_PointMode, dk, stroke(w, shade(m[3], .5), 130))


def bridge_y(x, sag=0.0, tilt=0.0, t=0.0, shake=0.0): u = (x - 11) / 12; return ROOF + (NEXT - ROOF) * u - sag * 4 * u * (1 - u) - tilt * u + shake * .12 * math.sin(t * 19 + u * 7) * math.sin(math.pi * u)


def bridge_draw(c, cam, t, L, k=1.0, x1=23.0):
    """k = 1 intact. dict(tilt, shake, sag, broken, cut) for the collapse. k = 0: only the broken stub at the right edge of his roof."""
    q = dict(tilt=0.0, shake=0.0, sag=.12, stub=False, gone=False, support=True); q.update(k if isinstance(k, dict) else dict(stub=k == 0))
    if q['stub']: x1 = 13.4; q['tilt'] = 9.0; q['shake'] = 0
    if L > ROOF + .1 and q['stub']: return
    y = lambda x: bridge_y(x, q['sag'], q['tilt'], t, q['shake']) + (.04 * S1(t, 2.2, x) if q['stub'] else 0)
    x1 = q.get('x1', x1); n = int((x1 - 11) / .75); xs = [11 + i * (x1 - 11) / n for i in range(n + 1)]
    for z in (BZ + .55, BZ - .55):
        for a, b in zip(xs, xs[1:]):
            if z > BZ: 
                pa = [(a, y(a), BZ - .55), (b, y(b), BZ - .55), (b, y(b), BZ + .55), (a, y(a), BZ + .55)]; quad(c, cam, pa, fill('#4A5256'), stroke(lw(cam, cam.dist(a, y(a), BZ), .03), LINE)); mid = [(a + b) / 2, y((a + b) / 2)]
                for g in (.25, .5, .75): xx = lerp(a, b, g); rod(c, cam, (xx, y(xx) + .01, BZ - .5), (xx, y(xx) + .01, BZ + .5), .012, '#7F898D')
        if z < BZ and not q['stub']:
            x, yy, d = cam.P(12.4, y(12.4) + .62 + .03 * S1(t, 6), BZ + .5)
            if d > .5: s = cam.f / d; c.save(); c.translate(x, yy); c.rotate(6 * S1(t, 5)); c.scale(s, s); r = skia.Rect(-.42, -.22, .42, .22); c.drawRect(r, fill('#F2C230')); c.drawRect(r, stroke(.04)); c.save(); c.scale(.004, .004); S.text(c, 'CAUTION', 0, 12, 36, '#17171A'); c.restore(); c.restore()
        if z < BZ and q.get('mid'): q['mid'](c, cam)
        for a, b in zip(xs, xs[1:]): rod(c, cam, (a, y(a) + 1.0, z), (b, y(b) + 1.0, z), .03, '#8E989C'); rod(c, cam, (a, y(a) + .5, z), (b, y(b) + .5, z), .018, '#8E989C'); rod(c, cam, (a, y(a), z), (b, y(b), z), .06, '#5C666A')
        for a in xs[::2]: rod(c, cam, (a, y(a), z), (a, y(a) + 1.0, z), .03, '#8E989C')
        if x1 == 23 and q['support']:
            for a, b in ((11, 14.5), (23, 19.5))[:2 if q['support'] is True else 1]: rod(c, cam, (a, ROOF - 3, z), (b, y(b), z), .07, '#5C666A', L)
    if q['stub']: [rod(c, cam, (x1, y(x1) + v, BZ + z), (x1 + .5, y(x1) + v - .5 - .1 * S1(t, 3, z), BZ + z), .02, '#8E989C') for v, z in ((1, .55), (.5, -.55), (0, .2))]
    if False:
        x, yy, d = cam.P(12.2, y(12.2) + .62 + .03 * S1(t, 6), BZ - .6)
        if d > .5: s = cam.f / d; c.save(); c.translate(x, yy); c.rotate(6 * S1(t, 5)); c.scale(s, s); r = skia.Rect(-.35, -.22, .35, .22); c.drawRect(r, fill('#F2C230')); c.drawRect(r, stroke(.04)); c.save(); c.scale(.004, .004); S.text(c, 'CAUTION', 0, 10, 36, '#17171A'); c.restore(); c.restore()


# ------------------------------------------------------------------ things in the water
def extrude(c, cam, ctr, prof, hw, yaw, tilt, cl, side=None, glass=()):
    """A side profile (x, y) in metres, clockwise from the nose, pulled across the width: rounder than a box. glass: profile edges that are windows."""
    a, b = math.radians(yaw), math.radians(tilt); Ry = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]); Rz = np.array([[math.cos(b), -math.sin(b), 0], [math.sin(b), math.cos(b), 0], [0, 0, 1]]); R = Ry @ Rz; o = np.array(ctr, float)
    w = lambda x, y, z: o + R @ np.array([x, y, z]); d = cam.dist(*o); ln = stroke(max(1.6, min(9, .045 * cam.f / max(.5, d)))); n = len(prof); F_ = []; turn = 1 if sum(prof[i][0] * prof[(i + 1) % n][1] - prof[(i + 1) % n][0] * prof[i][1] for i in range(n)) > 0 else -1
    for i in range(n):
        (x0, y0), (x1, y1) = prof[i], prof[(i + 1) % n]; nx, ny = turn * (y1 - y0), -turn * (x1 - x0); m = R @ np.array([nx, ny, 0]); q = [w(x0, y0, -hw), w(x1, y1, -hw), w(x1, y1, hw), w(x0, y0, hw)]; mid = sum(q) / 4
        if m @ (cam.p - mid) > 0: F_.append((-np.linalg.norm(mid - cam.p), q, '#2F3F4A' if i in glass else shade(cl, .82 + .36 * max(0, ny) / (math.hypot(nx, ny) + 1e-6))))
    for _, q, h in sorted(F_, key=lambda e: e[0]): quad(c, cam, q, fill(h), ln)
    sd = -1 if (R @ np.array([0, 0, -1.])) @ (cam.p - o) > 0 else 1; cam.on(c, w(0, 0, sd * hw), R @ np.array([1., 0, 0]), R @ np.array([0, 1., 0])); p = _poly(prof); c.drawPath(p, fill(cl)); c.save(); c.clipPath(p, doAntiAlias=True); side and side(c); c.restore(); c.drawPath(p, stroke(max(.045, 1.6 * d / cam.f))); c.restore(); return w


CARP = [(2.15, 0), (2.2, .62), (1.95, .78), (1.05, .92), (.45, 1.5), (-1.15, 1.52), (-1.75, .98), (-2.15, .9), (-2.2, .1), (-2.1, 0)]
def car(c, cam, X, Z, L, t, cl='#8A3A32', yaw=0.0, tilt=0.0, up=1.0, haz=False, seed=0, van=False, floor=False, lamps=('#FFE9B0', '#D8362A')):
    y = (L - .28 if not floor else L) + .07 * S1(t, 2.1, seed) * up; tl = tilt + 2.5 * S1(t, 1.7, seed) * up; p = cam.P(X, L, Z); d = max(.6, p[2])
    if p[2] < 1: return
    if not floor: ring(c, p[0], p[1], 2.9 * cam.f / d, t, .8, 2)
    def side(c):
        c.drawPath(_poly([(.92, .94), (.42, 1.4), (-.32, 1.4), (-.32, .94)]), fill('#2F3F4A')); c.drawPath(_poly([(-.46, .94), (-.46, 1.4), (-1.1, 1.4), (-1.58, .98)]), fill('#2F3F4A')); c.drawRect(skia.Rect(-2.3, .0, 2.3, .3), fill(shade(cl, .72))); c.drawLine(-.39, .3, -.39, .92, stroke(.04, shade(cl, .5))); c.drawLine(.95, .3, .95, .9, stroke(.04, shade(cl, .5))); c.drawRect(skia.Rect(1.95, .5, 2.3, .72), fill(lamps[0])); c.drawRect(skia.Rect(-2.3, .6, -2.0, .84), fill(lamps[1])); c.drawRect(skia.Rect(-.75, .72, -.52, .78), fill(shade(cl, .5)))
        for x in (1.35, -1.35): c.drawCircle(x, 0, .42, fill('#1B1D1F')); c.drawCircle(x, 0, .2, fill('#9AA3A6'))
    w = extrude(c, cam, (X, y, Z), CARP, .86, yaw, tl, cl, side, glass=(3, 5))
    for sx in (-.62, .62):
        for xx, h, nd in ((2.2, lamps[0], 1), (-2.2, lamps[1], -1)):
            q = w(xx, .6, sx); n = w(xx + nd, .6, sx) - q
            if n @ (cam.p - q) > 0: P = cam.P(*q); s = cam.f / P[2]; c.drawCircle(P[0], P[1], .13 * s, fill(h)); c.drawCircle(P[0], P[1], .13 * s, stroke(max(1.2, .03 * s)))
    if haz and S1(t, 9) > 0:
        for xx in (-2.2, 2.2): P = cam.P(*w(xx, .65, -.7)); glow(c, P[0], P[1], .55 * cam.f / P[2], '#FFA030', 230)


def plank(c, cam, X, Z, L, t, s=1.0, seed=0, cl='#7A5B3C'): obox(c, cam, (X, L + .05 + .05 * S1(t, 2.3, seed), Z), (2.2 * s, .1, .35 * s), 20 * S1(t, .4, seed) + seed * 40, 3 * S1(t, 2, seed), 0, cl, edge=.03)
def barrel(c, cam, X, Z, L, t, cl='#3F6E8C', seed=0): obox(c, cam, (X, L + .15 + .06 * S1(t, 2.2, seed), Z), (.95, .5, .6), 30 + 20 * S1(t, .7, seed), 5 * S1(t, 1.9, seed), 20, cl, edge=.03)


def debris(c, cam, t, L, x0=-30, x1=40, z=(3, 26), n=10, sp=2.0, seed=0):
    r = random.Random(seed); it = []
    for i in range(n): it.append((r.uniform(*z), r.random(), r.random(), i))
    for zz, a, k, i in sorted(it, reverse=True):
        X = x0 + (a * (x1 - x0) + sp * (.8 + .5 * k) * t) % (x1 - x0)
        if zz < 14.6 and -12 < X < 12 and zz > -.6 and L < 40: continue
        if cam.P(X, L, zz)[2] < 1.5: continue
        (plank(c, cam, X, zz, L, t, .7 + .6 * k, i) if i % 3 else barrel(c, cam, X, zz, L, t, ['#3F6E8C', '#8C3F34', '#4E7A4A'][i % 9 // 3], i))


def lamp_post(c, cam, X, Z, L, t, on=0, lean=0.0):
    top = (X + 6 * math.sin(lean), 6 * math.cos(lean), Z); rod(c, cam, (X, 0, Z), top, .09, '#3A4145', L); rod(c, cam, top, (top[0] + 1.3, top[1] + .15, Z), .07, '#3A4145'); x, y, d = cam.P(top[0] + 1.3, top[1] + .05, Z); s = cam.f / max(.5, d); c.drawOval(skia.Rect(x - .4 * s, y - .12 * s, x + .4 * s, y + .14 * s), fill('#FFE0A0' if on else '#59636A')); c.drawOval(skia.Rect(x - .4 * s, y - .12 * s, x + .4 * s, y + .14 * s), stroke(max(1.4, .05 * s)))
    if on: glow(c, x, y, 3 * s, '#FFD08A', 130 * on)
    p = cam.P(X, L, Z); ring(c, p[0], p[1], .5 * cam.f / max(.5, p[2]), t, .9, 2)


def traffic(c, cam, X, Z, L, t, fall=0.0, red=1.0, cl=None):
    """Traffic light; fall 0..1 leans over to the right and into the water."""
    a = math.radians(84 * fall); top = (X + 5.2 * math.sin(a), 5.2 * math.cos(a) + .001, Z); rod(c, cam, (X, 0, Z), top, .1, cl or '#33393D', L if L > 0 else None); x, y, d = cam.P(*top); s = cam.f / max(.5, d)
    c.save(); c.translate(x, y); c.rotate(math.degrees(a)); c.scale(s, s); c.drawRect(skia.Rect(-.32, -.2, .32, 1.6), fill(cl or '#23282B')); c.drawRect(skia.Rect(-.32, -.2, .32, 1.6), stroke(.07))
    for i, h in enumerate(('#FF3A2A', '#FFB020', '#38C060')): c.drawCircle(0, .12 + i * .52, .2, fill(h if i == 0 and red > .5 else shade(h, .25)))
    c.restore()
    if red > .5: yy = y + .12 * s; glow(c, x + math.sin(-a) * .1 * s, yy, 2.6 * s, '#FF3A2A', 200)


def boat(c, cam, X, Z, L, t, d=-1, lamp=1.0, wave=1.0, front=False, s_=1.0):
    """Orange rescue boat with two people: one steers, one points."""
    x, y, dd = cam.P(X, L + .12 * wave * S1(t, 2.6), Z)
    if dd < .5: return
    s = cam.f / dd * s_; c.save(); c.translate(x, y); c.rotate((-4 * d * .6 + 4 * S1(t, 2.6, 1)) * wave); c.scale(s, s)
    for i, (px, pose_) in enumerate(((1.3, dict(view='q', dir=d, hands=((60 * d, 150), (90 * d, 140)))), (-1.2 if not front else 0, dict(view='q', dir=d, hands=((230 * d, -40 + 20 * S1(t, 4)), None))))): C.draw(c, px * -d * -1 if False else (px if d < 0 else -px), -.1, HM, pose(t, **crew(t, expr='focused', feat=dict(vest=1, hood=1, gloves=1), **pose_)))
    h = _poly([(-3.1 * -d, -.95), (-2.6 * -d, -.35, -1.8 * -d, .25), (2.9 * -d, .25), (3.0 * -d, -.75), (0, -.6, -3.1 * -d, -.95)]); c.drawPath(h, fill('#F07A1E')); c.save(); c.clipPath(h); c.drawRect(skia.Rect(-4, -.28, 4, -.12), fill('#F6F1E4')); c.drawRect(skia.Rect(-4, .02, 4, .4), fill('#8E3F12')); c.restore(); c.drawPath(h, stroke(.06))
    c.save(); c.translate(.3, -.33); c.scale(.0044, .0044); S.text(c, 'RESCUE', 0, 0, 74, '#FFFFFF'); c.restore(); c.drawRect(skia.Rect(min(2.8 * -d, 3.3 * -d), -1.0, max(2.8 * -d, 3.3 * -d), .1), fill('#2C3236')); c.drawRect(skia.Rect(min(2.8 * -d, 3.3 * -d), -1.0, max(2.8 * -d, 3.3 * -d), .1), stroke(.05))
    c.drawPath(_poly([(-3.3 * -d, .2), (-2.6 * -d, -.12, -1.9 * -d, .16), (0, .02, 3.4 * -d, .18), (5.2 * -d, .1), (3.4 * -d, .42), (-3.6 * -d, .4)]), fill('#EEF0E6', 235)); c.restore()
    if lamp: q = cam.P(X + 2.6 * d, L + 1.1, Z); glow(c, q[0], q[1], 1.6 * s, '#FFF3D0', 255 * lamp); glow(c, q[0], q[1], .4 * s, '#FFFFFF', 255 * lamp)


def truck(c, cam, X, Z, L, t, yaw=0.0, tilt=0.0, crush=0.0):
    def side(c, w, h, k): c.drawRect(skia.Rect(0, h * .4, w, h * .55), fill('#D9D4C4')); c.save(); c.translate(w * .5, h * .7); c.scale(.012, -.012); S.text(c, 'TRANSPORT', 0, 0, 60, '#F2EEE0'); c.restore()
    p = cam.P(X, L, Z); ring(c, p[0], p[1], 5.0 * cam.f / max(1, p[2]), t, .8, 3)
    a = math.radians(yaw); f = lambda dx, dy: (X + dx * math.cos(a), L + dy + .1 * S1(t, 1.8), Z - dx * math.sin(a))
    obox(c, cam, f(-1.6, 1.0), (7.4, 2.6, 2.5), yaw, tilt, 0, '#4E6B80', dict(side=side, side2=side)); obox(c, cam, f(3.3 - .7 * crush, .75), (2.0 - 1.0 * crush, 2.0, 2.4), yaw, tilt - 14 * crush, 0, '#B4472E', dict(nose=lambda c, w, h, k: c.drawRect(skia.Rect(.2, h * .5, w - .2, h - .15), fill('#2C3B45')), side=lambda c, w, h, k: c.drawRect(skia.Rect(w * .3, h * .5, w - .15, h - .15), fill('#2C3B45'))))


def heli(c, x, y, s, t, d=1, bank=0.0, door=False, man_=None, lamp=None, rot_k=1.0, skid=True):
    """Rescue helicopter, side view, s = pixels per metre, (x, y) = middle of the skids. d: nose direction. man_(c) draws in metres inside the door."""
    c.save(); c.translate(x, y); c.rotate(bank); c.scale(s * d, s); O_, Wh = '#E8621A', '#F1ECDF'
    c.drawPath(_poly([(-1.9, -1.75), (-7.2, -2.55), (-7.9, -3.7), (-7.2, -3.7), (-6.4, -2.75), (-1.6, -2.75)]), fill(O_)); c.drawPath(_poly([(-1.9, -1.75), (-7.2, -2.55), (-7.9, -3.7), (-7.2, -3.7), (-6.4, -2.75), (-1.6, -2.75)]), stroke(.09))
    a = t * 38; c.drawCircle(-7.4, -3.0, .8, fill('#30363A', 70)); [c.drawLine(-7.4, -3.0, -7.4 + .8 * math.cos(a + q), -3.0 + .8 * math.sin(a + q), stroke(.08, '#30363A', 170)) for q in (0, 2.1, 4.2)]
    b = _poly([(-2.3, -1.0), (-2.6, -2.9, -1.2, -3.05), (1.0, -3.05), (2.9, -2.9, 3.4, -1.35), (3.3, -.55, 1.8, -.5), (-1.4, -.5), (-2.1, -.55, -2.3, -1.0)]); c.drawPath(b, fill(O_)); c.save(); c.clipPath(b, doAntiAlias=True); c.drawRect(skia.Rect(-3, -1.15, 4, -.85), fill(Wh)); c.drawRect(skia.Rect(-3, -.72, 4, 0), fill('#8E3F12')); c.restore()
    if door:
        r = skia.Rect(-1.25, -2.75, .75, -.72); c.drawRect(r, fill('#1B2024')); c.save(); c.clipRect(r); c.drawRect(skia.Rect(-1.25, -2.75, .75, -2.5), fill('#FFD9A0', 120)); man_ and man_(c); c.restore(); c.drawRect(r, stroke(.09))
    else:
        r = skia.Rect(-1.0, -2.6, .5, -1.0); c.drawRect(r, fill(shade(O_, .92))); c.drawRect(r, stroke(.07)); r = skia.Rect(-.8, -2.45, .3, -1.7); c.drawRect(r, fill('#33434E')); c.drawRect(r, stroke(.06))
    g = _poly([(1.15, -2.85), (2.55, -2.7, 3.15, -1.45), (1.15, -1.45)]); c.drawPath(g, fill('#3C5260')); c.drawPath(_poly([(1.35, -2.7), (1.9, -2.6), (1.5, -1.6), (1.35, -1.6)]), fill('#8FB0C0', 130)); c.drawPath(g, stroke(.08)); c.drawPath(b, stroke(.1))
    c.save(); c.scale(d, 1); c.translate(-1.75 * d, -1.28); c.scale(.0021, .0021); S.text(c, 'RESCUE', 0, 0, 90, '#FFFFFF'); c.restore()
    c.drawRect(skia.Rect(-.5, -3.5, .5, -3.0), fill('#4A5054')); c.drawRect(skia.Rect(-.5, -3.5, .5, -3.0), stroke(.07)); c.drawLine(0, -3.5, 0, -3.75, stroke(.14))
    if skid: c.drawLine(-2.1, 0, 2.3, 0, stroke(.2)); c.drawLine(-2.1, 0, 2.3, 0, stroke(.09, '#8E989C')); [(c.drawLine(q, -.5, q * 1.12, 0, stroke(.14))) for q in (-1.2, 1.3)]; c.drawPath(_poly([(2.3, 0), (2.65, -.02, 2.75, -.25)], False), stroke(.16))
    L = 6.2; c.drawOval(skia.Rect(-L, -3.98, L, -3.62), fill('#22282B', int(46 * rot_k)))
    for q in range(2): w = L * math.cos(a * 1.0 + q * math.pi / 2); c.drawLine(-w, -3.8, w, -3.8, stroke(.11, '#22282B', 170))
    c.restore()
    if int(t * 2.4) % 2: q = math.radians(bank); glow(c, x - 7.6 * s * d, y - 3.8 * s, 1.3 * s, '#FF3A2A', 230)
    if lamp is not None: q = (x + 2.6 * s * d, y - .5 * s); beam(c, *q, lamp[0], lamp[1], lamp[2], lamp[3])


def heli_front(c, x, y, s, t, bank=0.0, lamp=1.0):
    c.save(); c.translate(x, y); c.rotate(bank); c.scale(s, s); O_ = '#E8621A'; b = _poly([(-1.25, -1.2), (-1.35, -3.0, 0, -3.05), (1.35, -3.0, 1.25, -1.2), (1.0, -.5, 0, -.5), (-1.0, -.5, -1.25, -1.2)]); c.drawPath(b, fill(O_)); g = _poly([(-1.05, -1.6), (-1.1, -2.8, 0, -2.85), (1.1, -2.8, 1.05, -1.6), (0, -1.35, -1.05, -1.6)]); c.drawPath(g, fill('#3C5260')); c.drawPath(g, stroke(.08)); c.drawLine(0, -2.85, 0, -1.45, stroke(.08)); c.drawPath(b, stroke(.1))
    for sx in (-1, 1): c.drawLine(sx * .7, -.55, sx * 1.25, 0, stroke(.12)); c.drawLine(sx * 1.05, 0, sx * 1.45, 0, stroke(.2))
    c.drawRect(skia.Rect(-.3, -3.6, .3, -3.05), fill('#4A5054')); a = t * 38; c.drawOval(skia.Rect(-6.2, -3.95, 6.2, -3.6), fill('#22282B', 46)); [c.drawLine(-6.2 * math.cos(a + q * 1.57), -3.78, 6.2 * math.cos(a + q * 1.57), -3.78, stroke(.11, '#22282B', 170)) for q in (0, 1)]; c.restore()
    if lamp: q = (x, y - .8 * s); glow(c, *q, max(60, 3.4 * s), '#FFF0C8', 255 * lamp); glow(c, *q, max(18, .8 * s), '#FFFFFF', 255 * lamp)


def splash(c, x, y, k, s=1.0, n=14, seed=1, cl='#EEF0E6'):
    """Drops thrown up at an impact; k 0..1 is the life of the splash."""
    if not 0 < k < 1: return
    r = random.Random(seed)
    for i in range(n): a = r.uniform(-2.7, -.45); v = r.uniform(120, 330) * s; px = x + math.cos(a) * v * k; py = y + math.sin(a) * v * k + 340 * s * k * k; q = r.uniform(4, 12) * s * (1 - k * .7); c.drawCircle(px, py, q, fill(cl, int(235 * (1 - k)))); c.drawCircle(px, py, q, stroke(max(1, q * .22), '#5A5D50', int(160 * (1 - k))))
    c.drawOval(skia.Rect(x - 190 * s * k, y - 34 * s * k, x + 190 * s * k, y + 34 * s * k), stroke(7 * s * (1 - k) + 1, cl, int(230 * (1 - k))))


def puff(c, x, y, k, s=1.0, n=9, seed=1, cl='#B9B3A6', a=1.0):
    if not 0 < k < 1: return
    r = random.Random(seed)
    for i in range(n): q = r.uniform(0, 6.28); v = r.uniform(30, 190) * s * k ** .6; rr = r.uniform(40, 95) * s * (.35 + k); X, Y = x + math.cos(q) * v, y + math.sin(q) * v * .7 - 40 * s * k; c.drawCircle(X, Y, rr, rgrad(X, Y, rr, [(cl, int(210 * a * (1 - k))), (cl, int(110 * a * (1 - k))), (cl, 0)], [0, .6, 1]))


# ------------------------------------------------------------------ one outdoor shot
def OUT(c, t, u, k, m='storm', L=None, act=(), mid=None, far=None, after=None, rn=.6, wind=.5, spr=.0, amb=.62, lamps=(), shake=0.0, roll=0.0, vig=.55, lit=nolight, sun=None, sky_speed=1.0, chop=1.0, gold=0.0, bridge='auto', show_roof=True, city=True, tw=False, skip=None, deb=0, e=True, rk=None, front=True, back=None, sea_speed=1.6, ambc=None, waves=None):
    bridge = (1.0 if t < 186 else 0) if bridge == 'auto' else bridge; m = mood(m); L = level(t) if L is None else L; cam = track(u, k, t, shake, roll, e); cam.begin(c); sky(c, cam, t, m, sky_speed, sun)
    if back: back(c, cam)
    if cam.p[1] > L + .05: sea(c, cam, t, L, m, chop, sea_speed, gold)
    bs = [b for b in CITY if not (skip and skip(b))] if city else []; vis = []
    for b in bs:
        X, Z = (b.x0 + b.x1) / 2, (b.z0 + b.z1) / 2; q = cam.P(X, L, Z); r = (b.x1 - b.x0 + b.z1 - b.z0) * .6
        if q[2] > -r and (q[2] < r * 1.5 or -300 - r * cam.f / q[2] < q[0] < W + 300 + r * cam.f / q[2]): vis.append((cam.dist(X, cam.p[1], Z), b))
    if tw: vis.append((cam.dist(161, cam.p[1], 95), None))
    if waves: vis.append((230.0, 'w'))
    for d, b in sorted(vis, key=lambda q: -q[0]):
        if b is None: tower(c, cam, t, L, m)
        elif b == 'w': waves(c, cam)
        elif d > 40 or not far: building(c, cam, b, t, L, m, lit)
    if far: far(c, cam); [building(c, cam, b, t, L, m, lit) for d, b in sorted(((d, b) for d, b in vis if b and b != 'w'), key=lambda q: -q[0]) if d <= 40]
    if deb: debris(c, cam, t, L, cam.p[0] - 34, cam.p[0] + 40, (cam.p[2] + 4, cam.p[2] + 34), deb)
    if mid: mid(c, cam)
    if show_roof: roof(c, cam, t, L, m, [(z, (lambda f: lambda c: f(c, cam))(f)) for z, f in act], lit, bridge, front, **(rk or {}))
    else: [f(c, cam) for z, f in sorted(act, key=lambda q: -(q[0] if not isinstance(q[0], tuple) else q[0][1]))]
    c.restore(); light(c, ambc or mix('#FFFFFF', m[5], amb), [q(cam) if callable(q) else q for q in lamps], (-50, -50, W + 50, H + 50)); cam.begin(c)
    if after: after(c, cam)
    c.restore()
    if spr: spray(c, t, spr)
    rain(c, t, rn, wind); vignette(c, vig); return cam
