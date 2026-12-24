"""LAST ONE ALIVE - Episode 03, shots 51-92 (the lake, the bridge, six hours later, the helicopter that leaves, the boat). Same rules as ep03.py."""
import sys
_m = sys.modules.get('loa.ep03') or sys.modules['__main__']; globals().update({k: v for k, v in vars(_m).items() if not k.startswith('__')})     # shares every helper of the episode
from .flood import OUT, man, roof


def M_(X, Y, Z, **kw):
    """(depth key, draw) of the hero at X, Y, Z."""
    return ((X, Z), lambda c, k: man(c, k, X, Y, Z, kw.pop('t') if 't' in kw else T[0], **kw))


T = [0.0]
def hero_at(t, X, Y, Z, L=None, over=None, **kw): return ((X, Z), lambda c, k: man(c, k, X, Y, Z, t, L, over, **kw))
def torch_over(ang, hx, hy, lit=1.0, s=1.0):
    """Flashlight in hero units at a hand."""
    return lambda c: (torch(c, hx, hy, ang, s), lit and beam(c, hx + 120 * math.cos(math.radians(ang)), hy + 120 * math.sin(math.radians(ang)), ang, 1300, 330, .8 * lit))


KNEEL = dict(crouch=215, legs=((0, -215, 0), (0, -190, 0)))
def crawl(ph): a = math.sin(ph); return dict(view='side', crouch=222, lean=66, legs=((0, -225 + 34 * a, 0), (0, -225 - 34 * a, 0)), wh=((105 - 60 * a, 238 - 14 * max(0, a)), (105 + 60 * a, 238 - 14 * max(0, -a))))
SITG = dict(view='q', crouch=400, legs=((0, 230, 0), (0, 270, 0)))
GUST = lambda t: .5 + .5 * S1(t, 1.7) * S1(t, .6, 2)
ST = dict(rn=.75, wind=.7)


@shot(51)
def s51(c, t, u, lt): OUT(c, t, u, ((-10, 38, -26, 3, 23, 12, 1150), (-24, 62, -44, 4, 20, 26, 1150)), 'storm', act=[hero_at(t, -4.2, ROOF, 12.4, view='back')], spr=.35, back=lambda c, k: t > 128.3 and bolt(c, 1500, 40, 330, 3, PULSE(t, 128.35, .15)), **ST)


@shot(52)
def s52(c, t, u, lt):
    L = level(t); x = lerp(-26, 6, u)
    def ext(c, k):
        r = [(-9.0 + 0, 9.2, 31.7)]; zf = F.CITY[10].z0 - .1; p = k.P(1.0, L + 1.1, zf); s = k.f / p[2]; c.save(); c.translate(p[0], p[1]); c.scale(s / 100, s / 100); q = skia.Rect(-150, -52, 150, 52); c.drawRect(q, fill('#2E5A74')); c.drawRect(q, stroke(9)); S.text(c, 'FLOOR 3', 0, 22, 62, '#FFFFFF'); c.restore()
        p = k.P(-7.2, L + 3.0, zf); s = k.f / p[2]; q = _poly([(p[0], p[1] - 1.4 * s), (p[0] + 1.6 * s + .3 * s * S1(t, 5), p[1] - 1.1 * s), (p[0] + 1.9 * s + .5 * s * S1(t, 5, 1), p[1] + .2 * s), (p[0], p[1] + .1 * s)]); c.drawPath(q, fill('#C7B9A0')); c.drawPath(q, stroke(max(2, .05 * s)))
        p = k.P(9, L, 28); s = k.f / p[2]; under(c, p[1], lambda c: [(c.drawCircle(p[0] + a * s, p[1] + b * s, r_ * s, fill('#4F6B4A')), c.drawCircle(p[0] + a * s, p[1] + b * s, r_ * s, stroke(.08 * s))) for a, b, r_ in ((-1, .1, 1.2), (1, 0, 1.3), (0, -.9, 1.4))]); ring(c, p[0], p[1], 2.4 * s, t)
    OUT(c, t, u, ((x - 20, L + 5.0, 21.5, x + 2, L + 2.6, 31, 1000), (x - 12, L + 3.2, 21.5, x + 6, L + 2.4, 31, 1000)) if False else ((-26, L + 5, 21, -4, L + 2.4, 32, 1000), (-9, L + 3.2, 20, 9, L + 2.2, 32, 1000)), 'storm', show_roof=False, deb=9, act=[(27, ext)], sea_speed=2.6, **ST)


def heli_at(c, k, X, Y, Z, t, **kw):
    x, y, d = k.P(X, Y, Z)
    if d > 1: heli(c, x, y, k.f / d, t, **kw); return x, y, k.f / d


@shot(53)
def s53(c, t, u, lt):
    if t < 134.1:
        def hs(c, k): heli_at(c, k, lerp(-70, 40, K(t, 131.17, 3.6)), 47 + 1.2 * S1(t, 1.3), 74, t, bank=6, lamp=(62 + 14 * S1(t, 1.1), 420, 130, .7)); heli_at(c, k, lerp(64, -10, K(t, 131.17, 3.6)), 55 + S1(t, 1.7), 98, t, d=-1, bank=-5, lamp=(118 + 12 * S1(t, 1.4), 380, 110, .6))
        OUT(c, t, K(t, 131.17, 2.93), ((-5, 25.6, 8.4, -8, 31, 40, 1050), (-5, 25.6, 8.4, 2, 31.5, 40, 1050)), 'storm', act=[hero_at(t, -4.2, ROOF, 12.6, view='back', head_tilt=lerp(-8, 6, K(t, 131.2, 2.9)))], after=hs, **ST)
    else:
        w = E(t, 134.7, .3) * (1 - E(t, 135.4, .4)); q = K(t, 134.1, 2.3)
        OUT(c, t, q, ((-4.7, 25.55, 14.9, -4.3, 25.45, 12.4, 1150), (-4.6, 25.5, 14.6, -4.3, 25.45, 12.4, 1250)), 'storm', act=[hero_at(t, -4.3, ROOF, 12.6, view='q', dir=1, expr='hopeful' if t < 134.6 else 'tired', look=(.6, -.5 + q), wh=(None, (lerp(20, 60 + 60 * S1(t, 9), w), lerp(255, -130, w))))], after=lambda c, k: face_drips(c, k, t, -4.3, 12.6), rn=.9, wind=.7)


def face_drips(c, k, t, X, Z, a=1.0, n=6):
    p = k.P(X, ROOF + 1.55, Z); s = k.ppm(X, ROOF + 1.5, Z)
    for i in range(n): q = (t * (.9 + .13 * i) + i * .37) % 1; x = p[0] + (-.17 + .34 * i / (n - 1)) * s; y = p[1] + lerp(-.12, .55, q * q) * s; c.drawLine(x, y - .05 * s, x, y, stroke(max(2, .016 * s), '#E2F0F4', int(220 * a)))


@shot(54)
def s54(c, t, u, lt):
    a = -.9 + 2.4 * ease(u); X, Z = -5.0, 9.6; f = 1.55 * (1 - ease(u) * 2)
    OUT(c, t, u, (X + 4.2 * math.sin(a), 25.5, Z - 4.2 * math.cos(a), X, 25.3, Z, 1050), 'storm', act=[hero_at(t, X, ROOF, Z, view='q' if .2 < u < .85 else 'back' if u <= .2 else 'front', dir=-1 if u < .5 else 1, expr='worried', look=((-1 if u < .5 else 1) * .8, 0), hands=(None, (40, -150)) if u >= .5 else ((-40, -150), None), **{k: v for k, v in walk(t * 6, .45).items() if k == 'legs'})], rn=.85, wind=.85, spr=.4, shake=3)


