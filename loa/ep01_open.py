"""Episode 01 opening test (voice 0:00-0:31), rendered with a 3.2 s cold open before the voice."""
import math, sys, subprocess
import numpy as np, skia
from . import char as C
from .world import (W, H, Camera, City, apartment, night_grade, vignette, grain, dust, draw_car, K, ease, lerp, lgrad, rgrad, blur)
from .char import fill, stroke, col

V = 3.2                     # the voice starts here
FPS = 30
city = City(seed=11, cut=3.0, wave=1.6)
CUTS = [(0, 6.7, 'wide'), (6.7, 8.2, 'phone_med'), (8.2, 11.8, 'phone_insert'), (11.8, 13.7, 'face1'), (13.7, 17.6, 'ots'),
        (17.6, 20.0, 'traffic'), (20.0, 22.4, 'street'), (22.4, 26.0, 'window_side'), (26.0, 28.2, 'face2'), (28.2, 31.3, 'skyline'),
        (31.3, 36.0, 'final')]
DUR = 36.0


def blink(t, ph=0.0):
    u = (t + ph) % 3.7; return 1.0 if u < .12 else 0.0


def idle(t): return 4 * math.sin(t * 2.1)


# ---------------------------------------------------------------- shots
def s_wide(c, t, a, b):
    u = ease(K(t, a, b - a)); cam = Camera(W / 2, H / 2 + 40, lerp(1.0, 1.14, u), shake=(6 if 3.0 < t < 3.6 else 0)); c.save(); cam.apply(c, t)
    bo = 1 - city.power(t, W / 2, 1)
    city.sky(c, t, bo); city.buildings(c, t, 0); city.buildings(c, t, 1); city.buildings(c, t, 2); city.street(c, t, y0=900)
    city.traffic_light(c, 1340, 560, t, .9)
    c.restore(); night_grade(c, .35 + .4 * bo)


def phone_hold(t):
    return dict(view='q', dir=-1, hands=(None, (40, -150)), prop=('phone', 1), bob=idle(t) * .3, blink=blink(t), look=(-.6, .5))


def s_phone_med(c, t, a, b):
    u = ease(K(t, a, b - a)); cam = Camera(1000, 600, lerp(1.45, 1.6, u)); c.save(); cam.apply(c, t)
    apartment(c, t, city, lamp_on=0); c.restore(); night_grade(c, .5)
    c.save(); cam.apply(c, t)
    C.draw(c, 1000, 960, .62, dict(phone_hold(t), expr='worried'))
    c.restore(); night_grade(c, .18)
    c.save(); cam.apply(c, t); c.drawCircle(1050, 960 - 860 * .62, 150, blur(fill('#9FC3FF', 60), 40)); c.restore()   # phone glow on the face


def big_phone(c, t, a, b):
    u = ease(K(t, a, b - a)); c.drawRect(skia.Rect(0, 0, W, H), fill('#0B0F1A'))
    c.drawCircle(980, 560, 700, rgrad(980, 560, 700, [('#3D5A8A', 90), ('#3D5A8A', 0)]))
    c.save(); c.translate(980 + 20 * math.sin(t * .8), 600 - 30 * u); c.rotate(-6 + 2 * math.sin(t * .7)); c.scale(lerp(1.0, 1.06, u), lerp(1.0, 1.06, u))
    r = skia.RRect.MakeRectXY(skia.Rect(-230, -420, 230, 420), 50, 50); c.drawRRect(r, fill('#16161A')); c.drawRRect(r, stroke(12, '#050506'))
    sc = skia.RRect.MakeRectXY(skia.Rect(-205, -390, 205, 390), 34, 34); c.drawRRect(sc, lgrad(0, -390, 0, 390, ['#1C2A4A', '#0E1426']))
    fnt = skia.Font(skia.Typeface('DejaVu Sans', skia.FontStyle.Bold()), 34)
    c.drawString('9:41', -170, -330, fnt, fill('#E8EEF8'))
    # signal bars
    nos = t > V + 6.6
    for k in range(4):
        h = 10 + k * 8; c.drawRect(skia.Rect(80 + k * 16, -330 - h, 92 + k * 16, -330), fill('#E8EEF8', 60 if nos else 230))
    # wifi icon, then a slash through it
    cx, cy = 0, -60
    for k, rr in enumerate((110, 75, 40)):
        c.drawArc(skia.Rect(cx - rr, cy - rr, cx + rr, cy + rr), 225, 90, False, stroke(18, '#E8EEF8', 230))
    c.drawCircle(cx, cy + 0, 14, fill('#E8EEF8'))
    if t > V + 5.0:
        k = min(1, (t - V - 5.0) / .25); c.drawLine(-110, -170, -110 + 220 * k, -170 + 220 * k, stroke(16, '#FF453A'))
        f2 = skia.Font(skia.Typeface('DejaVu Sans', skia.FontStyle.Bold()), 40); txt = 'No Internet'
        c.drawString(txt, -f2.measureText(txt) / 2, 110, f2, fill('#FF453A', int(255 * k)))
    if nos:
        k = min(1, (t - V - 6.6) / .25); f2 = skia.Font(skia.Typeface('DejaVu Sans', skia.FontStyle.Bold()), 40); txt = 'No Service'
        c.drawString(txt, -f2.measureText(txt) / 2, 190, f2, fill('#E8EEF8', int(255 * k)))
        c.drawString('No Service', 20, -300, skia.Font(skia.Typeface('DejaVu Sans'), 22), fill('#E8EEF8', int(200 * k)))
    c.restore()
    # the mitten hand holding it
    c.drawCircle(1180 + 20 * math.sin(t * .8), 900, 150, fill('#FFFFFF')); c.drawCircle(1180 + 20 * math.sin(t * .8), 900, 150, stroke(14, '#141416'))
    c.drawRect(skia.Rect(1220, 960, 1700, 1300), fill('#4F5A2C')); c.drawRect(skia.Rect(1220, 960, 1700, 1300), stroke(14, '#141416'))
    vignette(c, 1.0)


