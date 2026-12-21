"""Anime backgrounds (cached, blurred for depth) + per-frame effects (rain, fire, dust, smoke, ECG, news screen)."""
import math, random, skia
import anime_draw as A
from engine import artext, kit

W, H = 1920, 1080
BW, BH = W + 160, H + 80          # extra margin for slow camera drift
import paths as PA
JPF = PA.JP_GOTHIC
JP = artext.Face(JPF, JPF)

def P(col, a=255, **k): return skia.Paint(Color=A.C(col, a), AntiAlias=True, **k)
def lin(x0, y0, x1, y1, cols, pos=None): return skia.GradientShader.MakeLinear([(x0, y0), (x1, y1)], [A.C(*c) if isinstance(c, tuple) else A.C(c) for c in cols], pos)
def glow(c, x, y, r, col, a=90): c.drawCircle(x, y, r, skia.Paint(Color=A.C(col, a), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, r * .5)))

def _finish(s, blur):
    img = s.makeImageSnapshot()
    if not blur: return img
    s2 = skia.Surface(BW, BH); s2.getCanvas().drawImage(img, 0, 0, skia.SamplingOptions(), skia.Paint(ImageFilter=skia.ImageFilters.Blur(blur, blur))); return s2.makeImageSnapshot()

# ------------------------------------------------------------------ the harbour at night
def port_night(seed=3, tint=None):
    rnd = random.Random(seed); s = skia.Surface(BW, BH); c = s.getCanvas()
    c.drawPaint(skia.Paint(Shader=lin(0, 0, 0, H, ['#070A14', '#141B2E', '#1C2438'], [0, .55, 1])))
    for _ in range(70):
        c.drawCircle(rnd.uniform(0, BW), rnd.uniform(380, 520), rnd.uniform(2, 5), P(rnd.choice(['#FFC873', '#FFE3A8', '#9FD4FF']), rnd.randint(120, 220)))
    pk = skia.Paint(Color=A.C('#0B0F1A'), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=14)
    for cx, h, arm in ((260, 640, 380), (1450, 700, -420)):
        top = 620 - h + 300; c.drawLine(cx, 620, cx, top, pk); c.drawLine(cx - 30, 620, cx - 30, top, pk); c.drawLine(cx - 60, top, cx + arm, top, pk)
        c.drawCircle(cx + arm, top + 6, 7, P('#FF4A3A'))
    cols = ['#24414A', '#5A2E28', '#2E3A5A', '#3E4A2E', '#4E3A2A']
    for row in range(3):
        for i in range(13):
            x = -40 + i * 175 + (row % 2) * 60; y = 640 - row * 95
            if rnd.random() < .25 and row: continue
            c.drawRect(skia.Rect(x, y, x + 168, y + 92), P(rnd.choice(cols))); c.drawRect(skia.Rect(x, y, x + 168, y + 92), skia.Paint(Color=skia.Color(6, 10, 22, 150)))
    for lx in (520, 980, 1760):
        c.drawLine(lx, 735, lx, 330, skia.Paint(Color=A.C('#0A0D16'), StrokeWidth=12)); glow(c, lx, 330, 120, '#FFB65A', 70); c.drawCircle(lx, 330, 16, P('#FFE2B0'))
    c.drawRect(skia.Rect(0, 735, BW, BH), skia.Paint(Shader=lin(0, 735, 0, H, ['#141A28', '#0A0D16'])))
    for lx in (520, 980, 1760):
        for _ in range(7):
            xx = lx + rnd.uniform(-30, 30); ww = rnd.uniform(3, 9)
            c.drawRect(skia.Rect(xx - ww, 740, xx + ww, rnd.uniform(900, H + 40)), skia.Paint(Shader=lin(0, 740, 0, H, [('#FFB65A', 90), ('#FFB65A', 0)])))
    c.drawRect(skia.Rect(0, 420, BW, 760), skia.Paint(Shader=lin(0, 420, 0, 760, [('#8AA0C8', 0), ('#8AA0C8', 50), ('#8AA0C8', 0)])))
    if tint: c.drawPaint(skia.Paint(Color=A.C(*tint)))
    return _finish(s, 11)

# ------------------------------------------------------------------ inside the warehouse (one hanging lamp)
def warehouse(seed=5):
    rnd = random.Random(seed); s = skia.Surface(BW, BH); c = s.getCanvas()
    c.drawPaint(skia.Paint(Shader=lin(0, 0, 0, H, ['#0C0E14', '#151820', '#0E1016'])))
    for x in range(0, BW, 26): c.drawLine(x, 0, x, 760, skia.Paint(Color=A.C('#1E222C'), StrokeWidth=6))
    for row in range(3):                      # shelving racks with boxes
        y = 300 + row * 150
        c.drawRect(skia.Rect(0, y, BW, y + 10), P('#2A2E38'))
        for i in range(24):
            x = i * 90 + rnd.uniform(-10, 10); bw = rnd.uniform(60, 85); bh = rnd.uniform(70, 130)
            if rnd.random() < .2: continue
            c.drawRect(skia.Rect(x, y - bh, x + bw, y), P(rnd.choice(['#3A3024', '#2E2A22', '#352B20'])))
            c.drawLine(x + bw / 2, y - bh, x + bw / 2, y, skia.Paint(Color=A.C('#000000', 60), StrokeWidth=4))
    for x in range(80, BW, 380): c.drawRect(skia.Rect(x, 120, x + 14, 760), P('#22262E'))
    c.drawRect(skia.Rect(0, 760, BW, BH), skia.Paint(Shader=lin(0, 760, 0, H, ['#1A1C22', '#08090C'])))
    c.drawOval(skia.Rect(BW / 2 - 520, 800, BW / 2 + 520, 980), skia.Paint(Color=A.C('#FFD9A0', 40), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 50)))
    return _finish(s, 8)

