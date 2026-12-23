"""LAST ONE ALIVE: the episode's locations and props (all drawn in a 1920x1080 world)."""
import math, random
import skia
from . import char as C
from .char import col, fill, stroke, shape, LINE
from .world import W, H, City, K, ease, lerp, lgrad, rgrad, blur, draw_car

FONT_B = skia.Typeface('DejaVu Sans', skia.FontStyle.Bold())
PALS = [dict(OLIVE='#5C6B7E', OLIVE_D='#465365', OLIVE_L='#6B7A8E'), dict(OLIVE='#7A3B2E', OLIVE_D='#5E2C22', OLIVE_L='#8A4636'),
        dict(OLIVE='#3F5F6A', OLIVE_D='#2F4A53', OLIVE_L='#4C717E'), dict(OLIVE='#8A7A55', OLIVE_D='#6C5F42', OLIVE_L='#9A8A62'),
        dict(OLIVE='#4A4A52', OLIVE_D='#36363D', OLIVE_L='#5A5A64'), dict(OLIVE='#6E4A6A', OLIVE_D='#563A52', OLIVE_L='#7E5A7A'),
        dict(OLIVE='#2E4A6E', OLIVE_D='#223856', OLIVE_L='#3A5A82')]
NEIGHBOR = dict(OLIVE='#5C6B7E', OLIVE_D='#465365', OLIVE_L='#6B7A8E', TROUSER='#3B3A44', TROUSER_D='#2C2B33', SHOE='#2E2E2E', SHOE_D='#1E1E1E')
FALLEN = dict(OLIVE='#7A3B2E', OLIVE_D='#5E2C22', OLIVE_L='#8A4636', TROUSER='#34404E', TROUSER_D='#27303B', SHOE='#3A2E22', SHOE_D='#2A2018')
WORKER = dict(OLIVE='#2F3F5A', OLIVE_D='#24324A', OLIVE_L='#3A4C6A', TROUSER='#2A3346', TROUSER_D='#1F2636', SHOE='#1E1E1E', SHOE_D='#111111')


def person(c, x, y, s, seed, t, walk=0.0, view=None, d=1, expr='worried', bag=False, prop=None, hands=None, sit=0, rot=0.0, blink=None, look=(0, 0)):
    r = random.Random(seed); pal = dict(r.choice(PALS)); pal.update(TROUSER=r.choice(['#2A2A2D', '#34404E', '#3B3A44', '#4A3E32']), SHOE=r.choice(['#2E2E2E', '#5B3F27', '#3A3A44']))
    pose = dict(view=view or ('side' if walk else 'q'), dir=d, pal=pal, pack=bag, expr=expr, look=look, feat=dict(glasses=r.random() < .2, stubble=r.random() < .2),
                blink=(1.0 if (t + seed) % 3.3 < .12 else 0.0) if blink is None else blink, prop=prop, hands=hands, sit=sit, rot=rot)
    if walk:
        lg, bob, sw = C.walk_frame(t * 7 * walk + seed); pose.update(legs=lg, bob=bob, swing=sw)
    C.draw(c, x, y, s, pose)


def hero_walk(t, speed=1.0, **kw):
    lg, bob, sw = C.walk_frame(t * 7 * speed); d = dict(view='side', dir=1, legs=lg, bob=bob, swing=sw, expr='worried'); d.update(kw); return d


def text(c, s, x, y, size, colr='#E8E2D0', a=255, center=True, tf=FONT_B):
    f = skia.Font(tf, size); w = f.measureText(s); c.drawString(s, x - (w / 2 if center else 0), y, f, fill(colr, a))


def sign_text(c, lines, rect, colr='#FFFFFF', pad=.12):
    """Write lines centred inside rect, shrinking the font until every line fits with a margin."""
    x0, y0, x1, y1 = rect.left(), rect.top(), rect.right(), rect.bottom(); w, h = x1 - x0, y1 - y0
    size = h / len(lines) * .62
    while size > 8:
        f = skia.Font(FONT_B, size)
        if max(f.measureText(l) for l in lines) <= w * (1 - 2 * pad): break
        size -= 1
    f = skia.Font(FONT_B, size); lh = h / len(lines)
    for i, l in enumerate(lines):
        tw = f.measureText(l); c.drawString(l, x0 + (w - tw) / 2, y0 + lh * i + lh / 2 + size * .36, f, fill(colr))


# ================================================================== day sky + city
def day_sky(c, mood='day', t=0.0):
    cols = dict(day=['#8E9AA6', '#B7BEC4', '#C9C6BC'], dusk=['#3B3550', '#9C5A4A', '#E09060'], gray=['#6E737A', '#8D9196', '#A3A39E'],
                dawn=['#2B3550', '#7A6A80', '#D9A07A'])[mood]
    c.drawRect(skia.Rect(-W, -H, 2 * W, 2 * H), lgrad(0, -100, 0, 900, cols))
    r = random.Random(3)
    for i in range(7):   # slow clouds
        x = (r.uniform(-300, W + 300) + t * r.uniform(4, 12)) % (W + 600) - 300; y = r.uniform(60, 380); w_ = r.uniform(200, 420)
        c.drawOval(skia.Rect(x, y, x + w_, y + w_ * .22), blur(fill('#FFFFFF' if mood != 'dusk' else '#F0B090', 50 if mood != 'gray' else 35), 18))
    if mood == 'dusk': c.drawCircle(1500, 640, 90, blur(fill('#FFC080', 230), 6)); c.drawCircle(1500, 640, 300, rgrad(1500, 640, 300, [('#FF9A50', 120), ('#FF9A50', 0)]))