@shot(55)
def s55(c, t, u, lt):
    i = 0 if t < 138.9 else 1 if t < 140.1 else 2; a = lambda ph: S1(t, 8, ph); P = [dict(p, TROUSER='#34404E', TROUSER_D='#27303B', SHOE='#2E2E2E', SHOE_D='#1E1E1E') for p in S.PALS]
    if i == 0:   # a family on the tall brown building, one blanket between two of them
        X, Y, Z = -30, 39, 33
        def g(c, k):
            for dx, sc, ph, v in ((-1.6, 1, 0, 0), (0, .62, 1, 3), (1.5, 1, 0, 1)): x, y, d = k.P(X + dx, Y, Z + 1); C.draw(c, x, y, HM * k.f / d * sc, pose(t, **other(t, P[v], view='front', expr='scared', hands=((-120, -235 + 40 * a(ph)), (120, -235 - 40 * a(ph))) if dx else ((-100, -220 + 60 * a(ph)), None))))
            x, y, d = k.P(X, Y + 2.1, Z + .9); s = k.f / d; q = _poly([(x - 1.35 * s, y + .1 * a(0) * s), (x, y + .3 * s + .15 * a(1) * s, x + 1.25 * s, y - .1 * a(0) * s), (x + 1.4 * s + .3 * s * a(.6), y + .9 * s), (x + .1 * s, y + 1.05 * s, x - 1.15 * s + .3 * s * a(.4), y + .95 * s)]); c.drawPath(q, fill('#C9563E')); c.drawPath(q, stroke(max(2, .06 * s)))
        cm = ((-20, 40.4, 13, -30, 39.9, 34, 2700), (-19, 40.4, 13, -29.6, 39.9, 34, 2900))
    elif i == 1:
        X, Y, Z = 97, 36, 32
        def g(c, k):
            x, y, d = k.P(X, Y, Z + 1); s = HM * k.f / d; C.draw(c, x, y, s, pose(t, **other(t, P[4], view='front', expr='scared', hands=(None, (90 * a(0) + 40, -262)), bob=14 * abs(a(0)))))
            hx, hy = x + (150 + 90 * a(0)) * s, y - 985 * s; q = _poly([(hx, hy), (hx + 190 * s, hy - 90 * s + 60 * s * a(1)), (hx + 380 * s, hy - 20 * s + 90 * s * a(1.6)), (hx + 330 * s, hy + 130 * s + 70 * s * a(2)), (hx + 130 * s, hy + 90 * s)]); c.drawPath(q, fill('#E9E4D4')); c.drawPath(q, stroke(max(2, 8 * s)))
        cm = ((82, 37.6, 16, 97, 36.9, 33, 2500), (83, 37.6, 16, 97.2, 36.9, 33, 2700))
    else:
        L = level(t); X, Y, Z = 20, 13.0, 33.0
        def g(c, k):
            x, y, d = k.P(X, Y, Z); s = k.f / d; r = skia.Rect(x - 1.1 * s, y - 1.9 * s, x + 1.1 * s, y); c.drawRect(r, fill('#141A1E')); c.save(); c.clipRect(skia.Rect(x - 3 * s, y - 4 * s, x + 3 * s, y)); C.draw(c, x + .35 * s, y + .55 * s, HM * s, pose(t, **other(t, P[6], view='q', dir=-1, lean=14, expr='scared', hands=((-190, -170 + 90 * a(0)), (-90, 120))))); c.restore(); c.drawRect(r, stroke(max(3, .14 * s))); c.drawRect(r, stroke(max(1.5, .07 * s), '#D5D8D0')); c.drawRect(skia.Rect(x - 1.3 * s, y, x + 1.3 * s, y + .16 * s), fill('#D5D8D0')); c.drawRect(skia.Rect(x - 1.3 * s, y, x + 1.3 * s, y + .16 * s), stroke(max(2, .05 * s)))
        cm = ((10, 14.5, 18, 19.6, 13.2, 33, 2100), (11, 14.2, 18, 19.8, 13.4, 33, 2300))
    OUT(c, t, K(t, (137.73, 138.9, 140.1)[i], (1.17, 1.2, 1.13)[i]), cm, 'storm', show_roof=False, after=g, rn=.6, wind=.7, shake=3, amb=.35)


@shot(56)
def s56(c, t, u, lt):
    k_ = E(t, 141.35, .4) * (1 - E(t, 142.1, .8)); OUT(c, t, u, ((-5.0, 25.6, 9.6, -5.4, 26.2, 40, 1050), (-4.9, 26.0, 6.6, -4.6, 26.0, 40, 1000)), ('storm', 'dark', .3), act=[hero_at(t, -4.2, ROOF, 12.6, view='back', hands=(None, (lerp(40, 150, k_), lerp(262, -150, k_))))], after=lambda c, k: None, far=lambda c, k: (plank(c, k, -30 + 40 * lt, 22, level(t), t, 2.6), [folk(c, k, x, y, z, t, i) for i, (x, y, z) in enumerate(((-30, 39, 33.5), (-28, 39, 33.5)))]), rn=.85, wind=.75, deb=0, sea_speed=4)


def folk(c, k, X, Y, Z, t, i): x, y, d = k.P(X, Y, Z); C.draw(c, x, y, HM * k.f / d, pose(t, **other(t, dict(S.PALS[i % 7], TROUSER='#34404E', TROUSER_D='#27303B'), view='front', expr='scared', hands=((-110, -230 + 50 * S1(t, 7, i)), (110, -230 - 50 * S1(t, 7, i))))))


@shot(57)
def s57(c, t, u, lt):
    r = E(t, 143.45, .45); nt = 144.75; bz = PULSE(t, nt, .3) if t > nt else 0
    OUT(c, t, u, ((-6.6, 25.6, 9.2, -4.4, 25.1, 12.0, 1050), (-5.5, 26.0, 10.0, -4.1, 25.05, 11.8, 1250)), 'storm', act=[hero_at(t, -4.2, ROOF, 11.8, view='q', dir=-1, lean=lerp(0, 16, r), expr='focused', look=(-.3, .9 * r), head_tilt=0, wh=((lerp(-20, -95, r), lerp(230, 108 + 4 * bz * S1(t, 60), r)), (lerp(20, -110, r), lerp(250, 20, r))), over=lambda c: r > .4 and (handheld(c, -118, -600, 1.0, -10, lit=t > nt), t > nt and glow(c, -118, -660, 330, '#6FB4FF', 150)))], rn=.85, wind=.7)


@shot(58)
def s58(c, t, u, lt):
    c.save(); z = 1.1 + .12 * ease(u); c.translate(W / 2, H / 2); c.scale(z, z); c.translate(-W / 2, -H / 2); bokeh(c, t, '#26323E', '#07090C'); w = E(t, 147.6, .3) - E(t, 149.2, .4); wx = 620 + 620 * E(t, 147.9, 1.1); phone(c, t, 960, lerp(760, 380, ease(K(t, 146.4, 3.8))), 1.42, lambda c: (scr_msg(c, t, E(t, 145.9, .35)), eyes_refl(c, t)), -2, '#6FB4FF', drops=16 if t < 148.3 else 9); bighand(c, lerp(2300, wx + 560, w), lerp(1300, 700, w), 36, 3.6) if w > .01 else None; bighand(c, 430, 1120, 150, 3.4); c.restore(); rain(c, t, .5, .5, .7); vignette(c, 1.2)


def eyes_refl(c, t):
    b = blinkf(t); 
    for x in (-64, 64): c.drawOval(skia.Rect(x - 15, 268 - 26 * (1 - b), x + 15, 268 + 26 * (1 - b)), fill('#1A2830', 80))


@shot(59)
def s59(c, t, u, lt):
    up = E(t, 151.75, .7); pk = E(t, 152.5, .6); a = -.35 + 1.0 * ease(u); X, Z = -4.2, 11.6; g = 1 - E(t, 151.9, .4)
    OUT(c, t, u, (X + 3.0 * math.sin(a) - 0, 25.35, Z + 3.0 * math.cos(a), X, 25.3, Z, 1300), 'storm', act=[hero_at(t, X, ROOF, Z, view='q', dir=1, expr='sad' if t < 151.9 else 'worried', look=(.3, .9 - 1.3 * up), lean=10 * (1 - up), wh=(None, (lerp(95, 30, pk), lerp(105, 250, pk))), over=lambda c: pk < .9 and handheld(c, lerp(88, 40, pk), lerp(-600, -480, pk), 1, 8, lit=g > .4))], lamps=[lambda k: (960, 700, 420, '#8FC4FF', .55 * g)], rn=.6, wind=.45)


@shot(60)
def s60(c, t, u, lt):
    h = E(t, 153.9, .5); OUT(c, t, u, ((1.2, 25.9, 1.0, 14, 25.6, 9, 1050), (1.9, 26.6, .7, 20, 26.6, 9, 1200)), 'storm', act=[hero_at(t, 4.8, ROOF, 2.8, view='back' if h < .5 else 'q', dir=1, expr='focused', look=(.8, -.5), head_tilt=-6 * h)], sky_speed=4, shake=1.5, rn=.65, wind=.7)


BRM = lambda **q: dict(dict(tilt=0.0, shake=.35, sag=.12), **q)
def on_bridge(t, x, br, dy=0.0, **kw):
    y = bridge_y(x, br.get('sag', .12), br.get('tilt', 0), t, br.get('shake', 0)); return dict(br, mid=lambda c, k: man(c, k, x, y + dy, BZ, t, **kw))


