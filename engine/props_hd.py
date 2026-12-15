"""PRO 3.2 detailed vehicles: ships, trucks / cars, aircraft - the same ink outline (LW), flat fills with a soft vertical shade, ~400 px wide around (0, 0),
side view (aircraft also in 'fly' perspective).  They replace the emoji-like symbols behind the old names (container_ship, warship, jet, truck ...);
the old drawings stay available as <name>_legacy.  Every drawer takes (c, t, o): o may carry col / water (False = no sea) / load / n (container columns).
HD_CATS lists them by category; engine/library.py holds the full description + allowed environments."""
import math
import skia
from .kit import fp, sp, ink, shape, rect, circ, oval, poly, line, shade, linear, LW, INK

WHITE = '#F4F4F0'; RED = '#C8242C'; NAVY = '#27415F'; STEEL = '#8E98A8'; GLASS = '#9ED6F0'; TIRE = '#23232B'; HUB = '#B8BCC8'; YEL = '#F2C14E'; OLIVE = '#6E7B52'
CONT = ('#E8761E', '#2F7AC8', '#C8242C', '#F2B01E', '#4FA86A', '#8A5AA8', '#E8E2D0', '#2A9AA8')


def _grad(y0, y1, col, k=.82):
    return sp(linear(0, y0, 0, y1, [skia.Color4f(*[v / 255 for v in _rgb(shade(col, 1.12))], 1), skia.Color4f(*[v / 255 for v in _rgb(shade(col, k))], 1)]))


def _rgb(h): h = h.lstrip('#'); return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def gp(c, pts, col, y0, y1, w=LW, k=.82):
    p = skia.Path()
    for i, (x, y) in enumerate(pts): (p.moveTo if i == 0 else p.lineTo)(x, y)
    p.close(); paint = _grad(y0, y1, col, k); paint.setAntiAlias(True); shape(c, p, paint, w); return p


def gr(c, x0, y0, x1, y1, col, w=LW, r=0, k=.82):
    p = skia.Path()
    if r: p.addRRect(skia.RRect.MakeRectXY(skia.Rect(x0, y0, x1, y1), r, r))
    else: p.addRect(skia.Rect(x0, y0, x1, y1))
    paint = _grad(y0, y1, col, k); paint.setAntiAlias(True); shape(c, p, paint, w); return p


def wheel(c, x, y, r, t=0, spin=True):
    circ(c, x, y, r, TIRE, LW); circ(c, x, y, r * .58, '#6B7080', LW * .5); circ(c, x, y, r * .3, HUB, LW * .5)
    a = (t * 6 if spin else 0)
    for k in range(5): line(c, x, y, x + r * .5 * math.cos(a + k * 1.2566), y + r * .5 * math.sin(a + k * 1.2566), 2.2, INK)


def sea(c, t, x0=-260, x1=260, top=58, depth=70, amp=5):
    """water band in front of a hull: translucent body + animated crest lines, faded at both ends so it blends into any background."""
    c.saveLayer(skia.Rect(x0 - 4, top - 12, x1 + 4, top + depth + 4), None)
    p = skia.Path(); p.moveTo(x0, top)
    n = 26
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n; p.lineTo(x, top + amp * math.sin(x * .045 + t * 2.4))
    p.lineTo(x1, top + depth); p.lineTo(x0, top + depth); p.close()
    c.drawPath(p, sp(linear(0, top, 0, top + depth, [skia.Color4f(.25, .55, .8, .88), skia.Color4f(.1, .3, .55, .95)])))
    c.drawPath(p, ink(LW * .6, '#173A5C'))
    for k in range(5):
        xx = x0 + 40 + k * (x1 - x0 - 60) / 4 + 12 * math.sin(t * 1.3 + k); yy = top + 22 + (k % 2) * 20
        c.drawLine(xx, yy, xx + 34, yy, ink(4, '#BFE6FF'))
    m = skia.Paint(); m.setShader(skia.GradientShader.MakeLinear(points=[(x0, 0), (x1, 0)], colors=[skia.Color4f(0, 0, 0, 0), skia.Color4f(0, 0, 0, 1), skia.Color4f(0, 0, 0, 1), skia.Color4f(0, 0, 0, 0)], positions=[0, .16, .84, 1]))
    m.setBlendMode(skia.BlendMode.kDstIn); c.drawRect(skia.Rect(x0 - 4, top - 12, x1 + 4, top + depth + 4), m); c.restore()


