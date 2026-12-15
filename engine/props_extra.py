"""More icons and table documents for travel, history, adventure and science stories.
Icons are drawn about 300 px wide around (0, 0), like engine/props.py. Registered into ICONS / DOCS at import."""
import math
import skia
from .kit import *
from .i18n import T
from .props import soft_shadow, textlines, bills


def _sc():
    from . import sets  # sets registers scenery; import it first to avoid a circular import
    from . import scenery
    return scenery


# ---------------------------------------------------------------- animals
def draw_camel(c, t=0.0, walking=True, col='#C9975A', saddle='#8A1F2A', flip=False, s=1.0):
    """Side-view camel facing right, feet on y=+150. Reused by icon 'camel' and the 'caravan' shot."""
    c.save(); c.scale(-s if flip else s, s)
    ph = t * 4.2 if walking else 0; sw = lambda k: math.sin(ph + k) * 22 if walking else 0
    for (x, k, dark) in ((-90, 0.0, True), (60, math.pi, True), (-60, math.pi, False), (88, 0.0, False)):  # legs, back pair first
        cc = shade(col, .8) if dark else col; lift = max(0, math.cos(ph + k)) * 14 if walking else 0
        p = skia.Path(); p.moveTo(x, 40); p.lineTo(x + sw(k) * .6, 96 - lift); p.lineTo(x + sw(k), 150 - lift * .6)
        c.drawPath(p, ink(20, INK)); c.drawPath(p, ink(11, cc)); c.drawOval(skia.Rect(x + sw(k) - 13, 146 - lift * .6, x + sw(k) + 17, 158 - lift * .6), fp(INK))
    tail = skia.Path(); tail.moveTo(-132, 20); tail.quadTo(-168, 40, -158, 90 + 8 * math.sin(t * 3)); c.drawPath(tail, ink(10, INK)); c.drawPath(tail, ink(5, shade(col, .8)))
    body = skia.Path(); body.addRRect(skia.RRect.MakeRectXY(skia.Rect(-140, -30, 130, 80), 52, 52)); shape(c, body, col, LW)
    for hx_ in (-52, 38):
        h = skia.Path(); h.moveTo(hx_ - 52, -24); h.quadTo(hx_, -112, hx_ + 52, -24); h.close(); shape(c, h, col, LW)
    c.save(); c.clipPath(body, doAntiAlias=True); sh = skia.Path(body); sh.offset(0, -26); c.drawPath(skia.Op(body, sh, skia.PathOp.kDifference_PathOp), fp(shade(col, .78))); c.restore(); c.drawPath(body, ink(LW))
    neck = skia.Path(); neck.moveTo(96, 0); neck.quadTo(150, -20, 140, -90); neck.quadTo(138, -130, 150, -148); neck.lineTo(188, -140); neck.quadTo(176, -110, 180, -80); neck.quadTo(190, 0, 130, 40); neck.close(); shape(c, neck, col, LW)
    head = skia.Path(); head.addRRect(skia.RRect.MakeRectXY(skia.Rect(140, -170, 236, -128), 20, 20)); shape(c, head, col, LW)
    c.drawCircle(184, -156, 5, fp(INK)); c.drawLine(214, -134, 228, -134, ink(3.5)); ear = skia.Path(); ear.moveTo(150, -168); ear.lineTo(146, -190); ear.lineTo(166, -172); c.drawPath(ear, ink(5))
    bl = skia.Path(); bl.addRRect(skia.RRect.MakeRectXY(skia.Rect(-110, -44, 100, -8), 14, 14)); shape(c, bl, saddle, LW * .8)
    c.drawLine(-110, -26, 100, -26, ink(4, '#E8B84A')); c.restore()


