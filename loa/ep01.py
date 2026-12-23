"""LAST ONE ALIVE - Episode 01 'The World Lost Power. You Have 72 Hours.' Full episode."""
import math, sys, subprocess, random
import numpy as np, skia
from . import char as C
from . import sets as S
from . import ep01_open as OPEN
from . import subscribe as SUB
from .world import W, H, Camera, City, apartment, night_grade, vignette, grain, dust, K, ease, lerp, lgrad, rgrad, blur
from .char import fill, stroke, col

V = OPEN.V; FPS = 30
VOICE_END = 317.05
DUR = V + VOICE_END + 3.0
city = OPEN.city
HERO_S = .62


def blink(t, ph=0.0): return 1.0 if (t + ph) % 3.7 < .12 else 0.0


def idle(t): return 4 * math.sin(t * 2.1)


def hours_left(vt):
    pts = [(30.0, 72.0), (104.9, 48.0), (188.8, 24.0), (300.0, 0.0)]
    if vt <= pts[0][0]: return 72.0
    for (a, ha), (b, hb) in zip(pts, pts[1:]):
        if vt <= b: return lerp(ha, hb, (vt - a) / (b - a))
    return 0.0


def grade(c, mood, k=1.0):
    tint = dict(day=('#C8D0D8', 70), interior=('#8090A8', 90), dusk=('#E0A080', 70), night=('#1A2A55', 120), dark=('#4A5670', 120),
                gray=('#9AA0A8', 80), warm=('#FFD8A0', 50))[mood]
    p = fill(tint[0], int(tint[1] * k)); p.setBlendMode(skia.BlendMode.kMultiply); c.drawRect(skia.Rect(-W, -H, 3 * W, 3 * H), p)
    if mood in ('day', 'gray'):   # desaturate a little
        p = fill('#808080', 50 if mood == 'gray' else 30); p.setBlendMode(skia.BlendMode.kColor); c.drawRect(skia.Rect(-W, -H, 3 * W, 3 * H), p)


def cam(c, t, x, y, z, x1=None, y1=None, z1=None, u=0.0, rot=0.0, shake=0.0):
    u = ease(u); Camera(lerp(x, x1 if x1 is not None else x, u), lerp(y, y1 if y1 is not None else y, u), lerp(z, z1 if z1 is not None else z, u), rot, shake).apply(c, t)


def hero(c, x, y, s=HERO_S, **kw):
    t = kw.pop('t', 0.0); d = dict(blink=blink(t), bob=idle(t) * .3); d.update(kw); C.draw(c, x, y, s, d)


# ---------------------------------------------------------------- shot library (each: f(c, t, u, lt))
def sh_call(c, t, u, lt):
    c.save(); cam(c, t, 980, 560, 1.5, z1=1.65, u=u); S.living(c, t, city, 'night'); c.restore(); grade(c, 'night', .8)
    c.save(); cam(c, t, 980, 560, 1.5, z1=1.65, u=u); hero(c, 1000, 960, t=t, view='q', dir=-1, phone_ear=True, expr='worried', look=(-.5, 0))
    c.drawCircle(1040, 960 - 870 * HERO_S, 130, blur(fill('#9FC3FF', 50), 40)); c.restore(); grade(c, 'night', .2)


def sh_nothing(c, t, u, lt):
    fy = 960 - 872 * HERO_S
    c.save(); cam(c, t, 1000, fy + 60, 3.0, z1=3.3, u=u); S.living(c, t, city, 'night'); c.restore(); grade(c, 'night', .8)
    c.save(); cam(c, t, 1000, fy + 60, 3.0, z1=3.3, u=u)
    lower = ease(K(lt, .15, .7))
    # phone at his ear (screen against the ear), then brought down in front of him with the screen facing his face
    if lower <= 0: hero(c, 1000, 960, t=t, view='front', phone_ear=True, expr='worried')
    else:
        hx, hy = lerp(-10, -95, lower), lerp(-54, 95, lower); ex, ey = lerp(62, 40, lower), lerp(86, 140, lower)
        hero(c, 1000, 960, t=t, view='front', hands=(None, (hx, hy)), elbows=(None, (ex, ey)), prop=('phone_back', 1), expr='worried', look=(-.1 * lower, .7 * lower))
    if lower > .05:   # cold glow of the screen on his face
        g = rgrad(1000 - 10, fy + 70, 150, [('#BFD6FF', int(90 * lower)), ('#BFD6FF', 0)]); g.setBlendMode(skia.BlendMode.kScreen); c.drawCircle(1000 - 10, fy + 70, 150, g)
    c.restore(); grade(c, 'night', .2); vignette(c)

def sh_news(c, t, u, lt):
    c.drawRect(skia.Rect(0, 0, W, H), fill('#0B0F1A')); c.drawCircle(980, 560, 700, rgrad(980, 560, 700, [('#3D5A8A', 90), ('#3D5A8A', 0)]))
    c.save(); c.translate(980 + 14 * math.sin(t), 600 - 20 * u); c.rotate(4); r = skia.RRect.MakeRectXY(skia.Rect(-230, -420, 230, 420), 50, 50); c.drawRRect(r, fill('#16161A')); c.drawRRect(r, stroke(12, '#050506'))
    sc = skia.RRect.MakeRectXY(skia.Rect(-205, -390, 205, 390), 34, 34); c.drawRRect(sc, fill('#EDEFF2'))
    c.drawRect(skia.Rect(-205, -390, 205, -300), fill('#C8302A')); S.text(c, 'NEWS', -120, -330, 40, '#FFFFFF', center=False)
    spin = lt * 6
    if lt < 1.4:
        for k in range(8): a = spin + k * .785; c.drawCircle(70 * math.cos(a), -20 + 70 * math.sin(a), 12, fill('#6A6A70', int(40 + 25 * k)))
    else:
        c.drawCircle(0, -40, 90, stroke(12, '#9A9AA0')); c.drawLine(-60, -100, 60, 20, stroke(12, '#9A9AA0'))
        S.text(c, 'No connection', 0, 130, 40, '#3A3A40'); S.text(c, 'Check your network', 0, 190, 26, '#7A7A80')
    c.restore(); C.draw(c, 1300, 1500, 1.1, dict(view='front', expr='worried', hands=((-200, -200), None))) if False else None
    vignette(c)


def sh_radio(c, t, u, lt):
    c.save(); cam(c, t, 960, 620, 1.35, x1=1000, z1=1.5, u=u); S.kitchen(c, t, city, mood='night'); S.table(c, 500, 1300, 760)
    S.item(c, 'radio', 760, 760, 1.0, extra=.4 + .3 * math.sin(lt * 2))
    turn = K(lt, .3, 1.0); hero(c, 1080, 1000, t=t, view='q', dir=-1, hands=(None, (-170 - 30 * (1 - turn), 40)), expr='focused', look=(-.8, .6))
    c.restore(); grade(c, 'night', .7)
    if lt > 1.0:   # static crackle lines out of the speaker
        for k in range(3):
            q = (lt * 1.6 + k / 3) % 1; c.drawArc(skia.Rect(700 - q * 300, 440 - q * 300, 700 + q * 300, 440 + q * 300), 200, 60, False, stroke(5, '#C8D8FF', int(160 * (1 - q))))
    vignette(c)