@shot(61)
def s61(c, t, u, lt):
    r = E(t, 158.6, .6); OUT(c, t, u, ((9.5, 26.6, -7.5, 11.5, 25.2, 5, 1050), (15.5, 26.2, -9.5, 17.5, 24.2, 5, 1050)), 'storm', act=[hero_at(t, 10.2, ROOF, BZ, view='side', dir=1, expr='focused', wh=(None, (lerp(30, 190, r), lerp(250, 60, r))))], bridge=BRM(), rn=.6, wind=.7, deb=6)


@shot(62)
def s62(c, t, u, lt):
    g = math.sin(math.pi * K(t, 161.4, .5)); h = E(t, 162.0, .5); OUT(c, t, u, ((8.2, 25.55, 1.9, 9.6, 25.35, 5.2, 1150), (8.7, 25.55, 2.8, 9.7, 25.45, 5.2, 1250)), 'storm', act=[hero_at(t, 9.6, ROOF, BZ, view='q', dir=1, expr='worried' if t < 162.1 else 'determined', look=(.8, .1), bob=-6 * g + 8 * E(t, 162.3, .8), wh=(None, (lerp(20, 40, h), lerp(250, 52, h))))], bridge=BRM(), rn=.75, wind=.7)


@shot(63)
def s63(c, t, u, lt):
    p = E(t, 163.6, .4); b = E(t, 164.35, .25); ck = t > 164.72; pu = 14 * math.sin(math.pi * K(t, 163.7, .6)); f = E(t, 164.95, .3)
    def ov(c):
        if t > 164.2: [c.drawLine(sx * 88, -640, sx * lerp(60, 14, b), -640, stroke(34)) or c.drawLine(sx * 88, -640, sx * lerp(60, 14, b), -640, stroke(20, '#2A2C30')) for sx in (-1, 1)]; ck and (c.drawRect(skia.Rect(-26, -662, 26, -618), fill('#D8DDE0')), c.drawRect(skia.Rect(-26, -662, 26, -618), stroke(7)))
    h = ((14, 40 + 120 * p + pu), (-14, 40 + 120 * p + pu)) if t < 164.15 else ((lerp(0, 44, b), 84), (lerp(0, -44, b), 84)) if t < 165.0 else None
    k = ((9.6, 25.35, 2.6, 9.6, 25.1, 5.2, 1500), (9.6, 25.5, 2.7, 9.6, 25.45, 5.2, 1500)); OUT(c, t, 0, tuple(lerp(a, b_, f) for a, b_ in zip(*k)), 'storm', act=[hero_at(t, 9.6, ROOF, BZ, over=ov, expr='determined', look=(0, .8 * (1 - f)), hands=h)], bridge=BRM(), rn=.7, wind=.7, after=lambda c, q: ck and t < 165.1 and glow(c, *q.P(9.6, ROOF + .64 * 1.75, BZ)[:2], 170, '#FFFFFF', 200 * (1 - K(t, 164.72, .35))))


def deck_down(c, t, L, m, x0, press=0.0, foot=None, shakes=0.0, z=1.0, fallen=()):
    """Looking straight down through the bridge grating at the water."""
    c.save(); c.translate(W / 2 + shakes * S1(t, 47), H / 2 + shakes * S1(t, 39)); c.scale(z, z); c.rotate(-3 + S1(t, 1.7)); c.drawRect(skia.Rect(-1500, -1100, 1500, 1100), lgrad(-900, 0, 900, 0, [shade(m[3], .72), m[3], shade(m[3], .8)])); r = random.Random(3)
    for i in range(46): x = (r.uniform(0, 2700) + t * 420) % 2700 - 1350; y = r.uniform(-700, 700); w = r.uniform(50, 190); c.drawPath(_poly([(x - w, y), (x, y - 16 + 10 * S1(t, 3, i), x + w, y)], False), stroke(6, mix(m[4], '#FFFFFF', .4) if i % 2 else shade(m[3], .5), 170))
    for f in fallen: f(c)
    for y in range(-330, 331, 44): yy = y + press * 16 * math.exp(-(y / 200) ** 2); c.drawLine(-1500, yy, 1500, yy, stroke(17)); c.drawLine(-1500, yy, 1500, yy, stroke(8, '#6E787C'))
    for x in range(-1500, 1501, 150): xx = x - (x0 * 260) % 150; c.drawLine(xx, -350, xx, 350, stroke(24)); c.drawLine(xx, -350, xx, 350, stroke(13, '#586266'))
    for y in (-380, 380): c.drawLine(-1500, y, 1500, y, stroke(60)); c.drawLine(-1500, y, 1500, y, stroke(42, '#8E989C')); [c.drawCircle(x - (x0 * 260) % 300, y, 13, fill('#4A5256')) for x in range(-1500, 1501, 300)]
    foot and foot(c); c.restore()


def boot_top(c, x, y, s=1.0, rot=90):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s); p = _poly([(-66, 120), (-80, -40, -56, -150), (0, -205, 56, -150), (80, -40, 66, 120), (0, 160, -66, 120)]); c.drawPath(p, fill(shade('#5B3F27', .85))); c.drawPath(p, stroke(14)); [c.drawLine(-34, -96 + i * 40, 34, -84 + i * 40, stroke(9, '#2B1D12')) for i in range(4)]; r = skia.RRect.MakeRectXY(skia.Rect(-74, 30, 74, 300), 50, 50); c.drawRRect(r, fill(shade('#2A2A2D', .85))); c.drawRRect(r, stroke(14)); c.restore()


@shot(64)
def s64(c, t, u, lt):
    dn = E(t, 166.05, .42); k2 = E(t, 167.2, .4); p = PULSE(t, 166.42, .25) if t > 166.42 else 0; m = mood('dark')
    if t < 167.1: deck_down(c, t, 0, m, 0, press=dn, z=1.0 + .1 * u, foot=lambda c: (boot_top(c, -640, 90, .95), c.drawOval(skia.Rect(-120, -220, 260, 30), fill('#000000', int(90 * dn))), boot_top(c, lerp(-520, 60, dn), -90 - 130 * (1 - dn), 1.0 + .5 * (1 - dn))), shakes=8 * p, fallen=[lambda c: [c.drawCircle(-60 + i * 50, 40 + (t * 2) % 1 * 30, 9 * (1 - (t * 1.6 + i * .3) % 1), fill('#DCEAEC')) for i in range(5)]]); light(c, m[5], [(1000, 460, 900, '#FFFFFF', .4)], (-50, -50, W + 50, H + 50)); rain(c, t, .5, .5); vignette(c, 1)
    else: OUT(c, t, K(t, 167.1, .97), ((10.6, 25.9, 1.0, 12.4, 25.0, 5, 1050), (11.4, 25.9, .6, 12.8, 25.0, 5, 1050)), 'storm', bridge=on_bridge(t, 11.9 + .4 * k2, BRM(shake=.5), view='q', dir=1, expr='scared', look=(.6, .6), wh=((-60, 150), (120, 130)), legs=((0, -50, 0), (0, 60 * k2, 30 * math.sin(math.pi * k2)))), **ST)


@shot(65)
def s65(c, t, u, lt):
    s = math.sin(math.pi * K(t, 168.9, .45)); br = BRM(shake=.9); OUT(c, t, u, ((14.2, 26.2, -2.2, 15.4, 25.1, 5, 1050), (14.6, 26.2, -1.6, 15.8, 25.1, 5, 1100)), ('storm', 'dark', .4), bridge=on_bridge(t, 15.6, br, view='q', dir=-1, lean=20 + 5 * S1(t, 5), expr='pain', wh=((-150, 100), (120, 140)), legs=((0, -90, 0), (0, 90 + 60 * s, 70 * s))), rn=1.0, wind=1.05, spr=.7, shake=9, roll=5 + 2 * S1(t, 3), after=lambda c, k: sheet(c, t, 168.35, 260))


def sheet(c, t, t0, y, d=.6, cl='#8E989C'):
    q = K(t, t0, d)
    if 0 < q < 1: c.save(); c.translate(-250 + 2400 * q, y - 120 * math.sin(3 * q)); c.rotate(620 * q); c.scale(1, .35 + .65 * abs(math.cos(9 * q))); shape(c, _poly([(-120, -70), (120, -60), (110, 70), (-124, 60)]), cl, 9); c.restore()


