"""Hand close-up inserts (1920x1080): the phone in the hand, the LEFT hand writing 「俺は湊だ」, and Hayate's letter 「湊へ」."""
import math, random, skia
import anime_draw as A
from anime_draw import C, path, fill, stroke, LINE

W, H = 1920, 1080
import paths as PA
FD = PA.FONTS
TF_HAND = skia.Typeface.MakeFromFile(FD + "KleeOne-SemiBold.ttf")      # handwriting
TF_PEN = skia.Typeface.MakeFromFile(FD + "Yomogi-Regular.ttf")         # quick, messy pen
TF_UI = skia.Typeface.MakeFromFile(PA.JP_GOTHIC)
SKIN, SKIN_SH = "#F3D3BF", "#D9A991"

def cap(c, a, b, w0, w1, col, sh=None, outline=4):
    """A finger/limb segment: tapered capsule with an outline."""
    dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) or 1; nx, ny = -dy / L, dx / L
    q = path([('M', a[0] + nx * w0, a[1] + ny * w0), ('L', b[0] + nx * w1, b[1] + ny * w1), ('L', b[0] - nx * w1, b[1] - ny * w1), ('L', a[0] - nx * w0, a[1] - ny * w0), ('Z',)])
    c1 = skia.Path(); c1.addCircle(a[0], a[1], w0); c2 = skia.Path(); c2.addCircle(b[0], b[1], w1)
    p = A.union([q, c1, c2]); fill(c, p, col)
    if sh:
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2; wm = (w0 + w1) / 2
        g = skia.GradientShader.MakeLinear([(mx + nx * wm, my + ny * wm), (mx - nx * wm, my - ny * wm)], [skia.Color(0, 0, 0, 0), skia.Color(0, 0, 0, 0), sh], [0, .45, 1])
        c.save(); c.clipPath(p, doAntiAlias=True); c.drawPaint(skia.Paint(Shader=g)); c.restore()
        stroke(c, path([('M', a[0] + nx * wm * .45, a[1] + ny * wm * .45), ('L', b[0] + nx * w1 * .4, b[1] + ny * w1 * .4)]), C('#FFFFFF', 50), wm * .3)
    stroke(c, p, LINE, outline)
    return p

def nail(c, a, b, w):
    dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) or 1; ux, uy = dx / L, dy / L
    cx, cy = b[0] - ux * w * .55, b[1] - uy * w * .55
    n = skia.Path(); n.addOval(skia.Rect(-w * .55, -w * .75, w * .55, w * .75))
    c.save(); c.translate(cx, cy); c.rotate(math.degrees(math.atan2(dy, dx)) - 90)
    fill(c, n, C('#F8E2D6')); stroke(c, n, C(LINE, 120), 2); c.restore()

def soft_light(c, x, y, r, col, a=120):
    c.drawCircle(x, y, r, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial((x, y), r, [C(col, a), C(col, 0)])))

def vignette(c, k=170):
    c.drawRect(skia.Rect(0, 0, W, H), skia.Paint(Shader=skia.GradientShader.MakeRadial((W / 2, H / 2), W * .62, [skia.Color(0, 0, 0, 0), skia.Color(0, 0, 0, k)], [0.55, 1.0])))