def reflection(c, x0, x1, top, col, depth=30):
    c.save(); c.clipRect(skia.Rect(x0, top, x1, top + depth)); c.drawRect(skia.Rect(x0, top, x1, top + depth), fp(col, 70)); c.restore()


# ===================================================================== SHIPS
def _containers(c, x0, base, cols, rows, w=44, h=30, seed=0):
    for r in range(rows):
        for k in range(cols):
            col = CONT[(k * 3 + r * 5 + seed) % len(CONT)]; xx = x0 + k * w; yy = base - (r + 1) * h
            gr(c, xx, yy, xx + w - 2, yy + h, col, LW * .55)
            for i in range(1, 4): line(c, xx + i * (w - 2) / 4, yy + 4, xx + i * (w - 2) / 4, yy + h - 4, 1.6, shade(col, .6))


def ic_container_ship_hd(c, t, o):
    """Container ship: red-bottomed steel hull, stacked containers in colour rows, white bridge tower aft with funnel, bow flare, bulbous bow, sea + wake."""
    b = math.sin(t * 1.7) * 3; c.save(); c.translate(0, b)
    hull = [(-205, 10), (190, 10), (232, -8), (205, 62), (-190, 62)]
    gp(c, hull, NAVY, 10, 62)
    gp(c, [(-190, 44), (205, 44), (200, 62), (-190, 62)], RED, 44, 62, w=0)
    c.drawPath(skia.Path().moveTo(-190, 62).lineTo(-205, 10).lineTo(232, -8).lineTo(205, 62).lineTo(-190, 62), ink(LW))
    line(c, -200, 20, 220, 20, 3, '#EDEDED', 120)
    for i in range(9): circ(c, -160 + i * 36, 30, 3.4, '#E7EEF7', 1.5)
    gr(c, -190, 4, 200, 12, '#4A5A70', LW * .6)                                 # deck edge / bulwark
    _containers(c, -176, 4, 6, 3, seed=int(o.get('n', 0))); _containers(c, -176 + 44, 4 - 90, 4, 1, seed=3)
    gr(c, 110, -82, 188, 4, '#F2F2EC', LW * .9)                                  # accommodation block
    for r in range(4):
        for k in range(4): gr(c, 118 + k * 17, -66 + r * 17, 130 + k * 17, -56 + r * 17, GLASS, 1.8, k=.9)
    gr(c, 100, -104, 192, -80, '#F7F7F2', LW * .9); gr(c, 106, -98, 186, -88, '#7FC3E6', 1.8)  # bridge wing windows
    gr(c, 140, -128, 160, -104, '#C8242C', LW * .7); line(c, 150, -128, 150, -150, 3.4, INK); line(c, 138, -140, 162, -140, 2.6, INK)
    gr(c, 124, -112, 140, -104, '#F2F2EC', 2)
    if o.get('water', True):
        reflection(c, -210, 235, 62, '#0B2540', 12); c.restore(); sea(c, t, -265, 270, 54, 64, 5)
        for i in range(3): c.drawLine(-205 - i * 22, 54 + i * 6, -235 - i * 22, 54 + i * 6, ink(4, '#EAF6FF'))
    else: c.restore()


