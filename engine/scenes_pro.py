"""PRO 3.0 environments: alley, neighborhood, mall, bank, prison, warehouse, train_station, port, snow, abandoned, highway, park.
Same contract as sets.py / scenes_modern.py (draw the cached background, return floor / ambient / lights / bulbs / spots) and built from the PRO icon library,
so every place has layered buildings, windows, doors, shop signs, lamp posts, trees, parked cars, pavement and furniture.
Options: time (day|dusk|night|dawn), seed, text (sign wording)."""
import math, random
import skia
from .kit import *
from .sets import sky, stars, moon, sun, cloud, AMBIENT, block, far_city
from .scenes_modern import _info, room, ceiling_lamp, sign, chair, _road, street_lamp, car, _lit
from .scenery import pine, round_tree, rocks, ground, jag_ridge, sun_moon
from .props import ICONS
from .i18n import T


def ico(c, name, x, y, s=.5, flip=1):
    """Draw a library icon with its centre at (x, y); s=1 is ~300 px wide."""
    c.save(); c.translate(x, y); c.scale(s * flip, s); ICONS[name](c, 0.0, {}); c.restore()


def _ext(time, floor=1010, lamps=(), day=None):
    lights = [('pool', x, y, 360, .9) for (x, y) in lamps] if time in ('night', 'dusk') else []
    bulbs = [(x, y, 120, '#FFF0B4', 150) for (x, y) in lamps] if time in ('night', 'dusk') else []
    return dict(floor=floor, ambient=dict(night='#5A69B6', dusk=AMBIENT['dusk'], day=AMBIENT['day'], dawn=AMBIENT['dawn'])[time], lights=lights, bulbs=bulbs, spots=[(520, floor), (960, floor), (1400, floor)])


def _pave(c, y, time, h=80):
    pav, road = ('#444B70', '#30365A') if time == 'night' else ('#B8B2A8', '#8C8A90') if time == 'day' else ('#8A7E88', '#5A5260')
    c.drawRect(skia.Rect(-900, y, W + 900, y + h), fp(pav)); line(c, -900, y, W + 900, y, LW); line(c, -900, y + h, W + 900, y + h, LW)
    c.drawRect(skia.Rect(-900, y + h, W + 900, H + 600), fp(road))
    for i in range(-2, 14): c.drawRect(skia.Rect(i * 240, y + h + 130, i * 240 + 130, y + h + 144), fp('#EDEAD8', 200))


def _wall_texture(c, x0, y0, x1, y1, col, seed=3, rows=12):
    r = random.Random(seed); h = (y1 - y0) / rows
    for j in range(rows):
        for i in range(int((x1 - x0) / 70) + 2):
            xx = x0 + i * 70 - (35 if j % 2 else 0); c.drawRect(skia.Rect(max(xx, x0), y0 + j * h, min(xx + 66, x1), y0 + (j + 1) * h - 3), fp(shade(col, r.uniform(.9, 1.1))))


# ------------------------------------------------------------------ alley (old narrow lane)
def set_alley(c, o):
    time = o.get('time', 'dusk'); sky(c, time, 600)
    if time == 'night': stars(c)
    for sx, x0, x1 in ((1, -100, 560), (-1, 1360, 2020)):
        c.drawRect(skia.Rect(x0, -300, x1, 900), fp('#A8795A')); _wall_texture(c, x0, -300, x1, 900, '#A8795A', 5 if sx > 0 else 6, 16); c.drawRect(skia.Rect(x0, -300, x1, 900), ink(LW))
        for k in range(3):
            wx = (x0 + 90 + k * 160) if sx > 0 else (x1 - 150 - k * 160)
            if wx < x0 or wx + 80 > x1: continue
            for wy in (60, 330):
                rect(c, wx, wy, wx + 80, wy + 150, '#3A2A22', LW); rect(c, wx + 8, wy + 8, wx + 72, wy + 142, '#F6DE96' if time == 'night' and (k + wy) % 3 else '#6A8AA8', LW * .5); line(c, wx + 40, wy + 8, wx + 40, wy + 142, LW * .5)
                rect(c, wx - 12, wy + 150, wx + 92, wy + 166, '#7A4A30', LW * .7)
    line(c, 560, 150, 1360, 190, 5); line(c, 560, 280, 1360, 250, 5)
    for i, col in enumerate(('#C8242C', '#F4EFE2', '#4F7AC8', '#F2C14E', '#4FA86A')): P = [(640 + i * 130, 170 + i * 3), (700 + i * 130, 170 + i * 3), (690 + i * 130, 260), (650 + i * 130, 260)]; poly(c, P, col, LW * .6)
    c.drawRect(skia.Rect(-900, 880, W + 900, H + 600), fp('#7A6A5E')); line(c, -900, 880, W + 900, 880, LW); r = random.Random(11)
    for row in range(8):
        yy = 890 + row * 30 + row * row * 1.6
        for kx in range(-6, 34): xx = kx * 90 + (row % 2) * 45; c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(xx, yy, xx + 80, yy + 22 + row * 2), 9, 9), fp(shade('#7A6A5E', r.uniform(.9, 1.15))))
    ico(c, 'door', 220, 780, .5); ico(c, 'lamp', 1500, 760, .7); rect(c, 820, 800, 960, 880, '#8A5A32', LW); rect(c, 900, 740, 1010, 800, '#B07A4A', LW); ico(c, 'cat', 1180, 830, .35)
    return _ext(time, 1010, [(1500, 620)])


