"""Modern places: hospital, court, police_station, airport, kitchen, classroom, lab, newsroom, factory, construction,
and three city looks: city_modern, city_old, city_gulf.

Same contract as engine/sets.py and engine/scenery.py: each set draws a cached background and returns
floor / ambient / lights / bulbs / spots. All are generic (no real logos, flags or agency marks).
Options (all optional): time (day|dusk|night|dawn), seed, wall (hex), text (sign wording).
Indoor sets default to 'day' (the lights are on); construction and the cities are outdoor and default to 'day' too.
"""
import math, random
import skia
from .kit import *
from .sets import sky, stars, moon, sun, cloud, AMBIENT, window, wall_clock, plant, far_city
from .i18n import T, STR

STR["ar"].update(hospital="مستشفى", court="المحكمة", police="الشرطة", departures="المغادرة", arrivals="الوصول", gate="بوابة", kitchen="المطبخ",
                 live="مباشر", news="الأخبار", lab="المختبر", exit="مخرج", danger="خطر", school="الفصل الأول", flight="رحلة", on_time="في الموعد",
                 wanted="مطلوب", exit_sign="خروج", site="موقع بناء", factory="المصنع", reception="الاستقبال")
STR["en"].update(hospital="HOSPITAL", court="COURT", police="POLICE", departures="DEPARTURES", arrivals="ARRIVALS", gate="Gate", kitchen="KITCHEN",
                 live="LIVE", news="NEWS", lab="LAB", exit="EXIT", danger="DANGER", school="Class 1", flight="Flight", on_time="On time",
                 wanted="WANTED", exit_sign="EXIT", site="CONSTRUCTION SITE", factory="FACTORY", reception="RECEPTION")


def _lit(time, day='#F2EEE8'):
    return dict(day=day, dawn='#E6D8DC', dusk='#D2BCC8', night='#8A90C0').get(time, day)


def _info(time, lights, bulbs=(), floor=1024, spots=((520, 1024), (960, 1024), (1400, 1024)), day='#F2EEE8'):
    return dict(floor=floor, ambient=_lit(time, day), lights=list(lights), bulbs=list(bulbs), spots=list(spots))


def room(c, wall, floor, fy=800, stripe=None, plank=True, base=None):
    c.drawRect(skia.Rect(-900, -600, W + 900, fy), fp(wall))
    if stripe:
        for i in range(-14, 48): c.drawLine(i * 62, -600, i * 62, fy, ink(8, stripe))
    c.drawRect(skia.Rect(-900, fy - 26, W + 900, fy), fp(base or shade(wall, .82))); line(c, -900, fy - 26, W + 900, fy - 26, LW * .6)
    c.drawRect(skia.Rect(-900, fy, W + 900, H + 600), fp(floor)); line(c, -900, fy, W + 900, fy, LW)
    for i in range(1, 9): c.drawLine(-900, fy + i * i * 6, W + 900, fy + i * i * 6, ink(3, shade(floor, .84)))
    if plank:
        for i in range(-6, 14): c.drawLine(i * 190, fy, i * 190 - 200, H + 400, ink(2.5, shade(floor, .84)))


def ceiling_lamp(c, x, y=40, w=240):
    line(c, x, -200, x, y, 6); rect(c, x - w / 2, y, x + w / 2, y + 26, '#E8E4D6', LW * .8, r=8); c.drawRect(skia.Rect(x - w / 2 + 14, y + 26, x + w / 2 - 14, y + 34), fp('#FFF6C8'))
    c.drawPath(skia.Path.Polygon([(x - w / 2 + 10, y + 34), (x + w / 2 - 10, y + 34), (x + w / 2 + 70, 800), (x - w / 2 - 70, 800)], True), fp('#FFF6C8', 22))


def sign(c, x, y, w, h, text, col='#2F6B45', fg=CREAM, size=54):
    rect(c, x - w / 2, y - h / 2, x + w / 2, y + h / 2, col, LW, r=10)
    label(c, text, x, y + size * .34, fit_size(text, size, w - 40), fg, align='center', skew=-.08)


def chair(c, x, y, col='#3A5A8A', s=1.0):
    rect(c, x - 34 * s, y - 70 * s, x + 34 * s, y - 20 * s, col, LW * .7, r=8); rect(c, x - 34 * s, y - 130 * s, x + 34 * s, y - 80 * s, col, LW * .7, r=8)
    line(c, x - 24 * s, y - 20 * s, x - 28 * s, y + 40 * s, LW * .8); line(c, x + 24 * s, y - 20 * s, x + 28 * s, y + 40 * s, LW * .8)


# ---------------------------------------------------------------- hospital
def set_hospital(c, o):
    time = o.get('time', 'day'); wall = o.get('wall', '#CFE8E6')
    room(c, wall, '#B9C6CC', 800, plank=False, base='#8FB8B6')
    for i in range(-3, 16): c.drawLine(i * 140, 800, i * 140, H + 600, ink(2.5, '#9DAAB0'))
    c.drawRect(skia.Rect(-900, 700, W + 900, 724), fp('#6FA8A4')); line(c, -900, 700, W + 900, 700, LW * .6)
    with keep(c, o, 120, 620): window(c, 120, 140, 620, 560, time, frame='#E8EEF0', seed=o.get('seed', 8), curtains='#6FA8A4')
    sign(c, 1000, 210, 340, 110, o.get('text', T('hospital')), '#FFFFFF', '#2F8F6F', 64)
    rect(c, 836, 170, 896, 250, '#2F8F6F', LW * .6); rect(c, 856, 150, 876, 270, '#2F8F6F', 0); c.drawRect(skia.Rect(842, 200, 890, 220), fp('#FFFFFF')); c.drawRect(skia.Rect(856, 178, 876, 242), fp('#FFFFFF'))
    bed = free(o, 1050, 1600, True)
    with keep(c, o, 1050, 1600, True):   # bed
        rect(c, 1090, 620, 1560, 780, '#E8EEF2', LW, r=10); rect(c, 1090, 700, 1560, 790, '#7FB4D8', LW, r=10); rect(c, 1100, 560, 1230, 660, '#F6F6F6', LW, r=22)
        rect(c, 1070, 540, 1090, 840, '#9AA4AC', LW * .7); rect(c, 1560, 600, 1580, 840, '#9AA4AC', LW * .7)
        for x_ in (1090, 1560): circ(c, x_, 850, 18, '#4A4A54', LW * .7)
    with keep(c, o, 860, 980, True):   # iv stand (its line runs to the bed)
        line(c, 920, 330, 920, 840, 10); line(c, 880, 330, 960, 330, 8); rect(c, 888, 350, 952, 450, '#D8ECF6', LW * .8, r=14); c.drawRect(skia.Rect(896, 396, 944, 442), fp('#8FD0F0'))
        if bed: line(c, 920, 450, 1090, 640, 4, '#6A8AA0')
        for x_ in (880, 960): circ(c, x_, 850, 14, '#4A4A54', LW * .6)
    with keep(c, o, 1400, 1700):   # monitor
        rect(c, 1400, 280, 1700, 470, '#2A2E3A', LW, r=12); rect(c, 1416, 296, 1684, 454, '#0E2A22', LW * .6)
        pts = [(1430 + i * 14, 380 - (46 if i % 12 == 4 else -30 if i % 12 == 5 else 0) + (6 if i % 3 == 0 else 0)) for i in range(0, 19)]
        c.drawPath(skia.Path.Polygon(pts, False), ink(5, '#5FE08A')); label(c, '72', 1640, 340, 54, '#5FE08A', align='center', skew=0)
    with keep(c, o, 20, 120, True): plant(c, 70, 1020, .8)
    return _info(time, [('pool', 700, 300, 800, .5), ('pool', 1380, 420, 700, .45), ('oval', 960, 1020, 900, 150, .5)])