@shot(66)
def s66(c, t, u, lt):
    L = level(t); h = 170.75; k = K(t, h, 1.4); X = lerp(8, 22.6, ease(K(t, 169.77, h - 169.77)))
    def wv(c, q):
        if t < h:
            zs = np.arange(-3, 16, .55); xc = lambda z: X - 1.6 + 1.8 * math.exp(-((z - 6) / 6) ** 2) + .3 * S1(z, 2.3); hh = lambda z: L + .4 + 1.9 * math.exp(-((z - 6) / 5.5) ** 2)
            p = _poly([q.P(xc(z), hh(z), z)[:2] for z in zs] + [q.P(xc(z) - 3.2, L, z)[:2] for z in zs[::-1]]); c.drawPath(p, fill(shade(mood('dark')[3], 1.18))); c.drawPath(p, stroke(5, '#3C3E30'))
            for i, z in enumerate(zs): a = q.P(xc(z) + .3 * S1(t, 7, i), hh(z), z); s = q.f / a[2]; c.drawCircle(a[0], a[1], (.32 + .22 * abs(S1(i, 2.7))) * s, fill('#EEF0E6')); b = q.P(xc(z) - 1.6, L + .8, z); c.drawLine(a[0], a[1], b[0], b[1], stroke(max(2, .1 * s), '#D9DCCB', 170))
        else:
            for i in range(9): z = .5 + i * 1.6; a = q.P(22.7, L + .6 + 3.2 * math.sin(math.pi * min(1, k * 1.05)) * (.6 + .4 * abs(S1(i, 1.7))), z); s = q.f / a[2]; puff(c, a[0], a[1], min(.99, .12 + k * .8), .016 * s, 9, i, '#F4F6EE', 1.2); splash(c, a[0], a[1], min(.99, k), .02 * s, 12, i)
    OUT(c, t, u, ((13.2, 24.6, -4.5, 21.5, 13.0, 8, 950), (13.6, 24.0, -4.0, 21.8, 14.0, 8, 950)), 'dark', bridge=BRM(shake=.8), front=False, act=[((20, 13.5), wv)], rn=.7, wind=.8, shake=5 + 16 * PULSE(t, h, .4) * (t > h), chop=2, amb=.45); a = K(t, 171.7, .55); a and [c.drawCircle((i * 263) % W, H + 200 - 1150 * a + (i * 97) % 500, 330 * (.5 + a), rgrad((i * 263) % W, H + 200 - 1150 * a + (i * 97) % 500, 330 * (.5 + a), [('#EAF0EC', 220), ('#EAF0EC', 120), ('#EAF0EC', 0)], [0, .5, 1])) for i in range(18)]


@shot(67)
def s67(c, t, u, lt):
    g = E(t, 172.45, .6); x = lerp(15.8, 16.35, g); st = math.sin(math.pi * g); br = BRM(shake=.4, sag=.12 + .1 * g); OUT(c, t, u, ((19.4, 25.9, 1.9, 16.0, 25.35, 5.2, 1200), (19.9, 25.9, 1.9, 16.5, 25.35, 5.2, 1200)), 'storm', bridge=on_bridge(t, x, br, view='q', dir=1, lean=6, expr='focused', look=(.5, .5), wh=((-60 + 90 * g, 140), (lerp(150, 90, g), 135)), legs=((0, -60 * g, 0), (0, lerp(-60, 60, g), 50 * st))), rn=.75, wind=.7)


@shot(68)
def s68(c, t, u, lt):
    m = mood('storm'); g = E(t, 173.85, .45); b = K(t, 174.3, .77); z = lerp(1.0, 2.1, E(t, 174.25, .3)); c.save(); c.translate(W / 2, H / 2); c.scale(z, z); c.translate(-lerp(960, 1180, E(t, 174.25, .3)), -lerp(540, 640, E(t, 174.25, .3))); c.drawRect(skia.Rect(-400, -400, W + 400, H + 400), lgrad(0, 0, 0, H, [m[0], m[2]])); kk = Cam((0, 0, 0), (0, 4, 10), 1000); F.sky(c, kk, t, m, 3)
    for dx, gg in ((0, 0), (420, g)): x = 620 + dx * gg if dx else 560; p = _poly([(x - 150, 400), (x - 130, 330, x, 330), (x + 160, 330, x + 175, 380), (x + 175, 402), (x - 150, 402)]); y0 = -60 * math.sin(math.pi * gg); c.save(); c.translate(0, y0); c.drawPath(p, fill('#3C2A1A')); c.drawPath(p, stroke(12)); c.drawLine(x - 60, 330, x - 120, -200, stroke(150)); c.drawLine(x - 60, 330, x - 120, -200, stroke(128, '#1D1D20')); c.restore()
    for i in range(-3, 24): x = i * 90; c.drawLine(x, 418, x + 60, 470, stroke(24)); c.drawLine(x, 418, x + 60, 470, stroke(12, '#59646A'))
    sg = 14 * g; c.drawRect(skia.Rect(-400, 404 + sg, W + 400, 424 + sg), fill('#4A5256')); c.drawRect(skia.Rect(-400, 404 + sg, W + 400, 424 + sg), stroke(7)); c.drawRect(skia.Rect(-400, 470 + sg, W + 400, 560 + sg), fill('#6E787C')); c.drawRect(skia.Rect(-400, 470 + sg, W + 400, 560 + sg), stroke(12)); c.drawLine(1180, 560, 2100, 1300, stroke(96)); c.drawLine(1180, 560, 2100, 1300, stroke(72, '#5C666A')); c.drawRect(skia.Rect(1060, 500 + sg, 1300, 700 + sg), fill('#7E898D')); c.drawRect(skia.Rect(1060, 500 + sg, 1300, 700 + sg), stroke(12))
    for i, (x, y) in enumerate(((1110, 560), (1250, 560), (1180, 650))):
        o = 46 * b if i == 2 else 0; c.save(); c.translate(x, y + sg + o); i == 2 and (c.drawRect(skia.Rect(-10, -o - 4, 10, 0), fill('#B9C2C4')), c.drawRect(skia.Rect(-10, -o - 4, 10, 0), stroke(5))); c.rotate(720 * b if i == 2 else 20); q = _poly([(24 * math.cos(a * math.pi / 3), 24 * math.sin(a * math.pi / 3)) for a in range(6)]); c.drawPath(q, fill('#A8553A')); c.drawPath(q, stroke(7)); c.drawLine(-12, 0, 12, 0, stroke(5)); c.restore()
    [c.drawCircle(1180 + 60 * S1(i, 3.1), 690 + (t * 700 + i * 130) % 700, 5, fill('#A8553A')) for i in range(6) if b > .05]; light(c, m[5], (), (-450, -450, W + 450, H + 450)); c.restore(); rain(c, t, .6, .7); vignette(c, 1.1)


@shot(69)
def s69(c, t, u, lt): br = BRM(shake=2.6, sag=.3); OUT(c, t, u, ((14.6, 26.8, -7.4, 16.6, 25.0, 5, 1500), (14.8, 26.8, -6.4, 16.6, 25.0, 5, 1500)), 'storm', bridge=on_bridge(t, 16.4, br, view='q', dir=1, crouch=90, expr='scared', blink=0, wh=((-110, 90), (150, 70)), legs=((0, -70, 0), (0, 80, 0))), rn=.8, wind=.85, shake=15, roll=2.5 * S1(t, 9), after=lambda c, k: [c.drawCircle(k.P(12 + i * .5, bridge_y(12 + i * .5) + 1 - ((t * 2 + i * .37) % 1) * 3, 4.6)[0], k.P(12 + i * .5, bridge_y(12 + i * .5) + 1 - ((t * 2 + i * .37) % 1) * 3, 4.6)[1], 5, fill('#E4F0F2', 210)) for i in range(9)])


@shot(70)
def s70(c, t, u, lt):
    h = 176.72; q = max(0, t - h); tl = .9 * E(t, h, .5); Y = 22.6 - 6 * q * q; L = level(t); br = dict(BRM(shake=1.0, sag=.3, tilt=tl), support=False if t >= h else True)
    def leg_(c, k):
        if q <= 0: return
        rod(c, k, (11, ROOF - 3, BZ), (14.5, bridge_y(14.5), BZ), .07, '#5C666A')
        if Y > L - 2: a = .7 + 3.6 * q; dx, dy = 2.0 * math.cos(a), 2.0 * math.sin(a); rod(c, k, (21.2 - dx, Y - dy, BZ), (21.2 + dx, Y + dy, BZ), .1, '#5C666A')
        for i in range(8): p = k.P(20.0 + .5 * i * q * 1.5 * math.cos(i), 23.6 + 1.5 * q * math.sin(i * 2) - 5 * q * q, BZ - .6); q < .5 and c.drawCircle(p[0], p[1], 6, plus(fill('#FFD27A', int(255 * (1 - q * 2)))))
    ts = h + math.sqrt((22.6 - L) / 6); cy = lerp(24.2, 16.0, E(t, h + .15, .9)); OUT(c, t, 0, (18.2, cy + 1.2, -3.8, 20.6, cy - .9, 5.2, 1050), 'storm', bridge=br, act=[((20, BZ - 1), leg_)], front=False, rn=.7, wind=.8, shake=4 + 16 * PULSE(t, h, .2) * (t > h), after=lambda c, k: splash(c, *k.P(21.2, L, BZ)[:2], K(t, 178.0, .6), 2.2, 20))


