"""PRO 3.0 visual effects (world-space, per frame). Every effect takes intensity k, duration dur, position x, y.

shot key:   "fx": [{"name": "dust_puff", "at": "word", "x": 900, "y": 1000, "k": 1.0, "dur": 1.0}]   (any shot kind with actors, plus the Stage engine)
effects:    dust_puff  dust_trail  smoke  sparks  fire  explosion  impact  speed_lines  glow  light_beam  shadow_sweep  ripple  confetti  rain_burst
            shake / flash / fade are screen effects (handled by the shot: shake -> camera shake, flash -> white flash)
Atmosphere (rain, snow, wind, fog, sandstorm, lightning, clouds, dust, ...) stays in atmos.weather via "weather": "rain"."""
import math, random
import skia
from .kit import *

NAMES = ('dust_puff', 'dust_trail', 'smoke', 'sparks', 'fire', 'explosion', 'impact', 'speed_lines', 'glow', 'light_beam', 'shadow_sweep', 'ripple', 'confetti', 'rain_burst')
SCREEN = ('shake', 'flash', 'fade_in', 'fade_out')


def _puff(c, x, y, r, a, col='#E8E0D0'): c.drawCircle(x, y, r, fp(col, int(a))); c.drawCircle(x, y, r, ink(LW * .5, '#8A8478', int(a * .7)))