# ---------------------------------------------------------------- court
def set_court(c, o):
    time = o.get('time', 'day'); wood = '#7A4E2E'
    room(c, '#6E4A32', '#5A3A24', 800, base='#4A2E1C')
    for i in range(-3, 16): rect(c, i * 180 + 20, 120, i * 180 + 160, 740, '#7E563A', LW * .6)
    for i in range(-3, 16): c.drawLine(i * 180 + 90, 120, i * 180 + 90, 740, ink(3, '#5E3C26'))
    # scales of justice (generic emblem)
    cx = 960; circ(c, cx, 250, 14, '#E8B84A', LW * .7); line(c, cx, 250, cx, 420, 10, INK); line(c, cx, 250, cx, 420, 5, '#E8B84A'); line(c, cx - 150, 280, cx + 150, 280, 8, INK)
    for sx in (-1, 1):
        line(c, cx + sx * 150, 280, cx + sx * 150, 360, 4); c.drawPath(skia.Path.Polygon([(cx + sx * 150 - 56, 360), (cx + sx * 150 + 56, 360), (cx + sx * 150 + 40, 392), (cx + sx * 150 - 40, 392)], True), fp('#E8B84A')); c.drawPath(skia.Path.Polygon([(cx + sx * 150 - 56, 360), (cx + sx * 150 + 56, 360), (cx + sx * 150 + 40, 392), (cx + sx * 150 - 40, 392)], True), ink(LW * .7))
    # judge bench (centre, raised)
    with keep(c, o, 620, 1300, True):
        rect(c, 640, 520, 1280, 800, wood, LW, r=6); rect(c, 620, 490, 1300, 530, '#8E6040', LW); c.drawRect(skia.Rect(660, 560, 1260, 590), fp('#6A4228'))
        for i in range(5): rect(c, 676 + i * 120, 600, 756 + i * 120, 780, '#6A4228', LW * .6)
        rect(c, 920, 470, 1000, 494, '#C9A04A', LW * .6); circ(c, 1080, 478, 14, '#6A3A24', LW * .6); rect(c, 1060, 486, 1100, 492, '#6A3A24', 0)
    # witness stand right, clerk desk left
    with keep(c, o, 1400, 1760, True): rect(c, 1420, 580, 1740, 800, wood, LW); rect(c, 1400, 560, 1760, 596, '#8E6040', LW)
    with keep(c, o, 84, 476, True):
        rect(c, 100, 640, 460, 800, wood, LW); rect(c, 84, 620, 476, 650, '#8E6040', LW)
        for k in range(3): rect(c, 130 + k * 14, 600 - k * 8, 270 + k * 14, 618 - k * 8, '#F4F0E4', LW * .5)
    rect(c, 1500, 130, 1640, 210, '#F4F0E4', LW * .6); label(c, T('court'), 1570, 186, fit_size(T('court'), 40, 120), INK, align='center', skew=0)
    return _info(time, [('pool', 960, 300, 900, .5), ('pool', 960, 900, 900, .35)], [(960, 120, 340, '#FFD98A', 40)], day='#E8DCCC')


# ---------------------------------------------------------------- police station
def set_police_station(c, o):
    time = o.get('time', 'day')
    room(c, '#B8C2CE', '#7C8290', 800, base='#5E6676')
    c.drawRect(skia.Rect(-900, 460, W + 900, 520), fp('#27406E')); line(c, -900, 460, W + 900, 460, LW * .6); line(c, -900, 520, W + 900, 520, LW * .6)
    sign(c, 960, 180, 520, 120, o.get('text', T('police')), '#27406E', '#E8E8F0', 78)
    wall_clock(c, 1500, 220, 60)
    with keep(c, o, 140, 700):   # board with notes
        rect(c, 140, 160, 700, 440, '#B58A55', LW); rect(c, 160, 180, 680, 420, '#D8B27C', LW * .5)
        for i, (x_, y_, col) in enumerate(((190, 200, '#F6F0DA'), (330, 205, '#F6F0DA'), (480, 200, '#E8E0F4'), (210, 310, '#F6F0DA'), (400, 320, '#DDEEDB'), (550, 306, '#F6F0DA'))):
            rect(c, x_, y_, x_ + 110, y_ + 96, col, LW * .5); circ(c, x_ + 55, y_ + 10, 6, '#C8242C', LW * .3)
            circ(c, x_ + 55, y_ + 42, 16, '#B0B0B8', LW * .4); c.drawRect(skia.Rect(x_ + 30, y_ + 60, x_ + 80, y_ + 82), fp('#B0B0B8'))
        c.drawLine(250, 296, 380, 330, ink(4, '#C8242C', 200)); c.drawLine(380, 330, 520, 306, ink(4, '#C8242C', 200))
    with keep(c, o, 980, 1880, True):   # counter
        rect(c, 1000, 640, 1860, 800, '#4A5266', LW, r=6); rect(c, 980, 610, 1880, 644, '#8A93A6', LW); rect(c, 1040, 680, 1820, 760, '#3A4256', LW * .5)
        rect(c, 1300, 520, 1500, 612, '#2A2A34', LW * .8, r=6); rect(c, 1312, 532, 1488, 600, '#7FD0FF', LW * .5, r=4); c.drawRect(skia.Rect(1328, 548, 1440, 556), fp('#FFFFFF', 160)); c.drawRect(skia.Rect(1328, 568, 1400, 576), fp('#FFFFFF', 160))
    # door + bench
    with keep(c, o, 80, 340): rect(c, 80, 470, 340, 800, '#59627A', LW); rect(c, 120, 520, 300, 700, '#9FB7D2', LW * .6); circ(c, 300, 650, 10, '#D0A548', LW * .5)
    with keep(c, o, 520, 880, True): rect(c, 520, 700, 880, 740, '#8A5A3A', LW); rect(c, 540, 740, 570, 800, '#8A5A3A', LW * .6); rect(c, 830, 740, 860, 800, '#8A5A3A', LW * .6)
    circ(c, 960, 50, 0, '#FFFFFF', 0)
    return _info(time, [('pool', 700, 300, 800, .5), ('pool', 1400, 420, 700, .45), ('oval', 960, 1020, 900, 150, .5)], day='#EAEAF0')