def draw_horse(c, t=0.0, galloping=True, col='#8A5A38', mane='#2A1E16', flip=False, s=1.0):
    c.save(); c.scale(-s if flip else s, s); ph = t * 9 if galloping else 0
    for (x, k, dark) in ((-100, 0.0, True), (70, math.pi, True), (-70, math.pi, False), (100, 0.0, False)):
        cc = shade(col, .8) if dark else col; sw = math.sin(ph + k) * (34 if galloping else 0); lift = max(0, math.cos(ph + k)) * (26 if galloping else 0)
        p = skia.Path(); p.moveTo(x, 20); p.lineTo(x + sw * .5, 84 - lift); p.lineTo(x + sw, 146 - lift * .6); c.drawPath(p, ink(18, INK)); c.drawPath(p, ink(9, cc)); c.drawRect(skia.Rect(x + sw - 9, 140 - lift * .6, x + sw + 11, 154 - lift * .6), fp(INK))
    tail = skia.Path(); tail.moveTo(-128, -20); tail.quadTo(-190, -10 + 10 * math.sin(t * 6), -176, 70); tail.quadTo(-150, 20, -118, 0); tail.close(); shape(c, tail, mane, LW * .7)
    body = skia.Path(); body.addRRect(skia.RRect.MakeRectXY(skia.Rect(-136, -50, 128, 60), 46, 46)); shape(c, body, col, LW)
    neck = skia.Path(); neck.moveTo(70, -40); neck.quadTo(130, -60, 150, -150); neck.lineTo(204, -140); neck.quadTo(186, -50, 130, 30); neck.close(); shape(c, neck, col, LW)
    head = skia.Path(); head.moveTo(150, -160); head.lineTo(236, -118); head.quadTo(240, -96, 220, -92); head.lineTo(168, -104); head.quadTo(144, -120, 150, -160); head.close(); shape(c, head, col, LW)
    c.drawCircle(184, -128, 5, fp(INK)); ear = skia.Path(); ear.moveTo(156, -158); ear.lineTo(154, -188); ear.lineTo(176, -160); c.drawPath(ear, ink(5))
    mn = skia.Path(); mn.moveTo(150, -158); mn.quadTo(120, -150, 90, -100); mn.quadTo(110, -108, 118, -90); mn.quadTo(140, -110, 160, -120); mn.close(); shape(c, mn, mane, LW * .6)
    st = skia.Path(); st.addRRect(skia.RRect.MakeRectXY(skia.Rect(-40, -58, 40, -28), 10, 10)); shape(c, st, '#8A1F2A', LW * .7); c.restore()


def ic_camel(c, t, o): c.save(); c.translate(-20, -10); c.scale(.95, .95); draw_camel(c, t, o.get('walk', True)); c.restore()
def ic_horse(c, t, o): c.save(); c.translate(-20, 0); c.scale(.9, .9); draw_horse(c, t, o.get('gallop', True)); c.restore()


def ic_falcon(c, t, o):
    fl = math.sin(t * 5) * 20; body = skia.Path(); body.moveTo(-90, 10); body.quadTo(0, -50, 100, 0); body.quadTo(0, 40, -90, 10); shape(c, body, '#8A6A44', LW)
    for sg in (-1, 1):
        w = skia.Path(); w.moveTo(-10 * sg, -10); w.quadTo(sg * 90, -90 - fl, sg * 190, -40 - fl * 1.4); w.quadTo(sg * 110, -20, sg * 20, 20); w.close(); shape(c, w, '#6A4A2E', LW * .9)
    hd = skia.Path(); hd.addCircle(100, -6, 24); shape(c, hd, '#F2E8D0', LW * .8); poly(c, [(122, -8), (146, 4), (122, 4)], '#E8B84A', LW * .6); c.drawCircle(106, -12, 4, fp(INK))
    poly(c, [(-90, 10), (-150, 30), (-140, 0)], '#6A4A2E', LW * .8)


# ---------------------------------------------------------------- nature
def ic_palm(c, t, o): c.save(); c.translate(-20, 160); c.scale(.62, .62); _s = _sc(); palm = _s.palm; palm(c, 0, 0, 1.0, 40); c.restore()
def ic_cactus(c, t, o): c.save(); c.translate(0, 150); c.scale(1.0, 1.0); _s = _sc(); cactus = _s.cactus; cactus(c, 0, 0, 1.0); c.restore()
def ic_tree(c, t, o): c.save(); c.translate(0, 150); _s = _sc(); round_tree = _s.round_tree; round_tree(c, 0, 0, 300); c.restore()
def ic_pyramid(c, t, o): _s = _sc(); pyramid = _s.pyramid; pyramid(c, 0, 130, 320, 250, '#E2BE7C', '#B8935A')
def ic_tent(c, t, o): c.save(); c.translate(0, 140); _s = _sc(); bedouin_tent = _s.bedouin_tent; bedouin_tent(c, 0, 0, 1.1); c.restore()


def ic_mountain(c, t, o):
    poly(c, [(-170, 140), (-40, -110), (30, 20), (90, -60), (180, 140)], '#7C98C0', LW); poly(c, [(-40, -110), (-72, -50), (-50, -64), (-30, -42), (-8, -62), (10, -34)], '#FFFFFF', LW * .7)
    poly(c, [(-40, -110), (30, 20), (-10, 140), (-30, 20)], shade('#7C98C0', .78), 0)


def ic_sun(c, t, o):
    for i in range(12): a = i * math.pi / 6 + t * .3; c.drawLine(math.cos(a) * 100, math.sin(a) * 100, math.cos(a) * 150, math.sin(a) * 150, ink(LW * 1.5, '#F2B84A'))
    circ(c, 0, 0, 84, '#FFE27A', LW)