def day_city(c, t, city, mood='day', street_y=900, cars=True, smoke=0.0):
    day_sky(c, mood, t)
    for layer, tint in ((0, '#7F8894'), (1, '#6A727E'), (2, '#575E69')):
        if mood == 'dusk': tint = {0: '#5A4E5E', 1: '#4A4050', 2: '#3A3242'}[layer]
        if mood == 'gray': tint = {0: '#767B82', 1: '#62676E', 2: '#50555C'}[layer]
        for b in city.layers[layer]:
            x, w, h, base = b['x'], b['w'], b['h'], b['base']; top = base - h
            c.drawRect(skia.Rect(x, top, x + w, base + 400), fill(tint)); c.drawRect(skia.Rect(x + w * .72, top, x + w, base + 400), fill('#000000', 30))
            cw = w / b['cols']; rh = h / b['rows']
            for (i, j, ph, hold, wc) in b['wins']:
                wx = x + i * cw + cw * .25; wy = top + 14 + j * rh
                c.drawRect(skia.Rect(wx, wy, wx + cw * .5, wy + rh * .52), fill('#2E3440' if ph > .3 else '#9FB0C0', 150))
    if smoke > 0:
        for k, sx in enumerate((300, 1250, 1700)):
            smoke_column(c, sx, 600 + k * 30, t + k * 3, smoke * (1 - .3 * k))
    # road behind (cars), curb, then the pavement in front where people walk
    ROAD0, CURB, WALK = street_y - 80, street_y + 30, street_y + 46
    dusk = mood == 'dusk'
    for i in range(-2, 9):
        lx = i * 300 + 60; c.drawLine(lx, ROAD0, lx, ROAD0 - 330, stroke(9, '#33363C')); c.drawLine(lx, ROAD0 - 330, lx + 60, ROAD0 - 340, stroke(7, '#33363C'))
        c.drawRect(skia.Rect(lx + 50, ROAD0 - 344, lx + 96, ROAD0 - 330), fill('#44484E'))
    c.drawRect(skia.Rect(-W, ROAD0 - 14, 2 * W, ROAD0), fill('#6E6E6C' if not dusk else '#4E4448'))
    c.drawRect(skia.Rect(-W, ROAD0, 2 * W, CURB), fill('#3E4044' if not dusk else '#302A2E'))
    for i in range(-10, 30): c.drawRect(skia.Rect(i * 160 + 20, (ROAD0 + CURB) / 2 - 3, i * 160 + 100, (ROAD0 + CURB) / 2 + 3), fill('#C8C8B0', 120))
    c.drawRect(skia.Rect(-W, CURB, 2 * W, WALK), fill('#8A8A86' if not dusk else '#5E5458'))
    c.drawRect(skia.Rect(-W, WALK, 2 * W, 2 * H), fill('#6E6C68' if not dusk else '#4A4044'))
    for i in range(-10, 40): c.drawLine(i * 120, WALK, i * 120 - 40, 1100, stroke(2, '#5E5C58' if not dusk else '#3E363A'))


ROAD_Y, WALK_Y = 905, 1000   # where cars sit (behind) and where people's feet go (in front), for street_y=900


def smoke_column(c, x, y, t, k=1.0, colr='#3A3634'):
    for j in range(10):
        q = ((t * .08) + j / 10.0) % 1.0
        c.drawCircle(x + math.sin(q * 6 + j) * 30 + q * 160, y - q * 700, (40 + 140 * q), blur(fill(colr, int(110 * k * (1 - q))), 18))


def parked_car(c, x, y, d, body, s=1.0, door_open=False, broken=False):
    c.save(); c.translate(x, y); c.scale(s * d, s)
    c.drawOval(skia.Rect(-150, -10, 150, 14), fill('#000000', 70))
    p = skia.Path(); p.moveTo(-140, -20); p.lineTo(-140, -62); p.quadTo(-130, -76, -100, -78); p.lineTo(-62, -80); p.lineTo(-30, -122); p.lineTo(60, -122)
    p.lineTo(98, -82); p.lineTo(130, -78); p.quadTo(146, -70, 146, -48); p.lineTo(146, -20); p.close(); shape(c, p, body, 5)
    g = skia.Path(); g.moveTo(-50, -82); g.lineTo(-24, -114); g.lineTo(12, -114); g.lineTo(12, -82); g.close(); g.moveTo(22, -82); g.lineTo(22, -114); g.lineTo(54, -114); g.lineTo(84, -82); g.close()
    c.drawPath(g, fill('#3A4252')); c.drawPath(g, stroke(4))
    if broken:
        for k in range(5): c.drawLine(30, -100, 30 + 30 * math.cos(k * 1.3), -100 + 20 * math.sin(k * 1.3), stroke(2.5, '#C8D0DA'))
    for wx in (-90, 92): c.drawCircle(wx, -20, 26, fill('#141414')); c.drawCircle(wx, -20, 12, fill('#5A5A5E'))
    if door_open:
        dp = skia.Path(); dp.moveTo(12, -82); dp.lineTo(-40, -150); dp.lineTo(-60, -40); dp.lineTo(12, -24); dp.close(); shape(c, dp, body, 5)
    c.restore()


# ================================================================== interiors
def wall(c, colr='#2A3142', line='#2F3749', floor='#3A3028', fy=900):
    c.drawRect(skia.Rect(-W, -H, 2 * W, 2 * H), fill(colr))
    for i in range(-10, 40): c.drawLine(i * 90, -H, i * 90, fy, stroke(2, line))
    c.drawRect(skia.Rect(-W, fy, 2 * W, 2 * H), fill(floor))
    for i in range(-20, 40): c.drawLine(i * 140, fy, i * 140 - 120, 1300, stroke(2, '#00000030'[:7]))
    c.drawRect(skia.Rect(-W, fy - 10, 2 * W, fy + 4), fill('#15181F'))


