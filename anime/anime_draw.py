"""Anime-style bust renderer (test). Units: head centre at (0,0), head half-width ~100."""
import paths as PA
import math, random, skia

def C(h, a=255):
    h = h.lstrip('#'); return skia.Color(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)

def fill(c, p, col, aa=True):
    c.drawPath(p, skia.Paint(Color=col if not isinstance(col, str) else C(col), AntiAlias=aa))

def stroke(c, p, col, w, cap=skia.Paint.kRound_Cap):
    c.drawPath(p, skia.Paint(Color=col if not isinstance(col, str) else C(col), AntiAlias=True, Style=skia.Paint.kStroke_Style,
                             StrokeWidth=w, StrokeCap=cap, StrokeJoin=skia.Paint.kRound_Join))

def path(cmds):
    p = skia.Path()
    for cmd in cmds:
        op, *a = cmd
        if op == 'M': p.moveTo(*a)
        elif op == 'L': p.lineTo(*a)
        elif op == 'Q': p.quadTo(*a)
        elif op == 'C': p.cubicTo(*a)
        elif op == 'Z': p.close()
    return p

LINE = '#2B1D1F'

CHARS = {
    "minato": dict(sex="m", hair="#1C2030", hair_hi="#3C4560", eyes="#3E4C66", skin="#F4D6C2", skin_sh="#DDB09A",
                   style="messy", coat="#2A2D36", coat_sh="#1A1C22", shirt="#3B3F4A", tie=None, burn=True, brow_angle=8),
    "hayate": dict(sex="m", hair="#1C2030", hair_hi="#3C4560", eyes="#4A5874", skin="#F4D6C2", skin_sh="#DDB09A",
                   style="part_right", coat="#2E3A52", coat_sh="#1E273A", shirt="#F2F2F5", tie="#6A2A3A", burn=False, brow_angle=2),
    "akari": dict(sex="f", hair="#5A3A2E", hair_hi="#8A5E48", eyes="#7A4A2E", skin="#F8DDCC", skin_sh="#E6B8A2",
                  style="long", coat="#E8DCCB", coat_sh="#C9B8A0", shirt="#FFFFFF", tie=None, burn=False, brow_angle=-2, lips="#D9867E"),
    "soma": dict(sex="m", hair="#4A4A50", hair_hi="#8A8A92", eyes="#4A4036", skin="#EACAB4", skin_sh="#CDA088", style="crop", coat="#8C7E64",
                 coat_sh="#6E624C", shirt="#D8D4C8", tie="#3A4A5A", stubble=True, bags=True, jaw="square", brow_angle=-3, age=True),
    "inukai": dict(sex="m", hair="#2A2422", hair_hi="#5A4E48", eyes="#6A5A2A", skin="#E8C4A8", skin_sh="#C89A80", style="slick", coat="#E6E2DA",
                   coat_sh="#BEB8AC", shirt="#5A2A6A", tie=None, scar=True, jaw="square", brow_angle=6, chain=True),
    "himuro": dict(sex="m", hair="#B8C0CC", hair_hi="#EEF2F8", eyes="#7A9AB0", skin="#F2DCCE", skin_sh="#D6B4A2", style="side_long", coat="#16181E",
                   coat_sh="#0C0D11", shirt="#22252C", tie="#9AA4B0", brow_angle=4),
    "nurse": dict(sex="f", hair="#2E2A2C", hair_hi="#5A5458", eyes="#4A3A34", skin="#F6DACA", skin_sh="#E2B49E", style="bun", coat="#EAF2F6",
                  coat_sh="#C6D6E0", shirt="#FFFFFF", tie=None, brow_angle=-1, lips="#D88A80", cap=True),
    "doctor": dict(sex="m", hair="#3A3A40", hair_hi="#7A7A84", eyes="#3A3A40", skin="#EECCB6", skin_sh="#D0A48C", style="part_right", coat="#F4F5F6",
                   coat_sh="#CBD0D6", shirt="#5E7A96", tie="#2C3E58", brow_angle=0, glasses=True, age=True),
    "shizue": dict(sex="f", hair="#3A3436", hair_hi="#6A6264", eyes="#4A3A30", skin="#F0D2BE", skin_sh="#D6A890",
                   style="bun", coat="#6E7B6A", coat_sh="#525C4F", shirt="#EDE6DA", tie=None, burn=False, brow_angle=-4, age=True, lips="#C98878"),
    # 早瀬 澪 Hayase Mio: childhood friend, runs the little cafe. Chin-length bob, warm chestnut hair, green eyes.
    "mio": dict(sex="f", hair="#6A3428", hair_hi="#A0604A", eyes="#3E7A5E", skin="#F8DECE", skin_sh="#E6B8A2", style="bob",
                coat="#C98A5A", coat_sh="#A86E44", shirt="#F4EEE2", tie=None, brow_angle=-3, lips="#DA8A80"),
    # 鷹宮 剛三 Takamiya Gozo: 64, owner of the shipping company. Silver hair combed back, hard square face, calm and frightening.
    "takamiya": dict(sex="m", hair="#8E9098", hair_hi="#D6D8DE", eyes="#2C2A2C", skin="#EAC8B0", skin_sh="#C99C84", style="slick",
                     coat="#26262C", coat_sh="#16161A", shirt="#E8E4DC", tie="#7A1E2A", jaw="square", brow_angle=9, age=True, bags=True),
    # ZANKYO 残響 — 蓮 Ren, 19: messy black hair, grey eyes, three claw scars on the cheek, hard and quiet
    "ren": dict(sex="m", hair="#121216", hair_hi="#34363E", eyes="#7C8088", skin="#EECBB2", skin_sh="#D2A48A", style="messy", wild=True, hq=True,
                coat="#26262A", coat_sh="#16161A", shirt="#46464C", tie=None, scar="claw", brow_angle=7),
    # エレナ Elena, 18: long silver hair with a side braid, blue eyes, a small scar on the cheek
    "elena": dict(sex="f", hair="#C2C6D0", hair_hi="#F2F4F8", eyes="#3E78C0", skin="#F6DCCC", skin_sh="#E2B8A4", style="long", braid=True, hq=True,
                  coat="#5A1E26", coat_sh="#3E1218", shirt="#E6E0D6", tie=None, scar="nick", brow_angle=-1, lips="#D88A84"),
}

# passers-by / extras: a few looks to fill streets, offices, the hospital and the station
_EXTRA = [("m", "#2A2420", "#5A4A40", "crop", "#5A6470", "#F0D0BA"), ("m", "#1A1A20", "#40404A", "part_right", "#3A4A3A", "#E8C8B0"),
          ("m", "#5A4232", "#8A6A54", "messy", "#7A6A58", "#F2D4C0"), ("m", "#3A3A3E", "#8A8A90", "slick", "#2E3440", "#E6C4AC"),
          ("f", "#2A2226", "#5A4A50", "long", "#A86A6A", "#F6DACA"), ("f", "#6A4A2A", "#9A7A52", "bob", "#5A7A9A", "#F8DECE"),
          ("f", "#1E1A1E", "#4A4450", "bun", "#6A5A7A", "#F2D4C2"), ("f", "#8A6A4A", "#BA9A72", "side_long", "#7A8A5A", "#F6DCCC")]
for _i, (_sx, _h, _hh, _st, _co, _sk) in enumerate(_EXTRA):
    CHARS[f"extra{_i + 1}"] = dict(sex=_sx, hair=_h, hair_hi=_hh, eyes="#3A3430", skin=_sk, skin_sh="#D6A890", style=_st, coat=_co, coat_sh=_co,
                                   shirt="#E8E6E0", tie=None, brow_angle=0, extra=True, age=_st == "slick")

def face_path(sex):
    w = 92 if sex == "m" else 88
    chin = 148 if sex == "m" else 140
    jaw = 62 if sex == "m" else 52
    return path([('M', -w, -40), ('C', -w - 2, 25, -w + 10, 80, -jaw, 118), ('Q', -18, chin - 4, 0, chin), ('Q', 18, chin - 4, jaw, 118),
                 ('C', w - 10, 80, w + 2, 25, w, -40), ('C', w, -125, -w, -125, -w, -40), ('Z',)])

