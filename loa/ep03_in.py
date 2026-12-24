"""LAST ONE ALIVE - Episode 03 interiors (flat sets in pixels, hero scale .62, floor line y = 965): apartment, corridor, lift, stairs, lobby, close-ups."""
import math, random
import skia
from . import char as C
from . import sets as S
from . import flood as F
from .char import col, fill, stroke, shape, _poly, LINE
from .flood import S1, E, light, glow, beam, plus, shade, mix, pose, mood, K, ease, lerp, lgrad, rgrad, blur, vignette, W, H
from .frost import thing, bighand
from .world import Camera

GY = 965; HS = .62


def hero(c, x, y=GY, t=0.0, s=HS, over=None, **kw):
    p = pose(t, **kw); C.draw(c, x, y, s, p)
    if over: c.save(); c.translate(x, y); c.rotate(p.get('rot', 0)); c.scale(s, s); c.translate(0, -p['bob'] + p.get('crouch', 0) + (p.get('sit') or 0)); c.rotate(p.get('lean', 0) * p['dir'], 0, C.HIP_Y); over(c); c.restore()
    return p


def cam(c, t, u, k, shake=0.0, rot=0.0):
    x, y, z, x1, y1, z1 = (tuple(k) + tuple(k[len(k) - 3:]))[:6] if len(k) == 3 else k; u = ease(u); Camera(lerp(x, x1, u), lerp(y, y1, u), z * (z1 / z) ** u, rot, shake).apply(c, t)


def tinted(c, cl, draw):
    """Draw people under one flat light colour (used where the light behind them must not wash over them)."""
    p = skia.Paint(); p.setColorFilter(skia.ColorFilters.Blend(col(cl), skia.BlendMode.kModulate)); c.saveLayer(None, p); draw(c); c.restore()


def vista(c, t, rect, k=None, m='dawn', rn=.5):
    """The real city seen through a window."""
    x0, y0, x1, y1 = rect; s = max((x1 - x0) / W, (y1 - y0) / H); c.save(); c.clipRect(skia.Rect(*rect)); c.translate((x0 + x1) / 2, (y0 + y1) / 2); c.scale(s, s); c.translate(-W / 2, -H / 2)
    F.OUT(c, t, 0, k or (0, 14.2, 13.5, 1, 11.6, 40, 900), m, rn=rn, wind=.45, show_roof=False, vig=0, amb=.3, lit=F.daylight if t < 88.8 else F.nolight); c.restore()


def drips(c, t, rect, n=16, seed=1, a=1.0):
    r = random.Random(seed); x0, y0, x1, y1 = rect; c.save(); c.clipRect(skia.Rect(*rect))
    for i in range(n):
        x = r.uniform(x0, x1); q = (t * r.uniform(.12, .5) + r.random()) % 1.3; y = y0 + q * (y1 - y0); L = r.uniform(30, 120); wx = 5 * S1(y * .03, 1, i); c.drawLine(x, y - L, x + wx, y, stroke(3.5, '#DDE8EA', int(110 * a))); c.drawCircle(x + wx, y, 5, fill('#EAF2F2', int(170 * a)))
    c.restore()


# ------------------------------------------------------------------ the apartment (one room, left to right: sofa, lamp, window, TV, kitchen, door)
WIN = (820, 170, 1290, 640); TV = (1450, 420, 1830, 650); DOOR = 3010; HOOK = 2790
AMB = dict(day='#8E9DAB', late='#77879A', off='#4E5F7E', black='#2A3448')