def window_view(c, t, rect, city, mood='day', frame='#1A1D24'):
    x0, y0, x1, y1 = rect
    c.save(); c.clipRect(skia.Rect(x0, y0, x1, y1)); s = (x1 - x0) / W * 1.08; c.save(); c.translate(x0 - 40, y1 - 900 * s + 40); c.scale(s, s)
    if mood == 'night':
        city.sky(c, t, 1); city.buildings(c, t, 0, lit=0); city.buildings(c, t, 1, lit=0); city.buildings(c, t, 2, lit=0)
    else: day_city(c, t, city, mood, cars=False)
    c.restore(); c.restore()
    c.drawRect(skia.Rect(x0 - 14, y0 - 14, x1 + 14, y1 + 14), stroke(22, frame)); c.drawLine((x0 + x1) / 2, y0, (x0 + x1) / 2, y1, stroke(12, frame))


def kitchen(c, t, city, flow=0.0, drip=0.0, mood='day'):
    wall(c, '#39424A', '#3E4850', '#4A3E34')
    for i in range(0, 22):   # tiles
        for j in range(0, 5): c.drawRect(skia.Rect(i * 90, 470 + j * 45, i * 90 + 88, 470 + j * 45 + 43), fill('#CFD3CF' if mood == 'day' else '#7E8690', 60))
    window_view(c, t, (1180, 120, 1700, 440), city, mood)
    for i in range(4): r = skia.RRect.MakeRectXY(skia.Rect(80 + i * 260, 90, 320 + i * 260, 400), 10, 10); c.drawRRect(r, fill('#5A4A3C')); c.drawRRect(r, stroke(6)); c.drawLine(300 + i * 260 - 30, 240, 300 + i * 260 - 30, 280, stroke(8))
    c.drawRect(skia.Rect(-100, 690, 2100, 720), fill('#6E6A64')); c.drawRect(skia.Rect(-100, 690, 2100, 720), stroke(6))
    c.drawRect(skia.Rect(-100, 720, 2100, 1100), fill('#5A4A3C')); [c.drawLine(i * 300 + 60, 720, i * 300 + 60, 1100, stroke(6)) for i in range(8)]
    # sink + tap
    c.drawRect(skia.Rect(760, 690, 1160, 712), fill('#9AA2A8')); c.drawRect(skia.Rect(760, 690, 1160, 712), stroke(6))
    tp = skia.Path(); tp.moveTo(940, 690); tp.lineTo(940, 560); tp.quadTo(940, 520, 980, 520); tp.lineTo(1040, 520); tp.lineTo(1040, 560)
    c.drawPath(tp, stroke(34, LINE)); c.drawPath(tp, stroke(22, '#B8C0C6'))
    c.drawRect(skia.Rect(900, 640, 980, 660), fill('#B8C0C6')); c.drawRect(skia.Rect(900, 640, 980, 660), stroke(5))
    if flow > 0:
        w_ = 8 + 10 * flow; c.drawRect(skia.Rect(1040 - w_ / 2, 562, 1040 + w_ / 2, 700), fill('#BFE3F5', int(200 * min(1, flow * 2))))
        for k in range(4): c.drawLine(1040 - w_ / 2 + 3, 570 + ((t * 600 + k * 40) % 130), 1040 - w_ / 2 + 3, 586 + ((t * 600 + k * 40) % 130), stroke(2, '#FFFFFF', 160))
    if drip > 0:
        for k in range(2):
            q = (t * drip * 1.2 + k * .5) % 1.0; c.drawCircle(1040, 566 + q * q * 140, 6 * (1 - q * .3), fill('#BFE3F5', 220))
    return (1040, 560)


def bathroom(c, t, level=0.0, flow=0.0):
    wall(c, '#45525A', '#4C5A62', '#5A5F62')
    for i in range(0, 22):
        for j in range(0, 12): c.drawRect(skia.Rect(i * 100, 200 + j * 60, i * 100 + 98, 200 + j * 60 + 58), fill('#D8E0E2', 45))
    tub = skia.RRect.MakeRectXY(skia.Rect(420, 640, 1500, 960), 60, 60); c.drawRRect(tub, fill('#E8ECEC')); c.drawRRect(tub, stroke(8))
    wl = lerp(930, 700, level); c.save(); c.clipRRect(skia.RRect.MakeRectXY(skia.Rect(440, 660, 1480, 940), 50, 50))
    c.drawRect(skia.Rect(430, wl + 4 * math.sin(t * 3), 1490, 960), fill('#8EC6E0', 210))
    for k in range(6): c.drawLine(500 + k * 160 + 20 * math.sin(t + k), wl + 10, 560 + k * 160 + 20 * math.sin(t + k), wl + 10, stroke(4, '#FFFFFF', 120))
    c.restore()
    c.drawLine(1400, 640, 1400, 560, stroke(30, LINE)); c.drawLine(1400, 640, 1400, 560, stroke(20, '#B8C0C6')); c.drawLine(1400, 560, 1340, 560, stroke(30, LINE)); c.drawLine(1400, 560, 1340, 560, stroke(20, '#B8C0C6'))
    if flow: c.drawRect(skia.Rect(1332, 570, 1348, wl), fill('#BFE3F5', 200))


def living(c, t, city, mood='day', lamp=False, curtain_k=0.0):
    wall(c, '#323B4C' if mood != 'night' else '#1B2233', '#38425A' if mood != 'night' else '#1F273A', '#3A3028' if mood != 'night' else '#2A2420')
    window_view(c, t, (520, 120, 1400, 760), city, mood)
    # curtains closing with curtain_k 0..1
    kl, kr = curtain_k if isinstance(curtain_k, tuple) else (curtain_k, curtain_k)
    for side in (-1, 1):
        cx = 480 if side < 0 else 1440; reach = 150 + (kl if side < 0 else kr) * 300; sw = math.sin(t * .9 + side) * 8
        cp = skia.Path(); cp.moveTo(cx, 60); cp.lineTo(cx - side * reach, 60)
        cp.cubicTo(cx - side * (reach + sw), 400, cx - side * (reach - 30 - sw), 700, cx - side * (reach - 10), 840); cp.lineTo(cx, 840); cp.close()
        c.drawPath(cp, fill('#4A3A4E' if mood != 'night' else '#3A2E3E')); c.drawPath(cp, stroke(5, '#120F16'))
        for k in range(4): c.drawLine(cx - side * (40 + k * reach / 5), 70, cx - side * (36 + k * reach / 5 + sw * .5), 830, stroke(4, '#2A2130'))
    c.drawLine(260, 58, 1660, 58, stroke(10, '#0E1119'))
    sofa = skia.RRect.MakeRectXY(skia.Rect(1480, 700, 1900, 920), 30, 30); c.drawRRect(sofa, fill('#4B5060')); c.drawRRect(sofa, stroke(6, '#0E1016'))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(1500, 760, 1880, 840), 20, 20), fill('#555A6A'))