def sh_static(c, t, u, lt):
    c.save(); cam(c, t, 760, 660, 2.4, z1=2.8, u=u); S.kitchen(c, t, city, mood='night'); S.table(c, 500, 1300, 760); S.item(c, 'radio', 760, 760, 1.0, extra=.4 + .6 * (lt % 1)); c.restore()
    grade(c, 'night', .6)
    r = random.Random(int(t * 30))
    for k in range(60):   # static, drawn as a noisy waveform
        x = 300 + k * 22; h = r.uniform(10, 140); c.drawLine(x, 870 - h, x, 870 + h, stroke(6, '#C8D8FF', 120))
    vignette(c)


def sh_dawn(c, t, u, lt):
    k = ease(u)
    c.save(); cam(c, t, 960, 600, 1.15, z1=1.0, u=u)
    if k < .5: city.sky(c, t, 1); city.buildings(c, t, 0, lit=0); city.buildings(c, t, 1, lit=0); city.buildings(c, t, 2, lit=0)
    S.day_city(c, t, city, 'dawn') if k >= .5 else None
    c.restore()
    if k < .5: night_grade(c, .7 * (1 - k * 2))
    else: grade(c, 'day', (k - .5) * 2)
    c.drawRect(skia.Rect(0, 0, W, H), fill('#000000', int(90 * abs(.5 - k) * 0)))
    vignette(c)


def sh_bottles(c, t, u, lt):
    c.save(); cam(c, t, 900, 600, 1.3, x1=940, z1=1.4, u=u); S.kitchen(c, t, city, mood='day')
    for i in range(4): S.item(c, 'bottle', 560 + i * 80, 690, .8, extra=0.01)
    S.item(c, 'jug', 300, 690, .9, extra=.01)
    reach = math.sin(math.pi * K(lt, .2, 1.4)); hero(c, 760, 1000, t=t, view='q', dir=-1, hands=(None, (-120 * reach - 30, -60 * reach + 40)), expr='focused', look=(-.6, .4))
    c.restore(); grade(c, 'day', .8); vignette(c, .7)


def sh_fill(c, t, u, lt):
    c.save(); cam(c, t, 1040, 640, 2.4, z1=2.6, u=u); S.kitchen(c, t, city, flow=1.0, mood='day')
    S.item(c, 'jug', 1040, 708, 1.0, extra=min(.95, lt / 3.4)); c.restore()
    grade(c, 'day', .6); vignette(c, .7)


def sh_tub(c, t, u, lt):
    c.save(); cam(c, t, 960, 620, 1.2, z1=1.32, u=u); S.bathroom(c, t, level=.15 + .5 * u, flow=1)
    hero(c, 300, 1000, t=t, view='q', dir=1, expr='worried', look=(.6, .5)); c.restore(); grade(c, 'interior', .6); vignette(c, .7)


def sh_leave(c, t, u, lt):
    x = lerp(300, 1500, u)
    c.save(); cam(c, t, lerp(860, 1060, u), 540, 1.0); S.day_city(c, t, city, 'day')
    for k in range(4): S.parked_car(c, 200 + k * 520, S.ROAD_Y, 1 if k % 2 else -1, ['#7A2A2A', '#2E4A6E', '#C9C9C9', '#5A5F3A'][k], 1.4)
    hero(c, x, S.WALK_Y, s=.42, t=t, **S.hero_walk(t, 1.0, expr='focused')); c.restore(); grade(c, 'day', .7); vignette(c, .6)


def sh_crowd(c, t, u, lt):
    c.save(); cam(c, t, lerp(860, 1060, u), 540, 1.0); S.day_city(c, t, city, 'day')
    for k in range(3): S.parked_car(c, (300 + k * 900 + t * 160) % 2700 - 300, S.ROAD_Y, 1, ['#C9C9C9', '#2E4A6E', '#7A2A2A'][k], 1.4)
    r = random.Random(9); ppl = []
    for i in range(14):
        sp = r.uniform(.6, 1.1) * (1 if i % 2 else -1); x = (r.uniform(0, W) + t * 110 * sp) % (W + 400) - 200; y = S.WALK_Y - 30 + r.uniform(0, 60)
        ppl.append((y, lambda c=c, x=x, y=y, sp=sp, i=i: S.person(c, x, y, .36 + (y - 970) / 1200, 300 + i, t, walk=abs(sp), d=1 if sp > 0 else -1, bag=r.random() < .4)))
    hy = S.WALK_Y + 10; ppl.append((hy, lambda: hero(c, lerp(700, 1250, u), hy, s=.4, t=t, **S.hero_walk(t, 1.0, expr='worried'))))
    for _, f in sorted(ppl, key=lambda q: q[0]): f()
    c.restore(); grade(c, 'day', .7); vignette(c, .6)


def sh_market(c, t, u, lt):
    c.save(); cam(c, t, 960, 560, 1.0, z1=1.12, u=u); S.supermarket(c, t, stock=lerp(.35, .2, u), crowd=16, seed=4); c.restore(); grade(c, 'interior', .4); vignette(c, .8)


def sh_shelf(c, t, u, lt):
    c.save(); cam(c, t, 1100, 500, 2.0, z1=2.2, u=u); S.supermarket(c, t, stock=.08, crowd=0, seed=6)
    grab = K(lt, .3, 1.2); hero(c, 1320, 1000, t=t, view='q', dir=-1, hands=(None, (-160 + 40 * grab, -280 + 120 * grab)), prop=('can', 1) if grab > .6 else None, expr='worried', look=(-.5, -.3))
    c.restore(); grade(c, 'interior', .45); vignette(c)


def sh_chaos(c, t, u, lt):
    c.save(); cam(c, t, 960, 600, 1.5, shake=4); S.supermarket(c, t, stock=.06, crowd=22, seed=8, chaos=1.0)
    hero(c, 960, 1010, s=.5, t=t, view='front', expr='scared', look=(math.sin(t * 2.5), 0), hands=((10, 120), (-10, 120)), prop=('can', 0))
    c.restore(); grade(c, 'interior', .45); vignette(c)


def sh_home_sunset(c, t, u, lt):
    x = lerp(400, 1500, u)
    c.save(); cam(c, t, lerp(860, 1060, u), 540, 1.0); S.day_city(c, t, city, 'dusk')
    S.parked_car(c, 700, S.ROAD_Y, -1, '#5A5F3A', 1.4)
    hero(c, x, S.WALK_Y, s=.42, t=t, **S.hero_walk(t, .9, expr='tired', hands=(None, (40, 260)), prop=('bag', 1)))
    c.restore(); grade(c, 'dusk', .5); vignette(c)


def sh_curtains(c, t, u, lt):
    # the left curtain is already drawn; he takes the edge of the right one and pulls it across the window
    k = ease(K(lt, .3, 1.8)); edge = 1290 - 300 * k; x = edge + 230
    c.save(); cam(c, t, 1000, 520, 1.2); S.living(c, t, city, 'dusk', curtain_k=(1.0, k))
    moving = 0.3 < lt < 2.1; lg, bob, sw = C.walk_frame(t * 3.2, .45)
    hero(c, x, 960, t=t, view='q', dir=-1, legs=lg if moving else None, bob=bob * .4 if moving else 0, hands=((-201, 40), None), expr='worried', look=(-.6, 0))
    c.restore(); grade(c, 'dark', .5 + .4 * k); vignette(c)

