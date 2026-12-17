"""TRICKAT STICKMAN PRO 4.12 - work recipes: the character really does the job the narration talks about.

A work pose puts a counter / bench / desk in front of the character and plays a short recipe of steps with the
hands on it, while the things on the table change (liquid fills and changes colour, slices pile up, lines get written ...):

    "chars": [{"id": "host", "pose": "mix_chem", "result_at": "اكتشف"}]

recipes      mix_chem (pour, stir, the reaction)   cook (chop, into the pot, stir, steam)
             fix (wrench on a machine, sparks, it lights up)   write (pen on paper, page after page, show it)
result_at    the word (or "+2.5") where the result happens: the flash / steam / lamp / finished page lands on it
             (default: once the steps are done, about 60% into the shot)
result       "ok" (default) or "fail": it blows up / burns / sparks / the page gets crumpled (soot on the face)

The steps squeeze to fit a short shot; the working step loops until the result. TS_WORK=0 turns it off
(the pose then falls back to the plain idle pose, the old frames)."""
import math
import os
import skia
from .kit import fp, ink, shape, rect, circ, oval, poly, line, lerp, ease, ease_out, K, rgb, INK, HEAD_CY, HEAD_R

LIVE = os.environ.get("TS_WORK", "1") != "0"
ALIASES = dict(swimming="swim", stuck_vent="stuck", vent_stuck="stuck", make_head="fake_head", dummy="fake_head", raft="make_raft", row="paddle", chem="mix_chem", chemistry="mix_chem", experiment="mix_chem", mix="mix_chem", cooking="cook", repair="fix", build="fix", writing="write")
PREP = dict(mix_chem=2.6, cook=3.2, fix=.75, write=.55, dig=1.0, fake_head=2.4, make_raft=2.2, paddle=0.0, stuck=.8, swim=0.0)                # nominal length of the steps before the working loop
EMO = dict(mix_chem="focus", cook="focus", fix="concentrating", write="focus", dig="concentrating", fake_head="focus", make_raft="focus", paddle="focus", stuck="concentrating", swim="concentrating")
LOOP_ONLY = ("paddle", "swim")                                                # no result: the work just goes on
TY = -150.0                                                            # front edge of the table top (local units: feet at 0, head r=100)
DEPTH = dict(write=80)                                                 # how much of the top we see (write needs room for the page)
SHOULDER = (56.0, -291.0)
SFX = dict(dig=("ding", "clash"), fake_head=("magic", "fall_thud"), make_raft=("success", "hiss"), paddle=(None, None), swim=(None, None), stuck=("thud", "thud"), mix_chem=("magic", "explosion"), cook=("ding", "fire_whoosh"), fix=("ding", "explosion"), write=("paper", "paper"))


def norm(pose): return ALIASES.get(pose, pose)
def is_work(pose): return LIVE and norm(pose) in RECIPES


class Job:
    """Timing of one work pose: steps (squeezed to fit), the working loop, then the result."""
    def __init__(self, name, t0, t1, tr=None, fail=False, rtl=False, opts=None, hide=False):
        self.name = norm(name); self.t0 = t0; self.t1 = t1; self.fail = bool(fail); self.rtl = rtl; self.opts = opts or {}; self.hide = bool(hide)
        span = max(.5, t1 - t0); prep = PREP[self.name]
        if self.name in LOOP_ONLY: self.tr = t1 + 1e6; self.k = 1.0; self.prep = 0.0; return
        if tr is None or tr <= t0: tr = t0 + max(min(prep + 1.6, span * .7), span * .55)
        self.tr = min(max(tr, t0 + min(1.0, span * .4)), max(t0 + .6, t1 - .5))
        self.k = min(1.0, max(.45, (self.tr - t0 - .5) / prep))             # <1: the steps play faster to reach the result in time
        self.prep = prep * self.k

    def phase(self, t):
        """-> ('prep', nominal seconds) | ('loop', seconds into the loop, progress 0..1) | ('res', seconds after the result)."""
        tt = t - self.t0
        if self.name in LOOP_ONLY: return 'loop', tt, tt / max(.5, self.t1 - self.t0)
        if t >= self.tr: return 'res', t - self.tr, 1.0
        if tt < self.prep: return 'prep', tt / self.k, 0.0
        L = max(.01, self.tr - self.t0 - self.prep); return 'loop', tt - self.prep, (tt - self.prep) / L

    def sfx(self):
        ok, bad = SFX[self.name]
        if ok is None: return []
        ev = [(bad if self.fail else ("paper" if self.hide else ok), self.tr)]
        if self.name == 'dig': ev += [("scrape", self.t0 + self.prep + .1 + i * 1.6) for i in range(int(max(0, self.tr - self.t0 - self.prep) / 1.6) + 1)]
        if self.name == 'make_raft': ev += [("pump", self.t0 + self.prep + .2)]
        if self.name == 'stuck': ev = [("knock", self.t0 + self.prep + .1 + i * .9) for i in range(int(max(0, self.tr - self.t0 - self.prep) / .9) + 1)]
        if self.name == 'cook': ev += [("chop", self.t0 + i * .64 * self.k) for i in range(3)]
        if self.name == 'mix_chem': ev += [("splash", self.t0 + 1.0 * self.k)]
        if self.name == 'write': ev += [("scribble", self.t0 + self.prep + .05)]
        if self.name == 'fix': ev += [("knock", self.t0 + self.prep + .2)]
        return [(n, t) for n, t in ev if self.t0 <= t < self.t1]


# ------------------------------------------------------------------ arms
def reach(side, hx, hy, bk=1.0, hand='fist', grip=False, up=False):
    """Two-bone arm from the shoulder to the hand target (local units) -> arm spec ('at', elbow, hand, show, shape) for kit._arm.
    side -1 = screen-left arm (arms[0]), +1 = screen-right arm (arms[1]). The elbow bends out and down."""
    sx, sy = side * SHOULDER[0] * bk, SHOULDER[1]; dx, dy = hx - sx, hy - sy; d = math.hypot(dx, dy) or 1.0; L = 72.0
    off = math.sqrt(max(L * L - (d / 2) ** 2, 0.0)); mx, my = (sx + hx) / 2, (sy + hy) / 2
    n1 = (-dy / d, dx / d); n2 = (dy / d, -dx / d)
    score = lambda n: n[0] * side * .6 + n[1] * (-1.0 if up else 1.0)
    n = n1 if score(n1) >= score(n2) else n2; jx, jy = mx + n[0] * off, my + n[1] * off
    ex, ey = (jx - .1625 * (sx + hx)) / .675, (jy - .1625 * (sy + hy)) / .675
    f = 1 / bk if side < 0 else -1 / bk
    return ('at', (ex * f, ey), (hx * f, hy), True, hand, dict(x=hx, y=hy, jx=jx, jy=jy, grip=grip, side=side, hand=hand))


def blend(a, b, k):
    """Blend two reach() specs (or a named arm and a reach spec) -> plain 'lerp' spec."""
    return ('lerp', a, b, max(0.0, min(1.0, k)))


# ------------------------------------------------------------------ small drawing helpers
def _alpha(col, a): r, g, b = rgb(col) if isinstance(col, str) else col[:3]; return fp((r, g, b), int(max(0, min(255, a))))


def puff(c, x, y, u, col='#E8E8EE', n=7, r=46, rise=90, seed=0):
    """A cloud that grows and fades (u 0..1)."""
    if u <= 0 or u >= 1: return
    a = 255 * (1 - u) ** 1.3
    for i in range(n):
        ang = (i / n) * 6.283 + seed; rr = r * (.6 + .9 * ease_out(u)) * (1 + .25 * math.sin(i * 2.3 + seed))
        px = x + math.cos(ang) * r * 1.3 * ease_out(u); py = y - rise * u + math.sin(ang) * r * .7 * ease_out(u)
        c.drawCircle(px, py, rr + 4, _alpha(INK, a * .55)); c.drawCircle(px, py, rr, _alpha(col, a))


def steam(c, x, y, t, k=1.0, w=40, col=(255, 255, 255)):
    """Wavy steam lines rising from (x, y); k = strength 0..1."""
    if k <= .02: return
    for i in range(3):
        ph = (t * .9 + i / 3) % 1.0; p = skia.Path(); x0 = x + (i - 1) * w * .6
        for j in range(9):
            yy = y - 12 - j * 12 - ph * 40; xx = x0 + 9 * math.sin(j * .9 + t * 4 + i)
            (p.moveTo if j == 0 else p.lineTo)(xx, yy)
        c.drawPath(p, ink(5, col, int(200 * k * (1 - ph))))


def bubbles(c, x0, x1, ytop, ybot, t, k, col=(255, 255, 255), seed=0):
    """Bubbles rising inside a liquid between x0..x1 (k = how many / how fast)."""
    n = int(2 + 7 * k)
    for i in range(n):
        ph = ((t * (1.1 + k) + i * .37 + seed) % 1.0); bx = lerp(x0 + 8, x1 - 8, (math.sin(i * 12.9 + seed) * .5 + .5)); by = lerp(ybot - 6, ytop + 4, ph)
        c.drawCircle(bx, by, 3 + 3 * k * ((i % 3) / 2), ink(2.4, col, int(230 * (1 - ph * .5))))