def lamp_cone(c, t, x=1000, top=60):
    """Per frame: the hanging lamp, its cone of light, floating dust."""
    c.drawLine(x, -20, x, top, skia.Paint(Color=A.C('#08090C'), StrokeWidth=4))
    shade = A.path([('M', x - 50, top + 40), ('L', x - 20, top), ('L', x + 20, top), ('L', x + 50, top + 40), ('Z',)]); A.fill(c, shade, '#20242C')
    cone = A.path([('M', x - 46, top + 40), ('L', x - 520, H), ('L', x + 520, H), ('L', x + 46, top + 40), ('Z',)])
    c.drawPath(cone, skia.Paint(Shader=lin(0, top, 0, H, [('#FFE2B0', 70), ('#FFE2B0', 10)]), AntiAlias=True, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 30)))
    glow(c, x, top + 42, 60, '#FFE9C0', 160)
    rnd = random.Random(9)
    for _ in range(60):
        px = x + rnd.uniform(-380, 380); py = (rnd.uniform(100, H) + t * rnd.uniform(-8, 8)) % H
        if abs(px - x) < (py - top) * .55: c.drawCircle(px + math.sin(t + py) * 6, py, rnd.uniform(1, 2.6), P('#FFF2D8', rnd.randint(60, 160)))

# ------------------------------------------------------------------ fire (per frame over the warehouse)
def fire(c, t, k=1.0):
    c.drawPaint(skia.Paint(Color=A.C('#FF5A1A', int(60 * k)), BlendMode=skia.BlendMode.kOverlay))
    rnd = random.Random(4)
    for layer, (base, hgt, col, a) in enumerate([(H + 20, 520, '#B3200A', 210), (H + 40, 420, '#F2581A', 200), (H + 60, 300, '#FFB43A', 190), (H + 70, 180, '#FFF0B0', 170)]):
        r2 = random.Random(layer * 13 + 1)
        p = skia.Path(); p.moveTo(-60, H + 100); x = -60
        while x < W + 60:
            tw = r2.uniform(70, 150); ph = r2.uniform(0, 6.28); fq = r2.uniform(5, 9)
            hh = hgt * r2.uniform(.45, 1.0) * (1 + .25 * math.sin(t * fq + ph)) * k
            lean = 25 * math.sin(t * 3 + ph)
            p.quadTo(x + tw * .15, base - hh * .5, x + tw * .5 + lean, base - hh)
            p.quadTo(x + tw * .85, base - hh * .5, x + tw, base - hh * .15)
            x += tw
        p.lineTo(W + 60, H + 100); p.close()
        c.drawPath(p, skia.Paint(Color=A.C(col, a), AntiAlias=True, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 12 - layer * 2)))
    for i in range(70):   # embers
        sp = rnd.uniform(80, 260); x0 = rnd.uniform(0, W); ph = rnd.uniform(0, 10)
        y = H - ((t + ph) * sp) % (H + 100); x = x0 + math.sin(t * 2 + i) * 30
        c.drawCircle(x, y, rnd.uniform(1.5, 4), P(rnd.choice(['#FFD27A', '#FF8A3A', '#FFF2C0']), 220))
    c.drawRect(skia.Rect(0, 0, W, 360), skia.Paint(Shader=lin(0, 0, 0, 360, [('#050302', 230), ('#050302', 0)])))

# ------------------------------------------------------------------ hospital room (day)
def hospital():
    s = skia.Surface(BW, BH); c = s.getCanvas()
    c.drawPaint(skia.Paint(Shader=lin(0, 0, 0, H, ['#DCE6E6', '#C8D6D8'])))
    c.drawRect(skia.Rect(0, 640, BW, 660), P('#B8C8C8'))
    c.drawRect(skia.Rect(120, 120, 720, 600), P('#9EC4E0'))                               # window
    c.drawRect(skia.Rect(120, 120, 720, 600), skia.Paint(Shader=lin(0, 120, 0, 600, ['#EAF6FF', '#BFDDF2'])))
    for i in range(6): c.drawCircle(200 + i * 110, 470 + (i % 2) * 30, 70, P('#F4FAFF', 200))   # clouds
    c.drawRect(skia.Rect(410, 120, 430, 600), P('#E8EEEE')); c.drawRect(skia.Rect(120, 350, 720, 366), P('#E8EEEE'))
    c.drawRect(skia.Rect(110, 110, 730, 610), skia.Paint(Color=A.C('#A8B8BA'), Style=skia.Paint.kStroke_Style, StrokeWidth=12))
    cur = A.path([('M', 700, 90), ('C', 760, 300, 690, 480, 760, 660), ('L', 900, 660), ('C', 850, 460, 900, 280, 860, 90), ('Z',)])
    A.fill(c, cur, '#E9E2D2'); [c.drawLine(740 + k * 30, 100, 760 + k * 28, 650, skia.Paint(Color=A.C('#CFC6B2'), StrokeWidth=3)) for k in range(5)]
    c.drawLine(1650, 160, 1650, 760, skia.Paint(Color=A.C('#9AA6AA'), StrokeWidth=8))       # IV pole + bag
    bag = skia.RRect.MakeRectXY(skia.Rect(1610, 170, 1690, 290), 18, 18); c.drawRRect(bag, P('#E8F4F8', 200)); c.drawRRect(bag, skia.Paint(Color=A.C('#9AB0B8'), Style=skia.Paint.kStroke_Style, StrokeWidth=3, AntiAlias=True))
    c.drawRect(skia.Rect(1290, 230, 1560, 420), P('#20262A')); c.drawRect(skia.Rect(1305, 245, 1545, 405), P('#0A1410'))   # monitor
    c.drawRect(skia.Rect(0, 660, BW, BH), skia.Paint(Shader=lin(0, 660, 0, H, ['#B9C8C6', '#A2B4B2'])))
    for k in range(4):   # sun rays
        r = A.path([('M', 140 + k * 140, 120), ('L', 220 + k * 140, 120), ('L', 760 + k * 200, BH), ('L', 600 + k * 200, BH), ('Z',)])
        c.drawPath(r, skia.Paint(Color=A.C('#FFFFFF', 40), AntiAlias=True, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 20)))
    return _finish(s, 9)