# ---------------------------------------------------------------------------------------------- 1) the phone
def phone_insert(c, t, msg="隠したか？", sender="非通知", clock="23:47", arrive=1.2, sleeve="#2E3A52", app="メッセージ", missed=0, wet=False):
    """A left hand holds Hayate's phone in the dark; at `arrive` it buzzes and the message slides in."""
    c.clear(C('#07080C'))
    soft_light(c, W * .5, H * .5, 900, '#26324A', 140)
    buzz = 0.0 if t < arrive else max(0.0, 1 - (t - arrive) / .7)
    jx = math.sin(t * 95) * 9 * buzz; jy = math.cos(t * 83) * 5 * buzz
    c.save(); c.translate(W * .5 + jx, H * .56 + jy); c.rotate(-7 + math.sin(t * .8) * 1.2)
    pw, ph = 470, 900
    # sleeve + palm behind the phone
    cap(c, (-40, 520), (-10, 900), 190, 200, sleeve, C('#000000', 60), 5)
    palm = path([('M', -250, 140), ('C', -280, 330, -200, 520, -40, 560), ('C', 120, 580, 250, 460, 250, 260), ('L', 230, 150), ('Z',)])
    fill(c, palm, SKIN_SH); stroke(c, palm, LINE, 5)
    # phone body
    body = skia.RRect.MakeRectXY(skia.Rect(-pw / 2, -ph / 2, pw / 2, ph / 2), 64, 64)
    c.drawRRect(body, skia.Paint(Color=C('#15171C'), AntiAlias=True))
    c.drawRRect(body, skia.Paint(Color=C(LINE), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=6))
    scr = skia.RRect.MakeRectXY(skia.Rect(-pw / 2 + 22, -ph / 2 + 22, pw / 2 - 22, ph / 2 - 22), 46, 46)
    on = min(1.0, max(0.0, (t - arrive + .15) / .25)) if t >= arrive - .15 else 0.0
    c.save(); c.clipRRect(scr, doAntiAlias=True)
    c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, -ph / 2), (0, ph / 2)], [C('#1B2333'), C('#0B0E16')])))
    ui = skia.Font(TF_UI, 34); big = skia.Font(TF_UI, 120); mid = skia.Font(TF_UI, 30)
    wp = skia.Paint(Color=C('#FFFFFF', 230), AntiAlias=True)
    def ctext(s, y, f, p):
        c.drawString(s, -f.measureText(s) / 2, y, f, p)
    ctext(clock, -300, big, wp); ctext("12月4日 木曜日", -245, mid, skia.Paint(Color=C('#FFFFFF', 160), AntiAlias=True))
    if on > 0:   # the notification card slides down
        yy = -205 + (1 - on) * -60
        per = 8; rows = [msg[i:i + per] for i in range(0, len(msg), per)] or [""]
        if missed: rows = [f"不在着信（{missed}件）"]
        ch_ = 210 + 56 * (len(rows) - 1)
        card = skia.RRect.MakeRectXY(skia.Rect(-pw / 2 + 44, yy, pw / 2 - 44, yy + ch_), 30, 30)
        c.drawRRect(card, skia.Paint(Color=C('#E9ECF2', int(235 * on)), AntiAlias=True))
        ic = skia.RRect.MakeRectXY(skia.Rect(-pw / 2 + 66, yy + 22, -pw / 2 + 116, yy + 72), 12, 12); c.drawRRect(ic, skia.Paint(Color=C('#3FBF6A', int(255 * on)), AntiAlias=True))
        dk = skia.Paint(Color=C('#1A1C22', int(255 * on)), AntiAlias=True); gr = skia.Paint(Color=C('#6A7080', int(255 * on)), AntiAlias=True)
        if missed: c.drawRRect(ic, skia.Paint(Color=C('#3F8FE0', int(255 * on)), AntiAlias=True))
        c.drawString("電話" if missed else app, -pw / 2 + 130, yy + 58, skia.Font(TF_UI, 28), gr); c.drawString("今", pw / 2 - 100, yy + 58, skia.Font(TF_UI, 28), gr)
        c.drawString(sender, -pw / 2 + 70, yy + 118, skia.Font(TF_UI, 36), dk)
        if t > arrive + .35:
            fz = 46 if len(rows) == 1 else 42
            for i, r in enumerate(rows): c.drawString(r, -pw / 2 + 70, yy + 176 + 56 * i, skia.Font(TF_UI, fz), dk)
    c.restore()
    if on > 0: soft_light(c, 0, -60, 560, '#B8CCFF', int(70 * on))
    if wet:
        rr = random.Random(5)
        for _ in range(26):
            dx_, dy_ = rr.uniform(-pw / 2 + 30, pw / 2 - 30), rr.uniform(-ph / 2 + 30, ph / 2 - 30) + (t * 40 * rr.uniform(0, 1)) % 60
            r_ = rr.uniform(5, 13)
            c.drawCircle(dx_, dy_, r_, skia.Paint(Color=C('#FFFFFF', 40), AntiAlias=True)); c.drawCircle(dx_ - r_ * .3, dy_ - r_ * .3, r_ * .3, skia.Paint(Color=C('#FFFFFF', 120), AntiAlias=True))
    # glass sheen + camera
    c.drawPath(path([('M', -pw / 2 + 30, -ph / 2 + 40), ('L', -pw / 2 + 140, -ph / 2 + 40), ('L', -pw / 2 + 30, -ph / 2 + 300), ('Z',)]), skia.Paint(Color=C('#FFFFFF', 18), AntiAlias=True))
    c.drawCircle(0, -ph / 2 + 44, 9, skia.Paint(Color=C('#000000'), AntiAlias=True))
    # LEFT hand: fingers wrap the left edge, thumb on the right edge
    for i, (y0, ln) in enumerate(((170, 150), (255, 160), (335, 150), (405, 120))):
        a = (-pw / 2 - 40, y0 + 40); b = (-pw / 2 + ln * .55, y0 - 6)
        cap(c, a, b, 44 - i * 3, 36 - i * 3, SKIN, C(SKIN_SH), 4); nail(c, a, b, 34 - i * 3)
    th = cap(c, (pw / 2 + 50, 470), (pw / 2 - 70, 250), 58, 44, SKIN, C(SKIN_SH), 4); nail(c, (pw / 2 + 50, 470), (pw / 2 - 70, 250), 40)
    if on > 0:   # the screen lights the fingers
        c.save(); c.clipPath(th, doAntiAlias=True); soft_light(c, pw / 2 - 70, 250, 200, '#C8D8FF', int(90 * on)); c.restore()
    c.restore()
    if buzz > 0:   # buzz marks
        for sd in (-1, 1):
            for k in range(3):
                x0 = W * .5 + sd * (300 + k * 26); stroke(c, path([('M', x0, H * .28 + k * 10), ('L', x0 + sd * 26, H * .25 + k * 10)]), C('#FFFFFF', int(200 * buzz)), 5)
    vignette(c, 200)