def union(paths):
    out = paths[0]
    for p in paths[1:]:
        r = skia.Op(out, p, skia.PathOp.kUnion_PathOp)
        if r is not None: out = r
    return out

def draw_body(c, ch, t):
    sex = ch["sex"]; k = 1.0 if sex == "m" else .84
    breath = math.sin(t * 2.1) * 2.0
    c.save(); c.translate(0, breath - 18)
    neck = path([('M', -28, 95), ('L', -30, 220), ('L', 30, 220), ('L', 28, 95), ('Z',)])
    fill(c, neck, ch["skin"])
    fill(c, path([('M', -30, 110), ('Q', 0, 165, 30, 110), ('L', 30, 180), ('Q', 0, 192, -30, 180), ('Z',)]), ch["skin_sh"])
    stroke(c, path([('M', -28, 112), ('L', -30, 205)]), LINE, 4); stroke(c, path([('M', 28, 112), ('L', 30, 205)]), LINE, 4)
    S = 185 * k
    torso = path([('M', -36, 192), ('C', -80 * k, 196, -S + 25, 215, -S, 262), ('C', -S - 18, 300, -S - 20, 420, -S - 24, 560),
                  ('L', S + 24, 560), ('C', S + 20, 420, S + 18, 300, S, 262), ('C', S - 25, 215, 80 * k, 196, 36, 192), ('Z',)])
    fill(c, torso, ch["coat"])
    shirt = path([('M', -40, 192), ('L', 0, 300), ('L', 40, 192), ('Q', 0, 210, -40, 192), ('Z',)])
    fill(c, shirt, ch["shirt"]); stroke(c, shirt, C(LINE, 120), 2)
    if ch.get("tie"):
        knot = path([('M', -12, 200), ('L', 12, 200), ('L', 9, 216), ('L', -9, 216), ('Z',)])
        tie = path([('M', -9, 214), ('L', 9, 214), ('L', 16, 290), ('L', 0, 310), ('L', -16, 290), ('Z',)])
        fill(c, tie, ch["tie"]); stroke(c, tie, LINE, 3); fill(c, knot, ch["tie"]); stroke(c, knot, LINE, 3)
    for s_ in (-1, 1):
        lap = path([('M', 40 * s_, 192), ('C', 62 * s_, 200, 84 * s_, 214, 96 * s_, 236), ('L', 58 * s_, 266), ('L', 0, 330), ('Z',)])
        fill(c, lap, ch["coat_sh"]); stroke(c, lap, LINE, 3.5)
    if ch.get("chain"):
        for k in range(15):
            a_ = math.pi * (.15 + .7 * k / 14); c.drawCircle(math.cos(a_) * 34, 200 + math.sin(a_) * 62, 4.2, skia.Paint(Color=C('#E8C25A'), AntiAlias=True))
    c.save(); c.clipPath(torso, doAntiAlias=True)
    fill(c, path([('M', 70, 330), ('C', 120, 300, S - 10, 290, S + 30, 300), ('L', S + 30, 560), ('L', 110, 560), ('Z',)]), skia.Color(0, 0, 0, 55))
    stroke(c, path([('M', -S + 30, 330), ('Q', -S + 50, 420, -S + 40, 540)]), C(LINE, 90), 3)
    stroke(c, path([('M', S - 30, 330), ('Q', S - 50, 420, S - 40, 540)]), C(LINE, 90), 3)
    c.restore()
    stroke(c, torso, LINE, 5)
    c.restore()

def draw_hair_back(c, ch, t):
    st = ch["style"]; col = ch["hair"]
    if st == "long":
        sway = math.sin(t * 1.3) * 4
        p = path([('M', -108, -60), ('C', -150, 60, -165 + sway, 230, -150 + sway, 380), ('Q', -75, 400, 0, 380), ('Q', 75, 400, 150 + sway, 380),
                  ('C', 165 + sway, 230, 150, 60, 108, -60), ('Z',)])
        fill(c, p, C(col)); fill(c, p, skia.Color(0, 0, 0, 60)); stroke(c, p, LINE, 4.5)
    elif st == "bob":
        p = path([('M', -112, -60), ('C', -138, 20, -134, 90, -122, 130), ('Q', 0, 150, 122, 130), ('C', 134, 90, 138, 20, 112, -60), ('Z',)])
        fill(c, p, C(col)); fill(c, p, skia.Color(0, 0, 0, 70)); stroke(c, p, LINE, 4.5)
    elif st == "bun":
        bun = skia.Path(); bun.addCircle(0, -158, 44); fill(c, bun, col); stroke(c, bun, LINE, 4)
        stroke(c, path([('M', -30, -150), ('Q', 0, -130, 30, -150)]), C(LINE, 150), 2.5)