def ecg(c, t, dx=0, dy=0):
    x0, x1, y = 1305 + dx, 1545 + dx, 330 + dy
    p = skia.Path(); first = True
    for i in range(121):
        x = x0 + i * 2; ph = ((x - x0) / 240 - t * .9) % 1.0
        v = -60 * math.exp(-((ph - .5) / .015) ** 2) + 22 * math.exp(-((ph - .53) / .012) ** 2) - 10 * math.exp(-((ph - .7) / .04) ** 2)
        (p.moveTo if first else p.lineTo)(x, y + v); first = False
    c.drawPath(p, skia.Paint(Color=A.C('#5CFF9A'), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=3))

# ------------------------------------------------------------------ hospital corridor (cold)
def corridor():
    s = skia.Surface(BW, BH); c = s.getCanvas(); vx, vy = BW * .42, 470
    c.drawPaint(P('#CBD8D2'))
    c.drawPath(A.path([('M', 0, 0), ('L', BW, 0), ('L', vx + 160, vy - 120), ('L', vx - 160, vy - 120), ('Z',)]), P('#E4ECE8'))
    c.drawPath(A.path([('M', 0, BH), ('L', BW, BH), ('L', vx + 160, vy + 120), ('L', vx - 160, vy + 120), ('Z',)]), P('#9CAEA8'))
    c.drawRect(skia.Rect(vx - 160, vy - 120, vx + 160, vy + 120), P('#B8C8C2'))
    for k in range(6):                                                  # ceiling lights
        f = .14 + k * .15; y = vy - 120 - (vy - 120) * (1 - f) ** 1.6; w = 300 * (1 - f) ** 1.3 + 30
        c.drawRect(skia.Rect(vx - w, y - 8 * (1 - f) - 3, vx + w, y), P('#FFFFFF', 230)); glow(c, vx, y, w * .7, '#FFFFFF', 50)
    for side in (-1, 1):                                                # doors
        for k in range(4):
            f = .2 + k * .2; xx = vx + side * (160 + (BW * .6) * (1 - f) ** 1.5); hh = 600 * (1 - f) ** 1.2 + 160
            c.drawRect(skia.Rect(min(xx, xx + side * 70 * (1 - f)), vy + 120 * (1 - f) - hh * .6, max(xx, xx + side * 70 * (1 - f)), vy + 120 * (1 - f) + hh * .3), P('#7E968E'))
    return _finish(s, 8)

# ------------------------------------------------------------------ city street at night + the news screen
NEWS_JP = "倉庫火災の犠牲者　黒瀬湊さん（27）"
def street_night(seed=8):
    rnd = random.Random(seed); s = skia.Surface(BW, BH); c = s.getCanvas()
    c.drawPaint(skia.Paint(Shader=lin(0, 0, 0, H, ['#0A0C1C', '#1A1630'])))
    for i in range(14):
        x = i * 160 + rnd.uniform(-30, 30); h_ = rnd.uniform(380, 760); w = rnd.uniform(130, 190)
        c.drawRect(skia.Rect(x, H - h_, x + w, H), P(rnd.choice(['#15162A', '#1B1A30', '#121424'])))
        for yy in range(int(H - h_ + 30), H - 120, 42):
            for xx in range(int(x + 14), int(x + w - 20), 34):
                if rnd.random() < .45: c.drawRect(skia.Rect(xx, yy, xx + 18, yy + 22), P(rnd.choice(['#FFD98A', '#FFE9B8', '#9FD0FF']), rnd.randint(90, 200)))
    for txt, x, y, col in (("居酒屋", 300, 520, '#FF4A7A'), ("カラオケ", 1500, 430, '#4AE0FF'), ("薬", 1180, 600, '#7AFF8A')):
        size = 70; w_ = artext.width(txt, JP, size)
        c.drawRect(skia.Rect(x - 20, y - size - 10, x + w_ + 20, y + 20), P('#0A0A12', 220))
        glow(c, x + w_ / 2, y - size / 2, w_ * .7, col, 90)
        artext.draw(c, txt, x, y, JP, size, P(col))
    c.drawRect(skia.Rect(0, H - 120, BW, BH), skia.Paint(Shader=lin(0, H - 120, 0, H, ['#16142A', '#0A0A14'])))
    return _finish(s, 9)