def tilt71(t): return .9 + .5 * E(t, 178.4, .4) + .5 * E(t, 184.4, .3)
def slowmo(t, a, b, k): return t if t < a else a + (t - a) * k if t < b else t + 0 * k


HANG = dict(view='q', dir=1)
@shot(71)
def s71(c, t, u, lt):
    fall = E(t, 178.35, .75); sl = E(t, 178.9, .75); g1 = t > 179.5; br = BRM(shake=.9, sag=.35, tilt=tilt71(t)); x = lerp(16.6, 18.2, sl); dy = bridge_y(x, .35, tilt71(t)); sw = 10 * S1(t - 179.5, 2.6) * PULSE(t, 179.6, 2.5) if g1 else 0
    if t < 179.0: kw = dict(over=None); act = []; br = on_bridge(t, x, br, dy=.1 * fall, view='side', dir=1, rot=74 * fall, lean=8, expr='scared', wh=((60, -200 * fall + 60), (30, -230 * fall + 70)), legs=((0, -50, 0), (0, 40, 30)))
    else:
        d = E(t, 179.0, .5); two = E(t, 180.4, .3); hang = lambda c, k: man(c, k, x - .05, lerp(dy + .2, dy - .98, d), BZ - .62, t, view='side' if d < .5 else 'back', dir=1, rot=lerp(60, 4 + sw, d), expr='scared' if t < 180.3 else 'pain', blink=0, shadow=0, hands=((lerp(-190, -140, two), lerp(-60, -250, two)), (150, -245)), legs=((0, -70 + 30 * S1(t, 4), 60), (0, 40 + 30 * S1(t, 4, 1), 10))); act = [((x, BZ - .8), hang)]
    OUT(c, t, u, ((16.0, 26.2, -1.6, 17.0, 25.0, 5, 1250), (17.4, 25.2, -.9, 18.1, 24.2, 5, 1450)), ('storm', 'dark', .5), bridge=br, act=act, rn=.85, wind=.8, shake=6 + 14 * PULSE(t, 179.5, .2) * (t > 179.5), roll=3)


@shot(72)
def s72(c, t, u, lt):
    m = mood('dark'); sw = 16 * S1(t, 2.6); L = level(t); q = t - 181.9
    c.save(); c.translate(W / 2, H / 2); z = 1.05 + .08 * u; c.scale(z, z); c.rotate(3 * S1(t, 1.9)); c.drawRect(skia.Rect(-1500, -1100, 1500, 1100), fill(shade(m[3], .9))); r = random.Random(3)
    for i in range(60): x = (r.uniform(0, 2700) + t * 380) % 2700 - 1350; y = r.uniform(-700, 700); w = r.uniform(40, 170); c.drawPath(_poly([(x - w, y), (x, y - 16 + 10 * S1(t, 3, i), x + w, y)], False), stroke(6, mix(m[4], '#FFFFFF', .4) if i % 2 else shade(m[3], .5), 180))
    if 0 < q < .95: c.save(); c.translate(-210 - 90 * q, 210 + 60 * q); c.rotate(500 * q); g = 1 - .75 * q; c.scale(g * 1.1, g * 1.1); thing(c, 'bottle', 0, 80, 1.0, .8); c.restore()
    splash(c, -300, 270, K(t, 182.85, .35), .5, 8)
    c.save(); c.translate(0, -120); c.rotate(sw); [(c.drawLine(sx * 34, 200, sx * 44 + 40 * S1(t, 3, sx), 430, stroke(66)), c.drawLine(sx * 34, 200, sx * 44 + 40 * S1(t, 3, sx), 430, stroke(48, pal(1)['TROUSER'])), c.drawOval(skia.Rect(sx * 44 + 40 * S1(t, 3, sx) - 32, 400, sx * 44 + 40 * S1(t, 3, sx) + 32, 480), fill(pal(1)['SHOE'])), c.drawOval(skia.Rect(sx * 44 + 40 * S1(t, 3, sx) - 32, 400, sx * 44 + 40 * S1(t, 3, sx) + 32, 480), stroke(9))) for sx in (-1, 1)]
    rr = skia.RRect.MakeRectXY(skia.Rect(-120, -40, 120, 220), 60, 60); c.drawRRect(rr, fill(pal(1)['OLIVE'])); c.drawRRect(rr, stroke(11)); c.save(); c.rotate(sw * 1.4); c.translate(10 * S1(t, 5), 0); bagprop(c, 0, 230, 1.35); c.restore()
    for sx in (-1, 1): c.drawLine(sx * 92, 0, sx * 130, -190, stroke(74)); c.drawLine(sx * 92, 0, sx * 130, -190, stroke(54, pal(1)['OLIVE_L']))
    c.drawCircle(0, -56, 104, fill(pal(1)['OLIVE'])); c.drawCircle(0, -56, 104, stroke(11)); c.drawPath(_poly([(-70, -110), (0, -40, 70, -110)], False), stroke(8, pal(1)['OLIVE_D'])); c.restore()
    for y in (-330,): c.drawLine(-1500, y, 1500, y - 60, stroke(66)); c.drawLine(-1500, y, 1500, y - 60, stroke(46, '#8E989C'))
    for yy in range(-700, -350, 46): c.drawLine(-1500, yy, 1500, yy - 60, stroke(18)); c.drawLine(-1500, yy, 1500, yy - 60, stroke(8, '#6E787C'))
    a = math.radians(sw)
    for sx in (-1, 1): hx = sx * 130 * math.cos(a) + 190 * math.sin(a); c.drawCircle(hx, -330 - 20 * sx, 44 + 4 * S1(t, 9), fill(C.WHITE)); c.drawCircle(hx, -330 - 20 * sx, 44 + 4 * S1(t, 9), stroke(11))
    light(c, m[5], [(0, 0, 900, '#FFFFFF', .35)], (-1500, -1100, 1500, 1100)); c.restore(); rain(c, t, .6, .5); vignette(c, 1.1)


@shot(73)
def s73(c, t, u, lt):
    p1 = E(t, 183.5, .6); p2 = E(t, 184.3, .5); tl = tilt71(t); br = BRM(shake=.7, sag=.35, tilt=tl); x = 18.1; dy = bridge_y(x, .35, tl); up = .55 * p1 + .45 * p2; kn = t > 184.75
    if kn: b2 = on_bridge(t, x - .15 * E(t, 184.8, .5), br, view='side', dir=-1, expr='pain', **{k: v for k, v in crawl(1).items() if k != 'view'}); act = []
    else: b2 = br; act = [((x, BZ - .8), lambda c, k: man(c, k, x, lerp(dy - .98, dy - .32, up), BZ - .62, t, view='back', dir=1, rot=4 + 10 * p2, lean=14 * p2, expr='pain', blink=0, shadow=0, hands=((-145, lerp(-248, -20, up)), (150, lerp(-245, -10, up))), legs=((0, -40, 40), (0, 40 + 80 * p2, 20 + 260 * p2))))]
    k = ((17.4, 25.3, 1.6, 18.1, 24.55, 5, 1300), (17.0, 25.2, .4, 17.9, 24.5, 5, 1150)); OUT(c, t, u, k, 'storm', bridge=b2, act=act, rn=.75, wind=.7, shake=4 + 9 * PULSE(t, 184.42, .3) * (t > 184.42), after=lambda c, q: [splash(c, *q.P(x + .8 + .3 * i, dy - .3 - 6 * K(t, 184.42, .7) ** 2, BZ)[:2], 0, 1) or (184.42 < t < 185.2 and c.drawCircle(*[float(v) for v in q.P(x + .8 + .3 * i, dy - .2 - 9 * (t - 184.42) ** 2, BZ - .5)[:2]], 7, fill('#A8553A'))) for i in range(4)])