def s_face(c, t, a, b, expr0, expr1, flip):
    u = ease(K(t, a, b - a)); c.save()
    cam = Camera(1000, 960 - 872 * .62 + 40, lerp(3.1, 3.5, u), shake=1.2); cam.apply(c, t)
    apartment(c, t, city, lamp_on=0)
    c.restore(); night_grade(c, .45)
    c.save(); cam.apply(c, t)
    e = expr0 if t < a + flip else expr1
    C.draw(c, 1000, 960, .62, dict(view='front', expr=e, blink=blink(t, .8), look=(.5 * math.sin(t * .6), -.2), bob=idle(t) * .3))
    c.restore(); night_grade(c, .15)
    c.drawRect(skia.Rect(0, 0, W, H), rgrad(1400, 300, 900, [('#7FA6FF', 40), ('#7FA6FF', 0)]))   # window light from the right


def s_ots(c, t, a, b):
    u = ease(K(t, a, b - a)); cam = Camera(lerp(980, 1000, u), 470, lerp(1.25, 1.45, u)); c.save(); cam.apply(c, t)
    apartment(c, t, city, lamp_on=0); c.restore(); night_grade(c, .4)
    c.save(); cam.apply(c, t)
    C.draw(c, 800, 1330, 1.0, dict(view='back', bob=idle(t) * .4))
    c.restore(); night_grade(c, .2); vignette(c, .9)


def s_traffic(c, t, a, b):
    u = ease(K(t, a, b - a)); cam = Camera(lerp(1180, 1240, u), 520, 1.7, rot=lerp(-1.5, 1, u)); c.save(); cam.apply(c, t)
    city.sky(c, t, 1); city.buildings(c, t, 1); city.buildings(c, t, 2); city.street(c, t, y0=900)
    city.traffic_light(c, 1240, 470, t, 1.0)
    c.restore(); night_grade(c, .7); vignette(c)


def s_street(c, t, a, b):
    from . import sets as SS
    u = ease(K(t, a, b - a)); cam = Camera(lerp(700, 1250, u), 760, 1.35); c.save(); cam.apply(c, t)
    city.sky(c, t, 1); city.buildings(c, t, 1); city.buildings(c, t, 2); city.street(c, t, y0=830)
    # pavement in front of the road: people stand here, never between the cars
    c.drawRect(skia.Rect(-W, 1010, 2 * W, 1026), fill('#2E3138')); c.drawRect(skia.Rect(-W, 1026, 2 * W, 2 * H), fill('#1E2026'))
    for i in range(-10, 40): c.drawLine(i * 120, 1026, i * 120 - 40, 1300, stroke(2, '#17191E'))
    for k, px in enumerate((560, 980, 1500)):   # neighbours looking at dead phones (not the hero: their own clothes)
        x = px + 10 * math.sin(t + k); y = 1075 + k * 6; d = (-1) ** k
        SS.person(c, x, y, .27, 40 + k * 7, t, view='q', d=d, expr='worried', prop=('phone', 1), hands=(None, (30, -170)))
        c.drawCircle(x + d * 60, y - 1000 * .27 * .62, 60, blur(fill('#CFE0FF', 80), 20))
    c.restore(); night_grade(c, .65); vignette(c)