def sh_powerbank(c, t, u, lt):
    c.drawRect(skia.Rect(0, 0, W, H), fill('#2A221C')); c.drawRect(skia.Rect(0, 640, W, H), fill('#4A3A2C'))
    S.item(c, 'powerbank', 760, 760, 2.2, extra=u * .7); S.item(c, 'phone', 1180, 760, 2.0)
    p = skia.Path(); p.moveTo(890, 730); p.cubicTo(980, 830, 1060, 830, 1180, 760); c.drawPath(p, stroke(10, '#141416')); c.drawPath(p, stroke(5, '#3A3A40'))
    c.drawRect(skia.Rect(1140, 600 - 200, 1220, 640 - 200), fill('#000000', 0))
    bat = skia.Rect(1146, 560, 1214, 600); c.drawRect(bat, stroke(5, '#E8E2D0')); c.drawRect(skia.Rect(1150, 564, 1150 + 60 * (.1 + .5 * u), 596), fill('#30D158'))
    c.drawCircle(1180, 640, 200, blur(fill('#9FC3FF', 40), 60)); vignette(c)


def sh_supplies(c, t, u, lt):
    c.save(); cam(c, t, 960, 640, 1.25, z1=1.38, u=u); S.living(c, t, city, 'dusk', curtain_k=1.0); S.table(c)
    items = [('can', 660, .7), ('can', 740, .7), ('can', 820, .7), ('bottle', 920, .75), ('bottle', 990, .75), ('bottle', 1060, .75), ('flashlight', 1200, .8)]
    for i, (k_, x, s) in enumerate(items):
        a = K(lt, .3 + i * .55, .3)
        if a > 0: S.item(c, k_, x, 760 - 20 * (1 - a), s, a=int(255 * a))
    hero(c, 960, 1100, s=.7, t=t, view='front', expr='focused', look=(math.sin(lt * .8) * .6, .7), hands=((30, 200), (-30, 200)))
    c.restore(); grade(c, 'dark', .6); vignette(c)


def sh_dusk_window(c, t, u, lt):
    c.save(); cam(c, t, 960, 480, 1.3, z1=1.15, u=u); S.living(c, t, city, 'dusk', curtain_k=.3)
    hero(c, 900, 960, t=t, view='back'); c.restore(); grade(c, 'dark', .5); vignette(c, 1.1)


def sh_bed(c, t, u, lt):
    c.save(); cam(c, t, 760, 620, 1.4, z1=1.55, u=u); S.bedroom(c, t, city, 'night', flash=K(lt, 1.5, 1.0))
    C.draw(c, 726, 672, .42, dict(view='side', dir=1, rot=-90, expr='worried', blink=0, look=(0, -1), pack=False)); S.blanket(c)   # head on the pillow
    c.restore(); night_grade(c, .7); vignette(c, 1.1)


def sh_sirens(c, t, u, lt):
    c.save(); cam(c, t, 960, 560, 1.1, z1=1.2, u=u)
    city.sky(c, t, 1); city.buildings(c, t, 0, lit=0); city.buildings(c, t, 1, lit=0); city.buildings(c, t, 2, lit=0)
    S.smoke_column(c, 400, 760, t, .8); c.drawCircle(400, 780, 120, blur(fill('#FF7A2A', 140), 40))
    for k, x in enumerate((700, 1300)):
        on = int(t * 5 + k) % 2; c.drawCircle(x, 820, 160, blur(fill('#FF3030' if on else '#3060FF', 110), 40))
    city.street(c, t, y0=900); c.restore(); night_grade(c, .6); vignette(c)


def sh_changing(c, t, u, lt):
    c.save(); cam(c, t, 960, 560, 1.0, z1=1.08, u=u)
    city.sky(c, t, 1); city.buildings(c, t, 0, lit=0); city.buildings(c, t, 1, lit=0)
    for x in (300, 1100, 1600): S.smoke_column(c, x, 720, t + x, .9); c.drawCircle(x, 740, 140, blur(fill('#FF7A2A', 120), 50))
    city.buildings(c, t, 2, lit=0); c.restore(); night_grade(c, .55); vignette(c, 1.2)


def sh_wake(c, t, u, lt, mood='day', thirst=True):
    rise = ease(K(lt, .2, 1.2))
    c.save(); cam(c, t, 760, 600, 1.4); S.bedroom(c, t, city, mood)
    C.draw(c, lerp(726, 700, rise), lerp(672, 760, rise), .42, dict(view='side', dir=1, rot=-90 * (1 - rise), sit=180 * rise, expr='thirsty' if thirst else 'worried', pack=False, blink=blink(t)))
    S.blanket(c); c.restore(); grade(c, 'interior', .7); vignette(c)


def sh_tap(c, t, u, lt, drip=1.0, hand=False, dry=False):
    c.save(); cam(c, t, 1020, 600, 2.6, z1=2.85, u=u); S.kitchen(c, t, city, drip=0 if dry else drip, mood='day'); c.restore()
    grade(c, 'interior', .55); vignette(c)


def sh_face(c, t, u, lt, expr='worried', mood='interior', look=(0, 0), set_='living', z=3.1):
    c.save(); cam(c, t, 1000, 960 - 872 * HERO_S + 60, z, z1=z + .3, u=u)
    if set_ == 'living': S.living(c, t, city, 'day' if mood != 'night' else 'night', curtain_k=.6)
    elif set_ == 'street': S.day_city(c, t, city, 'gray')
    elif set_ == 'shelter': S.shelter_int(c, t); shelter_people(c, t)
    elif set_ == 'door': S.door_set(c, t)
    c.restore(); grade(c, mood, .6)
    c.save(); cam(c, t, 1000, 960 - 872 * HERO_S + 60, z, z1=z + .3, u=u)
    hero(c, 1000, 960, t=t, view='front', expr=expr, look=look, dirt=1.0 if set_ in ('shelter', 'street') else 0.0); c.restore(); grade(c, mood, .2); vignette(c)


def sh_table_water(c, t, u, lt, pour=False):
    c.save(); cam(c, t, 960, 640, 1.5, z1=1.62, u=u); S.living(c, t, city, 'day', curtain_k=.8); S.table(c)
    S.item(c, 'bottle', 820, 760, .8, extra=.55 if not pour else lerp(.55, .3, u)); S.item(c, 'bottle', 900, 760, .8, extra=.2); S.item(c, 'can', 1000, 760, .7); S.item(c, 'can', 1070, 760, .7)
    if pour:
        for i in range(3): S.item(c, 'cup', 1160 + i * 70, 760, .7, extra=min(1, max(0, lt - i * .9) / .9) * .7)
    hero(c, 960, 1100, s=.7, t=t, view='front', expr='worried', look=(.4 if pour else math.sin(lt) * .5, .8), hands=((30, 200), (-30, 200)))
    c.restore(); grade(c, 'interior', .7); vignette(c)


def sh_sofa(c, t, u, lt):
    c.save(); cam(c, t, 1500, 600, 1.5, z1=1.65, u=u); S.living(c, t, city, 'day', curtain_k=.8)
    hero(c, 1640, 900, t=t, view='front', sit=200, expr='worried', look=(-.5, .3), hands=((60, 220), (-60, 220))); c.restore(); grade(c, 'dark', .7); vignette(c)