def draw_head_back(c, ch, t):
    """The head seen from behind: ears, nape, and the hair covering the back of the skull (long hair falls over the back)."""
    st = ch["style"]; sway = math.sin(t * 1.6) * 3; skin = ch["skin"]; fem = ch["sex"] == "f"
    for s in (-1, 1):
        ear = path([('M', 90 * s, 0), ('C', 112 * s, -6, 116 * s, 40, 88 * s, 58), ('Z',)]); fill(c, ear, skin); stroke(c, ear, LINE, 3.5)
    fp = face_path(ch["sex"]); fill(c, fp, skin); fill(c, fp, C(ch["skin_sh"], 150)); stroke(c, fp, LINE, 4)
    if st == "long":
        p = path([('M', -112, -40), ('C', -150, 60, -165 + sway, 230, -150 + sway, 380), ('L', -120 + sway, 350), ('L', -96 + sway, 392), ('L', -60 + sway, 356),
                  ('L', -30 + sway, 398), ('L', 0, 360), ('L', 30 + sway, 398), ('L', 60 + sway, 356), ('L', 96 + sway, 392), ('L', 120 + sway, 350), ('L', 150 + sway, 380),
                  ('C', 165 + sway, 230, 150, 60, 112, -40), ('C', 128, -130, 70, -190, 0, -190), ('C', -70, -190, -128, -130, -112, -40), ('Z',)])
    elif st == "bob":
        p = path([('M', -124, 130), ('C', -136, 60, -132, 0, -118, -40), ('C', -128, -130, -96, -192, 0, -194), ('C', 96, -192, 128, -130, 118, -40),
                  ('C', 132, 0, 136, 60, 124, 130), ('Q', 60, 146, 0, 140), ('Q', -60, 146, -124, 130), ('Z',)])
    elif st == "bun":       # pulled up: tight over the skull, short at the nape, the bun on the back of the head
        p = path([('M', -66, 92), ('C', -90, 60, -96, 20, -98, -20), ('C', -128, -100, -96, -192, 0, -194), ('C', 96, -192, 128, -100, 98, -20),
                  ('C', 96, 20, 90, 60, 66, 92), ('Q', 0, 70, -66, 92), ('Z',)])
    else:
        nape = {"messy": 128, "part_right": 116, "side_long": 140, "crop": 96, "slick": 104}.get(st, 116)
        p = path([('M', -70, nape - 14), ('C', -92, 70, -96, 20, -98, -20), ('C', -128, -100, -96, -192, 0, -194), ('C', 96, -192, 128, -100, 98, -20),
                  ('C', 96, 20, 92, 70, 70, nape - 14), ('Q', 36, nape + 8, 0, nape), ('Q', -36, nape + 8, -70, nape - 14), ('Z',)])
        if st in ("messy", "side_long"):
            L = [p] + [blade(x, nape - 40, x * 1.15 + sway * .5, nape + 30, 20) for x in (-56, -20, 16, 52)] + [blade(-100, -90, -150, -50, 18), blade(100, -90, 150, -50, 18)]
            p = union(L)
    b = p.getBounds()
    c.drawPath(p, skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, b.top()), (0, b.bottom())], [C(ch["hair_hi"]), C(ch["hair"]), C(ch["hair"])], [0, .3, 1]), AntiAlias=True))
    c.save(); c.clipPath(p, doAntiAlias=True)
    ring = path([('M', -96, -122), ('Q', 0, -160, 96, -122), ('Q', 0, -140, -96, -108), ('Z',)]); fill(c, ring, C('#FFFFFF', 60))
    for x in (-70, -35, 0, 35, 70): stroke(c, path([('M', x * .4, -186), ('Q', x * 1.1, -60, x * 1.05, b.bottom() - 30)]), C(LINE, 70), 2)       # strands from the crown
    if ch.get("hq"):
        rr = random.Random(5)
        for k in range(26):
            x = rr.uniform(-110, 110); stroke(c, path([('M', x * .35, -184), ('Q', x * 1.12, -40, x * 1.08 + rr.uniform(-8, 8), b.bottom() - rr.uniform(10, 60))]), C(LINE if k % 2 else ch["hair_hi"], 45), 1.1)
        c.drawRect(b, skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, b.top()), (0, b.bottom())], [C('#000000', 0), C('#000000', 0), C('#000000', 110)], [0, .5, 1])))
    if ch.get("age"):
        for x in (-50, -15, 25, 60): stroke(c, path([('M', x * .4, -186), ('Q', x * 1.1, -80, x * 1.1, 20)]), C('#A8A2A4', 200), 2.2)
    c.restore(); stroke(c, p, LINE, 4.2)
    if ch.get("braid"):      # the braid wraps from the temple to the back of the head, tied with a black ribbon
        draw_braid(c, ch, [(-118, -60), (-80, -112), (-30, -130), (20, -126)], 20)
        for sd in (-1, 1):
            rb = path([('M', 24, -126), ('Q', 24 + 40 * sd, -150, 24 + 54 * sd, -116), ('Q', 24 + 30 * sd, -110, 24, -126), ('Z',)]); fill(c, rb, '#16161A'); stroke(c, rb, LINE, 2.5)
        stroke(c, path([('M', 24, -124), ('Q', 30, -60, 40, 10)]), C('#16161A'), 7); stroke(c, path([('M', 24, -124), ('Q', 10, -50, 12, 20)]), C('#16161A'), 6)
    if st == "bun":
        bun = skia.Path(); bun.addCircle(0, -118, 54); fill(c, bun, ch["hair"]); stroke(c, bun, LINE, 4)
        for a_ in (-30, 10): stroke(c, path([('M', -40, -130 + a_ * .3), ('Q', 0, -100 + a_, 40, -130 + a_ * .3)]), C(LINE, 120), 2.5)
    if ch.get("bandage"):
        band = path([('M', -112, -70), ('Q', 0, -100, 112, -70), ('L', 112, -40), ('Q', 0, -70, -112, -40), ('Z',)]); fill(c, band, '#F4F4F0'); stroke(c, band, LINE, 3.5)
    if ch.get("cap"):
        cp = path([('M', -70, -170), ('Q', 0, -200, 70, -170), ('L', 60, -130), ('Q', 0, -150, -60, -130), ('Z',)]); fill(c, cp, '#FFFFFF'); stroke(c, cp, LINE, 3.5)

def blade(rx, ry, tx, ty, w, curl=0.0):
    """A curved, pointed hair lock: wide root hidden inside the hair mass, sharp tip."""
    mx, my = (rx + tx) / 2, (ry + ty) / 2
    return path([('M', rx - w, ry), ('Q', mx - w * .55 + curl, my, tx, ty), ('Q', mx + w * .55 + curl, my, rx + w, ry), ('Z',)])

def hair_shapes(ch, t):
    st = ch["style"]; sway = math.sin(t * 1.6) * 3
    cap = path([('M', -112, -15), ('C', -128, -125, -72, -182, 0, -184), ('C', 72, -182, 128, -125, 112, -15),
                ('C', 100, -60, 60, -88, 0, -90), ('C', -60, -88, -100, -60, -112, -15), ('Z',)])
    L = [cap]; strands = []
    def add(rx, ry, tx, ty, w, curl=0.0, sw=1.0):
        L.append(blade(rx, ry, tx + sway * sw, ty, w, curl)); strands.append((rx, ry, tx + sway * sw, ty, curl))
    if st == "messy":
        for a in [(-96, -60, -116, 45, 24, -8), (-72, -84, -84, 8, 26, 6), (-44, -92, -52, 14, 24, -4), (-14, -96, -8, 2, 24, 4),
                  (16, -95, 26, 12, 22, -6), (46, -90, 60, 8, 24, 6), (76, -76, 98, 30, 22, -4), (100, -50, 118, 66, 16, 4), (-106, -30, -122, 78, 14, 0)]:
            add(*a)
        for a in ([(-40, -160, -66, -194, 18, 4), (40, -158, 70, -186, 16, 6)] if not ch.get("wild") else []):
            add(*a, sw=.2)
        if ch.get("wild"):      # untamed: extra locks flaring out at the crown, the temples and over the brow
            for a in [(-116, 0, -138, 74, 16, 6), (116, 4, 138, 78, 15, -6), (-84, -70, -104, 50, 16, 8), (90, -66, 108, 46, 15, -8),
                      (-56, -88, -76, 30, 14, 6), (24, -94, 36, 26, 13, -4), (-4, -96, -20, 34, 12, 4), (112, -40, 134, 30, 14, -4), (-112, -44, -136, 26, 14, 4)]:
                add(*a, sw=.6)
    elif st == "part_right":
        for a in [(34, -100, -54, -8, 56, 14), (-20, -96, -96, 16, 46, 10), (-72, -78, -114, 52, 26, 4), (52, -94, 72, -18, 22, -4),
                  (78, -80, 102, 14, 20, -4), (100, -50, 114, 54, 14, 0), (-104, -36, -118, 66, 13, 0)]:
            add(*a, sw=.4)
    elif st == "long":
        for a in [(-78, -84, -70, 10, 30, -6), (-40, -94, -30, 18, 30, 4), (0, -98, 8, 12, 28, -4), (38, -94, 46, 18, 28, 6), (76, -82, 80, 8, 28, -4)]:
            add(*a, sw=.5)
        if ch.get("hq"):     # finer locks between the main ones, and wisps framing the face
            for a in [(-60, -90, -52, 22, 14, 4), (-20, -96, -12, 28, 13, -3), (20, -96, 26, 26, 13, 4), (58, -90, 64, 24, 14, -4),
                      (-94, -66, -98, 64, 12, 6), (94, -66, 100, 60, 12, -6), (-8, -98, -2, 40, 9, 2)]:
                add(*a, sw=.5)
        for s_ in (-1, 1):
            side = path([('M', 96 * s_, -80), ('C', 128 * s_, 20, 120 * s_ + sway, 160, 104 * s_ + sway, 262), ('L', 86 * s_ + sway, 240),
                         ('C', 96 * s_, 130, 98 * s_, 30, 70 * s_, -70), ('Z',)])
            L.append(side)
    elif st == "bun":
        for a in [(-60, -86, -100, -18, 42, 10), (-10, -96, -64, -46, 48, 6), (40, -94, 90, -26, 44, -8), (96, -52, 106, 14, 14, 0), (-100, -48, -108, 12, 13, 0)]:
            add(*a, sw=0)
    elif st == "slick":   # combed back, high hairline, two loose strands
        L[0] = path([('M', -112, -15), ('C', -128, -125, -72, -186, 0, -188), ('C', 72, -186, 128, -125, 112, -15),
                     ('C', 104, -80, 70, -112, 0, -114), ('C', -70, -112, -104, -80, -112, -15), ('Z',)])
        for a in [(-20, -110, -34, -40, 10, 6), (10, -112, 4, -56, 8, -4)]: add(*a, sw=.6)
        for k in range(-4, 5): strands.append((k * 22, -112, k * 30, -176, 0))
    elif st == "side_long":   # a long fringe over one eye
        for a in [(-70, -88, -104, 30, 26, 6), (30, -100, 10, 66, 70, -16), (80, -84, 96, 70, 26, -6), (104, -50, 118, 96, 16, 0), (-104, -40, -118, 86, 14, 0)]:
            add(*a, sw=.5)
    elif st == "bob":    # chin length, a blunt fringe cut just above the brows, the ends curling in under the jaw
        L.append(path([('M', -106, -72), ('C', -60, -104, 60, -104, 106, -72), ('L', 102, -12), ('L', 74, -4), ('L', 64, -20), ('L', 38, -2), ('L', 26, -18),
                       ('L', 0, 0), ('L', -12, -18), ('L', -40, -2), ('L', -52, -20), ('L', -78, -4), ('L', -102, -12), ('Z',)]))
        for x_ in (-64, -26, 14, 52): strands.append((x_, -96, x_ + 4, -6, 0))
        for s_ in (-1, 1):
            L.append(path([('M', 100 * s_, -96), ('C', 136 * s_, -10, 134 * s_, 70, 126 * s_ + sway * .4, 122), ('Q', 114 * s_, 136, 90 * s_, 128),
                           ('L', 98 * s_, 108), ('C', 102 * s_, 40, 98 * s_, 0, 80 * s_, -60), ('Z',)]))
            strands.append((110 * s_, -40, 118 * s_, 110, 0))
    elif st == "crop":   # short, a bit messy, greying
        for a in [(-80, -84, -96, -18, 22, 4), (-44, -96, -50, -34, 22, -4), (-8, -100, -2, -40, 22, 4), (30, -98, 40, -36, 22, -4),
                  (66, -88, 86, -26, 20, 4), (98, -58, 112, 10, 14, 0), (-102, -46, -114, 10, 13, 0)]:
            add(*a, sw=.2)
    return union(L), strands