def apartment(c, t, power=1.0, tv=None, curtain=.3, winm='dawn', bag=True, phone=True, bowl=True, door=0.0, behind=None, kit=1.0, switch=1.0, fast=False):
    c.drawRect(skia.Rect(-900, -700, 4300, 900), fill('#7F8A8C')); [c.drawLine(x, -700, x, 900, stroke(2, '#76817F')) for x in range(-880, 1900, 80)]
    c.drawRect(skia.Rect(1960, -700, 2700, 900), fill('#8F9A94')); [c.drawLine(1960, y, 2700, y, stroke(3, '#7D8883')) for y in range(200, 640, 55)]; [c.drawLine(x, 200, x, 620, stroke(3, '#7D8883')) for x in range(1960, 2700, 74)]; c.drawRect(skia.Rect(1948, -700, 1966, 900), fill('#626D6E'))
    c.drawRect(skia.Rect(-900, 900, 4300, 1700), lgrad(0, 900, 0, 1300, ['#6E5742', '#4A3A2C'])); [c.drawLine(x, 900, (x - 960) * 1.5 + 960, 1300, stroke(3, '#523F2F')) for x in range(-1600, 4600, 170)]; c.drawRect(skia.Rect(-900, 878, 4300, 902), fill('#55605F')); c.drawLine(-900, 902, 4300, 902, stroke(6)); c.drawRect(skia.Rect(-900, -700, 4300, 10), fill('#9AA4A4')); c.drawLine(-900, 10, 4300, 10, stroke(7))
    # ceiling crack
    c.drawPath(_poly([(1290, 10), (1330, 34), (1372, 22), (1410, 46)], False), stroke(5, '#3B4344')); c.drawOval(skia.Rect(1330, 2, 1430, 30), fill('#6B6F62', 120))
    # window
    if not fast: vista(c, t, WIN, m=winm)
    else: c.drawRect(skia.Rect(*WIN), lgrad(0, 170, 0, 640, [mood(winm)[1], mood(winm)[2]]))
    drips(c, t, WIN); c.drawRect(skia.Rect(*WIN), stroke(34)); c.drawRect(skia.Rect(*WIN), stroke(20, '#D5D8D0')); c.drawLine(1055, 170, 1055, 640, stroke(22)); c.drawLine(1055, 170, 1055, 640, stroke(12, '#D5D8D0')); c.drawRect(skia.Rect(790, 650, 1320, 676), fill('#D5D8D0')); c.drawRect(skia.Rect(790, 650, 1320, 676), stroke(6))
    for sx, x in ((-1, 800), (1, 1310)):
        w = 120; sw = curtain * (40 + 34 * S1(t, 2.3, sx)); q = _poly([(x - sx * 10, 118), (x - sx * w * .9, 118), (x - sx * (w * .8 - sw * .3), 420, x - sx * (w * .75) + sw, 730), (x + sx * 46 + sw * .5, 736), (x + sx * 40, 420, x + sx * 26, 118)]); shape(c, q, '#A8674A', 7); [c.drawLine(x - sx * (w * g), 126, x - sx * (w * g * .85) + sw * .8, 722, stroke(4, '#834B34')) for g in (.2, .5)]
    c.drawLine(640, 116, 1470, 116, stroke(16)); c.drawLine(640, 116, 1470, 116, stroke(8, '#5B4634'))
    # sofa
    r = lambda a, b, q, w, rad, h: (c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(a, b, q, w), rad, rad), fill(h)), c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(a, b, q, w), rad, rad), stroke(8)))
    r(-60, 560, 660, 800, 40, '#4C6A72'); r(-110, 640, 0, 900, 34, '#43606A'); r(600, 640, 700, 900, 34, '#43606A'); r(-20, 740, 620, 850, 26, '#5B7B84'); r(-20, 830, 620, 900, 16, '#3C5660')
    # floor lamp
    c.drawLine(752, 896, 752, 470, stroke(16)); c.drawLine(752, 896, 752, 470, stroke(7, '#6E5A3C')); shape(c, _poly([(690, 480), (720, 380), (784, 380), (814, 480)]), mix('#7F7864', '#FFE0A0', power), 7); r(712, 884, 792, 902, 6, '#6E5A3C')
    # table
    r(540, 790, 780, 812, 6, '#7A5B3C'); c.drawLine(560, 812, 560, 900, stroke(14)); c.drawLine(760, 812, 760, 900, stroke(14))
    if phone: c.save(); c.translate(640, 790); c.scale(.8, .8); c.drawPath(_poly([(-86, 0), (-70, -30), (76, -30), (90, 0)]), fill('#D8ECF2', 150)); thing(c, 'phone', 0, -6, .72); c.drawPath(_poly([(-86, 0), (-70, -30), (76, -30), (90, 0)]), stroke(5)); c.drawLine(76, -30, 90, 0, stroke(11, '#2F7FC1')); c.restore()
    # TV
    r(1400, 690, 1880, 890, 10, '#6B4E37'); c.drawLine(1640, 696, 1640, 884, stroke(5)); r(1600, 640, 1680, 692, 6, '#24282B'); x0, y0, x1, y1 = TV; r(x0 - 16, y0 - 16, x1 + 16, y1 + 16, 12, '#1B1E21'); c.save(); c.clipRect(skia.Rect(*TV)); c.drawRect(skia.Rect(*TV), lgrad(x0, y0, x1, y1, ['#2B343A', '#14191C']))
    if tv: c.save(); c.translate(x0, y0); c.scale((x1 - x0) / W, (y1 - y0) / H); tv(c); c.restore()
    c.restore()
    if bowl: r(1330, 868, 1470, 902, 14, '#D9DCD6')
    # kitchen
    r(2010, 630, 2660, 900, 6, '#5E7268'); [r(2030 + i * 158, 690, 2168 + i * 158, 880, 6, '#6E8478') for i in range(4)]; r(1994, 604, 2676, 636, 6, '#C9C4B4'); r(2040, 210, 2330, 420, 6, '#6E8478'); c.drawLine(2185, 214, 2185, 416, stroke(6)); r(2420, 240, 2660, 262, 4, '#7A5B3C'); [thing(c, 'jar', 2470 + i * 70, 240, .5, .6) for i in range(3)]; c.drawPath(_poly([(2560, 604), (2560, 540), (2575, 516, 2600, 530), (2606, 548)], False), stroke(18)); c.drawPath(_poly([(2560, 604), (2560, 540), (2575, 516, 2600, 530), (2606, 548)], False), stroke(8, '#B9C2C4'))
    lx = 2300 + 26 * S1(t, 1.9) * curtain; c.drawLine(2300, 10, lx, 120, stroke(7)); shape(c, _poly([(lx - 70, 170), (lx - 26, 116), (lx + 26, 116), (lx + 70, 170)]), '#C2643A', 7); c.drawCircle(lx, 176, 22, fill('#FFF0C0' if power * kit > .5 else '#8A8A80')); c.drawCircle(lx, 176, 22, stroke(6))
    # switch, hook with the pack, door
    r(2712, 520, 2752, 580, 6, '#E4E4DC'); r(2722, 530 if switch > .5 else 550, 2742, 550 if switch > .5 else 570, 3, '#9FA6A6'); c.drawLine(HOOK + 40, 420, HOOK + 40, 440, stroke(14))
    if bag: bagprop(c, HOOK + 40, 640 + 4 * S1(t, 2), 1.0, hang=True)
    r(DOOR - 16, 240, DOOR + 276, 902, 4, '#4C3A2B'); c.save(); c.clipRect(skia.Rect(DOOR, 256, DOOR + 260, 900)); c.drawRect(skia.Rect(DOOR, 256, DOOR + 260, 900), fill('#C9C29A' if power > .5 else '#20262B')); behind and behind(c); c.restore()
    dw = 260 * (1 - .8 * door); q = _poly([(DOOR + 260, 256), (DOOR + 260 - dw, 256 - 26 * door), (DOOR + 260 - dw, 900 + 30 * door), (DOOR + 260, 900)]); shape(c, q, '#80583A', 8); c.drawCircle(DOOR + 260 - dw + 26, 590, 13, fill('#C9A84A')); c.drawCircle(DOOR + 260 - dw + 26, 590, 13, stroke(5))


def bagprop(c, x, y, s=1.0, rot=0.0, open_=0.0, hang=False):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    if hang: c.drawPath(_poly([(-34, -176), (0, -246, 34, -176)], False), stroke(16)); c.drawPath(_poly([(-34, -176), (0, -246, 34, -176)], False), stroke(7, '#3A3A40'))
    r = skia.RRect.MakeRectXY(skia.Rect(-76, -184, 76, 0), 34, 34); c.drawRRect(r, fill(C.PACK)); c.drawRRect(r, stroke(8)); p = skia.RRect.MakeRectXY(skia.Rect(-52, -88, 52, -10), 16, 16); c.drawRRect(p, fill(C.PACK_D)); c.drawRRect(p, stroke(6)); c.drawLine(-46, -62, 46, -62, stroke(5, '#3A3A40')); [c.drawLine(sx * 70, -140, sx * 84, -30, stroke(13, '#2A2C30')) for sx in (-1, 1)]
    if open_: c.drawOval(skia.Rect(-66, -196 - 20 * open_, 66, -160), fill('#0C0D0E')); c.drawOval(skia.Rect(-66, -196 - 20 * open_, 66, -160), stroke(8))
    c.restore()