# ---------------------------------------------------------------- airport
def set_airport(c, o):
    time = o.get('time', 'day')
    room(c, '#DCE2EA', '#A8B2C0', 780, plank=False, base='#8E9AAC')
    for i in range(-3, 16): c.drawLine(i * 200, 780, i * 200 - 100, H + 600, ink(2.5, '#8E9AAC'))
    # big glass wall + runway + plane
    gx0, gy0, gx1, gy1 = 120, 120, 1260, 700
    c.save(); c.clipRect(skia.Rect(gx0, gy0, gx1, gy1)); sky(c, time, gy1, gx0, gx1)
    if time == 'night': stars(c)
    elif time == 'day': sun(c, 1110, 230, 46); cloud(c, 420, 280, .8, '#FFFFFF', 230)
    c.drawRect(skia.Rect(gx0, 610, gx1, gy1), fp('#6A7280')); c.drawRect(skia.Rect(gx0, 598, gx1, 614), fp('#7FA860'))
    for i in range(10): c.drawRect(skia.Rect(gx0 + 30 + i * 120, 656, gx0 + 90 + i * 120, 664), fp('#F4F0E4'))
    if o.get('plane', True) is True:   # PRO 3.2: detailed airliner behind the glass (plane:"legacy" = old drawing, plane:false = empty runway)
        from .props import ICONS as _IC
        c.save(); c.translate(o.get('plane_x', 640), 520); c.scale(.95, .95); _IC[o.get('plane_kind', 'airliner_hd')](c, 0.0, {}); c.restore()
    elif o.get('plane') == 'legacy':
        pl = skia.Path(); pl.moveTo(300, 540); pl.cubicTo(300, 500, 380, 490, 760, 496); pl.cubicTo(900, 496, 980, 530, 1010, 556); pl.lineTo(300, 580); pl.close(); shape(c, pl, '#F6F6FA', LW)
        poly(c, [(300, 540), (250, 440), (300, 436), (390, 520)], '#2F6A9A', LW * .8); poly(c, [(560, 560), (700, 640), (740, 640), (660, 548)], '#D8DCE8', LW * .8); poly(c, [(520, 520), (640, 450), (680, 450), (640, 520)], '#D8DCE8', LW * .8)
        for i in range(9): circ(c, 420 + i * 52, 524, 7, '#7FB4D8', LW * .4)
    c.restore()
    for (a, b, cc, d) in ((gx0 - 18, gy0 - 18, gx1 + 18, gy0), (gx0 - 18, gy1, gx1 + 18, gy1 + 18), (gx0 - 18, gy0, gx0, gy1), (gx1, gy0, gx1 + 18, gy1), (690, gy0, 706, gy1)): rect(c, a, b, cc, d, '#8E9AAC', LW * .7)
    # departures board
    with keep(c, o, 1320, 1860):   # departures board
        rect(c, 1320, 120, 1860, 470, '#1A2030', LW, r=10); label(c, T('departures'), 1590, 176, fit_size(T('departures'), 46, 440), '#FFD54A', align='center', skew=0)
        for i, (code, gt) in enumerate((('TK 201', 'A1'), ('SV 114', 'B4'), ('EK 702', 'C2'), ('QR 530', 'A7'))):
            yy = 232 + i * 54; label(c, code, 1350, yy, 36, '#EDEDED', skew=0); label(c, gt, 1760, yy, 36, '#7FE08A', align='right', skew=0); c.drawLine(1340, yy + 14, 1840, yy + 14, ink(2, '#3A4256'))
    with keep(c, o, 1310, 1850, True):   # seats
        for i in range(5): rect(c, 1330 + i * 100, 770, 1420 + i * 100, 830, '#3A5A8A', LW * .7, r=8); rect(c, 1336 + i * 100, 720, 1414 + i * 100, 776, '#3A5A8A', LW * .7, r=8)
        rect(c, 1310, 830, 1850, 846, '#6A7488', LW * .7)
    with keep(c, o, 90, 640, True): rect(c, 90, 770, 640, 800, '#C9CED8', LW * .7); rect(c, 120, 800, 610, 860, '#7A8498', LW * .7)
    with keep(c, o, 700, 820, True):   # suitcase
        rect(c, 700, 840, 820, 980, '#C8242C', LW, r=10); rect(c, 740, 810, 780, 842, '#8E1A22', LW * .6); circ(c, 730, 996, 10, '#2A2A34', LW * .5); circ(c, 790, 996, 10, '#2A2A34', LW * .5)
    return _info(time, [('pool', 640, 400, 900, .5), ('pool', 1580, 300, 600, .5), ('oval', 960, 1020, 900, 150, .5)], day='#EEF0F6')


# ---------------------------------------------------------------- restaurant kitchen
def set_kitchen(c, o):
    time = o.get('time', 'day')
    room(c, '#EDEAE0', '#8A6A58', 800, plank=False, base='#B8B2A0')
    for r_ in range(0, 9):
        for k in range(-1, 30): c.drawRect(skia.Rect(k * 70 + (r_ % 2) * 35, r_ * 70 + 80, k * 70 + (r_ % 2) * 35 + 70, r_ * 70 + 150), fp('#F8F6EE', 0))
    for k in range(-1, 30): c.drawLine(k * 70, -600, k * 70, 800, ink(2.5, '#CFCABB'))
    for k in range(-1, 14): c.drawLine(-900, k * 70 + 10, W + 900, k * 70 + 10, ink(2.5, '#CFCABB'))
    # extractor hood + stove
    poly(c, [(300, 150), (860, 150), (960, 300), (200, 300)], '#B8BEC8', LW); rect(c, 520, -200, 640, 150, '#B8BEC8', LW)
    stove = free(o, 220, 970, True)
    with keep(c, o, 220, 970, True):   # stove, pot, flames, pan
        rect(c, 220, 540, 940, 800, '#9AA2AE', LW); rect(c, 220, 520, 940, 560, '#6A727E', LW)
        for x_ in (360, 580, 800): oval(c, x_ - 70, 500, x_ + 70, 530, '#2A2A34', LW * .7)
        rect(c, 330, 410, 470, 505, '#8A929E', LW, r=8); rect(c, 316, 400, 484, 416, '#6A727E', LW * .7); line(c, 470, 440, 520, 440, 8)
        for x_ in (580, 800):
            for dx in (-30, 0, 30): fl = skia.Path(); fl.moveTo(x_ + dx - 10, 506); fl.quadTo(x_ + dx - 14, 470, x_ + dx, 456); fl.quadTo(x_ + dx + 14, 470, x_ + dx + 10, 506); fl.close(); shape(c, fl, '#FF9A3C', LW * .5)
        oval(c, 730, 440, 880, 476, '#2A2A34', LW * .8); line(c, 880, 458, 970, 440, 10)
    # hanging utensils + shelf
    line(c, 1050, 160, 1750, 160, 8)
    for i, x_ in enumerate((1100, 1210, 1330, 1450, 1580, 1690)):
        line(c, x_, 160, x_, 220, 4)
        if i % 2 == 0: circ(c, x_, 270, 46, '#9AA2AE', LW * .8); circ(c, x_, 270, 24, '#6A727E', LW * .4)
        else: rect(c, x_ - 12, 220, x_ + 12, 360, '#B8BEC8', LW * .7, r=8); oval(c, x_ - 40, 330, x_ + 40, 392, '#B8BEC8', LW * .7)
    with keep(c, o, 1060, 1850):   # shelf with jars
        rect(c, 1060, 470, 1850, 500, '#8A5A3A', LW)
        for i, col in enumerate(('#C8242C', '#E8B84A', '#4E9A56', '#E8E0D0', '#5AB4E8', '#C8242C')): rect(c, 1090 + i * 120, 400, 1160 + i * 120, 470, col, LW * .7, r=6); rect(c, 1100 + i * 120, 384, 1150 + i * 120, 402, '#E8E8E8', LW * .5)
    with keep(c, o, 980, 1880, True):   # steel prep table
        rect(c, 1000, 660, 1860, 800, '#B8BEC8', LW); rect(c, 980, 630, 1880, 668, '#D8DCE4', LW)
        oval(c, 1180, 590, 1420, 640, '#F4F0E4', LW * .8); oval(c, 1230, 575, 1370, 600, '#E8503A', LW * .6)
        rect(c, 1560, 570, 1700, 630, '#8A5A3A', LW * .8, r=4); line(c, 1560, 600, 1500, 570, 8)
    sign(c, 700, 90, 300, 70, o.get('text', T('kitchen')), '#2A2A34', '#FFD54A', 46)
    return _info(time, [('pool', 580, 400, 700, .5), ('pool', 1400, 450, 800, .5), ('oval', 960, 1020, 900, 150, .5)], [(580, 470, 260, '#FF9A3C', 60)] if stove else [])