def news_screen(c, t, x, y, w, h, full=False):
    """A big outdoor screen showing the news about Minato's death."""
    c.drawRect(skia.Rect(x - 14, y - 14, x + w + 14, y + h + 14), P('#08080C'))
    c.drawRect(skia.Rect(x, y, x + w, y + h), skia.Paint(Shader=lin(x, y, x, y + h, ['#1A2A4A', '#0E1830'])))
    pw = h * .55; px, py = x + w * .08, y + h * .14              # the photo (an old, grey picture of Minato)
    c.drawRect(skia.Rect(px, py, px + pw * .8, py + pw), P('#8A8E96'))
    c.save(); c.clipRect(skia.Rect(px, py, px + pw * .8, py + pw)); g = dict(A.CHARS["minato"], hair="#2A2C30", skin="#B8B8B8", skin_sh="#9A9A9A", coat="#555555", coat_sh="#444444", shirt="#666666", eyes="#333333")
    A.draw_bust(c, g, 0, px + pw * .4, py + pw * .42, pw / 520, emotion="cold"); c.restore()
    c.drawRect(skia.Rect(x, y + h * .74, x + w, y + h), P('#C8102E'))
    size = h * .1; artext.draw(c, NEWS_JP, x + w * .04, y + h * .9, JP, size, P('#FFFFFF'))
    artext.draw(c, "速報", px + pw * .9, py + size * 1.4, JP, size * 1.4, P('#FFD84A'))
    artext.draw(c, "灯港第七倉庫", px + pw * .9, py + size * 3.2, JP, size * 1.1, P('#FFFFFF'))
    # scanlines + glow
    for yy in range(int(y), int(y + h), 6): c.drawLine(x, yy, x + w, yy, skia.Paint(Color=skia.Color(0, 0, 0, 40), StrokeWidth=2))
    if not full: glow(c, x + w / 2, y + h / 2, w * .6, '#6A9AFF', 50)

# ------------------------------------------------------------------ Inukai's office (blinds, smoke)
def office():
    s = skia.Surface(BW, BH); c = s.getCanvas()
    c.drawPaint(skia.Paint(Shader=lin(0, 0, BW, H, ['#2A2010', '#120C06'])))
    for k in range(14): c.drawRect(skia.Rect(1100, 120 + k * 34, 1900, 120 + k * 34 + 18), P('#E8C070', 70))   # blinds light
    glow(c, 360, 640, 220, '#FFB050', 90)
    c.drawRect(skia.Rect(0, 760, BW, BH), P('#1A1208'))
    return _finish(s, 10)

def smoke(c, t, x=700, y=900):
    rnd = random.Random(2)
    for i in range(16):
        ph = (t * .25 + i / 16) % 1.0; yy = y - ph * 900; xx = x + math.sin(ph * 6 + i) * 120 * ph
        c.drawCircle(xx, yy, 40 + 120 * ph, skia.Paint(Color=A.C('#D8D0C0', int(50 * (1 - ph))), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 30)))

def blinds_shadow(c):
    for k in range(14):
        c.drawPath(A.path([('M', 0, 80 + k * 70), ('L', W, -200 + k * 70), ('L', W, -170 + k * 70), ('L', 0, 110 + k * 70), ('Z',)]), skia.Paint(Color=skia.Color(0, 0, 0, 70), BlendMode=skia.BlendMode.kSrcATop))

# ------------------------------------------------------------------ bathroom mirror
def mirror_room():
    s = skia.Surface(BW, BH); c = s.getCanvas(); c.drawPaint(P('#C8D2D4'))
    for x in range(0, BW, 90):
        for y in range(0, BH, 90): c.drawRect(skia.Rect(x + 2, y + 2, x + 88, y + 88), P('#D8E0E2'))
    return _finish(s, 6)

# ------------------------------------------------------------------ rain (per frame)
# ------------------------------------------------------------------ the family dining room (warm lamp)
def dining():
    s = skia.Surface(BW, BH); c = s.getCanvas()
    c.drawPaint(skia.Paint(Shader=lin(0, 0, 0, BH, ['#6B5442', '#4A3A2E'])))
    for i in range(9): c.drawRect(skia.Rect(i * 260, 0, i * 260 + 6, 760), P('#3A2C22', 120))                 # wall panels
    win = skia.Rect(1250, 150, 1750, 560); c.drawRect(win, skia.Paint(Shader=lin(0, 150, 0, 560, ['#1A2440', '#2C3A60'])))
    for k in range(1, 3): c.drawRect(skia.Rect(1250 + k * 166, 150, 1256 + k * 166, 560), P('#2A2018'))
    c.drawRect(skia.Rect(1236, 140, 1764, 572), skia.Paint(Color=A.C('#2A2018'), Style=skia.Paint.kStroke_Style, StrokeWidth=16))
    c.drawRect(skia.Rect(0, 760, BW, BH), skia.Paint(Shader=lin(0, 760, 0, BH, ['#3A2E26', '#241C16'])))
    c.drawRect(skia.Rect(300, 240, 560, 520), P('#8A7A62')); c.drawRect(skia.Rect(318, 258, 542, 502), P('#C8B48E'))     # a framed photo
    glow(c, 1000, 60, 420, '#FFD7A0', 110)
    return _finish(s, 7)