def ROOM(c, t, u, k, act=None, after=None, power=1.0, amb=None, lamps=(), shake=0.0, rot=0.0, vig=.8, front=None, **st):
    c.save(); cam(c, t, u, k, shake, rot); apartment(c, t, power=power, **st)
    if act: act(c)
    L = [(1055, 420, 900, '#B9CCD6', .55)] + ([(752, 440, 760, '#FFCF8A', .9 * power)] if power > .02 else []) + ([(2300, 220, 860, '#FFDDA0', .95 * power * st.get('kit', 1.0))] if power > .02 else [])
    light(c, amb or AMB['day'], L + list(lamps), (-900, -700, 4300, 1700))
    if power > .02: glow(c, 752, 430, 260, '#FFCF8A', 80 * power); glow(c, 2300, 180, 200, '#FFE0A0', 90 * power * st.get('kit', 1.0))
    if front: front(c)
    if after: after(c)
    c.restore(); vignette(c, vig)


# ------------------------------------------------------------------ the corridor
def corridor(c, t, flick=1.0, lift=.12, sdoor=0.0, water=0.0):
    c.drawRect(skia.Rect(-900, -700, 3300, 900), fill('#8F8A6E')); c.drawRect(skia.Rect(-900, 560, 3300, 900), fill('#6F6C58')); c.drawLine(-900, 560, 3300, 560, stroke(9)); c.drawRect(skia.Rect(-900, 900, 3300, 1700), lgrad(0, 900, 0, 1250, ['#6B4A42', '#47302B'])); c.drawLine(-900, 900, 3300, 900, stroke(8)); c.drawRect(skia.Rect(-900, -700, 3300, 60), fill('#A29E88')); c.drawLine(-900, 60, 3300, 60, stroke(8))
    r = lambda a, b, q, w, h, lw=8: (c.drawRect(skia.Rect(a, b, q, w), fill(h)), c.drawRect(skia.Rect(a, b, q, w), stroke(lw)))
    for x in (200, 960, 1720): r(x - 110, 52, x + 110, 74, '#F6F2D0' if flick > .5 else '#7D7A66', 6)
    r(-420, 240, -140, 900, '#80583A'); r(-20, 240, 260, 900, '#80583A'); c.drawCircle(-170, 590, 13, fill('#C9A84A')); c.drawCircle(10, 590, 13, fill('#C9A84A')); S.text(c, '51', -280, 340, 44, '#E8DFC0'); S.text(c, '52', 120, 340, 44, '#E8DFC0')
    # lift
    r(760, 210, 1160, 900, '#5A6064', 10); c.save(); c.clipRect(skia.Rect(784, 234, 1136, 896)); c.drawRect(skia.Rect(784, 234, 1136, 896), fill('#0B0D0F')); g = 176 * lift * 1.4; c.drawLine(960, 234, 960, 896, stroke(7, '#3E4549')); [c.drawLine(956 + 12 * S1(t, 1.1, i), (t * 420 + i * 170) % 720 + 220, 956 + 12 * S1(t, 1.1, i), (t * 420 + i * 170) % 720 + 256, stroke(4, '#A9C6CC', 190)) for i in range(4)]
    for sx in (-1, 1): x = 960 + sx * g; q = skia.Rect(min(x, 960 + sx * 190 + sx * g), 234, max(x, 960 + sx * 190 + sx * g), 896); c.drawRect(q, fill('#9DA5A8')); c.drawRect(q, stroke(7)); c.drawLine(x + sx * 60, 260, x + sx * 60, 880, stroke(4, '#828B8E'))
    c.restore(); r(1190, 520, 1246, 640, '#C9CCC6', 6); c.drawCircle(1218, 556, 15, fill('#D9563A')); c.drawCircle(1218, 556, 15, stroke(5)); c.drawCircle(1218, 604, 15, fill('#8A8F8C')); c.drawCircle(1218, 604, 15, stroke(5))
    r(800, 118, 1120, 190, '#C2261E'); S.sign_text(c, ['OUT OF SERVICE'], skia.Rect(800, 118, 1120, 190))
    # stair door
    r(1580, 220, 1880, 900, '#4B5A54', 10); r(1620, 130, 1840, 200, '#1E6B45'); S.sign_text(c, ['EXIT'], skia.Rect(1620, 130, 1840, 200), '#E9FFE9'); c.drawRect(skia.Rect(1590, 230, 1870, 896), fill('#0F1614')); dw = 280 * (1 - .8 * sdoor); q = _poly([(1870, 230), (1870 - dw, 230 - 20 * sdoor), (1870 - dw, 896 + 24 * sdoor), (1870, 896)]); shape(c, q, '#6E8478', 8)
    if sdoor < .5: r(1660, 300, 1800, 470, '#A9C4B4', 6)


def CORR(c, t, u, k, act=None, after=None, amb='#A39E80', shake=0.0, rot=0.0, vig=.9, flick=1.0, **st):
    c.save(); cam(c, t, u, k, shake, rot); corridor(c, t, flick, **st)
    if act: act(c)
    light(c, mix('#3E4436', amb, .35 + .65 * flick), [(960, 170, 700, '#FF6A50', .4), (1730, 170, 620, '#7DFFB0', .5)] + [(x, 80, 760, '#F4EFC0', .55 * flick) for x in (200, 1720)], (-900, -700, 3300, 1700)); glow(c, 1730, 165, 260, '#4CFF9A', 70)
    if after: after(c)
    c.restore(); vignette(c, vig)


# ------------------------------------------------------------------ stairs: one flight rising to the right
SX, SY, SN, RUN, RISE = 260, 965, 11, 128, 62


def step_y(x): i = max(0, min(SN, math.floor((x - SX) / RUN) + 1)) if x > SX else 0; return SY - RISE * i


def ramp_y(x): return SY - max(0, min(SN, (x - SX) / RUN + .3)) * RISE