@shot(74)
def s74(c, t, u, lt):
    h = 185.95; q = max(0, t - h); L = level(t); tl = lerp(tilt71(t), 2.4, E(t, h, .6)); x1 = 23.0 if q == 0 else 17.75; x = 16.4; br = on_bridge(t, x, BRM(shake=.8 + 2 * PULSE(t, h, .4) * (q > 0), sag=.2, tilt=tl, x1=x1, support=q == 0), view='side', dir=1, expr='sad', **dict(KNEEL, wh=((60, 180), (100, 160))), lean=8)
    def piece(c, k):
        if q <= 0: return
        a = -.12 - 1.25 * min(1, q / .9) ** 1.6; X, Y = 22.9, 24.2 - 1.2 * q - 5.2 * max(0, q - .5) ** 2; ln = 5.0
        if Y > L - 5:
            for z in (BZ + .55, BZ - .55):
                P = lambda s, v: (X - s * math.cos(a) - v * math.sin(a) * -1 * 0, Y + s * math.sin(a) + v, z)
                for v, r in ((0, .06), (.5, .02), (1.0, .03)): rod(c, k, P(0, v), P(ln, v), r, '#7F898D', L)
                for s in np.arange(0, ln + .1, .8): rod(c, k, P(s, 0), P(s, 1.0), .025, '#8E989C', L)
        for i in range(3): e = 2.0 + .7 * i; ph = 5 * S1(t, 4 - i * .5, i) * max(.2, 1 - q * .3); rod(c, k, (23, 24.9 - .1 * i, BZ + .3 * i - .3), (23 + ph * .2, 24.9 - e, BZ + .3 * i - .3), .02, '#2B3033')
    OUT(c, t, u, ((13.2, 28.0, -6.0, 18.2, 24.3, 5, 1150), (12.8, 28.8, -7.0, 18.9, 23.9, 5, 1050)), 'storm', bridge=br, act=[((21, BZ), piece)], rn=.7, wind=.75, shake=4 + 18 * PULSE(t, h, .4) * (q > 0), after=lambda c, k: (splash(c, *k.P(20.5, L, BZ)[:2], K(t, 187.05, .9), 3, 26), splash(c, *k.P(22, L, BZ)[:2], K(t, 187.3, .9), 2.4, 18, 8)))


SIT_X, SIT_Z = 9.9, 3.1
def sit_r(t, **kw): return hero_at(t, SIT_X, ROOF, SIT_Z, **dict(dict(SITG, dir=-1, lean=-8, hands=((-120, 160), (-140, 150))), **kw))


@shot(75)
def s75(c, t, u, lt):
    g = K(t, 188.5, 1.15); st = {}
    if t < 189.65: x = lerp(13.0, 10.4, g); y = lerp(bridge_y(x, .12, 9) if x > 11 else ROOF, ROOF, K(t, 189.2, .3)) if x < 11.4 else bridge_y(x, .12, 9); a = [((x, BZ), lambda c, k: man(c, k, x, y, BZ, t, expr='tired', dir=1, **crawl(-t * 8)))]
    else: k_ = E(t, 189.65, .7); a = [hero_at(t, lerp(10.4, SIT_X, k_), ROOF, lerp(BZ, SIT_Z, k_), view='q', dir=-1, crouch=lerp(215, 400, k_), legs=((0, lerp(-215, 230, k_), 0), (0, lerp(-190, 270, k_), 0)), lean=lerp(20, -8, k_) - 3 * S1(t, 5), expr='exhausted', hands=((-120, 160), (-140, 150)))]
    OUT(c, t, u, ((9.0, 25.7, -3.0, 11.3, 24.7, 5, 1350), (8.6, 26.4, -3.6, 10.2, 24.9, 5, 1500)), ('storm', 'dark', .7 * u), act=a, bridge=0, rn=.65, wind=.6); fade(c, K(t, 191.0, .46))


def lapse_L(t): return lerp(10.4, 20.2, ease(K(t, 191.47, 1.5)))


@shot(76)
def s76(c, t, u, lt):
    i = min(2, int(u * 3)); P = (dict(expr='tired', head_tilt=0), dict(expr='tired', hands=((-60, 190), (-120, 60)), head_tilt=-10, look=(0, .8)), dict(expr='exhausted', lean=12, hands=((-150, 150), (-160, 140)), head_tilt=12, blink=1 if u < .8 else 0))[i]; d = .5 + .5 * S1(t, 11)
    OUT(c, t, 0, (7.0, 26.8, -5.0, 10.8, 25.0, 6, 1250), ('storm', 'dark', .3 + .6 * d), L=lapse_L(t), act=[sit_r(t, **P)], bridge=0, sky_speed=40, rn=.7, wind=.6, sea_speed=8, amb=.7 + .2 * d); S.countdown(c, t, lerp(9.5, 6.0, ease(K(t, 191.47, 1.4))), y=124, a=230)


ND = dict(rn=.7, wind=.65)
@shot(77)
def s77(c, t, u, lt):
    L = level(t); OUT(c, t, u, ((-15, L + .7, -13, 0, L + 2.4, 0, 950), (-13, L + 7.5, -14, 2, 24.5, 4, 950)), 'dark', act=[sit_r(t)], deb=7, after=lambda c, k: [(c.save(), c.translate(*k.P(-7 + i * 5.2 + .6 * lt, L + .15 + .08 * S1(t, 2, i), -2 - i)[:2]), c.scale(*(2 * (k.ppm(-7 + i * 5.2, L, -2 - i) / 150,))), c.rotate(14 * S1(t, 1.4, i)), shape(c, _poly([(-60, 30), (-60, -110), (-44, -110), (-44, -20), (56, -20), (56, 30)]), '#A8553A', 7), c.restore()) for i in range(2)] and [splash(c, *k.P(x, L + .3, -.1)[:2], (t * .9 + x * .13) % 1, .55, 8, int(x)) for x in (-8, -3, 2.6, 7.4)], chop=1.5, **ND)


@shot(78)
def s78(c, t, u, lt):
    sh = t > 196.45; m = mood('dark'); c.drawRect(skia.Rect(0, 0, W, H), lgrad(0, 0, 0, H, [m[1], m[2]])); F.sky(c, Cam((0, 0, 0), (0, 3, 10), 1000), t, m, 2); rr_ = 150 * math.sin(math.pi * K(t, 195.7, .7)); jg = 12 * S1(t, 26) * sh
    def held(c):
        if not sh: c.save(); c.translate(-214, -640); c.rotate(rr_); thing(c, 'can', 0, 58, .8, .8); c.drawOval(skia.Rect(-30, -78, 30, -56), fill('#1A1C1E')); c.restore(); c.drawCircle(-196, -640, 30, fill(C.WHITE)); c.drawCircle(-196, -640, 30, stroke(8))
        else: c.save(); c.translate(204 + jg, -650); c.rotate(jg + 6); thing(c, 'bottle', 0, 100, .85, .25 + .03 * S1(t, 26)); c.restore(); c.drawCircle(196 + jg, -640, 30, fill(C.WHITE)); c.drawCircle(196 + jg, -640, 30, stroke(8))
    H2(c, 960, 1420, t, s=1.35, view='front', expr='worried', look=(-.5 if not sh else .5, .7), blink=blinkf(t), hands=((-112, 86) if not sh else None, (112 + jg, 86) if sh else None), over=held)
    a = K(t, 196.45, .9)
    if sh: c.save(); c.translate(lerp(620, 2100, a), 930); c.rotate(90 + 900 * a); thing(c, 'can', 0, 50, 1.0, .8); c.restore()
    p = skia.Path(); p.setFillType(skia.PathFillType.kEvenOdd); p.addRect(skia.Rect(-10, -10, W + 10, H + 10)); p.addOval(skia.Rect(170, -330, 1750, 1000)); c.drawPath(p, fill('#17181B')); c.drawOval(skia.Rect(170, -330, 1750, 1000), stroke(40, '#0A0B0C')); c.drawOval(skia.Rect(200, -300, 1720, 970), stroke(9, '#4A4D52')); light(c, m[5], (), (-50, -50, W + 50, H + 50)); rain(c, t, .5, .5); vignette(c, 1.1)


@shot(79)
def s79(c, t, u, lt):
    if t < 198.35: bokeh(c, t, '#3A3036', '#0C0A0D'); d = E(t, 198.0, .25); phone(c, t, 960, 560, 1.0 + .06 * u, lambda c: scr_low(c, t, .04, d), -3, '#FF4A3A', drops=9); bighand(c, 1210, 900, 40, 3.6); rain(c, t, .5, .5); vignette(c, 1.2)
    else:
        k = E(t, 198.85, .5); s = K(t, 198.4, .3); OUT(c, t, u, ((8.6, 25.05, .5, 9.7, 24.85, 3.1, 1400), (8.7, 25.05, .6, 9.7, 24.85, 3.1, 1450)), 'dark', act=[sit_r(t, expr='focused', look=(-.2, .9), lean=4, wh=((-90, lerp(70, 40, k)), (lerp(-60, -60, k), lerp(-10, 60, k))), over=lambda c: k < .85 and handheld(c, lerp(-108, -60, k), lerp(-610, -600, k), .95 * (1 - .4 * k), -8))], bridge=0, **ND)