# ------------------------------------------------------------------ neighborhood
def set_neighborhood(c, o):
    time = o.get('time', 'day'); sky(c, time, 700)
    if time == 'night': stars(c); moon(c, 1560, 150, 34)
    else: sun(c, 1520, 150); cloud(c, 460, 200, 1.1, '#FFFFFF', 230)
    c.drawRect(skia.Rect(-900, 640, W + 900, 860), fp('#6CBF6A' if time == 'day' else '#3A5A5A')); line(c, -900, 640, W + 900, 640, LW)
    cols = ['#E8D8B8', '#D8B8A8', '#B8D0E0', '#E8C8A0', '#C8D8B8']
    for i in range(5):
        x = 140 + i * 400; ico(c, 'house_pro', x, 560, 1.02)
        ico(c, 'pine' if i % 2 else 'bush', x + 190, 640, .8 if i % 2 else .6)
    for x in range(-100, 2100, 60): line(c, x, 800, x, 850, LW * .6);
    line(c, -100, 810, 2100, 810, LW * .8)
    _pave(c, 860, time, 70); ico(c, 'car_sedan', 420, 1010, .55); ico(c, 'streetlamp', 700, 820, 1.1); ico(c, 'streetlamp', 1500, 820, 1.1)
    return _ext(time, 1010, [(700, 640), (1500, 640)])


# ------------------------------------------------------------------ mall
def set_mall(c, o):
    time = o.get('time', 'day'); room(c, '#EDE6DC', '#D8D0C8', 800, base='#C8BFB4')
    c.drawRect(skia.Rect(-900, -600, W + 900, 80), fp('#CFE6F4')); [line(c, i * 200, -600, i * 200 - 60, 80, 6) for i in range(-4, 14)]
    for i, (col, nm) in enumerate((('#C8242C', T('shop')), ('#2F6ACB', 'MART'), ('#4FA86A', 'CAFE'), ('#E8761E', 'GAMES'))):
        x = 60 + i * 470
        if not free(o, x - 10, x + 410): continue
        rect(c, x, 330, x + 400, 790, '#F8F4EC', LW); rect(c, x + 14, 420, x + 386, 780, '#BFE3F2', LW * .6)
        poly(c, [(x - 10, 330), (x + 410, 330), (x + 390, 410), (x + 10, 410)], col, LW); label(c, nm, x + 200, 392, 56, '#FFFFFF', align='center', stroke=6)
        ico(c, ('suitcase', 'monitor', 'cup', 'gift_box')[i], x + 200, 620, .75)
    for x in (340, 1280):
        with keep(c, o, x - 80, x + 80, True): ico(c, 'bush', x, 760, .5)
    for x in (780, 1600):
        if not free(o, x - 6, x + 146, True): continue
        rect(c, x, 760, x + 140, 800, '#8A5A32', LW); rect(c, x - 6, 726, x + 146, 744, '#B07A4A', LW)
    ceiling_lamp(c, 480, 40, 220); ceiling_lamp(c, 1440, 40, 220)
    return _info(time, [('pool', 480, 480, 600, .7), ('pool', 1440, 480, 600, .7)], floor=1024)


