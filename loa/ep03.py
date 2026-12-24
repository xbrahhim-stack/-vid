"""LAST ONE ALIVE - Episode 03 'The Flood Is Here. You Have 12 Hours to Survive.'
Shots 1-50 (home, stairs, lobby, blackout, the way to the roof). Shot times come from the approved plan (ep03_shots.txt).
  python3 -m loa.ep03 stills <dir> t,t,...  |  python3 -m loa.ep03 video out.mp4 f0 f1"""
import json, math, os, random, subprocess, sys
import numpy as np, skia
from . import char as C
from . import flood as F
from . import sets as S
from . import subscribe as SUB
from .ep03_plan import load, norm, level, NF, FPS, ROOF, WALL, PLAT, AC, HUT, TANK0, TANK1, NEXT
from .flood import *
from .ep03_in import *
from .ep03_in import _poly, hero as H2, cam as C2

C.V2 = True
SH = load()[1]; _W = json.load(open(os.path.join(os.path.dirname(__file__), 'ep03_words.json'))); _k = 0
for _s in SH: n_ = len(norm(_s['nar'])); _s['w'] = _W[_k:_k + n_]; _k += n_
def wt(n, word, i=0): return [w[1] for w in SH[n - 1]['w'] if w[0].strip(".,!?").lower() == word][i]     # when a word of shot n is heard
FN = {}
def shot(n):
    def d(f): FN[n] = f; return f
    return d


PULSE = lambda t, a, d: math.exp(-(t - a) / d) if t >= a else 0.0
W5 = sorted([w for w in F._HB.f['front']['win'] if w[4] == 4])[3]; W5R = (-11 + W5[0], W5[1], W5[2], W5[3])      # his window: x, y, w, h in metres
def own(t, only=False):
    def f(b, j, q):
        if b.seed == 77: return (j == 4 and q == W5[5]) or (not only and (q * 5.3) % 1 < .3)
        return F.daylight(b, j, q)
    return f


def in_window(c, cam, t, x, a=1.0):
    """His silhouette behind the lit fifth-floor window."""
    X, Y, w, h = W5R; q = [cam.P(X + i * w, Y + j * h, -.02)[:2] for i, j in ((0, 0), (1, 0), (1, 1), (0, 1))]; s = cam.ppm(X, Y, 0); c.save(); c.clipPath(_poly(q)); p = cam.P(X + w * x, Y - .55, 0); c.drawCircle(p[0], p[1] - 1.5 * s, .22 * s, fill('#3A2E22', int(255 * a))); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(p[0] - .24 * s, p[1] - 1.26 * s, p[0] + .24 * s, p[1]), .1 * s, .1 * s), fill('#3A2E22', int(255 * a))); c.restore(); g = cam.P(X + w / 2, Y + h / 2, 0); glow(c, g[0], g[1], 2.2 * s, '#FFC870', 110 * a)


# ================================================================== 1. opening
@shot(1)
def s1(c, t, u, lt):
    X, Y, w, h = W5R
    OUT(c, t, u, ((-15, 1.9, -30, 2, 7, 0, 1050), (X + w / 2 - 1.2, Y - 1.4, -8.5, X + w / 2, Y + h * .5, 0, 1500)), 'dawn', lit=own(t), deb=12, rn=.55, wind=.45, after=lambda c, k: in_window(c, k, t, .5 + .42 * S1(t, 1.6, 1)), act=[(-3, lambda c, k: (lamp_post(c, k, -8, -4, level(t), t), traffic(c, k, 13, -4, level(t), t, red=S1(t, 3) > 0)))]); fade(c, 1 - K(t, 0, .25)); flash(c, .35 * PULSE(t, 2.5, .12) * (t < 3.4))


def fade(c, a, cl='#000000'):
    if a > 0: c.drawRect(skia.Rect(-10, -10, W + 10, H + 10), fill(cl, int(255 * min(1, a))))


@shot(2)
def s2(c, t, u, lt):
    k = E(t, 4.75, .55); s = E(t, 5.25, .7)
    def act(c):
        pl = skia.RRect.MakeRectXY(skia.Rect(-20, 706, 150, 768), 26, 26); c.drawRRect(pl, fill('#C9D2CE')); c.drawRRect(pl, stroke(8))
        if s < .06: H2(c, 535, 724 - 6 * k, t, view='side', dir=1, rot=-86 + 9 * k, expr='tired' if t < 4.75 else 'focused', blink=1 if t < 4.6 else 0, shadow=0, hands=((60, 190), (75, 175)), legs=((0, 0, 0), (0, 0, 0)))
        else: H2(c, lerp(480, 330, s), lerp(790, 962, s), t, shadow=0, view='q', dir=1, rot=-70 * (1 - s), sit=lerp(60, 165, s), expr='surprised' if s > .7 else 'focused', blink=0, look=(.8, -.4), wh=((60, 190), (lerp(-40, -90, s), 215)))
    ROOM(c, t, u, (330, 690, 1.45, 400, 600, 1.6), act, lamps=[(300, 600, 700, '#B9CCD6', .35)])
    c.save(); C2(c, t, u, (330, 690, 1.45, 400, 600, 1.6)); [c.drawLine(-400 + i * 90 + (t * 60) % 90, 60, -460 + i * 90 + (t * 60) % 90, 560, stroke(8, '#1C2A34', 22)) for i in range(20)]; c.restore()


@shot(3)
def s3(c, t, u, lt):
    f = K(t, 6.62, .34); d2 = K(t, 7.42, .3); turn_ = E(t, 6.9, .4)
    bokeh(c, t, '#5F7078', '#232C32'); c.save(); c.translate(560, 640); c.scale(1.15, 1.15); H2(c, 0, 420, t, view='q', dir=1, sit=150, expr='surprised' if turn_ > .5 else 'focused', look=(.2 + .8 * turn_, .3), blink=0); c.restore(); c.drawRect(skia.Rect(-10, -10, W + 10, H + 10), fill('#27323A', 105))
    c.drawRect(skia.Rect(-10, 860, W + 10, H + 10), lgrad(0, 860, 0, H, ['#5C4938', '#32281F'])); c.drawLine(-10, 860, W + 10, 860, stroke(8)); y0 = -40 + 260 * E(lt, 0, 1.4) * 0
    def drop(y, g): c.drawPath(_poly([(1300, y - 74 * g), (1300 + 34 * g, y - 10 * g, 1300 + 26 * g, y + 14 * g), (1300, y + 44 * g, 1300 - 26 * g, y + 14 * g), (1300 - 34 * g, y - 10 * g, 1300, y - 74 * g)]), fill('#CFE8F2')); c.drawPath(_poly([(1300, y - 74 * g), (1300 + 34 * g, y - 10 * g, 1300 + 26 * g, y + 14 * g), (1300, y + 44 * g, 1300 - 26 * g, y + 14 * g), (1300 - 34 * g, y - 10 * g, 1300, y - 74 * g)]), stroke(6)); c.drawOval(skia.Rect(1284, y - 14 * g, 1294, y + 10 * g), fill('#FFFFFF'))
    c.drawRect(skia.Rect(-10, -10, W + 10, 70), fill('#8B9594')); c.drawLine(-10, 70, W + 10, 70, stroke(9)); c.drawPath(_poly([(1120, 70), (1200, 50), (1300, 66), (1400, 44), (1480, 70)], False), stroke(8))
    c.drawOval(skia.Rect(1080, 880, 1520, 990), fill('#E4E7E0')); c.drawOval(skia.Rect(1080, 880, 1520, 990), stroke(10)); c.drawOval(skia.Rect(1120, 888, 1480, 966), fill('#6FA3BC')); c.drawOval(skia.Rect(1120, 888, 1480, 966), stroke(6)); c.save(); p = skia.Path(); p.addOval(skia.Rect(1120, 888, 1480, 966)); c.clipPath(p)
    for a in (6.96, 7.72):
        for i in range(3): q = K(t, a + i * .09, .8); 0 < q < 1 and c.drawOval(skia.Rect(1300 - 190 * q, 927 - 42 * q, 1300 + 190 * q, 927 + 42 * q), stroke(7 * (1 - q) + 1, '#FFFFFF', int(255 * (1 - q))))
    c.restore()
    if f == 0: drop(96 + 20 * E(t, 6.34, .3), .55 + .45 * E(t, 6.34, .28))
    elif f < 1: drop(116 + 790 * f * f, 1)
    if 7.1 < t and d2 == 0: drop(96, .4 + .5 * E(t, 7.1, .3))
    elif 0 < d2 < 1: drop(116 + 790 * d2 * d2, 1)
    splash(c, 1300, 920, K(t, 6.96, .5), .7, 9, 3); splash(c, 1300, 920, K(t, 7.72, .5), .7, 9, 4); light(c, '#A9BAC6', [(1300, 500, 900, '#FFFFFF', .7)], (-50, -50, W + 50, H + 50)); vignette(c, 1.0)


@shot(4)
def s4(c, t, u, lt):
    pick = E(t, 7.95, .3) * (1 - E(t, 8.25, .3)); g = K(t, 8.3, 1.05); x = lerp(660, 940, ease(g)); h = E(t, 9.3, .4)
    def act(c):
        w = walk(t * 7.6, .8) if 0 < g < 1 else {}
        H2(c, x, 985, t, view='back', dir=1, **{'bob': 0, **w, **dict(hands=((-60 - 40 * pick, 150 - 40 * pick), None) if pick > .1 else (None, (lerp(20, 70, h), lerp(270, -110, h))) if h > 0 else None)})
    ROOM(c, t, u, (800, 600, 1.35, 1010, 480, 2.0), act, phone=t < 8.2, curtain=.6, power=.9)


@shot(5)
def s5(c, t, u, lt):
    L = level(t); OUT(c, t, u, ((0, 15.0, 13.0, 4, 10.5, 40, 950), (0, 14.2, 13.4, 3, 1.5, 34, 950)), 'dawn', show_roof=False, lit=F.daylight, rn=.55, wind=.45, deb=14, act=[(27, lambda c, k: [lamp_post(c, k, x, 27, L, t, 0, .03 * S1(t, 2, x)) for x in (-12, 4, 20)]), (22, lambda c, k: car(c, k, -14 + 2.2 * lt, 24, L, t, '#3F6E8C', 20 + 8 * lt, seed=2)), (18.5, lambda c, k: traffic(c, k, 11, 19, L, t))], sea_speed=2.6)


@shot(6)
def s6(c, t, u, lt):
    L = level(t); hit = 13.45; yaw = -20 + 150 * ease(u); X = lerp(-4.4, .1, ease(min(1, K(t, 12.74, hit - 12.74)))) + .25 * PULSE(t, hit, .2) * 0; k = PULSE(t, hit, .25) if t < 14.6 else 0
    OUT(c, t, u, ((-3.4, L + .95, 15.8, .2, L + .9, 24, 1050), (-1.2, L + .8, 15.9, .8, L + 1.0, 24, 1150)), 'dawn', show_roof=False, lit=F.daylight, rn=.6, wind=.5, deb=5, shake=16 * k, roll=3 * k, act=[(23.0, lambda c, kk: lamp_post(c, kk, 2.7, 23, L, t, 1 if t < hit else S1(t, 60) > 0, .05 + .09 * k * S1(t, 26))), (22.5, lambda c, kk: car(c, kk, X, 22.4, L, t, '#A8473A', yaw, 3 * S1(t, 3), haz=t > hit)), (28, lambda c, kk: car(c, kk, 7 + 1.4 * lt, 29, L, t, '#D0CDBE', -30 + 14 * lt, seed=5))], after=lambda c, kk: splash(c, *kk.P(2.4, L + .4, 22.3)[:2], K(t, hit, .8), 1.5, 18), sea_speed=2.4)


