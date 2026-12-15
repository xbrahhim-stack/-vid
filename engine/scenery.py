"""Scenery sets for travel, nature and history videos (all flat ink-on-paper, all with night / dusk / dawn / day).

desert  mountains  oasis  sea  forest  ancient  castle  hall  village  souq  cave  space  battlefield

Every set draws a cached background (never per frame) and returns the same info dict as engine/sets.py:
floor (feet y for s=1 puppets), ambient + lights (night multiply map), bulbs (additive glow), spots.
Options you can pass in the shot (all optional): time (night|dusk|dawn|day), seed, snow, pyramids, palms, ship, style ...
"""
import math, random
import skia
from .kit import *
from .sets import sky, stars, moon, sun, cloud, AMBIENT, block, far_city, STARS
from .i18n import T


def pick(time, night, dusk, day, dawn=None):
    return dict(night=night, dusk=dusk, day=day, dawn=dawn or dusk).get(time, day)


def amb(time, night='#5A69B6'):
    return dict(night=night, dusk='#CDB0C4', day=AMBIENT['day'], dawn='#E0D0D6').get(time, AMBIENT['day'])


def sun_moon(c, time, x=1480, y=210, r=60):
    if time == 'night': stars(c); moon(c, x, y, r * .8)
    elif time == 'day': sun(c, x, y, r)
    elif time == 'dusk': sun(c, x - 300, y + 330, r * 1.3)
    else: sun(c, x - 700, y + 360, r * 1.1)


def ground(c, y, col, line_col=INK, bot=None, top_lw=LW):
    p = skia.Path(); p.addRect(skia.Rect(-900, y, W + 900, H + 700))
    c.drawRect(skia.Rect(-900, y, W + 900, H + 700), sp(linear(0, y, 0, H, [hx(col), hx(bot or shade(col, .8))])) if bot != 'flat' else fp(col))
    c.drawLine(-900, y, W + 900, y, ink(top_lw, line_col))


def jag_ridge(c, base, peaks, col, lit, snow=None, seed=1, lw=LW, shade_k=.78, x0=-300, x1=W + 300, snow_line=.55):
    """Jagged mountain range. peaks = [(x, height, half_width)]; base = y of the foot. Lit left face, shaded right face, optional snow cap."""
    r = random.Random(seed); pts = [(x0, base)]
    for (px, h, hw) in sorted(peaks):
        pts += [(px - hw, base - h * .18), (px - hw * .55, base - h * .55 + r.uniform(-14, 14)), (px - hw * .12, base - h * .86), (px, base - h),
                (px + hw * .16, base - h * .8 + r.uniform(-8, 8)), (px + hw * .5, base - h * .5 + r.uniform(-14, 14)), (px + hw, base - h * .14)]
    pts.append((x1, base)); body = skia.Path(); body.moveTo(x0, base + 900)
    for q in pts: body.lineTo(*q)
    body.lineTo(x1, base + 900); body.close(); c.drawPath(body, fp(col))
    c.save(); c.clipPath(body, doAntiAlias=True)
    for (px, h, hw) in peaks:  # shaded face on the right of each peak
        c.drawPath(skia.Path.Polygon([(px, base - h), (px + hw * 1.2, base + 40), (px + hw * .05, base + 40), (px - hw * .05, base - h * .5)], True), fp(shade(col, shade_k), 255))
        if snow:
            sy = base - h * snow_line; z = skia.Path(); z.moveTo(px - hw * 1.1, sy + 30); n = 6
            for i in range(n + 1): z.lineTo(px - hw * 1.1 + i * hw * 2.2 / n, sy + (30 if i % 2 == 0 else -26) + r.uniform(-10, 10))
            z.lineTo(px + hw * 1.1, base - h - 60); z.lineTo(px - hw * 1.1, base - h - 60); z.close(); c.drawPath(z, fp(snow))
            c.save(); c.clipPath(z, doAntiAlias=True); c.drawPath(skia.Path.Polygon([(px, base - h), (px + hw * 1.2, base + 40), (px + hw * .05, base + 40), (px - hw * .05, base - h * .5)], True), fp(shade(snow, .82))); c.restore()
    c.restore(); c.drawPath(body, ink(lw))


def dune_layer(c, base, amp, seed, col, light, x0=-400, x1=W + 400, n=5, lw=LW, off=(46, 24)):
    r = random.Random(seed); body = skia.Path(); step = (x1 - x0) / n; body.moveTo(x0, base + 900); body.lineTo(x0, base - r.uniform(0, amp))
    for i in range(n):
        ax = x0 + i * step + step * .5; ay = base - r.uniform(amp * .5, amp * 1.3); bx = x0 + (i + 1) * step; by = base - r.uniform(0, amp * .5)
        body.quadTo(ax, ay, bx, by)
    body.lineTo(x1, base + 900); body.close(); c.drawPath(body, fp(col))
    sh = skia.Path(body); sh.offset(*off); c.save(); c.clipPath(body, doAntiAlias=True)
    c.drawPath(skia.Op(body, sh, skia.PathOp.kDifference_PathOp), fp(light)); c.restore(); c.drawPath(body, ink(lw))


def palm(c, x, y, s=1.0, lean=40, col='#3E9A56', lw=LW):
    k = s; tr = skia.Path(); tr.moveTo(x - 14 * k, y); tr.quadTo(x + lean * .4 * k, y - 200 * k, x + lean * k, y - 360 * k); tr.lineTo(x + lean * k + 14 * k, y - 360 * k); tr.quadTo(x + lean * .4 * k + 18 * k, y - 200 * k, x + 14 * k, y)
    tr.close(); shape(c, tr, '#9A6A3E', lw * .8)
    for i in range(1, 7):
        t_ = i / 7; px = lerp(x, x + lean * k, t_) + (math.sin(t_ * 3) * 8 * k); py = y - 360 * k * t_
        c.drawLine(px - 14 * k, py, px + 14 * k, py, ink(lw * .5, '#6C4824'))
    tx, ty = x + lean * k + 7 * k, y - 360 * k
    for a_, ln in ((-160, 190), (-130, 210), (-100, 170), (-70, 210), (-40, 200), (-15, 170), (-185, 150), (10, 130)):
        a = math.radians(a_); ex, ey = tx + math.cos(a) * ln * k, ty + math.sin(a) * ln * k * .85 + 60 * k; mx, my = tx + math.cos(a) * ln * .5 * k, ty + math.sin(a) * ln * .5 * k - 50 * k
        f = skia.Path(); f.moveTo(tx, ty); f.quadTo(mx, my - 20 * k, ex, ey); f.quadTo(mx, my + 26 * k, tx, ty); f.close(); shape(c, f, col, lw * .7)
    circ(c, tx - 8 * k, ty + 10 * k, 12 * k, '#8A5A2E', lw * .6); circ(c, tx + 12 * k, ty + 14 * k, 12 * k, '#8A5A2E', lw * .6)