def s_window_side(c, t, a, b):
    u = ease(K(t, a, b - a)); cam = Camera(lerp(1080, 1160, u), 560, lerp(1.35, 1.45, u)); c.save(); cam.apply(c, t)
    apartment(c, t, city, lamp_on=0); c.restore(); night_grade(c, .45)
    c.save(); cam.apply(c, t)
    C.draw(c, 1380, 960, .62, dict(view='side', dir=-1, expr='neutral', blink=blink(t, .3), bob=idle(t) * .3, look=(0, -.3), head_tilt=-3 * math.sin(t * .8)))
    c.restore(); night_grade(c, .18); vignette(c, .8)


def s_skyline(c, t, a, b):
    u = ease(K(t, a, b - a)); cam = Camera(W / 2, H / 2 + 60, lerp(1.25, 1.02, u)); c.save(); cam.apply(c, t)
    city.sky(c, t, 1); city.buildings(c, t, 0); city.buildings(c, t, 1); city.buildings(c, t, 2); city.street(c, t, y0=900)
    c.restore(); night_grade(c, .7); vignette(c, 1.1)


def s_final(c, t, a, b):
    u = ease(K(t, a, 4.0)); cam = Camera(lerp(960, 960, u), lerp(560, 540, u), lerp(1.5, 1.0, u)); c.save(); cam.apply(c, t)
    apartment(c, t, city, lamp_on=0); c.restore(); night_grade(c, .5)
    c.save(); cam.apply(c, t)
    C.draw(c, 960, 960, .62, dict(view='back', bob=idle(t) * .3)); c.restore(); night_grade(c, .2); vignette(c, 1.2)
    # 72:00:00 appears on "72 hours" and starts counting down
    k = K(t, V + 25.6, .6)
    if k > 0:
        left = 72 * 3600 - max(0, t - (V + 26.4)) * 1
        hh, mm, ss = int(left // 3600), int(left % 3600 // 60), int(left % 60)
        txt = f'{hh:02d}:{mm:02d}:{ss:02d}'; f = skia.Font(skia.Typeface('DejaVu Sans Mono', skia.FontStyle.Bold()), 120)
        tw = f.measureText(txt); p = fill('#E8E2D0', int(235 * k)); c.drawString(txt, W / 2 - tw / 2, 230, f, blur(fill('#FF4A3A', int(150 * k)), 18)); c.drawString(txt, W / 2 - tw / 2, 230, f, p)
    fo = K(t, DUR - 1.2, 1.2)
    if fo > 0: c.drawRect(skia.Rect(0, 0, W, H), fill('#000000', int(255 * fo)))


def frame(c, t):
    for a, b, name in CUTS:
        if a <= t < b: break
    if name == 'wide': s_wide(c, t, a, b)
    elif name == 'phone_med': s_phone_med(c, t, a, b)
    elif name == 'phone_insert': big_phone(c, t, a, b)
    elif name == 'face1': s_face(c, t, a, b, 'worried', 'worried', 0)
    elif name == 'ots': s_ots(c, t, a, b)
    elif name == 'traffic': s_traffic(c, t, a, b)
    elif name == 'street': s_street(c, t, a, b)
    elif name == 'window_side': s_window_side(c, t, a, b)
    elif name == 'face2': s_face(c, t, a, b, 'neutral', 'scared', .6)
    elif name == 'skyline': s_skyline(c, t, a, b)
    else: s_final(c, t, a, b)
    grain(c, t, .8)
    # letterbox
    c.drawRect(skia.Rect(0, 0, W, 60), fill('#000000')); c.drawRect(skia.Rect(0, H - 60, W, H), fill('#000000'))
    fi = 1 - K(t, 0, .8)
    if fi > 0: c.drawRect(skia.Rect(0, 0, W, H), fill('#000000', int(255 * fi)))


def render(out, t0=0.0, t1=DUR, stills=None):
    surf = skia.Surface(W, H); c = surf.getCanvas()
    if stills:
        from PIL import Image
        for t in stills:
            c.clear(skia.Color(0, 0, 0)); frame(c, t); a = surf.makeImageSnapshot().toarray()
            Image.fromarray(a[..., [2, 1, 0]]).save(f'{out}/still_{t:05.2f}.jpg', quality=88)
        return
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    n = int((t1 - t0) * FPS)
    for i in range(n):
        t = t0 + i / FPS; c.clear(skia.Color(0, 0, 0)); frame(c, t); p.stdin.write(surf.makeImageSnapshot().toarray().tobytes())
        if i % 150 == 0: print(f'{i}/{n}', flush=True)
    p.stdin.close(); p.wait()


if __name__ == '__main__':
    if sys.argv[1] == 'stills': render(sys.argv[2], stills=[float(x) for x in sys.argv[3].split(',')])
    else: render(sys.argv[2])