def sh_knock(c, t, u, lt):
    c.save(); cam(c, t, 960, 560, 1.05, z1=1.15, u=u); S.door_set(c, t, knock=1.0 if (lt % 1.0) < .5 and lt < 2.5 else 0.0, mood='dark')
    hero(c, 1600, 960, s=.5, t=t, view='q', dir=-1, expr='scared' if lt > 2.2 else 'surprised', look=(-1, 0)); c.restore(); grade(c, 'dark', .6); vignette(c)


def sh_approach(c, t, u, lt):
    x = lerp(1600, 1180, ease(u))
    c.save(); cam(c, t, 1100, 600, 1.4); S.door_set(c, t, mood='dark')
    lg, bob, sw = C.walk_frame(t * 3.5, .5); hero(c, x, 960, t=t, view='side', dir=-1, legs=lg, bob=bob * .5, swing=sw * .3, expr='scared')
    c.restore(); grade(c, 'dark', .6); vignette(c)


def sh_peek(c, t, u, lt):
    c.save(); cam(c, t, 1000, 480, 2.2, z1=2.4, u=u); S.door_set(c, t, mood='dark')
    hero(c, 1110, 960, t=t, view='side', dir=-1, lean=-8, expr='focused', hands=((-120, -40), None)); c.restore(); grade(c, 'dark', .6); vignette(c)


def neighbor_pose(t, **kw):
    d = dict(view='front', pal=S.NEIGHBOR, pack=False, feat=dict(glasses=1, stubble=1), expr='exhausted', blink=blink(t, 1.3), bob=idle(t) * .2); d.update(kw); return d


def sh_peephole(c, t, u, lt):
    def scn(c2, t2):
        S.hallway_out(c2, t2, 'dark'); C.draw(c2, 960, 1000, .7, neighbor_pose(t2, expr='exhausted' if lt > 1.2 else 'worried', look=(0, .3)))
        grade(c2, 'dark', .4)
    S.peephole(c, t, scn)


def sh_neighbor(c, t, u, lt, expr='exhausted', phone=True, give=0.0, thank=False):
    c.save(); cam(c, t, 960, 560, 1.35, z1=1.45, u=u)
    S.door_set(c, t, open_k=1.0, mood='dark', outside=lambda c2, t2: S.hallway_out(c2, t2, 'dark'))
    C.draw(c, 900, 940, .55, neighbor_pose(t, expr='hopeful' if thank else expr, hands=(None, (50, -180)) if phone and not give else (None, (lerp(60, 140, give), lerp(260, -60, give))),
           prop=('phone', 1) if phone and not give else (('bottle', 1) if give > .6 else None), dir=1, view='q'))
    hero(c, 1330, 980, t=t, view='q', dir=-1, expr='worried' if not thank else 'calm', hands=(None, (lerp(40, -200, give), lerp(270, -60, give))) if give else None,
         prop=('bottle', 1) if 0 < give <= .6 else None)
    c.restore(); grade(c, 'dark', .55); vignette(c)


def sh_look_back(c, t, u, lt):
    c.save(); cam(c, t, 900, 560, 1.4, x1=780, z1=1.55, u=u); S.living(c, t, city, 'day', curtain_k=.8); S.table(c, 300, 900, 760)
    S.item(c, 'bottle', 520, 760, .8, extra=.55); S.item(c, 'bottle', 600, 760, .8, extra=.3); S.item(c, 'can', 700, 760, .7)
    hero(c, 1250, 960, t=t, view='q', dir=-1, expr='worried', look=(-1, .3)); c.restore(); grade(c, 'dark', .55); vignette(c)


def sh_walk_back(c, t, u, lt):
    x = lerp(1300, 820, ease(u))
    c.save(); cam(c, t, lerp(1150, 900, u), 600, lerp(1.35, 1.6, u)); S.living(c, t, city, 'day', curtain_k=.8); S.table(c, 300, 900, 760)
    S.item(c, 'bottle', 520, 760, .8, extra=.55); S.item(c, 'bottle', 600, 760, .8, extra=.3); S.item(c, 'can', 700, 760, .7)
    lg, bob, sw = C.walk_frame(t * 3.2, .5); moving = u < .98
    hero(c, x, 960, t=t, view='side', dir=-1, legs=lg if moving else None, bob=bob * .5 if moving else 0, swing=sw * .3 if moving else 0, expr='sad', look=(0, .4))
    c.restore(); grade(c, 'dark', .55); vignette(c)


def sh_pick_bottle(c, t, u, lt):
    c.save(); cam(c, t, 640, 560, 2.0, z1=2.2, u=u); S.living(c, t, city, 'day', curtain_k=.8); S.table(c, 300, 900, 760)
    grab = ease(K(lt, .4, 1.0)); S.item(c, 'bottle', 600, 760, .8, extra=.3); S.item(c, 'can', 700, 760, .7)
    if grab < .7: S.item(c, 'bottle', 520, 760, .8, extra=.55)
    hero(c, 760, 960, t=t, view='q', dir=-1, expr='calm' if grab > .8 else 'sad', hands=(None, (lerp(-60, -190, grab) if grab < .7 else lerp(-190, -40, (grab - .7) / .3), lerp(150, 0, grab))),
         prop=('bottle', 1) if grab >= .7 else None, look=(-.6, .4))
    c.restore(); grade(c, 'dark', .5); vignette(c)


def sh_station(c, t, u, lt):
    c.save(); cam(c, t, 960, 520, 1.15, z1=1.0, u=u, shake=1.5); S.power_station(c, t); c.restore(); grade(c, 'gray', .9); vignette(c, 1.1)


def sh_heli(c, t, u, lt):
    c.save(); cam(c, t, 960, 560, 1.0)
    S.day_city(c, t, city, 'dusk'); S.helicopter(c, lerp(-300, 2300, u), 260, .6, t, 1, light=False); S.helicopter(c, lerp(-900, 1800, u), 380, .4, t, 1, light=False)
    c.restore(); grade(c, 'dusk', .7); vignette(c)


def sh_ots_vehicles(c, t, u, lt):
    c.save(); cam(c, t, 960, 520, 1.2, z1=1.35, u=u)
    def outside(c2, t2):
        S.day_city(c2, t2, city, 'dusk')
        for k in range(3): S.emergency_vehicle(c2, (lerp(-600, 2400, u) + k * 700) % 2800 - 400, 1010, 1, t2 + k, 'ambulance' if k != 1 else 'fire', .9)
    S.wall(c, '#2A3142', '#2F3749')
    c.save(); c.clipRect(skia.Rect(420, 100, 1500, 820)); c.translate(420, 100); c.scale(1080 / W * 1.0, 1080 / W * 1.0); c.translate(0, -60); outside(c, t); c.restore()
    c.drawRect(skia.Rect(410, 90, 1510, 830), stroke(24, '#0E1119')); c.drawLine(960, 100, 960, 820, stroke(14, '#0E1119'))
    hero(c, 760, 1400, s=1.0, t=t, view='back'); c.restore(); grade(c, 'dusk', .5)
    on = int(t * 6) % 2; c.drawRect(skia.Rect(0, 0, W, H), fill('#FF3030' if on else '#3060FF', 22)); vignette(c)


def sh_silent(c, t, u, lt):
    c.save(); cam(c, t, 960, 600, 1.2, z1=1.05, u=u); city.sky(c, t, 1); city.buildings(c, t, 0, lit=0); city.buildings(c, t, 1, lit=0); city.buildings(c, t, 2, lit=0)
    city.street(c, 999, y0=900); c.restore(); night_grade(c, .8); vignette(c, 1.3)