def cactus(c, x, y, s=1.0, col='#4E9A5A'):
    for (dx, w, h) in ((0, 34, 230),):
        rect(c, x - w * s, y - h * s, x + w * s, y, col, LW * .8, r=34 * s)
    for sg, up in ((-1, 120), (1, 150)):
        px = x + sg * 34 * s; rect(c, px if sg > 0 else px - 70 * s, y - (up - 20) * s, px + 70 * s if sg > 0 else px, y - (up - 52) * s, col, LW * .7, r=20 * s)
        rect(c, px + (60 if sg > 0 else -60) * s - 20 * s, y - (up + 70) * s, px + (60 if sg > 0 else -60) * s + 20 * s, y - (up - 36) * s, col, LW * .7, r=20 * s)


def rocks(c, x, y, s=1.0, col='#9A8A78'):
    for (dx, dy, w, h) in ((0, 0, 120, 70), (80, 8, 80, 48), (-70, 6, 70, 40)):
        poly(c, [(x + dx * s - w * s / 2, y + dy * s), (x + dx * s - w * s * .3, y + dy * s - h * s), (x + dx * s + w * s * .25, y + dy * s - h * s * .9), (x + dx * s + w * s / 2, y + dy * s)], col, LW * .7)


def pine(c, x, base, h, col='#2F6A4A', lw=LW * .8, snow=False):
    rect(c, x - 10 * h / 300, base - h * .16, x + 10 * h / 300, base, '#6A4A2E', lw * .7)
    for i in range(4):
        w = h * (.34 - i * .06); y1 = base - h * .12 - i * h * .2; y0 = y1 - h * .3
        poly(c, [(x - w, y1), (x, y0), (x + w, y1)], col, lw)
        if snow: poly(c, [(x - w * .55, y0 + (y1 - y0) * .5), (x, y0), (x + w * .55, y0 + (y1 - y0) * .5), (x + w * .2, y0 + (y1 - y0) * .42), (x - w * .1, y0 + (y1 - y0) * .55), (x - w * .3, y0 + (y1 - y0) * .44)], '#FFFFFF', lw * .5)


def round_tree(c, x, base, h, col='#4E9A56', trunk='#7A5232'):
    rect(c, x - h * .05, base - h * .5, x + h * .05, base, trunk, LW * .7)
    for (dx, dy, r) in ((0, -.62, .3), (-.2, -.5, .22), (.2, -.5, .22), (0, -.8, .2)): circ(c, x + dx * h, base + dy * h, r * h, col, LW * .8)
    c.drawCircle(x - h * .1, base - h * .7, h * .09, fp(shade(col, 1.25), 160))


def pyramid(c, x, base, w, h, col, dark, lw=LW):
    poly(c, [(x - w / 2, base), (x, base - h), (x + w / 2, base)], col, lw)
    c.save(); p = skia.Path.Polygon([(x - w / 2, base), (x, base - h), (x + w / 2, base)], True); c.clipPath(p, doAntiAlias=True)
    c.drawPath(skia.Path.Polygon([(x, base - h), (x + w / 2, base), (x + w * .02, base), (x - w * .02, base - h * .1)], True), fp(dark))
    for i in range(1, 7): c.drawLine(x - w / 2, base - h * i / 7, x + w / 2, base - h * i / 7, ink(lw * .35, shade(dark, .9), 120))
    c.restore(); c.drawPath(p, ink(lw))


def bedouin_tent(c, x, y, s=1.0, col='#2E2A2A', trim='#B8863A'):
    p = skia.Path(); p.moveTo(x - 200 * s, y); p.lineTo(x - 150 * s, y - 130 * s); p.quadTo(x, y - 190 * s, x + 150 * s, y - 130 * s); p.lineTo(x + 200 * s, y); p.close(); shape(c, p, col, LW * .9)
    c.save(); c.clipPath(p, doAntiAlias=True)
    for i in range(-3, 4): c.drawLine(x + i * 56 * s, y - 190 * s, x + i * 56 * s - 12 * s, y, ink(LW * .5, shade(col, 1.6), 150))
    c.restore(); op = skia.Path(); op.moveTo(x - 70 * s, y); op.lineTo(x - 56 * s, y - 100 * s); op.lineTo(x + 56 * s, y - 100 * s); op.lineTo(x + 70 * s, y); op.close(); shape(c, op, '#150F0F', LW * .7)
    for sx in (-1, 1): line(c, x + sx * 170 * s, y - 20 * s, x + sx * 230 * s, y + 4 * s, LW * .7)
    c.drawLine(x - 150 * s, y - 130 * s, x + 150 * s, y - 130 * s, ink(LW * .5, trim, 200))


def crenel(c, x0, x1, ytop, col, n=None, lw=LW * .8, h=34):
    n = n or max(2, int((x1 - x0) / 56))
    for i in range(n):
        a = x0 + i * (x1 - x0) / n; b = a + (x1 - x0) / n * .56; rect(c, a, ytop - h, b, ytop + 4, col, lw * .8)


def banner(c, x, y, w, h, col, emblem=None, lw=LW * .8):
    line(c, x, y - 16, x, y + h + 80, 10, INK); line(c, x, y - 16, x, y + h + 80, 5, '#8A6A3A')
    poly(c, [(x, y), (x + w, y + 8), (x + w, y + h), (x + w / 2, y + h - 30), (x, y + h)], col, lw)
    if emblem == 'crescent':
        circ(c, x + w * .5, y + h * .38, w * .22, '#F2E8C6', lw * .5); circ(c, x + w * .58, y + h * .34, w * .19, col, 0)
    elif emblem: c.drawCircle(x + w * .5, y + h * .4, w * .16, fp('#F2E8C6'))


def torch(c, x, y, s=1.0, t=0.0):
    line(c, x, y, x, y - 90 * s, 12 * s, INK); line(c, x, y, x, y - 90 * s, 6 * s, '#7A5232')
    f = skia.Path(); fl = 1 + .08 * math.sin(t * 9)
    f.moveTo(x - 22 * s, y - 90 * s); f.quadTo(x - 28 * s, y - 150 * s * fl, x, y - 190 * s * fl); f.quadTo(x + 30 * s, y - 140 * s * fl, x + 22 * s, y - 90 * s); f.close(); shape(c, f, '#FF9A3C', LW * .7)
    f2 = skia.Path(); f2.moveTo(x - 11 * s, y - 92 * s); f2.quadTo(x - 12 * s, y - 126 * s, x, y - 148 * s * fl); f2.quadTo(x + 14 * s, y - 120 * s, x + 11 * s, y - 92 * s); f2.close(); c.drawPath(f2, fp('#FFE27A'))