def ic_moon(c, t, o):
    p = skia.Path(); p.addCircle(0, 0, 100); q = skia.Path(); q.addCircle(54, -24, 86); m = skia.Op(p, q, skia.PathOp.kDifference_PathOp); shape(c, m, '#F3EDD3', LW)
    for (x, y, r) in ((-24, 28, 7), (-46, -20, 5)): c.drawCircle(x, y, r, fp('#D9D2B4'))


def ic_star(c, t, o):
    p = skia.Path()
    for i in range(10): r = 120 if i % 2 == 0 else 52; a = -math.pi / 2 + i * math.pi / 5; (p.moveTo if i == 0 else p.lineTo)(r * math.cos(a), r * math.sin(a))
    p.close(); shape(c, p, '#FFE27A', LW)


def ic_fire(c, t, o):
    fl = 1 + .06 * math.sin(t * 9)
    for (sc, col) in ((1, '#E8602C'), (.72, '#FF9A3C'), (.4, '#FFE27A')):
        p = skia.Path(); p.moveTo(0, 130); p.cubicTo(-120 * sc, 100, -110 * sc, -20, -30 * sc, -80 * fl * sc - 20); p.cubicTo(-10 * sc, -40, 20 * sc, -60, 10 * sc, -150 * sc * fl + 60 * (1 - sc)); p.cubicTo(80 * sc, -70, 130 * sc, 90, 0, 130); p.close(); shape(c, p, col, LW if sc == 1 else 0)


def ic_campfire(c, t, o):
    for a in (-24, 24): c.save(); c.translate(0, 120); c.rotate(a); rect(c, -110, -16, 110, 16, '#7A5232', LW * .8, r=14); c.restore()
    c.save(); c.translate(0, 20); c.scale(.8, .8); ic_fire(c, t, o); c.restore()


def ic_explosion(c, t, o):
    p = skia.Path(); n = 16
    for i in range(n * 2): r = 150 if i % 2 == 0 else 80; a = i * math.pi / n; (p.moveTo if i == 0 else p.lineTo)(r * math.cos(a), r * math.sin(a))
    p.close(); shape(c, p, '#FF9A3C', LW); q = skia.Path()
    for i in range(n * 2): r = 90 if i % 2 == 0 else 46; a = i * math.pi / n + .1; (q.moveTo if i == 0 else q.lineTo)(r * math.cos(a), r * math.sin(a))
    q.close(); shape(c, q, '#FFE27A', LW * .8)


def ic_lightning(c, t, o): poly(c, [(20, -150), (-80, 10), (-10, 10), (-40, 150), (90, -30), (20, -30)], '#FFE27A', LW)
def ic_gem(c, t, o):
    poly(c, [(-110, -30), (-60, -90), (60, -90), (110, -30), (0, 120)], '#5AD0F0', LW); c.drawLine(-110, -30, 110, -30, ink(LW * .6)); c.drawLine(-60, -90, -30, -30, ink(LW * .5)); c.drawLine(60, -90, 30, -30, ink(LW * .5)); c.drawLine(-30, -30, 0, 120, ink(LW * .5)); c.drawLine(30, -30, 0, 120, ink(LW * .5))


# ---------------------------------------------------------------- history / adventure
def ic_sword(c, t, o):
    c.save(); c.rotate(-30); poly(c, [(-14, 20), (-14, -140), (0, -172), (14, -140), (14, 20)], '#D8DCE8', LW); c.drawLine(0, -140, 0, 14, ink(LW * .4, '#9AA0B4'))
    rect(c, -56, 18, 56, 40, '#E8B84A', LW); rect(c, -11, 40, 11, 104, '#6A3A24', LW * .8); circ(c, 0, 112, 16, '#E8B84A', LW * .8); c.restore()


def ic_shield(c, t, o):
    p = skia.Path(); p.moveTo(-110, -110); p.lineTo(110, -110); p.quadTo(120, 40, 0, 140); p.quadTo(-120, 40, -110, -110); shape(c, p, o.get('color', '#8A1F2A'), LW)
    c.save(); c.clipPath(p, doAntiAlias=True); c.drawRect(skia.Rect(-4, -110, 110, 140), fp(shade(o.get('color', '#8A1F2A'), .8))); c.restore(); c.drawPath(p, ink(LW)); circ(c, 0, -10, 36, '#E8B84A', LW * .8)


def ic_crown(c, t, o):
    poly(c, [(-120, 60), (-130, -70), (-60, -10), (0, -100), (60, -10), (130, -70), (120, 60)], '#E8B84A', LW); rect(c, -122, 50, 122, 96, shade('#E8B84A', .9), LW)
    for (x, cc) in ((-70, '#C8242C'), (0, '#2F7AC8'), (70, '#C8242C')): circ(c, x, 74, 14, cc, LW * .6)


