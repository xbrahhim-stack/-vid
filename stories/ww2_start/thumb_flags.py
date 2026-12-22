import sys, math
exec(open('/tmp/claude-0/s/417563996474/scratchpad/thumbL.py').read().split('s, c = start(')[0])
from engine import modern2 as M2, packs as PK; PK.load("/home/user/-vid/engine/data/packs/ww2.json"); print(sorted(PK.FLAGS))
ALLIES = ["ussr", "uk", "france", "usa", "poland"]
def wave(x0, x1, y, amp, ph, n=24, k=2.2):
    return [(x0 + (x1 - x0) * i / (n - 1), y + amp * math.sin(ph + k * math.pi * i / (n - 1))) for i in range(n)]
def cloth(c, d, x0, y0, x1, y1, amp=14, ph=0, s=2.0):
    M2.flag_cloth(c, d, wave(x0, x1, y0, amp, ph), wave(x0, x1, y1, amp, ph + .5), s)
    # soft fold shading
    for i in range(5):
        xx = x0 + (x1 - x0) * (i + .5) / 5; c.drawRect(skia.Rect(xx - (x1 - x0) / 20, min(y0, y1) - 40, xx + (x1 - x0) / 20, max(y0, y1) + 40), kit.fp('#000000', 34))

def eagle(c, x, y, k):
    """A plain black heraldic eagle, wings spread, head turned to the left (no emblem in its claws)."""
    c.save(); c.translate(x, y); c.scale(k, k); B = kit.fp('#111111')
    for sx in (-1, 1):
        w = skia.Path(); w.moveTo(sx * 24, -64); w.cubicTo(sx * 90, -120, sx * 200, -150, sx * 300, -170)
        steps = [(296, -120), (262, -116), (270, -70), (232, -68), (236, -24), (196, -24), (194, 18), (152, 14), (140, 50), (40, 30)]
        for (px, py) in steps: w.lineTo(sx * px, py)
        w.close(); c.drawPath(w, B)
    c.drawOval(skia.Rect(-44, -86, 44, 120), B)
    c.drawCircle(-6, -118, 34, B)
    bk = skia.Path(); bk.moveTo(-30, -130); bk.lineTo(-74, -116); bk.lineTo(-34, -102); bk.close(); c.drawPath(bk, B)
    c.drawCircle(-14, -124, 6, kit.fp('#FFFFFF'))
    t = skia.Path(); t.moveTo(-40, 104); t.lineTo(-96, 206)
    for i, px in enumerate((-60, -32, 0, 32, 60, 96)): t.lineTo(px, 186 if i % 2 == 0 else 206)
    t.lineTo(40, 104); t.close(); c.drawPath(t, B)
    for sx in (-1, 1):
        c.drawLine(sx * 24, 100, sx * 46, 150, kit.ink(14, '#111111'))
        for d in (-1, 0, 1): c.drawLine(sx * 46, 150, sx * 46 + d * 16, 172, kit.ink(8, '#111111'))
    c.restore()
def reich_flag(c, x0, y0, x1, y1, amp=24, ph=0):
    """The German national flag of 1935-45 (red, white disc, black hooked cross turned 45 degrees), painted on a waving cloth."""
    m = M2._flag_map(wave(x0, x1, y0, amp, ph), wave(x0, x1, y1, amp, ph + .5)); FW, FH = (x1 - x0), (y1 - y0)
    uv = lambda X, Y: (X / FW, Y / FH)
    M2._band(c, m, 0, 1, 0, 1, '#C8102E')
    cx, cy, R = FW * .28, FH * .58, FH * .235
    M2._uvpoly(c, m, [uv(cx + R * math.cos(t * math.pi / 24), cy + R * math.sin(t * math.pi / 24)) for t in range(48)], '#FFFFFF', 4)
    ex, ey = m(.28, .58); eagle(c, ex, ey + 10, R * .00295)
    for i in range(5):
        xx = x0 + FW * (i + .5) / 5; c.drawRect(skia.Rect(xx - FW / 20, y0 - 40, xx + FW / 20, y1 + 40), kit.fp('#000000', 34))
def base():
    s = skia.Surface(W, H); c = s.getCanvas(); c.clear(skia.Color(10, 10, 14)); return s, c
def finish(s, c, n, seam=None):
    a = np.asarray(s.makeImageSnapshot().toarray()).copy()
    if not kit.BGR: a = a[..., [2, 1, 0, 3]].copy()
    a[..., :3] = (a[..., :3] * .74).astype(np.uint8)
    s2, c2 = start(Image.fromarray(a[..., :3].copy()))
    c2.drawRect(skia.Rect(0, 0, W, 470), kit.sp(kit.linear(0, 0, 0, 470, [skia.Color(0, 0, 0, 150), skia.Color(0, 0, 0, 0)])))
    if seam: seam(c2)
    kit.draw_char(c2, 590, 1480, 2.1, kit.make_look(HIT), face=.5, eyes="dot", mouth="shout", brow=.1, brow_tilt=1.0, arms=("down", "salute"))
    kit.draw_char(c2, 1450, 1480, 2.1, kit.make_look(STA), face=-.5, eyes="dot", mouth="smirk", brow=-.4)
    kit.label(c2, "الاتفاق السري", W / 2, 230, 250, '#FFFFFF', font=F, align='center', skew=0, stroke=34, stroke_col='#000000')
    kit.label(c2, "اللي فجّر الحرب", W / 2, 390, 150, '#F2C14E', font=F, align='center', skew=0, stroke=26, stroke_col='#000000')
    b = np.asarray(s2.makeImageSnapshot().toarray()).copy()
    if not kit.BGR: b = b[..., [2, 1, 0, 3]].copy()
    Image.fromarray(b[..., :3].copy()).resize((1280, 720)).save(f'{S}/ww2_flag_{n}.jpg', quality=90)