class Rain:
    def __init__(self, n=380, seed=3, near=45):
        r = random.Random(seed)
        self.far = [(r.uniform(0, W + 200), r.uniform(0, H), r.uniform(.6, 1.0)) for _ in range(n)]
        self.near = [(r.uniform(0, W + 200), r.uniform(0, H), r.uniform(.8, 1.2)) for _ in range(near)]
    @staticmethod
    def _draw(c, t, pts, length, width, alpha, speed, col=(200, 215, 255)):
        p = skia.Paint(Color=skia.Color(*col, alpha), AntiAlias=True, StrokeWidth=width, StrokeCap=skia.Paint.kRound_Cap)
        for x, y, v in pts:
            yy = (y + t * speed * v) % (H + 200) - 100; xx = x - yy * .12
            c.drawLine(xx, yy, xx - length * .12, yy + length * v, p)
    def back(self, c, t, col=(200, 215, 255)): self._draw(c, t, self.far, 36, 1.6, 70, 1500, col)
    def front(self, c, t, col=(200, 215, 255)):
        c.saveLayer(None, skia.Paint(ImageFilter=skia.ImageFilters.Blur(2.5, 2.5))); self._draw(c, t, self.near, 110, 4, 80, 2600, col); c.restore()

# ================================================================== new locations (season plan): cafe, tower, cemetery, station, apartment, washitsu
def _txt(c, s, x, y, size, col, a=255):
    artext.draw(c, s, x, y, JP, size, P(col, a))

def _planks(c, y0, cols, vx=None):
    """A wooden floor from y0 to the bottom, boards converging toward vx."""
    vx = vx if vx is not None else BW / 2
    c.drawRect(skia.Rect(0, y0, BW, BH), skia.Paint(Shader=lin(0, y0, 0, BH, cols)))
    for k in range(-14, 15):
        c.drawLine(vx + k * 40, y0, vx + k * 260, BH, skia.Paint(Color=A.C('#000000', 40), StrokeWidth=2, AntiAlias=True))
    for k in range(1, 6):
        yy = y0 + (BH - y0) * (k / 6) ** 1.6; c.drawLine(0, yy, BW, yy, skia.Paint(Color=A.C('#000000', 22), StrokeWidth=2))

def cafe():
    """Mio's little cafe: the one warm place in the story. Counter, shelves of cups, pendant lamps, a rainy window."""
    s = skia.Surface(BW, BH); c = s.getCanvas()
    c.drawPaint(skia.Paint(Shader=lin(0, 0, 0, 700, ['#E9D8BC', '#D9C29E'])))                       # cream plaster
    c.drawRect(skia.Rect(0, 470, BW, 720), skia.Paint(Shader=lin(0, 470, 0, 720, ['#8A5A38', '#6A4228'])))   # wainscot
    for x in range(0, BW, 70): c.drawLine(x, 470, x, 720, skia.Paint(Color=A.C('#4A2C18', 90), StrokeWidth=3))
    c.drawRect(skia.Rect(0, 462, BW, 474), P('#5A3820'))
    # window on the left: evening rain outside
    win = skia.Rect(80, 120, 620, 560)
    c.drawRect(win, skia.Paint(Shader=lin(0, 120, 0, 560, ['#2A3A5A', '#4A5A78'])))
    rr = random.Random(4)
    for _ in range(26): glow(c, rr.uniform(100, 600), rr.uniform(380, 540), rr.uniform(8, 22), rr.choice(['#FFD27A', '#FF9A6A', '#9AD0FF']), 120)
    for _ in range(60):
        x = rr.uniform(90, 610); y = rr.uniform(130, 550); c.drawLine(x, y, x - 4, y + 26, skia.Paint(Color=A.C('#CFE0FF', 70), StrokeWidth=1.5))
    for k in (1, 2): c.drawRect(skia.Rect(80 + k * 180 - 5, 120, 80 + k * 180 + 5, 560), P('#4A2C18'))
    c.drawRect(skia.Rect(80, 335, 620, 345), P('#4A2C18'))
    c.drawRect(win, skia.Paint(Color=A.C('#4A2C18'), Style=skia.Paint.kStroke_Style, StrokeWidth=18))
    c.drawRect(skia.Rect(60, 560, 640, 590), P('#5A3820'))                                             # sill + a small plant
    c.drawRect(skia.Rect(500, 510, 560, 562), P('#B86A4A')); [A.fill(c, A.blade(530, 512, 530 + dx, 440 + abs(dx) * .6, 12), '#5A8A4A') for dx in (-40, -14, 10, 36)]
    # shelves with cups and jars
    for k, y in enumerate((170, 290)):
        c.drawRect(skia.Rect(1080, y, 1880, y + 16), P('#5A3820'))
        for i in range(9):
            x = 1110 + i * 86; col = ['#F4F0E8', '#D8E4EA', '#C9A27A', '#9AB8A0'][(i + k) % 4]
            if (i + k) % 3 == 0:   # jar of beans
                c.drawRect(skia.Rect(x, y - 76, x + 50, y), P('#E8E8E0', 160)); c.drawRect(skia.Rect(x + 4, y - 50, x + 46, y - 4), P('#4A2A18'))
                c.drawRect(skia.Rect(x - 2, y - 84, x + 52, y - 74), P('#7A5A3A'))
            else:
                cup = A.path([('M', x, y - 44), ('L', x + 46, y - 44), ('L', x + 40, y), ('L', x + 6, y), ('Z',)]); A.fill(c, cup, col); A.stroke(c, cup, '#5A3820', 2.5)
    # chalkboard menu
    c.drawRect(skia.Rect(700, 150, 1000, 420), P('#2C3430')); c.drawRect(skia.Rect(700, 150, 1000, 420), skia.Paint(Color=A.C('#7A5030'), Style=skia.Paint.kStroke_Style, StrokeWidth=14))
    _txt(c, "本日のコーヒー", 728, 210, 34, '#F4F0E0', 230)
    for i, (a, b) in enumerate((("ブレンド", "450"), ("カフェラテ", "520"), ("ほうじ茶", "480"))):
        _txt(c, a, 736, 270 + i * 46, 28, '#F4F0E0', 200); _txt(c, b, 920, 270 + i * 46, 28, '#FFD9A0', 200)
    # counter across the back right, espresso machine
    c.drawRect(skia.Rect(1040, 520, BW, 700), skia.Paint(Shader=lin(0, 520, 0, 700, ['#7A4A2C', '#5A341E'])))
    c.drawRect(skia.Rect(1030, 500, BW, 528), P('#3A2416'))
    c.drawRect(skia.Rect(1500, 380, 1700, 500), P('#B8BEC4')); c.drawRect(skia.Rect(1510, 390, 1690, 420), P('#E4E8EC'))
    c.drawCircle(1560, 450, 14, P('#3A3A3E')); c.drawCircle(1640, 450, 14, P('#3A3A3E'))
    # pendant lamps
    for x in (480, 960, 1440):
        c.drawLine(x, 0, x, 70, skia.Paint(Color=A.C('#2A1A10'), StrokeWidth=3))
        sh_ = A.path([('M', x - 50, 110), ('Q', x, 50, x + 50, 110), ('Z',)]); A.fill(c, sh_, '#3A2416'); glow(c, x, 118, 150, '#FFC870', 110)
        c.drawCircle(x, 112, 12, P('#FFF0C0'))
    _planks(c, 720, ['#8A5E3C', '#5A3A22'])
    glow(c, 960, 860, 520, '#FFB860', 40)
    return _finish(s, 7)