def ic_tanker_hd(c, t, o):
    """Oil tanker: long low hull, flush deck with pipe manifold + valves, tank domes, tall white bridge aft, orange funnel, red/black hull."""
    b = math.sin(t * 1.5) * 3; c.save(); c.translate(0, b)
    hull = [(-215, 22), (205, 22), (236, 10), (208, 66), (-195, 66)]
    gp(c, hull, '#3A3F4C', 22, 66)
    gp(c, [(-195, 46), (208, 46), (208, 66), (-195, 66)], '#B0262E', 46, 66, w=0)
    c.drawPath(skia.Path().moveTo(-195, 66).lineTo(-215, 22).lineTo(236, 10).lineTo(208, 66).lineTo(-195, 66), ink(LW))
    gr(c, -208, 12, 215, 24, '#5C6E48', LW * .8)                                 # main deck
    line(c, -190, 14, 196, 14, 3, '#D8D8C8', 130)
    for k in range(5):                                                           # cargo tank hatches
        x = -170 + k * 68; gr(c, x, 4, x + 40, 14, '#7B8A60', LW * .5)
        circ(c, x + 20, 4, 8, '#8E9C72', LW * .5)
    line(c, -200, -6, 140, -6, 6, INK); line(c, -200, -6, 140, -6, 3, '#C9CED8')  # pipe run
    for k in range(9): line(c, -190 + k * 36, -6, -190 + k * 36, 12, 4, INK)
    for x in (-100, 20): gr(c, x - 6, -22, x + 6, -6, '#B0262E', 2.2)
    gr(c, 120, -92, 198, 16, '#F2F2EC', LW * .9)
    for r in range(4):
        for k in range(4): gr(c, 128 + k * 17, -76 + r * 18, 140 + k * 17, -66 + r * 18, GLASS, 1.8, k=.9)
    gr(c, 108, -112, 204, -90, '#F7F7F2', LW * .9); gr(c, 114, -106, 198, -97, '#7FC3E6', 1.8)
    gr(c, 156, -138, 180, -112, '#E8761E', LW * .8); gr(c, 156, -138, 180, -130, '#18161B', 0)
    line(c, 130, -112, 130, -134, 3.2, INK)
    for k in range(3): c.drawCircle(168 + 6 * math.sin(t * 2 + k), -148 - k * 20 - (t * 14 + k * 9) % 12, 8 + k * 4, fp('#D8DCE4', 90 - k * 22))
    if o.get('water', True):
        reflection(c, -215, 240, 66, '#0B2540', 12); c.restore(); sea(c, t, -270, 275, 58, 62, 5)
    else: c.restore()


def ic_cargo_ship_hd(c, t, o):
    """General cargo / bulk ship: two white cranes on deck, hatch covers with cargo, forward bridge, funnel aft."""
    b = math.sin(t * 1.9) * 3; c.save(); c.translate(0, b)
    gp(c, [(-200, 16), (190, 16), (224, 2), (196, 62), (-182, 62)], '#2F6F6A', 16, 62)
    gp(c, [(-182, 44), (196, 44), (196, 62), (-182, 62)], '#8E2A2A', 44, 62, w=0)
    c.drawPath(skia.Path().moveTo(-182, 62).lineTo(-200, 16).lineTo(224, 2).lineTo(196, 62).lineTo(-182, 62), ink(LW))
    gr(c, -190, 8, 200, 18, '#556070', LW * .6)
    for x in (-150, -40):
        gr(c, x, -14, x + 70, 8, '#8A7A5A', LW * .6)
        for k in range(4): line(c, x + 8 + k * 16, -12, x + 8 + k * 16, 6, 2, '#5A4A2E')
    for x in (-110, 0):
        gr(c, x - 8, -60, x + 8, 8, '#F2F2EC', LW * .7); line(c, x, -58, x + 62, -92, 4.4, INK); line(c, x, -58, x + 62, -92, 2.2, '#F2C14E'); line(c, x + 62, -92, x + 62, -34, 2, INK)
    gr(c, 96, -72, 168, 8, '#F2F2EC', LW * .9)
    for r in range(3):
        for k in range(3): gr(c, 106 + k * 20, -58 + r * 20, 120 + k * 20, -46 + r * 20, GLASS, 1.8, k=.9)
    gr(c, 88, -94, 176, -72, '#F7F7F2', LW * .9); gr(c, 94, -88, 170, -79, '#7FC3E6', 1.8)
    gr(c, 120, -116, 140, -94, '#C8242C', LW * .7)
    if o.get('water', True):
        reflection(c, -205, 228, 62, '#0B2540', 12); c.restore(); sea(c, t, -255, 262, 54, 64, 5)
    else: c.restore()