# ---------------------------------------------------------------------------------------------- 2) the left hand writes
def _glyph_layout(text, font, x, y):
    out = []
    for ch in text:
        w = font.measureText(ch); out.append((ch, x, w)); x += w * .98
    return out

def writing_insert(c, t, text="俺は湊だ", start=.6, per=.75, sleeve="#3B3F4A", lamp=True):
    """Top-down notepad on the hospital table. Minato's LEFT hand writes `text` stroke by stroke (left to right).
    Left-handed: the hand trails over what was written, the pen top points back to the lower left."""
    c.clear(C('#C9B79C'))
    for i in range(14):   # wooden table grain
        y0 = i * 84 + math.sin(i * 1.7) * 14
        stroke(c, path([('M', 0, y0), ('C', 600, y0 + 30, 1300, y0 - 26, 1920, y0 + 8)]), C('#A8916F', 70), 3)
    c.save(); c.translate(W / 2, H / 2 - 20); c.rotate(-4)
    pad = skia.Rect(-640, -390, 640, 420)
    c.drawRect(pad.makeOffset(16, 22), skia.Paint(Color=C('#000000', 70), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 18)))
    c.drawRect(pad, skia.Paint(Color=C('#FBFAF5'), AntiAlias=True))
    for i in range(1, 9): stroke(c, path([('M', -640, -390 + i * 90), ('L', 640, -390 + i * 90)]), C('#9EC3E0', 150), 2.2)
    stroke(c, path([('M', -520, -390), ('L', -520, 420)]), C('#E59A9A', 170), 2.5)
    for i in range(12): c.drawCircle(-560 + i * 102, -360, 10, skia.Paint(Color=C('#C0B8A8'), AntiAlias=True))
    stroke(c, skia.Path.Rect(pad), LINE, 3)
    font = skia.Font(TF_PEN, 190); base = 60
    lay = _glyph_layout(text, font, -430, base)
    total = len(text) * per; p = max(0.0, min(1.0, (t - start) / total)) * len(text)
    ink = skia.Paint(Color=C('#1C2233'), AntiAlias=True)
    tip = (-430, base - 120)
    for i, (ch, gx, gw) in enumerate(lay):
        f = max(0.0, min(1.0, p - i))
        if f <= 0: break
        c.save()
        if f < 1:   # stroke-ish reveal: a diagonal wipe that zig-zags down the glyph
            yy = base - 160 + 200 * f; xx = gx + gw * (.5 + .45 * math.sin(f * 9))
            clip = path([('M', gx - 20, base - 200), ('L', gx + gw + 30, base - 200), ('L', gx + gw + 30, yy - 30), ('L', xx, yy), ('L', gx - 20, yy + 30), ('Z',)])
            c.clipPath(clip, doAntiAlias=True); tip = (xx, yy)
        else: tip = (gx + gw, base - 40)
        c.drawString(ch, gx, base, font, ink); c.restore()
    done = p >= len(text)
    if done: tip = (lay[-1][1] + lay[-1][2] + 30 + min(80, (t - start - total) * 120), base - 10)
    # smudge: left-handers drag the side of the hand over fresh ink
    if p > 1.4: c.drawRect(skia.Rect(-430, base + 18, lay[min(len(lay) - 1, int(p) - 1)][1] + 60, base + 30), skia.Paint(Color=C('#1C2233', 26), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 8)))
    _pen_hand(c, tip[0] + math.sin(t * 31) * (0 if done else 2.5), tip[1] + math.cos(t * 27) * (0 if done else 2), t, sleeve, lift=(min(1.0, (t - start - total) * 3) if done else 0.0))
    c.restore()
    if lamp: soft_light(c, W * .7, H * .2, 1100, '#FFE6B8', 70)
    vignette(c, 150)

