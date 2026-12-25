"""LAST ONE ALIVE - Episode 03, shots 93-130 (the truck wave, the tank, the rescue, the tower). Same rules as ep03b.py."""
import sys
_m = sys.modules['loa.ep03b']; globals().update({k: v for k, v in vars(_m).items() if not k.startswith('__')})
from . import brand
CAP = brand.Captions([(w, a[1], a[2]) for q in SH for w, a in zip(q['nar'].split(), q['w'])])
SOFT = dict(rn=.6, wind=.5, bridge=0)


# ================================================================== the truck and its wave
def truck_pos(t): q = K(t, 233.6, 4.35); return lerp(-74, -26.2, q ** 1.15), lerp(25, 15.6, q ** 4)


@shot(93)
def s93(c, t, u, lt):
    L = level(t); s = E(t, wt(93, 'suddenly') - .1, .42); x, z = boat_pos(t); X, Z = truck_pos(t); tx, tz = lerp(4, -30, s), lerp(24, 17, s); sh = E(t, 235.8, .8)
    OUT(c, t, 0, (lerp(-4.0, -.6, s), 26.0, lerp(8.6, 10.4, s), tx, lerp(25.0, 25.4, s), tz, lerp(1000, 1150, s)), ('noon', 'dark', .3 + .4 * sh), act=[hero_at(t, EX + .5, ROOF, EZ, view='back' if s < .5 else 'side', dir=-1, expr='surprised' if t < 236.4 else 'scared', blink=0, hands=((-130, -240), (150, lerp(-240, -30, s))))], mid=lambda c, k: boat(c, k, x, z, L, t, lamp=1 - .6 * s), far=lambda c, k: truck(c, k, X, Z, L + .5, t, 6 * S1(t, .9), 4 * S1(t, 1.6)), after=lambda c, k: s < 1 and s > 0 and [c.drawRect(skia.Rect(-10, i * 60, W + 10, i * 60 + 34), fill('#C9D2CE', int(46 * math.sin(math.pi * s)))) for i in range(18)], shake=5 * sh, **SOFT)


def rubble(c, k, t, t0, n=26, seed=2):
    r = random.Random(seed); L = level(t)
    for i in range(n):
        q = t - t0 - r.uniform(0, 1.3); X, Y, Z = -21 + r.uniform(-.8, 1.2) + 2.0 * max(0, q) * r.random(), 27.8 - r.uniform(0, 5), 14.2 + r.uniform(-1.5, .8)
        if q < 0: continue
        Y -= 7 * q * q
        if Y < L - .3: 
            p = k.P(X, L, Z); splash(c, p[0], p[1], min(1, (L - Y) / 6), .5, 6, i); continue
        obox(c, k, (X, Y, Z), (r.uniform(.3, 1.2), r.uniform(.25, .7), r.uniform(.3, .8)), 200 * q * r.random(), 260 * q * (r.random() - .5), 60 * q, r.choice(['#8A7466', '#A9A294', '#6E655A', '#A4523E']), edge=.04)


@shot(94)
def s94(c, t, u, lt):
    h = 237.98; k_ = E(t, h, .5); L = level(t); X, Z = truck_pos(t); X = min(X, -26.2) + .5 * k_; p = PULSE(t, h, .7) if t > h else 0
    def tr(c, k): truck(c, k, X, Z, L + .5, t, 6 * k_, 9 * k_, k_); rubble(c, k, t, h + .15)
    OUT(c, t, u, ((-12.5, L + 1.6, 33, -25.0, L + 2.0, 15, 1450), (-11.0, L + 2.4, 31, -22.5, L + 2.2, 15, 1500)), 'dark', bridge=0, show_roof=True, far=None, mid=tr, after=lambda c, k: ([puff(c, *k.P(-21 + 1.1 * i % 3, 23.6 + 1.1 * i, 14.8)[:2], K(t, h + .1 * i, 2.4), 2.2, 9, i) for i in range(6)], splash(c, *k.P(-22, L, 16.5)[:2], K(t, h, 1.0), 3.0, 28), [c.drawLine(*k.P(-21.4, 25, 15.6)[:2], k.P(-21.4, 25, 15.6)[0] + 190 * math.cos(a), k.P(-21.4, 25, 15.6)[1] + 170 * math.sin(a), plus(stroke(6, '#FFD27A', 230))) for a in (-2.4, -1.9, -1.2, -.6, .2) if h < t < h + .16]), rn=.55, wind=.5, shake=30 * p, roll=4 * p, chop=1.6)


def wave_wall(c, k, t, X, h, z=(-4, 30), base=3.4, n=30, side=1, wood=7):
    """A standing wall of brown water at X moving to the right, crest h metres above the flood."""
    if h <= .05: return
    L = level(t); zs = [lerp(z[0], z[1], i / n) for i in range(n + 1)]; f = lambda q: math.sin(math.pi * min(1, max(0, (q - z[0]) / (z[1] - z[0])))) ** .45; top = [k.P(X + .5 * S1(t, 3, q), L + h * f(q) * (1 + .09 * S1(t, 5, q * .9)), q) for q in zs]; bot = [k.P(X - base * -side, L - .1, q) for q in zs]
    if min(p[2] for p in top + bot) < .4: return
    y0, y1 = min(p[1] for p in top), max(p[1] for p in bot); g = _poly([p[:2] for p in top] + [p[:2] for p in bot[::-1]]); c.drawPath(g, lgrad(0, y0, 0, y1, ['#8E9078', '#5F624A', '#3C3F30'])); wood and c.drawPath(g, stroke(8))
    for r_, (a, b) in enumerate(zip(top, bot)):
        w = max(4, .16 * k.f / a[2])
        for j in range(2): q = (t * .9 + r_ * .37 + j * .5) % 1; c.drawLine(lerp(a[0], b[0], q * .75), lerp(a[1], b[1], q * .75), lerp(a[0], b[0], q * .75 + .22), lerp(a[1], b[1], q * .75 + .22), stroke(w, ('#A9AC92', '#2E3126', '#D5D8C6')[(r_ + j) % 3], 150))
        if wood and r_ % wood == 3: c.save(); c.translate(lerp(a[0], b[0], .35), lerp(a[1], b[1], .35)); c.rotate(50 * S1(t, 2, r_)); s = k.f / a[2] / 100; c.scale(s, s); c.drawRect(skia.Rect(-90, -12, 90, 12), fill('#7A5B3C')); c.drawRect(skia.Rect(-90, -12, 90, 12), stroke(6)); c.restore()
    for layer, (dk, dy, rr) in enumerate((('#B9BEAC', .55, .5), ('#F1F3E8', .12, .42))):     # broken foam lip: a darker row behind a bright one, no two lumps alike
        for i in range(3 * n):
            q = i / 3; m = int(q); f_ = q - m; a, b = top[m], top[m + 1]; s = k.f / lerp(a[2], b[2], f_) * min(1, h / 1.6); x, y = lerp(a[0], b[0], f_), lerp(a[1], b[1], f_); v = abs(S1(i, 2.399 + layer)); c.drawCircle(x + .2 * s * S1(t, 5, i), y + (dy + .25 * v + .08 * S1(t, 8, i * 1.7)) * s, rr * (.35 + .75 * v) * s, fill(dk))
    for i in range(12): a = top[(i * 5) % len(top)]; s = k.f / a[2]; q = (t * 1.6 + i * .29) % 1; c.drawCircle(a[0] + side * q * 1.2 * s, a[1] - (.9 * q - 1.2 * q * q) * s, .07 * s * (1 - q * .5), fill('#F1F3E8'))


@shot(95)
def s95(c, t, u, lt):
    g = K(t, 240.47, 2.56); b = E(t, 241.0, .9); OUT(c, t, u, ((-.6, 25.8, 10.6, -14, 25.3, 13.0, 1050), (-.1, 25.6, 10.2, -14, 26.0, 13.2, 1050)), 'dark', act=[hero_at(t, lerp(-4.4, -3.5, b), ROOF, 12.2, view='back', hands=((-60, 190), (60, 190)), **(dict(walk(-t * 7, .5)) if 0 < b < 1 else {}))], far=None, mid=lambda c, k: wave_wall(c, k, t, lerp(-19, -11.8, g ** 1.3), lerp(1.0, 2.9, g), (-3, 27)), bridge=0, shake=3 + 8 * g, rn=.6, wind=.6, spr=.5 * g, amb=.62 + .15 * g, front=True)


@shot(96)
def s96(c, t, u, lt):
    tr = E(t, 244.2, .35); z = E(t, wt(96, 'get') - .12, .14); OUT(c, t, 0, ((-1.9 + .35 * z), 25.45, 11.7, -3.5, lerp(25.55, 25.5, z), 12.2, 1250), 'dark', act=[hero_at(t, lerp(-3.5, -2.9, tr), ROOF, 12.2, view='q', dir=1, lean=26 * tr, expr='scared' if t < 243.2 else 'pain' if t > 244.2 else 'scared', blink=0, look=(.2, 0), wh=((-150, 60), (150, 40)) if tr > .1 else None)], mid=lambda c, k: wave_wall(c, k, t, lerp(-11.5, -9.8, u), 3.2, (2, 24)), bridge=0, shake=7 + 10 * z * PULSE(t, 243.3, .4) * (t > 243.3), spr=1.0, rn=.6, wind=.9)


GX, GZ = -.55, 4.3     # his place against the right side of the AC


@shot(97)
def s97(c, t, u, lt):
    tt = t if t < 245.55 else 245.55 + (t - 245.55) * .5 if t < 246.45 else 246.0 + (t - 246.45); q = K(tt, 245.12, .9); x = lerp(-4.6, GX + .15, q); y = ROOF + 1.0 * math.sin(math.pi * q) * (q < 1); land = K(t, 246.45, .35)
    if q < .15: kw = dict(view='side', dir=1, lean=24, **walk(t * 13, 1.4))
    elif q < 1: kw = dict(view='side', dir=1, rot=lerp(20, 82, q), lean=8, shadow=0, wh=((60, -250), (20, -260)), legs=((0, -120, 60), (0, -40, 20)), blink=1)
    else: kw = dict(view='side', dir=-1, crouch=lerp(250, 330, land), lean=46, legs=((0, 60, 0), (0, 20, 0)), wh=((-170, 120), (-190, 140)), blink=1)
    wx = lerp(-19, -10.2, K(t, 245.07, 2.4)); cx = lerp(-3.8, -1.2, ease(K(t, 245.1, 1.5)))
    OUT(c, t, 0, (cx, 25.6, -3.0, cx + .3, 25.0, 4, 1150), ('noon', 'dark', .6 + .4 * u), act=[hero_at(t, x, y, lerp(3.4, GZ, q), expr='pain', **kw)], mid=lambda c, k: wave_wall(c, k, t, wx, 3.0, (-6, 26)), after=lambda c, k: splash(c, *k.P(GX, ROOF, 4)[:2], K(t, 246.45, .6), 1.6, 16), bridge=0, shake=4 + 7 * u, rn=.6, wind=.8, spr=.6 * u)