@shot(7)
def s7(c, t, u, lt):
    L = level(t); q = lambda i: 3.0 + .5 * (i % 3)
    def step(c, k): [box(c, k, x, 40, 0, y, 24.5 + i * .5, 31, '#A7A08F', L=L) for i, (x, y) in enumerate(((13.2, 1.0), (13.9, 1.25), (14.6, 1.5)))]
    def ppl(c, k):
        P = [(-3.2, 21.0, 0, 11), (-5.6, 20.2, 1, 23), (-8.4, 22.0, 2, 35), (-7.4, 22.1, 3, 47), (-11.2, 20.6, 4, 52)]
        for x0, z, i, sd in sorted(P, key=lambda p: -p[1]):
            x = x0 + 2.65 * lt * (1 + .06 * i); r = random.Random(sd); pl = dict(r.choice(S.PALS), TROUSER='#34404E', TROUSER_D='#27303B', SHOE='#2E2E2E', SHOE_D='#1E1E1E'); hz = {2: ((210, 60), None), 3: (None, (-190, 40)), 1: ((90, -190), (60, -200)), 4: ((120, -40 + 40 * S1(t, 9)), None)}.get(i)
            p = man(c, k, x, .55, z, t, L, **other(t, pl, view='side', dir=1, lean=12 + 3 * S1(t, 5, i), expr=('scared', 'worried', 'surprised', 'scared', 'worried')[i], hands=hz, **walk(t * 10.5 + i * 1.7, 1.25))); 
            if p: [splash(c, p[0] + 40 * p[2] / .3, p[1] - (L - .55) * k.ppm(x, L, z), (t * 3.3 + i * .37) % 1, .5, 7, i + int(t * 3.3 + i * .37)) for _ in (0,)]
            if i == 1 and p and t < 16.1: umb(c, p[0] + 60 * p[2] / .3, p[1] - 1230 * p[2], p[2] * 1000 / 300, 0)
        if t > 16.1: qx = 2.65 * (t - 14.52) - 5; x, y, d = k.P(qx + 6 * (t - 16.1), 2.6 + 1.9 * (t - 16.1), 20); umb(c, x, y, k.f / d / 100 * 1.75 / 1.75, 1, 220 * (t - 16.1))
    def umb(c, x, y, s, flip, rot=0): c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s * (-1 if flip else 1)); c.drawLine(0, 0, 0, 90, stroke(9)); shape(c, _poly([(-90, 4), (-80, -70, 0, -78), (80, -70, 90, 4), (60, -14, 30, 4), (0, -14, -30, 4), (-60, -14, -90, 4)]), '#B2402E', 7); c.restore()
    x = -3.4 + 2.5 * lt; OUT(c, t, 0, (x, L + 1.35, 14.6, x + 1.0, L + .85, 22, 1150), 'dawn', show_roof=False, lit=F.daylight, rn=.5 + .55 * u, wind=.5 + .15 * u, spr=.6 * u, deb=4, shake=7, act=[(24, step), (21, ppl)], sea_speed=2.2)


@shot(8)
def s8(c, t, u, lt):
    if t < 19.72:
        r = E(t, 18.15, .5); d = E(t, 18.9, .4)
        def act(c): H2(c, 1010, 985, t, view='q', dir=1, expr='focused', look=(.3, .3 + .6 * d), head_tilt=8 * d, wh=(None, (lerp(20, 96, r), lerp(250, 66, r))), over=lambda c: r > .3 and handheld(c, 60, -640 + 40 * (1 - r), 1.0, 10, lit=t > 18.95)); 
        ROOM(c, t, u, (1040, 560, 1.5, 1040, 520, 2.0), act, phone=False, lamps=[(1070, 560, 420, '#FF5A4A', .7 * (S1(t, 13) > 0) * (t > 19.1))])
    else:
        bokeh(c, t, '#6A7C86', '#28333A'); f = S1(t, 13) > 0; k = E(t, 19.72, .5); phone(c, t, 900, 610 + 40 * (1 - k), .72 + .2 * k + .03 * u, lambda c: scr_alert(c, t), -4, '#FF4A3A', buzz=max(0, 1 - K(t, 21.0, .3))); bighand(c, 1130, 930, 38, 4.0)
        c.drawRect(skia.Rect(0, 0, W, H), plus(fill('#FF2A20', 34 if f else 6))); drips(c, t, (0, 0, 420, H), 7, 4, .6); vignette(c, 1.0)


@shot(9)
def s9(c, t, u, lt):
    k = K(t, wt(9, 'collapsed') - .25, 1.0); br = K(t, wt(9, 'collapsed') + .15, 1.5); m = mood('dark'); sh = 5 + 16 * PULSE(t, wt(9, 'collapsed'), .5) * (t > wt(9, 'collapsed')); c.save(); c.translate(W / 2 + sh * S1(t, 41), H / 2 + sh * S1(t, 53)); z = 1.22 - .24 * ease(u); c.scale(z, z); c.translate(-W / 2, -H / 2 - 30)
    c.drawRect(skia.Rect(-400, -400, W + 400, H + 400), lgrad(0, 0, 0, 800, ['#1D242B', '#4A575E', '#7C8C8E'])); cam = Cam((0, 2, 0), (0, 2.5, 10), 1000); F.sky(c, cam, t, m, 1.4); bolt(c, 1240, -40, 420, int(t * 2), PULSE(t, 22.6, .16) if t < 23.4 else PULSE(t, 24.4, .16) if t > 24.4 else 0)
    shape(c, _poly([(-400, 860), (-300, 250), (-60, 90), (180, 330), (380, 420), (520, 900)]), '#3B4A46', 9); shape(c, _poly([(2300, 860), (2220, 200), (1960, 40), (1720, 300), (1560, 420), (1420, 900)]), '#364440', 9)
    c.drawRect(skia.Rect(380, 340, 1540, 420), fill('#5C7278')); dam = _poly([(360, 330), (960, 380, 1560, 330), (1470, 900), (960, 960, 450, 900)]); shape(c, dam, '#9C9A8E', 10); c.save(); c.clipPath(dam); [c.drawLine(360 + i * 120, 330, 420 + i * 108, 950, stroke(5, '#7F7E74')) for i in range(11)]; [c.drawPath(_poly([(340, 330 + j * 110), (960, 380 + j * 112, 1580, 330 + j * 110)], False), stroke(5, '#7F7E74')) for j in range(1, 6)]; c.restore(); c.drawPath(_poly([(350, 322), (960, 372, 1570, 322)], False), stroke(34)); c.drawPath(_poly([(350, 322), (960, 372, 1570, 322)], False), stroke(18, '#C2BFB0'))
    pts = [(960, 350), (930, 450), (1000, 540), (940, 640), (985, 740), (950, 900)]; n = min(len(pts) - 1, k * 5); i = int(n); q = pts[:i + 1] + ([(lerp(pts[i][0], pts[i + 1][0], n - i), lerp(pts[i][1], pts[i + 1][1], n - i))] if i < 5 else []); 
    if len(q) > 1: [c.drawPath(_poly(q, False), stroke(w, cl)) for w, cl in ((22, LINE), (9, '#1A1E20'))]; [c.drawLine(*q[j], q[j][0] + (-1) ** j * 90 * min(1, k * 1.5), q[j][1] + 50, stroke(9)) for j in range(1, len(q))]
    if br > 0:
        w = 60 + 420 * ease(br); hole = _poly([(960 - w, 330 + 40 * br), (960 - w * .8, 560), (960 - w * 1.05, 960), (960 + w * 1.05, 960), (960 + w * .82, 560), (960 + w, 330 + 40 * br)]); c.drawPath(hole, lgrad(0, 340, 0, 960, ['#7C8A80', '#A7AD98', '#E9ECE0'])); c.drawPath(hole, stroke(12)); c.save(); c.clipPath(hole); [c.drawLine(960 - w + i * w / 9, 340 + (t * 1500 + i * 210) % 700, 960 - w * 1.06 + i * w / 8.6, 500 + (t * 1500 + i * 210) % 700, stroke(14, '#F4F6EC' if i % 3 else '#6D7566', 200)) for i in range(20)]; c.restore(); r = random.Random(6)
        for i in range(15): a = r.uniform(-1, 1); p = max(0, br * 1.5 - r.uniform(0, .5)); s = r.uniform(30, 90); y = 380 + 60 * r.random() + 900 * p * p - 160 * p; c.save(); c.translate(960 + a * w * (1 + .4 * p), y); c.rotate(200 * p * a); p > 0 and y < 1300 and shape(c, _poly([(-s, -s * .5), (s * .7, -s * .7), (s, s * .4), (-s * .6, s * .6)]), '#9C9A8E', 7); c.restore()
        fr = ease(br); y = 900 - 40 * fr; wv = _poly([(960 - 1700 * fr - 300, 1300), (960 - 1500 * fr - 250, y + 160), (960 - 700 * fr, y - 60, 960, y - 30 * fr), (960 + 700 * fr, y - 60, 960 + 1500 * fr + 250, y + 160), (960 + 1700 * fr + 300, 1300)]); c.drawPath(wv, lgrad(0, y, 0, 1250, ['#DADFD0', '#7C7F68', '#55573F'])); c.drawPath(wv, stroke(11)); [c.drawCircle(960 + (i - 9) * 160 * fr, y + 20 + abs(i - 9) * 12 + 20 * S1(t, 13, i), 60 + 46 * fr * (.6 + .4 * S1(t, 9, i)), fill('#F1F3E8')) for i in range(19)]
        [F.puff(c, 960 + a * w, 420 + 70 * j, K(t, wt(9, 'collapsed') + .2 + .16 * j, 1.5), 2.6, 9, j + 4) for j, a in enumerate((-.9, .8, -.3, .5, .9))]
    for i, x in enumerate((60, 210, 400, 1500, 1700, 1860)):
        h = 200 + 50 * (i % 3); f = E(t, wt(9, 'collapsed') + 1.0 + .1 * (3 - abs(i - 2.5)), .5) * 74; c.save(); c.translate(x, 1030); c.rotate(f * (1 if x > 960 else -1) + 3 * S1(t, 3, i)); c.drawLine(0, 0, 0, -h, stroke(24)); c.drawLine(0, 0, 0, -h, stroke(12, '#5B4634')); [shape(c, _poly([(-80 + j * 14, -h * .4 - j * 60), (0, -h * .4 - 110 - j * 62), (80 - j * 14, -h * .4 - j * 60)]), '#3F5A45', 7) for j in range(3)]; c.restore()
    c.restore(); rain(c, t, .8, .6); flash(c, .5 * (PULSE(t, 22.6, .08) if t < 23.2 else PULSE(t, 24.4, .08) if t > 24.4 else 0)); vignette(c, 1.0)