# ---------------------------------------------------------------- classroom
def set_classroom(c, o):
    time = o.get('time', 'day')
    room(c, '#E6DEC4', '#B08A5C', 800, base='#8A6A44')
    rect(c, 360, 150, 1560, 560, '#8A5A32', LW, r=8); rect(c, 384, 174, 1536, 536, '#2F5A48', LW * .7)
    label(c, o.get('text', '2 + 3 = 5' if True else ''), 960, 330, fit_size(o.get('text', '2 + 3 = 5'), 100, 1000), '#F2F2E8', align='center', skew=0)
    c.drawPath(skia.Path.Polygon([(470, 480), (700, 470), (900, 484)], False), ink(5, '#F2F2E8', 190)); rect(c, 380, 536, 1540, 552, '#8A5A32', LW * .6)
    rect(c, 1260, 520, 1300, 534, '#F2F2E8', LW * .4); rect(c, 1320, 520, 1350, 534, '#E8B84A', LW * .4)
    with keep(c, o, 1650, 1860): window(c, 1650, 150, 1860, 620, time, frame='#8A6A44', seed=o.get('seed', 3), curtains='#C8242C')
    wall_clock(c, 180, 240, 64)
    if free(o, 80, 300): rect(c, 80, 360, 300, 520, '#F4EFE2', LW * .8); c.drawPath(skia.Path.Polygon([(100, 500), (150, 430), (190, 480), (240, 410), (290, 500)], True), fp('#9DB7A6')); c.drawPath(skia.Path.Polygon([(100, 500), (150, 430), (190, 480), (240, 410), (290, 500)], True), ink(LW * .5))
    # teacher desk + desks
    with keep(c, o, 1360, 1780, True): rect(c, 1380, 660, 1760, 800, '#7A4E2E', LW); rect(c, 1360, 636, 1780, 666, '#9A6A40', LW); rect(c, 1500, 600, 1560, 640, '#C8242C', LW * .6); rect(c, 1580, 590, 1660, 638, '#F4EFE2', LW * .6)
    for k, x_ in enumerate((200, 560, 920)):
        if not free(o, x_, x_ + 260, True): continue
        rect(c, x_, 700, x_ + 260, 740, '#C79A62', LW); rect(c, x_ + 20, 740, x_ + 40, 840, '#6A5A4A', LW * .6); rect(c, x_ + 220, 740, x_ + 240, 840, '#6A5A4A', LW * .6)
        rect(c, x_ + 60, 640, x_ + 200, 700, '#F4EFE2', LW * .5) if k != 1 else rect(c, x_ + 70, 660, x_ + 190, 700, '#C8242C', LW * .5)
    return _info(time, [('pool', 960, 400, 900, .5), ('oval', 960, 1020, 900, 150, .5)], day='#F4EEDC')


# ---------------------------------------------------------------- laboratory
def set_lab(c, o):
    time = o.get('time', 'day')
    room(c, '#E4EEF2', '#A0AAB4', 800, plank=False, base='#8FA0AA')
    for i in range(-3, 16): c.drawLine(i * 140, 800, i * 140, H + 600, ink(2.5, '#8E98A2'))
    # wall shelves with flasks
    for sy in (260, 440) if free(o, 100, 760) else ():
        rect(c, 100, sy, 760, sy + 18, '#8A9AA4', LW * .8)
        for i, col in enumerate(('#7FD08A', '#E8B84A', '#E8503A', '#5AB4E8', '#B07AE0', '#7FD08A')):
            fx = 150 + i * 105
            poly(c, [(fx - 12, sy - 80), (fx - 12, sy - 40), (fx - 38, sy), (fx + 38, sy), (fx + 12, sy - 40), (fx + 12, sy - 80)], '#E8F6FF', LW * .7)
            poly(c, [(fx - 24, sy - 18), (fx + 24, sy - 18), (fx + 38, sy), (fx - 38, sy)], col, 0); c.drawLine(fx - 12, sy - 80, fx + 12, sy - 80, ink(LW * .7))
    sign(c, 1120, 190, 300, 90, o.get('text', T('lab')), '#FFFFFF', '#2F6A9A', 56)
    # hazard-style generic warning sign
    poly(c, [(1500, 130), (1590, 290), (1410, 290)], '#FFD54A', LW); label(c, '!', 1500, 262, 100, INK, align='center', skew=0)
    bench = keep(c, o, 120, 1020, True); bench.__enter__()   # left bench with microscope and beakers
    rect(c, 140, 640, 1000, 800, '#6A7A86', LW); rect(c, 120, 610, 1020, 646, '#D0D8DE', LW)
    # microscope
    rect(c, 700, 596, 800, 612, '#3A3A46', LW * .8); line(c, 780, 598, 780, 500, 20, INK); line(c, 780, 598, 780, 500, 10, '#3A3A46'); line(c, 770, 504, 720, 560, 28, INK); line(c, 770, 504, 720, 560, 18, '#E8E8F0'); rect(c, 700, 566, 740, 578, '#8A8A96', LW * .6)
    # beakers on bench
    for i, (x_, col) in enumerate(((220, '#7FD08A'), (330, '#E8503A'), (440, '#5AB4E8'), (550, '#E8B84A'))):
        rect(c, x_ - 34, 530, x_ + 34, 610, '#E8F6FF', LW * .7, r=8); rect(c, x_ - 34, 560 + (i % 2) * 14, x_ + 34, 610, col, 0, r=8)
        c.drawRect(skia.Rect(x_ - 30, 566 + (i % 2) * 14, x_ + 30, 606), fp(col)); c.drawRect(skia.Rect(x_ - 34, 530, x_ + 34, 610), ink(LW * .7))
    bench.__exit__()
    with keep(c, o, 1160, 1880, True):   # right: computer + fume cabinet on a bench
        rect(c, 1180, 560, 1860, 800, '#6A7A86', LW); rect(c, 1160, 534, 1880, 566, '#D0D8DE', LW)
        rect(c, 1260, 300, 1560, 534, '#2A2E3A', LW, r=10); rect(c, 1280, 320, 1540, 514, '#0E2A22', LW * .6)
        c.drawPath(skia.Path.Polygon([(1290, 470), (1340, 400), (1380, 450), (1440, 360), (1520, 440)], False), ink(5, '#5FE08A'))
        rect(c, 1620, 400, 1820, 534, '#E8F0F4', LW * .8, r=8); rect(c, 1640, 420, 1800, 514, '#BFE8F8', LW * .6)
    return _info(time, [('pool', 480, 400, 800, .5), ('pool', 1450, 400, 800, .5), ('oval', 960, 1020, 900, 150, .5)], day='#F0F4F8')