def _hair_hq(c, ch, shape, strands, t, crown=-150):
    """Hand-drawn hair detail (inside the hair clip): fine strands between the locks, darker tips and roots,
    a broken sheen band across the crown and soft occlusion where locks overlap."""
    b = shape.getBounds(); dark = _hex_mix(ch["hair"], '#000000', .45); hi = ch["hair_hi"]
    c.drawRect(b, skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, b.top()), (0, b.bottom())], [C(dark, 0), C(dark, 0), C(dark, 150)], [0, .55, 1])))
    rr = random.Random(zlib_crc(ch.get("hair", "")))
    la = 55 if sum(int(ch['hair'][i:i + 2], 16) for i in (1, 3, 5)) < 360 else 32      # lighter lines on light hair
    for rx, ry, tx, ty, curl in strands:                                   # fine strands following each lock
        for k in range(3):
            o = (k - 1) * 6 + rr.uniform(-2, 2); u = rr.uniform(.55, .85)
            stroke(c, path([('M', rx + o, ry - 6), ('Q', (rx + tx) / 2 + curl + o * .6, (ry + ty) / 2, rx + (tx - rx) * u + o * .3, ry + (ty - ry) * u)]), C(LINE, la), 1.1)
            stroke(c, path([('M', rx + o + 3, ry), ('Q', (rx + tx) / 2 + curl + o * .5 + 3, (ry + ty) / 2, rx + (tx - rx) * u * .8 + o * .3, ry + (ty - ry) * u * .8)]), C(hi, 60), 1.0)
    band = [('M', -118, -86)]                                             # the sheen: a soft band with a ragged lower edge
    for k in range(13): band.append(('Q', -104 + k * 18, -122 - 8 * math.sin(k * .7), -110 + k * 18 + 9, -112 + (14 if k % 2 else -2) + rr.uniform(-4, 4)))
    band += [('L', 120, -96), ('Q', 20, -150, -118, -110), ('Z',)]
    bp_ = path(band)
    c.drawPath(bp_, skia.Paint(Color=C('#FFFFFF', 70), AntiAlias=True, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 3)))
    c.save(); c.clipPath(bp_, doAntiAlias=True)
    for k in range(18):
        x = -110 + k * 13 + rr.uniform(-3, 3); stroke(c, path([('M', x, -150), ('Q', x + 2, -120, x - 2, -92)]), C('#FFFFFF', 70), 1.2)
    c.restore()
    for rx, ry, tx, ty, curl in strands[:12]:                              # occlusion at the roots of overlapping locks
        g = skia.Path(); g.addCircle(rx, ry + 14, 14); c.drawPath(g, skia.Paint(Color=C(dark, 70), AntiAlias=True, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 7)))

def zlib_crc(sv):
    import zlib
    return zlib.crc32(sv.encode())

def draw_hair_front(c, ch, t):
    shape, strands = hair_shapes(ch, t)
    b = shape.getBounds()
    sh = skia.GradientShader.MakeLinear([(0, b.top()), (0, b.bottom())], [C(ch["hair_hi"]), C(ch["hair"]), C(ch["hair"])], [0, .35, 1])
    c.drawPath(shape, skia.Paint(Shader=sh, AntiAlias=True))
    c.save(); c.clipPath(shape, doAntiAlias=True)
    # angel ring highlight
    ring = path([('M', -96, -112), ('Q', -40, -142, 10, -134), ('Q', 60, -140, 98, -108), ('Q', 60, -124, 10, -118), ('Q', -40, -126, -96, -100), ('Z',)])
    fill(c, ring, C('#FFFFFF', 70))
    # inner strand lines
    for rx, ry, tx, ty, curl in strands:
        stroke(c, path([('M', rx, ry - 10), ('Q', (rx + tx) / 2 + curl, (ry + ty) / 2, tx + (rx - tx) * .25, ty + (ry - ty) * .25)]), C(LINE, 110), 2)
    if ch.get("hq"): _hair_hq(c, ch, shape, strands, t)
    c.restore()
    stroke(c, shape, LINE, 4.2)
    if ch.get("age"):
        c.save(); c.clipPath(shape, doAntiAlias=True)
        for x in (-50, -20, 30, 60): stroke(c, path([('M', x, -170), ('Q', x - 15, -120, x - 28, -60)]), C('#A8A2A4', 210), 2.2)
        c.restore()
    if ch.get("braid"): draw_braid(c, ch, [(36, -178), (80, -152), (108, -100), (118, -44), (116, 10)], 15)

def draw_braid(c, ch, pts, w=22):
    """A three-strand braid along a polyline: overlapping lobes, alternating sides."""
    seg = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        for k in range(3): seg.append((x0 + (x1 - x0) * k / 3, y0 + (y1 - y0) * k / 3, math.atan2(y1 - y0, x1 - x0)))
    for i, (x, y, a) in enumerate(seg):
        side = 1 if i % 2 else -1; nx, ny = -math.sin(a) * side * w * .35, math.cos(a) * side * w * .35
        c.save(); c.translate(x + nx, y + ny); c.rotate(math.degrees(a) + 35 * side)
        lobe = path([('M', -w, 0), ('C', -w * .7, -w * .75, w * .5, -w * .7, w, 0), ('C', w * .5, w * .6, -w * .7, w * .55, -w, 0), ('Z',)])
        c.drawPath(lobe, skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, -w * .6), (0, w * .6)], [C(ch["hair_hi"]), C(ch["hair"]), C(_hex_mix(ch["hair"], '#000000', .35))]), AntiAlias=True))
        for k in (-.3, 0, .3): stroke(c, path([('M', -w * .8, k * w * .5), ('Q', 0, k * w * .5 - w * .25, w * .8, k * w * .4)]), C(LINE, 70), 1)
        stroke(c, lobe, LINE, 2.2); c.restore()