def valley(c, t, u, lt):
    """Flying above the front of the wave towards the city."""
    m = mood('storm'); cam = Cam((0, 60, 0), (0, 38, 100), 1150, 1.6 * S1(t, 1.3), 4, t); cam.begin(c); F.sky(c, cam, t, m, 1.5); hy = cam.horizon(); r = random.Random(12)
    c.drawRect(skia.Rect(-500, hy, W + 500, H + 400), lgrad(0, hy, 0, H, ['#7F8E80', '#5D6E52', '#4A5B41'])); D = 1500 - 200 * lt
    for i in range(34): x = r.uniform(-1, 1) * 760; h = r.uniform(40, 150) * (1.5 - abs(x) / 900); p = cam.P(x, 0, D); s = cam.f / D; c.drawRect(skia.Rect(p[0] - 17 * s, p[1] - h * s, p[0] + 17 * s, p[1]), fill(mix('#5E6E74', '#8D9A98', r.random()))); c.drawRect(skia.Rect(p[0] - 17 * s, p[1] - h * s, p[0] + 17 * s, p[1]), stroke(2, '#3B474C'))
    for sx in (-1, 1): c.drawPath(_poly([cam.P(sx * 150, 0, 40)[:2], cam.P(sx * 190, 150, 260)[:2], cam.P(sx * 420, 170, 600)[:2], cam.P(sx * 1300, 90, 1500)[:2], cam.P(sx * 2600, 0, 1500)[:2], cam.P(sx * 900, 0, 40)[:2]]), fill('#46584A')); 
    quad(c, cam, [(-16, 0, 60), (16, 0, 60), (26, 0, 1450), (-2, 0, 1450)], fill('#6D8288')); 
    for i in range(40):
        z = (r.uniform(0, 900) - 200 * lt) % 900 + 60; x = r.choice((-1, 1)) * r.uniform(26, 140); p = cam.P(x, 0, z); s = cam.f / z
        if z < 105: continue
        c.drawPath(_poly([(p[0] - 5 * s, p[1]), (p[0], p[1] - 17 * s), (p[0] + 5 * s, p[1])]), fill('#36503C')); c.drawPath(_poly([(p[0] - 5 * s, p[1]), (p[0], p[1] - 17 * s), (p[0] + 5 * s, p[1])]), stroke(max(1.5, .5 * s)))
    zb = 420 - 200 * lt
    if zb > 100: [rod(c, cam, (-60, y, zb), (60, y, zb), .8, '#9C9A8E') for y in (6, 9)]; [rod(c, cam, (x, 0, zb), (x, 9, zb), 1.2, '#9C9A8E') for x in (-40, -14, 14, 40)]
    for zf in np.arange(100 - (200 * lt) % 14, 100, 14): 
        if zf > 60: [rod(c, cam, (x, 0, zf), (x, 3, zf), .3, '#7A5B3C') for x in range(-60, 61, 12)]
    F_ = [cam.P(x, 13 + 5 * S1(t, 5, x * .06) + 3 * S1(t, 11, x * .17), 84 + 8 * S1(t, 3, x * .03)) for x in range(-150, 151, 6)]; p = skia.Path(); p.moveTo(-600, H + 500); [p.lineTo(q[0], q[1]) for q in F_]; p.lineTo(W + 600, H + 500); p.close(); c.drawPath(p, lgrad(0, 640, 0, H + 100, ['#A3A78E', '#6F7158', '#4E503C'])); c.drawPath(p, stroke(10))
    for i, q in enumerate(F_): c.drawCircle(q[0], q[1] + 8, 46 + 20 * S1(t, 12, i * 1.7), fill('#F1F3E8'))
    for i in range(26): x = (i * 173) % W + 40 * S1(t, 3, i); y = 760 + (i * 97 + t * 500) % 360; c.drawLine(x - 70, y + 8, x + 70, y, stroke(9, '#D4D7C2' if i % 2 else '#3E4030', 150))
    for i in range(7): x = (i * 331 + 120) % W; y = 690 + 34 * S1(t, 6, i) + (i % 3) * 60; c.save(); c.translate(x, y); c.rotate(60 * S1(t, 2, i) + i * 50); c.drawLine(-90, 0, 90, 0, stroke(26)); c.drawLine(-90, 0, 90, 0, stroke(14, '#6E4F35')); i % 2 and shape(c, _poly([(60, -40), (150, 0), (60, 40)]), '#3F5A45', 7); c.restore()
    c.restore(); spray(c, t, .8); rain(c, t, .7, .6); vignette(c, .8)


@shot(10)
def s10(c, t, u, lt):
    if t < 27.9: valley(c, t, u, lt)
    else:
        k = K(t, 27.9, 2.6); bokeh(c, t, '#5A6E7C', '#202A31'); z = .92 + .75 * ease(k); sx, sy = lerp(960, 760, ease(k)), lerp(600, 430, ease(k)); phone(c, t, sx, sy, z, lambda c: scr_map(c, t, .1 + .8 * k), -3, '#6FB4FF', drops=0); q = E(t, 28.5, .4) * (1 - E(t, 29.7, .3)); bighand(c, lerp(1500, sx + 150 * z + 70 * S1(t, 5) * q, q), lerp(1250, sy + 190 * z, q), 40, 3.4); vignette(c, 1.0)


@shot(11)
def s11(c, t, u, lt):
    a = E(t, 31.3, .4); go = E(t, 33.2, .7); pk = E(t, 30.6, .5); lk = (-.8 if t < 32.4 else .9 if t < 33.6 else .2, .1)
    def act(c): H2(c, 1130, 985, t, view='q', dir=-1 if t < 32.4 else 1, expr='scared' if t < 32.6 else 'determined', look=lk, blink=1 if 32.5 < t < 32.66 else blinkf(t), wh=((None), (lerp(80, 30, pk), lerp(60, 250, pk))) if t < 32.4 else None, over=lambda c: t < 31.05 and handheld(c, -40, -620 + 190 * pk, 1, 10))
    fl = .72 + .28 * (S1(t, 31) > -.4); ROOM(c, t, u, (1130, 560, 1.3, 1130, 450, 2.7), act, phone=False, power=fl if 31.8 < t < 32.3 or 33.9 < t < 34.1 else 1.0)
    if a > 0 and go < 1 and not VERTICAL: fade(c, .42 * a * (1 - go)); big_clock(c, t, 12.0 - max(0, t - 31.3) / 3600, a, go)


VERTICAL = False
def big_clock(c, t, h, a, go):
    """12:00:00 large in the middle, then it flies to its corner."""
    s = lerp(1.0 + .25 * (1 - a), .245, go); x, y = lerp(W / 2, W - 190, go), lerp(600, 107, go); c.save(); c.translate(x, y); c.scale(s, s); c.translate(-W / 2, -600); S.countdown(c, t, h, y=600 + 62 * (1), size=188, a=int(255 * a), big=True); c.restore()


# ================================================================== 2. getting ready, the broadcast
@shot(12)
def s12(c, t, u, lt):
    g = K(t, 35.66, 1.55); x = lerp(1260, 2190, g if g < .8 else .8 + .2 * E(g, .8, .2)); st = g < 1
    def act(c):
        if st: H2(c, x, 990, t, view='side', dir=1, lean=16 if g < .82 else -8, expr='determined', **walk(t * 13, 1.45))
        else: H2(c, x, 990, t, view='side', dir=1, lean=6, expr='determined', wh=((70, 150), (100, 150)), legs=((0, -40, 0), (0, 60, 0)))
        [c.save(), c.translate(1560 - 260 * g + 40 * S1(t, 6), 560 + 240 * g + 60 * S1(t, 4)), c.rotate(300 * g), c.drawRect(skia.Rect(-40, -28, 40, 28), fill('#F0EEE2')), c.drawRect(skia.Rect(-40, -28, 40, 28), stroke(6)), c.restore()]
    ROOM(c, t, 0, (x + 60, 600, 1.4), act, phone=False, curtain=1.2, shake=3)


CNT = [('bottled', 'bottle', 420), ('canned', 'can', 860), ('flashlight', 'flashlight', 1300)]
def counter(c, t, z=1.0):
    bokeh(c, t, '#8B8A78', '#3B433F', 1.0); c.drawRect(skia.Rect(-900, 760, W + 900, H + 400), lgrad(0, 760, 0, H, ['#D3CDBB', '#A39D8B'])); c.drawLine(-900, 760, W + 900, 760, stroke(10)); c.drawRect(skia.Rect(-900, 1010, W + 900, H + 400), fill('#5E7268')); c.drawLine(-900, 1010, W + 900, 1010, stroke(10))


def grab(c, t, t0, kind, x, y, s, dx=520, n=1):
    """The hand comes in on the word, takes the object by its middle, and carries it off to the bag."""
    k = E(t, t0 - .18, .22); g = E(t, t0 + .2, .5); X, Y = lerp(x, x + dx, g), y - 150 * math.sin(math.pi * g) * .9
    for i in range(n - 1, 0, -1): thing(c, kind, x - i * 120 * s, y, s, .8, t)
    if kind == 'flashlight': torch(c, X, Y - 60, 0 - 20 * g, 1.6 * s / 1.6)
    else: thing(c, kind, X, Y, s, .8, t)
    hy = Y - (95 * s if kind == 'bottle' else 54 * s if kind == 'can' else 60); bighand(c, lerp(X + 900, X + (10 if kind != 'flashlight' else -20), k), lerp(hy - 260, hy, k), -26, 3.1)


@shot(13)
def s13(c, t, u, lt):
    b, ca, fl, bp_ = wt(13, 'bottled'), wt(13, 'canned'), wt(13, 'flashlight'), wt(13, 'backpack')
    c.save()
    if t < bp_ - .12:
        j = 0 if t < ca - .14 else 1 if t < fl - .14 else 2; T0 = (b, ca, fl)[j]; z = 1.12 + .10 * K(t, T0 - .2, 1.2); c.translate(W / 2, 640); c.scale(z, z); c.translate(-W / 2, -640); counter(c, t)
        if j == 0: grab(c, t, b, 'bottle', 880, 960, 2.5, n=2)
        elif j == 1: thing(c, 'can', 1130, 960, 2.7); grab(c, t, ca, 'can', 860, 960, 2.7, n=2)
        else: grab(c, t, fl, 'flashlight', 900, 960, 2.4)
        light(c, '#D9D0BA', [(900, 300, 1500, '#FFE6B4', .8)], (-50, -50, W + 50, H + 50))
        c.restore(); vignette(c, .8); return
    k = E(t, bp_ - .1, .3); op = E(t, bp_ + .22, .22); z = lerp(1.7, 1.12, E(t, bp_ + .1, .8)); y0 = lerp(520, 620, 1)
    c.restore()
    def act(c): H2(c, 2330, 965, t, view='front', expr='focused' if t < 41.9 else 'determined', look=(0, .9 if t < 41.9 else 0), hands=((40, 150 - 20 * S1(t, 14)), (-40, 150 + 20 * S1(t, 14))))
    def fr(c):
        c.drawRect(skia.Rect(1994, 640, 2676, 676), fill('#C9C4B4')); c.drawRect(skia.Rect(1994, 640, 2676, 676), stroke(6)); c.drawRect(skia.Rect(2010, 676, 2660, 960), fill('#5E7268')); c.drawRect(skia.Rect(2010, 676, 2660, 960), stroke(6))
        for i, (kd, x0, s) in enumerate((('bottle', 2140, .62), ('bottle', 2185, .62), ('can', 2480, .6), ('can', 2530, .6), ('can', 2580, .6))): g = K(t, bp_ + .4 + i * .13, .22); g < 1 and thing(c, kd, lerp(x0, 2330, g), 642 - 170 * math.sin(math.pi * min(1, g)) * (g > 0) - 90 * g, s, .8)
        g = K(t, bp_ + 1.05, .25); bagprop(c, 2330, 644 - 330 * (1 - k), 1.05, 0, op if t < 42.2 else 1 - E(t, 42.2, .2)); torch(c, lerp(2230, 2384, g), lerp(630, 590, g), -90 * g, .52)
    ROOM(c, t, 0, (2330, lerp(540, 520, u), z), act, front=fr, phone=False, bag=False, shake=0)


