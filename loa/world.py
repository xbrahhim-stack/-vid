"""LAST ONE ALIVE: sets (night city, apartment), lighting helpers and the camera."""
import math, random
import skia
from .char import col, fill, stroke, shape, LINE

W, H = 1920, 1080


def K(t, a, d):
    return 0.0 if t <= a else 1.0 if t >= a + d else (t - a) / d


def ease(u): return u * u * (3 - 2 * u)


def lerp(a, b, u): return a + (b - a) * u


def lgrad(x0, y0, x1, y1, cols, pos=None):
    p = skia.Paint(AntiAlias=True); p.setShader(skia.GradientShader.MakeLinear([(x0, y0), (x1, y1)], [col(*c) if isinstance(c, tuple) else col(c) for c in cols], pos)); return p


def rgrad(x, y, r, cols, pos=None):
    p = skia.Paint(AntiAlias=True); p.setShader(skia.GradientShader.MakeRadial((x, y), r, [col(*c) if isinstance(c, tuple) else col(c) for c in cols], pos)); return p


def blur(p, s):
    p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, s)); return p


class Camera:
    """A virtual camera over a 1920x1080 world: centre (x, y), zoom, roll, shake."""
    def __init__(self, x=W / 2, y=H / 2, z=1.0, rot=0.0, shake=0.0):
        self.x, self.y, self.z, self.rot, self.shake = x, y, z, rot, shake

    def apply(self, c, t):
        sx = sy = 0.0
        if self.shake: sx = self.shake * (math.sin(t * 37) + .6 * math.sin(t * 61)); sy = self.shake * (math.cos(t * 43) + .5 * math.sin(t * 71))
        c.translate(W / 2, H / 2); c.rotate(self.rot); c.scale(self.z, self.z); c.translate(-self.x + sx, -self.y + sy)