def lantern(c, x, y, s=1.0, col='#E8A83A'):
    line(c, x, y - 70 * s, x, y - 20 * s, LW * .6)
    poly(c, [(x - 16 * s, y - 20 * s), (x + 16 * s, y - 20 * s), (x + 24 * s, y + 20 * s), (x + 14 * s, y + 52 * s), (x - 14 * s, y + 52 * s), (x - 24 * s, y + 20 * s)], col, LW * .7)
    c.drawOval(skia.Rect(x - 10 * s, y, x + 10 * s, y + 34 * s), fp('#FFF3B0'))


def arch_door(c, x, y, w, h, col='#3A2A22', frame='#8A6A44', lw=LW):
    p = skia.Path(); p.moveTo(x - w / 2, y); p.lineTo(x - w / 2, y - h + w / 2); p.arcTo(skia.Rect(x - w / 2, y - h, x + w / 2, y - h + w), 180, 180, False); p.lineTo(x + w / 2, y); p.close()
    o = skia.Path(); o.addRect(skia.Rect(x - w / 2 - 14, y - h - 14, x + w / 2 + 14, y)); shape(c, p, col, lw); c.drawPath(p, ink(lw * 2.2, frame, 220)); c.drawPath(p, ink(lw))


def sand_marks(c, y0, y1, seed=3, col='#B88C52', n=60):
    r = random.Random(seed)
    for _ in range(n):
        x = r.uniform(-300, W + 300); y = r.uniform(y0, y1); w = r.uniform(30, 90); q = skia.Path(); q.moveTo(x, y); q.quadTo(x + w / 2, y - 8, x + w, y); c.drawPath(q, ink(3, col, 190))


# ================================================================ sets
def set_desert(c, o):
    time = o.get('time', 'day'); r = random.Random(o.get('seed', 4)); sky(c, time, 780)
    sun_moon(c, time)
    if time == 'day': cloud(c, 420, 220, 1.0, '#FFFFFF', 220); cloud(c, 1150, 330, .7, '#FFFFFF', 200)
    elif time in ('dusk', 'dawn'): cloud(c, 560, 280, 1.1, '#F0A98A', 220); cloud(c, 1300, 200, .8, '#F5C0A0', 200)
    far, mid, near = pick(time, ('#2B3170', '#3A4390'), ('#A8607A', '#CF7C74'), ('#E9C98C', '#F5DDA8'), ('#B78AA0', '#D8A08E')), \
        pick(time, ('#2A2F68', '#3C4690'), ('#B5686E', '#DB8C78'), ('#E3B873', '#F2D08F'), ('#C0869A', '#E1A58F')), \
        pick(time, ('#23285C', '#343C80'), ('#A9586A', '#CF7C70'), ('#D9A55E', '#EBC27C'), ('#B27C8E', '#D6988A'))
    if o.get('pyramids'):
        pc = pick(time, '#262C66', '#B0646C', '#D8B476', '#BE8296'); pd = shade(pc, .8)
        for (px, pw, ph) in ((420, 340, 230), (700, 230, 150), (1500, 300, 190)): pyramid(c, px, 760, pw, ph, pc, pd, LW * .8)
    blur_begin(c, 1.4); dune_layer(c, 700, 90, 3, far[0], far[1], n=6, lw=LW * .7); c.restore()
    dune_layer(c, 790, 130, 5, mid[0], mid[1], n=5, lw=LW * .85, off=(70, 34))
    if o.get('palms'): palm(c, 1560, 840, .8, 30); palm(c, 1700, 850, .6, -26)
    ground(c, 880, near[0], bot=shade(near[0], .82)); sand_marks(c, 920, 1070, o.get('seed', 4), shade(near[0], .78))
    dune_layer(c, 885, 46, 9, near[0], near[1], n=7, lw=LW * .9, off=(80, 18))
    if o.get('cactus', False): cactus(c, 250, 950, .9)
    for (x, y, s_) in o.get('rocks', [(1700, 990, 1.0), (170, 1010, .7)]): rocks(c, x, y, s_, pick(time, '#4A4A78', '#8A6A70', '#A48C6C'))
    if o.get('tent'): bedouin_tent(c, o.get('tent_x', 1450), 930, 1.0)
    moon_l = [('pool', 1480, 300, 900, .65)] if time == 'night' else []
    return dict(floor=1010, ambient=amb(time, '#5E6CB8'), lights=moon_l + [('oval', 960, 1010, 900, 150, .75)] if time == 'night' else [],
                bulbs=[], spots=[(520, 1010), (960, 1010), (1400, 1010)])


def set_mountains(c, o):
    time = o.get('time', 'day'); sky(c, time, 800); snow = o.get('snow', True); sun_moon(c, time, 400, 200, 55)
    if time == 'day': cloud(c, 1100, 230, 1.1, '#FFFFFF', 225); cloud(c, 1600, 320, .8, '#FFFFFF', 210)
    elif time in ('dusk', 'dawn'): cloud(c, 1200, 260, 1.2, '#F2A890', 215)
    p = dict(far=pick(time, '#26337A', '#8A6AA0', '#9DB7DA', '#9C86B4'), mid=pick(time, '#1C2862', '#6E5290', '#7C98C0', '#826C9E'), near=pick(time, '#141C4E', '#54406E', '#5F7DA6', '#665584'),
             snow=pick(time, '#B8C8F4', '#FFD2C0', '#FFFFFF', '#FFE2D0'), pine=pick(time, '#173A44', '#2E4A5A', '#2F6A4A', '#35566A'))
    blur_begin(c, 1.6); jag_ridge(c, 800, [(300, 420, 330), (860, 520, 380), (1480, 460, 360)], p['far'], p['far'], p['snow'] if snow else None, 2, LW * .7); c.restore()
    jag_ridge(c, 880, [(120, 360, 300), (700, 440, 340), (1250, 520, 400), (1760, 400, 320)], p['mid'], p['mid'], p['snow'] if snow else None, 5, LW * .85, snow_line=.5)
    jag_ridge(c, 1000 - 40, [(-40, 300, 360), (980, 230, 420), (1900, 320, 380)], p['near'], p['near'], None, 9, LW)
    if o.get('lake', False):
        c.drawRect(skia.Rect(-900, 900, W + 900, H + 600), sp(linear(0, 900, 0, 1080, [hx(pick(time, '#1A2A70', '#8A6A9A', '#7FB8DA')), hx(pick(time, '#101A50', '#5A4678', '#4F8FB8'))]))); c.drawLine(-900, 900, W + 900, 900, ink(LW))
    else: ground(c, 950, pick(time, '#1B2A5A', '#5A4A6A', '#6E8A64', '#6A5C7A'), bot=pick(time, '#121C44', '#3E3250', '#4F6A4E'))
    for i, (x, h) in enumerate(((60, 330), (190, 250), (1700, 360), (1830, 270), (1600, 230))): pine(c, x, 1000 + (i % 2) * 20, h, p['pine'], snow=snow)
    rocks(c, 1130, 1040, 1.1, pick(time, '#4A4F80', '#7A6A80', '#8C98A8'))
    return dict(floor=1020, ambient=amb(time, '#5260AA'), lights=[('pool', 400, 220, 800, .5), ('oval', 960, 1020, 800, 140, .7)] if time == 'night' else [], bulbs=[], spots=[(520, 1020), (960, 1020), (1400, 1020)])