# ---------------------------------------------------------------- news studio
def set_newsroom(c, o):
    time = o.get('time', 'night')
    c.drawRect(skia.Rect(-900, -600, W + 900, 800), fp('#0E1A44')); c.drawRect(skia.Rect(-900, -600, W + 900, 800), sp(linear(0, -100, 0, 800, [hx('#16286A'), hx('#0A1236')])))
    for i in range(-6, 30): c.drawLine(i * 110, -600, i * 110 - 220, 800, ink(3, '#2A3E8A', 120))
    with keep(c, o, 140, 620):   # screen 1: world blob + the news banner under it
        rect(c, 140, 130, 620, 430, '#1B2A5A', LW, r=8)
        c.save(); c.clipRect(skia.Rect(160, 150, 600, 410)); c.drawRect(skia.Rect(160, 150, 600, 410), fp('#102A60'))
        for (cx_, cy_, r_) in ((300, 260, 70), (420, 300, 90), (510, 220, 50)): c.drawCircle(cx_, cy_, r_, fp('#2F6AB0'))
        c.restore()
        rect(c, 140, 450, 620, 500, '#C8242C', LW, r=6); label(c, o.get('text', T('news')), 380, 490, fit_size(o.get('text', T('news')), 44, 440), '#FFFFFF', align='center', skew=-.06)
    with keep(c, o, 700, 1220):   # screen 2: chart
        rect(c, 700, 130, 1220, 430, '#1B2A5A', LW, r=8)
        c.save(); c.clipRect(skia.Rect(720, 150, 1200, 410)); c.drawRect(skia.Rect(720, 150, 1200, 410), fp('#102A60'))
        for i, h in enumerate((90, 140, 110, 190, 150, 220)): c.drawRect(skia.Rect(760 + i * 70, 390 - h, 810 + i * 70, 390), fp('#F2B84A' if i % 2 else '#4AA8E8'))
        c.restore()
    with keep(c, o, 1300, 1780):   # screen 3: skyline
        rect(c, 1300, 130, 1780, 430, '#1B2A5A', LW, r=8)
        c.save(); c.clipRect(skia.Rect(1320, 150, 1760, 410)); c.drawRect(skia.Rect(1320, 150, 1760, 410), fp('#102A60'))
        for i, h in enumerate((120, 190, 90, 220, 160, 130)): c.drawRect(skia.Rect(1340 + i * 70, 400 - h, 1390 + i * 70, 400), fp('#5A7AC0'))
        c.restore()
    rect(c, 1580, 40, 1800, 110, '#C8242C', LW, r=10); circ(c, 1620, 75, 10, '#FFFFFF', 0); label(c, T('live'), 1720, 98, fit_size(T('live'), 50, 120), '#FFFFFF', align='center', skew=0)
    c.drawRect(skia.Rect(-900, 800, W + 900, H + 600), fp('#1A1F34')); line(c, -900, 800, W + 900, 800, LW)
    for i in range(1, 9): c.drawLine(-900, 800 + i * i * 6, W + 900, 800 + i * i * 6, ink(3, '#2A3050'))
    c.drawOval(skia.Rect(300, 960, 1620, 1060), fp('#2A3A8A', 90, blur=14))
    # desk
    with keep(c, o, 400, 1520, True):   # anchor desk
        rect(c, 420, 640, 1500, 800, '#2B3A8A', LW); rect(c, 400, 612, 1520, 646, '#4A5CC0', LW); rect(c, 440, 700, 1480, 740, '#1E2A64', LW * .6)
        for x_ in (780, 1100): rect(c, x_ - 6, 560, x_ + 6, 612, '#2A2A34', LW * .6); circ(c, x_, 550, 14, '#2A2A34', LW * .7)
    with keep(c, o, 90, 370, True):   # camera on tripod
        rect(c, 90, 800, 320, 840, '#2A2A34', 0); line(c, 200, 700, 120, 900, 10); line(c, 200, 700, 280, 900, 10); line(c, 200, 700, 200, 920, 10)
        rect(c, 110, 560, 320, 700, '#2A2A34', LW, r=10); circ(c, 330, 630, 40, '#3A5A8A', LW); circ(c, 330, 630, 22, '#9AD0F0', LW * .5); circ(c, 150, 590, 8, '#C8242C', 0)
    with keep(c, o, 1620, 1790, True): rect(c, 1620, 450, 1790, 560, '#E8E4D6', LW * .8, r=8); line(c, 1705, 560, 1705, 900, 10); c.drawPath(skia.Path.Polygon([(1620, 520), (1250, 700), (1250, 560), (1620, 450)], True), fp('#FFF6C8', 26))
    return _info(time, [('pool', 960, 520, 900, .75), ('oval', 960, 1020, 1100, 160, .6)], [(960, 520, 420, '#4A6AE0', 50)], day='#C0C8E8')


# ---------------------------------------------------------------- factory
def set_factory(c, o):
    time = o.get('time', 'day')
    room(c, '#9AA4B0', '#6A727C', 760, plank=False, base='#6A727C')
    for i in range(-3, 24): c.drawLine(i * 100, -600, i * 100, 760, ink(3, '#8892A0'))
    for yy in (120, 340, 560): c.drawLine(-900, yy, W + 900, yy, ink(3, '#8892A0'))
    c.drawRect(skia.Rect(-900, 790, W + 900, 810), fp('#FFD54A'))
    for i in range(-3, 40): c.drawPath(skia.Path.Polygon([(i * 60, 790), (i * 60 + 30, 790), (i * 60 + 10, 810), (i * 60 - 20, 810)], True), fp('#2A2A34'))
    line(c, -900, 790, W + 900, 790, LW * .6); line(c, -900, 810, W + 900, 810, LW * .6)
    # high windows + chimney view
    for x_ in (160, 600, 1040): rect(c, x_, 90, x_ + 340, 280, '#BFD8E8', LW, r=4); c.drawLine(x_ + 170, 90, x_ + 170, 280, ink(LW * .6)); c.drawLine(x_, 185, x_ + 340, 185, ink(LW * .6))
    # pipes
    for (x0, y0, x1, y1) in ((1500, 90, 1500, 760), (1560, 90, 1560, 760)): rect(c, x0 - 18, y0, x1 + 18, y1, '#7A828E', LW)
    rect(c, 1380, 220, 1900, 262, '#7A828E', LW); rect(c, 1380, 440, 1900, 480, '#7A828E', LW)
    for x_ in (1560, 1500): circ(c, x_, 241, 20, '#C8242C', LW * .8)
    # robot arm
    with keep(c, o, 900, 1110, True):   # robot arm
        rect(c, 900, 640, 1100, 780, '#E8B84A', LW, r=8); line(c, 1000, 640, 1090, 460, 40, INK); line(c, 1000, 640, 1090, 460, 28, '#E8B84A'); circ(c, 1090, 460, 26, '#6A727E', LW * .8)
        line(c, 1090, 460, 1010, 360, 32, INK); line(c, 1090, 460, 1010, 360, 20, '#E8B84A'); poly(c, [(990, 336), (1034, 336), (1050, 296), (974, 296)], '#6A727E', LW * .8)
    with keep(c, o, 80, 860, True):   # conveyor belt + boxes
        rect(c, 80, 700, 860, 760, '#3A3E48', LW)
        for i in range(14): c.drawLine(100 + i * 56, 704, 100 + i * 56, 756, ink(3, '#5A5F6C'))
        for x_ in (180, 440, 700): circ(c, x_, 796, 22, '#4A4E5A', LW * .7); line(c, x_ - 40, 762, x_, 796, 6)
        for x_, col in ((150, '#C79A62'), (410, '#B88A54'), (660, '#C79A62')): rect(c, x_, 600, x_ + 110, 700, col, LW * .8); c.drawLine(x_ + 55, 600, x_ + 55, 700, ink(LW * .5, '#8A6A3A')); rect(c, x_ + 36, 616, x_ + 76, 650, '#F4F0E4', LW * .3)
    with keep(c, o, 1230, 1420, True):   # control panel
        rect(c, 1230, 560, 1420, 790, '#59627A', LW, r=6); rect(c, 1250, 580, 1400, 640, '#7FD0FF', LW * .5)
        for k in range(3): circ(c, 1280 + k * 50, 690, 14, ['#C8242C', '#E8B84A', '#5FCB72'][k], LW * .5)
    with keep(c, o, 550, 850): sign(c, 700, 410, 300, 80, o.get('text', T('factory')), '#2A2A34', '#FFD54A', 52)
    return _info(time, [('pool', 480, 380, 800, .5), ('pool', 1300, 420, 800, .5), ('oval', 960, 1020, 900, 150, .5)], day='#E8E8EE')