def stairs(c, t, num='6', wl=None, crack=0.0, roofdoor=False, sign=None, cl='#6E7A74'):
    c.drawRect(skia.Rect(-900, -900, 3300, 1800), fill(cl)); c.drawRect(skia.Rect(-900, -900, 3300, 1800), lgrad(0, -300, 0, 1200, [('#000000', 0), ('#000000', 60)])); [c.drawLine(-900, y, 3300, y, stroke(3, shade(cl, .88))) for y in range(-800, 1000, 120)]
    if num: S.text(c, num, 620, 420, 230, shade(cl, .55)); S.text(c, num, 614, 414, 230, '#E2DFCB'); S.text(c, 'FLOOR', 620, 474, 40, '#E2DFCB')
    if crack: F_ = _poly([(1000, 180), (1000 + 60 * crack, 180 + 60 * crack), (1000 + 40 * crack, 180 + 130 * crack), (1000 + 120 * crack, 180 + 210 * crack)], False); c.drawPath(F_, stroke(9)); c.drawPath(F_, stroke(4, '#3B4344'))
    if sign: x, y = sign; r = skia.Rect(x - 170, y - 80, x + 170, y + 80); c.drawRect(r, fill('#1E6B45')); c.drawRect(r, stroke(9)); S.text(c, 'ROOF', x - 40, y + 22, 66, '#F0FFF0'); c.drawLine(x + 112, y + 42, x + 112, y - 40, stroke(13, '#F0FFF0')); c.drawPath(_poly([(x + 84, y - 14), (x + 112, y - 48), (x + 140, y - 14)], False), stroke(13, '#F0FFF0'))
    p = skia.Path(); p.moveTo(-900, 1800); p.lineTo(-900, SY); p.lineTo(SX, SY); x, y = SX, SY
    for i in range(SN): y -= RISE; p.lineTo(x, y); x += RUN; p.lineTo(x, y)
    p.lineTo(3300, y); p.lineTo(3300, 1800); p.close(); shape(c, p, '#8F948C', 9); x, y = SX, SY
    for i in range(SN): y -= RISE; c.drawLine(x, y + 7, x + RUN, y + 7, stroke(6, '#B9BDB2')); c.drawRect(skia.Rect(x + 2, y + 12, x + 12, y + RISE), fill('#6C7169')); x += RUN
    if roofdoor: x0 = SX + SN * RUN + 330; y0 = SY - SN * RISE; steel_door(c, x0, y0, t, 0)


def rail(c, x0=60, x1=2500, a=1.0):
    q = lambda x: ramp_y(x) - 250
    for x in range(int(x0), int(x1), 128): c.drawLine(x, q(x), x, q(x) + 240, stroke(13)); c.drawLine(x, q(x), x, q(x) + 240, stroke(5, '#8A979A'))
    p = skia.Path(); p.moveTo(x0, q(x0)); [p.lineTo(x, q(x)) for x in range(int(x0) + 40, int(x1), 40)]; c.drawPath(p, stroke(30)); c.drawPath(p, stroke(16, '#A84A34'))


def steel_door(c, x, y, t, bulge=0.0, shake=0.0, open_=0.0, w=300, h=620, handle=0.0):
    x += shake * 5 * S1(t, 60); c.drawRect(skia.Rect(x - 20, y - h - 20, x + w + 20, y), fill('#3B4246')); c.drawRect(skia.Rect(x - 20, y - h - 20, x + w + 20, y), stroke(9)); c.drawRect(skia.Rect(x, y - h, x + w, y), fill('#E4EDEC'))
    if open_ < 1: b = bulge * 34; q = _poly([(x + 3, y - h + 3), (x + w - 3, y - h + 3), (x + w - 3 + b, y - h * .5, x + w - 3, y - 3), (x + 3, y - 3)]); shape(c, q, '#7C878B', 9); c.drawRect(skia.Rect(x + 40, y - h + 50, x + w - 40, y - h * .55), stroke(5, '#5D676B')); c.drawRect(skia.Rect(x + 40, y - h * .42, x + w - 40, y - 50), stroke(5, '#5D676B')); c.drawRect(skia.Rect(x + 26, y - 330, x + 76, y - 250), fill('#4D565A')); c.drawRect(skia.Rect(x + 26, y - 330, x + 76, y - 250), stroke(6)); c.save(); c.translate(x + 50, y - 300); c.rotate(24 * handle); c.drawLine(0, 0, 74, 0, stroke(24)); c.drawLine(0, 0, 74, 0, stroke(12, '#C9CED2')); c.restore()


def STAIR(c, t, u, k, act=None, after=None, amb='#5E7A72', lamps=(), shake=0.0, rot=0.0, vig=1.0, railon=True, front=None, **st):
    c.save(); cam(c, t, u, k, shake, rot); stairs(c, t, **st)
    if act: act(c)
    if railon: rail(c)
    if front: front(c)
    light(c, amb, lamps, (-900, -900, 3300, 1800))
    if after: after(c)
    c.restore(); vignette(c, vig)


# looking straight down the stairwell
def shaft(c, t, wl, amb='#5E7A72', spin=0.0, zoom=1.0, lamps=(), after=None, act=None, floors=8, shake=0.0):
    """wl: water surface as a floor count below the camera (0 = here)."""
    c.save(); c.translate(W / 2 + shake * S1(t, 41), H / 2 + shake * S1(t, 53)); c.rotate(spin); c.scale(zoom, zoom); c.drawRect(skia.Rect(-1600, -1600, 1600, 1600), fill('#59655F')); sz = lambda d: 900 / (1 + .62 * d)
    for i in range(floors, 0, -1): pass
    def level_(d): s = sz(d); return skia.Rect(-s, -s * .72, s, s * .72)
    last = min(floors, wl)
    c.drawRect(level_(last), fill('#2F3A30'))
    c.save(); c.clipRect(level_(last)); s = sz(last)
    for i in range(9): a = t * 1.6 + i * .7; r = s * (.15 + .11 * i); p = skia.Path(); p.addArc(skia.Rect(-r, -r * .72, r, r * .72), math.degrees(a) % 360, 150); c.drawPath(p, stroke(max(3, s * .02), '#C9D2BE' if i % 2 else '#1C241D', 170))
    for i, (kind, q) in enumerate((('chair', .5), ('plank', .72), ('plank', .4), ('box', .62))): a = t * 1.1 + i * 1.9; x, y = s * q * math.cos(a), s * q * .72 * math.sin(a); c.save(); c.translate(x, y); c.rotate(math.degrees(a) * 1.4); z = s / 520; c.scale(z, z); (c.drawRect(skia.Rect(-90, -16, 90, 16), fill('#8A6440')), c.drawRect(skia.Rect(-90, -16, 90, 16), stroke(7))) if kind == 'plank' else (c.drawRect(skia.Rect(-46, -46, 46, 46), fill('#A8553A' if kind == 'chair' else '#B59A6A')), c.drawRect(skia.Rect(-46, -46, 46, 46), stroke(7)), c.drawLine(-46, -60, 46, -60, stroke(16))); c.restore()
    c.restore()
    for d in range(int(math.floor(last)), -1, -1):
        for side in range(4):     # each floor: four short flights going round
            for j in range(6):
                d0 = d + side * .25 + j * .25 / 6
                if d0 > last: continue
                s0 = sz(d0); s1 = s0 * .72; c.save(); c.rotate(side * 90); hx, hy = (s0, s0 * .72) if side % 2 == 0 else (s0 * .72, s0); ix, iy = (s1, s1 * .72) if side % 2 == 0 else (s1 * .72, s1); a, b = j / 6, (j + 1) / 6; p = _poly([(lerp(-ix, ix, a), -iy), (lerp(-ix, ix, b), -iy), (lerp(-hx, hx, b), -hy), (lerp(-hx, hx, a), -hy)]); q = max(.25, 1 - .11 * d0); c.drawPath(p, fill(shade('#9AA49C' if j % 2 else '#88928A', q))); c.drawPath(p, stroke(max(2, 6 * s0 / 900))); c.restore()
        s1 = sz(d + .1) * .72; r = skia.Rect(-s1, -s1 * .72, s1, s1 * .72)
        if d < last: c.drawRect(r, stroke(max(4, 24 * s1 / 640))); c.drawRect(r, stroke(max(2, 13 * s1 / 640), shade('#A84A34', max(.35, 1 - .1 * d))))
    if act: act(c)
    c.restore(); light(c, amb, lamps, (-50, -50, W + 50, H + 50))
    if after: after(c)
    vignette(c, 1.0)