def tower():
    """Takamiya Shipping, top floor: a glass wall over the night port, a long dark desk. Cold and expensive."""
    s = skia.Surface(BW, BH); c = s.getCanvas()
    c.drawPaint(skia.Paint(Shader=lin(0, 0, 0, 700, ['#0A1024', '#1C2A48'])))
    rr = random.Random(9)
    for i in range(34):                                                           # skyline
        x = i * 64 + rr.uniform(-10, 10); w = rr.uniform(40, 90); h = rr.uniform(120, 420); y = 700 - h
        c.drawRect(skia.Rect(x, y, x + w, 700), P('#0E1424'))
        for yy in range(int(y) + 12, 690, 18):
            for xx in range(int(x) + 6, int(x + w) - 6, 12):
                if rr.random() < .3: c.drawRect(skia.Rect(xx, yy, xx + 5, yy + 7), P(rr.choice(['#FFD98A', '#BFD8FF', '#FFF2D0']), rr.randint(120, 230)))
    for k in range(5): glow(c, 200 + k * 420, 690, 60, '#FF5040', 70)               # port cranes' lights
    c.drawRect(skia.Rect(0, 640, BW, 700), skia.Paint(Shader=lin(0, 640, 0, 700, [('#4A6A9A', 0), ('#4A6A9A', 90)])))
    for x in range(0, BW + 1, 360): c.drawRect(skia.Rect(x - 7, 0, x + 7, 760), P('#05070C'))   # glass mullions
    c.drawRect(skia.Rect(0, 0, BW, 26), P('#05070C'))
    for k in range(6):                                                            # reflections on the glass
        r = A.path([('M', 100 + k * 330, 0), ('L', 160 + k * 330, 0), ('L', 60 + k * 330, 760), ('L', k * 330, 760), ('Z',)]); c.drawPath(r, P('#FFFFFF', 10))
    c.drawRect(skia.Rect(0, 760, BW, BH), skia.Paint(Shader=lin(0, 760, 0, BH, ['#141820', '#06080C'])))       # polished floor
    for k in range(8): c.drawRect(skia.Rect(k * 270 + 30, 780, k * 270 + 60, 1000), P('#FFD98A', 14))          # city reflected
    desk = A.path([('M', 1180, 640), ('L', 1860, 640), ('L', 1900, 700), ('L', 1150, 700), ('Z',)]); A.fill(c, desk, '#1A1416')
    c.drawRect(skia.Rect(1170, 700, 1880, 820), P('#120E10')); glow(c, 1520, 630, 90, '#FFE8C0', 60)
    c.drawRect(skia.Rect(1500, 600, 1540, 640), P('#2A2A30'))
    return _finish(s, 8)

