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

def reich_flag(c, x0, y0, x1, y1, amp=24, ph=0):
    """The German national flag of 1935-45 (red, white disc, black hooked cross turned 45 degrees), painted on a waving cloth."""
    m = M2._flag_map(wave(x0, x1, y0, amp, ph), wave(x0, x1, y1, amp, ph + .5)); FW, FH = (x1 - x0), (y1 - y0)
    uv = lambda X, Y: (X / FW, Y / FH)
    M2._band(c, m, 0, 1, 0, 1, '#C8102E')
    cx, cy, R = FW / 2, FH / 2, FH * .36
    M2._uvpoly(c, m, [uv(cx + R * math.cos(t * math.pi / 24), cy + R * math.sin(t * math.pi / 24)) for t in range(48)], '#FFFFFF', 4)
    a, w = R * .6, R * .19; r = math.radians(45)
    rot = lambda X, Y: (cx + X * math.cos(r) - Y * math.sin(r), cy + X * math.sin(r) + Y * math.cos(r))
    for (ax, ay, bx, by) in ((-a, -w / 2, a, w / 2), (-w / 2, -a, w / 2, a), (-w / 2, -a, a, -a + w), (a - w, -w / 2, a, a), (-a, a - w, w / 2, a), (-a, -a, -a + w, w / 2)):
        M2._uvpoly(c, m, [uv(*rot(ax, ay)), uv(*rot(bx, ay)), uv(*rot(bx, by)), uv(*rot(ax, by))], '#111111', 4)
    for i in range(5):
        xx = x0 + FW * (i + .5) / 5; c.drawRect(skia.Rect(xx - FW / 20, y0 - 40, xx + FW / 20, y1 + 40), kit.fp('#000000', 34))
def base():
    s = skia.Surface(W, H); c = s.getCanvas(); c.clear(skia.Color(10, 10, 14)); return s, c
def finish(s, c, n, seam=None):
    a = np.asarray(s.makeImageSnapshot().toarray()).copy()
    if not kit.BGR: a = a[..., [2, 1, 0, 3]].copy()
    a[..., :3] = (a[..., :3] * .62).astype(np.uint8); atmos.grade(a, "vintage", 0)
    s2, c2 = start(Image.fromarray(a[..., :3].copy()))
    c2.drawRect(skia.Rect(0, 0, W, 470), kit.sp(kit.linear(0, 0, 0, 470, [skia.Color(0, 0, 0, 150), skia.Color(0, 0, 0, 0)])))
    if seam: seam(c2)
    kit.draw_char(c2, 470, 1480, 2.1, kit.make_look(HIT), face=.5, eyes="dot", mouth="shout", brow=.1, brow_tilt=1.0, arms=("down", "salute"))
    kit.draw_char(c2, 1450, 1480, 2.1, kit.make_look(STA), face=-.5, eyes="dot", mouth="smirk", brow=-.4)
    kit.label(c2, "الاتفاق السري", W / 2, 230, 250, RED, font=F, align='center', skew=0, stroke=16, stroke_col='#05070E')
    kit.label(c2, "اللي فجّر الحرب", W / 2, 390, 150, '#FFFFFF', font=F, align='center', skew=0, stroke=12, stroke_col='#05070E')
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
# B: German flag behind Hitler, the allies fanned out behind Stalin
s, c = base(); cloth(c, "germany_old", -80, -20, 1000, 1100, 26, 0)
for i, d in enumerate(ALLIES):
    c.save(); c.translate(1450, 1150); c.rotate(-58 + i * 29); cloth(c, d, -300, -1250, 300, -650, 14, i, 1.6); c.restore()
finish(s, c, 'B')
# C: German flag behind Hitler, the allies as a tilted collage of flags behind Stalin
s, c = base(); cloth(c, "germany_old", -60, -30, 1000, 1110, 24, 0)
for (d, x, y, r) in (("usa", 1480, 160, -6), ("uk", 1110, 300, 5), ("france", 1820, 420, 7), ("poland", 1150, 760, -8), ("ussr", 1560, 640, -3)):
    c.save(); c.translate(x, y); c.rotate(r); c.drawRect(skia.Rect(-262, -172, 272, 182), kit.fp('#000000', 110)); cloth(c, d, -260, -170, 260, 170, 10, x * .01, 1.6); c.restore()
finish(s, c, 'C', lambda c2: None)
from PIL import ImageDraw, ImageFont
fnt = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 34)
o = Image.new('RGB', (1280, 1080))
for i, n in enumerate("ABC"):
    im = Image.open(f'{S}/ww2_flag_{n}.jpg').resize((640, 360)); o.paste(im, ((i % 2) * 640, (i // 2) * 360))
    ImageDraw.Draw(o).text(((i % 2) * 640 + 12, (i // 2) * 360 + 8), "أبج"[i] if False else str(i + 1), fill=(255, 255, 0), font=fnt, stroke_width=3, stroke_fill=(0, 0, 0))
o.crop((0, 0, 1280, 720)).save(f'{S}/ww2_flag_opts.jpg', quality=88)
