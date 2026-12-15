"""Icons for geopolitics / trade / technology stories: national flags (US, China), chip, server, robot, ships, jet, truck, factory, towers, gear, tariff.
Drawn about 300 px wide around (0, 0), registered into ICONS at import (see props.py)."""
import math
import skia
from .kit import *


def _star(c, cx, cy, r, col, rot=-90.0):
    p = skia.Path()
    for i in range(10):
        a = math.radians(rot + i * 36); rr = r if i % 2 == 0 else r * .382
        (p.moveTo if i == 0 else p.lineTo)(cx + rr * math.cos(a), cy + rr * math.sin(a))
    p.close(); c.drawPath(p, fp(col))


def flag_us(c, x0, y0, w):
    """United States flag, correct proportions 1:1.9: 13 stripes, canton 0.4 W x 7/13 H, 50 stars (9 rows of 6 and 5)."""
    h = w / 1.9; sh = h / 13
    c.save(); c.clipRect(skia.Rect(x0, y0, x0 + w, y0 + h))
    for i in range(13): c.drawRect(skia.Rect(x0, y0 + i * sh, x0 + w, y0 + (i + 1) * sh + .5), fp('#B22234' if i % 2 == 0 else '#FFFFFF'))
    cw, ch = w * .4, sh * 7; c.drawRect(skia.Rect(x0, y0, x0 + cw, y0 + ch), fp('#3C3B6E'))
    for r in range(9):
        n = 6 if r % 2 == 0 else 5
        for k in range(n):
            sx = x0 + cw / 12 * (1 + k * 2 + (0 if r % 2 == 0 else 1)) ; sy = y0 + ch / 10 * (r + 1)
            _star(c, sx, sy, h * .036, '#FFFFFF')
    c.restore(); c.drawRect(skia.Rect(x0, y0, x0 + w, y0 + h), ink(LW * .8))


def flag_cn(c, x0, y0, w):
    """People's Republic of China flag, 3:2: red field, one large and four small yellow stars (small ones turned toward the large one)."""
    h = w / 1.5; u = w / 30
    c.save(); c.clipRect(skia.Rect(x0, y0, x0 + w, y0 + h)); c.drawRect(skia.Rect(x0, y0, x0 + w, y0 + h), fp('#DE2910'))
    big = (x0 + 5 * u, y0 + 5 * u); _star(c, big[0], big[1], 3 * u, '#FFDE00')
    for (sx, sy) in ((10, 2), (12, 4), (12, 7), (10, 9)):
        px, py = x0 + sx * u, y0 + sy * u; rot = math.degrees(math.atan2(big[1] - py, big[0] - px))
        _star(c, px, py, u, '#FFDE00', rot=rot)
    c.restore(); c.drawRect(skia.Rect(x0, y0, x0 + w, y0 + h), ink(LW * .8))


def _pole(c, x, top, bot):
    line(c, x, bot, x, top, 13, INK); line(c, x, bot, x, top, 7, '#8A5A32'); circ(c, x, top - 6, 9, '#E8B84A', LW * .5)


def ic_flag_us(c, t, o):
    c.save(); c.rotate(1.2 * math.sin(t * 2)); _pole(c, -150, -150, 160); flag_us(c, -143, -140, 300); c.restore()


def ic_flag_cn(c, t, o):
    c.save(); c.rotate(1.2 * math.sin(t * 2 + 1)); _pole(c, -150, -150, 160); flag_cn(c, -143, -140, 300); c.restore()


def ic_chip(c, t, o):
    for i in range(6):
        for sx in (-1, 1): rect(c, sx * 150 - (16 if sx > 0 else 16), -110 + i * 42, sx * 150 + 16, -94 + i * 42, '#C9C2A8', LW * .5)
        for sy in (-1, 1): rect(c, -110 + i * 42, sy * 150 - 16, -94 + i * 42, sy * 150 + 16, '#C9C2A8', LW * .5)
    rect(c, -136, -136, 136, 136, '#2F3A46', LW, r=14); rect(c, -86, -86, 86, 86, '#1E5A4A', LW * .8, r=8); rect(c, -46, -46, 46, 46, '#5FD0B0', LW * .6, r=4)
    for k in range(3): c.drawLine(-80, -60 + k * 60, -46, -60 + k * 60, ink(4, '#9FE8D0')); c.drawLine(46, -60 + k * 60, 80, -60 + k * 60, ink(4, '#9FE8D0'))
    circ(c, -112, -112, 6, '#E8B84A', 0)