def ic_scroll(c, t, o):
    c.save(); c.rotate(-8); rect(c, -90, -120, 90, 120, '#F2E4BE', LW); circ(c, -90, -120, 20, '#E6D4A2', LW * .8); circ(c, 90, 120, 20, '#E6D4A2', LW * .8); circ(c, -90, 120, 20, '#E6D4A2', LW * .8); circ(c, 90, -120, 20, '#E6D4A2', LW * .8)
    for i in range(7): c.drawLine(-60, -80 + i * 26, 60 - (i % 3) * 18, -80 + i * 26, ink(LW * .4, '#8E7A52'))
    c.restore()


def ic_compass(c, t, o):
    circ(c, 0, 0, 130, '#E8D8A8', LW * 1.2); circ(c, 0, 0, 108, '#F6EED4', LW * .6); a = math.sin(t * 1.5) * .25
    for i in range(8): ang = i * math.pi / 4; c.drawLine(math.cos(ang) * 96, math.sin(ang) * 96, math.cos(ang) * 108, math.sin(ang) * 108, ink(LW * .6))
    c.save(); c.rotate(math.degrees(a)); poly(c, [(0, -96), (16, 0), (-16, 0)], '#C8242C', LW * .7); poly(c, [(0, 96), (16, 0), (-16, 0)], '#F4EFE2', LW * .7); c.restore(); c.drawCircle(0, 0, 8, fp(INK))


def ic_ship(c, t, o):
    b = math.sin(t * 2) * 4; c.save(); c.translate(0, b)
    hull = skia.Path(); hull.moveTo(-150, 40); hull.lineTo(150, 40); hull.quadTo(120, 120, 60, 124); hull.lineTo(-90, 124); hull.quadTo(-130, 110, -150, 40); hull.close(); shape(c, hull, '#7A4A2A', LW)
    line(c, 0, 40, 0, -150, 12, INK); line(c, -76, 40, -76, -70, 9, INK)
    s1 = skia.Path(); s1.moveTo(8, -140); s1.quadTo(120, -60, 8, 30); s1.close(); shape(c, s1, '#F4EFE2', LW * .8)
    s2 = skia.Path(); s2.moveTo(-70, -62); s2.quadTo(-26, -20, -70, 26); s2.close(); shape(c, s2, '#F4EFE2', LW * .7); c.restore()
    for i in range(4): c.drawLine(-170 + i * 90, 138, -130 + i * 90, 138, ink(5, '#8FC8EE'))


def ic_castle(c, t, o):
    rect(c, -140, -30, 140, 140, '#C8BCA4', LW); crenel(c, -140, 140, -30, '#C8BCA4', 6, LW, 26)
    for sx in (-1, 1):
        rect(c, sx * 140 - 38, -90, sx * 140 + 38, 140, '#C8BCA4', LW); crenel(c, sx * 140 - 44, sx * 140 + 44, -90, '#C8BCA4', 3, LW, 26)
    _s = _sc(); arch_door = _s.arch_door; arch_door(c, 0, 140, 70, 110, '#2A1E1A', '#6A5A4A', LW * .8)
    line(c, 0, -30, 0, -130, 8, INK); poly(c, [(0, -130), (56, -112), (0, -94)], '#C8242C', LW * .7)


def crenel(c, x0, x1, ytop, col, n, lw, h): _sc().crenel(c, x0, x1, ytop, col, n, lw, h)


def ic_dome(c, t, o):
    """Dome-and-minaret skyline (a generic mosque / old-city silhouette)."""
    rect(c, -90, 10, 90, 140, '#EFE6CE', LW); p = skia.Path(); p.moveTo(-90, 10); p.cubicTo(-100, -110, 100, -110, 90, 10); p.close(); shape(c, p, '#4EA0A8', LW)
    line(c, 0, -60, 0, -120, 8, INK); circ(c, 0, -126, 9, '#E8B84A', LW * .6)
    for sx in (-1, 1):
        rect(c, sx * 140 - 18, -60, sx * 140 + 18, 140, '#EFE6CE', LW); poly(c, [(sx * 140 - 24, -60), (sx * 140, -120), (sx * 140 + 24, -60)], '#4EA0A8', LW); circ(c, sx * 140, -128, 6, '#E8B84A', LW * .5)
        rect(c, sx * 140 - 26, -16, sx * 140 + 26, -2, '#D8CBAA', LW * .6)
    _s = _sc(); arch_door = _s.arch_door; arch_door(c, 0, 140, 56, 90, '#2A4A5A', '#8A6A44', LW * .8)