def set_oasis(c, o):
    time = o.get('time', 'day'); sky(c, time, 700); sun_moon(c, time)
    if time == 'day': cloud(c, 500, 240, 1.0, '#FFFFFF', 215)
    dn = pick(time, ('#2A2F68', '#3C4690'), ('#B5686E', '#DB8C78'), ('#E6BE7C', '#F4D898'), ('#C0869A', '#E1A58F'))
    blur_begin(c, 1.4); dune_layer(c, 740, 90, 6, dn[0], dn[1], n=6, lw=LW * .7); c.restore()
    ground(c, 840, pick(time, '#33407A', '#B06A6A', '#7DAA56', '#9A8296'), bot=pick(time, '#222C60', '#7A4A5A', '#5F8C48'))
    wat = pick(time, ('#2A4A9A', '#16286E'), ('#E0A0A0', '#8A5A8A'), ('#6FC4E8', '#3E98C8'), ('#C8A0B8', '#7A5A88'))
    pond = skia.Path(); pond.addOval(skia.Rect(520, 880, 1420, 1040)); c.drawPath(pond, sp(linear(0, 880, 0, 1040, [hx(wat[0]), hx(wat[1])]))); c.drawPath(pond, ink(LW))
    for i in range(7): yy = 905 + i * 18; c.drawLine(640 + (i * 97) % 500, yy, 700 + (i * 97) % 500 + 40, yy, ink(3.5, '#FFFFFF', 130))
    for (x, y, s_, ln) in ((260, 880, 1.1, 40), (460, 900, .8, -30), (1560, 890, 1.0, -36), (1740, 880, 1.2, 30), (1400, 880, .7, 20)): palm(c, x, y, s_, ln)
    for (x, y) in ((620, 880), (1320, 880), (980, 868)): c.drawLine(x, y, x, y - 30, ink(4, '#3E8A3E')); c.drawLine(x + 10, y, x + 16, y - 24, ink(4, '#3E8A3E'))
    if o.get('tent', True): bedouin_tent(c, 160, 960, .9)
    return dict(floor=1030, ambient=amb(time, '#5E6CB8'), lights=[('pool', 1480, 300, 800, .6), ('oval', 960, 1040, 900, 150, .7)] if time == 'night' else [], bulbs=[], spots=[(520, 1030), (960, 1030), (1400, 1030)])


def set_sea(c, o):
    time = o.get('time', 'day'); sky(c, time, 640); sun_moon(c, time, 1400, 190, 62)
    if time == 'day': cloud(c, 400, 200, 1.2, '#FFFFFF', 230); cloud(c, 1100, 300, .8, '#FFFFFF', 215)
    elif time in ('dusk', 'dawn'): cloud(c, 700, 260, 1.2, '#F2A890', 215)
    elif time == 'night': cloud(c, 800, 250, 1.1)
    wa = pick(time, ('#16286E', '#0A1240'), ('#9A6A9A', '#4A3470'), ('#58B4E4', '#2A7CB8'), ('#A88AB0', '#5A4A80'))
    c.drawRect(skia.Rect(-900, 640, W + 900, H + 600), sp(linear(0, 640, 0, 1080, [hx(wa[0]), hx(wa[1])]))); c.drawLine(-900, 640, W + 900, 640, ink(LW))
    for i in range(46):
        yy = 660 + i * 8 + (i % 3) * 3; xx = (i * 197) % (W + 500) - 250; c.drawLine(xx, yy, xx + 36 + (i % 4) * 22 + i, yy, ink(3.2, '#F2D88C' if time != 'day' else '#FFFFFF', 140 - i * 2))
    if o.get('ship', True) is True:   # PRO 3.2: a detailed ship (ship_kind: cargo_ship_hd | container_ship_hd | tanker_hd | warship_hd); ship:"legacy" keeps the old sailboat, ship:false = empty sea
        from .props import ICONS as _IC
        c.save(); c.translate(o.get('ship_x', 1180), 640); c.scale(o.get('ship_s', .9), o.get('ship_s', .9)); _IC[o.get('ship_kind', 'cargo_ship_hd')](c, 0.0, {'water': False}); c.restore()
    if o.get('ship') == 'legacy':
        sx, sy = o.get('ship_x', 1180), 650; hull = skia.Path(); hull.moveTo(sx - 150, sy - 26); hull.lineTo(sx + 160, sy - 26); hull.quadTo(sx + 130, sy + 40, sx + 70, sy + 44); hull.lineTo(sx - 90, sy + 44); hull.quadTo(sx - 130, sy + 30, sx - 150, sy - 26); hull.close(); shape(c, hull, '#7A4A2A', LW * .9)
        line(c, sx, sy - 26, sx, sy - 290, 12, INK); line(c, sx - 70, sy - 26, sx - 70, sy - 190, 9, INK)
        sail = skia.Path(); sail.moveTo(sx + 6, sy - 280); sail.quadTo(sx + 130, sy - 190, sx + 6, sy - 60); sail.close(); shape(c, sail, '#F4EFE2', LW * .8)
        sail2 = skia.Path(); sail2.moveTo(sx - 64, sy - 180); sail2.quadTo(sx - 20, sy - 120, sx - 64, sy - 60); sail2.close(); shape(c, sail2, '#F4EFE2', LW * .7)
    sand = pick(time, '#4A4E88', '#C79A7A', '#EAD39E', '#C9A58F'); ground(c, 880, sand, bot=shade(sand, .85)); sand_marks(c, 900, 1070, 7, shade(sand, .8), 40)
    foam = skia.Path(); foam.moveTo(-100, 880)
    for i in range(14): foam.quadTo(-100 + i * 150 + 40, 868 + (i % 2) * 8, -100 + (i + 1) * 150, 880)
    c.drawPath(foam, ink(7, '#FFFFFF', 220))
    if o.get('palms'): palm(c, 1720, 1000, .9, -30)
    if o.get('dock'):
        for i in range(8): rect(c, 120 + i * 90, 780, 190 + i * 90, 880, '#8A5A32', LW * .8)
        for i in range(0, 9, 2): line(c, 140 + i * 90, 780, 140 + i * 90, 900, 12, INK)
    return dict(floor=1010, ambient=amb(time, '#5E6CB8'), lights=[('pool', 1400, 250, 900, .6), ('oval', 960, 1010, 900, 150, .7)] if time == 'night' else [], bulbs=[], spots=[(520, 1010), (960, 1010), (1400, 1010)])