def cemetery():
    """Hillside graves at dusk: rows of stones, wooden sotoba, the sun going down over the port."""
    s = skia.Surface(BW, BH); c = s.getCanvas()
    c.drawPaint(skia.Paint(Shader=lin(0, 0, 0, 620, ['#2E2A4A', '#8A5A6A', '#F0A060', '#FFD8A0'], [0, .45, .85, 1])))
    glow(c, 1450, 600, 160, '#FFF0C0', 200); c.drawCircle(1450, 600, 60, P('#FFF4D8'))
    c.drawPath(A.path([('M', 0, 600), ('Q', 500, 540, 1000, 590), ('Q', 1500, 640, BW, 580), ('L', BW, 700), ('L', 0, 700), ('Z',)]), P('#4A3A4A'))   # far hills
    c.drawRect(skia.Rect(0, 640, BW, BH), skia.Paint(Shader=lin(0, 640, 0, BH, ['#5A4A40', '#2E2622'])))
    for row, (y, sc_) in enumerate(((650, .5), (700, .72), (770, 1.0))):
        for i in range(-1, 13):
            x = i * 190 * sc_ + (row * 70) % 190
            if row == 2 and 700 < x < 1200: continue                                # the path
            w = 56 * sc_; h = 150 * sc_
            c.drawRect(skia.Rect(x - w * 1.1, y - 14 * sc_, x + w * 1.1, y + 4), P('#6A6460'))                    # base
            c.drawRect(skia.Rect(x - w / 2, y - h, x + w / 2, y - 14 * sc_), skia.Paint(Shader=lin(x - w / 2, 0, x + w / 2, 0, ['#9A948E', '#6A6460'])))
            c.drawRect(skia.Rect(x - w / 2, y - h, x + w / 2, y - 14 * sc_), skia.Paint(Color=A.C('#3A3430'), Style=skia.Paint.kStroke_Style, StrokeWidth=2.5 * sc_, AntiAlias=True))
            for k in range(3):                                                         # sotoba (wooden tablets) behind
                sx = x + w * .7 + k * 10 * sc_; c.drawRect(skia.Rect(sx, y - h * 1.35 + k * 6, sx + 7 * sc_, y - 10), P('#C8B490'))
            if row == 2 and i % 3 == 0: c.drawRect(skia.Rect(x - 6, y - h * .55, x + 6, y - h * .25), P('#3A3430'))   # carved name
    c.drawPath(A.path([('M', 780, BH), ('L', 900, 700), ('L', 1000, 700), ('L', 1140, BH), ('Z',)]), P('#8A7A68'))        # stone path
    for k in range(7): c.drawLine(800 + k * 3, 1080 - k * 58, 1120 - k * 20, 1080 - k * 58, skia.Paint(Color=A.C('#5A4A40'), StrokeWidth=3))
    for x0 in (120, 1820):                                                            # tree silhouettes
        c.drawRect(skia.Rect(x0 - 14, 300, x0 + 14, 760), P('#1E1618'))
        for k in range(7): c.drawCircle(x0 + math.cos(k * 1.7) * 110, 280 + math.sin(k * 2.3) * 70, 110, P('#1E1618'))
    return _finish(s, 6)

def station():
    """Coin lockers in the station concourse: fluorescent light, tiles, numbered doors."""
    s = skia.Surface(BW, BH); c = s.getCanvas()
    c.drawPaint(skia.Paint(Shader=lin(0, 0, 0, 760, ['#D6DADC', '#B8BEC0'])))
    c.drawRect(skia.Rect(0, 0, BW, 70), P('#8A9094'))
    for x in range(100, BW, 420): c.drawRect(skia.Rect(x, 30, x + 260, 46), P('#FFFFFF')); glow(c, x + 130, 60, 160, '#F0FAFF', 60)
    c.drawRect(skia.Rect(60, 110, 520, 170), P('#1E3A6A')); _txt(c, "コインロッカー", 84, 156, 40, '#FFFFFF')
    _txt(c, "COIN LOCKERS", 340, 156, 22, '#C8D8F0')
    c.drawRect(skia.Rect(1500, 110, 1990, 170), P('#1E1E22')); _txt(c, "改札口 →", 1530, 156, 40, '#FFD84A')
    x0, y0, cw, chh = 160, 220, 118, 118
    for r in range(4):
        for k in range(11):
            x = x0 + k * cw; y = y0 + r * chh; big = r == 3
            c.drawRect(skia.Rect(x, y, x + cw - 6, y + chh - 6), skia.Paint(Shader=lin(x, y, x + cw, y + chh, ['#C4CACE', '#9EA6AA'])))
            c.drawRect(skia.Rect(x, y, x + cw - 6, y + chh - 6), skia.Paint(Color=A.C('#6A7276'), Style=skia.Paint.kStroke_Style, StrokeWidth=3))
            _txt(c, f"{(r + 1) * 100 + k + 1}", x + 10, y + 30, 20, '#3A4246')
            c.drawRect(skia.Rect(x + cw - 34, y + 50, x + cw - 18, y + 80), P('#5A6266'))
            if (r * 11 + k) % 5 == 2: c.drawRect(skia.Rect(x + cw - 32, y + 54, x + cw - 20, y + 62), P('#D84A3A'))   # in use
            else: c.drawRect(skia.Rect(x + cw - 32, y + 54, x + cw - 20, y + 62), P('#3AB06A'))
    c.drawRect(skia.Rect(x0 - 10, y0 - 10, x0 + 11 * cw + 4, y0 + 4 * chh + 4), skia.Paint(Color=A.C('#4A5256'), Style=skia.Paint.kStroke_Style, StrokeWidth=10))
    c.drawRect(skia.Rect(1600, 170, 1700, 760), P('#C8CCCE')); c.drawRect(skia.Rect(1600, 170, 1620, 760), P('#E4E8EA'))   # pillar
    c.drawRect(skia.Rect(0, 760, BW, BH), P('#A8AEB0'))
    for x in range(-400, BW + 400, 120): c.drawLine(BW / 2 + (x - BW / 2) * .35, 760, x, BH, skia.Paint(Color=A.C('#8A9092'), StrokeWidth=2))
    for k in range(1, 6): yy = 760 + (BH - 760) * (k / 6) ** 1.5; c.drawLine(0, yy, BW, yy, skia.Paint(Color=A.C('#8A9092'), StrokeWidth=2))
    c.drawRect(skia.Rect(860, 760, 1060, BH), P('#E8C84A', 120))                    # tactile paving strip
    return _finish(s, 7)