def ic_treasure(c, t, o):
    rect(c, -120, -20, 120, 120, '#8A5A32', LW, r=10); p = skia.Path(); p.moveTo(-120, -20); p.cubicTo(-120, -110, 120, -110, 120, -20); p.close(); shape(c, p, '#9A6A3E', LW)
    c.drawLine(-120, 20, 120, 20, ink(LW * .7)); rect(c, -14, 0, 14, 44, '#E8B84A', LW * .7)
    for k in range(5): circ(c, -80 + k * 40, -34 - (k % 2) * 6, 14, '#E8B84A', LW * .5)
    c.drawLine(-60, -20, -60, 120, ink(LW * .6, '#5A3A22')); c.drawLine(60, -20, 60, 120, ink(LW * .6, '#5A3A22'))


def ic_skull(c, t, o):
    p = skia.Path(); p.addOval(skia.Rect(-100, -130, 100, 40)); shape(c, p, '#F4EFE2', LW); rect(c, -56, 20, 56, 100, '#F4EFE2', LW, r=14)
    for sx in (-1, 1): c.drawOval(skia.Rect(sx * 44 - 26, -70, sx * 44 + 26, -16), fp(INK))
    poly(c, [(-10, 0), (10, 0), (0, -20)], INK, LW * .4)
    for i in range(-2, 3): c.drawLine(i * 24, 52, i * 24, 100, ink(LW * .6))


def ic_globe(c, t, o):
    circ(c, 0, 0, 130, '#3E78C8', LW * 1.2); c.save(); c.clipPath(skia.Path.Circle(0, 0, 130), doAntiAlias=True)
    for (x, y, rx, ry) in ((-40, -30, 60, 44), (50, 40, 44, 56), (0, -90, 30, 20)): c.drawOval(skia.Rect(x - rx, y - ry, x + rx, y + ry), fp('#4EA85A'))
    for k in (-60, 0, 60): c.drawLine(-130, k, 130, k, ink(2.5, '#FFFFFF', 120))
    c.restore(); c.drawOval(skia.Rect(-50, -130, 50, 130), ink(2.5, '#FFFFFF', 130))


def ic_key(c, t, o):
    c.save(); c.rotate(-30); circ(c, 0, -90, 44, '#E8B84A', LW); circ(c, 0, -90, 18, '#F3E6C8', LW * .5); rect(c, -12, -50, 12, 120, '#E8B84A', LW * .8); rect(c, 12, 70, 50, 90, '#E8B84A', LW * .7); rect(c, 12, 36, 38, 56, '#E8B84A', LW * .7); c.restore()


def ic_rocket(c, t, o):
    c.save(); c.rotate(35); p = skia.Path(); p.moveTo(0, -150); p.cubicTo(70, -80, 60, 40, 40, 80); p.lineTo(-40, 80); p.cubicTo(-60, 40, -70, -80, 0, -150); p.close(); shape(c, p, '#F4EFE2', LW)
    circ(c, 0, -40, 24, '#5AB4E8', LW * .8); poly(c, [(-40, 40), (-84, 100), (-40, 80)], '#C8242C', LW * .8); poly(c, [(40, 40), (84, 100), (40, 80)], '#C8242C', LW * .8)
    fl = 1 + .15 * math.sin(t * 14); poly(c, [(-24, 80), (0, 80 + 70 * fl), (24, 80)], '#FF9A3C', LW * .7); c.restore()


def ic_flag(c, t, o):
    line(c, -70, 150, -70, -140, 13, INK); line(c, -70, 150, -70, -140, 7, '#8A5A32'); p = skia.Path(); p.moveTo(-70, -140)
    for i in range(1, 8): p.lineTo(-70 + i * 28, -140 + 10 * math.sin(t * 6 + i))
    for i in range(7, 0, -1): p.lineTo(-70 + i * 28, -30 + 10 * math.sin(t * 6 + i))
    p.lineTo(-70, -30); p.close(); shape(c, p, o.get('color', '#C8242C'), LW)


def ic_oil(c, t, o):
    p = skia.Path(); p.moveTo(0, -150); p.cubicTo(30, -80, 110, -20, 100, 50); p.cubicTo(92, 120, 20, 140, 0, 140); p.cubicTo(-20, 140, -92, 120, -100, 50); p.cubicTo(-110, -20, -30, -80, 0, -150); p.close(); shape(c, p, '#1E1C26', LW)
    c.drawPath(skia.Path.Polygon([(-50, 60), (-70, 20), (-56, -20)], False), ink(8, '#FFFFFF', 150))


def ic_question(c, t, o): label(c, "?", 0, 100, 330, '#F2B84A', font=MARKER, align='center', stroke=14, skew=0)
def ic_check(c, t, o):
    circ(c, 0, 0, 120, '#5FCB72', LW * 1.2); p = skia.Path(); p.moveTo(-56, 6); p.lineTo(-16, 46); p.lineTo(62, -40); c.drawPath(p, ink(24, '#FFFFFF'))