def set_forest(c, o):
    time = o.get('time', 'day'); sky(c, time, 700); sun_moon(c, time, 1500, 190, 50)
    gr = dict(far=pick(time, '#1A2A5A', '#6A5A8A', '#8FB88A', '#7C7A9E'), mid=pick(time, '#143A4A', '#4E5A78', '#5E9A64', '#5E7A8A'), near=pick(time, '#0F3040', '#3E4A62', '#3E7A4E', '#46687A'))
    blur_begin(c, 2.0)
    for i in range(14): pine(c, 80 + i * 150, 820, 320 + (i * 53) % 90, gr['far'], snow=False)
    c.restore()
    c.drawRect(skia.Rect(-900, 700, W + 900, 880), fp((255, 255, 255), 40 if time != 'night' else 14))
    for i in range(10): round_tree(c, 40 + i * 205, 900, 340 + (i * 37) % 120, gr['mid'], '#6A4A30')
    ground(c, 910, pick(time, '#16385A', '#4A6A5A', '#5E9A4E', '#587A62'), bot=pick(time, '#0E2440', '#2E4A44', '#3E7A3A'))
    p = skia.Path(); p.moveTo(700, 1090); p.quadTo(900, 960, 960, 912); p.lineTo(1020, 912); p.quadTo(1060, 960, 1380, 1090); p.close(); c.drawPath(p, fp(pick(time, '#3A3A68', '#8A6A6A', '#C8A872', '#9A8A78')))
    for (x, y, s_, col_) in ((120, 1000, 1.8, gr['near']), (1790, 990, 2.0, gr['near'])): round_tree(c, x, y + 80, 420 * s_ / 1.5, col_, '#5A3A24')
    for (x, y) in ((560, 980), (1500, 1010), (300, 1040)):
        for k in range(3): c.drawLine(x + k * 12, y, x + k * 12 - 6, y - 26, ink(4, '#3E8A3E'))
    rocks(c, 1260, 1030, .8, pick(time, '#4A5A70', '#7A6A70', '#8A8C80'))
    return dict(floor=1020, ambient=amb(time, '#4C6AA6'), lights=[('pool', 1500, 250, 700, .45), ('oval', 960, 1020, 800, 140, .7), ('pool', 960, 700, 700, .35)] if time == 'night' else [], bulbs=[], spots=[(520, 1020), (960, 1020), (1400, 1020)])


def set_ancient(c, o):
    time = o.get('time', 'day'); style = o.get('style', 'egypt'); sky(c, time, 760); sun_moon(c, time, 1500, 200, 64)
    if time == 'day': cloud(c, 500, 210, 1.1, '#FFFFFF', 215)
    sand = pick(time, ('#2B3170', '#3A4390'), ('#B5686E', '#DB8C78'), ('#EAC98A', '#F6DEA6'), ('#C0869A', '#E1A58F'))
    blur_begin(c, 1.2); dune_layer(c, 790, 60, 11, sand[0], sand[1], n=6, lw=LW * .7); c.restore()
    pc = pick(time, '#2C336E', '#C08070', '#E2BE7C', '#C9929A'); pd = shade(pc, .78)
    if style == 'greek':
        c.drawRect(skia.Rect(-900, 760, W + 900, H + 600), fp(pick(time, '#4A4F88', '#9A8A9A', '#D9D2C2', '#A89AA8')))
        poly(c, [(300, 560), (1620, 560), (960, 360)], pc, LW); rect(c, 300, 560, 1620, 610, shade(pc, 1.08), LW)
        for i in range(7):
            x = 360 + i * 200; rect(c, x - 36, 610, x + 36, 900, pc, LW * .9); c.drawLine(x - 12, 610, x - 12, 900, ink(3, pd)); c.drawLine(x + 12, 610, x + 12, 900, ink(3, pd))
            rect(c, x - 50, 600, x + 50, 626, shade(pc, 1.08), LW * .7); rect(c, x - 50, 890, x + 50, 918, shade(pc, 1.08), LW * .7)
        for k in range(4): rect(c, 260 - k * 24, 918 + k * 22, 1660 + k * 24, 940 + k * 22, shade(pc, 1.06 - k * .04), LW * .7)
    else:
        for (px, pw, ph) in ((380, 520, 360), (1260, 420, 290)): pyramid(c, px, 800, pw, ph, pc, pd)
        rect(c, 850, 450, 890, 800, pc, LW); poly(c, [(850, 450), (870, 400), (890, 450)], '#E8B84A', LW * .8)  # obelisk
        sph = skia.Path(); sph.moveTo(1560, 820); sph.quadTo(1580, 740, 1650, 740); sph.quadTo(1700, 720, 1730, 760); sph.lineTo(1860, 760); sph.lineTo(1880, 820); sph.close(); shape(c, sph, pc, LW * .9)
        ground(c, 800, sand[0], bot=shade(sand[0], .85)); sand_marks(c, 820, 1060, 5, shade(sand[0], .78), 50)
    if style == 'greek': sand_marks(c, 960, 1070, 5, shade(pc, .7), 20)
    return dict(floor=1010, ambient=amb(time, '#5E6CB8'), lights=[('pool', 1500, 280, 900, .6), ('oval', 960, 1010, 900, 150, .75)] if time == 'night' else [], bulbs=[], spots=[(520, 1010), (960, 1010), (1400, 1010)])