@shot(98)
def s98(c, t, u, lt):
    fr = K(t, 247.47, .95); wx = lerp(-11, 13, fr); L = level(t); hit = K(t, 247.95, .5); drag = E(t, 248.3, .8); uw = K(t, 248.35, .1) * (1 - K(t, 248.95, .35))
    def w(c, k):
        if fr < 1: wave_wall(c, k, t, wx, 2.0 + .3 * S1(t, 4), (-1.6, 26), 2.6)
    act = [((-1.0, 4.2), lambda c, k: man(c, k, GX + .5 * drag, ROOF, GZ, t, L, view='side', dir=-1, rot=0, crouch=lerp(330, 235, drag), lean=lerp(46, 74, drag), legs=((0, lerp(60, 230, drag), 0), (0, lerp(20, 200, drag), 0)), wh=((-170, lerp(120, 215, drag)), (-190, lerp(140, 220, drag))), blink=1, expr='pain')), ((3, 2.0), w)]
    OUT(c, t, u, ((-1.0, 25.7, -3.2, -.8, 25.0, 4, 1150), (-.4, 25.4, -2.6, -.2, 24.9, 4, 1150)), 'dark', act=act, bridge=0, shake=16 * (1 - u) + 4, rn=.5, wind=.8, spr=1.0)
    q = K(t, 247.75, .35) * (1 - K(t, 248.3, .25)); q > 0 and [c.drawCircle((i * 263 + t * 900) % (W + 500) - 250, (i * 197) % H, 420, rgrad((i * 263 + t * 900) % (W + 500) - 250, (i * 197) % H, 420, [('#F2F5EE', int(255 * q)), ('#F2F5EE', int(200 * q)), ('#F2F5EE', 0)], [0, .5, 1])) for i in range(16)]
    if uw > 0: c.drawRect(skia.Rect(-10, -10, W + 10, H + 10), fill('#24382F', int(225 * uw))); [c.drawCircle((i * 157 + t * 260) % W, (i * 211 - t * 420) % H, 8 + i % 4 * 6, stroke(4, '#BFD8CC', int(190 * uw))) for i in range(26)]
    e = K(t, 249.35, .32); e and [c.drawCircle((i * 263) % W, (i * 197) % H, 460 * e, rgrad((i * 263) % W, (i * 197) % H, 460 * e, [('#F2F5EE', 255), ('#F2F5EE', 180), ('#F2F5EE', 0)], [0, .5, 1])) for i in range(22)]


@shot(99)
def s99(c, t, u, lt):
    L = level(t); q = K(t, 249.7, 1.55); x = lerp(.8, 11.2, q ** 1.4); z = lerp(3.2, BZ, ease(q)); f = max(0, t - 251.25); y = L + .05 - 5 * f * f; r = E(t, 249.8, .35)
    def tor(c, k): p = k.P(x, max(y, 14), z); s = k.ppm(x, y, z) * .0021; a = 300 * q + 40 * f; c.save(); c.translate(p[0], p[1]); beam(c, 0, 0, a, 900 * s, 260 * s, .9 * (1 - f)); torch(c, 0, 0, a, s); c.restore(); glow(c, p[0], p[1], 320 * s, '#FFF2C8', 150 * (1 - f)); f <= 0 and ring(c, p[0], p[1], 130 * s, t)
    OUT(c, t, 0, (x - 2.4, 25.6, z - 3.4, x + .3, 24.3, z, 1000), 'dark', act=[hero_at(t, GX + .2, ROOF, GZ, L, view='side', dir=1, crouch=225, lean=40, legs=((0, -215, 0), (0, -190, 0)), expr='surprised', wh=((60, 220), (lerp(60, 235, r), lerp(200, 120, r)))), ((x, z), tor)], bridge=0, rn=.6, wind=.6)


BAGX = .55
def bag3(c, k, X, Y, Z, rot=80, L=None): x, y, d = k.P(X, Y, Z); s = k.f / d; c.save(); c.translate(x, y); c.scale(s * .00175, s * .00175); bagprop(c, -90 * math.sin(math.radians(rot)) * -1 if False else 0, 0, 1.0, rot); c.restore(); L and ring(c, x, y, .5 * s, k.t)


@shot(100)
def s100(c, t, u, lt):
    L = level(t); q = K(t, 251.95, 1.7); x = lerp(-.7, BAGX, ease(q)); lk = E(t, 252.0, .3)
    OUT(c, t, u, ((2.6, 24.85, .7, .1, 24.75, 3.6, 1350), (2.2, 24.8, 1.0, .2, 24.65, 3.6, 1400)), 'dark', act=[hero_at(t, GX - .9 + .4, ROOF, GZ, L, view='side', dir=1, crouch=225, lean=70 - 30 * lk, legs=((0, -215, 0), (0, -190, 0)), expr='surprised', blink=0, pack=False, wh=((100, 225), (150, 215))), ((BAGX, 3.0), lambda c, k: bag3(c, k, x, L - .02 + .02 * S1(t, 5), 3.0, 78 + 6 * S1(t, 4), L))], bridge=0, rn=.6, wind=.6)


@shot(101)
def s101(c, t, u, lt):
    L = level(t); x = lerp(-1.6, -.35, u); OUT(c, t, u, ((1.4, 24.75, .4, -.6, 24.65, 3.4, 1000), (1.7, 24.75, .5, .0, 24.65, 3.4, 1000)), 'dark', act=[hero_at(t, x, ROOF, 3.4, L, expr='determined', dir=1, pack=False, **crawl(t * 8)), ((BAGX, 2.95), lambda c, k: bag3(c, k, BAGX, L - .02 + .02 * S1(t, 5), 2.95, 78 + 6 * S1(t, 4), L))], bridge=0, rn=.6, wind=.6, shake=3)


@shot(102)
def s102(c, t, u, lt):
    L = level(t); up = E(t, 256.0, .8); x = lerp(-.6, -.1, K(t, 257.2, 2.2)); w = walk(t * 4.5, .6) if t > 257.2 else dict(legs=((0, lerp(-215, -30, up), 0), (0, lerp(-190, 40, up), 0)))
    OUT(c, t, u, ((.6, 24.75, -.2, -.4, 24.55, 3.3, 1100), (.6, 25.3, .1, -.2, 25.35, 3.3, 1150)), 'dark', act=[hero_at(t, x, ROOF, 3.3, L, view='q', dir=1, crouch=222 * (1 - up), lean=lerp(50, 5, up) + 3 * S1(t, 3), expr='scared', blink=0, look=(.6 * S1(t, 2), .7 - .5 * u), pack=False, wh=((-120, 110 + 20 * S1(t, 4)), (130, 110 - 20 * S1(t, 4))), **w), ((BAGX, 2.9), lambda c, k: bag3(c, k, BAGX, L - .02 + .02 * S1(t, 5), 2.9, 78 + 6 * S1(t, 4), L))], bridge=0, rn=.6, wind=.6, chop=1.4)


@shot(103)
def s103(c, t, u, lt):
    L = level(t); gr = E(t, 259.75, .35); has = t > 259.95; wd = K(t, 260.3, .8); cl = E(t, 261.15, .6); st = E(t, 261.85, .6); x = lerp(.1, 1.7, wd); z = lerp(3.0, 3.3, wd) + 1.1 * cl; y = lerp(ROOF, PLAT, cl)
    if t < 260.3: kw = dict(view='side', lean=lerp(10, 50, math.sin(math.pi * E(t, 259.6, .7))), wh=((40, 180), (lerp(110, 90, gr), 240)), crouch=90 * math.sin(math.pi * E(t, 259.6, .7)))
    elif wd < 1: kw = dict(view='side', lean=10, **walk(t * 8, .9))
    else: k_ = math.sin(math.pi * .5 * (cl + st)); kw = dict(view='back' if st < .5 else 'q', lean=0, crouch=230 * k_ * (1 - st * .9), legs=((0, -20, 0), (0, 40, 260 * math.sin(math.pi * cl))), hands=((-40, lerp(60, 200, cl)), (40, lerp(60, 200, cl))) if st < .5 else None)
    OUT(c, t, u, ((.8, 25.7, -2.4, .9, 25.0, 3.3, 1100), (1.4, 26.3, -2.2, 1.8, 25.7, 4, 1100)), 'dark', act=[((x, 3.2 if cl < 1 else 3.85 - .1), lambda c, k: man(c, k, x, y, z, t, L if y < L else None, dir=1, expr='determined', pack=has, **kw))] + ([] if has else [((BAGX, 2.9), lambda c, k: bag3(c, k, BAGX, L, 2.9, 78, L))]), after=lambda c, k: wd < 1 and splash(c, *k.P(x + .4, L, 3)[:2], (t * 2.4) % 1, .7, 8, int(t * 2.4)), bridge=0, rn=.55, wind=.55, chop=1.4)


STAND = dict(view='back')
@shot(104)
def s104(c, t, u, lt):
    L = level(t); q = K(t, 262.73, 3.0); bx, bz = lerp(26, 120, q), lerp(26, 30, q); d = E(t, 264.2, .9); ck = E(t, 265.6, .5)
    OUT(c, t, u, ((1.3, 26.9, 1.6, 12, 26.0, 26, 1100), (.6, 27.3, -1.6, 9, 26.2, 26, 1050)), 'dark', act=[((2.4, 3.8), lambda c, k: man(c, k, 2.4, PLAT, 5.0, t, view='back' if t < 265.4 else 'q', dir=1, expr='sad', look=(.5, .5), hands=(None, (lerp(200, 40, d), lerp(-40, 255, d))) if t < 265.4 else ((lerp(0, 60, ck), 90), (lerp(0, -60, ck), 90))))], mid=lambda c, k: q < 1 and boat(c, k, bx, bz, L, t, d=1, lamp=.5 * (1 - q)), deb=11, bridge=0, rn=.55, wind=.45, sea_speed=5)