def sh_van(c, t, u, lt):
    c.save(); cam(c, t, 960, 540, 1.0); S.day_city(c, t, city, 'gray')
    S.loudspeaker_van(c, lerp(-300, 1300, u), S.ROAD_Y, 1, t, 1.25)
    hero(c, 1500, S.WALK_Y, s=.42, t=t, view='q', dir=-1, expr='worried', look=(-1, -.2)); c.restore(); grade(c, 'gray', .8); vignette(c)


def sh_leaving(c, t, u, lt):
    c.save(); cam(c, t, lerp(860, 1060, u), 540, 1.0); S.day_city(c, t, city, 'gray', smoke=.6)
    r = random.Random(21); ppl = []
    for i in range(12):
        sp = r.uniform(.6, 1.0); x = (r.uniform(-300, W) + t * 100 * sp) % (W + 400) - 200; y = S.WALK_Y - 30 + r.uniform(0, 60)
        ppl.append((y, x, sp, i))
    for y, x, sp, i in sorted(ppl): S.person(c, x, y, .36 + (y - 970) / 1200, 700 + i, t, walk=sp, d=1, bag=True, expr='worried')
    c.restore(); grade(c, 'gray', .8); vignette(c)


def sh_inventory(c, t, u, lt):
    c.save(); cam(c, t, 960, 640, 1.5, z1=1.6, u=u); S.living(c, t, city, 'gray', curtain_k=.8); S.table(c)
    its = [('can', 700, .7, 2.6), ('bottle', 840, .75, 4.4), ('flashlight', 1020, .8, 5.6)]
    for k_, x, s, at in its:
        a = K(lt, at - 2.2, .3)
        if a > 0: S.item(c, k_, x, 760, s, a=int(255 * a)); c.drawCircle(x, 760 - 60, 110, blur(fill('#FFF0C0', int(50 * a * (1 - K(lt, at - 1.6, 1)))), 30))
    if lt > 5.6: C.backpack_back(c, 'q', 1) if False else None
    if lt > 6.2:
        a = K(lt, 6.2, .3); c.save(); c.translate(1220, 760); c.scale(.55, .55); r = skia.RRect.MakeRectXY(skia.Rect(-100, -270, 100, 0), 46, 46); c.drawRRect(r, fill('#1E1F22', int(255 * a))); c.drawRRect(r, stroke(8)); c.restore()
    c.restore(); grade(c, 'gray', .6); vignette(c)


def sh_decide(c, t, u, lt, expr='worried', look=(0, 0)):
    c.save(); cam(c, t, 1100, 560, 1.6, z1=1.8, u=u); S.living(c, t, city, 'gray', curtain_k=.8); S.table(c)
    hero(c, 1180, 900, t=t, view='q', dir=-1, sit=200, expr=expr, look=look, hands=((80, 160), (-40, 160))); c.restore(); grade(c, 'dark', .6)
    c.drawRect(skia.Rect(0, 0, W, H), lgrad(0, 0, W, 0, [('#000000', 0), ('#000000', 140)])); vignette(c)


def sh_pack(c, t, u, lt):
    c.drawRect(skia.Rect(0, 0, W, H), fill('#2E2A26')); c.drawRect(skia.Rect(0, 700, W, H), fill('#4A3A2C'))
    c.save(); c.translate(960, 900); c.scale(1.6, 1.6)
    r = skia.RRect.MakeRectXY(skia.Rect(-150, -300, 150, 0), 60, 60); c.drawRRect(r, fill('#1E1F22')); c.drawRRect(r, stroke(8))
    c.drawRect(skia.Rect(-130, -300, 130, -260), fill('#0E0E10'))
    c.restore()
    its = [('bottle', 2.0), ('can', 2.9), ('flashlight', 4.4), ('firstaid', 6.2), ('docs', 8.0)]
    for i, (k_, at) in enumerate(its):
        q = K(lt, at - 1.6, .9)
        if 0 < q < 1:
            x = lerp(300 + i * 320, 960, ease(q)); y = lerp(760, 470, ease(q)) - math.sin(q * math.pi) * 160; S.item(c, k_, x, y, 1.1 * (1 - .4 * q))
        elif q <= 0: S.item(c, k_, 300 + i * 320, 760, 1.1)
    vignette(c)


def sh_lock(c, t, u, lt):
    c.save(); cam(c, t, 1000, 560, 1.6, z1=1.5, u=u); S.hallway_out(c, t, 'gray')
    d = skia.Rect(860, 200, 1160, 860); c.drawRect(d, fill('#6A5A44')); c.drawRect(d, stroke(8)); c.drawCircle(1120, 540, 16, fill('#C9A23A')); c.drawCircle(1120, 540, 16, stroke(5))
    turn = K(lt, .3, .5); hero(c, 1300, 960, t=t, view='q', dir=-1, expr='determined', hands=(None, (-170, -40 - 30 * turn)), look=(-.8, 0))
    c.restore(); grade(c, 'gray', .6); vignette(c)


def sh_abandoned(c, t, u, lt, focus=0):
    c.save(); cam(c, t, lerp(860, 1060, u), 540, 1.0 + .06 * focus); S.day_city(c, t, city, 'gray', smoke=1.0)
    for k, (x, d, colr) in enumerate([(200, 1, '#7A2A2A'), (700, -1, '#C9C9C9'), (1250, 1, '#2E4A6E'), (1750, -1, '#5A5F3A')]):
        S.parked_car(c, x, S.ROAD_Y - (k % 2) * 14, d, colr, 1.4, door_open=k % 2 == 0, broken=True)
    for i in range(30):   # debris + paper on the pavement
        r = random.Random(i); x = r.uniform(0, W); y = r.uniform(950, 1010); c.drawRect(skia.Rect(x, y, x + r.uniform(10, 30), y + 6), fill('#8A8478' if i % 3 else '#E8E2D0', 200))
    if focus >= 3:
        rr = random.Random(5); ppl = []
        for i in range(10):
            sp = rr.uniform(.6, 1.1) * (1 if rr.random() < .5 else -1); x = (rr.uniform(0, W) + t * 100 * sp) % (W + 400) - 200; ppl.append((S.WALK_Y - 30 + rr.uniform(0, 60), x, sp, i))
        for y, x, sp, i in sorted(ppl): S.person(c, x, y, .36, 900 + i, t, walk=abs(sp), d=1 if sp > 0 else -1, bag=True)
    c.restore(); grade(c, 'gray', .85); vignette(c)


def sh_walk_gray(c, t, u, lt, expr='determined', map_=False):
    x = lerp(400, 1500, u)
    c.save(); cam(c, t, lerp(860, 1060, u), 540, 1.0); S.day_city(c, t, city, 'gray', smoke=.6)
    S.parked_car(c, 900, S.ROAD_Y, -1, '#7A2A2A', 1.4, door_open=True, broken=True)
    hero(c, x, S.WALK_Y, s=.42, t=t, **S.hero_walk(t, 1.0, expr=expr, dirt=.4)); c.restore(); grade(c, 'gray', .8); vignette(c)


