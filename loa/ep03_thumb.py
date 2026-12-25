"""Thumbnail of Episode 03 (1920x1080): the hero, large, holding on to a pipe; a drowned building and the wave behind him.  python3 -m loa.ep03_thumb out.png"""
import math, random, sys
import numpy as np, skia
from .shorts import BLACK
W, H = 1920, 1080


def col(h, a=255): return skia.Color(int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), int(a))
def P(h, a=255, w=0, b=0, sh=None):
    p = skia.Paint(AntiAlias=True, Color=col(h, a))
    if w: p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(w); p.setStrokeJoin(skia.Paint.kRound_Join); p.setStrokeCap(skia.Paint.kRound_Cap)
    if b: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, b))
    if sh: p.setShader(sh)
    return p
def lin(x0, y0, x1, y1, *s): return skia.GradientShader.MakeLinear([(x0, y0), (x1, y1)], [col(*c) if isinstance(c, tuple) else col(c) for c in s])
def rad(x, y, r, *s): return skia.GradientShader.MakeRadial((x, y), r, [col(*c) if isinstance(c, tuple) else col(c) for c in s])
def smooth(pts, close=True, k=.5):
    """A soft curve through the points; a point with a third value is a sharp corner."""
    n = len(pts); p = skia.Path(); p.moveTo(*pts[0][:2]); g = lambda i: pts[i % n] if close else pts[max(0, min(n - 1, i))]
    for i in range(n if close else n - 1):
        a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2); t1 = (0, 0) if len(b) > 2 else ((c[0] - a[0]) * k / 3, (c[1] - a[1]) * k / 3); t2 = (0, 0) if len(c) > 2 else ((d[0] - b[0]) * k / 3, (d[1] - b[1]) * k / 3)
        p.cubicTo(b[0] + t1[0], b[1] + t1[1], c[0] - t2[0], c[1] - t2[1], c[0], c[1])
    if close: p.close()
    return p
def poly(pts, close=True):
    p = skia.Path(); p.moveTo(*pts[0]); [p.lineTo(*q) for q in pts[1:]]; close and p.close(); return p
def clip(c, p): c.save(); c.clipPath(p, doAntiAlias=True)


def sky(c, r):
    c.drawRect(skia.Rect(0, 0, W, H), P('#000000', sh=lin(0, 0, 0, 900, '#0A1420', '#17304A', '#3C6278')))
    for i in range(46): x, y = r.uniform(-100, W), r.uniform(-60, 420); c.drawOval(skia.Rect.MakeXYWH(x, y, r.uniform(260, 620), r.uniform(50, 130)), P(r.choice(['#0A131E', '#101F2E', '#29465C', '#1B3246']), r.uniform(50, 120), b=28))
    bolt = [(1000, -10), (968, 110), (1010, 130), (950, 300), (985, 312), (940, 470)]
    c.drawPath(poly(bolt, False), P('#9FD4FF', 150, 26, 22)); c.drawPath(poly(bolt, False), P('#E9F7FF', 255, 7)); c.drawPath(poly([(1010, 130), (1060, 210), (1050, 280)], False), P('#CDEBFF', 220, 4))
    for x, w, h, k in [(690, 130, 420, '#1A2F40'), (800, 110, 330, '#21394B'), (905, 150, 450, '#1C3344'), (1765, 200, 400, '#1A2F40')]:
        c.drawRect(skia.Rect(x, 870 - h, x + w, 900), P(k)); [c.drawRect(skia.Rect(x + 16 + i * 32, 890 - h + j * 42, x + 32 + i * 32, 912 - h + j * 42), P('#F2B24A' if r.random() < .16 else '#122230', 220)) for i in range(int(w / 34)) for j in range(int(h / 44))]