def table(c, x0=560, x1=1360, y=760):
    top = skia.RRect.MakeRectXY(skia.Rect(x0, y, x1, y + 34), 8, 8); c.drawRRect(top, fill('#6A4E36')); c.drawRRect(top, stroke(6))
    for lx in (x0 + 40, x1 - 60): c.drawRect(skia.Rect(lx, y + 34, lx + 22, 1000), fill('#5A4230')); c.drawRect(skia.Rect(lx, y + 34, lx + 22, 1000), stroke(5))


def item(c, kind, x, y, s=1.0, a=255, extra=0.0):
    """Supplies on a surface; (x, y) = bottom centre."""
    c.save(); c.translate(x, y); c.scale(s, s)
    if kind == 'can':
        c.drawRect(skia.Rect(-34, -90, 34, 0), fill('#B8B8BC', a)); c.drawRect(skia.Rect(-34, -70, 34, -24), fill('#B33A2E', a)); c.drawRect(skia.Rect(-34, -90, 34, 0), stroke(6))
        c.drawOval(skia.Rect(-34, -98, 34, -82), fill('#D0D0D4', a)); c.drawOval(skia.Rect(-34, -98, 34, -82), stroke(5))
    elif kind == 'bottle':
        r = skia.RRect.MakeRectXY(skia.Rect(-30, -170, 30, 0), 18, 18); c.drawRRect(r, fill('#BFE3F5', int(a * .9))); c.drawRRect(r, stroke(6))
        lvl = -170 + 170 * (1 - extra) if extra else -150
        c.save(); c.clipRRect(r); c.drawRect(skia.Rect(-30, lvl, 30, 0), fill('#7CC0E4', int(a * .8))); c.restore()
        c.drawRect(skia.Rect(-30, -110, 30, -76), fill('#2F7FC1', a)); c.drawRect(skia.Rect(-14, -196, 14, -170), fill('#2F7FC1', a)); c.drawRect(skia.Rect(-14, -196, 14, -170), stroke(5))
    elif kind == 'jug':
        r = skia.RRect.MakeRectXY(skia.Rect(-60, -200, 60, 0), 24, 24); c.drawRRect(r, fill('#DDEEF6', a)); c.drawRRect(r, stroke(6))
        c.save(); c.clipRRect(r); c.drawRect(skia.Rect(-60, -200 + 200 * (1 - extra), 60, 0), fill('#7CC0E4', int(a * .8))); c.restore()
        c.drawRect(skia.Rect(-18, -232, 18, -200), fill('#2F7FC1', a)); c.drawRect(skia.Rect(-18, -232, 18, -200), stroke(6))
    elif kind == 'flashlight':
        r = skia.RRect.MakeRectXY(skia.Rect(-90, -40, 70, 0), 10, 10); c.drawRRect(r, fill('#2B2B30', a)); c.drawRRect(r, stroke(6))
        hp = skia.Path(); hp.moveTo(70, -40); hp.lineTo(110, -52); hp.lineTo(110, 12); hp.lineTo(70, 0); hp.close(); shape(c, hp, '#3A3A40', 6)
        c.drawRect(skia.Rect(-10, -48, 20, -40), fill('#C9A23A', a))
    elif kind == 'battery':
        for k in range(3): r = skia.Rect(-60 + k * 42, -80, -30 + k * 42, 0); c.drawRect(r, fill('#202024', a)); c.drawRect(skia.Rect(r.left(), -80, r.right(), -56), fill('#D9A43A', a)); c.drawRect(r, stroke(5))
    elif kind == 'bag':
        p = skia.Path(); p.moveTo(-80, 0); p.lineTo(-90, -150); p.lineTo(90, -150); p.lineTo(80, 0); p.close(); shape(c, p, '#D8CDB4', 6)
        c.drawLine(-40, -150, -30, -200, stroke(6)); c.drawLine(40, -150, 30, -200, stroke(6)); c.drawLine(-30, -200, 30, -200, stroke(6))
        c.drawRect(skia.Rect(-50, -200, -10, -150), fill('#2F7FC1', a)); c.drawRect(skia.Rect(10, -190, 50, -150), fill('#B33A2E', a))
    elif kind == 'firstaid':
        r = skia.RRect.MakeRectXY(skia.Rect(-70, -100, 70, 0), 12, 12); c.drawRRect(r, fill('#E8E8E4', a)); c.drawRRect(r, stroke(6))
        c.drawRect(skia.Rect(-12, -82, 12, -18), fill('#D23A2E', a)); c.drawRect(skia.Rect(-32, -62, 32, -38), fill('#D23A2E', a))
    elif kind == 'docs':
        for k in range(3): r = skia.Rect(-70 + k * 6, -14 - k * 6, 70 + k * 6, 0 - k * 6); c.drawRect(r, fill('#EDE6D2', a)); c.drawRect(r, stroke(4))
        c.drawRect(skia.Rect(-50, -24, 10, -20), fill('#555', a)) if False else None
    elif kind == 'powerbank':
        r = skia.RRect.MakeRectXY(skia.Rect(-60, -30, 60, 0), 8, 8); c.drawRRect(r, fill('#2A2D34', a)); c.drawRRect(r, stroke(5))
        for k in range(4): c.drawCircle(-30 + k * 14, -15, 4, fill('#3BD1E0' if k < max(1, int(4 * (1 - extra))) else '#20242A'))
    elif kind == 'phone':
        r = skia.RRect.MakeRectXY(skia.Rect(-28, -110, 28, 0), 8, 8); c.drawRRect(r, fill('#202024', a)); c.drawRRect(r, stroke(5))
    elif kind == 'cup':
        p = skia.Path(); p.moveTo(-34, -90); p.lineTo(34, -90); p.lineTo(26, 0); p.lineTo(-26, 0); p.close(); c.drawPath(p, fill('#E4EEF2', 200)); c.drawPath(p, stroke(5))
        c.save(); c.clipPath(p); c.drawRect(skia.Rect(-40, -90 * extra, 40, 0), fill('#7CC0E4', 220)); c.restore()
    elif kind == 'radio':
        r = skia.RRect.MakeRectXY(skia.Rect(-140, -160, 140, 0), 14, 14); c.drawRRect(r, fill('#5A4430', a)); c.drawRRect(r, stroke(6))
        c.drawCircle(-60, -80, 50, fill('#2A2A2A')); c.drawCircle(-60, -80, 50, stroke(5))
        for k in range(6): c.drawLine(-95, -110 + k * 12, -25, -110 + k * 12, stroke(3, '#4A4A4A'))
        c.drawRect(skia.Rect(20, -130, 120, -96), fill('#C9B37A')); c.drawRect(skia.Rect(20, -130, 120, -96), stroke(4))
        c.drawLine(40 + 60 * extra, -130, 40 + 60 * extra, -96, stroke(4, '#B33A2E'))
        c.drawCircle(70, -50, 22, fill('#2A2A2A')); c.drawCircle(70, -50, 22, stroke(4)); c.drawLine(70, -50, 70 + 18 * math.cos(extra * 5), -50 + 18 * math.sin(extra * 5), stroke(5, '#C9B37A'))
        c.drawLine(100, -160, 170, -300, stroke(6))
    c.restore()