# ---------------------------------------------------------------- expressions
EXPR = {
    "neutral": dict(brow=(0, 0), open=1.0, mouth="line"),
    "determined": dict(brow=(11, -5), open=.82, mouth="line", pupil=.9),
    "think":   dict(brow=(-5, 3), open=.78, mouth="flat", look=(7, -3)),
    "soft":    dict(brow=(4, 2), open=.85, mouth="flat"),
    "tired":   dict(brow=(-2, 4), open=.55, mouth="flat"),
    "sad":     dict(brow=(-13, 6), open=.72, mouth="frown", look=(0, 4)),
    "cry":     dict(brow=(-15, 8), open=.62, mouth="wavy", tears=True, blush=True, shine=True, look=(0, 3)),
    "sob":     dict(brow=(-16, 10), squeeze=True, mouth="sob", tears=True, blush=True),
    "shock":   dict(brow=(-18, -16), open=1.28, pupil=.5, mouth="o", gloom=True),
    "angry":   dict(brow=(15, -8), open=.72, mouth="grit", pupil=.85),
    "shout":   dict(brow=(13, -6), open=.95, mouth="shout", pupil=.8),
    "smile":   dict(brow=(2, 0), open=.92, mouth="smile"),
    "happy":   dict(brow=(-5, -4), happy=True, mouth="smile_open", blush=True),
    "smirk":   dict(brow=(8, -6), open=.62, mouth="smirk"),
    "grin":    dict(brow=(10, -8), open=.55, mouth="grin", pupil=.7),
    "pain":    dict(brow=(-13, 10), squeeze=True, mouth="grit_open"),
    "cold":    dict(brow=(5, 0), open=.56, mouth="line", pupil=.8),
    "worried": dict(brow=(-12, 2), open=.9, mouth="flat"),
}


# ---------------------------------------------------------------- eye saccades / Japanese visemes
import zlib as _zl
def _r01(*a):
    return (_zl.crc32(repr(a).encode()) & 0xffffff) / 0xffffff

def saccade(t, seed, amp=1.0):
    """Small quick gaze jumps (held 0.6-1.7 s, 50 ms moves); about half the time back at the centre."""
    P = 1.1; k = math.floor(t / P)
    def tgt(i):
        if _r01(seed, i, 0) < .45: return (0.0, 0.0)
        return ((_r01(seed, i, 1) - .5) * 12 * amp, (_r01(seed, i, 2) - .5) * 6 * amp)
    sw = k * P + _r01(seed, k, 3) * .6
    if t < sw: a, b, u = tgt(k - 2), tgt(k - 1), 1.0
    else: a, b, u = tgt(k - 1), tgt(k), min(1.0, (t - sw) / .05)
    return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)

_KV = {}
for _v, _cs in (("a", "あかさたなはまやらわがざだばぱぁアカサタナハマヤラワガザダバパァ"), ("i", "いきしちにひみりぎじぢびぴぃイキシチニヒミリギジヂビピィ"),
                ("u", "うくすつぬふむゆるぐずづぶぷぅっウクスツヌフムユルグズヅブプゥッヴ"), ("e", "えけせてねへめれげぜでべぺぇエケセテネヘメレゲゼデベペェ"),
                ("o", "おこそとのほもよろをごぞどぼぽぉオコソトノホモヨロヲゴゾドボポォ"), ("n", "んン")):
    for _c in _cs: _KV[_c] = _v
_SMALL = {"ゃ": "a", "ゅ": "u", "ょ": "o", "ャ": "a", "ュ": "u", "ョ": "o"}

def vowels(text):
    """Japanese (or Latin) text -> a mora-by-mora vowel string for the mouth: a i u e o n ('-' = closed pause)."""
    out = []
    for ch in text or "":
        if ch in _KV: out.append(_KV[ch])
        elif ch in _SMALL and out: out[-1] = _SMALL[ch]
        elif ch == "ー" and out: out.append(out[-1])
        elif "\u4e00" <= ch <= "\u9fff":                 # kanji: two morae, vowels picked from the character
            h = _zl.crc32(ch.encode()); out += ["aiueo"[h % 5], "aiueon"[(h >> 4) % 6]]
        elif ch.lower() in "aeiou": out.append(ch.lower())
        elif ch in "…、。！？!?,.": out += ["-", "-"]
        elif ch.isalpha() and out and out[-1] not in "-n" and _r01(ch, len(out)) < .25: out.append("n")
    return "".join(out) or "a"

def draw_eye(c, x, y, ch, side, blink, look=(0, 0), ex=None, t=0.0):
    ex = ex or {}; sex = ch["sex"]; w = 30 if sex == "m" else 31; h = 20 if sex == "m" else 27
    if ch.get("hq"): w, h = (34, 25) if sex == "m" else (36, 34)
    if ch.get("age"): h -= 5
    o = 1 if side > 0 else -1
    if ex.get("squeeze"):   # > <  eyes shut tight
        stroke(c, path([('M', x - w * o * .9, y - 10), ('L', x + w * o * .5, y + 2), ('L', x - w * o * .9, y + 12)]), LINE, 5.5); return
    if ex.get("happy"):     # ^ ^ curved closed eyes
        stroke(c, path([('M', x - w, y + 6), ('Q', x, y - 14, x + w, y + 6)]), LINE, 5.5); return
    openk = ex.get("open", 1.0) * (1 - blink)
    if openk < .14:
        stroke(c, path([('M', x - w, y + 4), ('Q', x, y + 12, x + w, y + 2)]), LINE, 5); return
    hh = h * openk
    white = path([('M', x - w, y), ('C', x - w * .6, y - hh, x + w * .6, y - hh * 1.05, x + w, y - 2), ('C', x + w * .6, y + hh * .9, x - w * .6, y + hh * .9, x - w, y), ('Z',)])
    c.save(); c.clipPath(white, doAntiAlias=True)
    fill(c, white, '#FFFFFF')
    lk = ex.get("look", (0, 0)); ix, iy = x + look[0] + lk[0] + 2 * side, y + 2 + look[1] + lk[1]
    ps = ex.get("pupil", 1.0)
    rx, ry = ((16, 20) if sex == "m" else (18, 24))
    if ch.get("hq"): rx, ry = ((18, 23) if sex == "m" else (21, 29))
    rx *= ps ** .5; ry *= ps ** .5
    iris = skia.Path(); iris.addOval(skia.Rect(ix - rx, iy - ry, ix + rx, iy + ry))
    sh = skia.GradientShader.MakeLinear([(ix, iy - ry), (ix, iy + ry)], [C(LINE), C(ch["eyes"]), C(ch["eyes"])], [0, .45, 1])
    c.drawPath(iris, skia.Paint(Shader=sh, AntiAlias=True))
    pr = 7 * ps; pup = skia.Path(); pup.addOval(skia.Rect(ix - pr, iy - pr * 1.25, ix + pr, iy + pr * 1.25)); fill(c, pup, C(LINE))
    fill(c, path([('M', x - w, y - hh), ('L', x + w, y - hh), ('L', x + w, y - hh * .45), ('Q', x, y - hh * .2, x - w, y - hh * .45), ('Z',)]), C('#8A93B0', 90))
    hls = [(-6, -9, 5.5), (6, 7, 2.6)] if ps > .6 else [(-3, -4, 2.6)]
    if ex.get("shine"):   # watery eyes: bigger, trembling highlights + a water line
        j = math.sin(t * 23) * 1.2; hls = [(-6 + j, -9, 6.5), (6, 7 + j, 3.5), (-2, 10, 2.2)]
        fill(c, path([('M', x - w, y + hh * .35), ('Q', x, y + hh * .55 + math.sin(t * 9) * 1.5, x + w, y + hh * .3), ('L', x + w, y + hh), ('L', x - w, y + hh), ('Z',)]), C('#DDF2FF', 150))
    if ch.get("hq"): _eye_hq(c, ch, x, y, w, hh, ix, iy, rx, ry, pr, ps, hls, t)
    else:
        for (dx, dy, r) in hls:
            hl = skia.Path(); hl.addCircle(ix + dx, iy + dy, r); fill(c, hl, '#FFFFFF')
    c.restore()
    if ch.get("hq"):     # a soft crease above the lid and lash tips at the outer corner
        stroke(c, path([('M', x - w * .7, y - hh - 9), ('Q', x + w * .1 * o, y - hh * 1.25 - 12, x + w * .95 * o, y - hh * .6 - 8)]), C(LINE, 90), 2)
        ox = x + (w + 2) * o
        for k in range(0 if sex == "m" else 3):
            stroke(c, path([('M', ox - 6 * o * k, y - 4 - 3 * k), ('Q', ox + 6 * o - 6 * o * k, y - 10 - 5 * k, ox + 12 * o - 7 * o * k, y - 12 - 6 * k)]), LINE, 3.4 - k * .6)
    lw = 7 if sex == "m" else 8.5
    stroke(c, path([('M', x - w - 2, y + 1), ('C', x - w * .6, y - hh - 3, x + w * .6, y - hh * 1.1 - 3, x + w + 3, y - 4)]), LINE, lw)
    if sex == "f":
        ox = x + w * o; stroke(c, path([('M', ox, y - 4), ('L', ox + 10 * o, y - 12)]), LINE, 5)
    stroke(c, path([('M', x - w * .5, y + hh * .85), ('Q', x, y + hh * 1.0, x + w * .6, y + hh * .8)]), C(LINE, 160), 2.2)
    if ch.get("bags"):
        stroke(c, path([('M', x - w * .6, y + hh + 6), ('Q', x, y + hh + 12, x + w * .6, y + hh + 5)]), C(ch["skin_sh"]), 2.5)