def building(c, r):
    ex, ty, by = 1390, 372, 960; L, R = 1075, 1835
    top = lambda x: ty + (ex - x) * .15 if x < ex else ty + (x - ex) * .12
    bot = lambda x: by - (ex - x) * .05 if x < ex else by - (x - ex) * .03
    for a, b, k in ((L, ex, ('#2B3036', '#454238')), (ex, R, ('#6B5F4C', '#8B7857'))):
        f = poly([(a, top(a)), (b, top(b)), (b, bot(b)), (a, bot(a))]); c.drawPath(f, P(k[0], sh=lin(0, ty, 0, by, *k))); clip(c, f)
        for i in range(260): x, y = r.uniform(a, b), r.uniform(ty, by); c.drawLine(x, y, x + r.uniform(20, 90), y + r.uniform(-4, 10) * (1 if b == R else -1), P(r.choice(['#1C1D20', '#B39A6E', '#14161A']), r.uniform(8, 34), r.uniform(2, 8)))
        nc = 3 if b == ex else 4; nr = 4; hh = lambda x, v: top(x) + (bot(x) - top(x)) * v
        for j in range(nr):
            v = .09 + j * .235; c.drawPath(poly([(a, hh(a, v - .055)), (b, hh(b, v - .055))], False), P('#15171A', 170, 7))
            for i in range(nc):
                x0 = a + (b - a) * (i + .2) / nc; x1 = a + (b - a) * (i + .8) / nc; q = [(x0, hh(x0, v)), (x1, hh(x1, v)), (x1, hh(x1, v + .135)), (x0, hh(x0, v + .135))]; lit = (i * 3 + j * 5 + (b == ex)) % 4 != 1 if b == R else (i + j) % 3 == 0
                if lit: c.drawPath(poly(q), P('#FFB43C', 150, b=26))
                c.drawPath(poly(q), P('#000000', sh=lin(0, q[0][1], 0, q[2][1], '#FFE08A', '#F49A2A') if lit else lin(0, q[0][1], 0, q[2][1], '#16283A', '#2C4960')))
                mx = (x0 + x1) / 2; my = v + .06; c.drawLine(mx, hh(mx, v), mx, hh(mx, v + .135), P('#17130F', w=7)); c.drawLine(x0, hh(x0, my), x1, hh(x1, my), P('#17130F', w=6)); c.drawPath(poly(q), P('#0C0D10', w=9)); c.drawLine(x0 - 8, hh(x0, v + .142), x1 + 8, hh(x1, v + .142), P('#A5936F' if b == R else '#57554C', w=9))
        c.restore(); c.drawPath(f, P('#07080B', w=12))
    c.drawPath(poly([(L - 14, top(L) - 6), (ex, ty - 12), (R + 14, top(R) - 6), (R + 14, top(R) + 24), (ex, ty + 20), (L - 14, top(L) + 24)]), P('#4B4840')); c.drawPath(poly([(L - 14, top(L) - 6), (ex, ty - 12), (R + 14, top(R) - 6), (R + 14, top(R) + 24), (ex, ty + 20), (L - 14, top(L) + 24)]), P('#07080B', w=9))


def water(c, r):
    s = [(-20, 860), (300, 846), (700, 868), (1000, 850), (1240, 872), (1500, 850), (1960, 880), (1960, 1100, 1), (-20, 1100, 1)]; w = smooth(s); c.drawPath(w, P('#000000', sh=lin(0, 840, 0, 1080, '#4F7A78', '#2A4C52', '#10242C'))); clip(c, w)
    for i in range(170): x, y = r.uniform(500, 1960), r.uniform(870, 1090); l = r.uniform(30, 150) * (.5 + (y - 850) / 230); c.drawPath(smooth([(x, y), (x + l / 2, y - r.uniform(4, 14)), (x + l, y + 2)], False), P(r.choice(['#8FC0B8', '#1A343C', '#C9E6DE', '#16303A']), r.uniform(60, 170), r.uniform(3, 8)))
    for x, y, l in ((1440, 905, 200), (1610, 930, 240), (1700, 890, 140)):
        for i in range(12): q = x + r.uniform(-l / 2, l / 2); z = y + r.uniform(-30, 80); c.drawLine(q, z, q + r.uniform(20, 70), z, P('#FFC45A', r.uniform(60, 170), r.uniform(4, 9)))
    c.restore()