# ------------------------------------------------------------------ the lobby: glass entrance left, desk in the middle, stairs right
def lobby(c, t, wl, crack=1.0, car=None, lamp=1.0, spark=0.0):
    c.drawRect(skia.Rect(-900, -700, 3300, 1700), fill('#7C8B84')); [c.drawRect(skia.Rect(x, 60, x + 34, 1000), fill('#6D7C76')) for x in range(-300, 2600, 420)]; c.drawRect(skia.Rect(-900, -700, 3300, 60), fill('#A5AFA8')); c.drawLine(-900, 60, 3300, 60, stroke(8)); c.drawRect(skia.Rect(-900, 965, 3300, 1700), fill('#5C625C'))
    r = lambda a, b, q, w, h, lw=8: (c.drawRect(skia.Rect(a, b, q, w), fill(h)), c.drawRect(skia.Rect(a, b, q, w), stroke(lw)))
    c.drawRect(skia.Rect(-420, 180, 360, 965), lgrad(0, 180, 0, 965, ['#B9C6C6', '#8FA09C'])); yo = 965 - wl * 354
    c.save(); c.clipRect(skia.Rect(-420, 180, 360, 965)); [c.drawRect(skia.Rect(x, 180 + 60 * i % 170, x + 150, 965), fill('#93A19E')) for i, x in enumerate((-420, -200, 60, 240))]; c.drawRect(skia.Rect(-420, yo - 130, 360, 965), fill('#7A7A5E')); [c.drawLine(-420 + (i * 137 + t * 260) % 800, yo - 110 + i * 14, -330 + (i * 137 + t * 260) % 800, yo - 112 + i * 14, stroke(5, '#C9CDB6', 180)) for i in range(9)]
    if car: car(c)
    c.restore()
    for x in (-420, -160, 100, 360): c.drawLine(x, 180, x, 965, stroke(30)); c.drawLine(x, 180, x, 965, stroke(17, '#C4CBC6'))
    c.drawLine(-420, 180, 360, 180, stroke(30)); c.drawLine(-420, 180, 360, 180, stroke(17, '#C4CBC6')); g = random.Random(3)
    for cx, cy in ((-30, 520), (230, 610)):
        for i in range(11): a = i * .57 + g.random() * .3; L = g.uniform(60, 190) * crack; c.drawLine(cx, cy, cx + L * math.cos(a), cy + L * math.sin(a), stroke(4, '#F4FBFA', 230))
        if crack > .6: c.drawPath(_poly([(cx - 80, cy - 40), (cx - 10, cy - 100), (cx + 70, cy - 40), (cx + 50, cy + 80), (cx - 50, cy + 90)]), fill('#5E6A5E')) if cx < 100 else None
    r(560, 470, 700, 760, '#5B7B84'); S.text(c, 'EXIT', 630, 300, 1, '#FFFFFF'); r(1250, 720, 1650, 965, '#7A5B3C'); r(1225, 690, 1675, 726, '#C9C4B4'); r(1320, 360, 1580, 440, '#2E3F48'); S.sign_text(c, ['RECEPTION'], skia.Rect(1320, 360, 1580, 440), '#E8E2D0')
    lx = 960; c.drawLine(lx, 60, lx + 12 * S1(t, 2.2), 150, stroke(7)); c.drawOval(skia.Rect(lx - 60, 140, lx + 80, 190), fill('#FFF3C8' if lamp > .5 else '#7F8580')); c.drawOval(skia.Rect(lx - 60, 140, lx + 80, 190), stroke(7))
    for i in range(7): x = 1880 + i * 120; y = 965 - (i + 1) * 62; c.drawRect(skia.Rect(x, y, 3300, 1700), fill('#8F948C')); c.drawLine(x, y, 3300, y, stroke(7)); c.drawLine(x, y, x, y + 62, stroke(7)); c.drawLine(x, y + 8, x + 120, y + 8, stroke(6, '#B9BDB2'))
    if spark: [c.drawLine(lx + 10, 170, lx + 10 + 90 * math.cos(q * 1.3 + t * 40), 180 + 90 * abs(math.sin(q * 2.1 + t * 33)), stroke(5, '#FFE27A')) for q in range(7)]


