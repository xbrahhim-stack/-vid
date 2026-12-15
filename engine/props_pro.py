"""PRO 3.0 graphic library: vehicles, buildings, everyday objects, money & evidence, nature & animals, tools & equipment.
Every icon is hand-drawn with the engine's own style (flat fills, one ink outline) around (0, 0), about 300 px wide, and registered into props.ICONS
-> usable as {"icon": "bank"} in props / icons / decor lists, as a hand-held-scene prop, or on a Stage.  PRO_CATS lists them by category."""
import math
import skia
from .kit import fp, ink, shape, rect, circ, oval, poly, line, shade, label, KALAM, MARKER, LW, INK

SKY = '#BFE3F7'; TIRE = '#2A2A32'; GLASS = '#A9D8F0'; BRICK = '#B5533C'; CONC = '#C9CDD6'; WHITE = '#F4F4F0'; RED = '#C8242C'; BLUE = '#2F6ACB'; YEL = '#F2C14E'; WOOD = '#9A6A3E'; GREEN = '#4FA86A'


def R(c, x0, y0, x1, y1, f, w=LW, r=0): rect(c, x0, y0, x1, y1, f, w, r=r)
def P(c, pts, f, w=LW): poly(c, pts, f, w)
def Cc(c, x, y, r, f, w=LW): circ(c, x, y, r, f, w)


def wheel(c, x, y, r=28): Cc(c, x, y, r, TIRE, LW); Cc(c, x, y, r * .45, '#B8BCC8', LW * .6)


def windows(c, x0, y0, x1, y1, cols, rows, gap=10, lit=0.35, seed=1):
    import random; rnd = random.Random(seed); w = (x1 - x0 - gap * (cols + 1)) / cols; h = (y1 - y0 - gap * (rows + 1)) / rows
    for i in range(cols):
        for j in range(rows):
            xx = x0 + gap + i * (w + gap); yy = y0 + gap + j * (h + gap); R(c, xx, yy, xx + w, yy + h, '#FFE9A0' if rnd.random() < lit else GLASS, LW * .5)


def columns(c, x0, x1, y0, y1, n=4, col=WHITE):
    for i in range(n): xx = x0 + (x1 - x0) * i / (n - 1); R(c, xx - 9, y0, xx + 9, y1, col, LW * .6)


def pediment(c, x0, x1, y, h=40, col=CONC): P(c, [(x0, y), (x1, y), ((x0 + x1) / 2, y - h)], col, LW)


def steps(c, x0, x1, y, n=3, col=CONC):
    for i in range(n): R(c, x0 - i * 8, y + i * 10, x1 + i * 8, y + i * 10 + 10, col, LW * .6)


# ============================================================== VEHICLES
def _sedan(c, col, old=False, roof_light=None, sign=None, stripe=None):
    if old:
        P(c, [(-140, 40), (-140, 0), (-100, -4), (-70, -70), (30, -70), (60, -10), (140, -4), (140, 40)], col, LW); Cc(c, -110, 8, 12, YEL, LW * .6)
        R(c, -62, -62, 20, -16, GLASS, LW * .6); R(c, 28, -60, 44, -16, GLASS, LW * .6)
        R(c, -160, 36, -130, 46, '#C9CDD6', LW * .6); R(c, 130, 36, 160, 46, '#C9CDD6', LW * .6)
    else:
        P(c, [(-146, 40), (-146, -2), (-96, -14), (-62, -72), (46, -72), (92, -14), (146, -4), (146, 40)], col, LW)
        P(c, [(-52, -18), (-34, -62), (0, -62), (0, -18)], GLASS, LW * .6); P(c, [(10, -18), (10, -62), (40, -62), (72, -18)], GLASS, LW * .6)
        R(c, 128, -2, 146, 12, YEL, LW * .5); R(c, -146, 2, -132, 14, RED, LW * .5)
    if stripe: R(c, -140, 6, 140, 16, stripe, 0)
    if roof_light: R(c, -26, -90, 26, -72, roof_light[0], LW * .7); R(c, -26, -90, 0, -72, roof_light[1], LW * .7)
    if sign: R(c, -20, -92, 20, -72, YEL, LW * .7)
    wheel(c, -88, 42); wheel(c, 88, 42)


def ic_car_sedan(c, t, o): _sedan(c, o.get('col', '#2F6ACB'))
def ic_car_old(c, t, o): _sedan(c, o.get('col', '#7A2A2A'), old=True)
def ic_car_police(c, t, o): _sedan(c, WHITE, roof_light=(RED, BLUE), stripe='#2F4A8A'); R(c, -60, 20, 60, 34, '#2F4A8A', 0)
def ic_taxi(c, t, o): _sedan(c, YEL, sign=True, stripe='#1E1C24')