def foam(c, r, pts, s, n=3, ink=True):
    """One body of foam: a dark edge, then three lighter layers that sit higher and higher."""
    D = [(x + r.uniform(-.75, .75) * s, y + r.uniform(-.55, .55) * s, s * r.uniform(.42, 1.0)) for x, y in pts for _ in range(n * 2)] + [(x, y, s * .95) for x, y in pts]
    for grow, dy, dx, k in ((9, 0, 0, '#07131A') if ink else (0, 0, 0, '#5C8987'), (0, 0, 0, '#6E9C9A'), (-.16 * s, -.12 * s, -.05 * s, '#A9CECA'), (-.36 * s, -.24 * s, -.1 * s, '#DCEEEA'), (-.58 * s, -.36 * s, -.14 * s, '#FFFFFF')):
        for x, y, q in D: q + grow > 1 and c.drawCircle(x + dx, y + dy, q + grow, P(k))


def wave(c, r):
    """The wave comes round the building from the right."""
    f = smooth([(1960, 500, 1), (1880, 470), (1790, 520), (1700, 620), (1640, 742), (1540, 836), (1380, 890, 1), (1420, 985), (1960, 1020, 1)]); c.drawPath(f, P('#000000', sh=lin(1500, 560, 1900, 960, '#6FA39B', '#2F5D60', '#143038'))); clip(c, f)
    for i in range(34): u = i / 33; x = 1930 - 470 * u; y = 500 + 370 * u ** .8; c.drawPath(smooth([(x, y), (x + 40 + 30 * u, y + 90 - 30 * u), (x + 130, y + 210 - 110 * u)], False), P(r.choice(['#BFE3DA', '#1B3C44', '#8CC0B6']), r.uniform(90, 190), r.uniform(5, 12)))
    c.drawRect(skia.Rect(1300, 860, 1960, 1020), P('#000000', sh=lin(0, 870, 0, 985, ('#305559', 0), '#305559'))); c.restore()
    foam(c, r, [(1920, 478), (1868, 474), (1812, 500), (1762, 545), (1716, 600), (1684, 662), (1648, 726), (1598, 786), (1536, 828), (1462, 860), (1398, 884)], 46)
    for i in range(60): x, y = r.uniform(1340, 1940), r.uniform(935, 1060); l = r.uniform(50, 170); c.drawPath(smooth([(x, y), (x + l / 2, y - r.uniform(5, 14)), (x + l, y + 2)], False), P(r.choice(['#9CCBC4', '#17333B', '#D6EEE8']), r.uniform(60, 170), r.uniform(4, 8)))
    for i in range(70): u = r.random(); x = 1900 - 520 * u - r.uniform(0, 130); y = 470 + 380 * u - r.uniform(-10, 120); c.drawCircle(x, y, r.uniform(3, 11), P('#F1FAF7', r.uniform(150, 255)))


def car(c, r):
    c.save(); c.translate(1130, 872); c.rotate(-11); c.scale(1.02, 1.02)
    b = smooth([(-190, 26), (-196, -22), (-150, -44), (-92, -52), (-46, -112), (66, -116), (118, -54), (190, -34), (206, 10), (196, 50), (-180, 54)], k=.62); c.drawPath(b, P('#000000', sh=lin(0, -116, 0, 54, '#E1483A', '#7F1E1C'))); clip(c, b); c.drawRect(skia.Rect(-220, 14, 220, 80), P('#5A1416', 190)); c.drawPath(smooth([(-150, -40), (-30, -50), (180, -30)], False), P('#FF9C82', 220, 7)); c.restore(); c.drawPath(b, P('#07080B', w=11))
    for q in ([(-78, -54), (-38, -100), (4, -102), (4, -54)], [(20, -54), (20, -103), (60, -103), (96, -54)]): c.drawPath(poly(q), P('#0F2230')); c.drawPath(poly(q), P('#07080B', w=8)); c.drawLine(q[0][0] + 26, q[0][1] - 8, q[1][0] + 22, q[1][1] + 12, P('#7FB2C8', 200, 7))
    c.drawCircle(188, -8, 90, P('#FFE9A0', 120, b=40)); c.drawPath(poly([(190, -26), (560, -96), (560, 120), (190, 10)]), P('#000000', sh=lin(190, 0, 520, 0, ('#FFF0B0', 150), ('#FFF0B0', 0)), b=10)); c.drawOval(skia.Rect(170, -26, 204, 12), P('#FFF6CF')); c.drawOval(skia.Rect(170, -26, 204, 12), P('#07080B', w=6)); c.restore()
    w = smooth([(900, 900), (1000, 884), (1100, 898), (1220, 876), (1350, 894), (1350, 1010, 1), (900, 1010, 1)]); c.drawPath(w, P('#000000', sh=lin(0, 876, 0, 1010, '#456F6E', '#355C60', ('#24464D', 0)))); foam(c, r, [(914 + i * 27, 898 + 9 * math.sin(i * 1.7) - (i > 8) * 6) for i in range(17)], 19, 2)