def sparkle(c, x, y, u, col='#FFE26A', r=60):
    if u <= 0 or u >= 1: return
    a = 255 * (1 - u)
    for i in range(8):
        ang = i * .785 + .2; r0 = r * .3 + r * .5 * ease_out(u); r1 = r0 + (26 if i % 2 == 0 else 14) * (1 - u * .5)
        c.drawLine(x + math.cos(ang) * r0, y + math.sin(ang) * r0, x + math.cos(ang) * r1, y + math.sin(ang) * r1, ink(5, col, int(a)))


def sparks(c, x, y, u, seed=0):
    if u <= 0 or u >= 1: return
    for i in range(7):
        ang = -2.6 + i * .55 + math.sin(seed + i) * .3; d = 20 + 70 * ease_out(u)
        x0, y0 = x + math.cos(ang) * d * .6, y + math.sin(ang) * d * .6 + 30 * u * u; x1, y1 = x + math.cos(ang) * d, y + math.sin(ang) * d + 40 * u * u
        c.drawLine(x0, y0, x1, y1, ink(4, '#FFC93A', int(255 * (1 - u))))


def flash(c, x, y, u, col=(255, 250, 220), r=150):
    if u <= 0 or u >= 1: return
    c.drawCircle(x, y, r * (.4 + .8 * ease_out(u)), fp(col, int(170 * (1 - u)), blur=24))


def soot(c, u, look):
    """Black smudges on the face after a blow-up (u 0..1 = how far in)."""
    if u <= 0: return
    hk = look.get('head_k', 1); R = HEAD_R * hk; a = int(150 * min(1, u * 4))
    c.save(); p = skia.Path(); p.addCircle(0, HEAD_CY, R); c.clipPath(p, doAntiAlias=True)
    for (dx, dy, rr) in ((-38, 18, 30), (30, 34, 26), (6, -30, 22), (-12, 50, 20), (52, -6, 18)):
        c.drawCircle(dx * hk, HEAD_CY + dy * hk, rr * hk, fp((40, 38, 44), a, blur=6))
    c.restore()
    for i, (dx, dy) in enumerate(((-30, -130), (20, -140), (55, -118))):   # smoke curling up from the hair
        ph = (u * .8 + i * .3) % 1.0; puff(c, dx * hk, HEAD_CY + dy * hk, .25 + .5 * ph, '#8A8A94', n=4, r=16, rise=60, seed=i)


def table(c, kind, lw, w=300):
    """The work surface in front of the body: top (with depth) + front. kind: lab / kitchen / bench / desk."""
    d = DEPTH.get(kind, 40); top_c, front_c, edge = dict(lab=('#E4E8EC', '#9DAAB8', '#C4CCD4'), kitchen=('#D3A36A', '#EDE5D6', '#B5844E'),
                                                       bench=('#A4703F', '#7A4E2A', '#8A5A30'), desk=('#B98A58', '#8D6237', '#A0723F'))[kind]
    c.drawOval(skia.Rect(-w - 30, -18, w + 30, 18), fp((0, 0, 0), 70, blur=8))
    if kind == 'bench':   # an open workbench: legs and a shelf
        for sx in (-1, 1): rect(c, sx * (w - 34) - 14, TY + 20, sx * (w - 34) + 14, 0, front_c, lw * .8)
        rect(c, -w + 30, -70, w - 30, -54, front_c, lw * .7)
    else:
        rect(c, -w + 14, TY + 20, w - 14, 0, front_c, lw)
        if kind in ('lab', 'kitchen'):
            for i in (-1, 0, 1):
                x0 = i * (w - 14) * 2 / 3; rect(c, x0 - (w - 14) / 3 + 12, TY + 40, x0 + (w - 14) / 3 - 12, -14, front_c, lw * .5)
                line(c, x0 - 18, TY + 64, x0 + 18, TY + 64, lw * .8)
        else: line(c, -w + 40, TY + 64, w - 40, TY + 64, lw * .5)
    poly(c, [(-w, TY), (w, TY), (w - 22, TY - d), (-w + 22, TY - d)], top_c, lw)
    rect(c, -w, TY, w, TY + 20, edge, lw)


def surf_y(kind, f=.5): return TY - DEPTH.get(kind, 40) * f     # y of a point on the top, f = 0 front .. 1 back


# ------------------------------------------------------------------ the recipes
# each one: scene(job, t, bk) -> (arms (L, R), emotion or None, painter(c, lw, look, t))

def _flask(c, x, y, rot, col, level, lw):
    """Erlenmeyer flask held at the neck (x, y), rotated rot degrees; the liquid stays level."""
    p = skia.Path(); p.moveTo(-14, -30); p.lineTo(14, -30); p.lineTo(14, 18); p.lineTo(60, 96); p.lineTo(-60, 96); p.lineTo(-14, 18); p.close()
    m = skia.Matrix(); m.setTranslate(x, y); m.preRotate(rot); wp = skia.Path(p); wp.transform(m)
    c.drawPath(wp, fp((225, 240, 250), 235))
    if level > .01:
        b = wp.computeTightBounds(); top = lerp(b.bottom(), b.top(), level * .8 + (.08 if abs(rot) > 30 else 0))
        c.save(); c.clipPath(wp, doAntiAlias=True); c.drawRect(skia.Rect(b.left() - 5, top, b.right() + 5, b.bottom() + 5), fp(col)); c.restore()
    c.drawPath(wp, ink(lw)); c.save(); c.concat(m); rect(c, -18, -40, 18, -28, '#B07A4A', lw * .7); c.restore()
    mm = m.mapXY(0, -40); return mm.x(), mm.y()


def _beaker(c, x, yb, col, level, lw, w=50, h=118, glow=0.0):
    """Beaker standing on (x, yb); level 0..1."""
    if glow > 0: c.drawCircle(x, yb - h * .45, 120, fp(col, int(120 * glow), blur=30))
    body = skia.Path(); body.addRRect(skia.RRect.MakeRectXY(skia.Rect(x - w, yb - h, x + w, yb), 10, 10)); c.drawPath(body, fp((225, 240, 250), 235))
    if level > .01:
        c.save(); c.clipPath(body, doAntiAlias=True); top = yb - h * .92 * level; c.drawRect(skia.Rect(x - w, top, x + w, yb), fp(col))
        c.drawRect(skia.Rect(x - w, top, x + w, top + 8), fp((255, 255, 255), 90)); c.restore()
    c.drawPath(body, ink(lw)); line(c, x - w - 8, yb - h, x + w + 4, yb - h, lw)
    for i in range(3): line(c, x + w - 20, yb - h * (.3 + .2 * i), x + w - 6, yb - h * (.3 + .2 * i), lw * .45)
    return yb - h * .92 * level