def ic_cross(c, t, o):
    circ(c, 0, 0, 120, '#E8554E', LW * 1.2); c.drawLine(-48, -48, 48, 48, ink(24, '#FFFFFF')); c.drawLine(48, -48, -48, 48, ink(24, '#FFFFFF'))
def ic_magnifier(c, t, o):
    circ(c, -20, -20, 90, '#DDF0FF', LW * 1.2); c.drawLine(44, 44, 130, 130, ink(26, INK)); c.drawLine(44, 44, 130, 130, ink(14, '#8A5A32')); c.drawArc(skia.Rect(-90, -90, 50, 50), 200, 60, False, ink(8, '#FFFFFF', 200))
def ic_camera(c, t, o):
    rect(c, -120, -60, 120, 90, '#3A3A46', LW, r=18); rect(c, -40, -90, 40, -60, '#3A3A46', LW * .8, r=8); circ(c, 0, 15, 56, '#6AB0E0', LW); circ(c, 0, 15, 26, '#1E3A5A', LW * .6); c.drawCircle(-12, 4, 8, fp((255, 255, 255), 200)); circ(c, 86, -34, 9, '#C8242C', LW * .5)
def ic_anchor(c, t, o):
    line(c, 0, -120, 0, 90, 18, INK); line(c, 0, -120, 0, 90, 9, '#8A92A8'); circ(c, 0, -134, 18, '#8A92A8', LW * .8); line(c, -50, -70, 50, -70, 16, INK); line(c, -50, -70, 50, -70, 8, '#8A92A8')
    a = skia.Path(); a.addArc(skia.Rect(-100, -10, 100, 150), 10, 160); c.drawPath(a, ink(22, INK)); c.drawPath(a, ink(11, '#8A92A8'))
def ic_balance(c, t, o):
    line(c, 0, -130, 0, 120, 14, INK); line(c, 0, -130, 0, 120, 7, '#8A6A3A'); line(c, -120, -90, 120, -90, 12, INK); line(c, -120, -90, 120, -90, 6, '#C9A04A')
    for sx in (-1, 1): line(c, sx * 120, -90, sx * 120, 0, 4); p = skia.Path(); p.addArc(skia.Rect(sx * 120 - 60, -30, sx * 120 + 60, 50), 0, 180); shape(c, p, '#E8B84A', LW * .8)
    oval(c, -60, 112, 60, 136, '#8A6A3A', LW * .8)
def ic_book_open(c, t, o):
    for sx in (-1, 1):
        p = skia.Path(); p.moveTo(0, -80); p.quadTo(sx * 70, -100, sx * 130, -70); p.lineTo(sx * 130, 90); p.quadTo(sx * 70, 70, 0, 100); p.close(); shape(c, p, '#F6EED4', LW)
        for k in range(5): c.drawLine(sx * 14, -40 + k * 24, sx * 100, -50 + k * 24, ink(LW * .35, '#8E7A52'))
def ic_wheat(c, t, o):
    line(c, 0, 140, 0, -100, 8, '#B8923A')
    for i in range(6):
        y = -90 + i * 28; c.save(); c.translate(0, y); 
        for sx in (-1, 1): c.save(); c.rotate(sx * 28); c.drawOval(skia.Rect(-8 + sx * 8, -34, 8 + sx * 8, 0), fp('#E8B84A')); c.drawOval(skia.Rect(-8 + sx * 8, -34, 8 + sx * 8, 0), ink(LW * .5)); c.restore()
        c.restore()
def ic_dates(c, t, o):
    for (x, y) in ((-60, 20), (0, 50), (60, 10), (-20, -30), (30, -40)): c.save(); c.translate(x, y); c.rotate((x + y) % 40 - 20); oval(c, -26, -42, 26, 42, '#6A3A24', LW * .8); c.drawOval(skia.Rect(-12, -30, -2, -6), fp('#B87A5A', 180)); c.restore()
def ic_drum(c, t, o):
    p = skia.Path(); p.addRRect(skia.RRect.MakeRectXY(skia.Rect(-110, -50, 110, 100), 24, 24)); shape(c, p, '#8A3A2A', LW); oval(c, -110, -80, 110, -20, '#F2E4BE', LW)
    for i in range(-2, 3): c.drawLine(i * 44, -20, i * 44 + 22, 100, ink(LW * .5, '#E8B84A'))
    c.save(); c.rotate(-30 + 10 * math.sin(t * 8)); line(c, 110, -140, 20, -60, 10, '#6A3A24'); c.restore()
def ic_hourglass2(c, t, o): from .props import ic_hourglass; ic_hourglass(c, t, o)
def ic_handshake(c, t, o):
    for sx, col in ((-1, '#3B4660'), (1, '#8A3A3A')): poly(c, [(sx * 150, -40), (sx * 70, -50), (sx * 20, 0), (sx * 40, 60), (sx * 150, 50)], col, LW * .8)
    circ(c, 0, 10, 48, '#E6BE8E', LW)
    for k in range(3): c.drawLine(-30 + k * 28, -20, -20 + k * 26, 40, ink(LW * .5))