def _pen_hand(c, x, y, t, sleeve, lift=0.0):
    """LEFT hand from above, holding a pen whose tip is at (x, y). The arm enters from the lower left."""
    c.save(); c.translate(x, y - lift * 40); c.rotate(32); s = 1.0
    c.drawPath(path([('M', 60, 40), ('L', 260, 120), ('L', 330, 900), ('L', -260, 900), ('Z',)]), skia.Paint(Color=C('#000000', 60), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 30)))
    # curled fingers (left side, under the pen)
    for i, (a, b) in enumerate((((-40, 120), (-95, 175)), ((-70, 180), (-125, 232)), ((-90, 245), (-135, 290)))):
        cap(c, a, b, 40 - i * 3, 34 - i * 3, SKIN, C(SKIN_SH), 4)
    # sleeve, then the back of the hand
    cap(c, (-40, 470), (-120, 1000), 150, 175, sleeve, C('#000000', 60), 5)
    back = path([('M', -150, 120), ('C', -200, 260, -170, 420, -60, 470), ('C', 50, 500, 140, 430, 120, 300), ('C', 110, 200, 60, 110, -10, 90), ('C', -60, 80, -120, 90, -150, 120), ('Z',)])
    fill(c, back, SKIN)
    c.save(); c.clipPath(back, doAntiAlias=True); fill(c, path([('M', -220, 200), ('C', -150, 280, -120, 400, -60, 520), ('L', -260, 520), ('Z',)]), SKIN_SH)
    for k in range(4): stroke(c, path([('M', -110 + k * 40, 150 + k * 6), ('Q', -95 + k * 40, 250, -60 + k * 30, 360)]), C(SKIN_SH, 120), 3)
    c.restore(); stroke(c, back, LINE, 4.5)
    for k in range(4): c.drawCircle(-122 + k * 40, 128 + k * 2, 10, skia.Paint(Color=C('#FFFFFF', 50), AntiAlias=True))
    # pen resting in the web between the thumb and the index finger
    cap(c, (0, 0), (40, 640), 7, 22, '#1E2A44', None, 3)
    fill(c, path([('M', -7, 0), ('L', 0, -16), ('L', 7, 0), ('Z',)]), '#C0C4CC')
    stroke(c, path([('M', 26, 590), ('L', 50, 588)]), C('#C9A64A'), 6); stroke(c, path([('M', 20, 300), ('L', 30, 470)]), C('#FFFFFF', 90), 4)
    # thumb (right side) and index finger lying on top of the pen
    cap(c, (80, 250), (34, 60), 44, 30, SKIN, C(SKIN_SH), 4); nail(c, (80, 250), (34, 60), 26)
    cap(c, (-60, 140), (-4, 30), 38, 28, SKIN, C(SKIN_SH), 4); nail(c, (-60, 140), (-4, 30), 24)
    c.restore()

# ---------------------------------------------------------------------------------------------- 3) the letter
LETTER = ["湊へ", "", "五年前のこと、", "本当にすまなかった。", "", "俺はずっと、", "お前に名前を", "返したかった。", "", "　　　　　颯"]