# ---------------------------------------------------------------- construction site (outdoor)
def set_construction(c, o):
    time = o.get('time', 'day'); r = random.Random(o.get('seed', 4))
    sky(c, time, 760)
    if time == 'night': stars(c); moon(c, 1560, 190)
    elif time == 'day': sun(c, 1580, 180, 62); cloud(c, 340, 200, 1.4, '#FFFFFF', 230); cloud(c, 1180, 330, 1.0, '#FFFFFF', 230)
    else: sun(c, 1300, 600, 80)
    blur_begin(c, 2.0); far_city(c, 780, time, o.get('seed', 3)); c.restore()
    ground_ = {'day': '#B8946A', 'dusk': '#8A6A58', 'night': '#3A3040', 'dawn': '#A08470'}[time]
    c.drawRect(skia.Rect(-900, 780, W + 900, H + 600), fp(ground_)); line(c, -900, 780, W + 900, 780, LW)
    for i in range(40): c.drawLine((i * 97) % 2400 - 300, 800 + (i * 37) % 260, (i * 97) % 2400 - 250, 800 + (i * 37) % 260, ink(4, shade(ground_, .84)))
    # building frame (floors + columns)
    bx0, bx1 = 1000, 1740
    for k in range(4):
        yy = 780 - k * 170; rect(c, bx0, yy - 22, bx1, yy, '#9AA0AA', LW * .8)
        for xx in range(bx0, bx1 + 1, 123): rect(c, xx - 10, yy - 170, xx + 10, yy - 22, '#B0B6C0', LW * .6)
    for k in range(2):
        yy = 780 - k * 170
        for xx in (bx0 + 123, bx0 + 369, bx0 + 615): c.drawRect(skia.Rect(xx, yy - 170, xx + 123, yy - 22), fp('#7FB4D8', 160))
    for xx in range(bx0 + 20, bx1, 80): line(c, xx, 780, xx + 40, 610, 3, '#6A727E')
    # crane
    line(c, 560, 780, 560, 150, 22, INK); line(c, 560, 780, 560, 150, 12, '#E8B84A')
    for yy in range(180, 780, 60): c.drawLine(548, yy, 572, yy + 40, ink(4, INK))
    rect(c, 140, 120, 1020, 150, '#E8B84A', LW); rect(c, 140, 120, 1020, 134, '#E8B84A', 0); rect(c, 500, 80, 620, 120, '#E8B84A', LW * .8); rect(c, 140, 150, 220, 220, '#6A727E', LW * .8)
    line(c, 860, 150, 860, 400, 5); poly(c, [(826, 400), (894, 400), (870, 430), (850, 430)], '#C8242C', LW * .7); rect(c, 810, 430, 910, 470, '#7A828E', LW * .7)
    # cabin
    rect(c, 90, 640, 400, 780, '#E8E4D6', LW, r=8); rect(c, 120, 670, 220, 740, '#9AD0F0', LW * .7); rect(c, 250, 670, 360, 780, '#8A6A44', LW * .7)
    # cones, barrier, sign
    for x_ in (520, 640, 760, 880):
        poly(c, [(x_ - 24, 790), (x_ + 24, 790), (x_ + 6, 720), (x_ - 6, 720)], '#FF7A2E', LW * .8); c.drawRect(skia.Rect(x_ - 16, 750, x_ + 16, 762), fp('#FFFFFF'))
    rect(c, 420, 840, 980, 864, '#FFFFFF', LW * .8);
    for i in range(7): c.drawPath(skia.Path.Polygon([(420 + i * 80, 840), (460 + i * 80, 840), (440 + i * 80, 864), (400 + i * 80, 864)], True), fp('#E8503A'))
    rect(c, 430, 864, 450, 920, '#6A727E', LW * .6); rect(c, 950, 864, 970, 920, '#6A727E', LW * .6)
    sign(c, 300, 560, 360, 80, o.get('text', T('site')), '#FFD54A', INK, 40)
    # sand pile
    poly(c, [(1700, 800), (1800, 700), (1900, 800)], '#D8B070', LW * .8)
    return dict(floor=1010, ambient=_lit(time, AMBIENT['day']) if time != 'night' else '#5A69B6', lights=[('pool', 960, 400, 1100, .5)], bulbs=[], spots=[(520, 1010), (960, 1010), (1400, 1010)])


# ---------------------------------------------------------------- cities
def _road(c, y, time, lanes=True):
    col = dict(day='#5A5F6C', dusk='#4A4458', night='#262A3A', dawn='#4F5062')[time]
    c.drawRect(skia.Rect(-900, y, W + 900, H + 600), fp(col)); line(c, -900, y, W + 900, y, LW)
    c.drawRect(skia.Rect(-900, y, W + 900, y + 36), fp(dict(day='#B8B4AA', dusk='#8E8590', night='#3A3E54', dawn='#A09AA0')[time])); line(c, -900, y + 36, W + 900, y + 36, LW * .6)
    for i in range(-2, 14): c.drawRect(skia.Rect(i * 220, y + 150, i * 220 + 120, y + 166), fp('#EDEAD8', 210))


def street_lamp(c, x, y, h=280, time='day'):
    line(c, x, y, x, y - h, 14); line(c, x, y, x, y - h, 7, '#4A4E5C'); line(c, x, y - h, x + 60, y - h, 14); line(c, x, y - h, x + 60, y - h, 7, '#4A4E5C')
    rect(c, x + 40, y - h, x + 90, y - h + 18, '#E8E4D6', LW * .6, r=6)


def car(c, x, y, col, s=1.0, flip=1):
    c.save(); c.translate(x, y); c.scale(s * flip, s)
    poly(c, [(-150, 0), (-150, -60), (-100, -70), (-60, -120), (60, -120), (110, -70), (150, -60), (150, 0)], col, LW)
    poly(c, [(-50, -112), (-18, -112), (-18, -70), (-90, -70)], '#BFE0F4', LW * .6); poly(c, [(-2, -112), (52, -112), (92, -70), (-2, -70)], '#BFE0F4', LW * .6)
    for wx in (-92, 92): circ(c, wx, 0, 28, '#2A2A34', LW * .8); circ(c, wx, 0, 12, '#B8BEC8', LW * .4)
    c.drawRect(skia.Rect(130, -52, 150, -38), fp('#FFF3B0')); c.restore()