def set_castle(c, o):
    time = o.get('time', 'day'); sky(c, time, 760); sun_moon(c, time, 400, 200, 56)
    if time == 'day': cloud(c, 1100, 230, 1.1, '#FFFFFF', 225)
    hill = pick(time, '#1C2A5A', '#5A4A6E', '#7A9A62', '#6A6482'); c.drawRect(skia.Rect(-900, 700, W + 900, H + 600), fp(hill))
    jag_ridge(c, 760, [(1650, 300, 420), (150, 240, 340)], pick(time, '#222E70', '#7A5A90', '#8CA8C4', '#8A76A4'), '#fff', None, 7, LW * .7)
    stone = pick(time, '#4A5280', '#8A7A92', '#C8BCA4', '#9A8AA0'); sd = shade(stone, .8)
    rect(c, 340, 520, 1580, 900, stone, LW)
    for rr in range(7):
        for cc in range(17): bx = 340 + cc * 76 + (rr % 2) * 38; c.drawLine(max(340, bx), 520 + rr * 54, min(1580, bx + 76), 520 + rr * 54, ink(2.5, sd, 140)); c.drawLine(bx, 520 + rr * 54, bx, 574 + rr * 54, ink(2.5, sd, 140)) if 340 < bx < 1580 else None
    crenel(c, 340, 1580, 520, stone, 22, LW, 40)
    for (tx, tw, th) in ((260, 200, 700), (1460, 200, 700)):
        rect(c, tx, 900 - th + 180, tx + tw, 900, stone, LW); crenel(c, tx - 12, tx + tw + 12, 900 - th + 180, stone, 5, LW, 40)
        poly(c, [(tx - 16, 900 - th + 140), (tx + tw / 2, 900 - th - 20), (tx + tw + 16, 900 - th + 140)], pick(time, '#4A3A78', '#9A4A50', '#C0392B', '#A8505E'), LW) if o.get('roofs', True) else None
        for k in range(3): rect(c, tx + tw / 2 - 14, 900 - th + 260 + k * 150, tx + tw / 2 + 14, 900 - th + 330 + k * 150, '#1E1620', LW * .6, r=12)
    arch_door(c, 960, 900, 220, 300, '#2A1E1A', '#6A5A4A')
    for k in range(6): c.drawLine(850 + k * 44, 900, 850 + k * 44, 640, ink(3, '#4A3A2E'))
    banner(c, 620, 330, 80, 150, '#C0392B', 'crescent'); banner(c, 1260, 330, 80, 150, '#2F6B9A', 'sun')
    ground(c, 900, pick(time, '#25346A', '#6A5A6A', '#8AA46A', '#76708C'), bot=pick(time, '#18224C', '#463A4A', '#6A8450'))
    for (x, y) in ((560, 990), (1380, 1000)): c.drawPath(skia.Path.Polygon([(x - 140, y + 30), (x - 80, y - 6), (x + 80, y - 6), (x + 140, y + 30)], True), fp(pick(time, '#3A4678', '#8A7A7A', '#BCA882')))
    tl = [('pool', 960, 700, 700, .5), ('oval', 960, 1010, 900, 150, .7), ('pool', 400, 220, 800, .45)] if time == 'night' else []
    return dict(floor=1020, ambient=amb(time, '#5260AA'), lights=tl, bulbs=[(960, 700, 260, '#FFD98A', 40)] if time == 'night' else [], spots=[(520, 1020), (960, 1020), (1400, 1020)])


def set_hall(c, o):
    time = o.get('time', 'night'); wall = o.get('wall_col', '#5A4A4E'); sd = shade(wall, .8)
    c.drawRect(skia.Rect(-900, -600, W + 900, 840), fp(wall))
    for rr in range(11):
        for cc in range(30): bx = -100 + cc * 110 + (rr % 2) * 55; c.drawLine(bx, rr * 80 - 40, bx + 110, rr * 80 - 40, ink(2.5, sd, 160)); c.drawLine(bx, rr * 80 - 40, bx, rr * 80 + 40, ink(2.5, sd, 160))
    for x in (330, 960, 1590): rect(c, x - 40, 130, x + 40, 800, shade(wall, 1.1), LW); c.drawRect(skia.Rect(x - 40, 130, x - 10, 800), fp(shade(wall, 1.2)))
    for (x, w_) in ((620, 90), (1300, 90)):
        with keep(c, o, x - 70, x + 70): banner(c, x, 150, 120, 340, '#8A1F2A', 'crescent' if x < 900 else 'sun')
    c.drawRect(skia.Rect(-900, 800, W + 900, H + 600), fp('#6A5A58')); line(c, -900, 800, W + 900, 800, LW)
    for i in range(1, 9): c.drawLine(-900, 800 + i * i * 6, W + 900, 800 + i * i * 6, ink(3, '#52444A'))
    for i in range(-6, 14): c.drawLine(i * 190, 800, i * 190 - 360 + 160, H + 400, ink(2.5, '#52444A'))
    p = skia.Path.Polygon([(800, 800), (1120, 800), (1380, 1100), (540, 1100)], True); shape(c, p, '#8A1F2A', LW); c.drawPath(skia.Path.Polygon([(800, 800), (816, 800), (590, 1100), (540, 1100)], True), fp('#C9A04A'))
    with keep(c, o, 800, 1120, True):   # throne
        rect(c, 800, 520, 1120, 800, '#7A5A3A', LW); rect(c, 840, 380, 1080, 640, '#8A6A44', LW, r=18); rect(c, 870, 410, 1050, 610, '#8A1F2A', LW * .7, r=12)
        poly(c, [(840, 380), (860, 320), (900, 380), (960, 300), (1020, 380), (1060, 320), (1080, 380)], '#E8B84A', LW * .8)
    xs = [x for x in (130, 790, 1130, 1790) if free(o, x - 40, x + 40)]; bulbs = []; lights = []
    for x in xs: torch(c, x, 430, 1.0); bulbs.append((x, 330, 330, '#FFB45A', 90)); lights.append(('pool', x, 380, 520, .85))
    lights += [('pool', 960, 600, 700, .75), ('oval', 960, 1010, 800, 150, .6)]
    return dict(floor=1024, ambient='#5A4A6E' if time != 'day' else '#9A8CA6', lights=lights, bulbs=bulbs, spots=[(520, 1024), (960, 1024), (1400, 1024)])