def sh_sign(c, t, u, lt):
    c.save(); cam(c, t, 960, 560, 1.0, z1=1.1, u=u); S.day_city(c, t, city, 'gray')
    c.drawLine(1100, S.WALK_Y - 40, 1100, 380, stroke(14, '#2A2C30')); s = skia.Rect(840, 360, 1360, 500); c.drawRect(s, fill('#1F5A9A')); c.drawRect(s, stroke(8))
    S.sign_text(c, ['EMERGENCY SHELTER', '2 KM  →'], s)
    hero(c, 760, S.WALK_Y, s=.46, t=t, view='q', dir=1, expr='focused', look=(.6, -.8), dirt=.4); c.restore(); grade(c, 'gray', .7); vignette(c)


def sh_hear(c, t, u, lt):
    c.save(); cam(c, t, 1000, 640, 1.5, z1=1.65, u=u); S.day_city(c, t, city, 'gray', smoke=.5)
    turn = K(lt, .4, .4); hero(c, 1000, S.WALK_Y, s=.46, t=t, view='side' if turn < .5 else 'q', dir=1 if turn < .5 else -1, expr='surprised' if turn > .5 else 'determined', look=(-1, 0), dirt=.4)
    c.restore(); grade(c, 'gray', .7); vignette(c)


def sh_fallen(c, t, u, lt):
    c.save(); cam(c, t, 960, 700, 1.3, z1=1.45, u=u); S.day_city(c, t, city, 'gray', smoke=.5)
    S.parked_car(c, 1450, S.ROAD_Y, -1, '#C9C9C9', 1.4, broken=True)
    C.draw(c, 1060, S.WALK_Y, .38, dict(view='side', dir=1, rot=-78, pal=S.FALLEN, pack=False, expr='pain', hands=(None, (180, -160 + 30 * math.sin(t * 3)))))
    c.restore(); grade(c, 'gray', .75); vignette(c)


def sh_hesitate(c, t, u, lt):
    c.save(); cam(c, t, 1000, 960 - 872 * HERO_S + 80, 2.8, z1=3.1, u=u); S.day_city(c, t, city, 'gray'); c.restore(); grade(c, 'gray', .7)
    c.save(); cam(c, t, 1000, 960 - 872 * HERO_S + 80, 2.8, z1=3.1, u=u)
    hero(c, 1000, 960, t=t, view='front', expr='worried', look=(math.sin(lt * 1.6) * .9, 0), dirt=.4); c.restore(); grade(c, 'gray', .2); vignette(c)


def sh_turn_back(c, t, u, lt):
    c.save(); cam(c, t, 960, 600, 1.1); S.day_city(c, t, city, 'gray', smoke=.5)
    C.draw(c, 760, S.WALK_Y, .36, dict(view='side', dir=1, rot=-78, pal=S.FALLEN, pack=False, expr='pain'))
    x = lerp(1400, 1000, ease(u)); hero(c, x, S.WALK_Y, s=.44, t=t, **S.hero_walk(t, 1.1, dir=-1, expr='determined', dirt=.4)); c.restore(); grade(c, 'gray', .75); vignette(c)


def sh_help_up(c, t, u, lt):
    k = ease(K(lt, .3, 2.2))
    c.save(); cam(c, t, 900, 700, 1.3, z1=1.4, u=u); S.day_city(c, t, city, 'gray', smoke=.5)
    C.draw(c, 800, S.WALK_Y, .44, dict(view='q', dir=1, rot=lerp(-60, 0, k), sit=lerp(260, 0, k) if k < 1 else 0, pal=S.FALLEN, pack=False, expr='pain', hands=(None, (140, -200 * k))))
    hero(c, 1000, S.WALK_Y, s=.46, t=t, view='q', dir=-1, expr='determined', hands=((-200, lerp(140, 0, k)), (-160, lerp(160, 20, k))), dirt=.4)
    c.restore(); grade(c, 'gray', .75); vignette(c)


def sh_together(c, t, u, lt, mood='gray'):
    x = lerp(300, 1400, u)
    c.save(); cam(c, t, lerp(860, 1060, u), 560, 1.05); S.day_city(c, t, city, mood, smoke=.4)
    lg, bob, sw = C.walk_frame(t * 4.2, .6)
    C.draw(c, x - 90, S.WALK_Y, .44, dict(view='side', dir=1, pal=S.FALLEN, pack=False, legs=lg, bob=bob * .6, expr='pain', hands=((160, -60), None), lean=6))
    lg2, bob2, sw2 = C.walk_frame(t * 4.2 + 1.5, .6)
    hero(c, x + 30, S.WALK_Y + 6, s=.44, t=t, view='side', dir=1, legs=lg2, bob=bob2 * .6, expr='determined', hands=((-170, -40), None), dirt=.6)
    c.restore(); grade(c, mood, .7); vignette(c)


DOOR_X, DOOR_Y, LINE_Y = 960, 820, 838


def shelter_queue(c, t, n=7, speed=70.0, gap=180.0, s=.3, seed=1000, start=-260.0, until=None):
    """An orderly single-file line walking to the shelter door; each person turns and goes in."""
    ppl = []
    for i in range(n):
        x = start + (t * speed) % gap + (n - 1 - i) * gap - gap   # evenly spaced, all moving right
        if until is not None and x > until: continue
        if x < DOOR_X - 60:
            ppl.append((LINE_Y, lambda x=x, i=i: S.person(c, x, LINE_Y, s, seed + i, t, walk=.55, d=1, bag=True, expr='tired')))
        else:   # through the door: back view, stepping in and fading into the light
            k = min(1.0, (x - (DOOR_X - 60)) / 110.0)
            if k >= 1: continue
            def f(k=k, i=i):
                c.saveLayerAlpha(None, int(255 * (1 - k)))
                S.person(c, DOOR_X, LINE_Y - 22 * k, s * (1 - .12 * k), seed + i, t, view='back', walk=0, bag=True)
                c.restore()
            ppl.append((LINE_Y - 1, f))
    return ppl


def stanchions(c):
    for x in range(160, 860, 140):
        c.drawLine(x, LINE_Y + 40, x, LINE_Y - 30, stroke(8, '#2A2A2E')); c.drawCircle(x, LINE_Y - 32, 8, fill('#C9A23A'))
        if x + 140 < 860: p = skia.Path(); p.moveTo(x, LINE_Y - 30); p.quadTo(x + 70, LINE_Y - 8, x + 140, LINE_Y - 30); c.drawPath(p, stroke(6, '#B22A22'))
        c.drawOval(skia.Rect(x - 24, LINE_Y + 34, x + 24, LINE_Y + 46), fill('#2A2A2E'))


def workers(c, t, s=.32):
    C.draw(c, 1250, LINE_Y + 10, s, dict(view='front', pal=S.WORKER, pack=False, feat=dict(vest=1), expr='calm', prop=('flashlight', 0), hands=((-30, 160), None), blink=blink(t, 0)))
    C.draw(c, 1140, LINE_Y - 4, s, dict(view='q', dir=-1, pal=S.WORKER, pack=False, feat=dict(vest=1), expr='calm', hands=(None, (-240, 40 + 20 * math.sin(t * 2 + 1))), blink=blink(t, 1)))


def sh_shelter_wide(c, t, u, lt):
    c.save(); cam(c, t, 960, 600, 1.3, z1=1.08, u=u); S.shelter_ext(c, t)
    for _, f in sorted(shelter_queue(c, t), key=lambda q: q[0]): f()
    workers(c, t); stanchions(c)
    c.restore(); grade(c, 'dusk', .5); vignette(c)