def bedroom(c, t, city, mood='night', flash=0.0):
    wall(c, '#1E2536' if mood == 'night' else '#3A4252', '#222A3C' if mood == 'night' else '#404A5C', '#2E2620')
    window_view(c, t, (1200, 140, 1760, 620), city, 'night' if mood == 'night' else mood)
    if flash > 0:   # sirens outside: red/blue light sweeping the room
        k = math.sin(t * 7); colr = '#FF3030' if k > 0 else '#3060FF'
        c.drawRect(skia.Rect(-W, -H, 2 * W, 2 * H), fill(colr, int(28 * flash * abs(k))))
    bed = skia.RRect.MakeRectXY(skia.Rect(200, 700, 1100, 900), 20, 20); c.drawRRect(bed, fill('#4A5670')); c.drawRRect(bed, stroke(6))
    c.drawRect(skia.Rect(180, 520, 220, 920), fill('#3A2E24')); c.drawRect(skia.Rect(180, 520, 220, 920), stroke(6))
    c.drawRect(skia.Rect(1080, 640, 1120, 920), fill('#3A2E24')); c.drawRect(skia.Rect(1080, 640, 1120, 920), stroke(6))
    pil = skia.RRect.MakeRectXY(skia.Rect(240, 640, 460, 720), 30, 30); c.drawRRect(pil, fill('#D8D4CA')); c.drawRRect(pil, stroke(6))


def blanket(c, k=1.0):
    p = skia.Path(); p.moveTo(440, 668); p.quadTo(520, 640, 700, 640); p.quadTo(900, 640, 1100, 672); p.lineTo(1100, 860); p.lineTo(440, 860); p.close(); shape(c, p, '#6B4A3A', 6)
    for i in range(4): c.drawLine(540 + i * 140, 660, 520 + i * 140, 850, stroke(4, '#5A3C2E'))


def door_set(c, t, knock=0.0, open_k=0.0, mood='day', outside=None):
    wall(c, '#3A3A40' if mood == 'day' else '#24262E', '#404048' if mood == 'day' else '#2A2C34', '#3A3028')
    dx = 2 * math.sin(t * 60) * knock
    c.drawRect(skia.Rect(780, 150, 1160, 905), fill('#15161A'))   # frame / opening
    if outside: c.save(); c.clipRect(skia.Rect(790, 160, 1150, 900)); outside(c, t); c.restore()
    w_ = 360 * (1 - .82 * open_k)
    d = skia.Rect(790 + dx, 160, 790 + w_ + dx, 900); c.drawRect(d, fill('#7A5A40')); c.drawRect(d, stroke(8))
    if open_k < .5:
        for (a, b) in ((830, 220), (830, 560)): c.drawRect(skia.Rect(a + dx, b, a + 280 * (1 - open_k) + dx, b + 280), stroke(5, '#5A4230'))
        c.drawCircle(1090 * (1 - open_k) + 790 * open_k + dx, 540, 16, fill('#C9A23A')); c.drawCircle(1090 * (1 - open_k) + 790 * open_k + dx, 540, 16, stroke(5))
        c.drawCircle(970 + dx, 420, 10, fill('#101010')); c.drawCircle(970 + dx, 420, 10, stroke(4, '#C9A23A'))
        c.drawRect(skia.Rect(1070 + dx, 480, 1100 + dx, 500), fill('#8A8A90'))


def hallway_out(c, t, mood='day'):
    c.drawRect(skia.Rect(-W, -H, 2 * W, 2 * H), fill('#4A4A40' if mood == 'day' else '#2A2A26'))
    c.drawRect(skia.Rect(-W, 860, 2 * W, 2 * H), fill('#5A5048'))
    for i in range(-4, 8): c.drawRect(skia.Rect(i * 400 + 100, 200, i * 400 + 300, 860), fill('#6A5A44')); c.drawRect(skia.Rect(i * 400 + 100, 200, i * 400 + 300, 860), stroke(6))
    c.drawRect(skia.Rect(-W, 40, 2 * W, 80), fill('#2A2A26'))
    k = .4 + .6 * (math.sin(t * 13) > -.6)
    c.drawRect(skia.Rect(700, 80, 1200, 100), fill('#3BD16F', int(120 * k)))   # dim emergency exit strip