def ic_ambulance(c, t, o):
    P(c, [(-150, 42), (-150, -70), (40, -70), (70, -70), (110, -20), (150, -10), (150, 42)], WHITE, LW); P(c, [(78, -62), (104, -24), (78, -24)], GLASS, LW * .6)
    R(c, -20, -20, 40, 20, WHITE, 0); R(c, -110, -30, -50, 30, WHITE, 0); R(c, -90, -30, -70, 30, RED, 0); R(c, -110, -10, -50, 10, RED, 0)
    R(c, -50, -92, -14, -70, RED, LW * .7); R(c, -14, -92, 22, -70, BLUE, LW * .7); wheel(c, -90, 42); wheel(c, 90, 42)


def ic_fire_truck(c, t, o):
    R(c, -150, -30, 60, 40, RED, LW); P(c, [(60, 40), (60, -60), (120, -60), (150, -10), (150, 40)], RED, LW); P(c, [(72, -52), (112, -52), (134, -14), (72, -14)], GLASS, LW * .6)
    R(c, -140, -60, 50, -44, '#C9CDD6', LW * .7)
    for i in range(7): c.drawLine(-132 + i * 26, -60, -132 + i * 26, -44, ink(LW * .5))
    R(c, -100, -2, 20, 12, YEL, 0); wheel(c, -90, 42); wheel(c, 90, 42); wheel(c, -20, 42)


def ic_truck_box(c, t, o):
    R(c, -150, -80, 40, 40, o.get('col', '#E8761E'), LW); P(c, [(48, 40), (48, -50), (104, -50), (146, -4), (146, 40)], '#3A6AB8', LW); P(c, [(58, -42), (96, -42), (124, -6), (58, -6)], GLASS, LW * .6)
    wheel(c, -100, 46); wheel(c, -40, 46); wheel(c, 100, 46)


def ic_bus(c, t, o):
    R(c, -150, -70, 150, 38, o.get('col', YEL), LW, r=16)
    for i in range(6): R(c, -136 + i * 42, -56, -106 + i * 42, -14, GLASS, LW * .6)
    R(c, 106, -56, 140, 30, GLASS, LW * .6); R(c, -150, 6, 150, 16, '#1E1C24', 0); wheel(c, -90, 42); wheel(c, 90, 42)


def ic_bicycle(c, t, o):
    for x in (-80, 80): c.drawCircle(x, 40, 52, ink(LW * 1.2)); Cc(c, x, 40, 5, INK, LW * .4)
    line(c, -80, 40, -10, -30, LW, INK); line(c, -10, -30, 50, 40, LW, INK); line(c, -80, 40, 50, 40, LW * .8, INK); line(c, -10, -30, 80, 40, LW, INK) if False else None
    line(c, 50, 40, 80, 40, LW * .8, INK); line(c, 50, 40, 36, -40, LW, INK); line(c, 20, -48, 56, -48, LW * 1.4, INK); line(c, -10, -30, -22, -52, LW, INK); R(c, -40, -62, -6, -50, '#3A3A44', LW * .6)


def ic_motorcycle(c, t, o):
    wheel(c, -90, 36, 36); wheel(c, 90, 36, 36); P(c, [(-90, 36), (-30, -20), (40, -20), (90, 36), (40, 10), (-40, 10)], o.get('col', RED), LW)
    R(c, -40, -40, 20, -20, '#2A2A32', LW * .7); line(c, 60, -30, 90, 36, LW * 1.2, INK); line(c, 44, -36, 74, -36, LW * 1.4, INK); Cc(c, 96, -12, 10, YEL, LW * .6)


def ic_airliner(c, t, o):
    P(c, [(-150, 6), (-110, -16), (100, -16), (150, 0), (110, 20), (-110, 20)], WHITE, LW); P(c, [(-150, 6), (-128, -60), (-100, -60), (-84, -16)], BLUE, LW)
    P(c, [(-10, 4), (50, 90), (84, 90), (50, 0)], '#B8BCC8', LW); P(c, [(-10, -8), (50, -70), (80, -70), (44, -8)], '#B8BCC8', LW)
    for i in range(9): Cc(c, -80 + i * 20, -2, 5, GLASS, LW * .4)
    oval(c, 10, 18, 50, 44, '#8A8E9A', LW * .8)