def _hex_mix(a, b, u):
    a = a.lstrip('#'); b = b.lstrip('#')
    pa = [int(a[i:i + 2], 16) for i in (0, 2, 4)]; pb = [int(b[i:i + 2], 16) for i in (0, 2, 4)]
    return '#%02X%02X%02X' % tuple(int(pa[i] + (pb[i] - pa[i]) * u) for i in range(3))

def _eye_hq(c, ch, x, y, w, hh, ix, iy, rx, ry, pr, ps, hls, t):
    """Premium eye rendering: a radial iris with fibres and a dark limbal ring, a lit crescent at the bottom,
    the lid's shadow across the top, and three highlights (a large soft one, a small sharp one, a sparkle)."""
    e = ch["eyes"]; lite = _hex_mix(e, '#FFFFFF', .45); dark = _hex_mix(e, '#000000', .55)
    iris = skia.Path(); iris.addOval(skia.Rect(ix - rx, iy - ry, ix + rx, iy + ry))
    c.drawPath(iris, skia.Paint(Shader=skia.GradientShader.MakeRadial((ix, iy + ry * .25), ry * 1.05, [C(lite), C(e), C(dark)], [0, .55, 1]), AntiAlias=True))
    c.save(); c.clipPath(iris, doAntiAlias=True)
    for k in range(14):                                                   # iris fibres
        a = k * math.pi / 7 + .2
        stroke(c, path([('M', ix + math.cos(a) * pr * 1.3, iy + math.sin(a) * pr * 1.5), ('L', ix + math.cos(a) * rx * .92, iy + math.sin(a) * ry * .92)]), C(lite if k % 2 else dark, 70), 1.2)
    cres = path([('M', ix - rx * .8, iy + ry * .25), ('Q', ix, iy + ry * 1.05, ix + rx * .8, iy + ry * .25), ('Q', ix, iy + ry * .7, ix - rx * .8, iy + ry * .25), ('Z',)])
    c.drawPath(cres, skia.Paint(Color=C(_hex_mix(e, '#FFFFFF', .7), 150), AntiAlias=True, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 2.5)))   # lit bottom
    c.drawRect(skia.Rect(ix - rx - 4, iy - ry - 4, ix + rx + 4, iy - ry * .15), skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, iy - ry), (0, iy - ry * .15)], [C('#000000', 140), C('#000000', 0)]), AntiAlias=True))   # lid shadow
    c.restore()
    stroke(c, iris, C(dark), 2.2)                                         # limbal ring
    pup = skia.Path(); pup.addOval(skia.Rect(ix - pr, iy - pr * 1.25, ix + pr, iy + pr * 1.25)); fill(c, pup, C(_hex_mix(e, '#000000', .85)))
    if len(hls) >= 2:
        (dx, dy, r) = hls[0]
        hl = skia.Path(); hl.addOval(skia.Rect(ix + dx - r * 1.1, iy + dy - r * 1.5, ix + dx + r * 1.1, iy + dy + r * 1.5))
        c.drawPath(hl, skia.Paint(Color=C('#FFFFFF', 245), AntiAlias=True))
        c.drawCircle(ix + dx, iy + dy, r * 2.2, skia.Paint(Color=C('#FFFFFF', 50), AntiAlias=True, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, r)))
        for (dx2, dy2, r2) in hls[1:]: c.drawCircle(ix + dx2, iy + dy2, r2, skia.Paint(Color=C('#FFFFFF', 235), AntiAlias=True))
        tw = .6 + .4 * math.sin(t * 2.3)
        c.drawCircle(ix + rx * .45, iy - ry * .5, 1.6 * tw + .6, skia.Paint(Color=C('#FFFFFF', 220), AntiAlias=True))      # sparkle
    else:
        for (dx, dy, r) in hls: c.drawCircle(ix + dx, iy + dy, r, skia.Paint(Color=C('#FFFFFF'), AntiAlias=True))

VISEME = {   # width, closed height, extra height when fully open, teeth, tongue
    "a": (14, 6, 18, True, True), "i": (17, 3, 6, True, False), "u": (8, 5, 8, False, False),
    "e": (15, 4, 11, True, False), "o": (10, 7, 14, False, True), "n": (12, 1.5, 1.5, False, False), "-": (12, 1.5, 0, False, False)}