def peephole(c, t, scene):
    c.drawRect(skia.Rect(0, 0, W, H), fill('#000000'))
    c.save(); p = skia.Path(); p.addCircle(W / 2, H / 2, 470); c.clipPath(p, doAntiAlias=True)
    c.translate(W / 2, H / 2); c.scale(1.25, 1.25); c.translate(-W / 2, -H / 2); scene(c, t)
    c.restore()
    c.drawCircle(W / 2, H / 2, 470, rgrad(W / 2, H / 2, 470, [('#000000', 0), ('#000000', 0), ('#000000', 230)], [0, .62, 1]))
    c.drawCircle(W / 2, H / 2, 470, stroke(10, '#000000'))


# ================================================================== supermarket
SHELF_ITEMS = ['#B33A2E', '#2F7FC1', '#D9A43A', '#4E8A3A', '#E8E4D8', '#7A3B6E', '#C46A2A']


def supermarket(c, t, stock=0.3, crowd=12, seed=4, light=.75, chaos=0.0):
    c.drawRect(skia.Rect(-W, -H, 2 * W, 2 * H), fill('#5A5E5A'))
    c.drawRect(skia.Rect(-W, 860, 2 * W, 2 * H), fill('#8A8C86'))
    for i in range(-10, 30): c.drawLine(i * 160, 860, i * 160 - 300, 1300, stroke(2, '#7A7C76'))
    for i in range(6):   # ceiling lights, mostly dead, some flicker on backup power
        lx = 140 + i * 330; on = (i % 2 == 0) and math.sin(t * (9 + i) + i) > -.7
        c.drawRect(skia.Rect(lx, 50, lx + 220, 70), fill('#F4F4E8' if on else '#6A6A64'))
        if on: c.drawRect(skia.Rect(lx - 60, 60, lx + 280, 360), blur(fill('#F4F4E8', int(40 * light)), 40))
    text(c, 'WATER', 420, 170, 40, '#E8E2D0', 200); text(c, 'CANNED FOOD', 1100, 170, 40, '#E8E2D0', 200); text(c, 'BATTERIES', 1650, 170, 40, '#E8E2D0', 200)
    r = random.Random(seed)
    for sx0 in (80, 760, 1440):
        c.drawRect(skia.Rect(sx0, 200, sx0 + 600, 860), fill('#3A3E44')); c.drawRect(skia.Rect(sx0, 200, sx0 + 600, 860), stroke(6))
        for j in range(5):
            y = 320 + j * 130; c.drawRect(skia.Rect(sx0 + 10, y, sx0 + 590, y + 14), fill('#C8CCD0')); c.drawRect(skia.Rect(sx0 + 10, y, sx0 + 590, y + 14), stroke(4))
            for k in range(14):
                if r.random() < stock:
                    hx = sx0 + 24 + k * 41; hh = r.uniform(50, 90); c.drawRect(skia.Rect(hx, y - hh, hx + 34, y), fill(r.choice(SHELF_ITEMS))); c.drawRect(skia.Rect(hx, y - hh, hx + 34, y), stroke(3))
    for i in range(crowd):
        rx = r.uniform(-100, W + 100); ry = r.uniform(900, 1040); sp = r.uniform(.3, 1.0) * (1 if r.random() < .5 else -1)
        x = (rx + t * 90 * sp * (1 + chaos)) % (W + 300) - 150
        person(c, x, ry, .34 + (ry - 900) / 1400, seed * 50 + i, t, walk=abs(sp) * (1 + chaos), d=1 if sp > 0 else -1, bag=r.random() < .3,
               expr=r.choice(['worried', 'scared', 'focused']))
    c.drawRect(skia.Rect(-W, -H, 2 * W, 2 * H), fill('#20242A', int(90 * (1 - light))))


# ================================================================== big props: power station, helicopter, emergency vehicles
def power_station(c, t, damage=1.0):
    day_sky(c, 'gray', t)
    c.drawRect(skia.Rect(-W, 760, 2 * W, 2 * H), fill('#4A4C44'))
    for i in range(6):   # pylons
        x = 120 + i * 330; c.drawLine(x - 50, 760, x, 260, stroke(8, '#2A2C30')); c.drawLine(x + 50, 760, x, 260, stroke(8, '#2A2C30'))
        for yy in (360, 460, 560): c.drawLine(x - 70 + (yy - 260) * .05, yy, x + 70 - (yy - 260) * .05, yy, stroke(6, '#2A2C30'))
        if i < 5: c.drawLine(x, 300, x + 330, 300 + (20 if i != 2 else 140 * damage), stroke(3, '#1A1C20'))
    for i in range(5):   # transformers
        x = 300 + i * 280; r = skia.Rect(x, 620, x + 180, 780); c.drawRect(r, fill('#5A5E62')); c.drawRect(r, stroke(6))
        for k in range(5): c.drawLine(x + 20 + k * 34, 620, x + 20 + k * 34, 780, stroke(5, '#4A4E52'))
        if i in (1, 3) and damage:
            smoke_column(c, x + 90, 620, t + i, 1.2, '#2A2624')
            if math.sin(t * 23 + i * 5) > .85:
                for k in range(8): a = k * .8 + t * 3; c.drawLine(x + 90, 610, x + 90 + 70 * math.cos(a), 610 + 70 * math.sin(a), stroke(4, '#BFE8FF'))
                c.drawCircle(x + 90, 610, 90, blur(fill('#9FD8FF', 160), 30))
            c.drawCircle(x + 90, 640, 60 + 10 * math.sin(t * 11), blur(fill('#FF7A2A', 170), 20))
    c.drawRect(skia.Rect(0, 820, W, 840), fill('#2A2C30'))
    for i in range(30): c.drawLine(i * 70, 820, i * 70 + 10, 760, stroke(4, '#2A2C30'))   # fence