def lobby_water(c, t, wl, items=True, rush=1.0, wave=0.0):
    y = 965 - wl * 354; p = skia.Path(); p.moveTo(-900, 1700)
    for x in range(-900, 3301, 40): p.lineTo(x, y + 12 * S1(t, 3.2, x * .011) + 7 * S1(t, 5.1, x * .023) - 190 * wave * math.exp(-((x - lerp(-300, 2100, wave)) / 260) ** 2) * (1 if 0 < wave < 1 else 0))
    p.lineTo(3300, 1700); p.close()
    if items:
        fl = lambda i, v=60: (t * v + i * 390) % 1500 + 330
        c.save(); c.translate(fl(0), y - 4); c.rotate(8 * S1(t, 1.4)); shape(c, _poly([(-60, 30), (-60, -110), (-44, -110), (-44, -20), (56, -20), (56, 30)]), '#A8553A', 7); c.restore(); c.save(); c.translate(fl(1.7), y + 10); c.rotate(6 * S1(t, 1.1, 2)); rr = skia.RRect.MakeRectXY(skia.Rect(-170, -86, 170, 40), 26, 26); c.drawRRect(rr, fill('#5B7B84')); c.drawRRect(rr, stroke(8)); c.restore(); c.save(); c.translate(fl(2.9, 80), y); c.rotate(70 + 12 * S1(t, 1.6)); shape(c, _poly([(-34, 0), (-26, -60), (26, -60), (34, 0)]), '#B4562E', 6); [c.drawPath(_poly([(0, -60), (q * 40, -130, q * 80, -120), (q * 36, -80, 0, -60)]), fill('#4E7A4A')) for q in (-1, .2, 1)]; c.restore()
        for i in range(5): c.save(); c.translate(fl(i * .8 + .4, 110), y + 2); c.rotate(12 * S1(t, 2, i)); c.drawRect(skia.Rect(-26, -5, 26, 5), fill('#F0EEE2')); c.drawRect(skia.Rect(-26, -5, 26, 5), stroke(4)); c.restore()
    c.drawPath(p, lgrad(0, y, 0, y + 420, [('#7C7A5C', 236), ('#4A4C3A', 250)])); c.drawPath(p, stroke(6, '#E9ECDF'))
    for i in range(16): x = (i * 211 + t * 330 * rush) % 3000 - 500; yy = y + 30 + (i * 53) % 230; c.drawLine(x, yy, x + 90, yy + 4, stroke(5, '#C6C8AE' if i % 2 else '#3F4232', 170))
    if rush: [c.drawCircle(300 + i * 34 + 14 * S1(t, 9, i), y - 6 + 10 * S1(t, 11, i * 2), 20 + 9 * S1(t, 7, i), fill('#EEF0E6', 220)) for i in range(9)]


def LOB(c, t, u, k, wl, act=None, after=None, amb='#8FA39A', shake=0.0, rot=0.0, vig=.9, items=True, rush=1.0, wave=0.0, lamps=(), back=None, **st):
    c.save(); cam(c, t, u, k, shake, rot); lobby(c, t, wl, **st)
    if back: back(c)
    y = 965 - wl * 354
    if act: F.under(c, y, act, .3)
    lobby_water(c, t, wl, items, rush, wave) if not act else (c.save(), lobby_water(c, t, wl, items, rush, wave), c.restore())
    light(c, amb, [(-30, 560, 1100, '#D3DEDC', .7)] + ([(960, 180, 800, '#FFF0C0', .7)] if st.get('lamp', 1) > .5 else []) + list(lamps), (-900, -700, 3300, 1700))
    if after: after(c)
    c.restore(); vignette(c, vig)


# ------------------------------------------------------------------ close-ups
def bokeh(c, t, a='#5E6E78', b='#1C2328', warm=0.0, seed=2):
    c.drawRect(skia.Rect(-900, -500, W + 900, H + 500), lgrad(0, 0, W, H, [a, b])); r = random.Random(seed)
    for i in range(9): x, y, q = r.uniform(0, W), r.uniform(0, H), r.uniform(120, 380); c.drawCircle(x, y, q, rgrad(x, y, q, [(mix('#B9CCD6', '#FFCF8A', warm), 46), (mix('#B9CCD6', '#FFCF8A', warm), 0)]))


def bars(c, bat, y=-346):
    for i in range(4): c.drawRect(skia.Rect(-180 + i * 14, y - 8 - i * 7, -169 + i * 14, y), fill('#FFFFFF' if i < 2 else '#5A6070'))
    c.drawRect(skia.Rect(128, y - 26, 180, y - 2), stroke(4, '#FFFFFF')); c.drawRect(skia.Rect(132, y - 22, 132 + 44 * bat, y - 6), fill('#FF4A3A' if bat < .1 else '#7ED08A')); c.drawRect(skia.Rect(180, y - 19, 186, y - 9), fill('#FFFFFF')); S.text(c, f'{round(bat * 100)}%', 86, y - 4, 25, '#FF6A5A' if bat < .1 else '#FFFFFF')


def scr_alert(c, t):
    f = S1(t, 13) > 0; c.drawRect(skia.Rect(-210, -410, 210, 410), fill('#C4242A' if f else '#6E1216')); bars(c, .62); p = _poly([(0, -270), (130, -50), (-130, -50)]); c.drawPath(p, fill('#FFD23F')); c.drawPath(p, stroke(12)); c.drawRect(skia.Rect(-10, -200, 10, -115), fill(LINE)); c.drawCircle(0, -84, 13, fill(LINE)); S.text(c, 'FLOOD', 0, 60, 96, '#FFFFFF'); S.text(c, 'WARNING', 0, 142, 70, '#FFFFFF')
    for i in range(3): c.drawPath(_poly([(-150, 230 + i * 44), (-75, 200 + i * 44, 0, 230 + i * 44), (75, 260 + i * 44, 150, 230 + i * 44)], False), stroke(14, '#FFFFFF', 220))


def scr_map(c, t, k):
    c.drawRect(skia.Rect(-210, -410, 210, 410), fill('#26323A')); r = random.Random(8)
    for i in range(9): c.drawLine(-210, -300 + i * 86, 210, -330 + i * 92, stroke(9, '#40505A')); c.drawLine(-190 + i * 56, -410, -210 + i * 58, 410, stroke(9, '#40505A'))
    c.save(); c.clipRect(skia.Rect(-210, -410, 210, 410)); x = lerp(-330, 40, k); p = _poly([(-900, -500), (x + 30, -500), (x + 90, -180 + 20 * S1(t, 5), x + 10, 0), (x + 120, 160, x + 20, 500), (-900, 500)]); c.drawPath(p, fill('#2F8FE0', 215)); c.drawPath(p, stroke(8, '#BFE3FF')); c.restore()
    q = .5 + .5 * S1(t, 9); c.drawCircle(110, 90, 24 + 34 * q, fill('#FF4A3A', int(110 * (1 - q) + 30))); c.drawCircle(110, 90, 19, fill('#FF4A3A')); c.drawCircle(110, 90, 19, stroke(6, '#FFFFFF')); S.text(c, 'YOU', 110, 48, 32, '#FFFFFF'); bars(c, .62); c.drawPath(_poly([(-150, -60), (-70, -60), (-70, -84), (-30, -44), (-70, -4), (-70, -28), (-150, -28)]), fill('#FFFFFF', 230))