@shot(105)
def s105(c, t, u, lt):
    a = lerp(-.5, -.5 + 2 * math.pi, ease(u)); X, Z = 1.6, 5.2; h = E(t, 269.3, .4); ang = (math.degrees(a) % 360); vw, d = ('front', 1) if ang < 40 or ang > 320 else ('q', -1) if ang < 110 else ('back', 1) if ang < 250 else ('q', 1)
    OUT(c, t, u, (X + 4.6 * math.sin(a), 26.5, Z - 4.6 * math.cos(a), X, 25.95, Z, 1000), 'dark', act=[((X, 3.85 if math.cos(a) > 0 else 6.65), lambda c, k: man(c, k, X, PLAT, Z, t, view=vw, dir=d, expr='scared' if u < .7 else 'determined', blink=0, look=(.8 * S1(t, 2.6), -.7 * h), head_tilt=5 * S1(t, 2.6)))], bridge=0, rn=.55, wind=.45, e=False)


@shot(106)
def s106(c, t, u, lt):
    f = PULSE(t, 271.2, .16) if t > 271.2 else 0; OUT(c, t, u, ((2.4, 25.55, 1.8, 4.6, 27.6, 5.6, 1050), (3.0, 25.6, 2.0, 5.2, 29.0, 6, 1050)), 'dark', act=[((2.6, 3.8), lambda c, k: man(c, k, 2.95, PLAT, 3.95, t, view='back', head_tilt=6))], bridge=0, rn=.6, wind=.45, rk=dict(sway=.03 * S1(t, 5)), back=lambda c, k: f and bolt(c, 700, -100, 700, 7, f), after=lambda c, k: [c.drawLine(*k.P(TX - 1.6 + i * .4, 28.9 - ((t * .8 + i * .3) % 1) * 1.7, TZ - 1.5)[:2], *k.P(TX - 1.6 + i * .4, 28.7 - ((t * .8 + i * .3) % 1) * 1.7, TZ - 1.5)[:2], stroke(4, '#CFE0E4', 190)) for i in range(9)]); flash(c, .4 * f)


def on_ladder(t, h, **kw):
    """Climbing: h counts rungs; hands and boots go up in turn. Seen from behind, on the front of the ladder."""
    i = math.floor(h); q = ease(h - i); s = 1 if i % 2 else -1; e = lambda k: q if k == s else 0; o = lambda k: 0 if k == s else 1
    ha = tuple((k * 88, -175 + 70 * (1 - q) * (k == s) - 40 * (k == s) + 60 * q * (k != s)) for k in (-1, 1)); lg = tuple((0, -k * 6, (110 * (1 - q) if k != s else 40 * math.sin(math.pi * q)) + 20) for k in (-1, 1))
    return dict(view='back', hands=ha, legs=lg, shadow=0, **kw)


CL = [(273.1, 0), (274.2, 1), (274.6, 1), (275.45, 2), (275.65, 1.7), (275.9, 2), (276.75, 3), (278.03, 4.6), (281.6, 7.0)]     # rungs climbed: 'one step' 275.6, 'another' 276.9
def rung(t):
    for (a, x), (b, y) in zip(CL, CL[1:]):
        if t <= b: return lerp(x, y, K(t, a, b - a))
    return CL[-1][1]


def lad(t, **kw): h = rung(t); return ((LADX + .2, LADZ - .1), lambda c, k: man(c, k, LADX + .25, 25.35 + h * .42, LADZ - .12, t, **on_ladder(t, h, **kw)))


@shot(107)
def s107(c, t, u, lt):
    y = 25.35 + rung(t) * .42; cu = E(t, 275.3, .3) * (1 - E(t, 276.5, .4)); L = level(t); OUT(c, t, 0, (2.6 + .9 * cu, y + 1.0 + .5 * cu, lerp(.3, 1.9, cu), 4.6, y + .95 + .5 * cu, 4.8, 1050), 'dark', act=[lad(t)], bridge=0, rn=.6, wind=.5, shake=2 + 8 * PULSE(t, 275.5, .2) * (t > 275.5), rk=dict(sway=.03 * S1(t, 3)), after=lambda c, k: splash(c, *k.P(3.4, L, 3.8)[:2], (t * .7) % 1, .9, 9, int(t * .7)))


@shot(108)
def s108(c, t, u, lt):
    L = level(t); OUT(c, t, u, ((2.6, 36.0, -.5, 1.8, 25, 5.6, 1100), (2.6, 46.0, -2.5, 1.2, 25, 6.2, 1100)), 'dark', act=[lad(t)], bridge=0, rn=.6, wind=.4, after=lambda c, k: [ring(c, *k.P(TX + dx, L, TZ + dz)[:2], .5 * k.f / 16, t + i * .3, 1.0) for i, (dx, dz) in enumerate(((-1.15, -1.1), (1.15, -1.1), (-1.15, 1.1), (1.15, 1.1)))] + [c.drawCircle(*k.P(2.3 + 1.6 * S1(i, 2.3), L, 5.2 + 1.2 * S1(i, 1.1))[:2], 5 + 5 * ((t * 1.5 + i * .3) % 1), stroke(2.5, '#E6EAE0', int(200 * (1 - (t * 1.5 + i * .3) % 1)))) for i in range(12)], chop=1.2)


# ================================================================== on the tank
TT = TANK1
def tank_man(t, y=TT, x=TX - .1, z=TZ, **kw): return ((TX, TZ - .01 if True else z), lambda c, k: man(c, k, x, y, z, t, **kw))
def hold(t, **kw): return dict(dict(view='side', dir=1, crouch=235, lean=58, legs=((0, -215, 0), (0, -190, 0)), wh=((160, 130), (190, 120))), **kw)


@shot(109)
def s109(c, t, u, lt):
    g = E(t, 282.0, .8); a = -.7 + .7 * ease(u); sway = .10 * S1(t, 2.2) * (1 - .4 * u); kw = hold(t, expr='pain', blink=1 if t > 282.6 else 0, wind=1.0 if False else 0)
    OUT(c, t, u, (TX + 4.6 * math.sin(a), 31.0, TZ - 4.6 * math.cos(a), TX, 30.1, TZ, 1250), 'dark', act=[((TX, TZ - .05), lambda c, k: man(c, k, TX - .35 + sway, lerp(TT - .75, TT, g), TZ + .1, t, **kw))], rk=dict(sway=sway), bridge=0, rn=.85, wind=.8, spr=.3, after=lambda c, k: toprail(c, k, sway), roll=2 * S1(t, 2.2), shake=2)


def toprail(c, k, sway=0.0): 
    """The rail pipe he hugs, in front of his chest."""
    rod(c, k, (TX + .55 + sway, TT, TZ - .1), (TX + .55 + sway, TT + .95, TZ - .1), .045, '#B4BCBF')


@shot(110)
def s110(c, t, u, lt):
    k1 = E(t, 286.6, .5); op = t > 287.4; up = E(t, 287.8, 1.0); w = 1 - ease(u); m = ('dark', 'clear', .35 * u)
    OUT(c, t, u, ((TX + .9, 30.05, TZ - 1.75, TX + .45, 30.15, TZ, 1150), (TX + .5, 30.7, TZ - 2.7, TX - .05, 30.45, TZ, 1200)), m, act=[((TX, TZ - .05), lambda c, k: man(c, k, TX - .35, TT, TZ + .1, t, **hold(t, view='side' if up < .6 else 'q', lean=58 - 38 * up, expr='pain' if t < 286.9 else 'worried' if up < .5 else 'hopeful', blink=0 if op else 1, look=(.5, -.5 * up), wh=((lerp(160, 175, up), lerp(130, 70, up)), (lerp(190, 180, up), lerp(120, 60, up))))))], bridge=0, rn=.6 * w, wind=.5 * w, after=lambda c, k: (toprail(c, k), [splash(c, k.P(TX + .5, TT + .5, TZ - .2)[0] + 40 * S1(i, 2), k.P(TX + .5, TT + .5, TZ - .2)[1], K(t, 285.4 + sum(.22 * 1.32 ** j for j in range(i)), .4), .35, 6, i) for i in range(8)]))


SUN = (60, 36, .9)
def heli_far(t):
    """The helicopter's way back: from the light on the horizon to its hover over the tank, (x, y, z)."""
    a = [(289.7, (44, 62, 620)), (294.7, (40, 58, 330)), (298.1, (27, 50, 105)), (304.7, (20, 46, 72)), (309.2, (9.5, 42.5, 21)), (310.7, (7.6, 42, 8.6))]
    for (t0, p), (t1, q) in zip(a, a[1:]):
        if t <= t1: k = K(t, t0, t1 - t0); return tuple(lerp(x, y, k) for x, y in zip(p, q))
    return a[-1][1]


def clr(u): return ('dark', 'clear', min(1, .35 + .65 * u))
@shot(111)
def s111(c, t, u, lt):
    z = E(t, 291.9, .8); h = E(t, 290.3, .5); X, Y, Z = heli_far(t)
    def lt_(c, k): p = k.P(X, Y, Z); g = K(t, 291.6, 1.2); glow(c, p[0], p[1], 40 + 230 * g + 60 * u, '#FFF0C0', 255 * g); glow(c, p[0], p[1], 16 + 50 * g, '#FFFFFF', 255 * g)
    OUT(c, t, 0, ((TX - 1.2), 31.35, TZ - 4.6, lerp(12, 24, z), lerp(32.5, 38, z), 60, lerp(1050, 2300, z)), clr(u), act=[((TX, TZ - .05), lambda c, k: man(c, k, TX - .1, TT, TZ + .1, t, **dict(KNEEL, view='back', legs=((0, -10, 0), (0, 10, 0)), hands=(None, (lerp(60, 50, h), lerp(200, -140, h))))))], back=None, after=lt_, sun=(70, 20, .9 * u), rn=.16 * (1 - u), wind=.15, gold=.5 * u, bridge=0, lit=nolight, sky_speed=2)


@shot(112)
def s112(c, t, u, lt):
    X, Y, Z = heli_far(t); up = E(t, 295.0, .6)
    def hl(c, k): p = k.P(X, Y, Z); s = k.f / p[2]; glow(c, p[0], p[1], 420, '#FFD48A', 170); heli_front(c, p[0], p[1], s * 1.6, t, 3 * S1(t, 1.6))
    OUT(c, t, u, ((TX - 1.4, 31.4, TZ - 4.4, 13, 37, 60, 1350), (TX - 1.3, 31.2, TZ - 4.8, 12.5, 37.5, 60, 1500)), 'clear', act=[((TX, TZ - .05), lambda c, k: man(c, k, TX - .1, TT, TZ, t, view='back', crouch=215 * (1 - up), legs=((0, -10, 0), (0, 10, 0)), hands=((-60, 150), None)))], after=hl, sun=(70, 26, 1), gold=.7, rn=.05, wind=.1, bridge=0, sky_speed=2)