def rain(c, r, n, w, a, l, k='#CFE6F2'):
    for i in range(n): x, y = r.uniform(-60, W + 200), r.uniform(-80, H); q = r.uniform(.5, 1) * l; c.drawLine(x, y, x - q * .42, y + q, P(k, a * r.uniform(.5, 1), w * r.uniform(.6, 1.2)))


def shade_tex(c, path, r, cols, n, box, ang=(.4, .9), a=(12, 46)):
    clip(c, path)
    for i in range(n): x, y = r.uniform(box[0], box[2]), r.uniform(box[1], box[3]); l = r.uniform(24, 120); t = r.uniform(*ang); c.drawLine(x, y, x + l * math.cos(t), y + l * math.sin(t), P(r.choice(cols), r.uniform(*a), r.uniform(3, 12)))
    c.restore()


INK = '#07080B'
def wet(c, r, pts):
    """Beads of water with a light on each."""
    for x, y, s in pts: d = smooth([(x, y - s * 1.7, 1), (x + s * .8, y + s * .1), (x, y + s), (x - s * .8, y + s * .1)], k=.9); c.drawPath(d, P('#000000', sh=lin(0, y - s, 0, y + s, '#D8F3FF', '#5FA9CC'))); c.drawPath(d, P(INK, w=max(3, s * .22))); c.drawOval(skia.Rect(x - s * .42, y - s * .3, x - s * .1, y + s * .34), P('#FFFFFF', 235))