def chem(job, t, bk):
    ph, a, pr = job.phase(t); BX, YB = -20.0, surf_y('lab', .55); FX0, FY0 = 165.0, YB - 96 - 30   # flask rest (neck)
    blue, purple, green = (90, 150, 240), (150, 90, 210), (95, 225, 120)
    st = dict(fx=FX0, fy=FY0, frot=0.0, flevel=.7, blevel=.18, bcol=blue, pour=0.0, rod=None, bub=.1, glow=0.0, lift=0.0)
    L = reach(-1, BX - 64, YB - 70, bk, 'fist', grip=True); R = reach(1, 120, -190, bk, 'open'); emo = EMO['mix_chem']
    if ph == 'prep':
        if a < .55: R = blend(reach(1, 120, -185, bk, 'open'), reach(1, FX0, FY0, bk, 'fist'), ease(a / .55))
        elif a < 2.15:
            u = ease(K(a, .55, .45)); st.update(fx=lerp(FX0, 70, u), fy=lerp(FY0, YB - 190, u), frot=-108 * ease(K(a, .7, .4)))
            pu = K(a, 1.0, 1.1); st['pour'] = 1.0 if .0 < pu < 1 else 0.0
            st['flevel'] = .7 - .55 * pu; st['blevel'] = .18 + .45 * pu; st['bcol'] = tuple(int(lerp(blue[i], purple[i], pu * .6)) for i in range(3))
            if a > 1.95: st['frot'] = -108 * (1 - ease(K(a, 1.95, .2)))
            R = reach(1, st['fx'], st['fy'], bk, 'fist', grip=True)
        else:
            u = ease(K(a, 2.15, .45)); st.update(fx=lerp(70, FX0, u), fy=lerp(YB - 190, FY0, u), flevel=.15, blevel=.63, bcol=tuple(int(lerp(blue[i], purple[i], .6)) for i in range(3)))
            R = reach(1, st['fx'], st['fy'], bk, 'fist', grip=True) if u < .7 else blend(reach(1, st['fx'], st['fy'], bk, 'fist'), reach(1, BX + 30, YB - 160, bk, 'fist'), (u - .7) / .3)
    elif ph == 'loop':
        st.update(flevel=.15, blevel=.63, bcol=tuple(int(lerp(blue[i], purple[i], .6 + .4 * pr)) for i in range(3)), bub=.15 + .85 * pr)
        w = a * 7.0; tip = (BX + 24 * math.sin(w), YB - 24); hx, hy = BX + 30 * math.sin(w) + 14, YB - 165 + 6 * math.cos(w)
        st['rod'] = (hx, hy, tip[0], tip[1]); R = reach(1, hx, hy, bk, 'fist', grip=True)
    else:
        st.update(flevel=.15, blevel=.63 if not job.fail else max(0, .63 - a * 2), bcol=green if not job.fail else (70, 60, 70), bub=0 if job.fail else .6)
        if not job.fail:
            st['glow'] = max(0, 1 - a * .7) * .9 + .25; u = ease(K(a, .25, .6)); st['lift'] = u
            L = blend(reach(-1, BX - 64, YB - 70, bk, 'fist'), reach(-1, -95, -360, bk, 'fist', grip=True, up=True), u)
            R = blend(reach(1, BX + 30, YB - 160, bk, 'fist'), reach(1, 130, -205, bk, 'thumb'), ease(K(a, .1, .4))); emo = 'happy'
        else:
            u = ease_out(K(a, 0, .25)); L = blend(reach(-1, BX - 64, YB - 70, bk, 'fist'), reach(-1, -150, -330, bk, 'open', up=True), u)
            R = blend(reach(1, BX + 30, YB - 160, bk, 'fist'), reach(1, 150, -330, bk, 'open', up=True), u); emo = 'shocked'

    def paint(c, lw, look, t_):
        table(c, 'lab', lw)
        for i, cc in enumerate(((240, 120, 90), (120, 200, 120), (240, 210, 90))):   # a rack of test tubes
            x = -215 + i * 30; rect(c, x - 9, YB - 92, x + 9, YB - 8, (225, 240, 250), lw * .6, r=8)
            rect(c, x - 8, YB - 45, x + 8, YB - 10, cc, 0, r=7); line(c, x - 9, YB - 92, x - 9, YB - 15, lw * .6); line(c, x + 9, YB - 92, x + 9, YB - 15, lw * .6)
        rect(c, -240, YB - 60, -150, YB - 48, '#8A8E9A', lw * .6)
        bx, by = BX, YB
        if st['lift'] > 0: bx, by = lerp(BX, -95 + 8, st['lift']), lerp(YB, -360 + 60, st['lift'])
        top = _beaker(c, bx, by, st['bcol'], st['blevel'], lw, glow=st['glow'])
        if st['bub'] > 0 and st['blevel'] > .05: bubbles(c, bx - 46, bx + 46, top, by - 4, t_, st['bub'])
        if st['rod']:
            hx, hy, tx, ty = st['rod']; line(c, hx - 4, hy + 10, tx, ty, lw * 1.4); line(c, hx - 4, hy + 10, tx, ty, lw * .6, (225, 240, 250))
        mx, my = _flask(c, st['fx'], st['fy'], st['frot'], (90, 150, 240), st['flevel'], lw)
        if st['pour'] > 0:
            p = skia.Path(); p.moveTo(mx, my); p.quadTo(mx - 10, my + 10, BX + 6, top - 2); c.drawPath(p, ink(10, INK)); c.drawPath(p, ink(6, (90, 150, 240)))
        if ph == 'res':
            flash(c, bx, by - 70, a / .5, (200, 255, 210) if not job.fail else (255, 230, 190))
            if job.fail: puff(c, BX, YB - 130, a / 1.6, '#55525E', n=9, r=70, rise=160); puff(c, BX, YB - 110, (a - .1) / 1.3, '#9A96A2', n=7, r=50, rise=120, seed=1)
            else: sparkle(c, bx, by - 140, a / .9, '#9CFFB0', 70); puff(c, bx - 20, by - 105, a / 1.2, '#D8FFE0', n=5, r=24, rise=45)
        if job.fail and ph == 'res': soot(c, a, look)
    return (L, R), emo, paint