def apartment():
    """Hayate's flat: modern, too tidy. White walls, a big window on the city, a low grey sofa, aligned books."""
    s = skia.Surface(BW, BH); c = s.getCanvas()
    c.drawPaint(skia.Paint(Shader=lin(0, 0, 0, 760, ['#F2F2F0', '#DCDCDA'])))
    win = skia.Rect(900, 100, 1900, 680)
    c.drawRect(win, skia.Paint(Shader=lin(0, 100, 0, 680, ['#A8C4DC', '#E4EEF4'])))
    rr = random.Random(2)
    for i in range(20):
        x = 900 + i * 52; h = rr.uniform(80, 300); c.drawRect(skia.Rect(x, 680 - h, x + 44, 680), P('#8AA0B4', 150))
    for k in (1, 2, 3): c.drawRect(skia.Rect(900 + k * 250 - 4, 100, 900 + k * 250 + 4, 680), P('#3A3E44'))
    c.drawRect(win, skia.Paint(Color=A.C('#3A3E44'), Style=skia.Paint.kStroke_Style, StrokeWidth=12))
    for k in range(9): c.drawRect(skia.Rect(910 + k * 110, 100, 950 + k * 110, 680), P('#FFFFFF', 18))           # sheer curtain folds
    c.drawRect(skia.Rect(120, 260, 620, 276), P('#3A3E44')); c.drawRect(skia.Rect(120, 430, 620, 446), P('#3A3E44'))
    for i in range(14):                                                              # books, perfectly aligned
        col = ['#2E3A52', '#6A2A3A', '#4A4A50', '#C8C0B0'][i % 4]; c.drawRect(skia.Rect(140 + i * 22, 180, 158 + i * 22, 260), P(col))
    c.drawRect(skia.Rect(470, 380, 520, 430), P('#2A2A2E')); c.drawRect(skia.Rect(476, 386, 514, 424), P('#E8E4DC'))   # a single photo frame
    c.drawRect(skia.Rect(0, 760, BW, BH), skia.Paint(Shader=lin(0, 760, 0, BH, ['#B8B0A4', '#8E867A'])))
    for k in range(12): c.drawLine(BW / 2 + (k - 6) * 120, 760, BW / 2 + (k - 6) * 420, BH, skia.Paint(Color=A.C('#000000', 25), StrokeWidth=2))
    sofa = skia.RRect.MakeRectXY(skia.Rect(140, 560, 760, 720), 26, 26); c.drawRRect(sofa, P('#7A7E86'))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(120, 640, 780, 760), 22, 22), P('#6A6E76'))
    c.drawRect(skia.Rect(1700, 560, 1780, 700), P('#E8E4DC')); [A.fill(c, A.blade(1740, 570, 1740 + dx, 420 + abs(dx), 20), '#4A7A4A') for dx in (-60, -20, 20, 60)]
    return _finish(s, 7)

def washitsu():
    """The Kurose family house: tatami, glowing shoji, the alcove with a hanging scroll."""
    s = skia.Surface(BW, BH); c = s.getCanvas()
    c.drawPaint(P('#D8C8A8'))
    c.drawRect(skia.Rect(0, 0, BW, 90), P('#5A4030'))                                  # ceiling beam
    for k in range(6):                                                               # shoji panels, lit from outside
        x = 820 + k * 210; c.drawRect(skia.Rect(x, 130, x + 200, 720), skia.Paint(Shader=lin(0, 130, 0, 720, ['#FFF6E0', '#F0E2C0'])))
        for gx in range(1, 4): c.drawLine(x + gx * 50, 130, x + gx * 50, 720, skia.Paint(Color=A.C('#7A5A3A'), StrokeWidth=4))
        for gy in range(1, 8): c.drawLine(x, 130 + gy * 74, x + 200, 130 + gy * 74, skia.Paint(Color=A.C('#7A5A3A'), StrokeWidth=4))
        c.drawRect(skia.Rect(x, 130, x + 200, 720), skia.Paint(Color=A.C('#5A3A22'), Style=skia.Paint.kStroke_Style, StrokeWidth=10))
    glow(c, 1440, 420, 500, '#FFF0C8', 40)
    c.drawRect(skia.Rect(120, 130, 640, 720), P('#C8B898'))                            # tokonoma alcove
    c.drawRect(skia.Rect(120, 640, 640, 720), P('#6A4A30'))
    c.drawRect(skia.Rect(300, 170, 460, 600), P('#F4EEDC')); c.drawRect(skia.Rect(300, 170, 460, 200), P('#4A5A4A')); c.drawRect(skia.Rect(300, 570, 460, 600), P('#4A5A4A'))
    for i, ch_ in enumerate("一期一会"): _txt(c, ch_, 352, 260 + i * 80, 58, '#2A2420', 220)
    c.drawRect(skia.Rect(640, 130, 670, 720), P('#5A3A22')); c.drawRect(skia.Rect(100, 110, 690, 134), P('#5A3A22'))
    c.drawRect(skia.Rect(480, 590, 540, 640), P('#8A6A4A')); A.fill(c, A.blade(510, 594, 470, 520, 6), '#5A8A4A'); A.fill(c, A.blade(510, 594, 548, 510, 6), '#5A8A4A')
    c.drawRect(skia.Rect(0, 720, BW, BH), skia.Paint(Shader=lin(0, 720, 0, BH, ['#C8BA7A', '#A89A5E'])))    # tatami
    for x in range(-600, BW + 600, 480): c.drawLine(BW / 2 + (x - BW / 2) * .4, 720, x, BH, skia.Paint(Color=A.C('#4A3A22'), StrokeWidth=6))
    c.drawLine(0, 860, BW, 860, skia.Paint(Color=A.C('#4A3A22'), StrokeWidth=6))
    for k in range(40): yy = 720 + (BH - 720) * k / 40; c.drawLine(0, yy, BW, yy, skia.Paint(Color=A.C('#8A7A4A', 40), StrokeWidth=1))
    return _finish(s, 6)