def ic_biplane(c, t, o):
    P(c, [(-120, 10), (-80, -14), (70, -8), (110, 8), (70, 22), (-80, 22)], '#C8A04A', LW); P(c, [(-120, 10), (-146, -34), (-128, -38), (-96, -8)], RED, LW)
    R(c, -70, -70, 80, -58, '#C8242C', LW); R(c, -70, -2, 80, 8, '#C8242C', LW); line(c, -40, -58, -40, -2, LW * .8, INK); line(c, 50, -58, 50, -2, LW * .8, INK)
    Cc(c, 118, 10, 16, '#8A8E9A', LW * .8); P(c, [(118, -28), (126, 10), (118, 48)], '#E8E8F0', LW * .6)


def ic_helicopter(c, t, o):
    oval(c, -60, -30, 90, 40, o.get('col', RED), LW); P(c, [(-60, 0), (-150, -20), (-150, -2), (-60, 20)], o.get('col', RED), LW); P(c, [(40, -22), (84, -4), (40, -4)], GLASS, LW * .6)
    line(c, 15, -30, 15, -56, LW, INK); a = t * 20; c.drawLine(-120 * math.cos(a) * .2 - 130, -56, 160, -56, ink(LW * 1.2)) if False else line(c, -130, -56, 160, -56, LW * 1.4, INK)
    line(c, -20, 40, -20, 62, LW, INK); line(c, 70, 40, 70, 62, LW, INK); line(c, -60, 62, 100, 62, LW * 1.2, INK)


def ic_boat(c, t, o):
    P(c, [(-140, 0), (140, 0), (100, 50), (-100, 50)], '#C8242C', LW); R(c, -60, -50, 60, 0, WHITE, LW); R(c, -40, -36, -14, -14, GLASS, LW * .6); R(c, 14, -36, 40, -14, GLASS, LW * .6); R(c, -20, -74, 20, -50, BLUE, LW)
    c.drawLine(-150, 56, 150, 56, ink(LW * .8, '#3E86B8'))


def ic_sailboat(c, t, o):
    P(c, [(-110, 30), (110, 30), (70, 66), (-70, 66)], '#8A4A2A', LW); line(c, 0, 30, 0, -140, LW * 1.2, INK); P(c, [(6, -130), (6, 20), (96, 20)], WHITE, LW); P(c, [(-6, -100), (-6, 20), (-76, 20)], '#E8E8F0', LW)


def ic_train(c, t, o):
    R(c, -150, -50, 150, 40, o.get('col', BLUE), LW, r=22); P(c, [(110, -50), (150, -50), (150, 40), (110, 40)], shade(o.get('col', BLUE), .8), LW)
    for i in range(4): R(c, -130 + i * 50, -34, -100 + i * 50, 0, GLASS, LW * .6)
    R(c, 114, -34, 144, 0, GLASS, LW * .6); R(c, -150, 16, 150, 24, YEL, 0); wheel(c, -100, 52, 18); wheel(c, -40, 52, 18); wheel(c, 40, 52, 18); wheel(c, 100, 52, 18); line(c, -150, 72, 150, 72, LW, INK)


def ic_scooter(c, t, o): wheel(c, -70, 50, 20); wheel(c, 70, 50, 20); R(c, -70, 44, 70, 54, '#2F6ACB', LW); line(c, 70, 50, 56, -70, LW * 1.2, INK); line(c, 36, -74, 78, -74, LW * 1.4, INK)


# ============================================================== BUILDINGS
def ic_apartment(c, t, o): R(c, -80, -140, 80, 60, o.get('col', '#C98A6A'), LW); windows(c, -80, -140, 80, 30, 4, 6, 8, seed=2); R(c, -16, 20, 16, 60, WOOD, LW * .7); R(c, -90, -150, 90, -138, CONC, LW)


def ic_house_pro(c, t, o):
    R(c, -100, -30, 100, 60, o.get('col', '#E8D8B8'), LW); P(c, [(-120, -30), (0, -110), (120, -30)], RED, LW); R(c, -20, 4, 24, 60, WOOD, LW * .7); R(c, -78, -8, -40, 26, GLASS, LW * .6); R(c, 44, -8, 82, 26, GLASS, LW * .6); R(c, 52, -90, 76, -50, BRICK, LW * .7)