@shot(14)
def s14(c, t, u, lt):
    off = 43.05 < t < 43.55; r = E(t, 42.55, .3); d = t > 43.6; pw = 0.0 if off else (.55 if 44.55 < t < 44.63 or 44.74 < t < 44.8 else 1.0); lk = (0.6, 0) if t < 43.5 else (-.7, -.8)
    ROOM(c, t, u, (2560, 540, 1.75, 2430, 420, 1.75), lambda c: H2(c, 2610, 985, t, view='q', dir=1 if t < 43.9 else -1, expr='worried' if t < 44.0 else 'relief' if 44.1 < t < 45 else 'calm', look=lk, blink=0, wh=((None), (lerp(40, 170, r), lerp(240, -20 + 12 * (43.0 < t < 43.55), r))) if t < 43.9 else None), phone=False, bag=False, power=1.0, kit=pw, switch=0 if off else 1, amb=AMB['off'] if off else AMB['late'], curtain=1.0)


TVAMB = '#5E6E80'
def tvglow(t, cl='#FF5A4A', k=.9): return [(1640, 540, 1000, cl, k * (.8 + .2 * S1(t, 17)))]


@shot(15)
def s15(c, t, u, lt):
    on = wt(15, 'television') + .1; tv = (lambda c: tv_static(c, t)) if on < t < on + .4 else (lambda c: tv_emergency(c, t)) if t > on else None
    if t < 47.15: ROOM(c, t, u, (1500, 560, 1.35, 1520, 540, 1.6), lambda c: H2(c, 1290, 985, t, view='q', dir=1, expr='focused', look=(.8, 0), wh=(None, (170, 70)), over=lambda c: (c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(122, -660, 204, -632), 8, 8), fill('#26292C')), c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(122, -660, 204, -632), 8, 8), stroke(5)))), tv=tv, phone=False, bag=False, amb=AMB['late'], lamps=tvglow(t) if t > on else ())
    else: tvshot(c, t, u, lambda c: (tv_emergency(c, t), int(t * 10) % 7 == 0 and tv_static(c, t, .35)), 1.0, hx=310)


def tvshot(c, t, u, scr, z=1.0, hx=None, expr='focused', edge=True, z1=None, **kw):
    """The screen fills the frame, he is a dark edge at the left."""
    z = lerp(z, z1 or z * 1.06, ease(u)); c.save(); c.translate(W / 2, H / 2); c.scale(z, z); c.translate(-W / 2, -H / 2); c.drawRect(skia.Rect(-400, -300, W + 400, H + 300), fill('#1C2429')); r = skia.RRect.MakeRectXY(skia.Rect(330, 110, 1770, 930), 26, 26); c.drawRRect(r, fill('#101315')); c.drawRRect(r, stroke(12)); c.save(); c.clipRect(skia.Rect(372, 150, 1728, 890)); c.translate(372, 150); c.scale(1356 / W, 740 / H); scr(c); [c.drawLine(0, y, W, y, stroke(2, '#000000', 40)) for y in range(0, H, 9)]; c.restore(); c.drawRect(skia.Rect(372, 150, 1728, 890), stroke(8)); c.drawRect(skia.Rect(900, 930, 1200, 1000), fill('#101315')); c.drawRect(skia.Rect(-400, 990, W + 400, H + 300), fill('#3A2D23')); c.drawLine(-400, 990, W + 400, 990, stroke(10)); c.restore()
    if hx is not None: c.save(); H2(c, hx, 1420, t, s=1.15, view='back', expr=expr, **kw); c.restore(); c.save(); c.clipRect(skia.Rect(0, 0, hx + 420, H)); c.drawRect(skia.Rect(0, 0, hx + 420, H), lgrad(0, 0, hx + 420, 0, [('#05080A', 150), ('#05080A', 0)])); c.restore()
    vignette(c, 1.0)


@shot(16)
def s16(c, t, u, lt):
    k = K(t, 49.3, 3.0); fl = PULSE(t, 51.0, .12) if t > 51.0 else 0
    tvshot(c, t, u, lambda c: tv_map(c, t, k), 1.0, hx=lerp(150, 210, E(t, 49.6, .5)), z1=1.22, bob=10 * E(t, 49.6, .25) * (1 - E(t, 49.85, .25))); flash(c, .3 * fl, '#CFE0FF')


@shot(17)
def s17(c, t, u, lt):
    up = E(t, 53.4, .7)
    if t < 53.45: tvshot(c, t, u, lambda c: tv_up(c, t), 1.08)
    else: ROOM(c, t, u, (1300, 600, 2.1, 1300, 440, 2.4), lambda c: H2(c, 1290, 985, t, view='q', dir=1, expr='surprised', blink=0, look=(.2, .4 - 1.6 * up), head_tilt=-16 * up), phone=False, bag=False, tv=lambda c: tv_up(c, t), amb=AMB['late'], lamps=tvglow(t), after=lambda c: [c.drawCircle(1100 + i * 37, 30 + (t * 130 + i * 91) % 620, 4 + i % 3 * 2, fill('#D9D4C4', 190)) for i in range(12)], shake=4 * PULSE(t, 53.7, .4) * (t > 53.7))


@shot(18)
def s18(c, t, u, lt):
    cut = wt(18, 'cuts'); st = t > cut - .55
    if t < 57.9:
        def scr(c):
            if t > cut + .1: tv_off(c, t, cut + .1); refl(c, t, K(t, cut + .5, .5))
            else: tv_lift(c, t); st and tv_static(c, t, K(t, cut - .55, .6))
        tvshot(c, t, u, scr, 1.02, z1=1.12)
    else:
        r = E(t, 58.1, .5); ROOM(c, t, u, (1420, 520, 1.7, 1440, 500, 2.0), lambda c: H2(c, 1290, 985, t, view='q', dir=1, lean=12 * r, expr='scared', blink=0, look=(.8, .1), wh=(None, (lerp(20, 210, r), lerp(260, 20, r)))), phone=False, bag=False, amb=AMB['late'], tv=lambda c: tv_off(c, t, cut))


def refl(c, t, a):
    if a > 0: c.saveLayerAlpha(None, int(70 * a)); H2(c, 960, 1500, t, s=1.35, view='front', expr='scared', blink=0); c.restore()


# ================================================================== 3. corridor, stairs, lobby
@shot(19)
def s19(c, t, u, lt):
    o = E(t, 59.55, .5); p = E(t, 60.4, .5); fl = 1.0 if S1(t, 23) + S1(t, 37) > -.6 else .25; X = -20
    def act(c):
        q = skia.Rect(-20, 240, 260, 900); c.drawRect(q, fill('#E9C98A')); c.drawRect(q, stroke(12)); c.save(); c.clipRect(skia.Rect(-20, 200, 460, 990)); H2(c, lerp(70, 190, p), 965, t, view='q', dir=1, lean=10 * p, expr='worried', look=(.9, 0), blink=0, wh=(None, (lerp(-10, -90, p), 200))); c.restore(); dw = 280 * (1 - .82 * o); d = _poly([(-20, 240), (-20 + dw, 240 - 22 * o), (-20 + dw, 900 + 26 * o), (-20, 900)]); shape(c, d, '#80583A', 8); bagprop(c, 330, lerp(780, 962, E(t, 60.0, .25)), .95) if t > 59.95 else None
        x = 700 + 300 * (lt * .5 % 1) + 20 * S1(t, 5); c.save(); c.translate(x, 940); c.rotate(8 * S1(t, 6)); c.drawRect(skia.Rect(-34, -6, 34, 6), fill('#F0EEE2')); c.drawRect(skia.Rect(-34, -6, 34, 6), stroke(4)); c.restore()
    CORR(c, t, u, (560, 560, .95, 420, 560, 1.25), act, flick=fl)


@shot(20)
def s20(c, t, u, lt):
    pr = lambda a: math.sin(math.pi * K(t, a, .2)) if a < t < a + .2 else 0; b = max(pr(61.95), pr(62.3))
    if t < 62.75: CORR(c, t, u, (1170, 470, 2.0, 1180, 460, 2.3), lambda c: H2(c, 1400, 985, t, view='q', dir=-1, expr='focused', look=(-.8, .2), blink=0, wh=((-190 - 14 * b, -10), None)), lamps=() if False else None or (), flick=1.0) if False else CORR(c, t, u, (1170, 470, 2.0, 1180, 460, 2.3), lambda c: H2(c, 1400, 985, t, view='q', dir=-1, expr='focused', look=(-.8, .2), blink=0, wh=((-190 - 14 * b, -10), None)))
    else:   # from inside the shaft: his face in the gap, water and cable in front
        c.save(); C2(c, t, u, (960, 500, 1.1, 960, 480, 1.3)); c.drawRect(skia.Rect(-900, -700, 3300, 1700), fill('#C9C29A')); H2(c, 960, 1180, t, s=.95, view='front', expr='worried' if t < 63.3 else 'sad', look=(.4 * S1(t, 3), .8), blink=0, lean=0); [c.drawRect(skia.Rect(a, -700, b_, 1700), fill('#3E464A')) or c.drawRect(skia.Rect(a, -700, b_, 1700), stroke(16)) or [c.drawLine(a + 60, y, b_ - 60, y, stroke(6, '#2F3639')) for y in range(-600, 1600, 180)] for a, b_ in ((-900, 740), (1180, 3300))]
        x = 900 + 10 * S1(t, 9); c.drawLine(x, -700, x, 1700, stroke(26)); c.drawLine(x, -700, x, 1700, stroke(13, '#7E878A')); [c.drawLine(760 + (i * 97) % 420, (t * 1900 + i * 260) % 1900 - 500, 758 + (i * 97) % 420, (t * 1900 + i * 260) % 1900 - 380, stroke(7, '#CFE4EA', 210)) for i in range(11)]; light(c, '#9A6E62', [(960, 470, 700, '#FFD9C0', .9)], (-900, -700, 3300, 1700)); c.restore(); vignette(c, 1.1)


@shot(21)
def s21(c, t, u, lt):
    g = K(t, 64.35, 1.75); x = lerp(300, 1690, g); on = t > 64.9; dr = E(t, 65.9, .25); fl = 1.0 if S1(t, 27) > -.7 else .4
    def act(c):
        if t < 64.35: H2(c, 200, 975, t, view='side', dir=1, lean=34, expr='determined', wh=((110, 200), (120, 200)), pack=False, crouch=30); bagprop(c, 330, 962 - 40 * E(t, 64.1, .2), .95)
        else:
            H2(c, x, 985, t, view='back' if g > .97 else 'side', dir=1, lean=15, expr='determined', pack=on, **{**walk(t * 13, 1.4), **(dict(wh=(None, (180, 10))) if dr > 0 else {})}, over=None if on else (lambda c: bagprop(c, -70, -470 - 60 * S1(t, 12), .98, 20 - 40 * K(t, 64.35, .5))))
    CORR(c, t, 0, (min(x + 120, 1560), 590, 1.35), act, shake=6, flick=fl, sdoor=dr)


