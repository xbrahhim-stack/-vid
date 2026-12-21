"""Dark-fantasy backgrounds for ZANKYO 残響 (cached like places.py) + per-frame snow, embers and ash.
Places: snow_peaks (moonlit mountains), gothic_town (spires, lit windows, wet cobbles), burning_village (houses on fire),
cliff_dusk (a cliff over a ruined city at sunset)."""
import math, random, skia
import anime_draw as A
from places import BW, BH, W, H, P, lin, glow, _finish

def _stars(c, rnd, n, y1, a=(80, 230)):
    for _ in range(n): c.drawCircle(rnd.uniform(0, BW), rnd.uniform(0, y1) ** 1.0, rnd.uniform(.8, 2.4), P('#E8EEFF', rnd.randint(*a)))

def _moon(c, x, y, r, col='#EEF2FF'):
    glow(c, x, y, r * 4.2, '#9AB4E8', 60); glow(c, x, y, r * 2, '#C8D8FF', 110)
    c.drawCircle(x, y, r, P(col))
    rnd = random.Random(7)
    for _ in range(9):          # craters
        a = rnd.uniform(0, 6.28); d = rnd.uniform(0, r * .7); c.drawCircle(x + math.cos(a) * d, y + math.sin(a) * d, rnd.uniform(r * .06, r * .18), P('#B8C2D8', 110))

def _ridge(rnd, y0, amp, step, jag=.5):
    pts = [(-40, BH)]; x = -40; y = y0
    while x < BW + 80:
        y = y0 - abs(math.sin(x / (step * 3.1) + rnd.random())) * amp - rnd.uniform(0, amp * jag)
        pts.append((x, y)); x += rnd.uniform(step * .5, step)
    pts.append((BW + 80, BH)); return pts

def _poly(pts):
    return A.path([('M', *pts[0])] + [('L', *p) for p in pts[1:]] + [('Z',)])

def _pine(c, x, y, h, col):
    for k in range(4):
        w = h * (.42 - k * .08); yy = y - h * k * .22
        c.drawPath(A.path([('M', x - w, yy), ('L', x, yy - h * .42), ('L', x + w, yy), ('Z',)]), P(col))
    c.drawRect(skia.Rect(x - h * .03, y, x + h * .03, y + h * .1), P(col))

# ------------------------------------------------------------------ snowy mountains under the moon
def snow_peaks(seed=11):
    rnd = random.Random(seed); s = skia.Surface(BW, BH); c = s.getCanvas()
    c.drawPaint(skia.Paint(Shader=lin(0, 0, 0, 700, ['#060A18', '#14203C', '#2C3C60'], [0, .6, 1])))
    _stars(c, rnd, 260, 520); _moon(c, 1480, 190, 74)
    for y0, amp, col, snow in ((560, 330, '#3A4A6C', '#C8D4EC'), (650, 240, '#26324E', '#9AAAC8'), (760, 160, '#18203A', '#7A8AAA')):
        pts = _ridge(rnd, y0, amp, 150); body = _poly(pts)
        c.drawPath(body, skia.Paint(Shader=lin(0, y0 - amp, 0, y0 + 80, [col, '#0C1222']), AntiAlias=True))
        c.save(); c.clipPath(body, doAntiAlias=True)               # snow above a ragged snow line, gullies running down
        line = y0 - amp * .42; sn = [('M', -40, -40), ('L', BW + 80, -40)]
        x = BW + 80
        while x > -60:
            sn.append(('L', x, line + rnd.uniform(-amp * .12, amp * .18))); x -= rnd.uniform(30, 70)
        sn.append(('Z',)); snow_p = A.path(sn)
        c.drawPath(snow_p, skia.Paint(Shader=lin(0, y0 - amp, 0, line + amp * .2, [snow, A.C(snow, 0) if False else snow, '#5A6A8A']), AntiAlias=True))
        for (x0, y0_), (x1, y1_) in zip(pts[1:-2], pts[2:-1]):        # the face toward the moon is lit, the other in shadow
            if y1_ < y0_: c.drawPath(A.path([('M', x0, y0_), ('L', x1, y1_), ('L', x1 + 20, line + 60), ('L', x0 + 20, line + 60), ('Z',)]), P('#0A1428', 70))
            for k in range(2):
                gx = x0 + (x1 - x0) * (k + 1) / 3; gy = y0_ + (y1_ - y0_) * (k + 1) / 3
                c.drawLine(gx, gy + 10, gx + rnd.uniform(-12, 12), line + rnd.uniform(20, 80), skia.Paint(Color=A.C('#E8F0FF', 45), StrokeWidth=rnd.uniform(2, 4), AntiAlias=True))
        c.drawRect(skia.Rect(0, y0 - amp, BW, y0 + 40), skia.Paint(Shader=lin(0, y0 - amp, 0, y0 + 40, [('#000000', 0), ('#0A1020', 120)])))
        c.restore()
    c.drawRect(skia.Rect(0, 520, BW, 800), skia.Paint(Shader=lin(0, 520, 0, 800, [('#9AB0D8', 0), ('#9AB0D8', 45), ('#9AB0D8', 0)])))      # valley mist
    for i in range(34): _pine(c, i * 66 + rnd.uniform(-20, 20), 800 + rnd.uniform(-12, 12), rnd.uniform(90, 160), '#0A1020')
    c.drawRect(skia.Rect(0, 790, BW, BH), skia.Paint(Shader=lin(0, 790, 0, BH, ['#7A8AAC', '#2E3A58'])))                                 # snowfield
    for _ in range(40):
        x = rnd.uniform(0, BW); y = rnd.uniform(830, BH); c.drawOval(skia.Rect(x - 80, y - 7, x + 80, y + 7), P('#C8D6F4', 45))
    return _finish(s, 5)