def ic_server(c, t, o):
    for i in range(3):
        y = -150 + i * 100; rect(c, -140, y, 140, y + 88, '#3A4252', LW, r=8); rect(c, -120, y + 14, 60, y + 40, '#2A303C', LW * .5); rect(c, -120, y + 50, 60, y + 74, '#2A303C', LW * .5)
        for k in range(3): circ(c, 84 + k * 18, y + 44, 6, ('#5FCB72', '#E8B84A', '#5FCB72')[k] if (int(t * 3) + k + i) % 4 else '#2A303C', 0)


def ic_robot(c, t, o):
    line(c, 0, -120, 0, -160, 8, INK); circ(c, 0, -168, 12, '#C8242C', LW * .6)
    rect(c, -90, -120, 90, 20, '#B8C0D0', LW, r=22); rect(c, -64, -90, 64, -20, '#1E2430', LW * .7, r=14)
    for sx in (-1, 1): circ(c, sx * 28, -56, 14 + 2 * math.sin(t * 4), '#5FD0F0', LW * .5)
    rect(c, -60, 20, 60, 130, '#9AA4B8', LW, r=14); rect(c, -30, 50, 30, 90, '#5FD0F0', LW * .5, r=6)
    for sx in (-1, 1): rect(c, sx * 84 - 14, 30, sx * 84 + 14, 120, '#B8C0D0', LW * .8, r=10)


def ic_container(c, t, o):
    col = o.get('color', '#E8761E'); rect(c, -150, -80, 150, 80, col, LW)
    for i in range(-4, 5): c.drawLine(i * 30, -76, i * 30, 76, ink(4, shade(col, .72)))


def ic_container_ship(c, t, o):
    b = math.sin(t * 2) * 4; c.save(); c.translate(0, b)
    hull = skia.Path(); hull.moveTo(-190, 40); hull.lineTo(190, 40); hull.lineTo(160, 120); hull.lineTo(-170, 120); hull.close(); shape(c, hull, '#2F4A6A', LW)
    c.drawRect(skia.Rect(-190, 40, 190, 56), fp('#C8242C'))
    cols = ('#E8761E', '#2F7AC8', '#C8242C', '#F2B01E', '#4FA86A')
    for r in range(3):
        for k in range(5): rect(c, -170 + k * 50, 36 - (r + 1) * 36, -124 + k * 50, 36 - r * 36, cols[(k + r * 2) % 5], LW * .6)
    rect(c, 124, -90, 180, 40, '#F4EFE2', LW * .8); rect(c, 130, -78, 174, -52, '#7FC8F0', LW * .4); c.restore()
    for i in range(4): c.drawLine(-200 + i * 100, 136, -160 + i * 100, 136, ink(5, '#8FC8EE'))


def ic_warship(c, t, o):
    b = math.sin(t * 1.6) * 3; c.save(); c.translate(0, b)
    hull = skia.Path(); hull.moveTo(-200, 30); hull.lineTo(200, 30); hull.lineTo(160, 110); hull.lineTo(-180, 110); hull.close(); shape(c, hull, '#8A93A3', LW)
    rect(c, -90, -30, 90, 30, '#A3ABB8', LW * .9); rect(c, -40, -80, 50, -30, '#B8BFCB', LW * .9); line(c, 4, -80, 4, -130, 7, INK); line(c, -20, -110, 30, -110, 6, INK)
    for sx in (-150, 120): rect(c, sx - 24, 0, sx + 24, 30, '#7A8392', LW * .7); line(c, sx + 10, 12, sx + 62, -6, 9, INK)
    c.restore()
    for i in range(4): c.drawLine(-200 + i * 100, 130, -160 + i * 100, 130, ink(5, '#8FC8EE'))


def ic_jet(c, t, o):
    c.save(); c.rotate(-8)
    body = skia.Path(); body.moveTo(-190, 10); body.lineTo(-80, -22); body.lineTo(110, -22); body.lineTo(200, 6); body.lineTo(110, 30); body.lineTo(-80, 30); body.close(); shape(c, body, '#9AA4B8', LW)
    wing = skia.Path(); wing.moveTo(-10, 6); wing.lineTo(-90, 110); wing.lineTo(-40, 110); wing.lineTo(70, 6); wing.close(); shape(c, wing, '#7C879B', LW)
    tail = skia.Path(); tail.moveTo(-150, 0); tail.lineTo(-190, -70); tail.lineTo(-130, -70); tail.lineTo(-90, -14); tail.close(); shape(c, tail, '#7C879B', LW)
    cp = skia.Path(); cp.addOval(skia.Rect(40, -34, 120, -6)); shape(c, cp, '#7FC8F0', LW * .6); c.restore()