def ic_mansion(c, t, o):
    R(c, -140, -50, 140, 60, '#E8DCC0', LW); R(c, -50, -90, 50, 60, '#F0E6CC', LW); pediment(c, -64, 64, -90, 44, '#D8C8A0'); columns(c, -42, 42, -80, 60, 4); windows(c, -140, -50, -56, 50, 2, 2, 10); windows(c, 56, -50, 140, 50, 2, 2, 10); R(c, -14, 10, 14, 60, WOOD, LW * .7); steps(c, -50, 50, 60, 2)


def ic_hospital(c, t, o):
    R(c, -120, -110, 120, 60, WHITE, LW); windows(c, -120, -60, 120, 40, 6, 2, 8, seed=3); R(c, -22, 4, 22, 60, GLASS, LW * .7); R(c, -34, -108, 34, -62, RED, LW * .7); R(c, -8, -98, 8, -72, WHITE, 0); R(c, -18, -90, 18, -80, WHITE, 0)
    R(c, -126, -120, 126, -106, BLUE, LW)


def ic_school(c, t, o):
    R(c, -130, -40, 130, 60, o.get('col', '#C98A4A'), LW); windows(c, -130, -40, 130, 40, 7, 2, 8, seed=4); R(c, -26, 10, 26, 60, WOOD, LW * .7); R(c, -40, -100, 40, -40, '#D8B070', LW); P(c, [(-48, -100), (0, -140), (48, -100)], RED, LW); Cc(c, 0, -76, 14, WHITE, LW * .6); line(c, 0, -76, 0, -88, 3, INK); line(c, 0, -76, 8, -76, 3, INK)
    line(c, 100, -40, 100, -130, LW * .8, INK); P(c, [(100, -130), (140, -118), (100, -106)], RED, LW * .6)


def ic_university(c, t, o):
    R(c, -140, -20, 140, 60, '#E8DCC0', LW); pediment(c, -110, 110, -20, 60, '#D8C8A0'); columns(c, -90, 90, -20, 60, 6); Cc(c, 0, -62, 16, '#E8C86A', LW * .7); steps(c, -110, 110, 60, 3); R(c, -14, 20, 14, 60, WOOD, LW * .6)


def ic_bank(c, t, o):
    R(c, -120, -20, 120, 60, '#E8E8E4', LW); pediment(c, -130, 130, -20, 64, '#C9CDD6'); columns(c, -90, 90, -16, 60, 5); steps(c, -110, 110, 60, 3)
    Cc(c, 0, -52, 24, '#F2C14E', LW * .7); label(c, '$', 0, -34, 52, '#8A6A1E', font=MARKER, align='center', stroke=0, skew=0)


def ic_police_station(c, t, o):
    R(c, -120, -70, 120, 60, '#5A7AB0', LW); R(c, -130, -84, 130, -68, '#2F4A8A', LW); windows(c, -120, -68, -20, 40, 3, 2, 8, seed=5); windows(c, 20, -68, 120, 40, 3, 2, 8, seed=6); R(c, -20, -10, 20, 60, WOOD, LW * .7)
    Cc(c, 0, -110, 22, '#2F4A8A', LW); P(c, [(0, -128), (6, -114), (20, -112), (8, -104), (12, -90), (0, -98), (-12, -90), (-8, -104), (-20, -112), (-6, -114)], YEL, LW * .5)
    Cc(c, -80, -100, 10, BLUE, LW * .6); Cc(c, 80, -100, 10, RED, LW * .6)


def ic_courthouse(c, t, o):
    R(c, -120, -20, 120, 60, '#EFE8D8', LW); pediment(c, -130, 130, -20, 60, '#D8CFB8'); columns(c, -96, 96, -16, 60, 6); steps(c, -110, 110, 60, 3)
    line(c, 0, -80, 0, -48, LW * .8, INK); line(c, -26, -74, 26, -74, LW * .8, INK); c.drawLine(-26, -74, -34, -58, ink(LW * .5)); c.drawLine(26, -74, 34, -58, ink(LW * .5)); R(c, -40, -58, -26, -54, YEL, LW * .4); R(c, 26, -58, 40, -54, YEL, LW * .4)


def ic_prison(c, t, o):
    R(c, -130, -60, 130, 60, '#8A8E9A', LW); R(c, -150, -120, -100, 60, '#7A7E8A', LW); R(c, 100, -120, 150, 60, '#7A7E8A', LW); P(c, [(-156, -120), (-125, -150), (-94, -120)], '#5A5E6A', LW); P(c, [(94, -120), (125, -150), (156, -120)], '#5A5E6A', LW)
    for i in range(3):
        R(c, -80 + i * 70, -40, -50 + i * 70, -6, '#2A2A32', LW * .6)
        for k in range(4): c.drawLine(-76 + i * 70 + k * 8, -40, -76 + i * 70 + k * 8, -6, ink(2.5, '#C9CDD6'))
    R(c, -26, 8, 26, 60, '#4A4E5A', LW * .8); c.drawLine(0, 8, 0, 60, ink(3, '#C9CDD6'))