def sh_arrive(c, t, u, lt):
    c.save(); cam(c, t, 900, 640, 1.55, z1=1.65, u=u); S.shelter_ext(c, t)
    for _, f in sorted(shelter_queue(c, t, n=3, s=.32, seed=1100, start=380.0), key=lambda q: q[0]): f()
    workers(c, t, .34)
    x = lerp(330, 560, ease(u)); lg, bob, sw = C.walk_frame(t * 4.0, .5)
    C.draw(c, x - 110, LINE_Y + 4, .34, dict(view='side', dir=1, pal=S.FALLEN, pack=False, legs=lg, expr='pain', hands=((150, -60), None)))
    hero(c, x, LINE_Y + 8, s=.34, t=t, view='side', dir=1, legs=lg, expr='hopeful', dirt=.7, hands=((-160, -40), None))
    stanchions(c); c.restore(); grade(c, 'dusk', .45); vignette(c)


def shelter_people(c, t):
    """Everyone else in the shelter, each doing something different: asleep, sitting, standing and talking, a worker with water."""
    def cot_x(i): return -100 + i * 360
    def sleeper(i, seed, flip=False):
        x0 = cot_x(i); br = math.sin(t * 1.3 + seed) * 2   # slow breathing; head on the pillow at the right end
        S.person(c, x0 + 15, 812, .29, seed, t, view='side', d=1, expr='tired', rot=90, blink=1.0)
        bl = skia.Path(); bl.moveTo(x0 + 10, 778 - br); bl.quadTo(x0 + 100, 764 - br, x0 + 175, 780 - br); bl.lineTo(x0 + 180, 826); bl.lineTo(x0 + 8, 826); bl.close()
        c.drawPath(bl, fill(['#6B4A3A', '#3F5F6A', '#7A6A3A'][seed % 3])); c.drawPath(bl, stroke(5))
    sleeper(1, 2101); sleeper(5, 2106)
    # one person sitting on the edge of a cot: hips on the cot top (y 820), feet flat on the floor
    S.person(c, cot_x(4) + 150, 905, .4, 2105, t, view='front', expr='tired', sit=270, hands=((40, 250), (-40, 250)))
    # a worker handing out water further back
    C.draw(c, 1880, 880, .42, dict(view='q', dir=-1, pal=S.WORKER, pack=False, feat=dict(vest=1), expr='calm', prop=('bottle', 1), hands=((20, 284), (-170, 40)), blink=blink(t, 3)))


def sh_inside(c, t, u, lt):
    c.save(); cam(c, t, 960, 600, 1.3, z1=1.42, u=u); S.shelter_int(c, t); shelter_people(c, t)
    x = lerp(700, 1000, ease(u)); lg, bob, sw = C.walk_frame(t * 3.4, .5)
    hero(c, x, 960, t=t, view='side', dir=1, legs=lg if u < .98 else None, expr='hopeful', dirt=.8); c.restore(); grade(c, 'warm', .6); vignette(c, .9)


def sh_sit(c, t, u, lt):
    k = ease(K(lt, .1, .9))
    c.save(); cam(c, t, 980, 600, 1.6, z1=1.7, u=u); S.shelter_int(c, t); shelter_people(c, t)
    S.hero_cot(c); hero(c, 1000, 960, t=t, view='front', sit=lerp(0, 210, k), expr='exhausted', dirt=1.0, hands=((60, lerp(280, 200, k)), (-60, lerp(280, 200, k))))
    c.restore(); grade(c, 'warm', .6); vignette(c)


def sh_dirty(c, t, u, lt):
    c.save(); cam(c, t, 1000, 640, 2.6, z1=2.8, u=u); S.shelter_int(c, t); shelter_people(c, t); S.hero_cot(c); hero(c, 1000, 960, t=t, view='front', sit=210, expr='exhausted', dirt=1.0, hands=((60, 200), (-60, 200))); c.restore(); grade(c, 'warm', .6); vignette(c)


def sh_alive(c, t, u, lt):
    c.save(); cam(c, t, 1000, 640, 2.6, z1=2.85, u=u); S.shelter_int(c, t); shelter_people(c, t)
    S.hero_cot(c); hero(c, 1000, 960, t=t, view='front', sit=210, expr='relief', dirt=1.0, hands=((60, 200), (-60, 200))); c.restore(); grade(c, 'warm', .5); vignette(c)


def sh_window_dark(c, t, u, lt):
    c.save(); cam(c, t, 760, 520, 1.35, z1=1.5, u=u); S.shelter_int(c, t); shelter_people(c, t)
    c.save(); c.clipRect(skia.Rect(260 + 560 - 560, 180, 560 + 260 + 300 - 560 + 560 - 260, 420)); c.restore()
    for wx in (260, 820, 1380):
        c.save(); c.clipRect(skia.Rect(wx, 180, wx + 300, 420)); c.translate(wx, 180); c.scale(300 / W * 1.6, 300 / W * 1.6); c.translate(-300, -300)
        city.sky(c, t, 1); city.buildings(c, t, 0, lit=0); city.buildings(c, t, 1, lit=0); city.buildings(c, t, 2, lit=0); c.restore()
    hero(c, 700, 980, s=.75, t=t, view='back', sit=210, dirt=1.0)
    c.restore(); grade(c, 'warm', .5); vignette(c)


def sh_survived(c, t, u, lt):
    sh_window_dark(c, t, u, lt); c.drawRect(skia.Rect(0, 0, W, H), fill('#000000', int(120 * K(lt, 0, .6))))
    a = int(255 * K(lt, .9, .5))
    if a: S.countdown(c, t, 0, y=430, size=150, a=a, big=True)


def sh_pullback(c, t, u, lt):
    c.save(); cam(c, t, 960, 560, 1.6, z1=.95, u=u)
    city.sky(c, t, 1); city.buildings(c, t, 0, lit=0); city.buildings(c, t, 1, lit=0)
    c.save(); c.translate(560, 300); c.scale(.45, .45); S.shelter_ext(c, t, mood='dusk'); c.restore()
    city.buildings(c, t, 2, lit=0) if u > 2 else None
    c.restore(); night_grade(c, .35 + .3 * u); vignette(c, 1.2)


def sh_question(c, t, u, lt):
    c.save(); cam(c, t, 960, 560, 1.0, z1=1.12, u=u)
    city.sky(c, t, 1); city.buildings(c, t, 0, lit=0); city.buildings(c, t, 1, lit=0); city.buildings(c, t, 2, lit=0); city.street(c, 999, y0=900)
    c.restore(); night_grade(c, .7); vignette(c, 1.3)
    hero(c, 960, 1060, s=.5, t=t, view='back', dirt=.6)


def sh_end(c, t, u, lt):
    c.drawRect(skia.Rect(0, 0, W, H), fill('#050608'))
    c.drawCircle(W / 2, 470, 500, rgrad(W / 2, 470, 500, [('#2A3A20', 90), ('#2A3A20', 0)]))
    hero(c, W / 2, 600, s=.42, t=t, view='front', expr='determined')
    a = int(255 * K(lt, .4, .8)); S.text(c, 'EVERY DISASTER HAS ONE SURVIVOR.', W / 2, 760, 64, '#E8E2D0', a)
    a2 = int(255 * K(lt, 1.4, .8)); S.text(c, 'LAST ONE ALIVE', W / 2, 850, 40, '#8A9A5A', a2)