def ic_truck(c, t, o):
    rect(c, -250, -110, 60, 50, o.get('color', '#F4EFE2'), LW); poly(c, [(60, -50), (60, -90), (140, -90), (210, -10), (210, 50), (60, 50)], '#2F7AC8', LW)
    poly(c, [(90, -76), (134, -76), (176, -16), (90, -16)], '#BFE3F2', LW * .6)
    for x in (-170, -60, 140): circ(c, x, 56, 40, '#2A2A34', LW); circ(c, x, 56, 16, '#A0A4B0', LW * .6)


def ic_factory(c, t, o):
    for x in (-90, -30): rect(c, x - 22, -160, x + 22, -30, '#8A5A4A', LW)
    for i, x in enumerate((-90, -30)):
        for k in range(3): circ(c, x + 14 + k * 26 + 6 * math.sin(t * 2 + k), -176 - k * 34 - ((t * 20 + i * 15) % 20), 22 + k * 8, (225, 225, 232), 0)
    rect(c, -170, -30, 170, 140, '#C8BCA4', LW)
    for k in range(4):
        p = skia.Path(); p.moveTo(-170 + k * 85, -30); p.lineTo(-170 + k * 85 + 85, -30); p.lineTo(-170 + k * 85 + 85, -70); p.close(); shape(c, p, '#B0A48C', LW * .7)
    for k in range(3): rect(c, -130 + k * 90, 20, -80 + k * 90, 70, '#7FC8F0', LW * .6)
    rect(c, 110, 60, 160, 140, '#6A5A4A', LW * .8)


def ic_towers(c, t, o):
    cols = ('#7A8AA8', '#5A6A88', '#8A98B4', '#6A7A98')
    for i, (x, w, h) in enumerate(((-150, 70, 220), (-70, 80, 300), (30, 90, 260), (130, 70, 190))):
        rect(c, x - w / 2, 150 - h, x + w / 2, 150, cols[i], LW)
        for r in range(int(h // 40) - 1):
            for k in range(2): rect(c, x - w / 2 + 12 + k * (w / 2 - 6), 150 - h + 18 + r * 40, x - w / 2 + 12 + k * (w / 2 - 6) + w / 3, 150 - h + 36 + r * 40, '#FFE9A8' if (r + k + i) % 3 else '#3A4560', 0)


def ic_gear(c, t, o):
    c.save(); c.rotate(t * 20); p = skia.Path()
    for i in range(24):
        a = math.radians(i * 15); rr = 130 if (i // 2) % 2 == 0 else 100
        (p.moveTo if i == 0 else p.lineTo)(rr * math.cos(a), rr * math.sin(a))
    p.close(); shape(c, p, '#9AA4B8', LW); circ(c, 0, 0, 44, '#F2EEE2', LW); c.restore()


def ic_tariff(c, t, o):
    p = skia.Path(); p.moveTo(-130, -70); p.lineTo(60, -70); p.lineTo(140, 0); p.lineTo(60, 70); p.lineTo(-130, 70); p.close(); shape(c, p, '#E8B84A', LW)
    circ(c, -90, 0, 14, '#F4EFE2', LW * .7); label(c, '%', 10, 40, 150, INK, font=MARKER, align='center', stroke=0, skew=0)


def ic_crane(c, t, o):
    rect(c, -150, 120, 150, 150, '#4A5A6A', LW); rect(c, -90, -140, -60, 120, '#E8761E', LW); rect(c, 60, -140, 90, 120, '#E8761E', LW)
    rect(c, -200, -170, 200, -140, '#E8761E', LW); line(c, 0, -140, 0, -40, 5, INK); rect(c, -40, -40, 40, 10, '#2F7AC8', LW * .7)
    line(c, -150, -170, -90, -230, 6, INK); line(c, 150, -170, 90, -230, 6, INK)


def ic_satellite(c, t, o):
    c.save(); c.rotate(-30); rect(c, -40, -40, 40, 40, '#C8CCD8', LW)
    for sx in (-1, 1): rect(c, sx * 120 - 70, -30, sx * 120 + 70, 30, '#3A5A9A', LW); c.drawLine(sx * 120, -30, sx * 120, 30, ink(3, '#8FB0E8'))
    circ(c, 0, -60, 14, '#E8B84A', LW * .6); c.restore()


WORLD_ICONS = dict(flag_us=ic_flag_us, flag_cn=ic_flag_cn, chip=ic_chip, server=ic_server, robot=ic_robot, container=ic_container, container_ship=ic_container_ship,
                   warship=ic_warship, jet=ic_jet, truck=ic_truck, factory=ic_factory, towers=ic_towers, gear=ic_gear, tariff=ic_tariff, crane=ic_crane, satellite=ic_satellite)