@shot(80)
def s80(c, t, u, lt):
    h = E(t, 199.75, .16); up = E(t, 200.0, .42); bg = E(t, 200.3, .3); X = SIT_X - 1.0 * up
    OUT(c, t, u, ((8.7, 25.1, .6, 9.8, 24.9, 3.1, 1350), (6.6, 25.6, -1.6, 8.8, 25.1, 3.1, 1100)), ('dark', 'noon', u), act=[hero_at(t, X, ROOF, SIT_Z, view='q', dir=-1, crouch=400 * (1 - up), legs=((0, lerp(230, -20, up), 0), (0, lerp(270, 40, up), 0)), lean=-8 * (1 - up) + 10 * math.sin(math.pi * up), expr='tired' if h < .5 else 'surprised', blink=0, look=(-.5, -.9 * h), head_tilt=8 * h, pack=bg > .6, wh=((-140, lerp(150, 200, up)), (60, lerp(150, 210, up))), over=None if bg > .6 else (lambda c: bagprop(c, -170, -20 - 330 * bg, 1.0, -10)))], after=lambda c, k: 0 < K(t, 199.75, .4) < 1 and splash(c, *k.P(X, ROOF + 1.3, SIT_Z)[:2], K(t, 199.75, .4), .6, 12), bridge=0, **ND)


EX, EZ = -4.5, 12.75      # the spot at the parapet, between the stair hut and the AC
@shot(81)
def s81(c, t, u, lt):
    g = K(t, 201.03, 1.6); x = lerp(8.4, -4.3, g); z = lerp(2.4, 2.9, g); jp = K(t, 201.98, .34); y = ROOF + .62 * math.sin(math.pi * jp) * (0 < jp < 1); stp = E(t, 202.55, .2)
    OUT(c, t, 0, (x - .8 + .6 * g, 25.7, -2.6, x - .7, 25.2, 4, 1050), 'noon', act=[hero_at(t, x, y, z, view='side', dir=-1, lean=22 - 26 * stp, expr='determined', wh=((-110, 80), (-60, 150)) if 0 < jp < 1 else None, **(dict(walk(t * 14, 1.5)) if not 0 < jp < 1 else dict(legs=((0, 150, 90), (0, -150, 80)))))], bridge=0, shake=5, after=lambda c, k: splash(c, *k.P(x + .5, ROOF, z)[:2], (t * 4.4) % 1, .8, 9, int(t * 4.4)), front=False, **ND)


def torch_wave(t, a=36, sp=7.2): q = math.radians(-54 + min(a, 26) * S1(t, sp)); return 285 * math.cos(q), 285 * math.sin(q)


@shot(82)
def s82(c, t, u, lt):
    r = E(t, 203.0, .35); vx, vy = torch_wave(t); hx, hy = lerp(30, vx, r), lerp(255, vy, r); lit = t > 203.25; ang = math.degrees(math.atan2(hy, hx)); X = 60
    k = ((EX - 1.4, 24.75, 16.6, EX + .1, 25.35, EZ, 1000), (EX - .9, 24.6, 16.2, EX + .1, 25.45, EZ, 1050))
    def hl(c, q): heli_at(c, q, lerp(30, 14, u), 44, -52, t, d=-1, bank=-4, lamp=(115, 500, 140, .7))
    OUT(c, t, u, k, 'noon', back=hl, act=[hero_at(t, EX, ROOF, EZ, expr='scared' if t < 204.7 else 'hopeful', blink=0, look=(.2, -.9), hands=((-60, 200), (hx, hy)), over=lambda c: (torch(c, 84 + hx + 30 * math.cos(math.radians(ang)), -724 + hy + 30 * math.sin(math.radians(ang)), ang, .9), lit and beam(c, 84 + hx * 1.5, -724 + hy * 1.5, ang, 1500, 420, .85)))], bridge=0, amb=.55, rn=.8, wind=.6)


@shot(83)
def s83(c, t, u, lt):
    OUT(c, t, u, ((34, 52, 66, 0, 22, 8, 1200), (24, 45, 54, -2, 23, 9, 1300)), 'noon', act=[hero_at(t, EX, ROOF, EZ, view='front', hands=((-150, -230 + 60 * S1(t, 8)), (150, -230 - 60 * S1(t, 8))), bob=80 * abs(S1(t, 7)))], bridge=0, after=lambda c, k: (glow(c, *k.P(EX + .4 + .5 * S1(t, 7), 26.2, EZ)[:2], 62, '#FFF6DA', 255), glow(c, *k.P(EX + .4 + .5 * S1(t, 7), 26.2, EZ)[:2], 20, '#FFFFFF', 255)), rn=.9, wind=.6, deb=5)


@shot(84)
def s84(c, t, u, lt):
    tr = E(t, 207.2, 1.0); lz = lerp(48, 13.2, ease(K(t, 207.5, 2.6))); hp = (lerp(26, 6, K(t, 207.1, 3.4)), 41, 70)
    if t < 208.7:
        def hl(c, k):
            x, y, d = k.P(*hp); s = k.f / d
            if tr < .5: heli(c, x, y, s, t, d=-1, bank=-6 * tr, lamp=None)
            else: heli_front(c, x, y, s, t, -4 * (1 - tr))
            q = k.P(lerp(8, EX, K(t, 207.5, 2)), level(t), lz); a = math.degrees(math.atan2(q[1] - y, q[0] - x)); beam(c, x, y - .5 * s, a, math.hypot(q[0] - x, q[1] - y) * 1.05, 260, .8); c.save(); c.translate(q[0], q[1]); c.scale(1, .3); glow(c, 0, 0, 460, '#FFF0C8', 170); c.restore()
        OUT(c, t, K(t, 207.03, 1.67), ((-5.2, 25.9, 8.0, -2, 31, 40, 1000), (-5.1, 25.8, 8.4, -1.6, 31, 40, 1000)), 'noon', act=[hero_at(t, EX, ROOF, EZ, view='back', hands=(None, (lerp(120, 60, E(t, 207.6, .8)), lerp(-255, 200, E(t, 207.6, .8)))))], after=hl, bridge=0, rn=.55, wind=.35)
    else:
        e = E(t, 209.0, .6); OUT(c, t, K(t, 208.7, 2.1), ((EX - .5, 25.45, 15.4, EX, 25.45, EZ, 1250), (EX - .4, 25.5, 15.0, EX, 25.5, EZ, 1300)), 'noon', act=[hero_at(t, EX, ROOF, EZ, view='front', expr='surprised' if t < 209.05 else 'smile', look=(.1, -.6), blink=blinkf(t))], bridge=0, lamps=[lambda k: (lerp(700, 960, e), 560, 900, '#FFE9B8', .9 * e)], after=lambda c, k: glow(c, 960, 500, 900, '#FFE9B8', 60 * e), rn=.45, wind=.35)


@shot(85)
def s85(c, t, u, lt):
    h = 211.5; g = E(t, h, .7); far_ = K(t, h, 2.0); hp = (6 + 34 * ease(far_), 41 + 3 * far_, 70 + 8 * far_)
    def hl(c, k): x, y, d = k.P(*hp); s = k.f / d; (heli_front(c, x, y, s, t, 26 * g + 4 * S1(t, 9)) if t < h + .5 else heli(c, x, y, s, t, d=1, bank=20 - 8 * far_)); a = 100 - 60 * g; beam(c, x, y - .5 * s, a, 700, 200, .7 * (1 - .5 * far_))
    def ad(c, k):
        q = K(t, 211.7, 1.3); X, Y = -34 + 62 * q, 22 + 9 * math.sin(3 * q); p = k.P(X, Y, 30); s = k.f / p[2]
        if 0 < q < 1: c.save(); c.translate(p[0], p[1]); c.rotate(-8 + 420 * q * (q > .1)); c.scale(s / 100, s / 100); r = skia.Rect(-260, -130, 260, 130); c.drawRect(r, fill('#C24A36')); c.drawRect(r, stroke(16)); S.text(c, 'SALE', 0, 50, 150, '#FFF3D8'); c.restore()
    OUT(c, t, u, ((-5.1, 25.8, 8.4, -1.6, 31, 40, 1000), (-5.1, 25.8, 8.4, 3.5, 31, 40, 1000)), 'noon', act=[hero_at(t, EX, ROOF, EZ, view='back', lean=-6 * g, hands=((-40 - 60 * g, 200), (lerp(60, 120, g), lerp(200, -40 + 40 * u, g))))], after=lambda c, k: (hl(c, k), ad(c, k)), bridge=0, rn=.6 + .5 * g, wind=.4 + 1.1 * g, spr=.8 * g, shake=14 * g * (1 - .5 * u), roll=5 * g + 2 * S1(t, 3) * g, lamps=[lambda k: (960, 700, 900, '#FFE9B8', .6 * (1 - g))])