EXTRA_ICONS = dict(camel=ic_camel, horse=ic_horse, falcon=ic_falcon, palm=ic_palm, cactus=ic_cactus, tree=ic_tree, pyramid=ic_pyramid, tent=ic_tent, mountain=ic_mountain,
                   sun=ic_sun, moon=ic_moon, star=ic_star, fire=ic_fire, campfire=ic_campfire, explosion=ic_explosion, lightning=ic_lightning, gem=ic_gem, sword=ic_sword,
                   shield=ic_shield, crown=ic_crown, scroll=ic_scroll, compass=ic_compass, ship=ic_ship, castle=ic_castle, dome=ic_dome, treasure=ic_treasure, skull=ic_skull,
                   globe=ic_globe, key=ic_key, rocket=ic_rocket, flag=ic_flag, oil=ic_oil, question=ic_question, check=ic_check, cross=ic_cross, magnifier=ic_magnifier,
                   camera=ic_camera, anchor=ic_anchor, balance=ic_balance, book_open=ic_book_open, wheat=ic_wheat, dates=ic_dates, drum=ic_drum, handshake=ic_handshake)


# ---------------------------------------------------------------- documents
def doc_scroll(c, o, t, ring=0.0):
    """Ancient parchment scroll with a title and handwritten-looking lines."""
    soft_shadow(c, -222, -392, 242, 412); rect(c, -230, -380, 230, 380, '#EAD7A4', LW)
    for sy in (-380, 380):
        oval(c, -250, sy - 26, 250, sy + 26, '#D8BF86', LW); circ(c, -250, sy, 22, '#8A5A32', LW * .8); circ(c, 250, sy, 22, '#8A5A32', LW * .8)
    head = o.get('title', T('scroll_title')); label(c, head, 0, -250, fit_size(head, 70, 400, FONT_HAND), '#5A3A1E', font=FONT_HAND, align='center', skew=0)
    c.drawLine(-160, -214, 160, -214, ink(4, '#8A6A3A'))
    txt = o.get('text', ''); y = -140
    if txt:
        for ln in wrap(txt, 46, 380)[:6]: r_ = is_rtl(ln); label(c, ln, 190 if r_ else -190, y, 46, '#4A3418', align='right' if r_ else 'left', skew=0); y += 66
    textlines(c, -190, y + 10, 190, max(0, int((330 - y) // 44)), 44, '#8E7A52', 7)
    if ring > 0:
        rg = skia.Path(); rg.addArc(skia.Rect(-220, -170, 220, 40), -170, 356 * ease(ring)); c.drawPath(rg, ink(11, RED))
    sl = skia.Path(); sl.addCircle(110, 300, 40); shape(c, sl, '#B0262E', LW * .8); st_ = skia.Path()
    for i in range(10): r_ = 22 if i % 2 == 0 else 9; a_ = -math.pi / 2 + i * math.pi / 5; (st_.moveTo if i == 0 else st_.lineTo)(110 + r_ * math.cos(a_), 300 + r_ * math.sin(a_))
    st_.close(); c.drawPath(st_, fp('#F2D88C'))


def doc_decree(c, o, t, ring=0.0):
    o = dict(o); o.setdefault('title', T('decree')); doc_scroll(c, o, t, ring)


def doc_treasure_map(c, o, t, ring=0.0):
    soft_shadow(c, -302, -272, 322, 292); p = skia.Path(); p.moveTo(-310, -270)
    for i in range(1, 12): p.lineTo(-310 + i * 56, -270 + (10 if i % 2 else -6))
    p.lineTo(310, 270)
    for i in range(11, 0, -1): p.lineTo(-310 + i * 56, 270 + (-10 if i % 2 else 6))
    p.lineTo(-310, 270); p.close(); shape(c, p, '#E8D3A0', LW)
    c.save(); c.clipPath(p, doAntiAlias=True)
    isl = skia.Path(); isl.moveTo(-200, 120); isl.quadTo(-240, 20, -140, -40); isl.quadTo(-60, -120, 40, -60); isl.quadTo(160, -30, 140, 60); isl.quadTo(100, 160, -60, 150); isl.close(); c.drawPath(isl, fp('#C9B27A')); c.drawPath(isl, ink(LW * .7, '#6A4A2A'))
    for (mx, my) in ((-80, -10), (-40, -30), (20, -10)): poly(c, [(mx - 28, my + 30), (mx, my - 30), (mx + 28, my + 30)], '#9A8A62', LW * .5)
    for (px, py) in ((-120, 90), (-60, 40)): c.drawCircle(px, py, 4, fp('#6A4A2A'))
    path = skia.Path(); path.moveTo(-150, 110); path.cubicTo(-90, 60, -40, 120, 20, 70); path.cubicTo(60, 40, 90, 90, 110, 40); c.drawPath(path, ink(5, '#C8242C')); c.restore()
    c.drawLine(96, 26, 124, 54, ink(14, '#C8242C')); c.drawLine(124, 26, 96, 54, ink(14, '#C8242C'))
    t_ = o.get('title', T('treasure_map')); label(c, t_, 0, -222, fit_size(t_, 56, 480, FONT_HAND), '#5A3A1E', font=FONT_HAND, align='center', skew=0)
    c.save(); c.translate(-230, 190); c.rotate(math.degrees(math.sin(t) * .1)); circ(c, 0, 0, 40, '#F6EED4', LW * .7); poly(c, [(0, -34), (8, 0), (-8, 0)], '#C8242C', LW * .5); poly(c, [(0, 34), (8, 0), (-8, 0)], INK, LW * .5); c.restore()


def doc_tablet(c, o, t, ring=0.0):
    soft_shadow(c, -222, -302, 242, 322); p = skia.Path(); p.addRRect(skia.RRect.MakeRectXY(skia.Rect(-230, -300, 230, 300), 120, 120)); shape(c, p, '#A8A290', LW)
    c.save(); c.clipPath(p, doAntiAlias=True); sh = skia.Path(p); sh.offset(26, 18); c.drawPath(skia.Op(p, sh, skia.PathOp.kDifference_PathOp), fp('#C2BCA8'))
    c.restore(); c.drawPath(p, ink(LW))
    head = o.get('title', T('tablet_title')); label(c, head, 0, -170, fit_size(head, 56, 340, FONT_HAND), '#4A4638', font=FONT_HAND, align='center', skew=0)
    import random; r = random.Random(4)
    for row in range(6):
        for k in range(5):
            x = -150 + k * 66; y = -90 + row * 66; sh_ = r.choice((0, 1, 2, 3))
            if sh_ == 0: c.drawLine(x, y, x + 40, y, ink(7, '#5A5648'))
            elif sh_ == 1: c.drawLine(x, y - 20, x + 40, y + 20, ink(7, '#5A5648')); c.drawLine(x + 40, y - 20, x, y + 20, ink(7, '#5A5648'))
            elif sh_ == 2: c.drawCircle(x + 20, y, 16, ink(6, '#5A5648'))
            else: c.drawLine(x + 20, y - 24, x + 20, y + 24, ink(7, '#5A5648')); c.drawLine(x, y, x + 40, y, ink(5, '#5A5648'))
    if o.get('text'): label(c, o['text'], 0, 260, fit_size(o['text'], 40, 360), '#3A3628', align='center', skew=0)


def doc_coin(c, o, t, ring=0.0):
    soft_shadow(c, -222, -222, 242, 242); circ(c, 0, 0, 210, '#E8B84A', LW * 1.3); circ(c, 0, 0, 176, '#F2CE62', LW * .7)
    for i in range(36): a = i * math.pi / 18; c.drawLine(math.cos(a) * 186, math.sin(a) * 186, math.cos(a) * 204, math.sin(a) * 204, ink(LW * .5, '#B8862A'))
    txt = o.get('text', '1'); label(c, txt, 0, 40, fit_size(txt, 150, 300, MARKER), '#B8862A', font=MARKER, align='center', skew=0)
    c.drawArc(skia.Rect(-130, -130, 130, 130), 200, 70, False, ink(10, '#FFF3B0', 200))


def doc_postcard(c, o, t, ring=0.0):
    soft_shadow(c, -302, -202, 322, 222); rect(c, -310, -210, 310, 210, '#FBF7EA', LW)
    rect(c, -280, -180, 20, 180, '#8FB5D0', LW * .7); poly(c, [(-280, 180), (-180, 20), (-110, 110), (-30, -40), (20, 180)], '#5A7A5A', LW * .6); circ(c, -210, -110, 26, '#FFE27A', LW * .6)
    c.drawLine(40, -180, 40, 180, ink(3, '#8E8878')); rect(c, 200, -180, 290, -90, '#F2D6C8', LW * .7); label(c, o.get('title', ''), 150, -120, 30, '#C8242C', align='center', skew=0)
    txt = o.get('text', ''); y = -40
    for ln in wrap(txt, 38, 220)[:4]: r_ = is_rtl(ln); label(c, ln, 280 if r_ else 60, y, 38, '#2A44A8', align='right' if r_ else 'left', skew=-0.06); y += 54


EXTRA_DOCS = dict(scroll=doc_scroll, decree=doc_decree, treasure_map=doc_treasure_map, tablet=doc_tablet, coin=doc_coin, postcard=doc_postcard)