@shot(113)
def s113(c, t, u, lt):
    on = 299.55; k = E(t, 298.15, .4); wp = E(t, 298.65, .25) - E(t, 299.05, .25); pr = E(t, 299.35, .16); bokeh(c, t, '#8A7A62', '#3A3A38', 1.0); jx = 26 * S1(t, 34) * (298.5 < t < 299.0); phone(c, t, 900 + jx, lerp(1300, 610, k), .98 + .05 * u, lambda c: scr_low(c, t, .02, lit=True), -5 + jx * .2, '#FFD8A0', drops=14 if t < 298.8 else 7, torch=1.0 if t > on else 0); bighand(c, 560, lerp(1700, 1010, k), 150, 3.7)
    px, py = 900 + 24, 610 + 264; bighand(c, lerp(1900, px, max(pr, 0)), lerp(1250, py, pr), 40, 3.2); [splash(c, 900 + 200 * S1(i, 2), 500 + 60 * i, K(t, 298.55 + .1 * i, .4), .7, 8, i) for i in range(4)]; t > on and flash(c, .7 * PULSE(t, on, .12)); vignette(c, 1.0)


def phone_over(hx, hy, lit=1.0, rot=0.0, view='front'):
    sx = 84 if view == 'front' else 50
    def f(c): handheld(c, sx + hx, -724 + hy, 1.0, rot, lit=0); lit and (glow(c, sx + hx + 10, -724 + hy - 90, 300, '#FFFFFF', 235 * lit), glow(c, sx + hx + 10, -724 + hy - 90, 70, '#FFFFFF', 255 * lit))
    return f


def phone_wave(t): a = math.radians(-90 + 26 + 24 * S1(t, 7.4)); return 288 * math.cos(a), 288 * math.sin(a)


@shot(114)
def s114(c, t, u, lt):
    vx, vy = phone_wave(t); fl = 1.0 if S1(t, 31) + S1(t, 17) > -1.1 else .3; cl = t > 302.0; act = [((TX, TZ), lambda c, k: man(c, k, TX, TT, TZ, t, view='front', expr='hopeful' if not cl else 'worried', look=(.1, -.7), blink=0 if cl else blinkf(t), hands=((-170, 70), (vx, vy)), over=phone_over(vx, vy, fl, 30 * S1(t, 7.4))))]
    k = ((TX - .6, 29.2, 12.8, TX, 30.75, TZ, 1300), (TX - .4, 29.3, 12.2, TX, 30.8, TZ, 1350)) if not cl else ((TX - .3, 31.0, 9.2, TX + .02, 31.1, TZ, 1500), (TX - .2, 31.05, 8.9, TX + .02, 31.12, TZ, 1650))
    OUT(c, t, K(t, 300.27, 1.73) if not cl else K(t, 302, 2.67), k, 'clear', act=act, rn=.04, wind=.2, bridge=0, lamps=[lambda q: (500, 600, 900, '#FFC97E', .5), lambda q: (1150, 260, 600, '#FFFFFF', .5 * fl)], after=lambda c, q: rod(c, q, (TX - .75, TT, TZ + .02), (TX - .75, TT + .95, TZ + .02), .045, '#B4BCBF') if not cl else None, shake=2)


@shot(115)
def s115(c, t, u, lt):
    X, Y, Z = heli_far(t); q = ease(K(t, 305.6, 3.0)); lx, lz = lerp(24, TX, q), lerp(64, TZ + .4, q); die = t > 307.9; pl = 1 if t < 307.3 else (S1(t, 40) > 0) if not die else 0; ly = lerp(level(t), TT, K(t, 308.0, .6)); vx, vy = 130, -255
    def hl(c, k):
        p = k.P(X, Y, Z); s = k.f / p[2]; e = k.P(lx, ly, lz); a = math.degrees(math.atan2(e[1] - p[1], e[0] - p[0])); beam(c, p[0], p[1] - .5 * s, a, math.hypot(e[0] - p[0], e[1] - p[1]) * 1.06, 220 + 260 * q, .85); c.save(); c.translate(e[0], e[1]); c.scale(1, .32); glow(c, 0, 0, 240 + 520 * q, '#FFF3D0', 210); c.restore(); heli_front(c, p[0], p[1], s, t, 4 * S1(t, 1.4))
        for i in range(5): r_ = ((t * .7 + i / 5) % 1); g = k.P(X, level(t), Z); s2 = k.f / g[2]; c.drawOval(skia.Rect(g[0] - 14 * r_ * s2, g[1] - 14 * r_ * s2 * .16, g[0] + 14 * r_ * s2, g[1] + 14 * r_ * s2 * .16), stroke(4, '#F3F1E2', int(180 * (1 - r_))))
    OUT(c, t, u, ((TX - 1.3, 31.6, TZ - 5.0, 12, 36, 50, 1000), (TX - 1.2, 31.4, TZ - 4.6, 9, 37, 44, 1000)), ('clear', 'gold', .3 * u), act=[((TX, TZ - .05), lambda c, k: man(c, k, TX - .1, TT, TZ, t, view='back', hands=((-60, 190), (vx, vy)), over=phone_over(vx, vy, float(pl), 8)))], back=None, after=lambda c, k: (hl(c, k),), sun=(70, 26, 1), gold=.7, rn=0, bridge=0, sky_speed=2, shake=3 * q); flash(c, .92 * E(t, 308.75, .42), '#FFF8E6')


@shot(116)
def s116(c, t, u, lt):
    d = E(t, 309.25, .45); pk = E(t, 309.7, .4); OUT(c, t, u, ((TX - .1, 31.0, 9.6, TX, 30.85, TZ, 1350), (TX - .1, 31.0, 9.3, TX, 30.95, TZ, 1500)), ('clear', 'gold', .5), act=[((TX, TZ), lambda c, k: man(c, k, TX, TT, TZ, t, view='front', expr='hopeful' if t < 309.6 else 'relief', look=(0, -.6), blink=1 if 309.55 < t < 309.8 else 0, bob=-8 * E(t, 309.9, .4), hands=(None, (lerp(130, lerp(70, -60, pk), d), lerp(-250, lerp(120, 70, pk), d))), over=lambda c: pk < .85 and handheld(c, 84 + lerp(130, lerp(70, -60, pk), d), -724 + lerp(-250, lerp(120, 70, pk), d), 1 - .3 * pk, 0)))], lamps=[lambda k: (960, 420, 1300, '#FFF3D8', 1.0)], ambc='#E9D9BC', rn=0, bridge=0); glow(c, 960, 120, 900, '#FFF3D8', 90); [c.drawCircle((i * 173 + 30 * S1(t, 1, i)) % W, (i * 131 + t * 46) % H, 4 + i % 3, fill('#FFF6E0', 190)) for i in range(34)]


# ================================================================== the line
HOV = (7.4, 41.5, 8.0)
def cable(c, k, a, b, slack=0.0, t=0.0):
    p, q = k.P(*a), k.P(*b); mx, my = (p[0] + q[0]) / 2 + slack * 90 * S1(t, 2.1) + 60 * slack, (p[1] + q[1]) / 2 + 30 * slack; g = _poly([p[:2], (mx, my, q[0], q[1])], False); c.drawPath(g, stroke(9)); c.drawPath(g, stroke(4, '#C9CED2'))


def loose_sling(c, x, y, s, spin=0.0, buckle=0.0):
    """The open-ended rescue sling hanging from the hook."""
    c.save(); c.translate(x, y); c.scale(s, s); w = math.cos(spin); c.drawLine(0, -70, 0, -24, stroke(16)); c.drawPath(_poly([(-14, -24), (-14, 6, 6, 6), (20, 4, 18, -10)], False), stroke(15)); c.drawPath(_poly([(-14, -24), (-14, 6, 6, 6), (20, 4, 18, -10)], False), stroke(7, '#C9CED2'))
    for sx in (-1, 1): g = _poly([(0, 6), (sx * 60 * w, 60, sx * 74 * w, 150), (sx * 80 * w, 230, sx * 40 * w, 300)], False); c.drawPath(g, stroke(38)); c.drawPath(g, stroke(26, '#F07A1E')); c.drawPath(g, stroke(5, '#FFE3A8')); c.drawRect(skia.Rect(sx * 40 * w - 18, 292, sx * 40 * w + 18, 330), fill('#C9CED2')); c.drawRect(skia.Rect(sx * 40 * w - 18, 292, sx * 40 * w + 18, 330), stroke(6))
    c.restore()


def GOLD(t): return ('clear', 'gold', K(t, 309, 14))
@shot(117)
def s117(c, t, u, lt):
    q = ease(K(t, 310.85, 1.75)); y = lerp(39.4, 31.2, q); cx, cy, cz = HOV; sl = (lerp(cx - .1, TX + .55, q), y, lerp(cz - 1.0, TZ + .05, q)); f = E(t, 311.0, 1.4); r = E(t, 312.2, .4)
    k = (cx - 1.5, cy + .9, cz + .7, lerp(cx - .3, TX + .1, f), lerp(38, 30.3, f), lerp(cz - 1.6, TZ - .1, f), lerp(900, 1500, f))
    def ln(c, k): p = k.P(*sl); cable(c, k, (cx - .1, cy + .2, cz - 1.0), sl, .25, t); loose_sling(c, p[0], p[1], .0024 * k.f / p[2], t * 2.4)
    def door(c):
        a = 1 - f; c.save(); c.translate(-520 * f, -260 * f); c.drawRect(skia.Rect(-100, -100, 300, H + 400), fill('#E8621A')); c.drawRect(skia.Rect(-100, -100, 300, H + 400), stroke(16)); c.drawRect(skia.Rect(300, H - 150, W + 900, H + 500), fill('#4A5054')) ; c.drawRect(skia.Rect(300, H - 150, W + 900, H + 500), stroke(14)); tinted(c, '#E6D4B4', lambda c: H2(c, 520, 1330, t, s=.95, **crew(t, view='q', dir=1, lean=16, wh=((150, 130), (190, 60 + 14 * S1(t, 7))), look=(.5, .8)))); c.restore()
    OUT(c, t, 0, k, GOLD(t), act=[((TX, TZ), lambda c, k: man(c, k, TX - .1, TT, TZ, t, view='front', expr='hopeful', look=(.2, -.9), hands=((-160, 80), (lerp(120, 160, r), lerp(-230, -200, r)))))], after=lambda c, k: (ln(c, k), f < .98 and door(c)), rn=0, bridge=0, gold=.5, shake=3, chop=1.4)