@shot(22)
def s22(c, t, u, lt):
    n = 5 - min(4, int(u * 5)); q = u * 5 % 1; a = ease(q)
    if True:
        num = str(n); x = lerp(1560, 420, q); c.save(); C2(c, t, 0, (x - 40, ramp_y(x) - 330, 1.25), 6, 4 * S1(t, 2.4)); stairs(c, t, num, cl=mix('#7A8A82', '#4C5C54', u)); H2(c, x, ramp_y(x) + 6, t, view='side', dir=-1, lean=8, expr='determined', wh=((-20 + 80 * S1(t, 12), 190), (-130, 60)), **{k_: v for k_, v in walk(t * 14, 1.05).items() if k_ != 'swing'}); rail(c); light(c, mix('#8FB0A4', '#4F6E68', u), [(x, ramp_y(x) - 500, 900, '#DDF2E4', .5)], (-900, -900, 3300, 1800)); c.restore(); vignette(c, 1.0); fade(c, .55 * max(0, 1 - q * 9, (q - .9) * 9) * (u < .97))


@shot(23)
def s23(c, t, u, lt):
    s = E(t, 68.36, .3); LOB(c, t, u, (1500, 560, .92, 760, 560, 1.25), .32 + .1 * u, lambda c: None, crack=.6 + .4 * u, items=True, rush=1.6, after=lambda c: (H2(c, 1900, 1330, t, s=1.12, view='back', hands=((-150, 60), None), bob=8 * (1 - s)), splash(c, 330, 720, (t * 1.6) % 1, 1.3, 12, int(t * 1.6))))


@shot(24)
def s24(c, t, u, lt):
    sp = 72.0 < t < 72.45; lamp = 0 if t > 72.4 else 1
    LOB(c, t, u, (960, 520, .74, 1000, 540, .8), .45 + .05 * u, lamp=lamp, spark=sp, rush=.9, rot=-3, back=lambda c: H2(c, 1955, 965 - 62, t, view='q', dir=-1, expr='surprised', blink=0, look=(-.8, .2), wh=((-120, 90), None)), amb='#86A096' if lamp else '#6B8580', lamps=[(970, 190, 500, '#FFE27A', 1.0 * sp)])


@shot(25)
def s25(c, t, u, lt):
    k = E(t, 73.75, .5); z = 2.2; y1 = 903; c.save(); C2(c, t, u, (2010, 840, 2.4, 2060, 560, 2.0)); lobby(c, t, .5, lamp=0)
    st = 46 * math.sin(math.pi * k); H2(c, 1990 + 60 * k, 903 - 62 * k, t, view='q', dir=-1, expr='scared', blink=0, look=(-.7, .5), wh=(None, (-140 + 60 * k, 70)), legs=((0, 40 * (1 - k), 0), (0, -40 * (1 - k), st))); wl = .22 + .1 * u; lobby_water(c, t, wl, False, .6); ring(c, 1960, 965 - wl * 354, 130, t); c.drawLine(1860, 690, 2900, 156, stroke(28)); c.drawLine(1860, 690, 2900, 156, stroke(15, '#A84A34')); [c.drawLine(1870 + i * 120, 690 - i * 62, 1870 + i * 120, 950 - i * 62, stroke(12)) for i in range(8)]; light(c, '#8FA39A', [(1500, 700, 900, '#D3DEDC', .7)], (-900, -700, 3300, 1700)); [c.drawPath(_poly([(1900 + i * 40, 850 - i * 20 + 8 * S1(t, 5, i)), (1940 + i * 40, 835 - i * 20, 1980 + i * 40, 850 - i * 20 + 8 * S1(t, 5, i))], False), plus(stroke(5, '#CFE0C8', 90))) for i in range(5)]; c.restore(); vignette(c, 1.0)


@shot(26)
def s26(c, t, u, lt):
    hit = 75.35; k = E(t, 74.64, hit - 74.64); wv = K(t, hit + .1, 1.1); p = PULSE(t, hit, .3) if t > hit else 0; tr = t > 76.6
    def cr(c): x = lerp(-900, -230, k); c.save(); c.translate(x, 640); c.rotate(-5 + 3 * S1(t, 3)); S.parked_car(c, 0, 60, 1, '#A8473A', 1.9); c.restore(); t < 76.5 and glow(c, x + 270, 610, 460, '#FFF0C8', 220)
    LOB(c, t, u, (600, 560, .95, 900, 560, .85) if t < 76.3 else (1100, 560, .85, 1300, 560, .95), .6 + .1 * u, car=cr, crack=1.0 if t > hit else .8, lamp=0, wave=wv, rush=1.4, shake=16 * p, rot=2 * p, back=lambda c: H2(c, 1960, 965 - 124, t, view='q' if not tr else 'side', dir=-1 if not tr else 1, expr='scared', blink=0, wh=((-60, -70), (-40, -60)) if hit < t < 76.6 else None, lean=-8 * (hit < t < 76.6), **(walk(t * 11, 1) if tr else {})),
        after=lambda c: ([(c.save(), c.translate(60 + 620 * q * r_, 430 + 90 * i % 300 + 520 * q * q - 160 * q), c.rotate(500 * q * r_ + i * 40), shape(c, _poly([(-26, 16), (0, -30), (26, 14)]), '#DDEBEA', 5), c.restore()) for i, r_ in enumerate((.3, .6, 1.0, .8, .45, .9, .2, .7)) for q in [K(t, hit, .9)] if 0 < q < 1], splash(c, 300, 700, K(t, hit, .9), 2.6, 24), glow(c, lerp(200, 1500, K(t, 75.0, 1.2)), 620, 500, '#FFF0C8', 90 * (t < 76.4))))


@shot(27)
def s27(c, t, u, lt):
    x = lerp(500, 1650, u); y = ramp_y(x); STAIR(c, t, 0, (x + 60, y - 260, 1.3 + .5 * u), lambda c: (H2(c, x, y + 4, t, view='side', dir=1, lean=20, expr='scared', wh=((170, 20 + 60 * S1(t, 12)), (150, 60 - 50 * S1(t, 12))), **{k: v for k, v in walk(t * 13, 1.25).items() if k != 'swing'}), [c.drawOval(skia.Rect(q - 34, ramp_y(q) - 6, q + 34, ramp_y(q) + 8), fill('#2B3834', 150)) for q in range(420, int(x), 128)]), num='2', amb='#6E9488', shake=6, lamps=[(x + 200, y - 700, 1000, '#DDF2E4', .6)], after=lambda c: splash(c, x - 60, y, (t * 4.1) % 1, .5, 6, int(t * 4.1)))


@shot(28)
def s28(c, t, u, lt):
    a = lt * 1.05; sz = 900 / (1 + .62 * (1.15)); r = sz * .82
    def act(c):
        ang = -.6 + 1.5 * u; x, y = r * math.cos(ang) * .95, r * .72 * math.sin(ang) * .9; c.save(); c.translate(x, y); c.rotate(math.degrees(ang) + 100); topman(c, t, 1.15); c.restore()
    shaft(c, t, 3.6 - 1.2 * ease(u), '#7FA396', spin=-14 + 22 * u, zoom=1.05, act=act, shake=2)


def topman(c, t, s=1.0, look=True):
    """The hero from straight above: shoulders, pack, head, moving arms and feet; facing -y."""
    c.save(); c.scale(s, s); q = S1(t, 12)
    for sx in (-1, 1): c.drawOval(skia.Rect(sx * 26 - 20, -34 + 40 * q * sx - 34, sx * 26 + 20, 34 + 40 * q * sx - 14), fill(C.SHOE)); c.drawOval(skia.Rect(sx * 26 - 20, -34 + 40 * q * sx - 34, sx * 26 + 20, 34 + 40 * q * sx - 14), stroke(7))
    for sx in (-1, 1): y = -46 - 34 * q * sx; c.drawLine(sx * 64, 0, sx * 78, y, stroke(46)); c.drawLine(sx * 64, 0, sx * 78, y, stroke(31, C.OLIVE)); c.drawCircle(sx * 78, y - 22, 19, fill(C.WHITE)); c.drawCircle(sx * 78, y - 22, 19, stroke(6))
    rr = skia.RRect.MakeRectXY(skia.Rect(-84, -34, 84, 36), 34, 34); c.drawRRect(rr, fill(C.OLIVE)); c.drawRRect(rr, stroke(8)); rr = skia.RRect.MakeRectXY(skia.Rect(-54, 14, 54, 84), 20, 20); c.drawRRect(rr, fill(C.PACK)); c.drawRRect(rr, stroke(8)); c.drawCircle(0, -14, 56, fill(C.WHITE)); c.drawCircle(0, -14, 56, stroke(8)); c.restore()


@shot(29)
def s29(c, t, u, lt):
    g = K(t, 82.0, 1.0); x = lerp(2900, 1060, ease(g)); h = E(t, 82.95, .3)
    def act(c):
        if g < 1: H2(c, x, 985, t, view='side', dir=-1, lean=14, expr='scared', **walk(t * 13, 1.3))
        else: H2(c, 1060, 985, t, view='back', hands=((lerp(-40, -120, h), lerp(260, -90, h)), (lerp(40, 120, h), lerp(260, -90, h))), bob=8 * S1(t, 7), lean=0)
        [c.drawLine(840 + i * 60, 676, 838 + i * 60 + 4 * S1(t, 4, i), 760 + 40 * (i % 3), stroke(6, '#A9CDD8', 190)) for i in range(7)]; c.drawOval(skia.Rect(1190, 940, 1300, 966), fill('#6FA3BC', 150)); c.save(); c.translate(1250, 950); c.rotate(86); shape(c, _poly([(-24, 0), (-28, -60), (28, -60), (24, 0)]), '#E4E4DC', 6); c.restore()
    ROOM(c, t, 0, (max(1060, x - 60), lerp(560, 480, ease(g)), lerp(1.2, 1.9, ease(g))), act, phone=False, bag=False, amb=AMB['late'], power=.85, curtain=1.1, shake=3 + 3 * S1(t, 11), winm='storm', door=1 - .5 * u)