def torn(c):
    p = skia.Path(); pts = [(1010 + (37 if i % 2 else -37) + (i * 13 % 23), i * 60) for i in range(19)]
    p.moveTo(*pts[0]); [p.lineTo(*q) for q in pts[1:]]
    c.drawPath(p, kit.ink(34, '#05070E')); c.drawPath(p, kit.ink(6, '#F2C14E', 200))
# A: left half one big German flag, right half the allies as waving strips, torn seam
s, c = base(); reich_flag(c, -60, -40, 1060, 1120, 24, 0)
for i, d in enumerate(ALLIES):
    y0 = -30 + i * 228; cloth(c, d, 960, y0, 2000, y0 + 236, 12, i * .9)
finish(s, c, 'A', torn)
def allies_vertical(c, seam_x):
    xs = [seam_x - 60 + i * (1980 - seam_x + 60) / 5 for i in range(6)]
    for i, d in enumerate(["usa", "france", "ussr", "poland", "uk"]):
        a, b = xs[i], xs[i + 1]; sw = b - a
        c.save(); c.clipRect(skia.Rect(a, -10, b, H + 10))
        if d in ("ussr",): fx0, fw = a - 10, sw * 2.2
        else: fx0, fw = a - sw * .3, sw * 1.6
        cloth(c, d, fx0, -60, fx0 + fw, 1140, 10, i * .8, 2.4); c.restore()
        c.drawLine(b, 0, b, H, kit.ink(6, '#05070E'))
def seam_zig(c):
    torn(c)
def seam_straight(c):
    c.drawRect(skia.Rect(990, 0, 1030, H), kit.fp('#05070E')); c.drawRect(skia.Rect(1006, 0, 1014, H), kit.fp('#F2C14E', 210))
def seam_slant(c):
    p = skia.Path(); p.moveTo(1120, -10); p.lineTo(900, H + 10); c.drawPath(p, kit.ink(40, '#05070E')); c.drawPath(p, kit.ink(8, '#F2C14E', 210))
# V1: vertical allied flags + zigzag gold seam
s, c = base(); reich_flag(c, -60, -40, 1060, 1120, 24, 0); allies_vertical(c, 1010); finish(s, c, 'V1', seam_zig)
# V2: vertical allied flags + straight gold seam
s, c = base(); reich_flag(c, -60, -40, 1060, 1120, 24, 0); allies_vertical(c, 1010); finish(s, c, 'V2', seam_straight)
# V3: vertical allied flags + slanted gold seam
s, c = base(); reich_flag(c, -60, -40, 1100, 1120, 24, 0)
c.save(); p = skia.Path(); p.moveTo(1120, -10); p.lineTo(W + 10, -10); p.lineTo(W + 10, H + 10); p.lineTo(900, H + 10); p.close(); c.clipPath(p, doAntiAlias=True); c.drawRect(skia.Rect(0, 0, W, H), kit.fp('#0A0A0E')); allies_vertical(c, 960); c.restore()
finish(s, c, 'V3', seam_slant)
import random
rnd = random.Random(7); crack = []; t = 0.0
while t < 1.0:
    x = 1120 + (900 - 1120) * t; y = -20 + (H + 40) * t
    crack.append((x + rnd.uniform(-46, 46) * (1 if rnd.random() > .25 else .3), y)); t += rnd.uniform(.025, .085)
crack.append((900, H + 20))
def crack_path(close=False):
    p = skia.Path(); p.moveTo(*crack[0]); [p.lineTo(*q) for q in crack[1:]]
    if close: p.lineTo(W + 10, H + 20); p.lineTo(W + 10, -20); p.close()
    return p
def seam_crack(c):
    p = crack_path(); c.drawPath(p, kit.ink(16, '#05070E'))
    for k in range(0, len(crack) - 1, 3):   # a few thin side splinters
        (x0, y0), (x1, y1) = crack[k], crack[k + 1]; mx, my = (x0 + x1) / 2, (y0 + y1) / 2; d = 1 if k % 2 else -1
        c.drawLine(mx, my, mx + d * rnd.uniform(18, 40), my + rnd.uniform(-20, 20), kit.ink(5, '#05070E'))
s, c = base(); reich_flag(c, -60, -40, 1100, 1120, 24, 0)
c.save(); c.clipPath(crack_path(True), doAntiAlias=True); c.drawRect(skia.Rect(0, 0, W, H), kit.fp('#0A0A0E')); allies_vertical(c, 960); c.restore()
finish(s, c, 'V4', seam_crack)