def ic_warship_hd(c, t, o):
    """Naval warship (grey): raked bow, forward gun turret, mast with radar, funnel, missile deck, helicopter pad aft, sea + wake."""
    b = math.sin(t * 1.6) * 3; c.save(); c.translate(0, b)
    gp(c, [(-210, 6), (170, 6), (236, -12), (196, 60), (-190, 60)], '#7E8798', 6, 60)
    c.drawPath(skia.Path().moveTo(-190, 60).lineTo(-210, 6).lineTo(170, 6).lineTo(236, -12).lineTo(196, 60).lineTo(-190, 60), ink(LW))
    line(c, -205, 16, 214, 16, 3, '#C9D0DC', 110)
    for i in range(8): gr(c, -150 + i * 42, 26, -138 + i * 42, 38, '#505868', 1.8)
    gr(c, -200, -6, -60, 8, '#9AA3B2', LW * .8); gr(c, -190, -10, -70, -4, '#D9B84A', 2, k=.9)    # helipad deck + marking
    circ(c, -130, -2, 12, '#C9D0DC', 2); line(c, -138, -2, -122, -2, 2, INK)
    gp(c, [(-60, -4), (150, -4), (126, -50), (-30, -50)], '#8E97A8', -50, -4, w=LW * .9)             # superstructure
    for k in range(7): gr(c, -22 + k * 22, -36, -10 + k * 22, -24, GLASS, 1.6, k=.9)
    gp(c, [(-10, -50), (96, -50), (84, -78), (6, -78)], '#9AA3B2', -78, -50, w=LW * .8)
    gr(c, 24, -112, 40, -78, '#6A7384', LW * .7); line(c, 32, -112, 32, -146, 3.6, INK); line(c, 14, -134, 52, -134, 3, INK)
    oval(c, 54, -108, 92, -96, '#A8B0BE', LW * .6); line(c, 73, -96, 73, -78, 2.4, INK)                  # radar
    gr(c, 100, -66, 120, -50, '#5C6474', LW * .7)
    gr(c, 140, -8, 178, 6, '#6A7384', LW * .7); line(c, 170, -2, 222, -10, 9, INK); line(c, 170, -2, 222, -10, 5, '#8A93A4')  # main gun
    if o.get('water', True):
        reflection(c, -212, 240, 60, '#0B2540', 12); c.restore(); sea(c, t, -270, 275, 52, 64, 5)
    else: c.restore()


# ===================================================================== ROAD VEHICLES
def _cab(c, x, col, t, flip=False):
    gp(c, [(x, 52), (x, -16), (x + 18, -64), (x + 76, -64), (x + 104, -14), (x + 118, -2), (x + 118, 52)], col, -64, 52, w=LW)
    gp(c, [(x + 22, -54), (x + 72, -54), (x + 94, -16), (x + 22, -16)], '#B6E0F4', -54, -16, w=LW * .7, k=.9)
    line(c, x + 46, -54, x + 46, -16, 2, INK); gr(c, x + 20, -6, x + 42, 0, '#D0D4DC', 2)                # window split, door handle
    gr(c, x + 100, 6, x + 118, 22, '#FFF1A8', 2.6, r=4)                                                      # headlamp
    gr(c, x + 108, 30, x + 122, 40, '#4A4F5C', 2.6); gr(c, x + 14, 2, x + 98, 48, shade(col, .94), 0)
    line(c, x + 14, 2, x + 98, 2, 2, INK, 140); line(c, x + 56, 2, x + 56, 48, 2, INK, 140)