def set_village(c, o):
    time = o.get('time', 'day'); sky(c, time, 740); sun_moon(c, time, 1500, 200, 58)
    if time == 'day': cloud(c, 520, 220, 1.0, '#FFFFFF', 220)
    dn = pick(time, ('#2A2F68', '#3C4690'), ('#B5686E', '#DB8C78'), ('#E3B873', '#F2D08F'), ('#C0869A', '#E1A58F'))
    blur_begin(c, 1.4); dune_layer(c, 730, 80, 14, dn[0], dn[1], n=6, lw=LW * .7); c.restore()
    mud = pick(time, '#4E4A78', '#B07A70', '#D9AE78', '#BA8C86'); mud2 = shade(mud, .84); r = random.Random(o.get('seed', 12))
    ground(c, 860, pick(time, '#34407A', '#A8706A', '#D2A86E', '#B08492'), bot=pick(time, '#242C60', '#7A4A56', '#B08850'))
    for (x, w, h) in ((60, 330, 360), (460, 270, 290), (1180, 300, 400), (1560, 380, 330)):
        rect(c, x, 860 - h, x + w, 860, mud, LW); c.drawRect(skia.Rect(x, 860 - h, x + 34, 860), fp(shade(mud, 1.1))); c.drawRect(skia.Rect(x + w - 40, 860 - h, x + w, 860), fp(mud2))
        crenel(c, x, x + w, 860 - h, mud, max(3, int(w // 60)), LW, 30)
        for k in range(int(w // 90)):
            wx = x + 40 + k * 86; wy = 860 - h + 80 + (k % 2) * 70
            poly(c, [(wx, wy + 46), (wx + 20, wy), (wx + 40, wy + 46)], '#2A1E1E', LW * .5)
        if r.random() < .6: arch_door(c, x + w * .45, 860, 70, 130, '#4A2E1E', '#7A5A3A', LW * .8)
    palm(c, 400, 900, 1.0, 30); palm(c, 1130, 900, .9, -30); palm(c, 1900, 900, 1.2, -40)
    c.drawRect(skia.Rect(-900, 900, W + 900, 940), fp((0, 0, 0), 18)); sand_marks(c, 930, 1070, 5, shade(mud, .75), 40)
    for (x, y) in ((560, 940), (1460, 950)): rect(c, x - 34, y - 42, x + 34, y, '#8A5A32', LW * .8, r=8)
    for x in (300, 1050, 1700): lantern(c, x, 780, .9)
    return dict(floor=1010, ambient=amb(time, '#5E6CB8'), lights=[('pool', 1500, 280, 800, .55), ('oval', 960, 1010, 900, 150, .7)] + [('pool', x, 780, 220, .9) for x in (300, 1050, 1700)] if time == 'night' else [],
                bulbs=[(x, 790, 130, '#FFD98A', 90) for x in (300, 1050, 1700)] if time == 'night' else [], spots=[(520, 1010), (960, 1010), (1400, 1010)])


def set_souq(c, o):
    time = o.get('time', 'day'); wall = pick(time, '#4A4278', '#B07A70', '#D9B888', '#B08C8A')
    c.drawRect(skia.Rect(-900, -600, W + 900, 860), fp(wall))
    for rr in range(11):
        for cc in range(30): bx = -100 + cc * 110 + (rr % 2) * 55; c.drawLine(bx, rr * 80 - 40, bx + 110, rr * 80 - 40, ink(2.5, shade(wall, .82), 140))
    for i in range(7):  # arches
        arch_door(c, 160 + i * 270, 800, 190, 520, pick(time, '#1E1A40', '#4A2E2E', '#6A4A30', '#4A3636'), '#8A6A44', LW * .9)
    cols = ['#C8242C', '#E8B84A', '#2F6B9A', '#3E9A56', '#C8242C', '#E8B84A', '#2F6B9A', '#3E9A56']
    for i in range(9): poly(c, [(i * 240 - 120, 120), (i * 240 + 120, 120), (i * 240 + 150, 210), (i * 240 - 150, 210)], cols[i % 8], LW * .8)
    c.drawRect(skia.Rect(-900, 90, W + 900, 126), fp(INK))
    for i in range(7):
        x = 150 + i * 270; rug_c = ['#8A1F2A', '#2F4A8A', '#C9A04A'][i % 3]; rect(c, x - 70, 340, x + 70, 560, rug_c, LW * .8)
        for k in range(5): c.drawLine(x - 62, 360 + k * 40, x + 62, 360 + k * 40, ink(4, '#F2E8C6', 160))
    c.drawRect(skia.Rect(-900, 800, W + 900, H + 600), fp(pick(time, '#4A4A78', '#8A7A7A', '#B8A488', '#8A7C86'))); line(c, -900, 800, W + 900, 800, LW)
    for i in range(-6, 14): c.drawLine(i * 190, 800, i * 190 - 360 + 160, H + 400, ink(2.5, pick(time, '#363660', '#6A5A5E', '#988468')))
    for (x, w, h, col_) in ((260, 360, 160, '#8A5A32'), (1150, 420, 170, '#7A4E2A')):
        rect(c, x, 800 - h, x + w, 800, col_, LW); rect(c, x - 14, 800 - h - 26, x + w + 14, 800 - h, shade(col_, 1.2), LW * .8)
        for k in range(int(w // 70)):
            cx = x + 40 + k * 70; cc = ['#E8B84A', '#C8242C', '#FF9A3C', '#7FC84A', '#9A4A8A'][k % 5]; poly(c, [(cx - 26, 800 - h), (cx, 800 - h - 56), (cx + 26, 800 - h)], cc, LW * .6)
    lanterns = [(180, 280), (620, 330), (1080, 290), (1500, 340), (1780, 270)]
    for (x, y) in lanterns: lantern(c, x, y, 1.1)
    bl = [(x, y + 8, 160, '#FFD98A', 110) for (x, y) in lanterns] if time == 'night' else [(x, y + 8, 120, '#FFD98A', 40) for (x, y) in lanterns]
    lights = ([('pool', x, y, 380, .95) for (x, y) in lanterns] + [('oval', 960, 1010, 900, 150, .55)]) if time == 'night' else []
    return dict(floor=1024, ambient=amb(time, '#5A5890') if time != 'day' else '#F0E4D0', lights=lights, bulbs=bl, spots=[(520, 1024), (960, 1024), (1400, 1024)])


def set_cave(c, o):
    time = o.get('time', 'night'); r = random.Random(o.get('seed', 31)); bg = o.get('color', '#2A2438')
    c.drawRect(skia.Rect(-900, -700, W + 900, H + 700), sp(radial(960, 560, 1500, [hx(shade(bg, 1.3)), hx(bg), hx(shade(bg, .45))], [0, .55, 1])))
    for i in range(30): x = i * 70 - 200; h = r.uniform(80, 360); poly(c, [(x - 40, -100), (x + 40, -100), (x + r.uniform(-12, 12), h)], shade(bg, .75), LW * .8)
    for i in range(16): x = r.uniform(-100, W + 100); h = r.uniform(60, 220); poly(c, [(x - 50, 1000), (x + 50, 1000), (x, 1000 - h)], shade(bg, .65), LW * .8)
    c.drawRect(skia.Rect(-900, 900, W + 900, H + 600), fp(shade(bg, .8))); line(c, -900, 900, W + 900, 900, LW)
    crys = o.get('crystals', ['#6AE0FF', '#B58CFF', '#FF8CD8']); cb = []
    for i, (x, y) in enumerate(((240, 930), (1650, 940), (1480, 905), (460, 920))):
        if not free(o, x - 30, x + 90, True): continue
        cc = crys[i % len(crys)]
        for k in range(3): poly(c, [(x + k * 30 - 22, y), (x + k * 30, y - 130 + k * 18), (x + k * 30 + 22, y)], cc, LW * .8)
        cb.append((x + 30, y - 70, 240, cc, 70))
    tor = free(o, 960, 1060)
    if tor: torch(c, 1010, 800, 1.1)
    with keep(c, o, 600, 800, True): rocks(c, 700, 1030, 1.2, shade(bg, 1.3))
    return dict(floor=1020, ambient='#585C9A', lights=([('pool', 1010, 640, 640, .95)] if tor else []) + [('pool', 960, 700, 800, .45)] + [('pool', b[0], b[1], 260, .6) for b in cb], bulbs=cb + ([(1010, 640, 400, '#FFB45A', 90)] if tor else []), spots=[(520, 1020), (960, 1020), (1400, 1020)])


def set_space(c, o):
    time = o.get('time', 'night'); r = random.Random(o.get('seed', 17))
    c.drawRect(skia.Rect(-900, -700, W + 900, H + 700), sp(linear(0, 0, 0, 1080, [hx('#050716'), hx('#17103A'), hx('#2A1A4E')], [0, .7, 1])))
    for i in range(10): c.drawCircle(r.uniform(0, W), r.uniform(0, 700), r.uniform(60, 190), fp(r.choice(['#6A3A9A', '#2A5AA0', '#A03A7A']), 22))
    for (sx, sy, rr, ph) in STARS: c.drawCircle(sx, sy, rr * 1.15, fp('#FFFFFF', 190))
    px, py = o.get('planet_xy', (1380, 330)); circ(c, px, py, 190, o.get('planet', '#C9704A'), LW)
    c.save(); c.clipPath(skia.Path.Circle(px, py, 190), doAntiAlias=True)
    for i in range(5): c.drawRect(skia.Rect(px - 200, py - 150 + i * 70, px + 200, py - 120 + i * 70), fp(shade(o.get('planet', '#C9704A'), .85 + (i % 2) * .2), 190))
    c.drawCircle(px + 120, py + 100, 230, fp((0, 0, 0), 80)); c.restore()
    ring = skia.Path(); ring.addOval(skia.Rect(px - 320, py - 60, px + 320, py + 60)); c.drawPath(ring, ink(14, '#E8D4A0')); c.drawPath(ring, ink(5, INK))
    ex, ey = 360, 250; circ(c, ex, ey, 70, '#3E78C8', LW); c.drawCircle(ex - 18, ey - 14, 26, fp('#4EA85A')); c.drawCircle(ex + 24, ey + 20, 18, fp('#4EA85A'))
    gcol = '#8A8A9A'; c.drawRect(skia.Rect(-900, 880, W + 900, H + 600), sp(linear(0, 880, 0, 1080, [hx(shade(gcol, 1.15)), hx(shade(gcol, .6))]))); c.drawLine(-900, 880, W + 900, 880, ink(LW))
    for (x, y, rx, ry) in ((300, 960, 130, 26), (1100, 1010, 170, 30), (1650, 940, 110, 22), (700, 920, 80, 16)):
        oval(c, x - rx, y - ry, x + rx, y + ry, shade(gcol, .78), LW * .7); c.drawOval(skia.Rect(x - rx * .8, y - ry * .5, x + rx * .8, y + ry * .6), fp(shade(gcol, .62)))
    return dict(floor=1010, ambient='#6A6AA8', lights=[('pool', 960, 540, 1200, .75), ('oval', 960, 1010, 900, 150, .6)], bulbs=[], spots=[(520, 1010), (960, 1010), (1400, 1010)])


def set_battlefield(c, o):
    time = o.get('time', 'dusk'); sky(c, time, 760)
    sun_moon(c, time, 1400, 230, 70)
    cl = pick(time, '#1C2458', '#5A3E58', '#9A8A8A', '#6A5468'); r = random.Random(o.get('seed', 21))
    for i in range(7): cloud(c, 100 + i * 290, 160 + (i % 3) * 90, 1.6, cl, 235)
    blur_begin(c, 1.6); jag_ridge(c, 800, [(300, 200, 420), (1100, 160, 460), (1700, 240, 380)], pick(time, '#1E2860', '#5E4272', '#8A8AA0', '#6E5A88'), '#fff', None, 3, LW * .7); c.restore()
    ground(c, 800, pick(time, '#3A3A5E', '#7A5A52', '#A08860', '#7A6460'), bot=pick(time, '#262846', '#4A3238', '#7E6644'))
    for i in range(8):  # smoke columns
        x = 120 + i * 240 + r.uniform(-40, 40); p = skia.Path(); p.moveTo(x - 16, 800); p.quadTo(x - 60, 600, x - 20, 400); p.lineTo(x + 40, 400); p.quadTo(x + 40, 600, x + 22, 800); p.close(); c.drawPath(p, fp(pick(time, '#2E3470', '#6A4E68', '#A09A98'), 160))
    for i in range(10):
        x = 100 + i * 190 + r.uniform(-30, 30); y = 880 + r.uniform(0, 160); a = r.uniform(-.6, .6); c.save(); c.translate(x, y); c.rotate(a * 30); line(c, 0, 0, 0, -150, 8, INK); line(c, 0, 0, 0, -150, 4, '#7A5A3A'); poly(c, [(-9, -150), (0, -190), (9, -150)], '#B8BCC8', LW * .6); c.restore()
    for (x, y) in ((420, 950), (1300, 990), (1720, 930)): rocks(c, x, y, .9, pick(time, '#4A4A70', '#7A6A68', '#8A7C70'))
    fires = [(260, 930), (1560, 960)]
    for (x, y) in fires: torch(c, x, y, 1.1)
    banner(c, 760, 560, 90, 170, '#8A1F2A', 'crescent'); banner(c, 1100, 520, 90, 170, '#2F4A8A', 'sun')
    return dict(floor=1010, ambient=amb(time, '#5A4E90'), lights=[('pool', x, y - 100, 480, .8) for (x, y) in fires] + [('oval', 960, 1010, 900, 150, .6)], bulbs=[(x, y - 110, 300, '#FF9A3C', 80) for (x, y) in fires], spots=[(520, 1010), (960, 1010), (1400, 1010)])


SCENERY = dict(desert=set_desert, mountains=set_mountains, oasis=set_oasis, sea=set_sea, forest=set_forest, ancient=set_ancient, castle=set_castle,
               hall=set_hall, village=set_village, souq=set_souq, cave=set_cave, space=set_space, battlefield=set_battlefield)
FLOORS = dict(desert=1010, mountains=1020, oasis=1030, sea=1010, forest=1020, ancient=1010, castle=1020, hall=1024, village=1010, souq=1024, cave=1020, space=1010, battlefield=1010)
# default time of day per set when the shot gives none
DEFAULT_TIME = dict(hall='night', cave='night', space='night', battlefield='dusk')