def sling_hero(t): return dict(view='front')
CAMC = lambda x=0, z=0: ((TX - .5, 30.95, 9.9, TX, 30.7, TZ, 1350), (TX - .3, 30.95, 10.3, TX, 30.6, TZ, 1300))


@shot(118)
def s118(c, t, u, lt):
    g1, g2 = E(t, 313.05, .22), E(t, 313.3, .22); wr = E(t, 313.75, .45); jn = E(t, 314.3, .4); hy = lerp(-60, 90, wr)
    mxy = lambda a, b, q: (lerp(a[0], b[0], q), lerp(a[1], b[1], q)); arc = math.sin(math.pi * wr); hL = mxy(mxy((-20, 225), (212, 60), g1), (52, 88), max(jn, .6 * wr)); hR = mxy(mxy((20, 225), (62, 130), g2), (-52, 88), max(jn, .6 * wr)); ha = ((hL[0] - 170 * arc, hL[1] + 40 * arc), (hR[0] + 120 * arc, hR[1] + 40 * arc))
    def ov(c):
        if wr < .5: loose_sling(c, 170, -800 + 30 * S1(t, 3) * (1 - g1), .82, .5 * (1 - g2))
        else: harness(c, .35 + .55 * jn, 0)
    OUT(c, t, u, ((TX - .15, 30.75, 8.5, TX, 30.72, TZ, 1350), (TX - .3, 30.9, 9.4, TX, 30.65, TZ, 1300)), GOLD(t), act=[((TX, TZ), lambda c, k: (wr >= .5 and cable(c, k, (TX + .3, 36, TZ + .2), (TX, TT + 1.2, TZ + .25), .5, t), man(c, k, TX, TT, TZ, t, view='front', expr='determined', look=(.5 * (1 - wr), .5), blink=0, hands=ha, over=ov), wr < .5 and cable(c, k, (TX - .5, 36, TZ + .2), (TX - .3, TT + 1.51, TZ + .02), .5, t)))], rn=0, bridge=0, gold=.5, shake=3)


@shot(119)
def s119(c, t, u, lt):
    if t < 316.35:
        w = E(t, 315.0, .5) * (1 - E(t, 315.95, .4)); OUT(c, t, K(t, 314.83, 1.52), ((TX - 1.0, 31.1, 11.2, TX, 30.5, TZ, 1650), (TX - .9, 31.1, 11.0, TX, 30.5, TZ, 1650)), GOLD(t), act=[((TX, TZ), lambda c, k: (cable(c, k, (TX + .9 + w, 38, TZ + .2), (TX + .1 * w, TT + 1.2, TZ + .2), .6 + w, t), man(c, k, TX, TT, TZ, t, view='q', dir=1, lean=-22 * w + 3 * S1(t, 6) * w, expr='pain', legs=((0, -80 * w, 0), (0, 90 * w, 0)), wh=((60, 95), (-10, 95)), over=lambda c: harness(c, .75, 0, 'q'))))], rn=0, bridge=0, gold=.5, shake=9 * w + 2, roll=-6 * w, spr=.6 * w)
    elif t < 317.4:
        b = E(t, 316.5, .12); st = E(t, 316.95, .2); z = 3.1; m = mood(GOLD(t)); c.drawRect(skia.Rect(0, 0, W, H), lgrad(0, 0, 0, H, [m[1], m[2]])); H2(c, 960, 540 + 640 * z, t, s=z, view='front', expr='determined', bob=0, hands=((lerp(20, 44, b) - 0 * st, 90), (lerp(-20, -44, b) + 60 * st, 90 + 20 * st)), over=lambda c: harness(c, .8 + .2 * b, b)); light(c, m[5], [(960, 300, 1200, '#FFE9B8', .8)], (-50, -50, W + 50, H + 50)); f = PULSE(t, 316.6, .12) if t > 316.6 else 0; f and glow(c, 960, 540, 330, '#FFFFFF', 255 * f); rain(c, t, .06, .3); vignette(c, .8)
    else:
        r = E(t, 317.42, .16); nd = math.sin(math.pi * K(t, 317.6, .3)); cr = E(t, 317.85, .15)
        def up(c, k): x, y, d = k.P(HOV[0] + 1.5, 36.8, TZ - 5); s = k.f / d; heli(c, x, y, s, t, d=-1, door=True, man_=lambda c: C.draw(c, -.2, -.75, HM * 1.0, pose(t, **crew(t, view='front', hands=((-120, -200 * cr + 40), (60, 200)))))); cable(c, k, (HOV[0] + 1.4, 38, TZ - 5), (TX, TT + 1.2, TZ + .2), .5, t)
        OUT(c, t, 0, (TX - .7, 29.75, 9.9, TX + .15, 31.35, TZ, 1000), GOLD(t), act=[((TX, TZ), lambda c, k: (up(c, k), man(c, k, TX, TT, TZ, t, view='q', dir=1, expr='determined', look=(.3, -.9 + 1.2 * nd), head_tilt=6 * nd, hands=((50, 110), (lerp(20, 190, r), lerp(200, -190, r))), over=lambda c: harness(c, 1, 1, 'q'))))], rn=0, bridge=0, gold=.5, shake=2)


def rise(t):
    """Height of his boots above the sea-level zero: on the tank until 318.6, then up with the winch into the helicopter."""
    return TT if t < 318.6 else TT + .55 * E(t, 318.6, .75) + max(0, t - 319.0) * (1.05 if t < 323 else 1.05) - 0


def climb_heli(t): return 41.5 + 1.5 * max(0, t - 319.9)
@shot(120)
def s120(c, t, u, lt):
    dn = E(t, 318.28, .32); y = rise(t); hl = E(t, 318.42, .2) * (1 - E(t, 318.62, .1)); tl = E(t, 318.65, .6); cy = lerp(30.72, 29.75, dn) + (y - TT) * .9
    kw = dict(view='q', dir=1, expr='determined', hands=GRIP, legs=((0, -20, 60 * hl), (0, 20, 60 * hl)) if t < 318.62 else ((0, -40 + 14 * S1(t, 3), 20), (0, 20 + 14 * S1(t, 3, 1), 0)), shadow=t < 318.6, bob=0, over=lambda c: (harness(c, 1, 1, 'q'), ring_cable(c)))
    OUT(c, t, 0, (TX - .5, cy + .25, 8.9, TX, cy, TZ, 1250), GOLD(t), act=[((TX, TZ), lambda c, k: (cable(c, k, (TX + .1, y + 9, TZ + .1), (TX, y + 1.2, TZ + .2), 0, t), man(c, k, TX, y, TZ, t, **kw)))], rk=dict(sway=-.12 * tl), rn=0, bridge=0, gold=.5, shake=3 + 7 * PULSE(t, 318.2, .1) * (t > 318.2), after=lambda c, k: t > 318.6 and [c.drawCircle(k.P(TX, y, TZ)[0] + 24 * i - 40, k.P(TX, y, TZ)[1] + 340 * ((t * 1.7 + i * .3) % 1) ** 2, 6, fill('#DCEAEC', 230)) for i in range(4)])


def ring_cable(c): c.drawLine(0, -650, 0, -742, stroke(14)); c.drawLine(0, -650, 0, -742, stroke(6, '#C9CED2')); c.drawCircle(0, -668, 17, stroke(14)); c.drawCircle(0, -668, 17, stroke(6, '#C9CED2'))
GRIP = ((58, 18), (-58, -16))
def hung(c, k, X, Y, Z, t, spin=0, **kw): p = k.P(X, Y + 1.25, Z); man(c, k, X, Y, Z, t, view=('q', 'side', 'q', 'back')[int(spin) % 4], dir=(1, -1, -1, 1)[int(spin) % 4], hands=GRIP, legs=((0, -40 + 20 * S1(t, 2.4), 20), (0, 30 + 20 * S1(t, 2.4, 1), 0)), shadow=0, over=lambda c: (harness(c, 1, 1, 'q'), ring_cable(c)), **kw)


def wash(c, k, X, Z, t, a=1.0):
    L = level(t); g = k.P(X, L, Z); s = k.f / max(1, g[2])
    for i in range(6): r = (t * .6 + i / 6) % 1; k.on(c, (X, L + .02, Z), (1, 0, 0), (0, 0, 1)); c.drawCircle(0, 0, 3 + 12 * r, stroke(.22, '#FFF6DE', int(200 * a * (1 - r)))); c.restore()


@shot(121)
def s121(c, t, u, lt):
    y = rise(t); hy = max(41.5, y + 8.4); q = ease(u); OUT(c, t, 0, (lerp(TX - 1.6, -26, q), lerp(y + 1.6, 52, q), lerp(TZ - 6, -36, q), lerp(TX, 14, q), lerp(y + 1.2, 33, q), lerp(TZ, 24, q), 1050), 'gold', act=[], after=lambda c, k: (wash(c, k, TX, TZ, t), cable(c, k, (TX, hy + .6, TZ), (TX, y + 1.25, TZ), 0, t), hung(c, k, TX, y, TZ, t, 0, expr='surprised', blink=0, look=(.2, .8)), heli_at(c, k, TX + .3, hy, TZ, t, d=1, bank=2 * S1(t, 1.2), door=True)), sun=(90, 40, 1), gold=1.0, rn=0, bridge=0, deb=0, amb=.7)


@shot(122)
def s122(c, t, u, lt):
    y = lerp(40, 58, ease(u)); hd = E(t, 323.1, .6); L = level(t)
    def feet(c, k):
        sw = 24 * S1(t, 1.7)
        for sx in (-1, 1): boot_top(c, 960 + sx * 130 + sw, 930 + 30 * S1(t, 1.7, sx), 1.25, 4 * sx + sw * .3)
    OUT(c, t, 0, (TX + 1.5, y, TZ - 7.5 - 3 * u, lerp(3, .5, u), 25, 8.5, 1150), 'gold', act=[], after=lambda c, k: feet(c, k), gold=.35, rn=0, bridge=0, sun=None, chop=1.2, roll=6 * S1(t, .5), back=lambda c, k: None, deb=0, mid=lambda c, k: (debris(c, k, t, L, -16, 30, (-9, -1), 8, 2.2), wash(c, k, TX, TZ, t, .6)), amb=.55)