def ic_office_tower(c, t, o):
    R(c, -60, -150, 60, 60, o.get('col', '#7AA0C8'), LW); windows(c, -60, -150, 60, 60, 4, 10, 6, lit=.2, seed=7); R(c, -72, 40, 72, 60, CONC, LW); line(c, 0, -150, 0, -170, LW, INK)


def ic_hotel(c, t, o):
    R(c, -90, -130, 90, 60, '#D8B88A', LW); windows(c, -90, -130, 90, 10, 5, 5, 8, lit=.5, seed=8); R(c, -60, 6, 60, 22, RED, LW * .7); R(c, -20, 22, 20, 60, GLASS, LW * .6)
    Cc(c, 0, -146, 18, YEL, LW * .7); label(c, 'H', 0, -134, 36, '#5A3A1A', font=MARKER, align='center', stroke=0, skew=0)


def ic_restaurant(c, t, o):
    R(c, -110, -30, 110, 60, '#E8D0A8', LW); for_ = [(-110 + i * 44, 0) for i in range(5)]
    for i in range(5): P(c, [(-110 + i * 44, -30), (-66 + i * 44, -30), (-72 + i * 44, 0), (-104 + i * 44, 0)], RED if i % 2 == 0 else WHITE, LW * .6)
    R(c, -90, 10, -20, 50, GLASS, LW * .6); R(c, 20, 6, 60, 60, WOOD, LW * .7); R(c, -120, -80, 120, -34, '#3A2A1E', LW)
    line(c, -30, -70, -30, -42, 5, '#F4EFE2'); line(c, -20, -70, -20, -42, 5, '#F4EFE2'); line(c, 30, -72, 44, -42, 5, '#F4EFE2')


def ic_shop(c, t, o):
    R(c, -110, -30, 110, 60, o.get('col', '#E0C8E8'), LW)
    for i in range(6): P(c, [(-110 + i * 37, -50), (-73 + i * 37, -50), (-78 + i * 37, -10), (-106 + i * 37, -10)], BLUE if i % 2 == 0 else WHITE, LW * .6)
    R(c, -96, 0, -10, 52, GLASS, LW * .6); R(c, 20, -4, 80, 60, WOOD, LW * .7); R(c, -90, -76, 90, -50, '#3A3A44', LW)


def ic_warehouse(c, t, o):
    P(c, [(-150, 60), (-150, -50), (0, -100), (150, -50), (150, 60)], '#9AA0B0', LW); R(c, -70, -10, 70, 60, '#7A8090', LW)
    for i in range(7): c.drawLine(-70, -2 + i * 9, 70, -2 + i * 9, ink(2.5, '#B8BCC8'))
    R(c, -130, -30, -100, 0, GLASS, LW * .6); R(c, 100, -30, 130, 0, GLASS, LW * .6)


def ic_gas_station(c, t, o):
    R(c, -140, -100, 140, -70, RED, LW); R(c, -120, -70, -100, 60, CONC, LW * .8); R(c, 100, -70, 120, 60, CONC, LW * .8)
    R(c, -40, -20, 20, 60, '#E8E8F0', LW); R(c, -28, -8, 8, 14, GLASS, LW * .6); line(c, 20, 0, 50, 30, LW, INK); Cc(c, 54, 36, 8, '#2A2A32', LW * .6); R(c, 62, 4, 126, 60, WHITE, LW)


def ic_airport(c, t, o):
    R(c, -150, -10, 100, 60, '#C9D0DA', LW); windows(c, -150, -10, 100, 40, 8, 1, 8, lit=.2); R(c, 100, -110, 140, 60, '#B8BCC8', LW); R(c, 94, -140, 146, -110, GLASS, LW); line(c, 120, -140, 120, -166, LW, INK)
    P(c, [(-60, -80), (-30, -50), (-20, -60), (-10, -40), (-70, -66)], '#E8E8F0', LW * .6)