def cook(job, t, bk):
    ph, a, pr = job.phase(t); YB = surf_y('kitchen', .55); PX = -165.0; CX0 = 40.0                # pot x, carrot left end
    st = dict(clen=118.0, slices=0, knife=None, ladle=None, fly=0.0, steam=.25, fire=0.0)
    L = reach(-1, CX0 + 8, YB - 34, bk, 'fist', grip=True); R = reach(1, 150, -200, bk, 'fist'); emo = EMO['cook']
    if ph == 'prep':
        if a < 2.0:
            n = int(a / .32); cut = (a % .32) / .32; st['slices'] = n; st['clen'] = 118 - 13 * n
            kx = CX0 + st['clen'] + 4; ky = YB - 40 - 50 * abs(math.sin(math.pi * cut)); st['knife'] = (kx, ky); R = reach(1, kx + 46, ky - 6, bk, 'fist', grip=True)
        elif a < 2.45:
            st['slices'] = 6; st['clen'] = 40; u = ease(K(a, 2.0, .45)); R = blend(reach(1, CX0 + 90, YB - 46, bk, 'fist'), reach(1, 150, YB - 30, bk, 'open'), u)
        else:
            st['slices'] = 6; st['clen'] = 40; u = ease(K(a, 2.45, .5)); hx, hy = lerp(150, PX + 30, u), lerp(YB - 30, YB - 170, u) - 40 * math.sin(math.pi * u)
            R = reach(1, hx, hy, bk, 'open', up=u > .5); st['fly'] = K(a, 2.85, .35); L = blend(L, reach(-1, PX - 70, YB - 60, bk, 'fist'), ease(K(a, 2.5, .5)))
    elif ph == 'loop':
        st.update(slices=-1, clen=40, steam=.35 + .65 * pr); w = a * 5.0; lx, ly = PX + 26 * math.sin(w), YB - 175 + 8 * math.cos(w)
        st['ladle'] = (lx, ly, PX + 30 * math.sin(w), YB - 90); L = reach(-1, lx, ly, bk, 'fist', grip=True); R = reach(1, 120, -190, bk, 'open')
    else:
        st.update(slices=-1, clen=40, steam=1.0 if not job.fail else 0, fire=1.0 if job.fail else 0)
        if not job.fail:
            u = ease(K(a, .2, .6)); lx, ly = lerp(PX, -70, u), lerp(YB - 175, -365, u); st['ladle'] = (lx, ly, lx + 14 * (1 - u), ly + lerp(85, 40, u))
            L = blend(reach(-1, PX, YB - 175, bk, 'fist'), reach(-1, lx, ly, bk, 'fist', grip=True, up=True), u); R = reach(1, 120, -190, bk, 'open'); emo = 'happy'
        else:
            u = ease_out(K(a, 0, .25)); L = reach(-1, lerp(PX, -150, u), lerp(YB - 175, -330, u), bk, 'open', up=u > .5); R = blend(R, reach(1, 150, -330, bk, 'open', up=True), u); emo = 'shocked'

    def paint(c, lw, look, t_):
        table(c, 'kitchen', lw)
        rect(c, PX - 92, YB - 6, PX + 92, YB + 6, '#3A3A44', lw * .7, r=4)                               # the stove plate
        for i in range(4):
            fx_ = PX - 50 + i * 33; fl = skia.Path(); hh = 14 + 6 * math.sin(t_ * 15 + i)
            fl.moveTo(fx_ - 8, YB - 6); fl.quadTo(fx_, YB - 6 - hh * 2, fx_ + 8, YB - 6); c.drawPath(fl, fp((80, 140, 255)))
        pot = skia.Path(); pot.moveTo(PX - 78, YB - 120); pot.lineTo(PX + 78, YB - 120); pot.lineTo(PX + 70, YB - 8); pot.quadTo(PX, YB + 4, PX - 70, YB - 8); pot.close(); shape(c, pot, '#9098A6', lw)
        oval(c, PX - 78, YB - 132, PX + 78, YB - 108, '#C9692E' if ph != 'prep' or st['fly'] > .5 else '#B8C0CC', lw)
        for sx in (-1, 1): rect(c, PX + sx * 78 - (22 if sx < 0 else 0), YB - 108, PX + sx * 78 + (22 if sx > 0 else 0), YB - 96, '#3A3A44', lw * .6, r=5)
        if ph != 'prep': bubbles(c, PX - 60, PX + 60, YB - 128, YB - 112, t_, .3 + .5 * st['steam'], (255, 200, 150))
        if st['fly'] > 0 and st['fly'] < 1:
            for i in range(5): u = st['fly']; ox, oy = lerp(PX + 30, PX - 30 + i * 14, u), lerp(YB - 170, YB - 118, u) - 30 * math.sin(math.pi * u); oval(c, ox - 9, oy - 5, ox + 9, oy + 5, '#F08A2C', lw * .5)
        if ph != 'prep' or st['fly'] >= 1:
            for i in range(4): ox = PX - 40 + i * 26; oval(c, ox - 9, YB - 125, ox + 9, YB - 115, '#F08A2C', lw * .4)
        rect(c, 25, YB - 22, 235, YB - 4, '#E0B47A', lw * .8, r=8)                                          # cutting board
        cl = st['clen']; p = skia.Path(); p.moveTo(CX0, YB - 38); p.lineTo(CX0 + cl, YB - 34); p.lineTo(CX0 + cl, YB - 22); p.lineTo(CX0, YB - 20); p.close(); shape(c, p, '#F08A2C', lw * .8)
        for i in range(3): line(c, CX0 - 4, YB - 30, CX0 - 20 - 6 * i, YB - 46 + 8 * i, lw * .9, (90, 170, 70))
        ns = st['slices'] if st['slices'] >= 0 else 0
        for i in range(ns): ox = 175 + (i % 3) * 18 + (i // 3) * 6; oy = YB - 26 - (i // 3) * 10; oval(c, ox - 10, oy - 7, ox + 10, oy + 7, '#F08A2C', lw * .5)
        if st['knife']:
            kx, ky = st['knife']; poly(c, [(kx - 6, ky - 34), (kx + 6, ky - 34), (kx + 10, ky + 18), (kx - 8, ky + 8)], (225, 230, 238), lw * .8); rect(c, kx - 4, ky - 34, kx + 44, ky - 22, '#5A3A22', lw * .7, r=5)
        elif ph != 'prep' or a >= 2.0: poly(c, [(60, YB - 8), (110, YB - 14), (112, YB - 4), (60, YB - 2)], (225, 230, 238), lw * .6)
        if st['ladle']:
            lx, ly, ex_, ey_ = st['ladle']; line(c, lx, ly - 30, ex_, ey_, lw * 1.6); line(c, lx, ly - 30, ex_, ey_, lw * .7, '#C9B08A'); circ(c, ex_, ey_, 13, '#C9B08A', lw * .7)
        steam(c, PX, YB - 135, t_, st['steam'], 46)
        if ph == 'res':
            if job.fail:
                puff(c, PX, YB - 150, a / 1.8, '#3A3840', n=9, r=60, rise=170); puff(c, PX, YB - 140, (a - .15) / 1.5, '#6A6672', n=7, r=44, rise=130, seed=2)
                for i in range(5):
                    fx_ = PX - 60 + i * 30; hh = (40 + 30 * math.sin(t_ * 18 + i)) * max(0, 1 - a / 2.2); fl = skia.Path(); fl.moveTo(fx_ - 14, YB - 125); fl.quadTo(fx_, YB - 125 - hh * 2.2, fx_ + 14, YB - 125); shape(c, fl, '#FF8A2A', lw * .5)
                soot(c, a, look)
            else:
                flash(c, PX, YB - 150, a / .6, (255, 240, 200)); sparkle(c, -60, -400, (a - .7) / .8, '#FFB0C8', 60)
                for i in range(2):    # the smell: wavy lines toward the face
                    p = skia.Path(); u = min(1, a / .8)
                    for j in range(10): xx = PX + 20 + j * 12 * u; yy = YB - 160 - j * 16 * u + 7 * math.sin(j + t_ * 6 + i * 2); (p.moveTo if j == 0 else p.lineTo)(xx + i * 22, yy)
                    c.drawPath(p, ink(5, (255, 255, 255), int(200 * (1 - K(a, 1.2, 1.0)))))
    return (L, R), emo, paint


def _gear(c, x, y, r, rot, col, lw, n=8):
    p = skia.Path()
    for i in range(n * 2):
        ang = math.radians(rot) + i * math.pi / n; rr = r if i % 2 == 0 else r * .78
        for d in (-.18, .18):
            q = (x + math.cos(ang + d * 2.6 / n * 2) * rr, y + math.sin(ang + d * 2.6 / n * 2) * rr); (p.moveTo if (i == 0 and d < 0) else p.lineTo)(*q)
    p.close(); shape(c, p, col, lw * .7); circ(c, x, y, r * .28, '#5A5E68', lw * .5)


def fix(job, t, bk):
    ph, a, pr = job.phase(t); YB = surf_y('bench', .55); MX = -40.0; BOLT = (MX + 70, YB - 66); WR0 = (170.0, YB - 8)
    st = dict(wr=None, rot=0.0, lamp=0.0, gear=0.0, spark=-1.0, raise_=0.0)
    L = reach(-1, MX - 40, YB - 128, bk, 'fist', grip=True); R = reach(1, 135, -190, bk, 'open'); emo = EMO['fix']
    if ph == 'prep':
        u = ease(K(a, 0, .4)); R = blend(R, reach(1, WR0[0] + 20, WR0[1] - 18, bk, 'fist'), u)
        if a > .4: v = ease(K(a, .4, .35)); hx, hy = lerp(WR0[0] + 20, BOLT[0] + 74, v), lerp(WR0[1] - 18, BOLT[1] + 26, v); st['wr'] = (hx, hy, math.degrees(math.atan2(hy - BOLT[1], hx - BOLT[0])) if v > .5 else 10); R = reach(1, hx, hy, bk, 'fist', grip=True)
    elif ph == 'loop':
        ang = math.radians(20 + 32 * (.5 - .5 * math.cos(a * 7.5))); hx, hy = BOLT[0] + 78 * math.cos(ang), BOLT[1] + 78 * math.sin(ang)
        st.update(wr=(hx, hy, math.degrees(ang)), rot=a * 120, gear=a * (8 + 30 * pr)); R = reach(1, hx, hy, bk, 'fist', grip=True)
        st['spark'] = (a % 1.6) / .5 if (a % 1.6) < .5 and a > .4 else -1
    else:
        st['gear'] = (job.tr - job.t0) * 20 + a * (260 if not job.fail else 0)
        if not job.fail:
            st['lamp'] = min(1, a / .2); u = ease(K(a, .2, .5)); hx, hy = lerp(BOLT[0] + 74, 150, u), lerp(BOLT[1] + 26, -380, u)
            st['wr'] = (hx, hy, lerp(20, -70, u)); R = reach(1, hx, hy, bk, 'fist', grip=True, up=u > .4); emo = 'happy'
        else:
            st['lamp'] = -1; u = ease_out(K(a, 0, .25)); L = blend(L, reach(-1, -150, -330, bk, 'open', up=True), u); R = blend(reach(1, BOLT[0] + 74, BOLT[1] + 26, bk, 'fist'), reach(1, 150, -330, bk, 'open', up=True), u); emo = 'shocked'

    def paint(c, lw, look, t_):
        table(c, 'bench', lw)
        rect(c, -255, YB - 60, -165, YB - 6, '#C8242C', lw * .8, r=6); rect(c, -230, YB - 74, -190, YB - 60, '#8A8E9A', lw * .6, r=6)   # toolbox
        rect(c, MX - 110, YB - 128, MX + 110, YB - 6, '#7A93A8', lw, r=14)                         # the machine
        rect(c, MX - 92, YB - 112, MX + 30, YB - 20, '#3A4652', lw * .7, r=8)
        _gear(c, MX - 55, YB - 76, 28, st['gear'], '#D8B04A', lw); _gear(c, MX - 10, YB - 48, 20, -st['gear'] * 1.36 + 10, '#C8CCD4', lw)
        circ(c, BOLT[0], BOLT[1], 12, '#B8BCC8', lw * .6)
        lx, ly = MX - 80, YB - 160; line(c, lx, YB - 128, lx, ly + 14, lw)                              # the lamp on top
        if st['lamp'] > 0:
            c.drawCircle(lx, ly, 90, fp((255, 230, 120), int(150 * st['lamp']), blur=26))
            for i in range(8): ang = i * .785; c.drawLine(lx + math.cos(ang) * 34, ly + math.sin(ang) * 34, lx + math.cos(ang) * 56, ly + math.sin(ang) * 56, ink(5, '#FFD24A', int(255 * st['lamp'])))
        if st['lamp'] >= 0: circ(c, lx, ly, 20, '#FFE680' if st['lamp'] > 0 else '#E8EEF2', lw * .7)
        else: poly(c, [(lx - 14, ly + 10), (lx - 8, ly - 12), (lx, ly + 2), (lx + 6, ly - 14), (lx + 14, ly + 10)], '#E8EEF2', lw * .6)
        rect(c, MX + 52, YB - 115, MX + 92, YB - 95, '#2A2E34', lw * .5, r=4)
        c.drawCircle(MX + 62, YB - 105, 5, fp((90, 230, 120) if (st['lamp'] > 0 or (ph == 'loop' and int(t_ * 4) % 2)) else (200, 60, 60)))
        if st['wr']:
            hx, hy, ang = st['wr']; c.save(); c.translate(hx, hy); c.rotate(ang + 180)
            rect(c, -6, -10, 74, 10, '#B8BCC8', lw * .8, r=6); circ(c, 82, 0, 18, '#B8BCC8', lw * .8); c.restore()
        else: c.save(); c.translate(*WR0); c.rotate(-8); rect(c, -40, -8, 40, 8, '#B8BCC8', lw * .7, r=6); circ(c, 48, 0, 15, '#B8BCC8', lw * .7); c.restore()
        if st['spark'] >= 0: sparks(c, BOLT[0], BOLT[1], st['spark'], seed=int(t_ / 1.6))
        if ph == 'res':
            if job.fail:
                for i in range(3): sparks(c, MX + 30 * (i - 1), YB - 128, (a - i * .15) / .6, seed=i)
                puff(c, MX - 60, YB - 140, a / 1.8, '#4A4852', n=9, r=64, rise=160); soot(c, a, look)
            else: sparkle(c, lx, ly, a / .9, '#FFE26A', 80)
    return (L, R), emo, paint


def write(job, t, bk):
    ph, a, pr = job.phase(t); D = DEPTH['write']; NL = 5; LT = .85; PEN0 = (175.0, TY - 34)
    pts = lambda fx, fy: (lerp(lerp(-118, 118, fx), lerp(-96, 96, fx), fy), TY - 10 - (D - 20) * fy)   # paper: fx 0..1 left->right, fy 0 front .. 1 back
    st = dict(lines=0.0, pages=0, pen=None, show=0.0, crumple=0.0)
    L = reach(-1, -118, TY - 30, bk, 'open', grip=True); R = reach(1, 140, -200, bk, 'open'); emo = EMO['write']
    if ph == 'prep':
        R = blend(R, reach(1, PEN0[0] + 10, PEN0[1] - 30, bk, 'fist'), ease(K(a, 0, .3)))
        if a > .3: v = ease(K(a, .3, .25)); x0, y0 = pts(.9 if job.rtl else .1, .85); st['pen'] = (lerp(PEN0[0], x0, v), lerp(PEN0[1], y0, v)); R = reach(1, st['pen'][0] + 16, st['pen'][1] - 34, bk, 'fist', grip=True)
    elif ph == 'loop':
        tot = a / LT; st['pages'] = int(tot // NL); st['lines'] = tot % NL; li = int(st['lines']); f = st['lines'] - li
        fx = (1 - f) * .8 + .1 if job.rtl else f * .8 + .1; fy = .85 - li * .16; x, y = pts(fx, fy); y += 3 * math.sin(a * 40)
        st['pen'] = (x, y); R = reach(1, x + 16, y - 34, bk, 'fist', grip=True)
    else:
        st['lines'] = NL; done = (job.tr - job.t0 - job.prep) / LT; st['pages'] = int(done // NL)
        if not job.fail:
            u = ease(K(a, .1, .55)); st['show'] = u
            L = blend(L, reach(-1, -92, -215, bk, 'fist', grip=True), u); R = blend(reach(1, 150, -205, bk, 'fist'), reach(1, 92, -215, bk, 'fist', grip=True), u); emo = 'proud'
        else:
            u = K(a, .1, .5); st['crumple'] = u; bx, by = lerp(0, 60, u), lerp(TY - 40, -320, ease(u))
            if a > .8: v = K(a, .8, .5); bx, by = lerp(60, 320, v), -320 - 160 * math.sin(math.pi * min(v, 1) * .8) + 220 * v * v
            st['ball'] = (bx, by); R = reach(1, min(bx + 10, 170), max(by + 12, -360), bk, 'fist', grip=u < 1 and a < .9, up=True); emo = 'frown'

    def paper(c, lw, lines, flat=True):
        if flat: q = [pts(0, 0), pts(1, 0), pts(1, 1), pts(0, 1)]
        else: q = [(-92, -195), (92, -195), (92, -330), (-92, -330)]
        poly(c, q, '#FBF8EE', lw * .8)
        for i in range(NL):
            k = min(1, max(0, lines - i))
            if k <= 0: break
            if flat: fy = .85 - i * .16; x0, y0 = pts(.1, fy); x1, y1 = pts(.9, fy)
            else: x0, y0, x1, y1 = -70, -308 + i * 22, 70, -308 + i * 22
            if job.rtl: xs, xe = x1, lerp(x1, x0, k)
            else: xs, xe = x0, lerp(x0, x1, k)
            p = skia.Path(); n = max(2, int(14 * k))
            for j in range(n + 1): xx = lerp(xs, xe, j / n); yy = y0 + (y1 - y0) * (j / n) * k + 3 * math.sin(j * 2.1 + i); (p.moveTo if j == 0 else p.lineTo)(xx, yy)
            c.drawPath(p, ink(3.2 if flat else 4, '#2F4A8A'))
        if not flat and not job.fail:
            u = K(st['show'], .6, .4)
            if u > 0: p = skia.Path(); p.moveTo(36, -214); p.lineTo(50, -203); p.lineTo(74, -230); c.drawPath(p, ink(7, (60, 170, 80), int(255 * u)))

    def paint(c, lw, look, t_):
        table(c, 'desk', lw)
        for i in range(min(st['pages'], 4)): poly(c, [(-260 + i * 3, TY - 10 - i * 4), (-150 + i * 3, TY - 10 - i * 4), (-160 + i * 3, TY - 50 - i * 4), (-250 + i * 3, TY - 50 - i * 4)], '#F2EEE0', lw * .5)
        rect(c, 200, TY - 60, 236, TY - 18, '#2A2E3A', lw * .7, r=6)                                    # ink pot
        if st['show'] > 0 and not job.fail:
            if st['show'] < .5: paper(c, lw, st['lines'])
            else: paper(c, lw, st['lines'], flat=False)
        elif st['crumple'] > 0:
            if st['crumple'] < .3: paper(c, lw, st['lines'])
            bx, by = st['ball']; r = lerp(60, 30, st['crumple']); circ(c, bx, by, r, '#FBF8EE', lw * .8)
            for i in range(4): line(c, bx - r * .5 + i * 8, by - r * .4, bx - r * .2 + i * 6, by + r * .3, lw * .4, (150, 140, 120))
            if t_ > job.tr + .1: puff(c, 0, -480, (t_ - job.tr) / 2.0, '#6A6672', n=5, r=26, rise=40)
        else: paper(c, lw, st['lines'])
        pen = st['pen'] if st['pen'] else (PEN0 if ph != 'res' or job.fail else (170, TY - 28))
        if ph == 'res' and not job.fail: pen = (170, TY - 28)
        px, py = pen; held = st['pen'] is not None
        if held: line(c, px, py, px + 26, py - 52, lw * 1.6); line(c, px, py, px + 26, py - 52, lw * .7, '#2F4A8A')
        else: line(c, 205, TY - 60, 240, TY - 110, lw * 1.4); line(c, 205, TY - 60, 240, TY - 110, lw * .6, '#2F4A8A')
    return (L, R), emo, paint


# ------------------------------------------------------------------ PRO 4.13: the prison-break kit
def fake_head(c, x, yb, s, skin='#E8C39E', hair='#2A1E16', paint=1.0, eyes=1.0, brow=1.0, mouth=1.0, hair_k=1.0, lw=6.0, rot=0.0, asleep=True):
    """The plaster dummy head standing on its neck stump at (x, yb): paint 0..1 = plaster -> skin, then the features, then the hair."""
    c.save(); c.translate(x, yb); c.rotate(rot); c.scale(s, s)
    head = skia.Path(); head.addOval(skia.Rect(-46, -118, 46, -8)); plaster = (232, 228, 218)
    c.drawPath(head, fp(plaster))
    if paint > 0:
        r0, g0, b0 = rgb(skin) if isinstance(skin, str) else skin[:3]
        c.save(); c.clipPath(head, doAntiAlias=True); c.drawRect(skia.Rect(-60, -130, 60, -130 + 130 * min(1, paint)), fp((r0, g0, b0))); c.restore()
    c.drawPath(head, ink(lw))
    if hair_k > 0:   # real hair, strand by strand from the top
        c.save(); c.clipPath(head, doAntiAlias=True); hc = rgb(hair) if isinstance(hair, str) else hair
        c.drawRect(skia.Rect(-60, -130, 60, -130 + 52 * min(1, hair_k)), fp(hc))
        for i in range(int(14 * hair_k)): line(c, -40 + i * 6, -118, -44 + i * 6.4, -84 + (i % 3) * 4, lw * .35, tuple(min(255, v + 40) for v in hc))
        c.restore(); c.drawPath(head, ink(lw))
    if eyes > 0:
        a = int(255 * min(1, eyes))
        for sx in (-1, 1):
            if asleep: p = skia.Path(); p.addArc(skia.Rect(sx * 17 - 9, -72, sx * 17 + 9, -60), 10, 160); c.drawPath(p, ink(lw * .55, INK, a))
            else: c.drawCircle(sx * 17, -66, 5, fp(INK, a))
    if brow > 0:
        for sx in (-1, 1): line(c, sx * 10, -82, sx * 26, -84, lw * .5, INK, int(255 * min(1, brow)))
    if mouth > 0: line(c, -10, -36, 10, -36, lw * .5, INK, int(255 * min(1, mouth)))
    c.restore()


def dig(job, t, bk):
    """Scrape the wall round the vent with a spoon: the grille comes off, the hole grows, crumbs pile up. result: the hole is through
    (or, with "result": "hide", a painted cardboard grille goes back over it; "fail": the spoon snaps)."""
    ph, a, pr = job.phase(t); VX, VY = 178.0, -215.0; G0 = (VX, VY)
    st = dict(grille=G0, grot=0.0, hole=4.0, pile=0.0, spoon=None, cover=0.0, snap=-1.0, light=0.0)
    L = reach(-1, 96, -262, bk, 'open'); R = reach(1, 140, -200, bk, 'open'); emo = EMO['dig']
    if ph == 'prep':
        u = ease(K(a, 0, .5)); R = blend(R, reach(1, VX + 40, VY - 4, bk, 'fist', grip=True), u)
        if a > .5:   # pull it out, let it drop to the floor
            v = ease(K(a, .5, .2)); w_ = K(a, .7, .3)
            if w_ <= 0: st['grille'] = (lerp(VX, VX + 30, v), lerp(VY, VY + 20, v)); R = reach(1, st['grille'][0] + 40, st['grille'][1] - 4, bk, 'fist', grip=True)
            else: st['grille'] = (lerp(VX + 30, VX + 95, w_), lerp(VY + 20, -52, w_ * w_)); st['grot'] = 14 * w_; R = blend(reach(1, VX + 70, VY + 16, bk, 'open'), reach(1, 140, -200, bk, 'open'), w_)
    else:
        done = pr if ph == 'loop' else 1.0; st.update(grille=(VX + 95, -52), grot=14, hole=6 + 40 * done, pile=done)
        if ph == 'loop':
            w = a * 9.0; sx_, sy_ = VX + (st['hole'] * .55) * math.cos(w), VY + (st['hole'] * .4) * math.sin(w); st['spoon'] = (sx_, sy_)
            R = reach(1, sx_ - 34, sy_ + 26, bk, 'fist', grip=True)
        elif job.fail:
            st['spoon'] = (VX - 10, VY + 20); st['snap'] = a; R = blend(reach(1, VX - 44, VY + 46, bk, 'fist', grip=True), reach(1, 110, -250, bk, 'fist', grip=True), ease(K(a, 0, .3))); emo = 'frown'
        elif job.hide:
            u = ease(K(a, 0, .6)); st['cover'] = u; R = reach(1, lerp(VX + 95, VX, u) + 40, lerp(-52, VY, u) - 4, bk, 'fist', grip=u < .98); emo = 'smug'
            if u >= 1: R = blend(R, reach(1, 140, -200, bk, 'open'), ease(K(a, .6, .4)))
        else:
            st['light'] = min(1, a / .4); R = reach(1, 130, -205, bk, 'thumb'); emo = 'happy'

    def back(c, lw, look, t_):
        rect(c, VX - 62, VY - 52, VX + 62, VY + 52, (96, 100, 112), lw * .8, r=4)                          # the vent's frame in the wall
        hp = skia.Path(); rr = st['hole']; n = 12
        for i in range(n):
            ang = i / n * 6.283; k = 1 + .18 * math.sin(i * 2.7); q = (VX + math.cos(ang) * rr * k * 1.2, VY + math.sin(ang) * rr * k * .95); (hp.moveTo if i == 0 else hp.lineTo)(*q)
        hp.close(); c.save(); c.clipRect(skia.Rect(VX - 56, VY - 46, VX + 56, VY + 46)); c.drawPath(hp, fp((14, 14, 20)))
        if st['light'] > 0: c.drawCircle(VX, VY, rr * .7, fp((255, 214, 140), int(140 * st['light']), blur=10))
        c.drawPath(hp, ink(lw * .5, (60, 58, 66))); c.restore()
        for i in range(int(8 * st['pile'])): oval(c, VX - 40 + (i * 23) % 80, -14 - (i % 3) * 7, VX - 26 + (i * 23) % 80, -4 - (i % 3) * 7, (150, 148, 140), lw * .3)
        gx, gy = st['grille']
        if st['cover'] <= 0: _grille(c, gx, gy, st['grot'], lw, (120, 126, 138))
        else: _grille(c, lerp(VX + 95, VX, st['cover']), lerp(-52, VY, st['cover']), 14 * (1 - st['cover']), lw, (130, 128, 120), wobble=True)

    def paint(c, lw, look, t_):
        if ph == 'loop':   # crumbs falling from the hole
            for i in range(4):
                ph_ = (t_ * 1.7 + i * .25) % 1.0; c.drawCircle(VX - 20 + i * 12, lerp(VY + 30, -10, ph_), 4, fp((150, 148, 140), int(255 * (1 - ph_ * .6))))
            if (a % 1.6) < .5: puff(c, VX, VY + 10, (a % 1.6) / .5, '#C8C4BA', n=5, r=16, rise=30)
        if st['spoon']:
            sx_, sy_ = st['spoon']; hx, hy = sx_ - 34, sy_ + 26
            if st['snap'] < 0: line(c, hx, hy, sx_, sy_, lw * 1.2); line(c, hx, hy, sx_, sy_, lw * .5, (205, 210, 220)); oval(c, sx_ - 9, sy_ - 6, sx_ + 9, sy_ + 6, (205, 210, 220), lw * .6)
            else:
                mx_, my_ = (hx + sx_) / 2, (hy + sy_) / 2; line(c, hx, hy, mx_, my_, lw * 1.2); line(c, hx, hy, mx_, my_, lw * .5, (205, 210, 220))
                u = min(1, st['snap'] / .8); fx_, fy_ = mx_ + 120 * u, my_ - 60 * math.sin(math.pi * u) + 160 * u * u
                c.save(); c.translate(fx_, fy_); c.rotate(400 * u); line(c, 0, 0, 20, -10, lw * 1.2); oval(c, 14, -18, 32, -6, (205, 210, 220), lw * .6); c.restore()
                sparkle(c, mx_, my_, st['snap'] / .5, '#FFFFFF', 30)
        if ph == 'res' and not job.fail and not job.hide: sparkle(c, VX, VY, a / .9, '#FFE26A', 70)
    paint.back = back
    return (L, R), emo, paint


def _grille(c, x, y, rot, lw, col, wobble=False):
    c.save(); c.translate(x, y); c.rotate(rot); rect(c, -50, -40, 50, 40, col, lw * .8, r=4)
    for i in range(6):
        yy = -30 + i * 12; line(c, -40, yy + (2 * math.sin(i * 1.7) if wobble else 0), 40, yy + (2 * math.cos(i * 1.3) if wobble else 0), lw * .45, (50, 52, 60))
    c.restore()


def head_maker(job, t, bk):
    """Shape a plaster head, paint it skin colour, paint the face, glue on real hair; result: hold it up beside the face
    (it copies the maker: "work": {"skin": ..., "hair": ...} to copy someone else). fail: it cracks and falls apart."""
    ph, a, pr = job.phase(t); YB = surf_y('desk', .5); HX = 10.0
    st = dict(shape=1.0, paint=1.0, eyes=0.0, brow=0.0, mouth=0.0, hair=0.0, lift=0.0, crack=-1.0, brush=None)
    L = reach(-1, HX - 66, YB - 50, bk, 'open', grip=True); R = reach(1, HX + 66, YB - 50, bk, 'open', grip=True); emo = EMO['fake_head']
    if ph == 'prep':
        if a < 1.2:
            st['shape'] = a / 1.2; st['paint'] = 0; w = math.sin(a * 11)
            L = reach(-1, HX - 60 - 6 * w, YB - 40 - 14 * max(0, w), bk, 'open', grip=True); R = reach(1, HX + 60 + 6 * w, YB - 40 - 14 * max(0, -w), bk, 'open', grip=True)
        else:
            st['paint'] = (a - 1.2) / 1.2; bx, by = HX + 30 * math.sin(a * 8), YB - 110 + 90 * st['paint']; st['brush'] = (bx + 40, by - 10, bx, by)
            R = reach(1, bx + 40, by - 10, bk, 'fist', grip=True); L = reach(-1, HX - 52, YB - 60, bk, 'open', grip=True)
    else:
        k = pr if ph == 'loop' else 1.0
        st.update(eyes=K(k, .05, .2), brow=K(k, .25, .15), mouth=K(k, .4, .15), hair=K(k, .55, .4))
        if ph == 'loop':
            if k < .5: bx, by = HX + 16 * math.sin(a * 9), YB - 70 + 6 * math.cos(a * 9); st['brush'] = (bx + 36, by - 14, bx, by); R = reach(1, bx + 36, by - 14, bk, 'fist', grip=True)
            else: hx, hy = HX + 20 * math.sin(a * 5), YB - 118 - 8 * abs(math.sin(a * 5)); R = reach(1, hx + 10, hy - 6, bk, 'fist', grip=True)
        elif not job.fail:
            u = ease(K(a, .15, .6)); st['lift'] = u; L = blend(L, reach(-1, -150, -330, bk, 'fist', grip=True, up=True), u); R = blend(reach(1, HX + 40, YB - 90, bk, 'fist'), reach(1, 120, -210, bk, 'thumb'), u); emo = 'smug'
        else:
            st['crack'] = a; emo = 'shocked'; u = ease_out(K(a, 0, .3)); L = blend(L, reach(-1, -140, -320, bk, 'open', up=True), u); R = blend(R, reach(1, 140, -320, bk, 'open', up=True), u)
    skin = job.opts.get('skin'); hair = job.opts.get('hair')

    def paint(c, lw, look, t_):
        table(c, 'desk', lw)
        sk = skin or look.get('skin', '#E8C39E'); hc = hair or look.get('hair_col', '#2A1E16')
        rect(c, 170, YB - 30, 240, YB - 6, rgb(hc) if isinstance(hc, str) else hc, lw * .6, r=8)           # a pile of hair from the barber shop
        for i in range(5): line(c, 178 + i * 12, YB - 28, 182 + i * 12, YB - 38, lw * .4, tuple(min(255, v + 40) for v in (rgb(hc) if isinstance(hc, str) else hc)))
        rect(c, -250, YB - 44, -196, YB - 6, (225, 220, 205), lw * .6, r=6)
        circ(c, -150, YB - 14, 12, sk, lw * .5)                                                                   # the paint pot
        if st['crack'] >= 0:
            u = min(1, st['crack'] / 1.2)
            for i, (dx, rot) in enumerate(((-30, -40), (0, 15), (34, 50))):
                c.save(); c.translate(HX + dx * (1 + u * 2), YB - 60 + 80 * u * u * (1 + i * .3)); c.rotate(rot * u); oval(c, -22, -30, 22, 30, sk, lw * .7); c.restore()
            puff(c, HX, YB - 70, st['crack'] / 1.2, '#E8E4DA', n=6, r=26, rise=40)
        elif st['lift'] > 0:
            fake_head(c, lerp(HX, -150, st['lift']), lerp(YB - 6, -310, st['lift']), .95, sk, hc, 1, 1, 1, 1, 1, lw, asleep=False)
            sparkle(c, -150, -400, (t_ - job.tr - .5) / .9, '#FFE26A', 70)
        elif st['shape'] < 1:
            u = st['shape']; c.save(); c.translate(HX, YB - 6); w_ = lerp(70, 46, u); h_ = lerp(50, 110, u)
            oval(c, -w_, -h_ - 4 * math.sin(t_ * 11), w_, 0, (232, 228, 218), lw); c.restore()
        else: fake_head(c, HX, YB - 6, .95, sk, hc, st['paint'], st['eyes'], st['brow'], st['mouth'], st['hair'], lw, asleep=False)
        if st['brush']:
            hx, hy, bx, by = st['brush']; line(c, hx, hy, bx, by, lw * 1.2); line(c, hx, hy, bx, by, lw * .5, '#B07A4A'); circ(c, bx, by, 6, sk, lw * .4)
    return (L, R), emo, paint


RAFT = '#B8963A'


def raft_maker(job, t, bk):
    """Glue raincoats into one sheet, then pump it up with a squeeze-box: a raft. fail: it leaks and goes flat."""
    ph, a, pr = job.phase(t); YB = surf_y('bench', .5)
    st = dict(glue=0.0, air=0.0, pump=0.0, brush=None, leak=-1.0)
    L = reach(-1, -200, YB - 60, bk, 'fist'); R = reach(1, 140, -200, bk, 'open'); emo = EMO['make_raft']
    if ph == 'prep':
        st['glue'] = a / 2.2; seam = -70 if a < 1.1 else 70; v = (a % 1.1) / 1.1; bx, by = seam, YB - 4 - 30 * v
        st['brush'] = (bx + 34, by - 30, bx, by); R = reach(1, bx + 34, by - 30, bk, 'fist', grip=True); L = reach(-1, -150, YB - 20, bk, 'open')
    else:
        st['glue'] = 1.0; st['air'] = pr if ph == 'loop' else 1.0
        if ph == 'loop':
            st['pump'] = .5 + .5 * math.sin(a * 7); L = reach(-1, -205, YB - 70 - 30 * st['pump'], bk, 'fist', grip=True)
        elif job.fail: st['leak'] = a; st['air'] = max(0, 1 - a / 1.2); emo = 'shocked'; u = ease_out(K(a, 0, .3)); R = blend(R, reach(1, 140, -320, bk, 'open', up=True), u)
        else: R = reach(1, 120, -210, bk, 'thumb'); emo = 'happy'

    def paint(c, lw, look, t_):
        table(c, 'bench', lw)
        g = st['glue']; air = st['air']
        if air <= 0:
            for i, cx in enumerate((-140, 0, 140)):   # three raincoats, flat, being glued edge to edge
                dx = -i * 0 + (1 - g) * (i - 1) * 14
                p = skia.Path(); p.moveTo(cx - 62 + dx, YB - 4); p.lineTo(cx + 62 + dx, YB - 4); p.lineTo(cx + 50 + dx, YB - 34); p.lineTo(cx - 50 + dx, YB - 34); p.close(); shape(c, p, RAFT, lw * .7)
                line(c, cx + dx, YB - 34, cx + dx, YB - 6, lw * .35, (120, 96, 40))
            for sx in (-70, 70):
                if (sx < 0 and g > .1) or (sx > 0 and g > .55): line(c, sx, YB - 32, sx, YB - 6, lw * .6, (240, 230, 190))
        else:
            hh = 10 + 46 * air; wob = 3 * math.sin(t_ * 9) * (1 - air) if st['leak'] < 0 else 0
            ring = skia.Path(); ring.addRRect(skia.RRect.MakeRectXY(skia.Rect(-210, YB - 8 - hh, 210, YB - 4 + wob), hh * .55 + 6, hh * .55 + 6)); shape(c, ring, RAFT, lw)
            inner = skia.Path(); inner.addRRect(skia.RRect.MakeRectXY(skia.Rect(-170, YB - 8 - hh * .78, 170, YB - 10 - hh * .35), 14, 14)); shape(c, inner, (150, 120, 50), lw * .6)
            for sx in (-70, 70): line(c, sx, YB - 8 - hh, sx, YB - 4, lw * .4, (120, 96, 40))
            if st['leak'] >= 0:
                for i in range(3): ph_ = ((t_ * 2 + i * .33) % 1.0); line(c, 120 + i * 20, YB - 30 - hh * .5, 150 + i * 20 + 40 * ph_, YB - 60 - hh * .5 - 30 * ph_, lw * .5, (255, 255, 255), int(220 * (1 - ph_)))
            elif ph == 'res': sparkle(c, 0, YB - 90, (t_ - job.tr) / .9, '#FFE26A', 90)
        bx = -205; pk = st['pump']; top = YB - 70 - 30 * pk                                      # the squeeze-box pump (left)
        if ph != 'prep':
            rect(c, bx - 30, top - 8, bx + 30, top + 6, '#6A4A2A', lw * .6, r=4)
            for i in range(4): y0 = lerp(top + 6, YB - 10, i / 4); y1 = lerp(top + 6, YB - 10, (i + 1) / 4); poly(c, [(bx - 26, y0), (bx + 26, y0), (bx + 22, y1), (bx - 22, y1)], (90, 92, 104), lw * .4)
            line(c, bx + 26, YB - 16, -170, YB - 20, lw * .8)
        if st['brush']:
            hx, hy, x_, y_ = st['brush']; line(c, hx, hy, x_, y_, lw * 1.2); line(c, hx, hy, x_, y_, lw * .5, '#B07A4A'); circ(c, x_, y_, 6, (240, 230, 190), lw * .4)
    return (L, R), emo, paint


def paddle(job, t, bk):
    """Sitting in the raincoat raft on the water, paddling (strokes left and right). "work": {"raft": false} for the 2nd and 3rd
    paddler of a shared raft; {"raft_w": 700, "raft_dx": 260} to make one long raft under several people."""
    ph, a, pr = job.phase(t); o = job.opts; seed = o.get('phase', 0.0); P = 1.7
    u = ((a + seed) % (2 * P)) / P; side = 1 if u < 1 else -1; u = u % 1.0
    bx = side * (175 + 70 * math.cos(2 * math.pi * u)); by = -70 + 46 * math.sin(2 * math.pi * u)
    T = (-side * 6, -305); B = (lerp(T[0], bx, .52), lerp(T[1], by, .52))
    L = reach(-1, *(T if side > 0 else B), bk, 'fist', grip=True); R = reach(1, *(B if side > 0 else T), bk, 'fist', grip=True)
    bob = 7 * math.sin((t + seed) * 2.3)
    W_ = o.get('raft_w', 420); DX = o.get('raft_dx', 0)

    def back(c, lw, look, t_):
        if o.get('raft', True) is False: return
        p = skia.Path(); p.addOval(skia.Rect(DX - W_ / 2, -190, DX + W_ / 2, -70)); shape(c, p, RAFT, lw)
        q = skia.Path(); q.addOval(skia.Rect(DX - W_ / 2 + 40, -170, DX + W_ / 2 - 40, -98)); shape(c, q, (110, 90, 40), lw * .6)

    def paint(c, lw, look, t_):
        ex, ey = bx + (bx - T[0]) * .25, by + (by - T[1]) * .25
        line(c, T[0], T[1] - 30, ex, ey, lw * 1.5); line(c, T[0], T[1] - 30, ex, ey, lw * .7, '#B07A4A')
        c.save(); c.translate(ex, ey); c.rotate(math.degrees(math.atan2(ey - T[1], ex - T[0])) - 90); oval(c, -16, -10, 16, 46, '#B07A4A', lw * .7); c.restore()
        if o.get('raft', True) is not False:
            fr = skia.Path(); fr.moveTo(DX - W_ / 2, -130); fr.arcTo(skia.Rect(DX - W_ / 2, -190, DX + W_ / 2, -70), 180, -180, False)
            fr.lineTo(DX + W_ / 2 - 40, -134); fr.arcTo(skia.Rect(DX - W_ / 2 + 40, -170, DX + W_ / 2 - 40, -98), 0, 180, False); fr.close(); shape(c, fr, RAFT, lw)
            for sx in (-.25, .1, .35): line(c, DX + sx * W_, -98, DX + sx * W_ * 1.05, -72, lw * .4, (120, 96, 40))
        c.save(); c.translate(0, bob)                                                                  # the water does not bob with the raft
        wp = skia.Path(); x0, x1 = DX - W_ / 2 - 260, DX + W_ / 2 + 260; wp.moveTo(x0, 60); wp.lineTo(x0, -92)
        for i in range(25): xx = lerp(x0, x1, i / 24); wp.lineTo(xx, -92 + 6 * math.sin(i * 1.3 + t_ * 3))
        wp.lineTo(x1, 60); wp.close(); wc = o.get('water', (13, 24, 74)); wc = rgb(wc) if isinstance(wc, str) else wc
        pt = skia.Paint(AntiAlias=True); cl = [skia.Color(*wc, 0), skia.Color(*wc, 255), skia.Color(*wc, 255), skia.Color(*wc, 0)]
        fr_ = 200 / max(1, x1 - x0); pt.setShader(skia.GradientShader.MakeLinear([skia.Point(x0, 0), skia.Point(x1, 0)], cl, [0, fr_, 1 - fr_, 1])); c.drawPath(wp, pt)
        for i in range(6): xx = lerp(x0 + 60, x1 - 60, i / 5); yy = -70 + (i % 2) * 22; line(c, xx, yy, xx + 50, yy, 3, (242, 216, 140), 110)
        if -72 < ey < -40: puff(c, ex, -88, .3 + .4 * ((t_ * 3) % 1), '#D8E4FF', n=4, r=12, rise=24)
        c.restore()
    paint.back = back; paint.bob = bob
    return (L, R), None, paint


def stuck(job, t, bk):
    """4.14: the vent will not open (Allen West): both hands on the grille, pull, shake, push; the grille only rattles,
    the cement round it holds. result: lets go, slumps, sad."""
    ph, a, pr = job.phase(t); VX, VY = 178.0, -215.0; emo = 'angry'
    rest_l, rest_r = reach(-1, 60, -170, bk, 'open'), reach(1, 110, -170, bk, 'open')
    jig = 0.0
    if ph == 'prep':
        u = ease(K(a, 0, .8)); L = blend(rest_l, reach(-1, VX - 44, VY + 6, bk, 'fist', grip=True), u); R = blend(rest_r, reach(1, VX + 44, VY + 6, bk, 'fist', grip=True), u); emo = 'concentrating'
    elif ph == 'loop':
        w = a * 7.0; jig = 3.0 * math.sin(w * 2.3); pull = 14 * max(0.0, math.sin(w))
        L = reach(-1, VX - 44 - pull, VY + 6 + jig, bk, 'fist', grip=True); R = reach(1, VX + 44 - pull, VY + 6 - jig, bk, 'fist', grip=True)
        emo = 'angry' if (a % 2.4) < 1.6 else 'worried'
    else:
        u = ease(K(a, 0, .6)); L = blend(reach(-1, VX - 44, VY + 6, bk, 'open'), rest_l, u); R = blend(reach(1, VX + 44, VY + 6, bk, 'open'), rest_r, u); emo = 'sad'

    def back(c, lw, look, t_):
        rect(c, VX - 66, VY - 56, VX + 66, VY + 56, (120, 116, 108), lw * .8, r=4)                          # wet cement round the frame
        for i in range(7): circ(c, VX - 60 + i * 20, VY + 52 + (i % 2) * 3, 6, (140, 136, 126), lw * .25)
        rect(c, VX - 56, VY - 46, VX + 56, VY + 46, (96, 100, 112), lw * .7, r=4)
        _grille(c, VX + jig * .4, VY, jig * .3, lw, (120, 126, 138))

    def paint(c, lw, look, t_):
        if ph == 'loop' and (a % 1.2) < .3: puff(c, VX, VY + 44, (a % 1.2) / .3, '#B8B4AA', n=4, r=12, rise=20)
        if ph == 'loop':
            for k in (-1, 1): line(c, VX + k * 74, VY - 30, VX + k * 90, VY - 40, lw * .4); line(c, VX + k * 74, VY, VX + k * 94, VY, lw * .4)
    paint.back = back
    return (L, R), emo, paint


def swim(job, t, bk):
    """4.15: front crawl in a river. The arms come over the head and dig in, one after the other; the water in front
    of the body is drawn by the river set (journey.draw_post). opts: "dir" (+1 / -1, filled in from the way he swims), "speed"."""
    ph, a, pr = job.phase(t); o = job.opts; d = 1 if o.get('dir', 1) >= 0 else -1; P = 1.25 / o.get('speed', 1.0)
    def hand(u):
        if u < .5:   # recovery: out of the water behind, over the head, in front
            v = u / .5; return lerp(-d * 70, d * 190, v), -292 - 205 * math.sin(math.pi * v)
        v = (u - .5) / .5; return lerp(d * 150, -d * 50, v), -250 + 20 * math.sin(math.pi * v)   # the pull, under the water
    uA = ((a + o.get('phase', 0.0)) % P) / P; uB = (uA + .5) % 1.0
    hA, hB = hand(uA), hand(uB)
    near, far = (1, -1) if d > 0 else (-1, 1)
    arm = {near: reach(near, hA[0], hA[1], bk, 'open', up=hA[1] < -320), far: reach(far, hB[0], hB[1], bk, 'open', up=hB[1] < -320)}
    bob = 6 * math.sin((t + o.get('phase', 0.0)) * 4.4)

    def paint(c, lw, look, t_):
        for u, (hx, hy) in ((uA, hA), (uB, hB)):
            if .44 < u < .6: puff(c, d * 190, -292, (u - .44) / .16, '#E8F2FF', n=6, r=14, rise=40, seed=int(u * 10))
        if (a % .7) < .3: puff(c, -d * 120, -286, (a % .7) / .3, '#DCEBFF', n=4, r=10, rise=16, seed=3)   # the kick behind him
    paint.bob = bob
    return (arm[-1], arm[1]), 'concentrating', paint


RECIPES = dict(mix_chem=chem, cook=cook, fix=fix, write=write, dig=dig, fake_head=head_maker, make_raft=raft_maker, paddle=paddle, stuck=stuck, swim=swim)
SETS_FOR = dict(swim="river", stuck="cell", mix_chem="lab", cook="kitchen", fix="factory", write="office", dig="cell", fake_head="cell", make_raft="catwalk", paddle="sea")


# ------------------------------------------------------------------ hooks used by shots.Actor
def frame(job, t, bk):
    """-> (arms, emotion, painter) for this frame."""
    (L, R), emo, paint = RECIPES[job.name](job, t, bk)
    if t - job.t0 < .3 and job.t0 > -1:   # ease in from the plain arms
        k = ease((t - job.t0) / .3); L, R = blend('down', L, k), blend('down', R, k)
    return (L, R), emo, paint


def info_of(spec):
    """The reach() info dict inside an arm spec (or a lerp of one), if any."""
    if isinstance(spec, tuple):
        if spec and spec[0] == 'at': return spec[5]
        if spec and spec[0] == 'lerp': return info_of(spec[2]) if spec[3] > .5 else info_of(spec[1])
    return None


def draw_back(c, x, y, s, look, paint, t):
    """What sits behind the body (the vent in the wall, the back of the raft), in the character's own frame."""
    b = getattr(paint, 'back', None)
    if not b: return
    hk = look.get('h', 1.0); lw = max(5.2, 4.0 / s)
    c.save(); c.translate(x, y); c.scale(s * hk, s * hk); c.translate(0, -getattr(paint, 'bob', 0.0)); b(c, lw, look, t); c.restore()


def draw_front(c, x, y, s, look, paint, t, arms, skin_draw):
    """Paint the table and its things in the character's own frame, then the gripping hands again on top."""
    hk = look.get('h', 1.0); lw = max(5.2, 4.0 / s)
    c.save(); c.translate(x, y); c.scale(s * hk, s * hk); c.translate(0, -getattr(paint, 'bob', 0.0)); paint(c, lw, look, t)
    for a in arms:
        inf = info_of(a)
        if inf and inf.get('grip') and isinstance(a, tuple) and a[0] == 'at': skin_draw(c, inf['hand'], inf['x'], inf['y'], math.atan2(inf['y'] - inf['jy'], inf['x'] - inf['jx']), inf['side'], look['skin'], lw)
    c.restore()