def cabin(c, t, u, z=1.0, close=False, expr='sad', blink=None, **kw):
    """Inside the open door of the rescue helicopter: the drowned city and the tower outside, he sits on the sill with the blanket on."""
    pr = K(t, 327.67, 13); c.save(); c.translate(W / 2, H / 2); c.scale(z, z); c.translate(-W / 2 + kw.pop('dx', 0), -H / 2 + kw.pop('dy', 0) + 5 * S1(t, 8)); c.save(); c.clipRect(skia.Rect(330, 60, 1650, 980)); q = K(t, 330, 4.6)
    c.save(); c.translate(-40, 0); OUT(c, t, 0, (lerp(46, 86, q), lerp(60, 56, q), lerp(20, 45, q), lerp(158, 164, q), 42, 95, lerp(1100, 1500, q)), 'gold', show_roof=False, tw=True, gold=.9, rn=0, sun=(260, 48, .9), vig=0, amb=.4, act=[] if close else [(60, lambda c, k: [boat(c, k, lerp(74, 80, q) + 16 * i, 58 + 12 * i, level(t), t, d=1 if i else -1, lamp=0) for i in range(2)])]); c.restore(); c.restore()
    P = skia.Path(); P.setFillType(skia.PathFillType.kEvenOdd); P.addRect(skia.Rect(-900, -700, W + 900, H + 700)); P.addRRect(skia.RRect.MakeRectXY(skia.Rect(330, 60, 1650, 980), 70, 70)); c.drawPath(P, fill('#5B4A42')); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(330, 60, 1650, 980), 70, 70), stroke(26)); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(318, 48, 1662, 992), 78, 78), stroke(12, '#E8621A')); c.drawRect(skia.Rect(-900, 980, W + 900, H + 700), fill('#3A3432')); c.drawLine(-900, 980, W + 900, 980, stroke(14)); [c.drawLine(x, 400, x, 700, stroke(20, '#8E989C')) for x in (240, 1740)]
    kw = dict(dict(view='q', dir=1, sit=215, expr=expr, look=(.7, .1), hands=((40, 170), (6, 95)), bob=5 * S1(t, 2.1)), **kw); blink is not None and kw.update(blink=blink); H2(c, 800, 1300, t, s=1.0, over=lambda c: blanket(c, t, 0, .4, 'q'), **kw)
    if not close: c.save(); c.translate(1270, 985); [(c.drawPath(_poly([(sx * 10, 0), (sx * 90, -50, sx * 120, 0), (sx * 60, 22, sx * 10, 0)]), fill('#F07A1E')), c.drawPath(_poly([(sx * 10, 0), (sx * 90, -50, sx * 120, 0), (sx * 60, 22, sx * 10, 0)]), stroke(8))) for sx in (-1, 1)]; c.drawRect(skia.Rect(-16, -14, 16, 12), fill('#C9CED2')); c.drawRect(skia.Rect(-16, -14, 16, 12), stroke(6)); c.restore()
    light(c, '#D8B690', [(1100, 420, 1300, '#FFE2AE', .9)], (-900, -700, W + 900, H + 700)); glow(c, 1500, 240, 900, '#FFC26A', 70); c.restore(); vignette(c, .9)


@shot(123)
def s123(c, t, u, lt):
    if t < 330.0:
        q = K(t, 327.67, 2.33); y = lerp(50.6, 52.9, ease(K(t, 327.7, 1.1))); inn = E(t, 328.9, .7); hy = 54.0; a = lerp(-1.2, -.5, ease(q)); X, Z = 14, 4
        def hl(c, k):
            p = k.P(X, hy, Z); s = k.f / p[2]
            def m_(c):
                for px, d_ in ((-.95, 1), (.42, -1)): C.draw(c, px, -.72, HM * .95, pose(t, **crew(t, view='q', dir=d_, lean=16, wh=((130 * d_, 120), (160 * d_, 100)))))
                inn > .55 and C.draw(c, -.25, -.72, HM * .95, pose(t, view='q', dir=1, crouch=150, legs=((0, -120, 0), (0, 60, 0)), lean=16 * (1 - inn), expr='tired', hands=((90, 60), (140, 40))))
            heli(c, p[0], p[1], s, t, d=1, bank=3 * S1(t, 1.2), door=True, man_=m_)
            if inn <= .55: g = k.P(X - .25, y, Z); yy = lerp(y, hy + .4, inn); cable(c, k, (X - .25, hy + 3.0, Z), (X - .25, yy + 1.2, Z), 0, t); hung(c, k, X - .25, yy, Z - .3, t, 0, expr='pain')
        OUT(c, t, 0, (X + 12 * math.sin(a), lerp(51.5, 54.6, ease(q)), Z - 12 * math.cos(a), X + .4 * (1 - q), lerp(53.6, 55.1, q), Z, lerp(1000, 1350, ease(q))), 'gold', act=[], after=hl, gold=.9, rn=0, bridge=0, sun=(90, 50, 1), mid=lambda c, k: [boat(c, k, x, z_, level(t), t, d=d, lamp=.4) for x, z_, d in ((30, 24, -1), (-18, 27, 1))], tw=True)
    else: cabin(c, t, K(t, 330, 2.73), 1.0 + .06 * K(t, 330, 2.73)); fade(c, 1 - E(t, 330.0, .22), '#C08A5A')


@shot(124)
def s124(c, t, u, lt): b = math.sin(math.pi * E(t, 332.8, 1.3)); cabin(c, t, u, 1.75 + .1 * ease(u), True, 'sad' if t < 333.6 else 'smile', 1 if 333.35 < t < 333.6 else 0, dx=70, dy=-130, bob=5 + 16 * b, look=(.6, .3 - .7 * E(t, 333.3, .5)))