@shot(86)
def s86(c, t, u, lt):
    g = K(t, 213.6, 1.3); x = lerp(EX, -2.7, ease(g)); q = K(t, 213.53, 2.0); hide = K(t, 215.0, .55)
    def hl(c, k): q < 1 and heli_at(c, k, lerp(40, 92, q), lerp(43, 40, q), lerp(78, 96, q), t, d=1, bank=10)
    OUT(c, t, u, ((-8.2, 26.2, 9.4, 14, 28.6, 26, 1050), (-7.6, 26.2, 9.0, 16, 28.2, 24, 1300)), ('noon', 'dark', .5 * u), act=[hero_at(t, x, ROOF, EZ, view='back' if g >= 1 else 'side', dir=1, expr='sad', **(walk(t * 8, .9) if g < 1 else {}))], back=hl, bridge=0, sky_speed=5, rn=.7, wind=.7)


DROPX = -2.7
@shot(87)
def s87(c, t, u, lt):
    f = E(t, 217.5, .32); h2 = E(t, 218.0, .4); q = PULSE(t, 217.8, .3) if t > 217.8 else 0; TA = dict(over=lambda c: torch(c, 150, -470 + 0, 60, .8)) if False else {}
    OUT(c, t, u, ((-4.4, 25.4, 8.0, -2.7, 25.1, 12.4, 1000), (-3.9, 24.65, 9.8, -2.7, 24.6, 12.2, 1150)), 'dark', act=[hero_at(t, DROPX, ROOF, 11.9, view='side', dir=1, expr='sad' if t < 217.5 else 'pain', crouch=222 * f, legs=((0, lerp(-10, -220, f), 0), (0, lerp(20, -195, f), 0)), lean=lerp(0, 62, h2) + 6 * f, wh=((lerp(10, 110, h2), lerp(270, 236, h2)), (lerp(20, 160, h2), lerp(270, 236, h2))), **TA)], after=lambda c, k: (lie_torch(c, k, t, DROPX + (.85 if t > 218 else .12), 11.7, 8 if t > 218 else 80), [splash(c, *k.P(DROPX + dx, ROOF, 11.8)[:2], K(t, 217.8 + .3 * i, .6), 1.4 - .5 * i, 14, i) for i, dx in enumerate((-.2, .7))]), shake=9 * q, bridge=0, rn=.75, wind=.5)


def lie_torch(c, k, t, X, Z, a=8):
    """The torch hanging by its cord at his wrist, lit, resting on the wet concrete."""
    if t < 218.35 and t > 217.5: return
    x, y, d = k.P(X, ROOF + (.08 if t > 218 else .75), Z); s = k.f / d / 1000 * 1.75; c.save(); c.translate(x, y); torch(c, 0, 0, a, .8 * s * 1.0); beam(c, 90 * s, 0, a, 900 * s, 200 * s, .8); c.restore()


@shot(88)
def s88(c, t, u, lt):
    up = E(t, 221.2, .9); tr = E(t, 222.6, .5); OUT(c, t, u, ((-1.4, 24.62, 9.9, -2.35, 24.72, 11.9, 1250), (-1.7, 24.8, 10.4, -2.5, 24.85, 11.9, 1350)), 'dark', act=[hero_at(t, DROPX, ROOF, 11.9, view='side' if up < .7 else 'q', dir=1, expr='sad' if up < .3 else 'surprised' if tr > .3 else 'worried', blink=1 if up < .15 else 0, look=(.3 + .6 * tr, .5 - .6 * up), crouch=222, legs=((0, -220, 0), (0, -195, 0)), lean=68 - 42 * up, wh=((110, 236), (160, 236 - 10 * up)))], after=lambda c, k: [ring(c, *k.P(DROPX + dx, ROOF, 11.4 + .2 * i)[:2], 90, t * (1 + 1.5 * K(t, 220.5, 2)), .9 * K(t, 220, 1.5), 3) for i, dx in enumerate((.9, -.5, .3))], bridge=0, rn=.6, wind=.35)


@shot(89)
def s89(c, t, u, lt):
    g = E(t, 224.15, .7); OUT(c, t, u, ((-5.4, 25.2, 9.0, -1.5, 25.0, 30, 1000), (-5.0, 26.2, 9.6, .5, 24.0, 32, 1000)), 'dark', act=[hero_at(t, lerp(DROPX, EX + .4, .8 * g), ROOF, 12.5, view='back', crouch=220 * (1 - g), lean=0, hands=((-90, 150), (90, 150)), legs=((0, -10, 0), (0, 10, 0)), over=lambda c: torch(c, 190, -470 + 14 * S1(t, 3), 88 + 10 * S1(t, 3), .7))], bridge=0, deb=12, sea_speed=3, rn=.6, wind=.45)


def boat_pos(t):
    """The rescue boat's path in metres (x, z)."""
    q = K(t, 226.3, 10.5); return lerp(34, 1.5, ease(q)), lerp(27, 17.6, ease(q))


@shot(90)
def s90(c, t, u, lt):
    L = level(t); x, z = boat_pos(t); dz = .8 * math.sin(math.pi * K(t, 227.6, .9)); OUT(c, t, u, ((x - 12, L + 1.0, z - 8, x, L + 1.2, z, 1750), (x - 11.4, L + 1.1, z - 8.4, x - .5, L + 1.2, z, 1850)), ('noon', 'dark', .4), show_roof=False, act=[(z, lambda c, k: boat(c, k, x, z + dz, L, t)), (z - 2.4, lambda c, k: plank(c, k, x - 9 + 6 * lt * 1.6, z - 1.8, L, t, 1.4))], rn=.6, wind=.5, chop=1.8, sea_speed=3)


@shot(91)
def s91(c, t, u, lt):
    L = level(t); a = K(t, 229.2, .9); x, z = boat_pos(t); x0, z0 = 14 - 5 * u, 34 - 6 * u
    def bow(c, k): c.save(); c.translate(960, 1000 + 16 * S1(t, 2.6)); c.rotate(3 * S1(t, 2.2)); h = _poly([(-900, 260), (-520, 20), (-60, -110, 0, -120), (60, -110, 520, 20), (900, 260)]); c.drawPath(h, fill('#F07A1E')); c.drawPath(h, stroke(14)); c.drawPath(_poly([(-440, 40), (0, -66, 440, 40)], False), stroke(20, '#F6F1E4')); c.drawRect(skia.Rect(-36, -190, 36, -110), fill('#3A4145')); c.drawRect(skia.Rect(-36, -190, 36, -110), stroke(10)); c.restore(); p = k.P(EX, 25, 13); an = math.degrees(math.atan2(p[1] - 860, p[0] - 960)); beam(c, 960, 860, lerp(-150, an, ease(a)), 1100, 330, .7)
    OUT(c, t, u, ((x0, L + 2.6, z0, EX + 1, 25.0, 13, 1050), (x0 - 1.5, L + 2.5, z0 - 2.5, EX + .6, 25.1, 13, 1200)), ('noon', 'dark', .4), act=[hero_at(t, EX, ROOF, EZ, view='front', expr='surprised', bob=6 * S1(t, 2))], after=bow, bridge=0, rn=.6, wind=.5, shake=4, deb=5, sea_speed=3, lamps=[lambda k: (*k.P(EX, 25, 13)[:2], 380, '#FFF0C8', .8 * ease(a))])


@shot(92)
def s92(c, t, u, lt):
    a, b = 28 * S1(t, 8), 28 * S1(t, 8, .9); q = lambda s, d: (285 * math.cos(math.radians(-90 + s * 34 + d)), 285 * math.sin(math.radians(-90 + s * 34 + d))); l, r = q(-1, a), q(1, b); an = math.degrees(math.atan2(r[1], r[0]))
    OUT(c, t, u, ((EX - 1.0, 24.65, 16.8, EX, 25.35, EZ, 1000), (EX - .7, 24.75, 16.0, EX, 25.45, EZ, 1080)), ('noon', 'dark', .3), act=[hero_at(t, EX, ROOF, EZ, view='front', expr='smile', look=(.2, .1), hands=(l, r), bob=46 * abs(S1(t, 4)), over=lambda c: (torch(c, 84 + r[0] * 1.1, -724 + r[1] * 1.1, an, .9), beam(c, 84 + r[0] * 1.5, -724 + r[1] * 1.5, an, 1200, 330, .7)))], bridge=0, lamps=[lambda k: (960, 560, 950, '#FFF0C8', .6)], rn=.6, wind=.5)


from . import ep03c as _c3
def overlay(c, t): _c3.overlay(c, t)