@shot(30)
def s30(c, t, u, lt):
    L = level(t); f = lerp(-46, 44, u); lit = lambda b, j, q: (j == -1 and (b.x0 + q * (b.x1 - b.x0)) > f) or (j > 0 and F.daylight(b, j, q) and (b.x0 + b.x1) / 2 > f - 14)
    def wv(c, k): 
        from .ep03c import wave_wall
        quad(c, k, [(f - 60, L + .4, 15.5), (f - 2.6, L + .5, 15.5), (f - 2.6, L + .5, 32.2), (f - 60, L + .4, 32.2)], fill('#7D7D62', 120)); wave_wall(c, k, t, f, 1.7, (13.6, 32.4), 1.5, 34, 1, 0)
    def trees(c, k): [tree(c, k, x, 29.8, L, t, 30 * E(t, 83.94 + (x + 46) / 90 * 2.7 - .1, .5)) for x in (-24, -8, 8, 24)]
    def aw(c, k):
        for x in (-16, 0, 16):
            q = K(t, 83.94 + (x + 46) / 90 * 2.7, 1.4)
            if q > 0: obox(c, k, (x + 9 * q, 3 + .8 * math.sin(q * 3), 28 - 3 * q), (4, .12, 1.8), 40 * q, 80 * q, 50 * q, '#B2402E' if x else '#2E7D5B'); 
    OUT(c, t, u, ((-15, 12, 7, -6, 3, 34, 1050), (6, 11, 7, 14, 3, 34, 1050)), 'storm', show_roof=False, lit=lit, rn=.7, wind=.6, deb=6, act=[(30, trees), (28, aw), (17, wv)], after=lambda c, k: [glow(c, *k.P(f - 3 - 5 * i, 2.8, 31.5)[:2], 60, '#BFE0FF', 255 * (S1(t, 50, i) > .3)) for i in range(2)], sea_speed=3.2)


def tree(c, k, x, z, L, t, bend):
    p = k.P(x, 0, z); s = k.f / p[2]; yl = k.P(x, L, z)[1]; c.save(); c.clipRect(skia.Rect(-3000, -3000, 5000, yl)); c.translate(p[0], p[1]); c.rotate(bend + 4 * S1(t, 3, x)); c.scale(s, s); c.drawLine(0, 0, 0, -4.4, stroke(.42)); c.drawLine(0, 0, 0, -4.4, stroke(.24, '#5B4634')); [(c.drawCircle(a, b, r, fill('#4F6B4A')), c.drawCircle(a, b, r, stroke(.1))) for a, b, r in ((-.9, -4.6, 1.1), (.9, -4.7, 1.1), (0, -5.6, 1.3))]; c.drawCircle(.1, -4.9, 1.2, fill('#58764F')); c.restore()


@shot(31)
def s31(c, t, u, lt):
    L = level(t); hit = wt(31, 'crashes') + .15; k = ease(K(t, 86.64, hit - 86.64)); X = lerp(-9, 1.7, k) + .6 * K(t, hit, 1.2); z = lerp(23.5, 21.3, k); fall = E(t, hit, 1.0) ** 1.6; p = PULSE(t, hit, .3) if t > hit else 0
    OUT(c, t, u, ((1.6, L + .75, 15.6, .4, L + 1.0, 22, 1000), (2.4, L + .9, 15.9, 3.0, L + 1.2, 22, 1000)), 'storm', show_roof=False, rn=.75, wind=.6, deb=5, shake=26 * p, roll=5 * p, lit=lambda b, j, q: j > 0 and F.daylight(b, j, q), act=[(22.6, lambda c, q: traffic(c, q, 4.0, 22, L, t, fall, red=(S1(t, 11) > 0) if fall < .85 else 0)), (21, lambda c, q: car(c, q, X, z, L, t, '#D8A23A', -24 + 40 * k, -4 * p * 3, haz=True))], after=lambda c, q: (splash(c, *q.P(3.6, L + .6, 21)[:2], K(t, hit, .8), 2.2, 22), splash(c, *q.P(8.4, L + .1, 22)[:2], K(t, hit + .85, .8), 1.8, 18, 5), glow(c, *q.P(4 + 5 * fall, L + 1.2, 22)[:2], 300, '#9FD0FF', 255 * (hit + .1 < t < hit + .5) * (S1(t, 70) > 0))), sea_speed=2.8)


# ================================================================== 4. the blackout and the way up
@shot(32)
def s32(c, t, u, lt):
    o = wt(32, 'out') + .05; f = 1.0 if t < o - .5 else (0.2 if S1(t, 40) > 0 else 1) if t < o else 0.0
    ROOM(c, t, u, (1120, 520, 1.45, 1120, 480, 1.8), lambda c: H2(c, 1060, 985, t, view='q', dir=1 if t > o - .3 else -1, expr='worried' if t < o else 'surprised', blink=0, look=(.9, -.2) if t > o - .3 else (-.6, 0)), phone=False, bag=False, power=.85 * f, amb=mix(AMB['off'], AMB['late'], f * .8), winm='storm', curtain=.9)


@shot(33)
def s33(c, t, u, lt):
    seq = lambda j: 90.62 + j * .16
    def lit(b, j, q):
        if b.seed == 77: return (j == 4 and q == W5[5] and t < 92.2) or ((q * 5.3) % 1 < .6 and t < seq(j))
        return False
    OUT(c, t, u, ((-10, 7, -23, 0, 11.5, 0, 1100), (-14, 8, -33, 0, 11.5, 0, 1100)), 'dark', lit=lit, rn=.8, wind=.75, deb=6, after=lambda c, k: t < 92.2 and in_window(c, k, t, .5), spr=.3); flash(c, .35 * PULSE(t, 92.35, .1) * (t > 92.35)); 


def dark_room(c, t, u, k, act, lamps, after=None, **kw): ROOM(c, t, u, k, act, power=0.0, amb=AMB['black'], lamps=lamps, after=after, phone=False, bag=False, winm='dark', **kw)


@shot(34)
def s34(c, t, u, lt):
    on = wt(34, 'flashlight') - .1; k = E(t, on, .05); r = E(t, 93.0, .35); sw = E(t, 94.1, .4); x, y = 2560 + 90, 985 - 560 + 30
    ang = lerp(-60, 4, sw); hx, hy = 2560 + (62 + lerp(20, 130, r)) * .62, 985 - (694 - 90) * .62
    dark_room(c, t, u, (2570, 520, 2.3, 2640, 520, 1.9), lambda c: H2(c, 2560, 985, t, view='q', dir=1, expr='worried', blink=0, look=(.5, .2 * (1 - sw)), wh=(None, (lerp(-60, 110, r), lerp(150, 96, r))), over=lambda c: torch(c, lerp(0, 86, r), -596, ang, .95) if r > .2 else None), [(2590, 470, 420, '#FFF0CC', k), (2590 + 700 * sw, 560, 700, '#FFF0CC', k * sw)], after=lambda c: k > 0 and (beam(c, 2560 + 130 * .62 + 40, 985 - 600 * .62, ang, 900, 210, .8 * k), [c.drawCircle(2640 + (i * 71) % 600, 480 + (i * 43) % 240 + 10 * S1(t, 1.5, i), 3.5, fill('#FFF6DA', 170)) for i in range(14)]), curtain=.7)


@shot(35)
def s35(c, t, u, lt):
    m = E(t, 94.75, .45); a = lerp(-2, -24, m); STAIR(c, t, u, (960, 470, 1.15, 1120, 400, 1.6), None, num='5', sign=(1340, 260), railon=False, amb='#1E2A28', lamps=[(1340, lerp(520, 270, m), 330, '#FFF6DA', 1)], after=lambda c: (tinted(c, '#8E9A8E', lambda c: H2(c, 640, 1140, t, s=.86, view='back', hands=(None, (150, 30)), head_tilt=5 * math.sin(math.pi * K(t, 95.6, .35)))), beam(c, 780, 590, a, 900, 200, .9), torch(c, 770, 596, a, 1.0)), front=None)


def climb(c, t, u, x0, x1, num, z, rate=9.0, st=1.0, lean=12, expr='focused', amb='#26332F', shake=0, after=None, ang=-22, tir=0.0, **kw):
    x = lerp(x0, x1, u); y = ramp_y(x); w = {k: v for k, v in walk(t * rate, st).items() if k != 'swing'}; fx, fy = x + (62 * 0 + 175) * .62, y - (604) * .62
    STAIR(c, t, 0, (x + 120, y - 330, z), lambda c: H2(c, x, y + 4, t, view='side', dir=1, lean=lean, expr=expr, wh=((150, 20), (150, 80)), over=None, **w), num=num, amb=amb, lamps=[(x + 420, y - 470, 520, '#FFF0CC', 1), (x + 80, y - 420, 330, '#FFF0CC', .5)], shake=shake, after=lambda c: (torch(c, x + 116, y - 378, ang + 3 * S1(t, rate), .6), beam(c, x + 180, y - 402, ang + 3 * S1(t, rate), 1000, 220, .9), after and after(c)), **kw)


@shot(36)
def s36(c, t, u, lt): climb(c, t, u, 330, 960, '5', 1.25, 9.5)


@shot(37)
def s37(c, t, u, lt): climb(c, t, u, 420, 1120, '6', 1.35, 11, 1.15, after=lambda c: [c.drawCircle(700 + i * 160, (t * 700 + i * 210) % 900 - 100, 6, fill('#CFE4EA', 220)) for i in range(5)])


@shot(38)
def s38(c, t, u, lt): climb(c, t, u, 480, 900, '7', 1.6, 7.0, 1.0, 20, 'tired', '#1F2B28', crack=E(t, 99.8, .8))


@shot(39)
def s39(c, t, u, lt):
    x = lerp(1100, 1240, E(t, 100.94, .5)); y = ramp_y(x); up = E(t, 101.35, .5); dx = SX + SN * RUN + 330; dy = SY - SN * RISE
    STAIR(c, t, u, (x + 100, y - 380, 1.8, dx - 100, dy - 260, 1.45), lambda c: H2(c, x, y + 4, t, view='q', dir=1, expr='hopeful', look=(.7, -.6), blink=0, wh=((120, 60), (lerp(110, 140, up), lerp(100, 10, up))), bob=8 * S1(t, 5)), num='8', roofdoor=True, amb='#243230', lamps=[(dx + 150, dy - 330, 480, '#FFF0CC', up), (x + 60, y - 430, 360, '#FFF0CC', .6)], after=lambda c: (torch(c, x + 100, y - 420, -20 - 6 * up, .6), beam(c, x + 160, y - 445, lerp(-24, -20, up), 900, 230, .9), c.drawRect(skia.Rect(dx, dy - 9, dx + 300, dy), fill('#E9F2F2')), glow(c, dx + 150, dy, 220, '#CFE0E4', 150)))


def dust_fall(c, t, x, y, a=1.0, n=22, w=1200, seed=4):
    r = random.Random(seed)
    for i in range(n): X = x + r.uniform(-w / 2, w / 2); Y = y + (t * r.uniform(260, 620) + r.uniform(0, 900)) % 900; s = r.uniform(5, 20); c.save(); c.translate(X, Y); c.rotate(t * 200 + i * 40); c.drawRect(skia.Rect(-s, -s * .6, s, s * .6), fill('#B9B3A6', int(255 * a))); s > 9 and c.drawRect(skia.Rect(-s, -s * .6, s, s * .6), stroke(3, LINE, int(255 * a))); c.restore()