def scr_msg(c, t, a=1.0):
    c.drawRect(skia.Rect(-210, -410, 210, 410), lgrad(0, -400, 0, 400, ['#24425E', '#101C2A'])); bars(c, .38); y = lerp(-520, -250, a); r = skia.RRect.MakeRectXY(skia.Rect(-194, y, 194, y + 480), 26, 26); c.drawRRect(r, fill('#F2F5F6')); c.drawRRect(r, stroke(5)); c.drawCircle(-150, y + 50, 24, fill('#E03A2E')); c.drawRect(skia.Rect(-155, y + 36, -145, y + 64), fill('#FFFFFF')); c.drawRect(skia.Rect(-164, y + 45, -136, y + 55), fill('#FFFFFF')); S.text(c, 'RESCUE ALERT', 26, y + 60, 32, '#7A2018')
    for i, l in enumerate(('RESCUE', 'OPERATIONS', 'SUSPENDED', 'UNTIL WATER', 'LEVELS', 'DECREASE')): S.text(c, l, 0, y + 140 + i * 60, 45 if i != 2 else 52, '#15181B' if i != 2 else '#C2261E')


def scr_low(c, t, bat=.04, dim=0.0, lit=False):
    c.drawRect(skia.Rect(-210, -410, 210, 410), fill('#120B0C')); bars(c, bat); q = .5 + .5 * S1(t, 6); c.drawRect(skia.Rect(-120, -100, 104, 20), stroke(13, '#FF4A3A', int(150 + 100 * q))); c.drawRect(skia.Rect(108, -66, 130, -14), fill('#FF4A3A')); c.drawRect(skia.Rect(-106, -86, -106 + 200 * max(.05, bat), 6), fill('#FF4A3A')); S.text(c, f'{round(bat * 100)}%', 0, 140, 104, '#FF6A5A')
    if lit: c.drawCircle(0, 270, 62, fill('#FFFFFF')); c.drawCircle(0, 270, 62, stroke(6, '#9FC3FF')); c.drawPath(_poly([(-20, 240), (20, 240), (12, 262), (12, 304), (-12, 304), (-12, 262)]), fill('#15181B'))
    if dim: c.drawRect(skia.Rect(-210, -410, 210, 410), fill('#000000', int(240 * dim)))


def phone(c, t, x, y, s, screen, ang=4, glowc='#9FC3FF', buzz=0.0, drops=0, seal=1.0, back=False, torch=0.0):
    """The phone, always inside its clear waterproof sleeve with the blue seal across the top."""
    c.save(); c.translate(x + buzz * 9 * S1(t, 90), y); c.rotate(ang + buzz * 1.2 * S1(t, 77)); c.scale(s, s); glow(c, 0, 0, 760, glowc, 80)
    sl = skia.RRect.MakeRectXY(skia.Rect(-268, -560, 268, 486), 40, 40); c.drawRRect(sl, fill('#CFE6EE', 74)); r = skia.RRect.MakeRectXY(skia.Rect(-226, -430, 226, 430), 54, 54); c.drawRRect(r, fill('#17181D')); c.drawRRect(r, stroke(12))
    if not back: q = skia.RRect.MakeRectXY(skia.Rect(-204, -404, 204, 404), 36, 36); c.save(); c.clipRRect(q, doAntiAlias=True); screen(c); c.restore(); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-60, -396, 60, -376), 10, 10), fill('#17181D'))
    c.drawPath(_poly([(-250, -470), (-120, -470), (-250, 60)]), fill('#FFFFFF', 46)); c.drawPath(_poly([(120, 470), (190, 470), (256, 200), (256, -60)]), fill('#FFFFFF', 34)); c.drawRRect(sl, stroke(9)); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-256, -548, 256, 474), 32, 32), stroke(4, '#FFFFFF', 170))
    b = skia.RRect.MakeRectXY(skia.Rect(-282, -556, 282, -482), 16, 16); c.drawRRect(b, fill('#2F7FC1')); c.drawRRect(b, stroke(9)); [c.drawLine(-250, -532 + i * 26, 250, -532 + i * 26, stroke(5, '#8FC6F0')) for i in range(2)]; q = skia.RRect.MakeRectXY(skia.Rect(-40, -574, 40, -466), 12, 12); c.drawRRect(q, fill('#E9EEF0')); c.drawRRect(q, stroke(7)); c.drawPath(_poly([(-16, -520), (-4, -504), (20, -538)], False), stroke(8, '#2E9E5B'))
    if torch: c.drawCircle(150, -350, 30, fill('#FFFFFF')); glow(c, 150, -350, 500, '#FFFFFF', 230 * torch)
    if drops:
        r = random.Random(4)
        for i in range(drops): dx, dy, q = r.uniform(-240, 240), (r.uniform(-450, 460) + t * r.uniform(8, 90)) % 930 - 460, r.uniform(7, 19); c.drawOval(skia.Rect(dx - q, dy - q * 1.2, dx + q, dy + q * 1.2), fill('#EAF6FA', 120)); c.drawOval(skia.Rect(dx - q, dy - q * 1.2, dx + q, dy + q * 1.2), stroke(3, '#4A5E68', 200)); c.drawCircle(dx - q * .3, dy - q * .4, q * .28, fill('#FFFFFF'))
    c.restore()


def handheld(c, x, y, s, rot=0.0, lit=0.0, back=False):
    """Small sleeved phone for medium shots, bottom centre at the hand, hero units."""
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s); r = skia.RRect.MakeRectXY(skia.Rect(-40, -140, 40, 16), 10, 10); c.drawRRect(r, fill('#CFE6EE', 150)); q = skia.RRect.MakeRectXY(skia.Rect(-28, -112, 28, 4), 8, 8); c.drawRRect(q, fill('#202024')); 
    if not back: c.drawRect(skia.Rect(-22, -102, 22, -8), fill('#BFE0FF' if lit else '#4E5A66'))
    c.drawRRect(q, stroke(5)); c.drawRRect(r, stroke(5)); c.drawRect(skia.Rect(-44, -142, 44, -126), fill('#2F7FC1')); c.drawRect(skia.Rect(-44, -142, 44, -126), stroke(5)); c.restore()


def torch(c, x, y, ang, s=1.0):
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s); r = skia.RRect.MakeRectXY(skia.Rect(-70, -26, 80, 26), 10, 10); c.drawRRect(r, fill('#2B2B30')); c.drawRRect(r, stroke(8)); shape(c, _poly([(80, -28), (124, -42), (124, 42), (80, 28)]), '#D8A422', 8); c.drawOval(skia.Rect(114, -40, 134, 40), fill('#FFF6D8')); c.drawRect(skia.Rect(-10, -34, 16, -24), fill('#C2261E')); c.restore()