# ================================================================== the city
class City:
    """A night skyline in three depth layers plus a street. power(t): 1 = lights on, 0 = blackout (with a rolling wave and flicker)."""
    def __init__(self, seed=3, cut=3.0, wave=1.6):
        r = random.Random(seed); self.cut, self.wave = cut, wave
        self.layers = []
        for depth, (n, hmin, hmax, wmin, wmax, base, tint) in enumerate([(26, 260, 560, 70, 150, 700, '#1A2238'), (16, 330, 680, 120, 230, 780, '#141B2C'), (9, 420, 820, 200, 330, 880, '#0F1422')]):
            bs = []; x = -400
            while x < W + 400:
                w = r.uniform(wmin, wmax); h = r.uniform(hmin, hmax); wins = []
                cols_ = max(2, int(w // (22 + depth * 6))); rows = max(3, int(h // (30 + depth * 8)))
                for i in range(cols_):
                    for j in range(rows - 1):
                        if r.random() < .78: wins.append((i, j, r.random(), r.random() < .07, r.choice(['#FFD58A', '#FFE7B0', '#FFC36A', '#CFE3FF'])))
                bs.append(dict(x=x, w=w, h=h, base=base, cols=cols_, rows=rows, wins=wins, d=r.random(), roof=r.choice([0, 0, 1, 2, 3]),
                               ant=r.random() < .3, tint=tint))
                x += w + r.uniform(-10, 30 + depth * 20)
            self.layers.append(bs)
        self.stars = [(r.uniform(0, W), r.uniform(0, 520), r.uniform(.6, 2.0), r.random()) for _ in range(170)]
        self.cars = [dict(x=r.uniform(-200, W + 200), lane=r.choice([0, 1]), col=r.choice(['#7A2A2A', '#2E4A6E', '#C9C9C9', '#2B2B2B', '#5A5F3A', '#8A8A90']), v=r.uniform(160, 260), seed=r.random()) for _ in range(9)]

    def power(self, t, x=W / 2, d=0.0, ph=0.0):
        """Per-light power: the blackout rolls in from the left, each light flickers before it dies."""
        tc = self.cut + (x / W) * self.wave * .6 + d * .35 + ph * .25
        if t < tc: return 1.0
        g = t - tc
        if g < .45: return 1.0 if math.sin(g * 70 + ph * 30) > 0 else .25
        return 0.0

    def sky(self, c, t, blackout):
        c.drawRect(skia.Rect(-W, -H, 2 * W, 2 * H), lgrad(0, -200, 0, 900, ['#050812', '#0C1428', '#1B2440' if blackout < .5 else '#2A2A3E']))
        glow = 1 - blackout   # city glow on the horizon dies with the power
        if glow > 0: c.drawRect(skia.Rect(-W, 300, 2 * W, 900), lgrad(0, 300, 0, 900, [('#FF9A4A', 0), ('#FF9A4A', int(70 * glow))]))
        for (x, y, s, ph) in self.stars:
            a = int((60 + 140 * blackout) * (.6 + .4 * math.sin(t * 2 + ph * 9)))
            c.drawCircle(x, y, s, fill('#DDE6FF', a))
        mx, my = 1500, 170
        c.drawCircle(mx, my, 200, rgrad(mx, my, 200, [('#BFD2FF', 70), ('#BFD2FF', 0)]))
        c.drawCircle(mx, my, 54, fill('#E9EEF8')); c.drawCircle(mx - 14, my - 8, 10, fill('#CDD4E2')); c.drawCircle(mx + 16, my + 14, 7, fill('#CDD4E2'))

    def buildings(self, c, t, layer, pw_bias=0.0, lit=None):
        for b in self.layers[layer]:
            x, w, h, base = b['x'], b['w'], b['h'], b['base']; top = base - h
            c.drawRect(skia.Rect(x, top, x + w, base + 400), fill(b['tint']))
            c.drawRect(skia.Rect(x + w * .72, top, x + w, base + 400), fill('#000000', 45))
            c.drawLine(x, top, x + w, top, stroke(2, '#2C3654'))
            if b['roof'] == 1: c.drawRect(skia.Rect(x + w * .2, top - 24, x + w * .45, top), fill(b['tint']))
            elif b['roof'] == 2: c.drawRect(skia.Rect(x + w * .55, top - 40, x + w * .7, top), fill(b['tint'])); c.drawRect(skia.Rect(x + w * .5, top - 46, x + w * .75, top - 38), fill(b['tint']))
            elif b['roof'] == 3:
                for k in range(3): c.drawLine(x + w * (.2 + k * .2), top, x + w * (.2 + k * .2), top - 18, stroke(3, b['tint']))
            if b['ant']:
                c.drawLine(x + w / 2, top, x + w / 2, top - 90, stroke(3, '#232B40'))
                on = self.power(t, x, layer, b['d'])
                if on > 0 and int(t * 1.4 + b['d'] * 3) % 2 == 0: c.drawCircle(x + w / 2, top - 92, 5, fill('#FF3B30')); c.drawCircle(x + w / 2, top - 92, 16, blur(fill('#FF3B30', 120), 6))
            pw = self.power(t, x + w / 2, layer, b['d']) if lit is None else lit
            cw = w / b['cols']; rh = h / b['rows']; ww = cw * .5; wh = rh * .52
            for (i, j, ph, hold, wc) in b['wins']:
                wx = x + i * cw + cw * .25; wy = top + 14 + j * rh
                p = pw if not hold else min(1.0, pw + (0.0 if t < self.cut + 6 + ph * 8 else .0))
                if p > 0 and ph < .86:
                    c.drawRect(skia.Rect(wx, wy, wx + ww, wy + wh), fill(wc, int(235 * p)))
                else:
                    c.drawRect(skia.Rect(wx, wy, wx + ww, wy + wh), fill('#0A0E18', 200))
                    if hold and t > self.cut + 3 + ph * 10:   # a candle / torch here and there after the blackout
                        fl = .7 + .3 * math.sin(t * 9 + ph * 40); c.drawRect(skia.Rect(wx, wy, wx + ww, wy + wh), fill('#FFB054', int(110 * fl)))
            if pw > 0:
                c.drawRect(skia.Rect(x - 6, top - 6, x + w + 6, base), blur(fill('#FFC070', int(18 * pw)), 14))

    def street(self, c, t, y0=880, stopped_at=None):
        """Street level: road, sidewalk, lamps, traffic lights and cars (they brake and stop after the blackout)."""
        c.drawRect(skia.Rect(-W, y0, 2 * W, 2 * H), fill('#15171C'))
        c.drawRect(skia.Rect(-W, y0, 2 * W, y0 + 26), fill('#2A2D34'))
        for i in range(-10, 30): c.drawRect(skia.Rect(i * 160 + 20, y0 + 110, i * 160 + 100, y0 + 118), fill('#8A8A70', 120))
        for i in range(-2, 9):
            lx = i * 300 + 60; pw = self.power(t, lx, 3, i * .13)
            c.drawLine(lx, y0, lx, y0 - 330, stroke(9, '#22252C')); c.drawLine(lx, y0 - 330, lx + 60, y0 - 340, stroke(7, '#22252C'))
            c.drawRect(skia.Rect(lx + 50, y0 - 344, lx + 96, y0 - 330), fill('#30343C'))
            if pw > 0:
                c.drawCircle(lx + 74, y0 - 328, 120, blur(fill('#FFD08A', int(60 * pw)), 30))
                p = skia.Path(); p.moveTo(lx + 56, y0 - 330); p.lineTo(lx + 92, y0 - 330); p.lineTo(lx + 180, y0 + 40); p.lineTo(lx - 30, y0 + 40); p.close()
                c.drawPath(p, lgrad(0, y0 - 330, 0, y0 + 40, [('#FFD08A', int(70 * pw)), ('#FFD08A', 0)]))
        self.cars_draw(c, t, y0)

    def traffic_light(self, c, x, y, t, s=1.0, state=None):
        c.save(); c.translate(x, y); c.scale(s, s)
        c.drawLine(0, 0, 0, 420, stroke(14, '#1E2127')); r = skia.RRect.MakeRectXY(skia.Rect(-46, -150, 46, 20), 12, 12); c.drawRRect(r, fill('#23262D')); c.drawRRect(r, stroke(5, '#0C0D10'))
        pw = self.power(t, x, 3, .5)
        ph = int((t * .4) % 3)
        for k, hc in enumerate(['#FF3B30', '#FFB020', '#30D158']):
            cy = -110 + k * 55; on = pw > 0 and (ph == k if state is None else state == k)
            c.drawCircle(0, cy, 21, fill(hc if on else '#15171B')); c.drawCircle(0, cy, 21, stroke(4, '#0B0C0F'))
            if on: c.drawCircle(0, cy, 60, blur(fill(hc, 110), 20))
            c.drawArc(skia.Rect(-26, cy - 26, 26, cy + 26), 200, 140, False, stroke(5, '#15171B'))
        c.restore()

    def car_x(self, car, t):
        stop = self.cut + .6 + car['seed'] * .8
        if t < stop: return car['x'] + car['v'] * t * (1 if car['lane'] else -1), 0.0
        dx = car['v'] * stop + car['v'] * .5 * min(1.2, t - stop) * (1 - min(1.2, t - stop) / 2.4)
        return car['x'] + dx * (1 if car['lane'] else -1), min(1.0, (t - stop) / 1.2)

    def cars_draw(self, c, t, y0):
        for car in sorted(self.cars, key=lambda q: q['lane']):
            x, st = self.car_x(car, t); x = (x + 400) % (W + 800) - 400; y = y0 + (70 if car['lane'] == 0 else 150); dr = 1 if car['lane'] else -1
            draw_car(c, x, y, dr, car['col'], st, t, car['seed'], .9 if car['lane'] == 0 else 1.0)


def draw_car(c, x, y, d, body, stopped, t, seed, s=1.0):
    c.save(); c.translate(x, y); c.scale(s * d, s)
    c.drawOval(skia.Rect(-150, -10, 150, 14), fill('#000000', 90))
    p = skia.Path(); p.moveTo(-140, -20); p.lineTo(-140, -62); p.quadTo(-130, -76, -100, -78); p.lineTo(-62, -80); p.lineTo(-30, -122); p.lineTo(60, -122)
    p.lineTo(98, -82); p.lineTo(130, -78); p.quadTo(146, -70, 146, -48); p.lineTo(146, -20); p.close(); shape(c, p, body, 5)
    g = skia.Path(); g.moveTo(-50, -82); g.lineTo(-24, -114); g.lineTo(12, -114); g.lineTo(12, -82); g.close(); g.moveTo(22, -82); g.lineTo(22, -114); g.lineTo(54, -114); g.lineTo(84, -82); g.close()
    c.drawPath(g, fill('#2B3446')); c.drawPath(g, stroke(4))
    for wx in (-90, 92):
        c.drawCircle(wx, -20, 26, fill('#141414')); c.drawCircle(wx, -20, 12, fill('#5A5A5E'))
    # headlights stay on (cars run on batteries): the only moving light in a dark street
    c.drawRect(skia.Rect(136, -62, 148, -48), fill('#FFF2C8'))
    bm = skia.Path(); bm.moveTo(146, -60); bm.lineTo(560, -110); bm.lineTo(560, 40); bm.lineTo(146, -48); bm.close()
    c.drawPath(bm, lgrad(146, 0, 560, 0, [('#FFF2C8', 90), ('#FFF2C8', 0)]))
    br = 1.0 if stopped > 0 else .35
    c.drawRect(skia.Rect(-144, -62, -136, -46), fill('#FF2A1E')); c.drawCircle(-140, -54, 40, blur(fill('#FF2A1E', int(120 * br)), 14))
    if stopped >= 1 and int(t * 2 + seed * 4) % 2 == 0:   # hazard blinkers
        c.drawCircle(-138, -40, 22, blur(fill('#FFB020', 200), 8)); c.drawCircle(140, -40, 22, blur(fill('#FFB020', 200), 8))
    c.restore()


# ================================================================== the apartment
def apartment(c, t, city, win=(520, 120, 1400, 760), curtain=True, lamp_on=1.0):
    """A dark living room with a big window onto the city. The city is drawn inside the window."""
    x0, y0, x1, y1 = win
    c.drawRect(skia.Rect(-W, -H, 2 * W, 2 * H), fill('#1B2233'))
    for i in range(-10, 40): c.drawLine(i * 90, -H, i * 90, 2 * H, stroke(2, '#1F273A'))        # wallpaper lines
    c.drawRect(skia.Rect(-W, 900, 2 * W, 2 * H), fill('#2A2420'))                               # floor
    for i in range(-20, 40): c.drawLine(i * 140, 900, i * 140 - 120, 1200, stroke(2, '#221D1A'))
    c.drawRect(skia.Rect(-W, 890, 2 * W, 904), fill('#14181F'))
    # window
    c.save(); c.clipRect(skia.Rect(x0, y0, x1, y1))
    c.save(); s = (x1 - x0) / W * 1.08; c.translate(x0 - 40, y1 - 900 * s + 40); c.scale(s, s)
    bo = 1 - city.power(t, W / 2, 1, .5)
    city.sky(c, t, bo); city.buildings(c, t, 0); city.buildings(c, t, 1); city.buildings(c, t, 2)
    c.restore(); c.drawRect(skia.Rect(x0, y0, x1, y1), fill('#0A1020', 40)); c.restore()
    c.drawRect(skia.Rect(x0 - 18, y0 - 18, x1 + 18, y1 + 18), stroke(26, '#0E1119'))
    c.drawLine((x0 + x1) / 2, y0, (x0 + x1) / 2, y1, stroke(14, '#0E1119')); c.drawLine(x0, (y0 + y1) * .55, x1, (y0 + y1) * .55, stroke(10, '#0E1119'))
    c.drawRect(skia.Rect(x0 - 40, y1 + 8, x1 + 40, y1 + 34), fill('#151923'))
    # moonlight on the floor
    p = skia.Path(); p.moveTo(x0 + 200, y1 + 30); p.lineTo(x1 - 100, y1 + 30); p.lineTo(x1 + 260, 1080); p.lineTo(x0 + 420, 1080); p.close()
    c.drawPath(p, lgrad(0, y1, 0, 1080, [('#9DB4E8', int(26 + 30 * bo)), ('#9DB4E8', 0)]))
    if curtain:
        for side in (-1, 1):
            cx = x0 - 40 if side < 0 else x1 + 40; sw = math.sin(t * .9 + side) * 10
            cp = skia.Path(); cp.moveTo(cx, y0 - 60); cp.lineTo(cx - side * 150, y0 - 60)
            cp.cubicTo(cx - side * (150 + sw), y0 + 300, cx - side * (110 - sw), y1 - 100, cx - side * (130 + sw * 1.5), y1 + 80); cp.lineTo(cx, y1 + 80); cp.close()
            c.drawPath(cp, fill('#3A2E3E')); c.drawPath(cp, stroke(5, '#120F16'))
            for k in range(3): c.drawLine(cx - side * (40 + k * 34), y0 - 50, cx - side * (36 + k * 34 + sw * .5), y1 + 70, stroke(4, '#2A2130'))
        c.drawLine(x0 - 220, y0 - 62, x1 + 220, y0 - 62, stroke(10, '#0E1119'))
    # furniture: sofa, floor lamp, shelf with a router
    sofa = skia.RRect.MakeRectXY(skia.Rect(1480, 700, 1900, 920), 30, 30); c.drawRRect(sofa, fill('#3B3F4E')); c.drawRRect(sofa, stroke(6, '#0E1016'))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(1500, 760, 1880, 840), 20, 20), fill('#454A5A'))
    c.drawLine(300, 900, 300, 470, stroke(8, '#14171E')); lp = skia.Path(); lp.moveTo(240, 470); lp.lineTo(360, 470); lp.lineTo(330, 400); lp.lineTo(270, 400); lp.close(); shape(c, lp, '#D8CBA8' if lamp_on > 0 else '#4A4638', 5)
    if lamp_on > 0: c.drawCircle(300, 470, 300, blur(fill('#FFD89A', int(80 * lamp_on)), 60))
    c.drawRect(skia.Rect(60, 560, 400, 580), fill('#2C2A30')); c.drawRect(skia.Rect(60, 560, 400, 580), stroke(4, '#0E1016'))
    r = skia.RRect.MakeRectXY(skia.Rect(120, 520, 230, 560), 8, 8); c.drawRRect(r, fill('#1A1C22')); c.drawRRect(r, stroke(4, '#0E1016'))
    c.drawLine(140, 520, 130, 480, stroke(4, '#0E1016')); c.drawLine(210, 520, 220, 480, stroke(4, '#0E1016'))
    pw = city.power(t, 400, 3, .2)
    for k in range(4):
        on = pw > 0 and (k < 2 or int(t * 7 + k) % 2 == 0)
        c.drawCircle(140 + k * 22, 545, 5, fill('#3BD16F' if on else '#20242A'))
        if on: c.drawCircle(140 + k * 22, 545, 12, blur(fill('#3BD16F', 140), 5))
    if pw > 0: c.drawRect(skia.Rect(-W, -H, 2 * W, 2 * H), fill('#FFD89A', int(26 * pw)))