def draw(c, name, tt, x, y, k=1.0, dur=1.0, **o):
    u = tt / max(dur, .05)
    if u < 0 or u > 1: return
    r = random.Random(int(x) % 977 + len(name) * 31)
    if name == 'dust_puff':
        for i in range(7): a = math.pi * (.08 + i * .14); d = ease_out(u) * 90 * k; _puff(c, x + math.cos(a) * d * (1 if i % 2 else -1) * .9, y - 10 - math.sin(a) * d * .5, (16 + 14 * k) * (1 - u * .4), 230 * (1 - u))
    elif name == 'dust_trail':
        for i in range(8):
            d = (i + u * 4) % 8 / 8; _puff(c, x - o.get('dir', 1) * d * 260 * k, y - 8 - d * 30, (10 + 22 * d) * k, 200 * (1 - d))
    elif name == 'smoke':
        for i in range(6): d = ((u * 1.4 + i / 6) % 1); _puff(c, x + 24 * math.sin(d * 7 + i), y - d * 200 * k, (14 + 36 * d) * k, 200 * (1 - d), o.get('col', '#C9C6D0'))
    elif name == 'sparks':
        for i in range(18):
            a = r.uniform(0, math.tau); sp = r.uniform(80, 260) * k; d = ease_out(u); px = x + math.cos(a) * sp * d; py = y + math.sin(a) * sp * d + 160 * u * u
            c.drawLine(px, py, px - math.cos(a) * 16, py - math.sin(a) * 16, ink(5, '#FFD34A', int(255 * (1 - u))))
    elif name == 'fire':
        for i in range(5):
            f = 1 + .15 * math.sin(tt * 12 + i); p = skia.Path(); bx = x + (i - 2) * 26 * k; p.moveTo(bx - 20 * k, y); p.quadTo(bx - 26 * k, y - 120 * k * f, bx, y - 170 * k * f); p.quadTo(bx + 28 * k, y - 110 * k * f, bx + 20 * k, y); p.close()
            c.drawPath(p, fp('#FF9A3C' if i % 2 else '#FF6A2C', int(255 * min(1, 3 * (1 - u))))); c.drawPath(p, ink(LW * .5, '#8A2A10', int(200 * (1 - u))))
        for i in range(4): d = (u * 2 + i / 4) % 1; c.drawCircle(x + 30 * math.sin(i * 2 + tt * 3), y - 180 * k - d * 120, 5 * (1 - d), fp('#FFD34A', 220))
    elif name == 'explosion':
        s = (.4 + ease_out(u) * 1.1) * k; c.save(); c.translate(x, y); c.scale(s, s)
        p = skia.Path()
        for i in range(16): a = i * math.tau / 16; rr = 150 if i % 2 == 0 else 80; (p.moveTo if i == 0 else p.lineTo)(rr * math.cos(a), rr * math.sin(a))
        p.close(); c.drawPath(p, fp('#FFD34A', int(255 * (1 - u * .8)))); c.drawPath(p, ink(LW, INK, int(255 * (1 - u * .8)))); c.drawCircle(0, 0, 70, fp('#FF6A2C', int(255 * (1 - u)))); c.restore()
        for i in range(8): _puff(c, x + math.cos(i) * 160 * ease_out(u) * k, y - 20 - abs(math.sin(i * 1.7)) * 120 * ease_out(u) * k, 40 * k, 200 * (1 - u), '#6A6670')
    elif name == 'impact':
        s = pop(min(u * 2, 1)) * k; c.save(); c.translate(x, y); c.scale(s, s)
        p = skia.Path()
        for i in range(12): a = i * math.tau / 12; rr = 90 if i % 2 == 0 else 46; (p.moveTo if i == 0 else p.lineTo)(rr * math.cos(a), rr * math.sin(a))
        p.close(); c.drawPath(p, fp('#FFFFFF', int(255 * (1 - u)))); c.drawPath(p, ink(LW, INK, int(255 * (1 - u)))); c.restore()
        for i in range(10): a = i * math.tau / 10; c.drawLine(x + math.cos(a) * 110 * k, y + math.sin(a) * 110 * k, x + math.cos(a) * (150 + 90 * u) * k, y + math.sin(a) * (150 + 90 * u) * k, ink(6, INK, int(255 * (1 - u))))
    elif name == 'speed_lines':
        for i in range(14):
            yy = y + (i - 7) * 36 * k; d = (u * 3 + i * .37) % 1; xx = x + o.get('dir', 1) * 500 * (.5 - d); c.drawLine(xx, yy, xx - o.get('dir', 1) * (140 + 60 * (i % 3)) * k, yy, ink(5, '#FFFFFF', int(210 * (1 - abs(d - .5) * 2))))
    elif name == 'glow':
        a = int(120 * k * math.sin(math.pi * u)); [c.drawCircle(x, y, rr, fp(o.get('col', '#FFE9A0'), max(0, a // (i + 1)))) for i, rr in enumerate((260, 170, 90))]
    elif name == 'light_beam':
        a = int(110 * k * math.sin(math.pi * u)); p = skia.Path(); p.moveTo(x - 30, y - 900); p.lineTo(x + 30, y - 900); p.lineTo(x + 220 * k, y); p.lineTo(x - 220 * k, y); p.close(); c.drawPath(p, fp(o.get('col', '#FFF3B0'), a))
    elif name == 'shadow_sweep':
        a = int(140 * k * math.sin(math.pi * u)); xx = x - 500 + 1000 * u; c.drawRect(skia.Rect(xx - 140, y - 600, xx + 140, y + 100), fp((0, 0, 0), a, blur=30))
    elif name == 'ripple':
        for i in range(3): d = (u + i / 3) % 1; c.drawOval(skia.Rect(x - 160 * d * k, y - 40 * d * k, x + 160 * d * k, y + 40 * d * k), ink(5, '#EAF6FF', int(220 * (1 - d))))
    elif name == 'confetti':
        for i in range(60):
            px = x + r.uniform(-420, 420) * k; d = (u * 1.2 + r.random()) % 1; py = y - 400 + d * 800; c.save(); c.translate(px, py); c.rotate(d * 720 + i * 20); c.drawRect(skia.Rect(-7, -4, 7, 4), fp(r.choice(['#F2C14E', '#C8242C', '#4FB3E8', '#4FA86A', '#FF6FA0']))); c.restore()
    elif name == 'rain_burst':
        for i in range(40): px = x + r.uniform(-500, 500); d = (u * 3 + r.random()) % 1; py = y - 500 + d * 900; c.drawLine(px, py, px - 10, py + 40, ink(3, '#BFE3F7', 190))