def draw_mouth(c, ch, kind, talk=0.0, t=0.0, vowel=None):
    y = 112
    if vowel and talk > .05 and kind in ("line", "flat", "frown", "smile", "smirk", "cold", "wavy"):
        wid, h0, h1, teeth, tongue = VISEME.get(vowel, VISEME["a"]); hgt = h0 + h1 * min(1.0, talk * 1.15)
        if hgt < 3:
            stroke(c, path([('M', -wid, y), ('Q', 0, y + 2, wid, y)]), LINE, 3.5); return
        up = 2 if kind == "smile" else -2 if kind == "frown" else 0
        m = path([('M', -wid, y + up), ('Q', 0, y - hgt * .35, wid, y + up), ('Q', wid * .8, y + hgt * 1.1, 0, y + hgt * 1.15), ('Q', -wid * .8, y + hgt * 1.1, -wid, y + up), ('Z',)])
        fill(c, m, '#6E3030')
        c.save(); c.clipPath(m, doAntiAlias=True)
        if teeth: fill(c, path([('M', -wid, y - 10), ('L', wid, y - 10), ('L', wid, y + 2.5), ('L', -wid, y + 2.5), ('Z',)]), '#FFFFFF')
        if tongue and hgt > 9: tg = skia.Path(); tg.addOval(skia.Rect(-wid * .7, y + hgt * .75, wid * .7, y + hgt * 1.5)); fill(c, tg, '#D9767A')
        c.restore(); stroke(c, m, LINE, 3); return
    if talk > .05 and kind in ("line", "flat", "frown", "smile", "smirk", "cold"):
        hgt = 4 + 16 * talk
        m = path([('M', -13, y), ('Q', 0, y - 3, 13, y), ('Q', 0, y + hgt * 1.4, -13, y), ('Z',)]); fill(c, m, '#6E3030'); stroke(c, m, LINE, 3); return
    if kind in ("line", "cold"): stroke(c, path([('M', -14, y), ('Q', 0, y + 1, 14, y)]), LINE, 3.5)
    elif kind == "flat": stroke(c, path([('M', -12, y), ('L', 12, y)]), LINE, 3.2)
    elif kind == "frown": stroke(c, path([('M', -14, y + 3), ('Q', 0, y - 5, 14, y + 3)]), LINE, 3.5)
    elif kind == "smile": stroke(c, path([('M', -16, y - 2), ('Q', 0, y + 9, 16, y - 2)]), LINE, 3.5)
    elif kind == "smirk": stroke(c, path([('M', -14, y + 2), ('Q', 4, y + 4, 16, y - 6)]), LINE, 3.5)
    elif kind == "o":
        m = skia.Path(); m.addOval(skia.Rect(-8, y - 6, 8, y + 12)); fill(c, m, '#6E3030'); stroke(c, m, LINE, 3)
    elif kind in ("smile_open", "shout", "sob", "grin_open"):
        big = {"smile_open": 14, "shout": 34, "sob": 22, "grin_open": 16}[kind]; wid = {"smile_open": 18, "shout": 22, "sob": 20, "grin_open": 22}[kind]
        top = y - (4 if kind != "sob" else -2)
        m = path([('M', -wid, top), ('Q', 0, top + (6 if kind == "smile_open" else -4), wid, top), ('Q', wid * .6, top + big, 0, top + big + 2), ('Q', -wid * .6, top + big, -wid, top), ('Z',)])
        fill(c, m, '#6E3030')
        c.save(); c.clipPath(m, doAntiAlias=True)
        fill(c, path([('M', -wid, top - 4), ('L', wid, top - 4), ('L', wid, top + 5), ('L', -wid, top + 5), ('Z',)]), '#FFFFFF')
        tg = skia.Path(); tg.addOval(skia.Rect(-12, top + big - 10, 12, top + big + 10)); fill(c, tg, '#D9767A')
        c.restore(); stroke(c, m, LINE, 3)
    elif kind in ("grit", "grit_open", "grin"):
        hh = {"grit": 9, "grit_open": 16, "grin": 10}[kind]; wid = 22 if kind != "grin" else 26
        top = y - 4 - (3 if kind == "grin" else 0)
        m = path([('M', -wid, top + (4 if kind == "grin" else 0)), ('Q', 0, top - 3, wid, top - (6 if kind == "grin" else 0)), ('L', wid - 3, top + hh), ('Q', 0, top + hh + 3, -wid + 3, top + hh), ('Z',)])
        fill(c, m, '#FFFFFF')
        c.save(); c.clipPath(m, doAntiAlias=True)
        stroke(c, path([('M', -wid, top + hh / 2 + 1), ('L', wid, top + hh / 2 - 1)]), C(LINE, 200), 2)
        for k in range(-2, 3): stroke(c, path([('M', k * 8, top - 2), ('L', k * 8, top + hh + 2)]), C(LINE, 120), 1.5)
        c.restore(); stroke(c, m, LINE, 3)
    elif kind == "wavy":
        stroke(c, path([('M', -14, y + 2), ('Q', -7, y - 3, 0, y + 2), ('Q', 7, y + 6, 14, y)]), LINE, 3.2)

def _soft(c, p, col, a, blur):
    c.drawPath(p, skia.Paint(Color=C(col, a), AntiAlias=True, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur)))

def _face_hq(c, ch, t):
    """Two-tone cel shading with soft transitions (inside the face clip): the hair's cast shadow over the forehead
    (the real fringe shape, offset), the shadow side of the face, a warm cheek glow, the nose bridge light."""
    sh = ch["skin_sh"]; deep = _hex_mix(sh, '#6A3A3A', .35)
    hs, _ = hair_shapes(ch, t)
    m = skia.Matrix(); m.setTranslate(6, 16); cast = skia.Path(hs); cast.transform(m)
    _soft(c, cast, sh, 150, 5); c.save(); c.clipPath(cast, doAntiAlias=True); fill(c, path([('M', -130, -140), ('L', 130, -140), ('L', 130, 60), ('L', -130, 60), ('Z',)]), C(sh, 150)); c.restore()
    side = path([('M', 64, -30), ('C', 92, 30, 82, 92, 42, 130), ('L', 130, 170), ('L', 130, -40), ('Z',)])
    _soft(c, side, sh, 120, 9); fill(c, side, C(sh, 110))
    _soft(c, path([('M', -50, 132), ('Q', 0, 160, 50, 132), ('L', 50, 170), ('L', -50, 170), ('Z',)]), deep, 90, 6)          # under the chin
    for s_ in (-1, 1):
        g = skia.Path(); g.addOval(skia.Rect(50 * s_ - 26, 54, 50 * s_ + 26, 84))
        _soft(c, g, '#F29A8A', 55 if ch["sex"] == "m" else 85, 9)
    _soft(c, path([('M', -2, 40), ('L', 3, 40), ('L', 2, 74), ('L', -2, 74), ('Z',)]), '#FFFFFF', 70, 2)                    # nose bridge light
    _soft(c, path([('M', 2, 78), ('Q', 10, 84, 8, 90), ('L', 0, 88), ('Z',)]), deep, 80, 2)                               # under the nose

def draw_face(c, ch, t, blink=0.0, mouth=None, look=(0, 0), emotion=None, talk=0.0):
    ex = EXPR.get(emotion or "neutral", EXPR["neutral"]); sex = ch["sex"]
    age = ch.get("_emo_age", 99.0)
    if ex.get("tears") and age < 1.0 and not ex.get("squeeze"): ex = dict(ex, shine=True)       # eyes fill with water first
    fp_ = face_path(sex)
    if ch.get("jaw") == "square":
        fp_ = path([('M', -94, -40), ('C', -96, 30, -88, 90, -64, 124), ('Q', -24, 146, 0, 148), ('Q', 24, 146, 64, 124), ('C', 88, 90, 96, 30, 94, -40), ('C', 94, -125, -94, -125, -94, -40), ('Z',)])
    fill(c, fp_, ch["skin"])
    for s in (-1, 1):
        ear = path([('M', 92 * s, 0), ('C', 112 * s, -6, 116 * s, 40, 90 * s, 55), ('Z',)]); fill(c, ear, ch["skin"]); stroke(c, ear, LINE, 3.5)
    c.save(); c.clipPath(fp_, doAntiAlias=True)
    if not ch.get("hq"):
        if ch.get("style") != "slick":
            fill(c, path([('M', -110, -60), ('Q', -40, -10, 0, -30), ('Q', 50, -5, 110, -50), ('L', 110, -130), ('L', -110, -130), ('Z',)]), ch["skin_sh"])
        fill(c, path([('M', 70, -20), ('C', 95, 40, 80, 95, 40, 128), ('L', 120, 160), ('L', 120, -30), ('Z',)]), ch["skin_sh"])
    if ch.get("stubble"):
        rr = random.Random(11)
        for _ in range(90):
            a_ = rr.uniform(.15, 2.99); r_ = rr.uniform(.82, .98)
            px, py = math.cos(a_) * 80 * r_, 60 + math.sin(a_) * 82 * r_
            if py > 85: c.drawCircle(px, py, 1.4, skia.Paint(Color=C('#5A4A48', 150), AntiAlias=True))
    if ch.get("hq"): _face_hq(c, ch, t)
    if ex.get("gloom"):   # anime shock: vertical blue lines over the upper face
        for k in range(-5, 6): stroke(c, path([('M', k * 16, -80), ('L', k * 16, -10 - abs(k) * 4)]), C('#3A4AA0', 120), 3)
    c.restore()
    stroke(c, fp_, LINE, 4.5)
    if sex == "f" or ex.get("blush"):
        for s in (-1, 1):
            b = skia.Path(); b.addOval(skia.Rect(52 * s - 20, 60, 52 * s + 20, 76))
            c.drawPath(b, skia.Paint(Color=C('#F07A7A', 120 if ex.get("blush") else 90), AntiAlias=True, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 5)))
            if ex.get("blush"):
                for k in range(3): stroke(c, path([('M', 52 * s - 12 + k * 9, 64), ('L', 52 * s - 16 + k * 9, 72)]), C('#D85A5A', 160), 1.8)
    ey = 30
    for s in (-1, 1): draw_eye(c, 44 * s, ey, ch, s, blink, look, ex, t)
    bi, bo = ex.get("brow", (0, 0)); ba = ch.get("brow_angle", 0)
    for s in (-1, 1):
        x0, x1 = 22 * s, 70 * s
        y0 = -6 + ba * .6 + bi; y1 = -10 - ba * .2 + bo
        stroke(c, path([('M', x0, y0), ('Q', (x0 + x1) / 2, (y0 + y1) / 2 - 7, x1, y1)]), LINE, 4.5 if sex == "m" else 3.5)
    if ch.get("scar") == "claw":      # three parallel slashes across the cheek
        for k in range(3): stroke(c, path([('M', -92 + k * 13, 36 + k * 6), ('Q', -76 + k * 13, 58 + k * 6, -58 + k * 13, 86 + k * 6)]), C('#A85A52'), 3.2 - k * .4)
    elif ch.get("scar") == "nick":    # a small healed cut under the eye
        stroke(c, path([('M', -86, 58), ('L', -64, 80)]), C('#C07870'), 2.6); stroke(c, path([('M', -78, 72), ('L', -70, 66)]), C('#C07870'), 2)
    elif ch.get("scar"):
        stroke(c, path([('M', -78, -28), ('L', -40, 18)]), C('#B07068'), 3)
        for k in range(3): stroke(c, path([('M', -70 + k * 12, -14 + k * 14), ('L', -60 + k * 12, -22 + k * 14)]), C('#B07068'), 2)
    stroke(c, path([('M', 4, 70), ('L', -2, 84), ('L', 6, 86)]), C(ch["skin_sh"]), 3)
    draw_mouth(c, ch, mouth or ex.get("mouth", "line"), talk, t, ch.get("_vowel"))
    if ch.get("lips") and (mouth or ex.get("mouth")) in ("line", "flat", "smile", None):
        stroke(c, path([('M', -8, 117), ('Q', 0, 119, 8, 117)]), C(ch["lips"], 160), 2.5)
    if ch.get("age"):
        for s in (-1, 1): stroke(c, path([('M', 30 * s, 96), ('Q', 36 * s, 106, 32 * s, 116)]), C(ch["skin_sh"]), 2.2)
    if ch.get("glasses"): draw_glasses(c, ch)
    if ex.get("tears"): draw_tears(c, t, age * (1.6 if ex.get("squeeze") else 1.0))