def ic_train_station(c, t, o):
    P(c, [(-150, 60), (-150, -30), (0, -90), (150, -30), (150, 60)], '#C98A6A', LW); R(c, -100, -10, 100, 60, '#E8D8B8', LW * .8); Cc(c, 0, -52, 22, WHITE, LW); line(c, 0, -52, 0, -68, 3, INK); line(c, 0, -52, 12, -48, 3, INK)
    for i in range(4): R(c, -84 + i * 46, 6, -56 + i * 46, 60, GLASS, LW * .6)


def ic_lighthouse(c, t, o):
    P(c, [(-40, 60), (-24, -90), (24, -90), (40, 60)], WHITE, LW); P(c, [(-36, 20), (-32, -10), (32, -10), (36, 20)], RED, 0); P(c, [(-30, -60), (-26, -90), (26, -90), (30, -60)], RED, 0)
    R(c, -30, -120, 30, -90, YEL, LW); P(c, [(-38, -120), (0, -150), (38, -120)], RED, LW)


def ic_mosque(c, t, o):
    R(c, -90, -20, 90, 60, '#E8DCC0', LW); c.drawArc(skia.Rect(-70, -100, 70, 20), 180, 180, False, ink(LW)) if False else None
    p = skia.Path(); p.moveTo(-70, -20); p.cubicTo(-70, -110, 70, -110, 70, -20); p.close(); shape(c, p, '#4FA89A', LW); line(c, 0, -84, 0, -108, LW, INK); Cc(c, 0, -112, 6, YEL, LW * .5)
    for sx in (-1, 1): R(c, sx * 116 - 12, -110, sx * 116 + 12, 60, '#E8DCC0', LW); P(c, [(sx * 116 - 14, -110), (sx * 116, -146), (sx * 116 + 14, -110)], '#4FA89A', LW)
    R(c, -16, 10, 16, 60, WOOD, LW * .7)


# ============================================================== PUBLIC / SKYLINE SUPPORT
def ic_streetlamp(c, t, o): line(c, 0, 60, 0, -120, LW * 1.6, INK); line(c, 0, -120, 40, -130, LW * 1.4, INK); P(c, [(30, -130), (64, -130), (58, -112), (36, -112)], YEL, LW * .7); R(c, -14, 50, 14, 62, '#3A3A44', LW * .7)


def ic_traffic_light(c, t, o):
    R(c, -22, -100, 22, 20, '#2A2A32', LW); line(c, 0, 20, 0, 70, LW * 1.4, INK)
    for i, col in enumerate((RED, YEL, GREEN)): Cc(c, 0, -76 + i * 34, 12, col if int(t) % 3 == i else shade(col, .45), LW * .5)


def ic_sign_post(c, t, o): line(c, 0, 60, 0, -100, LW * 1.4, INK); P(c, [(-60, -110), (50, -110), (70, -90), (50, -70), (-60, -70)], o.get('col', GREEN), LW)


def ic_bus_stop(c, t, o): line(c, -60, 60, -60, -90, LW * 1.2, INK); line(c, 60, 60, 60, -90, LW * 1.2, INK); R(c, -76, -104, 76, -86, '#2F6ACB', LW); R(c, -60, 20, 60, 30, WOOD, LW * .8); R(c, -56, -86, 56, 20, '#BFE3F7', 0)


# registry assembled at the bottom (after objects/nature/tools in props_pro2)
VEHICLES = dict(car_sedan=ic_car_sedan, car_old=ic_car_old, car_police=ic_car_police, taxi=ic_taxi, ambulance=ic_ambulance, fire_truck=ic_fire_truck, truck_box=ic_truck_box, bus=ic_bus,
                bicycle=ic_bicycle, motorcycle=ic_motorcycle, airliner=ic_airliner, biplane=ic_biplane, helicopter=ic_helicopter, boat=ic_boat, sailboat=ic_sailboat, train=ic_train, scooter=ic_scooter)
BUILDINGS = dict(apartment=ic_apartment, house_pro=ic_house_pro, mansion=ic_mansion, hospital=ic_hospital, school=ic_school, university=ic_university, bank=ic_bank, police_station=ic_police_station,
                 courthouse=ic_courthouse, prison=ic_prison, office_tower=ic_office_tower, hotel=ic_hotel, restaurant=ic_restaurant, shop=ic_shop, warehouse=ic_warehouse, gas_station=ic_gas_station,
                 airport=ic_airport, train_station=ic_train_station, lighthouse=ic_lighthouse, mosque=ic_mosque)
STREET = dict(streetlamp=ic_streetlamp, traffic_light=ic_traffic_light, sign_post=ic_sign_post, bus_stop=ic_bus_stop)