def ic_truck_hd(c, t, o):
    """Heavy truck: blue cab with windshield + door + headlamp + bumper, white box trailer with ribs + rear doors, dual rear axles, fuel tank, mud flaps."""
    col = o.get('col', '#2F6ACB'); box = o.get('color', '#F4F4EE'); b = math.sin(t * 14) * 1.2; c.save(); c.translate(0, b)
    gr(c, -250, -90, 70, 44, box, LW)
    for k in range(1, 8): line(c, -250 + k * 40, -84, -250 + k * 40, 38, 2, shade(box, .8))
    gr(c, -250, -90, 70, -76, shade(box, .86), LW * .6); gr(c, -250, 30, 70, 46, '#555B68', LW * .8)
    gr(c, -256, -64, -246, 24, '#D8D8D0', LW * .6)
    gr(c, -226, 46, 40, 58, '#2A2D38', LW * .7)                                                              # chassis
    _cab(c, 60, col, t)
    gr(c, 74, 18, 100, 40, '#A8AEBA', 2.4, r=3)                                                              # fuel tank
    for x in (-180, -112): wheel(c, x, 62, 32, t)
    wheel(c, 108, 62, 32, t); gr(c, -214, 72, -204, 94, '#2A2D38', 2)
    if o.get('stripe', True): gr(c, -250, -8, 70, 4, shade(col, 1.05), LW * .5)
    c.restore()


def ic_tanker_truck_hd(c, t, o):
    """Fuel tanker truck: silver oval tank with hazard diamond, ladder + hatches, cab and 3 axles."""
    col = o.get('col', '#C8242C'); b = math.sin(t * 14) * 1.2; c.save(); c.translate(0, b)
    p = skia.Path(); p.addRRect(skia.RRect.MakeRectXY(skia.Rect(-250, -80, 66, 40), 56, 56)); pa = _grad(-80, 40, '#C9CFD9', .68); pa.setAntiAlias(True); shape(c, p, pa, LW)
    for k in range(1, 4): c.drawLine(-250 + k * 79, -76, -250 + k * 79, 36, ink(2.2, '#7A8292'))
    for k in range(3): gr(c, -200 + k * 80, -90, -176 + k * 80, -78, '#8A93A4', 2.4)
    poly(c, [(-100, -26), (-80, -46), (-60, -26), (-80, -6)], '#F2C14E', 2.6); line(c, -80, -38, -80, -22, 2.6, INK)
    line(c, -238, -66, -238, 34, 3, INK); line(c, -228, -66, -228, 34, 3, INK)
    gr(c, -226, 40, 40, 54, '#2A2D38', LW * .7)
    _cab(c, 60, col, t)
    for x in (-190, -122, -54): wheel(c, x, 62, 30, t)
    wheel(c, 108, 62, 32, t); c.restore()


def ic_car_hd(c, t, o):
    """Passenger car (sedan): tinted windows with pillars, doors + handles, headlamp, taillight, bumpers, alloy wheels, ground shadow."""
    col = o.get('col', '#2F6ACB'); b = math.sin(t * 12) * 1.0; c.save(); c.translate(0, b)
    gp(c, [(-150, 46), (-150, 8), (-128, 0), (-86, -60), (24, -60), (84, 0), (146, 8), (150, 46)], col, -60, 46)
    gp(c, [(-82, -50), (-8, -50), (-8, -6), (-118, -6)], '#A8DAF0', -50, -6, w=LW * .7, k=.9)
    gp(c, [(2, -50), (22, -50), (68, -6), (2, -6)], '#A8DAF0', -50, -6, w=LW * .7, k=.9)
    line(c, -8, -50, -8, 44, 3.2, INK); line(c, 2, -50, 2, -6, 3.2, INK)
    line(c, -100, -2, -100, 40, 2, INK, 140); gr(c, -28, 6, -4, 12, '#E4E8EE', 2); gr(c, -126, 6, -102, 12, '#E4E8EE', 2)
    gr(c, 128, 8, 150, 24, '#FFF1A8', 2.6, r=4); gr(c, -152, 8, -138, 22, RED, 2.6, r=4)
    gr(c, 140, 32, 154, 44, '#4A4F5C', 2.6); gr(c, -154, 32, -140, 44, '#4A4F5C', 2.6)
    for x in (-92, 92): wheel(c, x, 52, 28, t)
    c.restore()