@shot(40)
def s40(c, t, u, lt):
    h = 103.5; p = PULSE(t, h, .9) if t > h else 0; g = E(t, h + .05, .3); x, y = 1200, ramp_y(1200); a = 70 + 40 * S1(t - h, 5) * PULSE(t, h, 1.2) if t > h else -20
    STAIR(c, t, u, (x + 40, y - 330, 1.3, x + 40, y - 330, 1.5), lambda c: H2(c, x + 16 * S1(t, 31) * p, y + 4, t, view='q', dir=1 if t < h + .7 else -1, lean=lerp(0, 18, g) * (1 - .5 * K(t, h + 1, .6)), crouch=60 * g, expr='focused' if t < h else 'scared', blink=0, look=(.6, -.3) if t < h else (0, .7), wh=((110, 40), (130, 90 - 60 * g)) if t < h else ((150, 60), (170, 80))), num='8', amb='#263431', lamps=[(x + 150 + 300 * math.cos(math.radians(a)), y - 380 + 300 * math.sin(math.radians(a)), 460, '#FFF0CC', 1), (x, y - 400, 300, '#FFF0CC', .4)], shake=30 * p, rot=-5 * p * S1(t, 4) - 3 * g, after=lambda c: (torch(c, x + 100, y - 330, a, .6), beam(c, x + 120, y - 310, a, 800, 210, .85), dust_fall(c, t, x, y - 900, min(1, p * 1.6)), [puff(c, x - 500 + 260 * i, y - 760, K(t, h + .1 * i, 1.8), 1.5, 8, i) for i in range(5)]))


@shot(41)
def s41(c, t, u, lt):
    c.drawRect(skia.Rect(0, 0, W, H), fill('#4A5651')); H2(c, 960, 1990, t, s=1.7, view='front', expr='scared', blink=0, look=(0, .9 * E(t, 105.85, .35)), bob=2 * S1(t, 1.6)); light(c, '#33423E', [(960, 1150, 760, '#FFF0CC', 1.0)], (-50, -50, W + 50, H + 50)); [c.drawCircle((i * 197) % W, (i * 131 + t * 60) % H, 4, fill('#FFF6DA', 120)) for i in range(20)]; vignette(c, 1.3)


@shot(42)
def s42(c, t, u, lt):
    h = wt(42, 'broken') - .1; k = K(t, h, .8); sh = 24 * PULSE(t, h, .5) * (t > h); c.save(); c.translate(W / 2 + sh * S1(t, 41), H / 2 + sh * S1(t, 47)); z = 1.05 + .12 * u; c.scale(z, z); c.translate(-W / 2, -H / 2)
    q = lambda x, y, d: (960 + x / d, 470 + y / d); fl = lambda p, cl: (c.drawPath(_poly(p), fill(cl)), c.drawPath(_poly(p), stroke(9)))     # one-point corridor
    A, B_ = .85, 5.0; fl([q(-900, 640, A), q(900, 640, A), q(900, 640, B_), q(-900, 640, B_)], '#5A5348'); fl([q(-900, -560, A), q(900, -560, A), q(900, -560, B_), q(-900, -560, B_)], '#8E9488'); fl([q(-900, -560, A), q(-900, 640, A), q(-900, 640, B_), q(-900, -560, B_)], '#7D8A80'); fl([q(900, -560, A), q(900, 640, A), q(900, 640, B_), q(900, -560, B_)], '#6E7A72'); fl([q(-900, -560, B_), q(900, -560, B_), q(900, 640, B_), q(-900, 640, B_)], '#4B5650')
    jets = []
    for d in (1.05, 1.6, 2.5):
        a, b = d, d * 1.32; w = [q(-900, -300, a), q(-900, 180, a), q(-900, 180, b), q(-900, -300, b)]; fl(w, '#C9D6D6' if k == 0 else '#6E7358')
        if k > 0: jets.append((d, w))
        w = [q(900, -330, a), q(900, 640, a), q(900, 640, b), q(900, -330, b)]; f = E(t, h + .35 + .1 * d, .4); d < 2 and f > 0 and fl(w, '#22282A'); 
        if d < 2: g = 1100 * f; ww = [(x - g * (1 if i in (0, 1) else .8) / d, y + 260 * f / d) for i, (x, y) in enumerate(w)]; fl(ww, '#80583A')
    y0 = lerp(900, 610, ease(k)); p = skia.Path(); p.moveTo(-300, 1500); [p.lineTo(x, y0 + 26 * S1(t, 8, x * .011) + 14 * S1(t, 13, x * .03)) for x in range(-300, 2300, 40)]; p.lineTo(2300, 1500); p.close()
    for d, w in jets[::-1]:      # each broken window throws one curved sheet of water into the corridor
        g_ = ease(min(1, k * 1.8)); (xa, ta), (_, ba) = w[0], w[1]; xb, tb = w[3][0], w[3][1]; Lx = (420 + 620 * g_) / d * g_; yl = lerp(ba, y0 + 20 + 60 / d, g_)
        cv = lambda f: ((lerp(xb, xa, f), lerp(tb, ba, f)), (lerp(xb, xa, f) + Lx * (.75 - .25 * f), lerp(tb, ba, f) + 10 / d), (lerp(xb, xa, f) + Lx * (1.05 - .45 * f), max(yl, lerp(tb, ba, f) + 30 / d)))
        A0, A1, A2 = cv(0); E0, E1, E2 = cv(1); sh_ = skia.Path(); sh_.moveTo(*A0); sh_.quadTo(*A1, *A2); sh_.lineTo(*E2); sh_.quadTo(*E1, *E0); sh_.close(); c.drawPath(sh_, lgrad(0, ta, 0, yl, ['#E4E8DA', '#A3A78C'])); c.drawPath(sh_, stroke(9 / d ** .5))
        for i in range(1, 7): G0, G1, G2 = cv(i / 7); l_ = skia.Path(); l_.moveTo(*G0); l_.quadTo(*G1, *G2); q_ = stroke((16 if i % 2 else 9) / d, '#F6F7EE' if i % 2 else '#7F8369', 200); q_.setPathEffect(skia.DashPathEffect.Make([170 / d, 60 / d], -t * 1500 / d + i * 70)); c.drawPath(l_, q_)
        for i in range(11): v = abs(S1(i, 2.399)); c.drawCircle(lerp(E2[0], A2[0], i / 10) + 14 * S1(t, 9, i), yl - 26 * v / d + 8 * S1(t, 12, i * 2), (26 + 40 * v) / d ** .7, fill('#F4F6EC'))
    if k > 0:
        c.drawPath(p, lgrad(0, y0, 0, 1100, ['#A9AB90', '#5D5F47'])); c.drawPath(p, stroke(10))
        for ly, cl in ((20, '#BFC4B0'), (0, '#F1F3E8')):
            for i in range(-2, 60): v = abs(S1(i, 2.399 + ly)); x_ = i * 34 + 16 * S1(t, 5, i); c.drawCircle(x_, y0 + ly + 26 * S1(t, 8, x_ * .011) + 14 * S1(t, 13, x_ * .03) + 8 * v, 12 + 32 * v * v + 4 * S1(t, 9, i), fill(cl))
    r = random.Random(7)
    if 0 < K(t, h, 1.3) < 1: g = K(t, h, 1.3); [(c.save(), c.translate(60 + 1900 * g * r.uniform(.3, 1), r.uniform(150, 700) + 500 * g * g), c.rotate(r.uniform(-400, 400) * g), shape(c, _poly([(-34, 20), (4, -40), (36, 18)]), '#E3F0F0', 6), c.restore()) for _ in range(22)]
    c.restore(); light(c, '#7E928C', [(200, 420, 1100, '#DDE8E6', .8)], (-50, -50, W + 50, H + 50)); vignette(c, 1.0)


@shot(43)
def s43(c, t, u, lt):
    a = 90 + 14 * S1(t, 2); shaft(c, t, 7.0 - 1.4 * ease(u), '#2C3B38', spin=10 * lt, zoom=1.0 + .1 * u, lamps=[(960 + 60 * S1(t, 2), 540, 520, '#FFF0CC', 1), (960, 540, 900, '#6E8C80', .5)], floors=8, after=lambda c: (H2(c, 1500, 1500, t, s=1.05, view='q', dir=-1, lean=30, expr='scared', look=(-.8, .8), blink=0, wh=((-170, 90), (-120, 120))), torch(c, 1140, 760, 200, 1.0), beam(c, 1080, 740, 204, 700, 230, .8)))


@shot(44)
def s44(c, t, u, lt):
    climb(c, t, u, 380, 1560, '8', 1.25, 14.5, 1.45, 22, 'scared', '#24322F', shake=9, ang=-14 + 16 * S1(t, 11), after=lambda c: [(c.save(), c.translate(200 + (i * 260 + lt * 700) % 1900, 900 - (i * 131 + t * 520) % 1100), c.rotate(t * 200 + i * 60), c.drawRect(skia.Rect(-22, -15, 22, 15), fill('#E9E6D8', 220)), c.drawRect(skia.Rect(-22, -15, 22, 15), stroke(4)), c.restore()) for i in range(7)])


# the steel door at the top: a landing of its own, door hinge at the right, he stands to the left
DX, DY = 1120, 965
def landing(c, t, u, k, act, bulge=0.0, shake=0.0, handle=0.0, open_=0.0, amb='#2C3A3A', lamps=(), after=None, rot=0.0, sh=0.0, slit=1.0, tint='#B9B79C'):
    c.save(); C2(c, t, u, k, sh, rot); c.drawRect(skia.Rect(-900, -700, 3300, 1700), fill('#6B7672')); [c.drawLine(-900, y, 3300, y, stroke(3, '#5E6864')) for y in range(-600, 960, 110)]; c.drawRect(skia.Rect(-900, DY, 3300, 1700), fill('#878C84')); c.drawLine(-900, DY, 3300, DY, stroke(9)); S.text(c, 'ROOF', 1270, 280, 60, '#E2DFCB'); steel_door(c, DX, DY, t, bulge, shake, open_, handle=handle)
    light(c, amb, list(lamps), (-900, -700, 3300, 1700)); a = 120 + 100 * slit
    if open_ < 1: [c.drawPath(_poly(p, False), plus(stroke(7 + 9 * slit * max(0, bulge), '#EAF4F4', int(min(255, a))))) for p in ([(DX, DY - 620), (DX, DY)], [(DX, DY - 620), (DX + 300, DY - 620), (DX + 300, DY)], [(DX, DY), (DX + 300, DY)])]; glow(c, DX + 150, DY, 260, '#CFE0E4', 70 * slit)
    act and tinted(c, tint, act)
    if after: after(c)
    c.restore(); vignette(c, 1.0)


def swing_torch(c, t, x, y, k=1.0, cl=1.0): a = 90 + 26 * S1(t, 4.2) * k; tx, ty = x + 24 * math.cos(math.radians(a)), y + 60; c.drawLine(x, y, tx, ty, stroke(6)); torch(c, tx, ty + 30, a, .55); beam(c, tx, ty + 90, a, 420, 150, .8 * cl); return a


@shot(45)
def s45(c, t, u, lt):
    g = E(t, 112.78, .45); x = lerp(760, 1035, g); pl = K(t, wt(45, 'pull') - .15, .25); q = pl * (1 + .35 * S1(t, 16)); hy = DY - 300
    landing(c, t, u, (1130, 640, 2.0, 1130, 610, 1.4), lambda c: H2(c, x, DY + 22, t, view='side', dir=1, lean=-16 * q if g > .95 else 14, crouch=26 * q, expr='determined', legs=((0, -40, 0), (0, 70 * max(.3, q), 0)) if g > .95 else walk(t * 12, 1.2)['legs'], wh=((lerp(110, 235, g), 135), (lerp(110, 230, g), 145))), shake=q, handle=q, lamps=[(1150, 620, 560, '#FFF0CC', .8)], after=lambda c: g > .9 and swing_torch(c, t, x + 130, DY - 300))