# TV pictures, drawn in a 1920x1080 frame
def tv_static(c, t, a=1.0):
    r = random.Random(int(t * 30))
    for i in range(150): x, y = r.uniform(0, W), r.uniform(0, H); w = r.uniform(20, 170); c.drawRect(skia.Rect(x, y, x + w, y + r.uniform(4, 14)), fill(r.choice(['#FFFFFF', '#111111', '#8FA0AA']), int(170 * a)))


def tv_emergency(c, t):
    f = .5 + .5 * S1(t, 7); c.drawRect(skia.Rect(0, 0, W, H), fill(mix('#7E1418', '#B4222A', f))); [c.drawPath(_poly([(i * 240 - 120 + (t * 90) % 240, 0), (i * 240 + (t * 90) % 240, 0), (i * 240 - 90 + (t * 90) % 240, 110), (i * 240 - 210 + (t * 90) % 240, 110)]), fill('#FFD23F')) for i in range(10)]; [c.drawPath(_poly([(i * 240 - 120 + (t * 90) % 240, 970), (i * 240 + (t * 90) % 240, 970), (i * 240 - 90 + (t * 90) % 240, 1080), (i * 240 - 210 + (t * 90) % 240, 1080)]), fill('#FFD23F')) for i in range(10)]
    p = _poly([(960, 200), (1110, 460), (810, 460)]); c.drawPath(p, fill('#FFD23F')); c.drawPath(p, stroke(16)); c.drawRect(skia.Rect(948, 280, 972, 380), fill(LINE)); c.drawCircle(960, 418, 15, fill(LINE)); S.text(c, 'EMERGENCY', 960, 650, 170, '#FFFFFF'); S.text(c, 'BROADCAST', 960, 830, 170, '#FFFFFF')


def tv_map(c, t, k):
    c.drawRect(skia.Rect(0, 0, W, H), fill('#4E6A50')); r = random.Random(9); [c.drawPath(_poly([(x, 330), (x + 90, 330 - h, x + 200, 330), (x, 330)]), fill('#3E5641')) for x, h in ((60, 230), (300, 330), (560, 260), (1380, 220), (1600, 320))]; [c.drawLine(r.uniform(0, W), r.uniform(400, H), r.uniform(0, W), r.uniform(400, H), stroke(6, '#6C8A68')) for _ in range(14)]
    P = [(420, 150), (560, 330), (760, 420), (820, 600), (1060, 700), (1330, 760), (1560, 900), (1900, 960)]; riv = skia.Path(); riv.moveTo(*P[0]); [riv.lineTo(*q) for q in P[1:]]; c.drawPath(riv, stroke(26, '#3C78A8')); n = k * (len(P) - 1); i = int(n); g = skia.Path(); g.moveTo(*P[0]); [g.lineTo(*q) for q in P[1:i + 1]]
    if i < len(P) - 1: q = n - i; g.lineTo(lerp(P[i][0], P[i + 1][0], q), lerp(P[i][1], P[i + 1][1], q))
    for w, a in ((330, 120), (230, 160), (110, 255)): c.drawPath(g, stroke(w * (.4 + .6 * k), '#2F8FE0', a))
    c.drawRect(skia.Rect(330, 90, 510, 150), fill('#B9B4A6')); c.drawRect(skia.Rect(330, 90, 510, 150), stroke(9)); c.drawPath(_poly([(410, 90), (430, 118), (408, 128), (424, 150)], False), stroke(9, '#C2261E')); S.text(c, 'DAM', 420, 72, 56, '#FFFFFF')
    for j in range(12): x, y = 1240 + (j % 4) * 62, 640 + (j // 4) * 62; c.drawRect(skia.Rect(x, y, x + 44, y + 44), fill('#D9D4C4')); c.drawRect(skia.Rect(x, y, x + 44, y + 44), stroke(6))
    c.drawCircle(1350, 610, 20, fill('#FF4A3A')); c.drawCircle(1350, 610, 20 + 30 * (.5 + .5 * S1(t, 8)), stroke(8, '#FF4A3A')); c.drawRect(skia.Rect(0, 960, W, H), fill('#A81C22')); S.text(c, 'EXTREME FLOODING - ENTIRE REGION', 960, 1044, 70, '#FFFFFF')


def tv_up(c, t):
    c.drawRect(skia.Rect(0, 0, W, H), fill('#A81C22')); r = lambda *a: (c.drawRect(skia.Rect(*a[:4]), fill(a[4])), c.drawRect(skia.Rect(*a[:4]), stroke(14))); r(420, 260, 860, 940, '#E9E4D4'); [r(480 + i * 130, 320 + j * 120, 560 + i * 130, 390 + j * 120, '#33434E') for i in range(3) for j in range(4)]; c.drawPath(_poly([(300, 900), (520, 850, 700, 900), (900, 950, 1000, 900), (1000, 1080), (300, 1080)]), fill('#2F8FE0')); y = -26 * S1(t, 6); p = _poly([(1330, 230 + y), (1530, 460 + y), (1410, 460 + y), (1410, 900 + y), (1250, 900 + y), (1250, 460 + y), (1130, 460 + y)]); c.drawPath(p, fill('#FFFFFF')); c.drawPath(p, stroke(16)); S.text(c, 'HIGHER GROUND', 960, 170, 120, '#FFFFFF')


def tv_lift(c, t):
    c.drawRect(skia.Rect(0, 0, W, H), fill('#E9E4D4')); r = lambda *a: (c.drawRect(skia.Rect(*a[:4]), fill(a[4])), c.drawRect(skia.Rect(*a[:4]), stroke(16))); r(640, 160, 1280, 860, '#9DA5A8'); c.drawLine(960, 160, 960, 860, stroke(14)); [(c.drawCircle(x, 380, 52, fill('#33434E')), c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x - 62, 446, x + 62, 700), 40, 40), fill('#33434E'))) for x in (800, 1120)]; c.drawCircle(960, 510, 440, stroke(64, '#D21F26')); c.drawLine(650, 200, 1270, 820, stroke(64, '#D21F26')); S.text(c, 'DO NOT USE ELEVATORS', 960, 1050, 96, '#A81C22')


def tv_off(c, t, t0):
    k = K(t, t0, .28); c.drawRect(skia.Rect(0, 0, W, H), fill('#0B0F12')); h = 540 * (1 - K(t, t0, .12)); w = 960 * (1 - K(t, t0 + .1, .2))
    if k < 1: c.drawRect(skia.Rect(960 - w, 540 - h - 4, 960 + w, 540 + h + 4), fill('#F4FAFF')); 
    if t < t0 + .7: glow(c, 960, 540, 90, '#FFFFFF', 255 * (1 - K(t, t0 + .3, .4)))