def ic_pickup_hd(c, t, o):
    """Pickup truck: crew cab + open load bed with a crate."""
    col = o.get('col', '#C8242C'); b = math.sin(t * 12) * 1.0; c.save(); c.translate(0, b)
    gp(c, [(-160, 46), (-160, -20), (-30, -20), (-30, 46)], col, -20, 46)
    gr(c, -150, -12, -40, 0, shade(col, .72), 2.4)
    gr(c, -120, -34, -64, -20, '#8A5A3A', 2.4); line(c, -120, -27, -64, -27, 2, INK)
    gp(c, [(-30, 46), (-30, -4), (0, -4), (28, -56), (96, -56), (126, -4), (150, 6), (150, 46)], col, -56, 46)
    gp(c, [(8, -46), (88, -46), (112, -6), (8, -6)], '#A8DAF0', -46, -6, w=LW * .7, k=.9)
    line(c, 48, -46, 48, 42, 3, INK); gr(c, 30, 6, 44, 12, '#E4E8EE', 2); gr(c, 126, 8, 150, 24, '#FFF1A8', 2.6, r=4)
    gr(c, 136, 32, 154, 44, '#4A4F5C', 2.6)
    for x in (-100, 84): wheel(c, x, 52, 30, t)
    c.restore()


# ===================================================================== AIRCRAFT
def _fuselage(c, col, y0=-34, y1=34, nose=205, tail=-205):
    p = skia.Path(); p.moveTo(tail, y0 + 6); p.cubicTo(tail + 70, y0 - 2, nose - 120, y0 - 6, nose - 40, y0 + 8)
    p.cubicTo(nose + 10, y0 + 20, nose + 6, y1 - 14, nose - 40, y1 - 4)
    p.cubicTo(nose - 120, y1 + 6, tail + 60, y1 + 2, tail, y1 - 12); p.close()
    pa = _grad(y0, y1, col, .74); pa.setAntiAlias(True); shape(c, p, pa, LW); return p


def ic_airliner_hd(c, t, o):
    """Passenger jet (side view): long fuselage with window row + cockpit glass, swept wing with engine, tail fin + tailplane, nose gear and main gear, livery stripe."""
    col = o.get('col', '#F2F2F4'); acc = o.get('acc', '#C8242C'); c.save(); c.rotate(o.get('rot', 0))
    gp(c, [(-182, -20), (-210, -112), (-150, -112), (-70, -20)], acc, -112, -20)                      # tail fin
    gp(c, [(-200, 4), (-120, 4), (-176, -10), (-216, -14)], shade(col, .85), -14, 4, w=LW * .9)       # tailplane
    p = _fuselage(c, col)
    c.save(); c.clipPath(p); gr(c, -230, 8, 230, 20, acc, 0); gr(c, -230, 20, 230, 26, shade(acc, .7), 0); c.restore(); c.drawPath(p, ink(LW))
    for k in range(16): gr(c, -150 + k * 15, -18, -141 + k * 15, -6, '#8FCBE8', 1.4, r=2)
    gp(c, [(124, -20), (178, -12), (176, -2), (118, -4)], '#7FC3E6', -20, -2, w=LW * .7, k=.9)         # cockpit
    gp(c, [(-30, 14), (-96, 112), (-60, 112), (62, 16)], shade(col, .9), 14, 112, w=LW)               # wing
    gr(c, 6, 20, 68, 52, '#C4C9D2', LW * .9, r=14); oval(c, 52, 24, 72, 48, '#6A7080', LW * .8); line(c, 18, 36, 56, 36, 2, INK, 140)  # engine
    line(c, 100, 32, 100, 58, 5, INK); wheel(c, 100, 66, 13, t, False)
    line(c, -26, 34, -26, 58, 6, INK); wheel(c, -26, 68, 16, t, False); wheel(c, -48, 68, 16, t, False)
    c.restore()