# ================================================================== under the water
@shot(125)
def s125(c, t, u, lt):
    """Down the front of his building, 26.7 m to 14.0 m, a stop at his window, then a tilt to the street. Murky green, never black."""
    d = ease(K(t, 334.47, 5.33)); y = lerp(26.7, 14.0, d); tl = ease(K(t, 339.75, .8)); X, Y, w, h = W5R; cx = lerp(X + 1.8, X + w / 2 + .3, d); k = Cam((cx, y, lerp(-8.4, -6.2, d)), (lerp(lerp(cx - .5, X + w / 2, d), X + 2.6, tl), lerp(y - .15, 2.0, tl), lerp(-1.0, -4.6, tl)), 1050, 1.4 * S1(t, .7), 0, t); dp = (26.7 - y) / 12.7
    top = mix('#C9A860', '#6E8A58', min(1, dp * 1.6)); bot = mix('#4C6A4A', '#2C4836', dp); gr = mix('#6F8A5E', '#3C5C46', dp); k.begin(c); c.drawRect(skia.Rect(-400, -400, W + 400, H + 400), lgrad(0, 0, 0, H, [mix(top, bot, .25 + .35 * dp), bot])); hz = (gr, lambda q: 1 - math.exp(-max(0, q - 3) / 13)); hz2 = (mix(gr, '#24402F', .3), lambda q: 1 - math.exp(-max(0, q - 3) / 13))
    F.quad(c, k, [(-60, 0, -40), (60, 0, -40), (60, 0, 0), (-60, 0, 0)], fill(mix(gr, '#5A6350', .35)))
    # the street: shapes a step darker than the water around them, a faint light on their roofs
    if tl > 0 or dp > .55:
        for zz in (-9.6, -3.4): F.quad(c, k, [(-60, .02, zz), (60, .02, zz), (60, .02, zz + .35), (-60, .02, zz + .35)], fill(mix(gr, '#24382C', .45)))
        for x in range(-24, 25, 4): F.quad(c, k, [(x, .02, -6.6), (x + 1.8, .02, -6.6), (x + 1.8, .02, -6.35), (x, .02, -6.35)], fill(mix(gr, '#9AAA84', .4)))
        cc = mix(gr, '#1C3026', .62)
        for x, z, yw in ((X + 5.6, -4.9, 24), (X - 2.6, -8.0, -14), (X + 10.5, -8.4, 60)):
            car(c, k, x, z, .4, t, cc, yw, 0, 0, floor=True, lamps=(mix(gr, '#B9C896', .3), mix(gr, '#6E4A38', .4))); F.quad(c, k, [(x - 1.0, 1.97, z - .55), (x + .4, 1.97, z - .55), (x + .4, 1.97, z + .55), (x - 1.0, 1.97, z + .55)], fill(mix(gr, '#B9C896', .5), 150))
        a, b = (X - 1.2, .5, -3.0), (X + 4.4, .75, -6.6); rod(c, k, a, b, .12, cc); rod(c, k, (a[0], a[1] + .1, a[2]), (b[0], b[1] + .1, b[2]), .03, mix(gr, '#C4D29E', .5)); obox(c, k, (b[0] + .5, .8, b[2] - .35), (1.7, .6, .6), 33, 0, 0, cc, dict(top=lambda c, w_, h_, q: [c.drawCircle(.35 + i * .5, h_ / 2, .19, fill(mix(gr, '#16241C', .6))) for i in range(3)], side=lambda c, w_, h_, q: [c.drawCircle(.35 + i * .5, h_ / 2, .19, fill(mix(gr, '#16241C', .6))) for i in range(3)]))
    fa = F._HB.f['front']; own_ = W5
    def art(c, ww, hh, y0, q, hzf):
        for (x, yy, a, b_, j, r_) in fa['win']:
            r = skia.Rect(x, yy, x + a, yy + b_); mine = (j == 4 and r_ == own_[5]); c.drawRect(r, fill(hzf('#1E3A38' if not mine else '#2A4A44')))
            if mine or r_ > .6:
                sw = .16 * S1(t, 1.5, x); c.save(); c.clipRect(r); L_ = _poly([(x, yy + b_), (x + a * .46, yy + b_), (x + a * .38 + sw, yy + b_ * .5, x + a * .44 + sw * 1.6, yy), (x, yy)]); c.drawPath(L_, fill(hzf('#A8674A') if not mine else mix(hzf('#C07A54'), '#C07A54', .55))); c.drawPath(L_, stroke(.05, hzf('#4A3024')))
                if mine: R_ = _poly([(x + a, yy + b_), (x + a * .72, yy + b_), (x + a * .78 + sw, yy + b_ * .5, x + a * .74 + sw * 1.6, yy), (x + a, yy)]); c.drawPath(R_, fill(mix(hzf('#C07A54'), '#C07A54', .55))); c.drawPath(R_, stroke(.05, hzf('#4A3024')))
                c.restore()
            c.drawRect(r, stroke(.16, hzf('#22302A'))); c.drawRect(r, stroke(.08, hzf('#C9CDB8') if mine else hzf('#8D8F7C'))); c.drawLine(x + a / 2, yy, x + a / 2, yy + b_, stroke(.06, hzf('#C9CDB8') if mine else hzf('#8D8F7C')))
        for j in range(1, 9): c.drawLine(0, j * 3, ww, j * 3, stroke(.12, hzf('#6E6756')))
        for i in range(30): xx = (i * 2.63) % ww; yy = (i * 3.71) % 23; c.drawOval(skia.Rect(xx, yy, xx + 1.1, yy + .3), fill(hzf('#5A6B45'), 130))
    box(c, k, -11, 11, 0, ROOF, 0, 14, '#A39A8A', .06, dict(front=art), haze=hz); box(c, k, -11, 11, ROOF, WALL, 0, .3, '#A29A8B', .05, haze=hz); 
    # surface, the last sun, the helicopter's shadow passing to the right
    if dp < .75:
        q = k.P(cx, 26.72, -3)[1]; a = 1 - dp / .75; c.drawRect(skia.Rect(-400, -500, W + 400, q + 90), lgrad(0, q - 500, 0, q + 90, [('#FFD98E', int(210 * a)), ('#FFD98E', 0)])); [c.drawPath(_poly([(x_, q - 40 + 14 * S1(t, 2, x_ * .01)), (x_ + 90, q - 66 + 14 * S1(t, 2.4, x_ * .01), x_ + 180, q - 40 + 14 * S1(t, 2, x_ * .01 + 1.8))], False), stroke(9, '#FFF0C0', int(200 * a))) for x_ in range(-300, W + 300, 180)]; hx = lerp(200, 2500, K(t, 334.5, 2.6)); c.save(); c.translate(hx, q - 70); c.drawOval(skia.Rect(-170, -26, 150, 26), fill('#2B3626', int(150 * a))); c.drawRect(skia.Rect(-330, -8, -120, 8), fill('#2B3626', int(150 * a))); c.drawOval(skia.Rect(-330, -9, 330, 9), fill('#2B3626', int(90 * a))); c.restore()
    c.restore()
    for i in range(5): x_ = -200 + i * 480 + 60 * S1(t, .4, i); c.drawPath(_poly([(x_ + 200, -20), (x_ + 330, -20), (x_ + 120, H + 20), (x_ - 200, H + 20)]), plus(lgrad(0, 0, 0, H, [('#FFE7A8', int(lerp(64, 22, dp) * (1 - .4 * tl))), ('#FFE7A8', 0)])))
    r = random.Random(4)
    for i in range(90): z_ = r.uniform(.4, 2.2); x_ = (r.uniform(0, W + 200) + t * 46 * z_) % (W + 200) - 100; y_ = (r.uniform(0, H + 200) - y * 105 * z_ * -1 * -1 + 3000 + 12 * S1(t, .9, i)) % (H + 200) - 100; c.drawCircle(x_, y_, 2.6 * z_, fill('#D9DDB4', 120))
    for i in range(16): x_ = 200 + (i * 97) % 1500 + 24 * S1(t, 3, i); y_ = H - (t * (160 + 12 * i) + i * 170) % (H + 200); c.drawCircle(x_, y_, 6 + i % 4 * 4, stroke(3.5, '#DCEBD2', 150))
    def fl(t0, y_, f, v=240): q = (t - t0) * v - 300; -300 < q < W + 300 and (c.save(), c.translate(q, y_ + 26 * S1(t, 1.4, t0)), c.rotate(22 * S1(t, 1.1, t0)), f(), c.restore())
    pp = lambda: (c.drawRect(skia.Rect(-46, -32, 46, 32), fill('#B9C29A')), c.drawRect(skia.Rect(-46, -32, 46, 32), stroke(5, '#26382C'))); fl(334.6, 760, pp, 330); fl(336.6, 330, pp, 280); fl(338.4, 820, pp, 300); fl(334.3, 640, lambda: (c.drawRect(skia.Rect(-190, -52, 190, 52), fill('#7C4A38')), c.drawRect(skia.Rect(-190, -52, 190, 52), stroke(9, '#26382C')), S.text(c, 'BAKERY', 0, 24, 66, '#C9CDA8')), 430)
    c.drawRect(skia.Rect(0, 0, W, H), fill('#2F5240', 26)); vignette(c, .8)


# ================================================================== the rescue tower
PCX, PCZ, PY = 160.0, 93.5, 44.0; RZ = 105.6; HERO_X = 158.0; BLX = 156.9; RR = 7.0
def pad(c, k, t, act=(), heli_k=None, blank=1.0):
    """Landing pad on top of the tower: yellow danger ring, lamps, rail. act: [(z, draw)]."""
    k.on(c, (150, PY, 84), (1, 0, 0), (0, 0, 1)); c.drawRect(skia.Rect(0, 0, 22, 22), fill('#8E8C82')); [c.drawLine(i * 3.6, 0, i * 3.6, 22, stroke(.05, '#77756C')) for i in range(1, 7)]; [c.drawLine(0, i * 3.6, 22, i * 3.6, stroke(.05, '#77756C')) for i in range(1, 7)]
    for i in range(7): x, z, q = (i * 5.3) % 19 + 1.5, (i * 7.7) % 18 + 2, .5 + .3 * (i % 3); c.drawOval(skia.Rect(x - q + .15 * S1(t, 6, i), z - q * .5, x + q * 1.4, z + q * .5), fill('#C9B48C', 110))
    c.drawCircle(PCX - 150, PCZ - 84, RR, stroke(.42, '#2A2A2E')); c.drawCircle(PCX - 150, PCZ - 84, RR, stroke(.3, '#F2C230')); c.save(); c.translate(PCX - 150, PCZ - 84); c.scale(1, -1); [c.drawLine(sx * 1.1, -1.7, sx * 1.1, 1.7, stroke(.5, '#E9E4D4')) for sx in (-1, 1)]; c.drawLine(-1.1, 0, 1.1, 0, stroke(.5, '#E9E4D4')); c.restore(); c.restore()
    for i in range(12): a = i * math.pi / 6; p = k.P(PCX + (RR + .5) * math.cos(a), PY + .08, PCZ + (RR + .5) * math.sin(a)); p[2] > .5 and (c.drawCircle(p[0], p[1], .13 * k.f / p[2], fill('#FFB24A')), c.drawCircle(p[0], p[1], .13 * k.f / p[2], stroke(2)), glow(c, p[0], p[1], .42 * k.f / p[2], '#FF9A2E', 190))
    s = 1 if math.cos(k.yaw) > 0 else -1; it = list(act)
    def rl(c):
        for h in (.55, 1.1): rod(c, k, (150, PY + h, RZ), (171.8, PY + h, RZ), .045, '#D8DCD6')
        for x in np.arange(150, 172, 1.8): rod(c, k, (x, PY, RZ), (x, PY + 1.1, RZ), .04, '#B4BCBF')
        blank > 0 and railblanket(c, k, t)
    def sides(c): [rod(c, k, (x, PY + 1.1, 84.4), (x, PY + 1.1, RZ), .045, '#D8DCD6') for x in (150.2, 171.8)]; [rod(c, k, (x, PY, z), (x, PY + 1.1, z), .04, '#B4BCBF') for x in (150.2, 171.8) for z in np.arange(84.4, RZ, 2.6)]
    it.append((RZ, rl)); it.append((84.2 if s > 0 else 84.3, sides))
    if heli_k is not None: it.append((PCZ, lambda c: heli_at(c, k, PCX, PY + .02 + heli_k, PCZ, t, d=1, door=True)))
    for z, f in sorted(it, key=lambda q: -q[0] * s): f(c)


def railblanket(c, k, t):
    """The blanket hung on the rail, its edge tucked under the pipe; only the free corner moves."""
    f = .05 * S1(t, 6); g = .16 * S1(t, 5, 1); P = lambda x, y, z=0: k.P(BLX + x, PY + y, RZ - .06 + z)[:2]
    if k.P(BLX, PY, RZ)[2] < .3: return
    a, b, d, e = P(-.55, 1.14), P(.45, 1.14), P(.5 + g, .42 + f), P(-.55 + f, .36); m = P(0 + g * .5, .34 - f); p = _poly([a, b, d, (*m, *e)]); s = k.ppm(BLX, PY + 1, RZ); c.drawPath(p, fill('#8D949B')); c.drawPath(p, stroke(max(3, .025 * s))); u_, v_ = P(.48 + g * .8, .55 + f), P(-.55 + f, .49); c.drawLine(*u_, *v_, stroke(max(3, .035 * s), '#C9CED2')); c.drawLine(*P(-.55, 1.12), *P(.45, 1.12), stroke(max(4, .06 * s))); c.drawLine(*P(-.55, 1.12), *P(.45, 1.12), stroke(max(2, .035 * s), '#A9B0B6'))