def letter_insert(c, t, lines=LETTER, tremble=1.0, read=None):
    """Two hands hold Hayate's letter (vertical writing, right to left). `read` (0..1) highlights the line being read."""
    c.clear(C('#0E0D10'))
    soft_light(c, W * .5, H * .35, 1100, '#FFDDA8', 120)
    jx = (math.sin(t * 17) + math.sin(t * 29) * .5) * 2.4 * tremble; jy = math.cos(t * 21) * 1.8 * tremble
    c.save(); c.translate(W / 2 + jx, H / 2 + 30 + jy); c.rotate(1.5 + math.sin(t * .7) * .6)
    paper = path([('M', -560, -470), ('L', 560, -478), ('Q', 572, 0, 562, 520), ('L', -556, 528), ('Q', -570, 0, -560, -470), ('Z',)])
    c.drawPath(paper, skia.Paint(Color=C('#000000', 140), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 30)))
    fill(c, paper, '#F4EEDF'); stroke(c, paper, LINE, 3)
    stroke(c, path([('M', -560, 20), ('L', 562, 12)]), C('#C8BCA0', 160), 3)       # the fold
    c.save(); c.clipPath(paper, doAntiAlias=True)
    fill(c, path([('M', -600, 20), ('L', 600, 12), ('L', 600, 560), ('L', -600, 560), ('Z',)]), C('#000000', 14))
    for i in range(14): stroke(c, path([('M', 470 - i * 72, -440), ('L', 470 - i * 72, 490)]), C('#C2A27A', 90), 1.6)    # vertical rules
    fbig = skia.Font(TF_HAND, 74); f = skia.Font(TF_HAND, 56)
    ink = C('#20242E')
    for li, line in enumerate(lines):
        x = 434 - li * 72 - (20 if li == 0 else 0); y = -400
        ff = fbig if li == 0 else f
        hl = read is not None and int(read * len(lines)) == li and line.strip()
        for k, ch in enumerate(line):
            gw = ff.measureText(ch); asz = ff.getSize()
            if ch in "、。": c.drawString(ch, x + 10, y + asz * .5, ff, skia.Paint(Color=ink, AntiAlias=True)); y += asz * 1.02; continue
            c.drawString(ch, x - gw / 2 + 36, y + asz, ff, skia.Paint(Color=ink, AntiAlias=True)); y += asz * 1.06
        if hl: c.drawRect(skia.Rect(x + 4, -410, x + 68, y + 10), skia.Paint(Color=C('#FFE08A', 60)))
    c.drawCircle(-380, 300, 34, skia.Paint(Color=C('#9AA6B8', 50), AntiAlias=True, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 6)))   # an old tear stain
    c.restore()
    # hands: thumbs on the front, fingers behind (only fingertips peek out at the edges)
    for sd in (-1, 1):
        ex = 560 * sd
        for i in range(3):
            a = (ex + 30 * sd, 120 + i * 80); b = (ex - 20 * sd, 100 + i * 80)
            cap(c, a, b, 34, 30, SKIN_SH, None, 3.5)
        cap(c, (ex + 300 * sd, 520), (ex + 120 * sd, 260), 170, 120, "#2A2D36", C('#000000', 60), 5)     # sleeves
        palm = path([('M', ex + 10 * sd, 80), ('C', ex + 120 * sd, 60, ex + 210 * sd, 180, ex + 200 * sd, 330), ('C', ex + 180 * sd, 420, ex + 60 * sd, 430, ex + 10 * sd, 360), ('Z',)])
        fill(c, palm, SKIN); stroke(c, palm, LINE, 4)
        th = (ex + 70 * sd, 250); tt = (ex - 70 * sd, 150)
        cap(c, th, tt, 46, 34, SKIN, C(SKIN_SH), 4); nail(c, th, tt, 30)
    c.restore()
    vignette(c, 210)

if __name__ == "__main__":
    import sys
    out = sys.argv[1]
    surf = skia.Surface(W, H); c = surf.getCanvas()
    for name, fn, tt in (("phone", phone_insert, 2.2), ("write", writing_insert, 2.6), ("write_done", writing_insert, 6), ("letter", letter_insert, 1.0)):
        if name == "letter": fn(c, tt, read=.45)
        else: fn(c, tt)
        surf.makeImageSnapshot().save(out + "_" + name + ".jpg", skia.kJPEG)
