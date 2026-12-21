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