# ------------------------------------------------------------------ bank interior
def set_bank(c, o):
    time = o.get('time', 'day'); room(c, '#E4DCC8', '#C8BFA8', 800, base='#B8AE98'); c.drawRect(skia.Rect(-900, 760, W + 900, 800), fp('#B8AE98'))
    for x in (150, 700, 1220, 1770): rect(c, x - 40, -200, x + 40, 800, '#F2EEE4', LW); rect(c, x - 54, 740, x + 54, 800, '#D8D0C0', LW * .7); rect(c, x - 54, -210, x + 54, -170, '#D8D0C0', LW * .7)
    vault = keep(c, o, 820, 1100); vault.__enter__(); rect(c, 820, 280, 1100, 760, '#8A8E9A', LW); Cc = circ; Cc(c, 960, 520, 112, '#6A6E7C', LW); Cc(c, 960, 520, 70, '#B8BCC8', LW); [line(c, 960 + 62 * math.cos(i * 1.047), 520 + 62 * math.sin(i * 1.047), 960 + 100 * math.cos(i * 1.047), 520 + 100 * math.sin(i * 1.047), 8, INK) for i in range(6)]
    vault.__exit__()
    sign(c, 960, 150, 400, 80, o.get('text', 'BANK'), '#1E3A6A', CREAM, 60)
    counter = free(o, 1240, 1780, True)
    if counter: rect(c, 1240, 600, 1780, 800, '#8A5A32', LW); rect(c, 1240, 580, 1780, 610, '#B07A4A', LW); rect(c, 1280, 400, 1740, 590, (200, 230, 250), LW * .8); [line(c, 1280 + i * 115, 400, 1280 + i * 115, 590, LW * .6) for i in range(1, 4)]
    for x in (220, 400):
        if free(o, x - 10, x + 150, True): line(c, x, 800, x, 700, LW * 1.4); line(c, x, 720, x + 140, 720, LW)
    ceiling_lamp(c, 960, 40, 300); ceiling_lamp(c, 480, 40, 200); ceiling_lamp(c, 1440, 40, 200)
    return _info(time, [('pool', 960, 460, 700, .7)] + ([('pool', 1500, 500, 420, .5)] if counter else []), floor=1024)


# ------------------------------------------------------------------ prison
def set_prison(c, o):
    time = o.get('time', 'night'); room(c, '#7C8290', '#5A5E6A', 790, plank=False, base='#6A6E7A'); _wall_texture(c, -100, -100, 2100, 770, '#7C8290', 9, 14)
    for i in range(4):
        x = 80 + i * 470
        if not free(o, x, x + 340): continue
        rect(c, x, 260, x + 340, 780, '#2A2E3A', LW)
        for k in range(8): line(c, x + 20 + k * 43, 260, x + 20 + k * 43, 780, 9); line(c, x + 20 + k * 43, 260, x + 20 + k * 43, 780, 4, '#9AA0B0')
        line(c, x, 420, x + 340, 420, 9); line(c, x, 420, x + 340, 420, 4, '#9AA0B0'); rect(c, x + 60, 640, x + 280, 740, '#8A6A4A', LW * .8); rect(c, x + 60, 610, x + 280, 650, '#E8E4D6', LW * .7)
        rect(c, x + 130, 120, x + 210, 190, '#EDEAD8', LW * .7); label(c, str(101 + i), x + 170, 172, 46, INK, align='center', skew=0)
    for x in (340, 810, 1280, 1750): c.drawRect(skia.Rect(x - 18, 40, x + 18, 70), fp('#FFF0B4')); rect(c, x - 40, 30, x + 40, 44, '#3A3A44', LW * .6)
    return _info(time, [('pool', 340, 400, 520, .55), ('pool', 1280, 400, 520, .55), ('oval', 960, 1000, 900, 110, .5)], bulbs=[(340, 60, 120, '#FFF0B4', 80), (1280, 60, 120, '#FFF0B4', 80)], floor=1010, day='#B8BCD0')