def TOP(c, t, u, k, m, act=(), heli_k=None, blank=1.0, wv=0.0, **kw):
    """One shot on the pad. act: [(z, draw(c, cam))]; wv 0..1: how far the second wall of water has come in from the horizon."""
    def back(c, cam):
        if wv <= 0: return
    def far_w(c, cam):
        if wv <= 0 or math.cos(cam.yaw) < 0: return
        L = level(t); z0 = lerp(560, 205, wv); X_ = np.arange(-420, 760, 7); n1 = lambda x: .5 * S1(x, .021, 1) + .3 * S1(x, .057, 2 + t * .5) + .2 * S1(x, .131, t)
        H_ = [15.0 + 4.6 * n1(x) for x in X_]; P = [cam.P(x, L + h, z0 + 16 * S1(x, .013)) for x, h in zip(X_, H_)]; B_ = [cam.P(x, L, z0 + 16 * S1(x, .013) - 14) for x in X_]; hy = cam.horizon(); s = cam.f / P[len(P) // 2][2]
        c.drawPath(_poly([(p[0], p[1]) for p in P] + [(W + 900, hy - 2), (-900, hy - 2)]), fill(mix(mood(m)[4], '#6E7466', .3)))
        for i, p in enumerate(P):      # spray thrown up behind the crest
            v = abs(S1(i, 2.399)); v > .55 and c.drawCircle(p[0], p[1] - 2.0 * s * v, (2.2 + 3.6 * v + .8 * S1(t, 3, i)) * s, fill('#D9DDD2', 60))
        g = _poly([p[:2] for p in P] + [p[:2] for p in B_[::-1]]); y0, y1 = min(p[1] for p in P), max(p[1] for p in B_); c.drawPath(g, lgrad(0, y0, 0, y1, ['#83866F', '#54583F', '#34372B'])); c.drawPath(g, stroke(max(3, .5 * s)))
        for i, (p, b) in enumerate(zip(P, B_)):
            q = .3 + .5 * abs(S1(i, 1.3)); i % 2 and c.drawLine(p[0], p[1] + 1.2 * s, lerp(p[0], b[0], q), lerp(p[1], b[1], q), stroke(max(2, .7 * s), '#B9BEA6' if i % 4 == 1 else '#2B2E24', 150))
        for lay, (dk, dy, rr) in enumerate((('#AEB4A2', 4.2, 4.2), ('#F1F3E8', .8, 3.6))):
            for i in range(2 * len(P) - 2): a, b = P[i // 2], P[i // 2 + 1]; f_ = (i % 2) / 2; v = abs(S1(i, 2.399 + lay)); c.drawCircle(lerp(a[0], b[0], f_) + .8 * s * S1(t, 4, i), lerp(a[1], b[1], f_) + (dy + 2.2 * v + .5 * S1(t, 5, i * 1.7)) * s, rr * (.45 + .75 * v) * s, fill(dk))
        for lay in (0, 1):
            for i in range(2 * len(B_) - 2): a, b = B_[i // 2], B_[i // 2 + 1]; v = abs(S1(i, 1.9 + lay)); c.drawCircle((a[0] + b[0]) / 2 if i % 2 else a[0], a[1] + (.6 - lay) * s, (1.2 + 1.6 * v) * s, fill(('#9BA08E', '#D3D7C8')[lay]))
    mid_ = None; OUT(c, t, u, k, m, show_roof=False, tw=True, act=[(0, lambda c, cam: pad(c, cam, t, [(z, (lambda f: lambda c: f(c, cam))(f)) for z, f in act], heli_k, blank))], back=None, **dict(dict(rn=0, wind=.3, sun=None), **kw, waves=far_w, skip=lambda b: 108 < b.z0 < 330 and 95 < b.x1 and b.x0 < 330 and b.h > 31))


def pman(t, X, Z, over=None, **kw): return (Z, lambda c, k: man(c, k, X, PY, Z, t, None, over, **kw))
def bl(t, **a): return lambda c: blanket(c, t, **dict(dict(wind=1.3), **a))


@shot(126)
def s126(c, t, u, lt):
    dn = 1.1 * (1 - E(t, 339.9, .92)) if t < 340.8 else 0; g = K(t, 341.6, 1.03); stp = K(t, 341.2, .4); z = lerp(94.9, 96.0, stp) + 4.2 * g; m = lambda dx: dict(legs=walk(t * 11, 1.2)['legs']) if g > 0 else dict(legs=((0, -20, 0), (0, 20, 60 * math.sin(math.pi * stp))))
    f = E(t, 341.45, .55); OUTK = (lerp(159.2, 157.6, f), lerp(44.55, 45.5, f), lerp(99.6, 105.0, f), lerp(159.8, 158.9, f), lerp(44.75, 45.0, f), 95.4, 1000)
    on = t >= 341.1; act = ([pman(t, 159.3 - .9 * g, z, bl(t, wind=2.0), view='front', expr='relief', look=(0, .3), lean=0, head_tilt=0, crouch=26 * (1 - g * .4), blink=blinkf(t), hands=((30, 190), (-30, 100)), **m(0)), (z - .25, lambda c, k: man(c, k, 160.45 - .9 * g, PY, z - .25, t, **crew(t, view='q', dir=-1, crouch=26 * (1 - g * .4), wh=((-150, 90), (-60, 180)), **m(1))))] if on else [])
    TOP(c, t, 0, OUTK, 'gold', act, heli_k=dn, blank=0, gold=.9, shake=4 * PULSE(t, 340.8, .15) * (t > 340.8), after=lambda c, k: [c.drawPath(_poly([(q - 50, 0), (q, -16, q + 50, 0)], False), stroke(5, '#FFF0CC', 0)) for q in (0,)])


@shot(127)
def s127(c, t, u, lt):
    if t < 344.92:
        g = K(t, 342.63, .6); z = lerp(100.35, RZ - .55, ease(g) if g < 1 else 1); x = lerp(158.4, HERO_X, g); sl = E(t, 343.65, .22); pin = E(t, 344.0, .3); has = t < 343.95; f = E(t, 343.4, 1.3); up = E(t, 344.62, .22)
        wk = walk(t * 10, 1.1) if g < 1 else {}; act = [pman(t, x, z, bl(t, slip=sl * .9, wind=2.4) if has else None, view='front', expr='relief' if t < 344.6 else 'surprised', blink=0, look=(0, .7 - .9 * up), hands=((20, 190), (-20, 100)) if t < 343.2 else ((lerp(-30, -60, 1), lerp(130, 150, 1)), (lerp(20, 95, sl), lerp(100, 60, sl))) if t < 343.95 else ((-60, 150), (lerp(150, 175, pin), lerp(60, 90, pin))) if t < 344.55 else ((-60, 150), None), **wk), (z - .5, lambda c, k: man(c, k, x + lerp(1.15, 1.7, g), PY, z - .4, t, **crew(t, view='q', dir=-1, wh=((-150, 90), None) if g < 1 else None, **wk)))]
        k = (157.0, 45.9, 109.6, lerp(158.4, 157.9, f), lerp(45.2, 45.45, f), 104, lerp(1000, 1350, f)); wp = E(t, 344.8, .12); TOP(c, t, 0, k, ('gold', 'grey2', K(t, 343.4, 2.2)), act, heli_k=0, blank=pin, gold=.6, wind=.4); wp and streaks(c, wp)
    else:
        q = 1 - E(t, 344.92, .18); cl = K(t, 345.0, 3.2); TOP(c, t, 0, (HERO_X + .6 - 1.5 * q, 46.4, RZ + .3, HERO_X + 30 - 120 * q, lerp(44.0, 42.6, cl), RZ + 100, 1100 + 260 * cl), ('grey2', 'dark', .5 * cl), [], blank=0, wv=.16 + .5 * cl, rn=.12 * cl, shake=3 + 5 * cl); q > .02 and streaks(c, q); fade(c, K(t, 348.05, .16))


def streaks(c, a): [c.drawRect(skia.Rect(-10, i * 54, W + 10, i * 54 + 26 + (i * 17) % 20), fill('#D9D2C0' if i % 2 else '#6E7270', int(150 * a))) for i in range(20)]


ENDM = ('grey2', 'dark', .55)
def rim(c, k, X, Z): p = k.P(X, PY + 1.4, Z); s = k.ppm(X, PY, Z); glow(c, p[0] - .1 * s, p[1], 1.1 * s, '#C9DB5C', 60)
def endman(t, X, **kw): return pman(t, X, RZ - .55, **kw)


@shot(128)
def s128(c, t, u, lt):
    tr = E(t, 348.4, .55); hd = E(t, 348.9, .5); v = 'back' if tr < .35 else 'side' if tr < .6 else 'q'
    TOP(c, t, u, ((158.3, 45.0, 101.3, 157.9, 45.35, RZ, 1300), (158.2, 45.05, 102.0, 157.8, 45.4, RZ, 1450)), ENDM, [endman(t, HERO_X, view=v, dir=1, expr='sad' if tr < .7 else 'determined', look=(.5, .5 * (1 - hd)), head_tilt=5 * (1 - hd), blink=blinkf(t) if t > 350 else 0)], wv=.68 + .1 * u, rn=.14, after=lambda c, k: rim(c, k, HERO_X, RZ), lamps=[lambda k: (960, 420, 900, '#D8E68A', .35)])


@shot(129)
def s129(c, t, u, lt):
    p = E(t, 353.0, .35) * (1 - E(t, 354.6, .4)); q = ease(u); TOP(c, t, u, ((158.2, 45.05, 102.0, 157.85, 45.4, RZ, 1450), (158.8, 45.05, 102.0, 158.6, 45.4, RZ, 1400)), ENDM, [endman(t, HERO_X, view='q', dir=1, expr='determined', look=(.6 * p, 0), hands=(None, (lerp(20, 250, p), lerp(255, -20 + 10 * S1(t, 6), p))))], wv=.78 + .06 * u, rn=.14, after=lambda c, k: rim(c, k, HERO_X, RZ), lamps=[lambda k: (760, 420, 900, '#D8E68A', .35)])


@shot(130)
def s130(c, t, u, lt):
    x = HERO_X + .2 + 1.35 * lt; TOP(c, t, u, ((158.7, 45.3, 101.4, 158.9, 45.3, RZ, 1050), (158.0, 46.6, 97.0, 159.4, 45.6, RZ, 1050)), ENDM, [endman(t, x, view='side', dir=1, lean=5, **walk(t * 7.5, 1.0))] if lt < .25 else [(RZ - .55 - .5 * K(lt, .25, 1.5), lambda c, k: man(c, k, x, PY, RZ - .55, t, view='back', **walk(t * 7.5, .8)))], wv=.84 + .05 * u, rn=.2, spr=.3)
    a = E(t, wt(130, 'every') + .15, .5); w = 1060; c.drawRect(skia.Rect(960 - 700, 190, 960 + 700, 420), rgrad(960, 300, 760, [('#0A0D0C', int(170 * a)), ('#0A0D0C', 0)])); S.text(c, 'LAST ONE ALIVE', 960, 345, 132, '#0C0F0D', int(200 * a)); S.text(c, 'LAST ONE ALIVE', 954, 338, 132, '#DCE86A', int(255 * a)); c.drawRect(skia.Rect(960 - w / 2 * a, 376, 960 + w / 2 * a, 384), fill('#8FA33C', int(255 * a)))


BUTTON = [(122.95, 36, 130, 1.08), (224.1, 1310, 110, 1.0), (350.2, 1190, 330, 1.35)]     # start, x, y, speed: on the roof, before the boat, on the word Subscribe
def overlay(c, t):
    if not os.environ.get('LOA_CLEAN'): brand.mark(c), brand.button(c, t, BUTTON), CAP.draw(c, t)