def hero(c, r):
    pipe = skia.Rect(26, -40, 128, 1120)
    # body
    body = smooth([(150, 1120, 1), (140, 960), (205, 830), (330, 760), (560, 752), (720, 800), (815, 905), (850, 1120, 1)]); c.drawPath(body, P('#000000', b=40, a=150)); c.drawPath(body, P('#000000', sh=lin(180, 780, 840, 1080, '#333F1C', '#5C6F2D', '#4A5B25')))
    shade_tex(c, body, r, ['#1C2410', '#7F9440', '#262F14'], 260, (140, 760, 850, 1080)); clip(c, body)
    c.drawPath(smooth([(140, 1120, 1), (150, 900), (260, 800), (300, 900), (270, 1120, 1)]), P('#1D2611', 190)); c.drawPath(smooth([(560, 1120, 1), (600, 1000), (560, 860), (690, 980), (720, 1120, 1)]), P('#252F14', 170)); c.drawPath(smooth([(838, 1120), (806, 920), (712, 806)], False), P('#F0C75A', 235, 13)); c.restore(); c.drawPath(body, P(INK, w=17))
    # far strap, near strap with a buckle
    for q, w in (([(655, 800), (700, 900), (704, 1110)], 62), ([(318, 790), (404, 880), (430, 1110)], 86)): c.drawPath(smooth(q, False), P(INK, w=w + 26)); c.drawPath(smooth(q, False), P('#2A2B30', w=w)); c.drawPath(smooth([(x + w * .3, y) for x, y in q], False), P('#565A63', w=8)); c.drawPath(smooth([(x - w * .34, y) for x, y in q], False), P('#121317', w=9))
    c.save(); c.translate(424, 990); c.rotate(6); b = skia.RRect.MakeRectXY(skia.Rect(-62, -40, 62, 40), 12, 12); c.drawRRect(b, P(INK, w=30)); c.drawRRect(b, P('#8D949C', w=16)); c.drawLine(-52, -40, 50, -40, P('#E4EAEE', w=5)); c.drawLine(0, -34, 0, 34, P('#8D949C', w=11)); c.restore()
    # hood behind the face
    hood = smooth([(262, 690), (196, 600), (160, 470), (190, 300), (290, 150), (440, 70), (580, 78), (700, 150), (786, 282), (818, 430), (800, 570), (740, 690), (640, 782), (560, 836, 1), (440, 800), (340, 760)], k=.8)
    c.drawPath(hood, P('#000000', b=46, a=170)); c.drawPath(hood, P('#000000', sh=lin(180, 150, 800, 700, '#2D3818', '#56682A', '#6B8035'))); shade_tex(c, hood, r, ['#1A220E', '#87A045', '#232C13', '#3E4C20'], 420, (150, 70, 820, 830), (.9, 1.9)); clip(c, hood)
    for q in ([(168, 560), (200, 380), (300, 250), (262, 420), (290, 560), (250, 640)], [(350, 140), (470, 100), (420, 170), (300, 262)], [(262, 660), (330, 640), (420, 790), (330, 770)]): c.drawPath(smooth(q), P('#1B240F', 175))
    for q in ([(300, 230), (380, 170), (470, 140)], [(250, 520), (262, 420), (300, 340)], [(560, 120), (640, 150), (706, 214)], [(300, 640), (350, 700), (430, 750)]): c.drawPath(smooth(q, False), P('#10160A', 220, 9))
    c.drawPath(smooth([(180, 560), (150, 450), (190, 292), (296, 146), (440, 68), (580, 74)], False), P('#A9D6E6', 210, 20)); c.drawPath(smooth([(700, 150), (790, 282), (822, 430), (804, 570), (742, 694), (640, 786)], False), P('#FFD364', 240, 22)); c.restore(); c.drawPath(hood, P(INK, w=19))
    inner = smooth([(330, 640), (300, 520), (330, 392), (430, 262), (570, 190), (668, 206), (742, 300), (776, 430), (762, 560), (690, 680), (580, 776), (548, 800, 1), (430, 742)], k=.8); c.drawPath(inner, P('#0B0D0B')); 
    # face
    face = smooth([(350, 560), (344, 470), (392, 366), (492, 272), (600, 236), (680, 262), (734, 350), (752, 460), (730, 572), (660, 666), (556, 708), (448, 690), (380, 634)], k=.86); c.drawPath(face, P('#000000', sh=lin(350, 300, 750, 640, '#C3CBD6', '#EFF0F2', '#FFF6E2'))); clip(c, face)
    c.drawPath(smooth([(330, 640), (330, 440), (420, 320), (560, 222), (700, 230), (760, 330), (706, 290), (600, 272), (480, 330), (400, 430), (384, 540), (430, 660), (400, 700)]), P('#7F8DA3', 200)); c.drawPath(smooth([(400, 660), (540, 700), (700, 640), (640, 760), (440, 740)]), P('#A9B1BF', 150)); shade_tex(c, face, r, ['#8E9AAC', '#FFFFFF'], 110, (340, 240, 750, 700), (.8, 1.4), (10, 34)); c.restore(); c.drawPath(face, P(INK, w=15))
    # eyes, brows, open mouth
    for x, y, w, h, t in ((560, 432, 37, 64, 4), (698, 424, 25, 56, 4)): c.save(); c.translate(x, y); c.rotate(t); c.drawOval(skia.Rect(-w, -h, w, h), P(INK)); c.restore()
    c.drawPath(smooth([(468, 300, 1), (500, 290), (566, 334), (622, 346), (640, 326, 1), (650, 352), (622, 376), (556, 364), (500, 322)], k=.8), P(INK)); c.drawPath(smooth([(676, 334, 1), (690, 352), (720, 344), (748, 318, 1), (748, 344), (716, 372), (684, 370)], k=.8), P(INK))
    m = smooth([(536, 610), (570, 548), (636, 524), (694, 540), (708, 584), (690, 634), (640, 660), (580, 656)], k=.86); c.drawPath(m, P('#24090C')); clip(c, m); c.drawOval(skia.Rect(560, 604, 704, 720), P('#D8606A')); c.drawPath(smooth([(610, 640), (636, 622), (668, 622)], False), P('#F39AA0', 220, 8)); c.drawPath(smooth([(560, 556), (636, 520), (700, 536), (694, 562), (630, 556), (572, 586)]), P('#F6F4EE')); c.restore(); c.drawPath(m, P(INK, w=13))
    # scratches, a cold-sweat drop, wet beads
    for a in ([(420, 560), (478, 604)], [(410, 590), (460, 628)], [(470, 552), (430, 634)], [(600, 262), (640, 300)], [(634, 256), (610, 304)]): c.drawLine(*a[0], *a[1], P('#4A5160', 230, 6))
    wet(c, r, [(446, 452, 34)]); [c.drawPath(smooth([(x, y), (x + 3, y + l * .5), (x - 2, y + l)], False), P('#8CC4DC', 210, 7)) for x, y, l in ((498, 610, 46), (720, 500, 40))]
    wet(c, r, [(566, 838, 15), (300, 300, 12), (246, 470, 14), (420, 150, 12), (640, 134, 11), (742, 250, 13), (780, 640, 14), (690, 762, 12), (352, 800, 12), (610, 906, 13), (520, 960, 11)])
    for q in ([(520, 800), (510, 880), (516, 960)], [(588, 800), (604, 880), (598, 950)]): c.drawPath(smooth(q, False), P(INK, w=26)); c.drawPath(smooth(q, False), P('#8CA04C', w=11)); c.drawLine(q[-1][0], q[-1][1] - 6, q[-1][0], q[-1][1] + 18, P(INK, w=30)); c.drawLine(q[-1][0], q[-1][1] - 4, q[-1][0], q[-1][1] + 16, P('#C9D2D6', w=13))
    # the pipe he holds, his sleeve and round hand
    c.drawRect(pipe, P('#000000', sh=lin(26, 0, 128, 0, '#20262C', '#7C8B95', '#39444D', '#171B20'))); clip(c, skia.Path().addRect(pipe)); [c.drawLine(r.uniform(26, 128), y, r.uniform(26, 128), y + r.uniform(20, 90), P(r.choice(['#8A4A26', '#11151A', '#B9CCD6']), r.uniform(50, 150), r.uniform(4, 12))) for y in range(-20, 1080, 13)]; c.restore(); c.drawRect(pipe, P(INK, w=16))
    for y in (250, 1010): b = skia.RRect.MakeRectXY(skia.Rect(4, y - 34, 150, y + 34), 10, 10); c.drawRRect(b, P('#000000', sh=lin(4, 0, 150, 0, '#2B333A', '#93A3AD', '#2B333A'))); c.drawRRect(b, P(INK, w=13)); [(c.drawCircle(x, y, 11, P('#B96A38')), c.drawCircle(x, y, 11, P(INK, w=6))) for x in (30, 122)]
    arm = smooth([(330, 830), (250, 800), (150, 770), (80, 712), (30, 650), (-20, 700), (-30, 800), (60, 890), (190, 960), (330, 990)], k=.8); c.drawPath(arm, P('#000000', sh=lin(0, 680, 300, 980, '#4F6028', '#5E7230', '#2B3617'))); shade_tex(c, arm, r, ['#1C2410', '#8CA449', '#262F14'], 170, (-20, 650, 330, 990)); clip(c, arm); c.drawPath(smooth([(330, 1000), (190, 950), (60, 880), (-20, 800), (60, 840), (190, 900), (330, 930)]), P('#1B240F', 200)); c.drawPath(smooth([(330, 836), (250, 806), (150, 776), (84, 718), (30, 656)], False), P('#A9D6E6', 190, 16)); [c.drawPath(smooth(q, False), P('#10160A', 220, 8)) for q in ([(110, 780), (124, 830), (112, 880)], [(186, 812), (206, 862), (200, 910)])]; c.restore(); c.drawPath(arm, P(INK, w=17))
    cuff = smooth([(-12, 640), (60, 588), (132, 640), (104, 716), (20, 742), (-24, 700)], k=.8); c.drawPath(cuff, P('#3A4720')); c.drawPath(cuff, P(INK, w=15)); [c.drawLine(8 + i * 26, 626 + abs(i - 2) * 9, 14 + i * 24, 706 - i * 4, P('#1A220E', 230, 7)) for i in range(4)]
    c.drawCircle(76, 556, 74, P('#000000', sh=rad(100, 530, 130, '#FFFFFF', '#E3E8EE', '#8793A6'))); c.drawCircle(76, 556, 74, P(INK, w=16)); c.drawPath(smooth([(36, 592), (74, 612), (116, 590)], False), P('#8793A6', 220, 8))
    wet(c, r, [(100, 640, 13), (200, 850, 14), (60, 780, 12)])
    foam(c, r, [(i * 46, 1072 + 12 * math.sin(i * 1.3)) for i in range(21)], 40, 3)