# ------------------------------------------------------------------ warehouse
def set_warehouse(c, o):
    time = o.get('time', 'day'); room(c, '#9AA0AE', '#6A6E7A', 800, plank=False, base='#7A808E'); _wall_texture(c, -100, -100, 2100, 780, '#9AA0AE', 4, 10)
    for x in (200, 960, 1720): line(c, x, -200, x, 800, 14); line(c, x - 240, -200, x, 40, 10)
    with keep(c, o, 740, 1180):   # roller shutter
        rect(c, 740, 300, 1180, 790, '#7A808E', LW)
        for i in range(14): c.drawLine(740, 316 + i * 34, 1180, 316 + i * 34, ink(5, '#B8BCC8'))
    for (x, w) in ((40, 560), (1330, 560)):
        if not free(o, x, x + w, True): continue
        for lv in range(3):
            y = 340 + lv * 150; rect(c, x, y + 120, x + w, y + 136, '#E8761E', LW); [rect(c, x + 14 + k * 100, y + 20, x + 100 + k * 100, y + 120, '#C9A06A' if (k + lv) % 2 else '#B88850', LW * .8) for k in range(w // 100 - 1)]
        rect(c, x, 330, x + 14, 800, '#2F6ACB', LW); rect(c, x + w - 14, 330, x + w, 800, '#2F6ACB', LW)
    for x in (680, 1250):
        if free(o, x, x + 110, True): rect(c, x, 700, x + 110, 800, '#B88850', LW); rect(c, x + 8, 640, x + 100, 700, '#C9A06A', LW)
    ceiling_lamp(c, 480, 40, 220); ceiling_lamp(c, 1440, 40, 220)
    return _info(time, [('pool', 480, 500, 600, .6), ('pool', 1440, 500, 600, .6)], floor=1030)


# ------------------------------------------------------------------ train station
def set_train_station(c, o):
    time = o.get('time', 'day'); sky(c, time, 600)
    if time == 'night': stars(c)
    far = o.get('time', 'day'); blur_begin(c, 2.0); far_city(c, 560, time, 9); c.restore()
    c.drawRect(skia.Rect(-900, 640, W + 900, 720), fp('#6A6A74')); line(c, -900, 640, W + 900, 640, LW)
    ico(c, 'train', 760, 520, 2.2)
    for x in range(-2, 22): line(c, x * 130, 720, x * 130 - 60, 760, LW * .6);
    c.drawRect(skia.Rect(-900, 720, W + 900, 780), fp('#7A5A3E')); line(c, -900, 735, W + 900, 735, LW * 1.4); line(c, -900, 765, W + 900, 765, LW * 1.4)
    c.drawRect(skia.Rect(-900, 780, W + 900, H + 600), fp('#C9C4B8')); line(c, -900, 780, W + 900, 780, LW); c.drawRect(skia.Rect(-900, 790, W + 900, 810), fp('#F2C14E'))
    c.drawRect(skia.Rect(-900, -300, W + 900, 80), fp('#5A6A7A')); [line(c, i * 260, -300, i * 260 + 100, 80, 14) for i in range(-3, 10)]; c.drawRect(skia.Rect(-900, 60, W + 900, 92), fp('#3A4250')); line(c, -900, 92, W + 900, 92, LW)
    for x in (260, 1000, 1740): line(c, x, 92, x, 780, 20); line(c, x, 92, x, 780, 10, '#8A8E9A')
    rect(c, 860, 150, 1060, 250, '#1E1C24', LW); Cc = circ; Cc(c, 960, 200, 44, '#F4EFE2', LW); line(c, 960, 200, 960, 172, 5); line(c, 960, 200, 982, 210, 5)
    for x in (500, 1400):
        if not free(o, x, x + 240, True): continue
        rect(c, x, 880, x + 240, 910, '#8A5A32', LW); rect(c, x, 850, x + 240, 866, '#B07A4A', LW); line(c, x + 20, 910, x + 20, 950, LW); line(c, x + 220, 910, x + 220, 950, LW)
    return _info(time, [('pool', 960, 300, 700, .6), ('pool', 300, 300, 400, .4), ('pool', 1650, 300, 400, .4)], bulbs=[(960, 100, 150, '#FFF0B4', 60)], floor=1040)


# ------------------------------------------------------------------ port / harbour
def set_port(c, o):
    time = o.get('time', 'day'); sky(c, time, 560)
    if time == 'night': stars(c); moon(c, 1500, 150, 34)
    else: sun(c, 1500, 140); cloud(c, 600, 200, 1.1, '#FFFFFF', 230)
    c.drawRect(skia.Rect(-900, 500, W + 900, 780), fp('#3E86B8' if time != 'night' else '#1E3A6A')); line(c, -900, 500, W + 900, 500, LW)
    for i in range(8): c.drawLine(i * 280 - 100, 540 + (i % 3) * 40, i * 280 + 60, 540 + (i % 3) * 40, ink(4, '#BFE3F7'))
    if o.get('ship', True):   # PRO 3.2: detailed ship moored at the quay (ship:false = empty harbour)
        c.save(); c.translate(o.get('ship_x', 620), 430); c.scale(1.3, 1.3); ICONS[o.get('ship_kind', 'container_ship_hd')](c, 0.0, {'water': False}); c.restore()
    ico(c, 'crane', 1500, 380, 1.4)
    c.drawRect(skia.Rect(-900, 780, W + 900, 880), fp('#8A8E9A')); line(c, -900, 780, W + 900, 780, LW)
    cols = ['#C8242C', '#2F6ACB', '#E8761E', '#4FA86A', '#F2C14E']
    for row in range(2):
        for i in range(6): x = 60 + i * 190 + row * 80; rect(c, x, 700 - row * 80, x + 170, 780 - row * 80, cols[(i + row * 2) % 5], LW); [line(c, x + 24 + k * 30, 706 - row * 80, x + 24 + k * 30, 776 - row * 80, 3, shade(cols[(i + row * 2) % 5], .7)) for k in range(5)]
    c.drawRect(skia.Rect(-900, 880, W + 900, H + 600), fp('#6A6E7A')); line(c, -900, 880, W + 900, 880, LW)
    for x in range(-2, 22): c.drawRect(skia.Rect(x * 200, 980, x * 200 + 110, 992), fp('#F2C14E', 200))
    return _ext(time, 1020)


# ------------------------------------------------------------------ snow
def set_snow(c, o):
    time = o.get('time', 'day'); sky(c, 'dusk' if time == 'dusk' else time, 560);
    if time == 'night': stars(c); moon(c, 1480, 140, 38)
    else: cloud(c, 500, 210, 1.2, '#FFFFFF', 220)
    jag_ridge(c, 560, [(200, 300, 300), (720, 360, 320), (1250, 320, 340), (1780, 380, 300)], '#8FA8C8', '#E8F0FA', snow='#FFFFFF', seed=4)
    c.drawRect(skia.Rect(-900, 560, W + 900, H + 600), fp('#EEF4FA')); line(c, -900, 560, W + 900, 560, LW)
    r = random.Random(3)
    for i in range(9): pine(c, 120 + i * 230 + r.randint(-40, 40), 640 + (i % 3) * 30, 220 + r.randint(0, 80), '#2F6A4A', snow=True)
    for k in range(14): x = r.uniform(0, 1920); y = r.uniform(700, 1050); c.drawOval(skia.Rect(x, y, x + r.uniform(80, 220), y + r.uniform(16, 30)), fp('#D6E4F2'))
    if o.get('snowman', True): ico(c, 'snowman', 1560, 900, 1.0)   # 4.28: "snowman": false for a war scene
    ico(c, 'rocks', 300, 820, .6)
    return _ext(time, 1030)


# ------------------------------------------------------------------ abandoned buildings
def set_abandoned(c, o):
    time = o.get('time', 'dusk'); sky(c, 'dusk' if time == 'day' else time, 700)
    if time == 'night': stars(c)
    r = random.Random(8)
    for (x, w, h, col) in ((-80, 520, 640, '#6A6258'), (500, 460, 520, '#7A7268'), (980, 520, 700, '#625A52'), (1480, 520, 560, '#756D63')):
        c.drawRect(skia.Rect(x, 780 - h, x + w, 780), fp(col)); _wall_texture(c, x, 780 - h, x + w, 780, col, x % 7, 12); c.drawRect(skia.Rect(x, 780 - h, x + w, 780), ink(LW))
        for i in range(w // 110):
            for j in range(h // 150):
                wx = x + 30 + i * 110; wy = 780 - h + 30 + j * 150
                rect(c, wx, wy, wx + 70, wy + 100, '#1A1A22', LW * .7)
                if r.random() < .5: line(c, wx, wy, wx + 70, wy + 100, 4, '#4A4A52'); line(c, wx + 70, wy, wx + 30, wy + 60, 4, '#4A4A52')
        for k in range(5): p = skia.Path(); p.moveTo(x + r.uniform(20, w - 20), 780 - h + 10); p.lineTo(x + r.uniform(20, w - 20), 780 - r.uniform(60, h)); c.drawPath(p, ink(3, '#2A2620'))
    c.drawRect(skia.Rect(-900, 780, W + 900, H + 600), fp('#5A544C')); line(c, -900, 780, W + 900, 780, LW)
    for k in range(16): x = r.uniform(-50, 1950); y = r.uniform(800, 1040); c.drawPath(skia.Path.Polygon([(x, y), (x + 40, y - 20), (x + 90, y + 6), (x + 60, y + 24)], True), fp(shade('#5A544C', r.uniform(.7, 1.2))))
    p = skia.Path(); p.moveTo(1740, 900); p.cubicTo(1730, 760, 1700, 700, 1660, 640); c.drawPath(p, ink(10, '#2A2620')); [line(c, 1700, 720 - k * 16, 1740 + k * 10, 680 - k * 24, 5, '#2A2620') for k in range(3)]
    ico(c, 'traffic_cone', 300, 960, .4); ico(c, 'car_old', 1100, 960, .55, -1)
    return _ext(time, 1020)


# ------------------------------------------------------------------ highway
def set_highway(c, o):
    time = o.get('time', 'day'); sky(c, time, 600)
    if time == 'night': stars(c); moon(c, 1500, 140, 34)
    else: sun(c, 1500, 150); cloud(c, 600, 200, 1.1, '#FFFFFF', 230)
    jag_ridge(c, 540, [(300, 260, 320), (900, 300, 320), (1500, 280, 340)], '#7A94B8', '#B8CCE0', seed=2)
    c.drawRect(skia.Rect(-900, 540, W + 900, 700), fp('#6CBF6A' if time == 'day' else '#3A5A5A')); line(c, -900, 540, W + 900, 540, LW)
    col = dict(day='#5A5F6C', dusk='#4A4458', night='#262A3A', dawn='#4F5062')[time]; c.drawRect(skia.Rect(-900, 700, W + 900, H + 600), fp(col)); line(c, -900, 700, W + 900, 700, LW)
    for k in range(-2, 18): c.drawRect(skia.Rect(k * 240, 900, k * 240 + 130, 920), fp('#EDEAD8', 220))
    c.drawRect(skia.Rect(-900, 1040, W + 900, 1060), fp('#F2C14E')); c.drawRect(skia.Rect(-900, 760, W + 900, 776), fp('#EDEAD8'))
    ico(c, 'sign_post', 300, 600, 1.2); ico(c, 'pine', 1100, 620, .8); ico(c, 'pine', 1700, 610, .7)
    ico(c, 'car_sedan', 700, 820, .5); ico(c, 'truck_box', 1400, 830, .55)
    return _ext(time, 1010, [(300, 500)])


# ------------------------------------------------------------------ park
def set_park(c, o):
    time = o.get('time', 'day'); sky(c, time, 640)
    if time == 'night': stars(c); moon(c, 1500, 140, 34)
    else: sun(c, 1520, 150); cloud(c, 420, 190, 1.2, '#FFFFFF', 230); cloud(c, 1100, 260, .9, '#FFFFFF', 215)
    c.drawRect(skia.Rect(-900, 600, W + 900, H + 600), fp('#6CBF6A' if time == 'day' else '#2E5A4A')); line(c, -900, 600, W + 900, 600, LW)
    for i, x in enumerate((140, 560, 1180, 1620)): round_tree(c, x, 760 + (i % 2) * 40, 420 - (i % 2) * 60)
    p = skia.Path(); p.moveTo(700, 1080); p.cubicTo(860, 900, 1100, 840, 1180, 640); p.lineTo(1260, 640); p.cubicTo(1260, 860, 1200, 940, 1100, 1080); p.close(); c.drawPath(p, fp('#D8C8A0')); c.drawPath(p, ink(LW * .7))
    ico(c, 'lake', 380, 880, 1.0); ico(c, 'flower', 1500, 880, .5); ico(c, 'flower', 1640, 920, .4); ico(c, 'sunflower', 1780, 880, .5)
    rect(c, 1300, 800, 1560, 830, '#8A5A32', LW); rect(c, 1300, 760, 1560, 780, '#B07A4A', LW); line(c, 1320, 830, 1320, 870, LW); line(c, 1540, 830, 1540, 870, LW); ico(c, 'streetlamp', 1160, 780, .9)
    ico(c, 'duck', 360, 880, .25)
    return _ext(time, 1020, [(1160, 620)])


PRO_SETS = dict(alley=set_alley, neighborhood=set_neighborhood, mall=set_mall, bank=set_bank, prison=set_prison, warehouse=set_warehouse, train_station=set_train_station, port=set_port,
                snow=set_snow, abandoned=set_abandoned, highway=set_highway, park=set_park)
PRO_FLOORS = dict(alley=1010, neighborhood=1010, mall=1024, bank=1024, prison=1010, warehouse=1030, train_station=1040, port=1020, snow=1030, abandoned=1020, highway=1010, park=1020)
PRO_TIME = dict(alley='dusk', prison='night', abandoned='dusk')   # default time of day; everything else is 'day'
INDOOR = ('mall', 'bank', 'prison', 'warehouse', 'train_station')