def ic_cargo_plane_hd(c, t, o):
    """Cargo aircraft: deep belly, high T-tail, upper cargo-door line, 4 engines under a high wing, no passenger windows (a few cockpit glass panes)."""
    col = o.get('col', '#9AA6B6'); c.save(); c.rotate(o.get('rot', 0))
    gp(c, [(-176, -26), (-210, -118), (-130, -118), (-80, -26)], shade(col, .9), -118, -26)
    gp(c, [(-232, -118), (-110, -118), (-110, -106), (-232, -106)], shade(col, .8), -118, -106, w=LW * .8)
    p = _fuselage(c, col, -42, 44, 205, -210); c.save(); c.clipPath(p); gr(c, -230, 14, 230, 22, '#C8242C', 0); c.restore(); c.drawPath(p, ink(LW))
    line(c, -110, -34, -110, 20, 2.6, INK); line(c, -110, -34, -40, -34, 2.6, INK); line(c, -40, -34, -40, 20, 2.6, INK)
    gp(c, [(120, -28), (182, -18), (178, -6), (112, -8)], '#7FC3E6', -28, -6, w=LW * .7, k=.9)
    gp(c, [(-40, -24), (-112, -92), (-70, -92), (70, -24)], shade(col, 1.0), -92, -24)                    # high wing
    for x in (-20, 38):
        gr(c, x - 22, -20, x + 22, 10, '#C4C9D2', LW * .8, r=10); oval(c, x + 12, -16, x + 30, 8, '#6A7080', LW * .7)
    for x in (-72, -40): wheel(c, x, 72, 15, t, False)
    line(c, -56, 44, -56, 60, 6, INK); wheel(c, 120, 66, 13, t, False); line(c, 120, 36, 120, 56, 5, INK)
    c.restore()


def ic_fighter_hd(c, t, o):
    """Military fighter: olive-grey body, delta-swept wings, twin tail fins, canopy, intake, afterburner nozzle, roundel."""
    col = o.get('col', '#7C8794'); c.save(); c.rotate(o.get('rot', -6))
    gp(c, [(-170, -4), (-200, -76), (-150, -76), (-100, -4)], shade(col, .85), -76, -4)
    gp(c, [(-30, 6), (-130, 100), (-70, 104), (80, 10)], shade(col, .88), 6, 104)
    p = skia.Path(); p.moveTo(-190, -10); p.lineTo(-100, -26); p.lineTo(70, -22); p.lineTo(214, 8); p.lineTo(80, 28); p.lineTo(-100, 26); p.lineTo(-190, 14); p.close()
    pa = _grad(-26, 28, col, .74); pa.setAntiAlias(True); shape(c, p, pa, LW)
    gp(c, [(-196, -6), (-214, -6), (-214, 10), (-196, 10)], '#4A505C', -6, 10, w=LW * .8); line(c, -214, 2, -232, 2, 5, '#FF9A3C')
    gp(c, [(20, -22), (74, -22), (110, -4), (30, -4)], '#7FC3E6', -22, -4, w=LW * .8, k=.9)
    gp(c, [(60, 24), (110, 24), (126, 12), (60, 8)], '#3F4552', 8, 24, w=LW * .7)
    circ(c, -56, 2, 10, '#F4F4F0', 2.4); circ(c, -56, 2, 5, RED, 1.6)
    gp(c, [(10, -22), (-60, -66), (-30, -66), (50, -22)], shade(col, .8), -66, -22, w=LW * .8)
    c.restore()


HD_ICONS = dict(container_ship_hd=ic_container_ship_hd, tanker_hd=ic_tanker_hd, cargo_ship_hd=ic_cargo_ship_hd, warship_hd=ic_warship_hd,
                truck_hd=ic_truck_hd, tanker_truck_hd=ic_tanker_truck_hd, car_hd=ic_car_hd, pickup_hd=ic_pickup_hd,
                airliner_hd=ic_airliner_hd, cargo_plane_hd=ic_cargo_plane_hd, fighter_hd=ic_fighter_hd)
HD_CATS = dict(ships=['container_ship_hd', 'tanker_hd', 'cargo_ship_hd', 'warship_hd'], road=['truck_hd', 'tanker_truck_hd', 'car_hd', 'pickup_hd'], aircraft=['airliner_hd', 'cargo_plane_hd', 'fighter_hd'])