def helicopter(c, x, y, s, t, d=1, light=True):
    c.save(); c.translate(x, y); c.scale(s * d, s)
    if light:
        p = skia.Path(); p.moveTo(40, 40); p.lineTo(-120, 900); p.lineTo(220, 900); p.close(); c.drawPath(p, lgrad(0, 40, 0, 900, [('#F4F4DC', 70), ('#F4F4DC', 0)]))
    body = skia.Path(); body.moveTo(-160, -10); body.quadTo(-150, -70, -40, -70); body.lineTo(60, -70); body.quadTo(130, -60, 140, 0); body.quadTo(120, 40, 40, 40); body.lineTo(-120, 40); body.close()
    shape(c, body, '#2E343C', 6); c.drawPath(body, stroke(6))
    c.drawLine(-160, -20, -420, -40, stroke(22, '#2E343C')); c.drawLine(-160, -20, -420, -40, stroke(6, LINE))
    c.drawRect(skia.Rect(-440, -90, -400, -30), fill('#2E343C')); c.drawRect(skia.Rect(-440, -90, -400, -30), stroke(5))
    g = skia.Path(); g.moveTo(40, -60); g.quadTo(120, -54, 128, -6); g.lineTo(40, -6); g.close(); c.drawPath(g, fill('#6A8AA8')); c.drawPath(g, stroke(5))
    c.drawLine(-100, 70, 100, 70, stroke(8)); c.drawLine(-60, 40, -70, 70, stroke(6)); c.drawLine(60, 40, 70, 70, stroke(6))
    c.drawLine(0, -70, 0, -96, stroke(10))
    for k in range(2):   # rotor blur
        a = t * 40 + k * math.pi / 2; L = 320; c.drawLine(-L * math.cos(a), -98, L * math.cos(a), -98, stroke(7, '#1A1C20', 150))
    c.drawOval(skia.Rect(-330, -108, 330, -88), fill('#1A1C20', 40))
    c.drawCircle(-430, -60, 6, fill('#FF3030' if int(t * 2) % 2 else '#401010'))
    c.restore()


def emergency_vehicle(c, x, y, d, t, kind='ambulance', s=1.0):
    c.save(); c.translate(x, y); c.scale(s * d, s)
    c.drawOval(skia.Rect(-220, -12, 220, 14), fill('#000000', 80))
    bc = '#E8E6DE' if kind == 'ambulance' else '#B22A22'
    b = skia.RRect.MakeRectXY(skia.Rect(-220, -230, 120, -24), 14, 14); c.drawRRect(b, fill(bc)); c.drawRRect(b, stroke(6))
    cab = skia.Path(); cab.moveTo(120, -24); cab.lineTo(120, -190); cab.lineTo(180, -190); cab.lineTo(220, -110); cab.lineTo(220, -24); cab.close(); shape(c, cab, bc, 6)
    w = skia.Path(); w.moveTo(132, -176); w.lineTo(176, -176); w.lineTo(206, -114); w.lineTo(132, -114); w.close(); c.drawPath(w, fill('#3A4458')); c.drawPath(w, stroke(5))
    if kind == 'ambulance':
        c.drawRect(skia.Rect(-220, -110, 120, -90), fill('#D23A2E')); c.drawRect(skia.Rect(-70, -190, -30, -130), fill('#D23A2E')); c.drawRect(skia.Rect(-80, -180, -20, -140), fill('#D23A2E'))
    else:
        for k in range(4): c.drawLine(-200 + k * 80, -200, -200 + k * 80, -60, stroke(5, '#8A1A14'))
    for wx in (-150, 150): c.drawCircle(wx, -24, 34, fill('#141414')); c.drawCircle(wx, -24, 15, fill('#6A6A6E'))
    on = int(t * 6) % 2
    c.drawRect(skia.Rect(80, -250, 140, -230), fill('#FF3030' if on else '#3060FF')); c.drawRect(skia.Rect(-200, -250, -140, -230), fill('#3060FF' if on else '#FF3030'))
    c.drawCircle(110, -240, 120, blur(fill('#FF3030' if on else '#3060FF', 120), 30))
    bm = skia.Path(); bm.moveTo(220, -80); bm.lineTo(700, -140); bm.lineTo(700, 40); bm.lineTo(220, -60); bm.close(); c.drawPath(bm, lgrad(220, 0, 700, 0, [('#FFF2C8', 80), ('#FFF2C8', 0)]))
    c.restore()


def loudspeaker_van(c, x, y, d, t, s=1.0):
    c.save(); c.translate(x, y); c.scale(s * d, s)
    b = skia.RRect.MakeRectXY(skia.Rect(-200, -200, 120, -24), 14, 14); c.drawRRect(b, fill('#D8D2BE')); c.drawRRect(b, stroke(6))
    cab = skia.Path(); cab.moveTo(120, -24); cab.lineTo(120, -170); cab.lineTo(170, -170); cab.lineTo(210, -100); cab.lineTo(210, -24); cab.close(); shape(c, cab, '#D8D2BE', 6)
    c.drawRect(skia.Rect(-200, -110, 120, -92), fill('#F27A1A'))
    for wx in (-130, 140): c.drawCircle(wx, -24, 32, fill('#141414')); c.drawCircle(wx, -24, 14, fill('#6A6A6E'))
    for k, sx in enumerate((-120, 20)):   # roof horns
        hp = skia.Path(); hp.moveTo(sx, -200); hp.lineTo(sx + 20, -250); hp.lineTo(sx + 100, -290); hp.lineTo(sx + 100, -220); hp.close(); shape(c, hp, '#C8C8C0', 5)
        for j in range(3):
            q = (t * 1.2 + j / 3) % 1.0; c.drawArc(skia.Rect(sx + 100 - 40 - q * 200, -255 - 40 - q * 200, sx + 100 + 40 + q * 200, -255 + 40 + q * 200), -40, 80, False, stroke(5, '#F4F0E0', int(180 * (1 - q))))
    c.restore()