def traffic_light(c, x, y):
    line(c, x, y, x, y - 300, 12); rect(c, x - 26, y - 400, x + 26, y - 290, '#2A2A34', LW * .8, r=8)
    for k, col in enumerate(('#C8242C', '#5A4A2A', '#5FCB72')): c.drawCircle(x, y - 372 + k * 34, 11, fp(col))


def set_city_modern(c, o):
    time = o.get('time', 'day'); r = random.Random(o.get('seed', 9)); sky(c, time, 820)
    if time == 'night': stars(c); moon(c, 1560, 170)
    elif time == 'day': sun(c, 1560, 160, 60); cloud(c, 380, 230, 1.2, '#FFFFFF', 220)
    else: sun(c, 1300, 560, 80)
    blur_begin(c, 2.0); far_city(c, 800, time, 3); c.restore()
    glass = dict(day=('#7FB4D8', '#A8CCE4', '#6A9CC0'), dusk=('#8A6AA0', '#C48AA0', '#6E5890'), night=('#1C2A62', '#26357A', '#16204E'), dawn=('#9A82A8', '#C0A0B0', '#8070A0'))[time]
    for k, (x0, w_, h_) in enumerate(((-40, 290, 640), (270, 230, 440), (520, 300, 760), (850, 250, 540), (1120, 310, 700), (1450, 260, 500), (1730, 260, 620))):
        col = glass[k % 3]; rect(c, x0, 820 - h_, x0 + w_, 900, col, LW)
        for j in range(int(h_ // 56)):
            c.drawLine(x0, 820 - h_ + 28 + j * 56, x0 + w_, 820 - h_ + 28 + j * 56, ink(2.5, shade(col, .78)))
        for i in range(1, int(w_ // 56)): c.drawLine(x0 + i * 56, 820 - h_, x0 + i * 56, 900, ink(2.5, shade(col, .78)))
        if time in ('night', 'dusk'):
            for _ in range(int(w_ * h_ / 6000)):
                wx = x0 + 6 + 56 * r.randrange(int(w_ // 56)); wy = 820 - h_ + 6 + 56 * r.randrange(int(h_ // 56)); c.drawRect(skia.Rect(wx, wy, wx + 44, wy + 44), fp('#FFE9A0', 170))
        if k == 2: line(c, x0 + w_ / 2, 820 - h_, x0 + w_ / 2, 820 - h_ - 120, 8)
    c.drawRect(skia.Rect(-900, 880, W + 900, 960), fp('#8E92A0')); line(c, -900, 880, W + 900, 880, LW)
    _road(c, 960, time)
    for x_ in (260, 1100, 1750): street_lamp(c, x_, 960, 300, time)
    traffic_light(c, 640, 960); car(c, 1380, 1070, '#C8242C', 1.0); car(c, 380, 1050, '#E8B84A', .9, -1)
    for i in range(6): c.drawRect(skia.Rect(820 + i * 36, 980, 836 + i * 36, 1070), fp('#F2EEE0', 230))
    return dict(floor=1010, ambient=_lit(time, AMBIENT['day']) if time != 'night' else '#6A78C0', lights=[('pool', 960, 600, 900, .55)], bulbs=[(x_ + 66, 680, 260, '#FFD98A', 70) for x_ in (260, 1100, 1750)] if time != 'day' else [], spots=[(520, 1010), (960, 1010), (1400, 1010)])


def set_city_old(c, o):
    time = o.get('time', 'day'); r = random.Random(o.get('seed', 11)); sky(c, time, 800)
    if time == 'night': stars(c); moon(c, 1560, 170)
    elif time == 'day': sun(c, 1560, 170, 60); cloud(c, 320, 240, 1.1, '#FFFFFF', 220)
    else: sun(c, 1300, 560, 80)
    # clock tower
    tx = 900; tcol = dict(day='#C9B08A', dusk='#9A7E8A', night='#3A3454', dawn='#B09A9A')[time]
    rect(c, tx - 90, 220, tx + 90, 900, tcol, LW); poly(c, [(tx - 110, 220), (tx, 70), (tx + 110, 220)], dict(day='#A8503A', dusk='#7A4050', night='#2E2848', dawn='#8A5058')[time], LW)
    circ(c, tx, 330, 56, '#F4EFE2', LW); line(c, tx, 330, tx, 290, LW * .8); line(c, tx, 330, tx + 26, 344, LW * .8); rect(c, tx - 30, 470, tx + 30, 560, '#2A2A34', LW * .7, r=30)
    # houses both sides
    cols = {'day': ['#D8B88A', '#C79A72', '#E4CFA4', '#B88A68'], 'dusk': ['#9A7E8A', '#8A6E7E', '#A08E92', '#7E6878'], 'night': ['#2E2A4E', '#363060', '#2A2646', '#3A3466'], 'dawn': ['#B09A9A', '#A08A92', '#B8A4A0', '#9A8690']}[time]
    for k, (x0, w_, h_) in enumerate(((-60, 300, 420), (230, 260, 340), (1100, 300, 380), (1380, 280, 460), (1640, 300, 360))):
        col = cols[k % 4]; rect(c, x0, 880 - h_, x0 + w_, 900, col, LW)
        roof = dict(day='#A8503A', dusk='#7A4050', night='#2A2444', dawn='#8A5058')[time]; poly(c, [(x0 - 14, 880 - h_), (x0 + w_ / 2, 880 - h_ - 90), (x0 + w_ + 14, 880 - h_)], roof, LW)
        for j in range(int((h_ - 60) // 140) + 1):
            for i in range(int(w_ // 110) + 1):
                wx = x0 + 34 + i * 110; wy = 880 - h_ + 40 + j * 140
                if wx + 50 < x0 + w_ and wy + 90 < 880:
                    lit = time in ('night', 'dusk') and r.random() < .6
                    rect(c, wx, wy, wx + 50, wy + 90, '#F2D88C' if lit else '#6A8AA0', LW * .6, r=22); c.drawLine(wx + 25, wy, wx + 25, wy + 90, ink(LW * .4)); c.drawLine(wx, wy + 45, wx + 50, wy + 45, ink(LW * .4))
        if k == 1: line(c, x0 + w_, 540, x0 + 960 - 700, 560, 3, '#6A5A4A');
    for (xa, xb, col) in ((310, 1130, '#E8503A'),):
        line(c, 480, 600, 1020, 560, 3, '#6A5A4A')
        for i, x_ in enumerate(range(520, 1000, 90)): poly(c, [(x_, 600 - (x_ - 480) * .07), (x_ + 50, 600 - (x_ - 480) * .07 - 4), (x_ + 40, 700), (x_ + 8, 700)], ['#E8503A', '#F2D88C', '#5AB4E8', '#F2F2E8'][i % 4], LW * .5)
    gr = dict(day='#8A7A6A', dusk='#6A5A6A', night='#2E2A3E', dawn='#7E727A')[time]
    c.drawRect(skia.Rect(-900, 900, W + 900, H + 600), fp(gr)); line(c, -900, 900, W + 900, 900, LW)
    for j in range(1, 9): c.drawLine(-900, 900 + j * j * 6, W + 900, 900 + j * j * 6, ink(3, shade(gr, .8)))
    for i in range(-6, 14): c.drawLine(i * 190, 900, i * 190 - 320, H + 400, ink(2.5, shade(gr, .8)))
    lant = [(260, 700), (1060, 700), (1700, 700)]
    for (x_, y_) in lant:
        line(c, x_, y_, x_, y_ - 60, 6); rect(c, x_ - 16, y_ - 6, x_ + 16, y_ + 36, '#E8A83A', LW * .6, r=4)
    return dict(floor=1020, ambient=_lit(time, AMBIENT['day']) if time != 'night' else '#6A5E98', lights=[('pool', x_, y_ + 20, 420, .8) for (x_, y_) in lant] + [('oval', 960, 1020, 900, 150, .5)], bulbs=[(x_, y_ + 20, 260, '#FFB45A', 80) for (x_, y_) in lant] if time != 'day' else [], spots=[(520, 1020), (960, 1020), (1400, 1020)])


def set_city_gulf(c, o):
    time = o.get('time', 'day'); r = random.Random(o.get('seed', 13)); sky(c, time, 800)
    if time == 'night': stars(c); moon(c, 1640, 170)
    elif time == 'day': sun(c, 1620, 170, 64)
    else: sun(c, 1320, 560, 84)
    sand = dict(day='#E6C98C', dusk='#B08A7A', night='#3E3A52', dawn='#C8A890')[time]
    # far dunes
    p = skia.Path(); p.moveTo(-300, 820)
    for i in range(0, 9): p.quadTo(-300 + (i + .5) * 300, 740 + (i % 2) * 30, -300 + (i + 1) * 300, 820)
    p.close(); c.drawPath(p, fp(sand))
    tw = dict(day=('#E8EEF4', '#C8D8E8', '#A8C0D8'), dusk=('#C8A8BC', '#A88AA8', '#8A6E98'), night=('#2A3470', '#323E86', '#1C2658'), dawn=('#D4C0C8', '#B8A0B8', '#9A88A8'))[time]
    # generic towers: needle tower, curved tower, stepped tower, twin
    # needle
    poly(c, [(160, 880), (320, 880), (260, 300), (240, 80), (220, 300)], tw[0], LW); c.drawLine(240, 80, 240, 880, ink(LW * .5, shade(tw[0], .75)))
    for j in range(8): c.drawLine(210 + (j % 2) * 4, 330 + j * 70, 270 - (j % 2) * 4, 330 + j * 70, ink(LW * .4, shade(tw[0], .75)))
    # curved (sail-like)
    pc = skia.Path(); pc.moveTo(480, 880); pc.lineTo(480, 380); pc.quadTo(500, 200, 620, 150); pc.quadTo(700, 300, 700, 880); pc.close(); shape(c, pc, tw[1], LW)
    for j in range(10): c.drawLine(482, 400 + j * 48, 698, 400 + j * 48, ink(LW * .4, shade(tw[1], .78)))
    # stepped tower
    for k, (x0, x1, y0) in enumerate(((820, 1040, 520), (850, 1010, 420), (880, 980, 320), (910, 950, 220))): rect(c, x0, y0, x1, 880, tw[2], LW)
    line(c, 930, 220, 930, 120, 6)
    # twin towers
    for x0 in (1180, 1330):
        rect(c, x0, 340, x0 + 110, 880, tw[0], LW); poly(c, [(x0, 340), (x0 + 55, 250), (x0 + 110, 340)], tw[1], LW)
        for j in range(8): c.drawLine(x0, 380 + j * 60, x0 + 110, 380 + j * 60, ink(LW * .4, shade(tw[0], .78)))
    rect(c, 1260, 520, 1290, 560, tw[2], LW * .5)
    # mosque (generic): dome + minaret
    mcol = dict(day='#F4EFE2', dusk='#D8C0C8', night='#4A4E88', dawn='#E8D8D8')[time]
    rect(c, 1520, 660, 1820, 880, mcol, LW); c.drawPath(skia.Path.Polygon([(1520, 660), (1520, 660)], False), ink(0))
    dm = skia.Path(); dm.addArc(skia.Rect(1570, 560, 1770, 760), 180, 180); dm.close(); shape(c, dm, mcol, LW); line(c, 1670, 560, 1670, 520, 5); circ(c, 1670, 512, 9, '#E8B84A', LW * .5)
    rect(c, 1830, 460, 1876, 880, mcol, LW); poly(c, [(1822, 460), (1853, 380), (1884, 460)], dict(day='#2F8F6F', dusk='#4A6E6A', night='#1E3A4A', dawn='#4F8A78')[time], LW); rect(c, 1838, 520, 1868, 560, '#2A2A34', LW * .4, r=14)
    c.drawRect(skia.Rect(-900, 880, W + 900, 940), fp(sand)); line(c, -900, 880, W + 900, 880, LW)
    # palms
    def palm_(x, h, lean):
        trunk = skia.Path(); trunk.moveTo(x - 12, 900); trunk.quadTo(x + lean * .4, 900 - h * .5, x + lean - 8, 900 - h); trunk.lineTo(x + lean + 8, 900 - h); trunk.quadTo(x + lean * .4 + 22, 900 - h * .5, x + 12, 900); trunk.close(); shape(c, trunk, '#8A6A44', LW * .8)
        for a_ in (-150, -110, -70, -30, 10, 40):
            fr = skia.Path(); fr.moveTo(x + lean, 900 - h); fr.quadTo(x + lean + 90 * math.cos(math.radians(a_)) * .6, 900 - h - 100 + 60 * math.sin(math.radians(a_)), x + lean + 160 * math.cos(math.radians(a_)), 900 - h + 40 * math.sin(math.radians(a_)) + 10); fr.quadTo(x + lean + 60 * math.cos(math.radians(a_)), 900 - h - 20, x + lean, 900 - h); shape(c, fr, '#3E9A56', LW * .6)
    for (x_, h_, l_) in ((120, 330, 30), (1080, 280, -30), (1460, 360, 20)): palm_(x_, h_, l_)
    _road(c, 960, time)
    c.drawRect(skia.Rect(-900, 940, W + 900, 960), fp('#B8B4AA'));
    for x_ in (420, 1380): street_lamp(c, x_, 960, 300, time)
    car(c, 700, 1090, '#F4F0E4', 1.05); car(c, 1500, 1050, '#2A2E3E', .9, -1)
    return dict(floor=1010, ambient=_lit(time, AMBIENT['day']) if time != 'night' else '#6A78C0', lights=[('pool', 960, 600, 900, .55)], bulbs=[(x_ + 66, 680, 260, '#FFD98A', 70) for x_ in (420, 1380)] if time != 'day' else [], spots=[(520, 1010), (960, 1010), (1400, 1010)])


MODERN = dict(hospital=set_hospital, court=set_court, police_station=set_police_station, airport=set_airport, kitchen=set_kitchen, classroom=set_classroom,
              lab=set_lab, newsroom=set_newsroom, factory=set_factory, construction=set_construction, city_modern=set_city_modern, city_old=set_city_old, city_gulf=set_city_gulf)
FLOORS = dict(hospital=1024, court=1024, police_station=1024, airport=1030, kitchen=1024, classroom=1024, lab=1024, newsroom=1030, factory=1024, construction=1010,
              city_modern=1060, city_old=1030, city_gulf=1060)
DEFAULT_TIME = dict(newsroom='night')   # everything else here defaults to 'day'