# ------------------------------------------------------------------ a gothic town at night
def _spire(c, x, base, w, h, col):
    c.drawRect(skia.Rect(x - w / 2, base - h * .62, x + w / 2, base), P(col))
    c.drawPath(A.path([('M', x - w / 2 - 6, base - h * .62), ('L', x, base - h), ('L', x + w / 2 + 6, base - h * .62), ('Z',)]), P(col))

def gothic_town(seed=12):
    rnd = random.Random(seed); s = skia.Surface(BW, BH); c = s.getCanvas()
    c.drawPaint(skia.Paint(Shader=lin(0, 0, 0, 760, ['#05081A', '#101A38', '#26345A'], [0, .55, 1])))
    _stars(c, rnd, 150, 380); _moon(c, 1040, 200, 96)
    # far cathedral and spires (silhouettes against the moon)
    far = '#141C34'
    _spire(c, 1040, 640, 120, 520, far); _spire(c, 920, 640, 60, 380, far); _spire(c, 1160, 640, 60, 400, far)
    c.drawRect(skia.Rect(860, 380, 1220, 640), P(far)); c.drawCircle(1040, 430, 34, P('#C89A5A', 160))      # rose window
    for i in range(16):
        x = i * 140 + rnd.uniform(-30, 30)
        if 820 < x < 1260: continue
        _spire(c, x, 660, rnd.uniform(50, 90), rnd.uniform(220, 380), '#121830')
    # near houses: half-timbered, steep roofs, lit windows, left and right of the street
    def house(x0, w, h, base, col):
        c.drawRect(skia.Rect(x0, base - h, x0 + w, base), P(col))
        c.drawPath(A.path([('M', x0 - 16, base - h), ('L', x0 + w / 2, base - h - w * .7), ('L', x0 + w + 16, base - h), ('Z',)]), P('#0C101E'))
        for k in range(int(h // 110)):
            for j in range(int(w // 90)):
                wx = x0 + 26 + j * 90; wy = base - h + 30 + k * 110
                lit = rnd.random() < .45
                c.drawRect(skia.Rect(wx, wy, wx + 40, wy + 58), P('#FFB45A' if lit else '#1A2036', 230 if lit else 255))
                if lit: glow(c, wx + 20, wy + 30, 50, '#FFA040', 60)
                c.drawLine(wx + 20, wy, wx + 20, wy + 58, skia.Paint(Color=A.C('#0C101E'), StrokeWidth=4)); c.drawLine(wx, wy + 29, wx + 40, wy + 29, skia.Paint(Color=A.C('#0C101E'), StrokeWidth=4))
        for xx in range(int(x0), int(x0 + w), 70): c.drawLine(xx, base - h, xx, base, skia.Paint(Color=A.C('#000000', 70), StrokeWidth=6))
    for x0, w, h in ((-60, 300, 420), (230, 260, 360), (470, 240, 300)): house(x0, w, h, 770, '#2A2A3A')
    for x0, w, h in ((1440, 240, 300), (1660, 260, 380), (1900, 300, 440)): house(x0, w, h, 770, '#2A2A3A')
    for lx in (640, 1380):          # iron lanterns
        c.drawLine(lx, 770, lx, 470, skia.Paint(Color=A.C('#0A0C14'), StrokeWidth=10)); glow(c, lx, 470, 120, '#FFB060', 80); c.drawRect(skia.Rect(lx - 18, 450, lx + 18, 494), P('#FFD8A0'))
    # wet cobblestone street with moon and lantern reflections
    c.drawRect(skia.Rect(0, 770, BW, BH), skia.Paint(Shader=lin(0, 770, 0, BH, ['#1E2438', '#0A0C16'])))
    for row in range(14):
        y = 780 + row ** 1.45 * 9; hh = 6 + row * 1.6
        for i in range(-2, 60):
            x = i * (40 + row * 6) + (row % 2) * 20
            c.drawRoundRect(skia.Rect(x, y, x + 34 + row * 5, y + hh), 4, 4, P('#2E3450', 120))
    for lx in (640, 1040, 1380):
        c.drawRect(skia.Rect(lx - 40, 780, lx + 40, BH), skia.Paint(Shader=lin(0, 780, 0, BH, [('#FFC070' if lx != 1040 else '#C8D8FF', 70), ('#000000', 0)])))
    c.drawRect(skia.Rect(0, 560, BW, 800), skia.Paint(Shader=lin(0, 560, 0, 800, [('#7A8AB8', 0), ('#7A8AB8', 40), ('#7A8AB8', 0)])))      # night mist
    return _finish(s, 6)

# ------------------------------------------------------------------ a village burning at night
def burning_village(seed=13):
    rnd = random.Random(seed); s = skia.Surface(BW, BH); c = s.getCanvas()
    c.drawPaint(skia.Paint(Shader=lin(0, 0, 0, 760, ['#0A0608', '#3A1410', '#A8401C'], [0, .55, 1])))
    for _ in range(40): glow(c, rnd.uniform(0, BW), rnd.uniform(80, 500), rnd.uniform(60, 160), '#1A0C0C', 120)       # smoke clouds
    c.drawPath(_poly(_ridge(rnd, 600, 120, 220, .3)), P('#1A0E10'))                                                     # hills
    for i in range(9):            # timber houses, roofs caving in
        x0 = -80 + i * 250 + rnd.uniform(-30, 30); w = rnd.uniform(170, 230); h = rnd.uniform(150, 230); base = 770
        c.drawRect(skia.Rect(x0, base - h, x0 + w, base), P('#1E1214'))
        broken = rnd.random() < .5
        roof = [('M', x0 - 20, base - h), ('L', x0 + w * .5, base - h - w * .55), ('L', x0 + w + 20, base - h), ('Z',)] if not broken else \
               [('M', x0 - 20, base - h), ('L', x0 + w * .3, base - h - w * .45), ('L', x0 + w * .45, base - h - w * .2), ('L', x0 + w * .6, base - h - w * .4), ('L', x0 + w + 20, base - h), ('Z',)]
        c.drawPath(A.path(roof), P('#140A0C'))
        for j in range(2):
            wx = x0 + 30 + j * (w - 90); wy = base - h + 50
            c.drawRect(skia.Rect(wx, wy, wx + 40, wy + 50), P('#FF8A2A')); glow(c, wx + 20, wy + 25, 70, '#FF6A1A', 110)
        glow(c, x0 + w / 2, base - h - 40, 200, '#FF5A10', 90)
    c.drawRect(skia.Rect(0, 770, BW, BH), skia.Paint(Shader=lin(0, 770, 0, BH, ['#3A1A12', '#0E0808'])))
    for _ in range(30):
        x = rnd.uniform(0, BW); y = rnd.uniform(800, BH); c.drawOval(skia.Rect(x - 70, y - 5, x + 70, y + 5), P('#FF7A2A', 40))
    return _finish(s, 5)

# ------------------------------------------------------------------ a cliff over a ruined city at sunset
def cliff_dusk(seed=14):
    rnd = random.Random(seed); s = skia.Surface(BW, BH); c = s.getCanvas()
    c.drawPaint(skia.Paint(Shader=lin(0, 0, 0, 720, ['#1C1A3A', '#5A3A5A', '#C8684A', '#F0A868'], [0, .4, .78, 1])))
    glow(c, 560, 640, 220, '#FFD8A0', 140); c.drawCircle(560, 650, 70, P('#FFE6B8'))
    for _ in range(12):           # long clouds lit from below
        x = rnd.uniform(-100, BW); y = rnd.uniform(120, 480); w = rnd.uniform(200, 520)
        c.drawOval(skia.Rect(x, y, x + w, y + rnd.uniform(18, 36)), P(rnd.choice(['#3A2A4A', '#6A3A4A', '#E89A6A']), 150))
    city = '#2A2034'                                                                                                      # the ruined city across the valley
    for i in range(30):
        x = 760 + i * 44 + rnd.uniform(-10, 10); h = rnd.uniform(60, 200)
        if rnd.random() < .3: _spire(c, x, 700, 30, h + 80, city)
        else:
            c.drawRect(skia.Rect(x, 700 - h, x + 40, 700), P(city))
            if rnd.random() < .5: c.drawPath(A.path([('M', x, 700 - h), ('L', x + 12, 700 - h - 30), ('L', x + 22, 700 - h + 6), ('L', x + 40, 700 - h - 18), ('L', x + 40, 700 - h), ('Z',)]), P(city))
    c.drawRect(skia.Rect(0, 640, BW, 720), skia.Paint(Shader=lin(0, 640, 0, 720, [('#F0A868', 0), ('#F0A868', 70)])))       # haze
    c.drawRect(skia.Rect(0, 700, BW, BH), skia.Paint(Shader=lin(0, 700, 0, BH, ['#2A1E30', '#140E18'])))                                  # the valley below
    c.drawRect(skia.Rect(0, 700, BW, 860), skia.Paint(Shader=lin(0, 700, 0, 860, [('#C87A5A', 90), ('#C87A5A', 0)])))                     # mist in the valley
    cliff = A.path([('M', -40, BH), ('L', -40, 790), ('C', 300, 760, 700, 770, 1000, 800), ('C', 1100, 820, 1180, 860, 1240, BH), ('Z',)])
    c.drawPath(cliff, skia.Paint(Shader=lin(0, 760, 0, BH, ['#3A2A2E', '#120C10']), AntiAlias=True))
    for _ in range(140):          # grass blades on the cliff top
        x = rnd.uniform(-20, 1100); y = 790 + (x / 1000) * 10 + rnd.uniform(-6, 6)
        c.drawLine(x, y, x + rnd.uniform(-6, 6), y - rnd.uniform(14, 34), skia.Paint(Color=A.C('#4A3A3A'), StrokeWidth=3, AntiAlias=True))
    return _finish(s, 4)

# ------------------------------------------------------------------ per-frame particles
class Snow:
    """Falling snow in two depth layers (back: small, slow; front: big, blurred). wind pushes it sideways."""
    def __init__(self, n=260, seed=3):
        r = random.Random(seed); self.f = [(r.uniform(0, W), r.uniform(0, H), r.uniform(.4, 1.0), r.uniform(0, 6.28)) for _ in range(n)]
    def _draw(self, c, t, near, wind):
        for i, (x0, y0, z, ph) in enumerate(self.f):
            if (z > .78) != near: continue
            sp = 50 + 90 * z; y = (y0 + t * sp) % (H + 40) - 20; x = (x0 + t * wind * sp * .6 + math.sin(t * 1.3 + ph) * 22 * z) % (W + 40) - 20
            r = 1.6 + 3.2 * z * (1.8 if near else 1)
            pt = skia.Paint(Color=A.C('#F2F6FF', int(130 + 110 * z)), AntiAlias=True)
            if near: pt.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 2.5))
            c.drawCircle(x, y, r, pt)
    def back(self, c, t, wind=.4): self._draw(c, t, False, wind)
    def front(self, c, t, wind=.4): self._draw(c, t, True, wind)

class Embers:
    """Sparks rising from a fire: glowing, flickering, drifting with the heat."""
    def __init__(self, n=140, seed=5):
        r = random.Random(seed); self.e = [(r.uniform(0, W), r.uniform(0, 1), r.uniform(.5, 1.3), r.uniform(0, 6.28)) for _ in range(n)]
    def draw(self, c, t, k=1.0, ash=False):
        for x0, u0, sp, ph in self.e:
            u = (u0 + t * .16 * sp) % 1.0; y = H + 20 - u * (H + 80); x = x0 + math.sin(t * 1.7 * sp + ph) * 40 + u * 60
            a = int((1 - u) * 230 * k * (.6 + .4 * math.sin(t * 9 + ph)))
            if a <= 4: continue
            if ash: c.drawCircle(x, y, 2.4, P('#8A8484', a // 2))
            else:
                c.drawCircle(x, y, 2.2 + sp, skia.Paint(Color=A.C('#FFB040', a), AntiAlias=True, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 2)))
                c.drawCircle(x, y, 1.1, P('#FFF0C0', a))

SNOW = Snow(); EMBERS = Embers()