def draw_tears(c, t, age):
    """Tears over time since the emotion began: welling (0-1 s), a first drop rolls down leaving a wet trail (1-2.4 s), then streams."""
    if age < .8: return
    for s in (-1, 1):
        x0 = 44 * s + 18 * s; lag = .25 if s > 0 else 0.0; a = age - .8 - lag
        if a <= 0: continue
        if a < .35:     # a bead swells on the lower lid
            r = 3 + 6 * a / .35; d = skia.Path(); d.addOval(skia.Rect(x0 - r * .8, 44, x0 + r * .8, 44 + r * 1.6)); fill(c, d, C('#E8F7FF', 230)); stroke(c, d, C('#7FB8E0', 180), 1.5); continue
        u = min(1.0, (a - .35) / 1.25); yb = 50 + 75 * (u ** 1.4)     # it rolls down, accelerating
        def xs(yy): return x0 + (yy - 44) / 81 * 4 * s
        w = 2.5 + 3.5 * min(1.0, max(0.0, (a - 1.6) / .8))           # the trail widens into a stream
        trail = path([('M', xs(44) - w, 44), ('L', xs(yb) - w * .7, yb), ('L', xs(yb) + w * .7, yb), ('L', xs(44) + w, 44), ('Z',)])
        fill(c, trail, C('#BFE6FF', 150 if w < 4 else 170)); stroke(c, trail, C('#7FB8E0', 140), 1.3)
        if u < 1:
            d = path([('M', xs(yb), yb - 8), ('Q', xs(yb) + 7, yb + 4, xs(yb), yb + 8), ('Q', xs(yb) - 7, yb + 4, xs(yb), yb - 8), ('Z',)]); fill(c, d, C('#E8F7FF', 235)); stroke(c, d, C('#7FB8E0', 170), 1.4)
        else:
            dy = ((t + lag) * 60) % 80
            d = path([('M', x0, 50 + dy), ('Q', x0 + 7, 62 + dy, x0, 66 + dy), ('Q', x0 - 7, 62 + dy, x0, 50 + dy), ('Z',)]); fill(c, d, C('#E8F7FF', 230))
            if (t * .9 + lag) % 1.6 < .5:       # a drop gathers at the chin and falls
                fy = 128 + ((t * .9 + lag) % 1.6) * 120; fd = skia.Path(); fd.addOval(skia.Rect(xs(125) - 3.5, fy, xs(125) + 3.5, fy + 9)); fill(c, fd, C('#E8F7FF', 220))

def draw_glasses(c, ch):
    for sd in (-1, 1):
        r = skia.RRect.MakeRectXY(skia.Rect(44 * sd - 38, 8, 44 * sd + 38, 56), 14, 14)
        c.drawRRect(r, skia.Paint(Color=C('#DDEEFF', 40), AntiAlias=True))
        c.drawRRect(r, skia.Paint(Color=C('#3A3E46'), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=4.5))
        stroke(c, path([('M', 44 * sd - 24, 18), ('L', 44 * sd - 8, 14)]), C('#FFFFFF', 150), 3)
        stroke(c, path([('M', 82 * sd, 22), ('L', 96 * sd, 16)]), C('#3A3E46'), 4)
    stroke(c, path([('M', -6, 24), ('Q', 0, 18, 6, 24)]), C('#3A3E46'), 4)

def draw_cap(c, ch):
    cap = path([('M', -70, -150), ('Q', 0, -175, 70, -150), ('L', 60, -105), ('Q', 0, -118, -60, -105), ('Z',)])
    fill(c, cap, '#FFFFFF'); stroke(c, cap, LINE, 3.5)
    stroke(c, path([('M', -60, -118), ('Q', 0, -130, 60, -118)]), C('#7FB0D0'), 5)

def draw_bandage(c, ch):
    band = path([('M', -112, -70), ('Q', 0, -100, 112, -70), ('L', 114, -38), ('Q', 0, -66, -114, -38), ('Z',)])
    fill(c, band, '#F4F4F0'); stroke(c, band, LINE, 3.5)
    for k in range(-3, 4): stroke(c, path([('M', k * 30 - 8, -84 + abs(k) * 2), ('L', k * 30 + 8, -52 + abs(k) * 2)]), C('#C8C8C0'), 1.6)
    g = path([('M', 28, 64), ('L', 66, 58), ('L', 70, 92), ('L', 32, 98), ('Z',)]); fill(c, g, '#FAFAF6'); stroke(c, g, LINE, 3)
    stroke(c, path([('M', 28, 70), ('L', 18, 72)]), C('#D8D0C0'), 3); stroke(c, path([('M', 70, 84), ('L', 80, 82)]), C('#D8D0C0'), 3)

def draw_bust(c, ch, t, x, y, s, blink=0.0, mouth=None, look=(0, 0), emotion=None, head_tilt=0.0, talk=0.0, flip=False):
    c.save(); c.translate(x, y); c.scale(-s if flip else s, s)
    draw_hair_back(c, ch, t)
    draw_body(c, ch, t)
    if ch.get("burn"):
        b = path([('M', 12, 150), ('Q', 30, 145, 34, 165), ('Q', 20, 175, 10, 165), ('Z',)]); fill(c, b, C('#C9806E', 160))
    c.save(); c.rotate(head_tilt)
    draw_face(c, ch, t, blink, mouth, look, emotion, talk)
    draw_hair_front(c, ch, t)
    if ch.get("bandage"): draw_bandage(c, ch)
    c.restore(); c.restore()

def blink_at(t, period=3.4, phase=0.0):
    u = (t + phase) % period
    if u < .06: return u / .06
    if u < .14: return 1 - (u - .06) / .08
    return 0.0