def night_grade(c, k=1.0):
    """Cool, dark moonlit grade over everything drawn so far."""
    p = fill('#1A2A55', int(120 * k)); p.setBlendMode(skia.BlendMode.kMultiply); c.drawRect(skia.Rect(-W, -H, 3 * W, 3 * H), p)


def vignette(c, k=1.0):
    c.drawRect(skia.Rect(0, 0, W, H), rgrad(W / 2, H / 2, W * .75, [('#000000', 0), ('#000000', 0), ('#000000', int(200 * k))], [0, .55, 1]))


def grain(c, t, k=1.0):
    r = random.Random(int(t * 30))
    for _ in range(260):
        x, y = r.uniform(0, W), r.uniform(0, H); c.drawRect(skia.Rect(x, y, x + 2, y + 2), fill('#FFFFFF' if r.random() < .5 else '#000000', int(22 * k)))


def dust(c, t, n=40, area=(0, 0, W, H), seed=5, colr='#C9D6FF'):
    r = random.Random(seed)
    for i in range(n):
        x = (r.uniform(area[0], area[2]) + t * r.uniform(-8, 8)) ; y = (r.uniform(area[1], area[3]) + math.sin(t * .5 + i) * 20)
        c.drawCircle(x, y, r.uniform(1, 2.6), fill(colr, int(90 * (.5 + .5 * math.sin(t + i)))))