@shot(46)
def s46(c, t, u, lt):
    no = wt(46, 'no'); look = 1 if 115.75 < t < 116.35 else 0; q = PULSE(t, 115.25, .2) * (t > 115.25)
    c.save(); z = 1.0 + .22 * E(t, no - .1, .3); c.translate(W / 2, H / 2); c.scale(z, z); c.translate(-W / 2, -H / 2); c.drawRect(skia.Rect(-200, -200, W + 200, H + 200), fill('#5F6A66')); c.drawRect(skia.Rect(1360, -200, W + 300, H + 200), fill('#7C878B')); c.drawLine(1360, -200, 1360, H + 200, stroke(16)); c.drawPath(_poly([(200, H), (360, 760, 560, 840), (640, 900, 600, H)]), fill('#1B2422'))
    H2(c, 900 + 14 * S1(t, 50) * q, 1930, t, s=1.62, view='q', dir=-1 if look else 1, expr='surprised' if t < 115.75 else 'scared' if look else 'pain' if t < no else 'determined', look=(-.6, .9) if look else (.7, 0), blink=0, head_tilt=8 * look); light(c, '#34433F', [(1360, 500, 900, '#DCE8E8', .8), (300, 1100, 500, '#7FA396', .6 + .3 * S1(t, 3)), (900, 1000, 600, '#FFF0CC', .5)], (-250, -250, W + 250, H + 250)); c.drawLine(1360, -200, 1360, H + 200, plus(stroke(9, '#EAF4F4', 220))); c.restore(); vignette(c, 1.2)


HITS = (117.4 + .15, 119.0, 120.2)


@shot(47)
def s47(c, t, u, lt):
    i = 0 if t < 118.35 else 1 if t < 119.65 else 2; h = HITS[i]; T0 = (117.24, 118.35, 119.65)[i]; back = E(t, T0, (h - T0) * .55); go = K(t, h - .16, .16); rec = E(t, h + .05, .3); p = PULSE(t, h, .16) if t > h else 0; pw = (.75, 1.0, 1.35)[i]
    x = 1040 - 150 * back * (1 - go) - 24 * rec; b = (p * 1.2 + .12 * i) * pw; ln = lerp(4, 26, go) * (1 - .55 * rec); k = ((1000, 600, 1.35), (1010, 700, 1.6), (1050, 560, 1.75))[i]
    def act(c): H2(c, x, DY + 22, t, view='side', dir=1, lean=ln, expr='determined' if t > h - .3 else 'focused', legs=((0, -90 * go - 30, 0), (0, 60 * go + 20, 30 * (1 - go) * (t < h))), wh=((-30, 210), (40, 190)), bob=0)
    if i == 2 and h - .1 < t < h + .22:    # the last blow, from outside: the door jumps towards us
        m = mood('storm'); c.drawRect(skia.Rect(0, 0, W, H), fill('#8C887C')); c.save(); c.translate(960 + 20 * p * S1(t, 50), 560); z = 1.25 + .1 * p; c.scale(z, z); c.translate(-DX - 150, -DY + 310); steel_door(c, DX, DY, t, 1.6 * p, p); c.restore(); light(c, m[5], (), (-50, -50, W + 50, H + 50)); [puff(c, 960 + 200 * q, 400, K(t, h, .5), 1.4, 7, 4 + q, '#8A5A3A') for q in (-1, 1)]; rain(c, t, .8, .8); vignette(c); return
    landing(c, t, 0, k, act, bulge=b, shake=p, lamps=[(1080, 640, 620, '#FFF0CC', .75), (DX + 100, 650, 700, '#DCE8E8', .3 + .25 * i + .4 * p)], after=lambda c: (swing_torch(c, t, x + 20, DY - 330, 1.6), [puff(c, DX + 40, DY - 120 - 90 * q, K(t, h, .55), .42, 7, q + 3 * i, '#8A5A3A') for q in range(3)]), rot=(-1, 3, -4)[i] + 1.5 * p, sh=24 * p, slit=.6 + .5 * i)


@shot(48)
def s48(c, t, u, lt):
    o = E(t, 121.6, .16); g = E(t, 121.65, 1.0); x = lerp(1000, 1330, g); wh_ = PULSE(t, 121.6, .5) if t > 121.6 else 0
    def act(c):
        if o > 0: c.drawRect(skia.Rect(DX, DY - 620, DX + 300, DY), lgrad(0, DY - 620, 0, DY, ['#D5DEDE', '#F2F6F4'])); d = _poly([(DX + 300, DY - 620), (DX + 300 + 130 * o, DY - 650), (DX + 300 + 130 * o, DY + 30), (DX + 300, DY)]); shape(c, d, '#7C878B', 9)
        H2(c, x, DY + 22, t, view='side', dir=1, lean=20, expr='pain', wh=((135, -185), (150, -160)), **{k: v for k, v in walk(t * 10, 1.2).items() if k != 'swing'})
    landing(c, t, u, (1080, 600, 1.25, 1240, 560, 1.7), act, open_=1.0 if o > 0 else 0, lamps=[(DX + 150, 640, 1300, '#F4FAFA', o), (x - 100, 700, 500, '#FFF0CC', .5)], sh=12 * wh_, tint='#E4E6DE', after=lambda c: o > 0 and (glow(c, DX + 150, 640, 900, '#EAF4F4', 150 * o), [c.drawLine(DX + 40 + (i * 97 - t * 2400) % 900 - 600 + 0, DY - 600 + (i * 71) % 560, DX - 30 + (i * 97 - t * 2400) % 900 - 600, DY - 570 + (i * 71) % 560, stroke(5, '#E4F0F2', 170)) for i in range(26)])); flash(c, .75 * PULSE(t, 121.6, .14) * (t > 121.6))


@shot(49)
def s49(c, t, u, lt):
    f = E(t, 123.3, .35); up = E(t, 124.3, .5); hd = E(t, 124.75, .35); x = lerp(-7.4, -5.0, ease(K(t, 122.96, 1.1))); d = f * (1 - up)
    kw = dict(view='side', dir=1, lean=10, **walk(t * 8, 1.1)) if t < 123.3 else dict(view='side', dir=1, lean=lerp(10, 52, d) if up < 1 else 0, crouch=205 * d, legs=((0, lerp(30, -180, d), 0), (0, lerp(-20, 110, d), 0)), wh=((lerp(40, 60, d), lerp(200, 262, d)), (lerp(70, 130, d), lerp(150, 262, d)))) if up < .8 else dict(view='q', dir=1, wh=(None, (lerp(20, -10, math.sin(math.pi * min(1, hd * 1.2)) if hd else 0), lerp(250, -150, math.sin(math.pi * min(1, hd)) if hd < 1 else 0))))
    OUT(c, t, u, ((-7.6, 24.75, -1.4, -6.6, 25.0, 3, 1000), (-5.6, 24.95, -.9, -5.0, 25.15, 3, 1050)), 'storm', rn=.95, wind=.85, spr=.55, shake=6, roll=1.5 * S1(t, 2.2), act=[(2.4, lambda c, k: man(c, k, x, ROOF, 2.4, t, expr='pain' if t < 124.8 else 'worried', feat=dict(hood=1) if hd > .45 else {}, **kw))], front=False, rk=dict(hut_open=1.0), bridge=1, after=lambda c, k: splash(c, *k.P(x + .4, ROOF, 2.3)[:2], K(t, 123.55, .5), 1.0, 12))


@shot(50)
def s50(c, t, u, lt):
    g = K(t, 125.5, .7); z = lerp(9.6, 12.3, ease(g)); bg = K(t, 126.0, 1.2)
    OUT(c, t, u, ((-3.3, 25.5, 8.2, -2.6, 25.0, 20, 1000), (-3.0, 27.6, 7.6, -1.6, 24.4, 30, 1000)), 'storm', rn=.85, wind=.8, spr=.3, sky_speed=5, act=[(12.6, lambda c, k: man(c, k, -2.2, ROOF, z, t, view='back', **{**(walk(t * 8, .9) if g < 1 else {}), **dict(bob=-14 * E(t, 126.3, .5), hands=(None, (lerp(60, -30, E(t, 125.5, .5)), lerp(150, 130, E(t, 125.5, .5)))) if t < 126.2 else None)}))], after=lambda c, k: (0 < bg < 1 and (c.save(), c.translate(-100 + 2200 * bg, 420 - 160 * math.sin(3 * bg)), c.rotate(400 * bg), shape(c, _poly([(-46, -40), (0, -70, 50, -36), (64, 20, 20, 52), (-50, 44, -46, -40)]), '#E9E6D8', 6), c.restore())))


# ------------------------------------------------------------------ the episode
from . import ep03b as _B     # shots 51-92; ep03c.py holds 93-130. They register themselves in FN
HRS = [(31.3, 12.0), (59.4, 11 + 1 / 3), (81.72, 11.0), (122.96, 10.5), (153.66, 10.0), (191.46, 9.5), (192.9, 6.0), (219.32, 5 + 1 / 3), (267.14, 3.0), (289.74, 1.5), (323.04, 1 / 6), (332.0, 0.0)]


def hours_left(t):
    for (a, ha), (b, hb) in zip(HRS, HRS[1:]):
        if t <= b: return lerp(ha, hb, max(0, t - a) / (b - a))
    return 0.0


def shot_at(t):
    f = t * FPS + 1e-6
    for i, s in enumerate(SH):
        if f < s['f1']: return i
    return len(SH) - 1


def picture(c, t, i=None):
    """The scene alone (no countdown, no overlays, no bars): used by the episode and by the Shorts."""
    i = shot_at(t) if i is None else i; a, b = SH[i]['f0'] / FPS, SH[i]['f1'] / FPS; c.save(); n = c.getSaveCount(); FN[i + 1](c, t, min(1.0, (t - a) / (b - a)), t - a); c.restoreToCount(n); c.restore(); return i


def frame(c, t):
    i = picture(c, t)
    if 33.9 <= t < 332.6 and i + 1 != 76: S.countdown(c, t, hours_left(t), y=124, a=int(215 * (1 - K(t, 332.2, .4))))
    _B.overlay(c, t); fade(c, K(t, 356.9, .5))
    grain(c, t, .8); c.drawRect(skia.Rect(0, 0, W, 60), fill('#000000')); c.drawRect(skia.Rect(0, H - 60, W, H), fill('#000000'))


from .world import grain
def render(out, f0=0, f1=NF, stills=None):
    surf = skia.Surface(W, H); c = surf.getCanvas()
    if stills:
        from PIL import Image
        for t in stills: c.resetMatrix(); c.clear(skia.Color(0, 0, 0)); frame(c, t); Image.fromarray(surf.makeImageSnapshot().toarray()[..., [2, 1, 0]]).resize((960, 540)).save(f'{out}/{t:07.2f}.jpg', quality=88)
        return
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in range(f0, f1):
        c.clear(skia.Color(0, 0, 0)); frame(c, i / FPS); p.stdin.write(surf.makeImageSnapshot().toarray().tobytes())
        if (i - f0) % 200 == 0: print(f'{i - f0}/{f1 - f0}', flush=True)
    p.stdin.close(); assert p.wait() == 0


if __name__ == '__main__':
    if sys.argv[1] == 'stills': render(sys.argv[2], stills=[float(x) for x in sys.argv[3].split(',')])
    else: render(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]))