def words(c, r):
    c.save(); c.translate(1368, 0); c.rotate(-5.5); c.skew(-.09, 0)
    f = skia.Font(BLACK, 128); f.setScaleX(.86); s = 'TRAPPED IN THE'; w = f.measureText(s); f.setSize(128 * 940 / w); w = 940; x, y = -w / 2 + 10, 168
    c.drawString(s, x + 6, y + 14, f, P('#000000', 230, 44, 12)); c.drawString(s, x, y, f, P(INK, w=40)); c.drawString(s, x, y, f, P('#FFFFFF'))
    B = skia.Path(); L, R, T, Q = -505, 505, 204, 424; e = lambda: r.uniform(-34, 30); a = [(L + 20, T)]; a += [(L + (R - L) * i / 26, T + r.uniform(-9, 8)) for i in range(1, 26)]
    a += [(R + e(), T + (Q - T) * i / 11) for i in range(12)]; a += [(R - (R - L) * i / 26, Q + r.uniform(-8, 10)) for i in range(1, 26)]; a += [(L + e(), Q - (Q - T) * i / 11) for i in range(12)]; B = poly(a)
    c.drawPath(B, P('#000000', 210, 40, 14)); c.drawPath(B, P(INK, w=26)); c.drawPath(B, P('#000000', sh=lin(0, T, 0, Q, '#FFE02A', '#FFC400')))
    clip(c, B); [c.drawLine(x0 := r.uniform(L - 20, R), y0 := r.uniform(T, Q), x0 + r.uniform(60, 260), y0 + r.uniform(-3, 3), P(r.choice(['#FFF07A', '#E9A800']), r.uniform(50, 130), r.uniform(2, 6))) for _ in range(80)]; c.restore()
    for i in range(60): sd = r.choice((-1, 1)); q = r.uniform(.2, 1) ** 2; c.drawCircle((R if sd > 0 else -R) + sd * r.uniform(24, 74), r.uniform(T - 6, Q + 10), 2 + 6 * (1 - q), P('#FFD000'))
    f = skia.Font(BLACK, 236); f.setScaleX(1.0); s = 'FLOOD'; f.setSize(236 * 850 / f.measureText(s)) if f.measureText(s) > 850 else None; m = f.measureText(s); b = skia.Rect(); f.measureText(s, bounds=b); c.drawString(s, -m / 2, (T + Q) / 2 - b.centerY(), f, P('#0A0A0C', w=5)); c.drawString(s, -m / 2, (T + Q) / 2 - b.centerY(), f, P('#0A0A0C')); c.restore()


def draw():
    r = random.Random(12); s = skia.Surface(W, H); c = s.getCanvas(); sky(c, r); rain(c, r, 260, 3, 90, 70); building(c, r); rain(c, r, 160, 3.5, 100, 90); water(c, r); wave(c, r); car(c, r); rain(c, r, 200, 4, 130, 100)
    c.drawRect(skia.Rect(0, 0, W, H), P('#000000', sh=skia.GradientShader.MakeRadial((1300, 640), 1250, [col('#000000', 0), col('#02060A', 60), col('#02060A', 170)]))); hero(c, r); rain(c, r, 60, 6, 170, 130, '#EAF6FB'); words(c, r)
    a = s.makeImageSnapshot().toarray()[..., [2, 1, 0]].astype(float); n = np.random.default_rng(4).normal(0, 3.2, (H, W, 1)); return np.clip((a - 128) * 1.06 + 131 + n, 0, 255).astype(np.uint8)


if __name__ == '__main__':
    from PIL import Image
    im = Image.fromarray(draw()); im.save(sys.argv[1])