# ---------------------------------------------------------------- the timeline (voice time, shot)
Q = 0.4   # transcript word times run ~0.4 s early
SHOTS = [
    (31.0, sh_call), (34.2, sh_nothing), (35.4, sh_news), (38.8, sh_radio), (42.3, sh_static), (44.5, sh_dawn),
    (48.6, sh_bottles), (51.2, sh_fill), (54.6, sh_tub), (59.3, sh_leave), (61.8, sh_crowd), (64.5, sh_market),
    (70.9, sh_shelf), (75.0, sh_chaos), (76.4, sh_home_sunset), (79.1, sh_curtains), (80.6, sh_powerbank), (84.4, sh_supplies),
    (91.4, sh_dusk_window), (95.2, sh_bed), (98.0, sh_sirens), (102.8, sh_changing),
    (105.3, sh_wake), (108.4, lambda c, t, u, lt: sh_tap(c, t, u, lt, drip=1.2)), (110.7, lambda c, t, u, lt: sh_tap(c, t, u, lt, drip=.4, hand=True)),
    (112.1, lambda c, t, u, lt: sh_tap(c, t, u, lt, dry=True)), (112.8, lambda c, t, u, lt: sh_face(c, t, u, lt, 'scared')),
    (115.0, sh_table_water), (118.4, lambda c, t, u, lt: sh_table_water(c, t, u, lt, pour=True)), (124.1, sh_sofa),
    (127.7, sh_knock), (131.7, lambda c, t, u, lt: sh_face(c, t, u, lt, 'scared', 'dark', (-1, 0))), (132.6, sh_approach), (133.9, sh_peek),
    (135.7, sh_peephole), (139.4, sh_neighbor), (143.4, lambda c, t, u, lt: sh_face(c, t, u, lt, 'worried', 'dark', (-.8, .2), 'door')),
    (144.3, sh_look_back), (147.2, sh_walk_back), (153.8, sh_pick_bottle),
    (156.5, lambda c, t, u, lt: sh_neighbor(c, t, u, lt, give=ease(K(lt, .2, 1.4)))), (158.9, lambda c, t, u, lt: sh_neighbor(c, t, u, lt, give=1.0, thank=True)),
    (160.2, lambda c, t, u, lt: sh_neighbor(c, t, u, lt, expr='worried', phone=False)), (161.6, sh_station),
    (167.4, lambda c, t, u, lt: sh_face(c, t, u, lt, 'worried', 'dark', (0, .3), 'door')),
    (170.6, sh_heli), (174.5, sh_ots_vehicles), (180.9, lambda c, t, u, lt: sh_face(c, t, u, lt, 'hopeful', 'dusk', (.5, -.2))),
    (182.4, sh_silent),
    (188.8, lambda c, t, u, lt: sh_wake(c, t, u, lt, 'gray', False)), (191.6, sh_van), (196.4, sh_leaving),
    (201.8, sh_inventory), (210.6, sh_decide), (215.9, lambda c, t, u, lt: sh_decide(c, t, u, lt, 'worried', (-1, 0))),
    (219.8, lambda c, t, u, lt: sh_face(c, t, u, lt, 'determined', 'gray')), (221.7, sh_pack), (231.7, sh_lock),
    (233.3, lambda c, t, u, lt: sh_walk_gray(c, t, u, lt)), (235.1, sh_abandoned), (239.1, lambda c, t, u, lt: sh_abandoned(c, t, u, lt, 1)),
    (241.7, lambda c, t, u, lt: sh_abandoned(c, t, u, lt, 2)), (243.5, lambda c, t, u, lt: sh_abandoned(c, t, u, lt, 3)),
    (246.3, sh_walk_gray), (248.0, sh_sign), (252.4, sh_hear), (256.4, sh_fallen), (259.3, sh_hesitate), (263.8, sh_turn_back),
    (265.5, sh_help_up), (267.6, sh_together), (270.6, lambda c, t, u, lt: sh_together(c, t, u, lt, 'dusk')), (272.5, sh_shelter_wide),
    (280.4, sh_arrive), (281.4, sh_inside), (284.2, sh_sit), (285.6, sh_dirty), (289.6, sh_alive), (292.1, sh_window_dark),
    (298.2, sh_survived), (301.3, sh_pullback), (304.3, sh_question), (314.2, sh_end),
]
SUB_AT = (52.2, 118.6, 238.7)   # output times of the three subscribe reminders (top-left, over quiet backgrounds)
DAY_CARDS = [(105.3, 'DAY 2', 48.0), (188.8, 'DAY 3', 24.0)]


def frame(c, t):
    vt = t - V
    if vt < SHOTS[0][0] + Q:
        OPEN.frame(c, min(t, 34.3)); return
    for i, (a, f) in enumerate(SHOTS):
        a += Q; b = (SHOTS[i + 1][0] + Q) if i + 1 < len(SHOTS) else VOICE_END + 3.0
        if a <= vt < b: break
    lt = vt - a; u = min(1.0, lt / max(.1, b - a))
    c.save(); f(c, t, u, lt); c.restore()
    # day cards with the big countdown
    for at, name, hrs in DAY_CARDS:
        k = vt - (at + Q)
        if -0.0 <= k < 2.2:
            a_ = min(1, k / .3) * min(1, (2.2 - k) / .4); c.drawRect(skia.Rect(0, 0, W, H), fill('#000000', int(200 * a_)))
            S.text(c, name, W / 2, 470, 90, '#E8E2D0', int(255 * a_)); S.countdown(c, t, hrs, y=640, size=120, a=int(255 * a_), big=True)
    # the running countdown in the corner
    if 34.5 - V <= vt < 298.2 + Q and not any(0 <= vt - (at + Q) < 2.2 for at, _, _ in DAY_CARDS):
        S.countdown(c, t, hours_left(vt), a=200)
    SUB.draw(c, t, SUB_AT)
    grain(c, t, .8)
    c.drawRect(skia.Rect(0, 0, W, 60), fill('#000000')); c.drawRect(skia.Rect(0, H - 60, W, H), fill('#000000'))
    fo = K(t, DUR - 1.5, 1.5)
    if fo > 0: c.drawRect(skia.Rect(0, 0, W, H), fill('#000000', int(255 * fo)))


def render(out, t0=0.0, t1=DUR, stills=None):
    surf = skia.Surface(W, H); c = surf.getCanvas()
    if stills:
        from PIL import Image
        for t in stills:
            c.clear(skia.Color(0, 0, 0)); frame(c, t); a = surf.makeImageSnapshot().toarray()
            Image.fromarray(a[..., [2, 1, 0]]).save(f'{out}/still_{t:06.2f}.jpg', quality=85)
        return
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    n0, n1 = int(round(t0 * FPS)), int(round(t1 * FPS))
    for i in range(n0, n1):
        t = i / FPS; c.clear(skia.Color(0, 0, 0)); frame(c, t); p.stdin.write(surf.makeImageSnapshot().toarray().tobytes())
        if (i - n0) % 300 == 0: print(f'{i - n0}/{n1 - n0}', flush=True)
    p.stdin.close(); p.wait()


if __name__ == '__main__':
    if sys.argv[1] == 'stills': render(sys.argv[2], stills=[float(x) for x in sys.argv[3].split(',')])
    else: render(sys.argv[2], float(sys.argv[3]), float(sys.argv[4]))