# ================================================================== shelter
def shelter_ext(c, t, mood='dusk', workers=True, crowd=True):
    day_sky(c, mood, t)
    c.drawRect(skia.Rect(-W, 760, 2 * W, 2 * H), fill('#4A4440'))
    b = skia.Rect(420, 330, 1500, 820); c.drawRect(b, fill('#8A8478')); c.drawRect(b, stroke(8))
    rf = skia.Path(); rf.moveTo(400, 340); rf.quadTo(960, 200, 1520, 340); rf.close(); shape(c, rf, '#6A645A', 8)
    for i in range(8):
        if 730 < 470 + i * 130 < 1180: continue   # the sign sits in the middle bay
        c.drawRect(skia.Rect(470 + i * 130, 420, 540 + i * 130, 500), fill('#FFD48A', 230)); c.drawRect(skia.Rect(470 + i * 130, 420, 540 + i * 130, 500), stroke(5))
    dr = skia.Rect(850, 500, 1070, 820); c.drawRect(dr, fill('#FFDFA0')); c.drawRect(dr, stroke(8)); c.drawRect(skia.Rect(760, 470, 1160, 830), blur(fill('#FFD48A', 70), 40))
    sign = skia.Rect(690, 400, 1230, 470); c.drawRect(sign, fill('#1F5A9A')); c.drawRect(sign, stroke(6)); sign_text(c, ['EMERGENCY SHELTER'], sign)
    for fx in (380, 1540):   # floodlights on generator power
        c.drawLine(fx, 820, fx, 380, stroke(10, '#2A2A2E')); c.drawRect(skia.Rect(fx - 40, 360, fx + 40, 400), fill('#3A3A40')); c.drawRect(skia.Rect(fx - 40, 360, fx + 40, 400), stroke(5))
        p = skia.Path(); p.moveTo(fx - 30, 396); p.lineTo(fx + 30, 396); p.lineTo(fx + (300 if fx < 960 else -300) + 200, 900); p.lineTo(fx + (300 if fx < 960 else -300) - 200, 900); p.close()
        c.drawPath(p, lgrad(0, 396, 0, 900, [('#FFF6D8', 90), ('#FFF6D8', 0)])); c.drawCircle(fx, 380, 50, blur(fill('#FFF6D8', 200), 14))
    gen = skia.RRect.MakeRectXY(skia.Rect(1580, 700, 1800, 820), 10, 10); c.drawRRect(gen, fill('#C9A23A')); c.drawRRect(gen, stroke(6))
    smoke_column(c, 1760, 690, t, .4, '#5A5654')
    for i, tx in enumerate((120, 260)):   # tents
        tp = skia.Path(); tp.moveTo(tx - 90, 830); tp.lineTo(tx, 700); tp.lineTo(tx + 90, 830); tp.close(); shape(c, tp, '#5A6A3A', 6)


def shelter_int(c, t, warm=1.0):
    c.drawRect(skia.Rect(-W, -H, 2 * W, 2 * H), fill('#6A5A48'))
    for i in range(-5, 30): c.drawLine(i * 120, -H, i * 120, 860, stroke(3, '#5E5040'))
    c.drawRect(skia.Rect(-W, 860, 2 * W, 2 * H), fill('#8A6A48'))
    for i in range(-10, 40): c.drawLine(i * 200, 860, i * 200 - 260, 1300, stroke(3, '#7A5E40'))
    for i in range(5): lx = 200 + i * 380; c.drawRect(skia.Rect(lx, 30, lx + 160, 50), fill('#FFE6B0')); c.drawCircle(lx + 80, 60, 300, blur(fill('#FFD48A', int(60 * warm)), 60))
    for i in range(3): wx = 260 + i * 560; c.drawRect(skia.Rect(wx, 180, wx + 300, 420), fill('#0C1224')); c.drawRect(skia.Rect(wx, 180, wx + 300, 420), stroke(10, '#3A3024'))
    for i in range(6):   # cots
        cx = -100 + i * 360; r = skia.RRect.MakeRectXY(skia.Rect(cx, 820, cx + 300, 860), 10, 10); c.drawRRect(r, fill('#4E6A4A')); c.drawRRect(r, stroke(5))
        c.drawLine(cx + 20, 860, cx + 10, 900, stroke(5)); c.drawLine(cx + 280, 860, cx + 290, 900, stroke(5))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(cx + 120, 800, cx + 290, 826), 10, 10), fill('#8A5A4A'))


def hero_cot(c, x=1000, y=960):
    """A cot right behind the seated hero so he visibly sits on something."""
    r = skia.RRect.MakeRectXY(skia.Rect(x - 230, y - 175, x + 230, y - 140), 10, 10); c.drawRRect(r, fill('#4E6A4A')); c.drawRRect(r, stroke(5))
    for lx in (x - 210, x + 210): c.drawLine(lx, y - 140, lx + (-10 if lx < x else 10), y - 40, stroke(6))


def countdown(c, t, hours_left, x=W - 70, y=110, size=46, a=255, big=False):
    left = max(0, hours_left * 3600); hh, mm, ss = int(left // 3600), int(left % 3600 // 60), int(left % 60)
    txt = f'{hh:02d}:{mm:02d}:{ss:02d}'
    f = skia.Font(skia.Typeface('DejaVu Sans Mono', skia.FontStyle.Bold()), size); tw = f.measureText(txt)
    xx = x - tw if not big else W / 2 - tw / 2
    c.drawString(txt, xx, y, f, blur(fill('#FF4A3A', int(140 * a / 255)), 14 if big else 8)); c.drawString(txt, xx, y, f, fill('#E8E2D0', a))
