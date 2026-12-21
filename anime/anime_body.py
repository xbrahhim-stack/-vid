"""Full-body anime characters: a front rig (poses, walking toward the camera) and a side rig (profile head, walk cycle).
Units: the same as the bust (head half-width ~100). Feet on y = 0, head centre at HEAD_Y."""
import paths as PA
import math, skia
import anime_draw as A
from anime_draw import C, path, fill, stroke, LINE

HEAD_Y = -1930
HEAD_K = 1.22          # head centre (face coordinates are relative to it)
SH_Y = -1690            # shoulder line
WAIST_Y = -1150
HIP_Y = -1010
KNEE_Y = -520
ANK_Y = -55

OUTFIT = {
    "minato": dict(top="#2A2D36", top_sh="#1A1C22", inner="#3B3F4A", pants="#23252B", shoes="#141518", coat_len=-760, hands_in_pockets=True),
    "hayate": dict(top="#2E3A52", top_sh="#1E273A", inner="#F2F2F5", tie="#6A2A3A", pants="#26304A", shoes="#16130F", coat_len=-930),
    "akari": dict(top="#E8DCCB", top_sh="#C9B8A0", inner="#FFFFFF", skirt="#7A8EA8", pants=None, shoes="#6A4A3A", coat_len=-900, legs="#F2D2C0"),
    "nurse": dict(top="#EAF2F6", top_sh="#C6D6E0", inner="#FFFFFF", pants="#EAF2F6", shoes="#F4F4F4", coat_len=-900),
    "doctor": dict(top="#F4F5F6", top_sh="#CBD0D6", inner="#5E7A96", tie="#2C3E58", pants="#3A3F48", shoes="#1A1C20", coat_len=-640, stetho=True),
    "shizue": dict(top="#6E7B6A", top_sh="#525C4F", inner="#EDE6DA", skirt="#4A4440", pants=None, shoes="#2A2420", coat_len=-940, legs="#D8BCA8"),
    "soma": dict(top="#8C7E64", top_sh="#6E624C", inner="#D8D4C8", tie="#3A4A5A", pants="#4A4A44", shoes="#221E1A", coat_len=-560),
    "inukai": dict(top="#E6E2DA", top_sh="#BEB8AC", inner="#5A2A6A", pants="#D8D4CA", shoes="#6A4A2A", coat_len=-930),
    "mio": dict(top="#C98A5A", top_sh="#A86E44", inner="#F4EEE2", skirt="#4E4440", pants=None, shoes="#5A3A2A", coat_len=-1000, legs="#EED0BE", apron="#EDE4D4"),
    "takamiya": dict(top="#26262C", top_sh="#16161A", inner="#E8E4DC", tie="#7A1E2A", pants="#202024", shoes="#0E0E10", coat_len=-1010, vest="#33333A"),
    # ZANKYO 残響 — Ren: dark layered clothes under a torn black cloak, belts, a sword at the hip
    "ren": dict(top="#26262A", top_sh="#16161A", inner="#46464C", pants="#1C1C20", shoes="#4A3426", coat_len=-1000, belt="#5A3E2A", strap=True, pouches=True,
                sword=True, cloak="#1A1A1E", cloak_sh="#0E0E12", cloak_len=-330, ragged=True, emblem="wing"),
    # Elena: cream tunic and layered skirt, dark tights, brown boots, burgundy cloak, the compass pendant
    "elena": dict(top="#E6E0D6", top_sh="#C6BEB0", inner="#F2EEE6", skirt="#DCD6CC", pants=None, legs="#2A2A30", shoes="#5A3E2C", coat_len=-1000,
                  belt="#5A3E2A", pouches=True, pendant=True, cloak="#5A1E26", cloak_sh="#3E1218", cloak_in="#2A0C10", cloak_len=-360, emblem="rune"),
    "himuro": dict(top="#16181E", top_sh="#0C0D11", inner="#22252C", tie="#9AA4B0", pants="#14161B", shoes="#08090B", coat_len=-930),
}

_EXO = [dict(top="#5A6470", top_sh="#444C56", inner="#E8E6E0", pants="#2E3238", shoes="#1A1A1C", coat_len=-930),
        dict(top="#3A4A3A", top_sh="#2A362A", inner="#DCD8CC", pants="#2A2A2A", shoes="#18140F", coat_len=-1010, tie="#4A3A2A"),
        dict(top="#7A6A58", top_sh="#5E5244", inner="#2E2E34", pants="#3A4A60", shoes="#4A3A2A", coat_len=-1040),
        dict(top="#2E3440", top_sh="#20242C", inner="#F0F0F0", pants="#22262E", shoes="#0E0E10", coat_len=-1010, tie="#2A3A6A"),
        dict(top="#A86A6A", top_sh="#8A5252", inner="#F4EEE8", skirt="#2E2A30", pants=None, shoes="#2A2020", coat_len=-940, legs="#EED2C2"),
        dict(top="#5A7A9A", top_sh="#46627E", inner="#FFFFFF", skirt="#C8B89A", pants=None, shoes="#6A5040", coat_len=-1000, legs="#F0D4C4"),
        dict(top="#6A5A7A", top_sh="#544662", inner="#EAE6EE", pants="#2E2A34", shoes="#1A1618", coat_len=-900),
        dict(top="#7A8A5A", top_sh="#626E48", inner="#F2EEE0", skirt="#4A4A52", pants=None, shoes="#3A2E26", coat_len=-1000, legs="#F0D6C6")]
for _i, _o in enumerate(_EXO): OUTFIT[f"extra{_i + 1}"] = _o

OUTFITS = {   # named overrides, e.g. outfit="gown"
    "gown": dict(top="#C4D6E0", top_sh="#9FB6C4", inner="#D9E6EE", tie=None, coat_len=-1000, pants="#B8CCD8", shoes="#DADADA"),
    "kid_a": dict(top="#E8963A", top_sh="#C27626", inner="#F6F0E4", tie=None, coat_len=-1150, pants="#3A5A8A", shoes="#E4E4E4"),     # child's T-shirt
    "kid_b": dict(top="#4A8AD0", top_sh="#356CAA", inner="#F6F0E4", tie=None, coat_len=-1150, pants="#4A4A52", shoes="#D84A3A"),
    "home": dict(top="#7A6A5A", top_sh="#5E5044", inner="#E8E0D2", tie=None, coat_len=-1040),
    "hayate_coat": dict(top="#2E3A52", top_sh="#1E273A", coat_len=-930),          # Minato wearing his brother's coat
    "suit": dict(top="#2B3346", top_sh="#1C2232", coat_len=-1010),
    "ren_kid": dict(top="#5A4A3A", top_sh="#3E3428", inner="#D8CCB8", pants="#3A3430", shoes="#2A2018", coat_len=-1150,      # Ren as a boy, the night the village burned
                    cloak=None, sword=False, belt=None, strap=False, pouches=False),               # Hayate without the long coat
}

def draw_item(c, kind, x, y, ang=0.0):
    """Something held in a hand (local rig units, hand at x, y). kind: "coat[:owner]", "phone"."""
    c.save(); c.translate(x, y)
    if kind.startswith("coat"):
        own = kind.split(":")[1] if ":" in kind else "hayate"; col = OUTFIT.get(own, OUTFIT["hayate"])["top"]; sh = OUTFIT.get(own, OUTFIT["hayate"])["top_sh"]
        p = path([('M', -70, 10), ('Q', 0, -20, 80, 10), ('C', 110, 240, 120, 520, 90, 720), ('Q', 0, 760, -110, 710), ('C', -120, 480, -100, 240, -70, 10), ('Z',)])
        fill(c, p, col); c.save(); c.clipPath(p, doAntiAlias=True); fill(c, path([('M', 10, 0), ('L', 140, 0), ('L', 140, 800), ('L', 0, 800), ('Z',)]), sh); c.restore()
        stroke(c, p, LINE, 4)
        for k in (-40, 30): stroke(c, path([('M', k, 60), ('Q', k + 10, 400, k - 10, 700)]), C(LINE, 110), 2.5)
    elif kind == "phone":
        c.rotate(-ang); r = skia.RRect.MakeRectXY(skia.Rect(-30, 20, 30, 130), 10, 10)
        c.drawRRect(r, skia.Paint(Color=C('#15171C'), AntiAlias=True)); c.drawRRect(r, skia.Paint(Color=C(LINE), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=3))
        c.drawRect(skia.Rect(-24, 28, 24, 122), skia.Paint(Color=C('#9FC4FF', 200)))
    c.restore()


def limb(c, pts, w, col, outline=7):
    """A chain of joints drawn as one tube: all outlines first, then all fills, so joints merge cleanly."""
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    c.drawPath(p, skia.Paint(Color=C(LINE), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w + outline, StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join))
    c.drawPath(p, skia.Paint(Color=C(col), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join))

def tapered(c, a, b, w0, w1, col, outline=3.5):
    """A tapered segment (thigh/shin) as a filled quad with round ends."""
    dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) or 1; nx, ny = -dy / L, dx / L
    q = path([('M', a[0] + nx * w0, a[1] + ny * w0), ('L', b[0] + nx * w1, b[1] + ny * w1), ('L', b[0] - nx * w1, b[1] - ny * w1), ('L', a[0] - nx * w0, a[1] - ny * w0), ('Z',)])
    c1 = skia.Path(); c1.addCircle(a[0], a[1], w0); c2 = skia.Path(); c2.addCircle(b[0], b[1], w1)
    p = A.union([q, c1, c2])
    fill(c, p, col); stroke(c, p, LINE, outline)

def spike(rx, ry, tx, ty, w, curl=0.0):
    """A hair lock whose root is perpendicular to its direction (works for locks pointing sideways)."""
    dx, dy = tx - rx, ty - ry; L = math.hypot(dx, dy) or 1; nx, ny = -dy / L * w, dx / L * w
    mx, my = (rx + tx) / 2 + nx * curl / max(w, 1), (ry + ty) / 2 + ny * curl / max(w, 1)
    return path([('M', rx + nx, ry + ny), ('Q', mx + nx * .55, my + ny * .55, tx, ty), ('Q', mx - nx * .55, my - ny * .55, rx - nx, ry - ny), ('Z',)])

def _seg(a, b, w0, w1):
    dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) or 1; nx, ny = -dy / L, dx / L
    q = path([('M', a[0] + nx * w0, a[1] + ny * w0), ('L', b[0] + nx * w1, b[1] + ny * w1), ('L', b[0] - nx * w1, b[1] - ny * w1), ('L', a[0] - nx * w0, a[1] - ny * w0), ('Z',)])
    c1 = skia.Path(); c1.addCircle(a[0], a[1], w0); c2 = skia.Path(); c2.addCircle(b[0], b[1], w1)
    return A.union([q, c1, c2])

def fk(origin, angles, lengths):
    """Forward kinematics; angles in degrees from straight down, accumulated."""
    x, y = origin; a = 0.0; pts = [(x, y)]
    for ang, L in zip(angles, lengths):
        a += ang; x += math.sin(math.radians(a)) * L; y += math.cos(math.radians(a)) * L; pts.append((x, y))
    return pts, a

def _finger(base, ang, segs, w):
    """A finger as a chain of capsules: base point, start angle (deg from straight down), [(len, bend)...], width."""
    x, y = base; a = ang; ps = []
    for L, bend in segs:
        a += bend; nx = x + math.sin(math.radians(a)) * L; ny = y + math.cos(math.radians(a)) * L
        q = skia.Path(); q.moveTo(x, y); q.lineTo(nx, ny)
        st = skia.Paint(Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap)
        o = skia.Path(); st.getFillPath(q, o); ps.append(o); x, y = nx, ny; w *= .92
    return A.union(ps), (x, y)

# hand shapes: per finger (index..pinky) the segment list [(len, bend)], plus the thumb chain
_HS = {
    "relax": dict(f=[[(24, 4), (19, 14), (14, 14)], [(26, 2), (21, 14), (14, 16)], [(24, 0), (19, 16), (13, 16)], [(19, -4), (15, 16), (11, 14)]],
                  spread=(-6, -2, 2, 6), th=[(20, 30), (18, 14)]),
    "open":  dict(f=[[(26, 0), (22, 2), (16, 2)], [(28, 0), (23, 2), (16, 2)], [(26, 0), (22, 2), (15, 2)], [(21, 0), (17, 2), (12, 2)]],
                  spread=(-14, -5, 5, 14), th=[(22, 52), (20, 6)]),
}

def _fist(c, skin, kind, top=50):
    """Closed hand: palm block, rounded knuckle row, finger creases and a thumb folded across."""
    q = [('M', -23, -4), ('L', 22, -4), ('C', 27, 20, 28, 46, 26, top + 18), ('C', 24, top + 34, 14, top + 32, 9, top + 26),
         ('C', 4, top + 34, -4, top + 34, -7, top + 26), ('C', -11, top + 34, -20, top + 32, -21, top + 24), ('C', -28, top + 22, -28, 10, -23, -4), ('Z',)]
    body = path(q)
    if kind == "point":
        f, _ = _finger((-15, top + 8), -2, [(28, 0), (24, 0), (18, 0)], 13.5); body = A.union([body, f])
    fill(c, body, skin); stroke(c, body, LINE, 3.6)
    for x0 in ((-10, 1, 13) if kind != "point" else (1, 13)):
        stroke(c, path([('M', x0 - 3, top + 4), ('Q', x0 - 1, top + 14, x0, top + 22)]), C(LINE, 140), 2.2)
    if kind == "grip": th = [(22, 20), (20, -40)]
    else: th = [(22, 30), (22, -70), (12, -40)]
    t_, _ = _finger((19, 16), 0, th, 15); fill(c, t_, skin); stroke(c, t_, LINE, 3.4)

def hand(c, x, y, ang, skin, s=1.0, side=1, open_=False, shape=None, tremble=0.0, t=0.0):
    """Wrist at (x,y); the hand hangs along `ang`. shape: relax/open/fist/point/grip; tremble 0..1 shakes it."""
    shape = shape or ("open" if open_ is True else open_ if isinstance(open_, str) else "relax")
    if tremble: ang += tremble * (3.2 * math.sin(t * 61) + 2.1 * math.sin(t * 37 + 1))
    c.save(); c.translate(x, y); c.rotate(-ang); c.scale(s * side, s)
    if shape in ("fist", "point", "pointer", "grip"):
        _fist(c, skin, "point" if shape == "pointer" else shape); c.restore(); return
    H = _HS.get(shape, _HS["relax"]); xs = (-16, -5.5, 5, 15); top = 50
    parts = [path([('M', -22, -4), ('L', 22, -4), ('C', 26, 20, 26, 40, 22, top + 4), ('L', -22, top + 4), ('C', -26, 40, -26, 20, -22, -4), ('Z',)])]
    for i in range(3, -1, -1):
        p, _ = _finger((xs[i], top - 2 + (0, -2, 0, 4)[i]), H["spread"][i], H["f"][i], (13, 13.5, 13, 11)[i]); parts.append(p)
    body = A.union(parts); fill(c, body, skin); stroke(c, body, LINE, 3.6)
    th, _ = _finger((19, 12), 0, H["th"], 14.5); fill(c, th, skin); stroke(c, th, LINE, 3.4)
    c.restore()

def point_hand(c, x, y, ang, skin, s=1.0, side=1, tremble=0.0, t=0.0):
    hand(c, x, y, ang, skin, s, side, shape="point", tremble=tremble, t=t)

# ====================================================================== FRONT RIG
POSES = {
    "idle":    dict(L=(8, -6), R=(8, -6)),
    "pockets": dict(L=(14, 32), R=(14, 32), pockets=True),
    "wave":    dict(L=(8, -6), R=(150, 40), R_open=True),
    "point":   dict(L=(8, -6), R=(78, 6), R_point=True),
    "chest":   dict(L=(8, -6), R=(-12, -80)),
    "hold_hands": dict(L=(-20, 60), R=(-20, 60)),
    "arms_out": dict(L=(55, 10), R=(55, 10), L_open=True, R_open=True),
}

def ik(sh, tgt, l1=330, l2=290, side=1):
    """Two-bone IK: shoulder -> target. The elbow bends outward (away from the body centre, toward `side`)."""
    sx, sy = sh; tx, ty = tgt; dx, dy = tx - sx, ty - sy
    d = max(1.0, min(math.hypot(dx, dy), l1 + l2 - 1)); base = math.atan2(dy, dx)
    a = math.acos(max(-1, min(1, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d))))
    best = None
    for sg in (1, -1):
        ex, ey = sx + math.cos(base + sg * a) * l1, sy + math.sin(base + sg * a) * l1
        score = ex * side * .35 + ey          # elbows hang down and a little outward
        if best is None or score > best[0]: best = (score, ex, ey)
    _, ex, ey = best
    L = math.hypot(tx - ex, ty - ey) or 1; hx, hy = ex + (tx - ex) / L * l2, ey + (ty - ey) / L * l2
    end = math.degrees(math.atan2(hx - ex, hy - ey))
    return [(sx, sy), (ex, ey), (hx, hy)], end


def pose_angles(tx, ty, S=185, ln=1.0):
    """FK angles (shoulder, elbow) for the right arm whose wrist should reach (tx, ty) in body coordinates.
    ln < 1 foreshortens the upper arm (elbow pointing toward the camera)."""
    sx, sy = S - 18, SH_Y + 40; pts, end = ik((sx, sy), (tx, ty), 330 * ln, 290, 1)
    a1 = math.degrees(math.atan2(pts[1][0] - pts[0][0], pts[1][1] - pts[0][1]))
    a2 = math.degrees(math.atan2(pts[2][0] - pts[1][0], pts[2][1] - pts[1][1]))
    return (a1, a2 - a1)

def _ikpose(R=None, L=None, **kw):
    d = dict(L=(8, -6), R=(8, -6)); d.update(kw)
    if R: d["R"] = pose_angles(R[0], R[1], ln=d.get("R_len", 1.0))
    if L: d["L"] = pose_angles(-L[0], L[1], ln=d.get("L_len", 1.0))
    return d

POSES.update({
    "think":     _ikpose(R=(20, -1690), R_hand="grip", R_len=.62, front="R"),
    "chin":      _ikpose(R=(20, -1690), R_hand="grip", R_len=.62, front="R"),
    "face":      _ikpose(R=(45, -1800), L=(-45, -1800), R_hand="open", L_hand="open", R_len=.5, L_len=.5, front="LR", R_flip=True, L_flip=True),
    "cover_mouth": _ikpose(R=(20, -1700), R_hand="open", R_len=.62, front="R", R_flip=True),
    "arms_crossed": _ikpose(R=(-80, -1410), L=(80, -1390), R_hand="grip", L_hand="grip"),
    "hips":      _ikpose(R=(170, -1110), L=(-170, -1110), R_hand="fist", L_hand="fist"),
    "fists":     dict(L=(12, -8), R=(12, -8), L_hand="fist", R_hand="fist"),
    "shrug":     _ikpose(R=(330, -1420), L=(-330, -1420), L_hand="open", R_hand="open"),
    "reach_out": dict(L=(8, -6), R=(70, -25), R_hand="open"),
    "stop":      _ikpose(R=(300, -1600), R_hand="open"),
    "hand_chest": _ikpose(R=(-50, -1500), R_hand="open"),
    "hand_heart": _ikpose(R=(-60, -1500), L=(-10, -1440), R_hand="open", L_hand="open"),
})
POSES["point"]["R_hand"] = "point"; POSES["wave"]["R_hand"] = "open"; POSES["arms_out"].update(L_hand="open", R_hand="open"); POSES["chest"]["R_hand"] = "grip"

def turned(c, turn, draw_fn, box=(-300, -330, 300, 470), R=104):
    """Draws draw_fn() (head coordinates) rotated on a cylinder: turn in -1..1 (+ = toward the viewer's right).
    The head is rendered offscreen and remapped with a triangle mesh, so the eyes, nose, mouth and hair all move together."""
    if abs(turn) < .02: draw_fn(c); return
    m = c.getTotalMatrix(); sc = max(.2, math.hypot(m.getScaleX(), m.getSkewY())) * 1.15
    x0, y0, x1, y1 = box; wpx, hpx = int((x1 - x0) * sc) + 2, int((y1 - y0) * sc) + 2
    surf = skia.Surface(wpx, hpx); cc = surf.getCanvas(); cc.clear(skia.Color(0, 0, 0, 0))
    cc.scale(sc, sc); cc.translate(-x0, -y0)
    draw_fn(cc)
    img = surf.makeImageSnapshot()
    phi = math.radians(30 * max(-1, min(1, turn)))
    def X(x):
        if abs(x) >= R: return x - math.copysign(R, x) + R * math.sin(max(-math.pi / 2, min(math.pi / 2, math.copysign(math.pi / 2, x) + phi)))
        th = math.asin(x / R) + phi; th = max(-math.pi / 2, min(math.pi / 2, th)); return R * math.sin(th)
    shift = -(R - R * math.cos(phi)) / 2 * math.copysign(1, turn) * .9
    NX, NY = 28, 6; pos = []; tex = []; idx = []
    for j in range(NY + 1):
        for i in range(NX + 1):
            u = x0 + (x1 - x0) * i / NX; v = y0 + (y1 - y0) * j / NY
            pos.append(skia.Point(X(u) + shift, v)); tex.append(skia.Point((u - x0) * sc, (v - y0) * sc))
    for j in range(NY):
        for i in range(NX):
            a = j * (NX + 1) + i; b = a + 1; d = a + NX + 1; e = d + 1
            idx += [a, b, e, a, e, d]
    vt = skia.Vertices(skia.Vertices.kTriangles_VertexMode, pos, tex, None, idx)
    p = skia.Paint(AntiAlias=True, Shader=img.makeShader(skia.TileMode.kClamp, skia.TileMode.kClamp, skia.SamplingOptions(skia.FilterMode.kLinear)))
    c.drawVertices(vt, p)

def bed_back(c):
    """Hospital bed seen from the foot end: raised back rest, pillow, rails."""
    rest = path([('M', -330, -1500), ('Q', 0, -1560, 330, -1500), ('L', 360, -480), ('L', -360, -480), ('Z',)]); fill(c, rest, '#E6EBEE'); stroke(c, rest, LINE, 4)
    pil = path([('M', -260, -1520), ('Q', 0, -1600, 260, -1520), ('Q', 280, -1350, 240, -1300), ('Q', 0, -1340, -240, -1300), ('Q', -280, -1350, -260, -1520), ('Z',)]); fill(c, pil, '#FFFFFF'); stroke(c, pil, LINE, 3.5)
    for sd in (-1, 1):
        r = path([('M', sd * 420, -1000), ('L', sd * 440, -1000), ('L', sd * 440, -380), ('L', sd * 420, -380), ('Z',)]); fill(c, r, '#B8C2CA'); stroke(c, r, LINE, 3)
        stroke(c, path([('M', sd * 430, -980), ('L', sd * 380, -980)]), C('#B8C2CA'), 10)

def bed_blanket(c):
    """The blanket over the patient's lap + the bed's foot end (drawn in front of the body)."""
    bl = path([('M', -470, -560), ('C', -300, -640, -120, -600, 0, -620), ('C', 120, -600, 300, -650, 470, -560), ('L', 500, 0), ('L', -500, 0), ('Z',)])
    fill(c, bl, '#DDE6EC')
    c.save(); c.clipPath(bl, doAntiAlias=True)
    for k in (-300, -120, 90, 260): stroke(c, path([('M', k, -600), ('Q', k + 40, -380, k - 20, 0)]), C('#AFC0CC'), 5)
    fill(c, path([('M', -500, -300), ('L', 500, -300), ('L', 500, 0), ('L', -500, 0), ('Z',)]), C('#000000', 25)); c.restore()
    stroke(c, bl, LINE, 4)
    foot = path([('M', -520, -260), ('L', 520, -260), ('L', 520, -170), ('L', -520, -170), ('Z',)]); fill(c, foot, '#9AA6B0'); stroke(c, foot, LINE, 4)
    for sd in (-1, 1): fill(c, path([('M', sd * 500 - 14, -170), ('L', sd * 500 + 14, -170), ('L', sd * 500 + 10, 0), ('L', sd * 500 - 10, 0), ('Z',)]), '#6E7A84')

def chair_front(c, wood="#5A4030"):
    back = path([('M', -210, -1560), ('Q', 0, -1600, 210, -1560), ('L', 200, -520), ('L', -200, -520), ('Z',)]); fill(c, back, wood); stroke(c, back, LINE, 5)
    fill(c, path([('M', -170, -1520), ('Q', 0, -1550, 170, -1520), ('L', 160, -1440), ('Q', 0, -1470, -160, -1440), ('Z',)]), C('#FFFFFF', 30))
    for sd in (-1, 1): fill(c, path([('M', sd * 200 - 16, -520), ('L', sd * 200 + 16, -520), ('L', sd * 196 + 14, 0), ('L', sd * 196 - 14, 0), ('Z',)]), wood)

# ---- cloaks (dark-fantasy wear): outfit keys cloak / cloak_sh / cloak_len / ragged / emblem / belt / sword / pendant
def _cloak_wind(t, ph=None):
    w = math.sin(t * 1.7) * .7 + math.sin(t * 2.9 + 1.3) * .3
    if ph is not None: w += math.sin(ph * 2 * math.pi) * .6
    return w

def _hem(xa, xb, y, n, ragged, t, seed=0):
    """Points along the hem from xa to xb. ragged: torn, uneven teeth that flutter."""
    pts = []
    for i in range(n + 1):
        u = i / n; x = xa + (xb - xa) * u
        if ragged:
            j = (i * 37 + seed * 11) % 23
            dy = (j * 2.6 if i % 2 else -10 - j) + math.sin(t * 3.1 + i * 1.7) * 7
        else:
            dy = math.sin(u * math.pi) * 26 + math.sin(t * 2.3 + i) * 4
        pts.append((x, y + dy))
    return pts

def cloak_back_panel(c, o, t, S, ph=None):
    """Front view: the part of the cloak hanging behind the body, seen around the legs."""
    w = _cloak_wind(t, ph) * 26; Y = o.get("cloak_len", -380)
    hem = _hem(S + 150 + w, -S - 150 + w, Y, 14, o.get("ragged"), t)
    cm = [('M', -S - 10, SH_Y + 40), ('Q', 0, SH_Y + 10, S + 10, SH_Y + 40), ('C', S + 60, SH_Y + 500, S + 120 + w * .5, -900, hem[0][0], hem[0][1])]
    cm += [('L', x, y) for x, y in hem[1:]]
    cm += [('C', -S - 120 + w * .5, -900, -S - 60, SH_Y + 500, -S - 10, SH_Y + 40), ('Z',)]
    p = path(cm); fill(c, p, o.get("cloak_in", o["cloak_sh"])); fill(c, p, skia.Color(0, 0, 0, 60)); stroke(c, p, LINE, 4.5)

def cloak_front_flaps(c, o, t, S, ph=None):
    """Front view: the two open edges of the cloak falling from the shoulders, outside the arms' line."""
    w = _cloak_wind(t, ph) * 18; Y = o.get("cloak_len", -380)
    for sd in (-1, 1):
        hem = _hem((S - 30) * sd, (S + 130) * sd + w, Y + 10, 5, o.get("ragged"), t, seed=3 if sd > 0 else 7)
        cm = [('M', (S - 70) * sd, SH_Y - 10), ('C', (S + 10) * sd, SH_Y + 300, (S - 20) * sd, -1000, hem[0][0], hem[0][1])]
        cm += [('L', x, y) for x, y in hem[1:]]
        cm += [('C', (S + 120) * sd + w * .6, -900, (S + 70) * sd, SH_Y + 300, (S + 40) * sd, SH_Y + 40), ('Z',)]
        fp = path(cm); fill(c, fp, o["cloak"])
        c.save(); c.clipPath(fp, doAntiAlias=True)
        for k_ in (0, 1): stroke(c, path([('M', (S + 10 + k_ * 50) * sd, SH_Y + 200), ('Q', (S + 30 + k_ * 60) * sd + w * .4, -900, (S + 20 + k_ * 70) * sd + w, Y)]), C(LINE, 80), 3)
        fill(c, path([('M', (S - 40) * sd, SH_Y), ('L', (S + 200) * sd, SH_Y), ('L', (S + 200) * sd, Y + 60), ('L', (S + 60) * sd, Y + 60), ('Z',)]), skia.Color(0, 0, 0, 40 if sd > 0 else 0))
        c.restore(); stroke(c, fp, LINE, 4.5)

def cloak_hood(c, o, S, back=False):
    """The hood lying around the neck (drawn before the head, so the head sits in front of it)."""
    if back:
        hp = path([('M', -120, SH_Y - 70), ('C', -150, SH_Y + 60, -90, SH_Y + 230, 0, SH_Y + 260), ('C', 90, SH_Y + 230, 150, SH_Y + 60, 120, SH_Y - 70), ('Q', 0, SH_Y - 40, -120, SH_Y - 70), ('Z',)])
        fill(c, hp, o["cloak"]); stroke(c, hp, LINE, 4.5)
        stroke(c, path([('M', -80, SH_Y + 20), ('Q', 0, SH_Y + 170, 80, SH_Y + 20)]), C(LINE, 110), 3)
        return
    hp = path([('M', -S + 20, SH_Y + 10), ('C', -S + 10, SH_Y - 90, -100, SH_Y - 130, 0, SH_Y - 130), ('C', 100, SH_Y - 130, S - 10, SH_Y - 90, S - 20, SH_Y + 10),
               ('Q', S - 60, SH_Y + 40, 70, SH_Y - 10), ('Q', 0, SH_Y + 30, -70, SH_Y - 10), ('Q', -S + 60, SH_Y + 40, -S + 20, SH_Y + 10), ('Z',)])
    fill(c, hp, o["cloak"]); fill(c, hp, skia.Color(0, 0, 0, 30)); stroke(c, hp, LINE, 4.5)
    for sd in (-1, 1): stroke(c, path([('M', 40 * sd, SH_Y - 100), ('Q', 110 * sd, SH_Y - 70, (S - 50) * sd, SH_Y)]), C(LINE, 110), 3)

def cloak_back_full(c, o, t, S, ph=None):
    """Back view: the cloak covers the back and the arms, with the owner's emblem between the shoulders."""
    w = _cloak_wind(t, ph) * 24; Y = o.get("cloak_len", -380)
    hem = _hem(S + 140 + w, -S - 140 + w, Y, 16, o.get("ragged"), t, seed=5)
    cm = [('M', -S + 10, SH_Y - 30), ('Q', 0, SH_Y - 60, S - 10, SH_Y - 30), ('C', S + 90, SH_Y + 20, S + 110, SH_Y + 400, S + 110, -1000), ('C', S + 120, -800, hem[0][0] - 20, -600, hem[0][0], hem[0][1])]
    cm += [('L', x, y) for x, y in hem[1:]]
    cm += [('C', -S - 140 + w, -600, -S - 120, -800, -S - 110, -1000), ('C', -S - 110, SH_Y + 400, -S - 90, SH_Y + 20, -S + 10, SH_Y - 30), ('Z',)]
    p = path(cm); fill(c, p, o["cloak"])
    c.save(); c.clipPath(p, doAntiAlias=True)
    for x_ in (-150, -60, 50, 140): stroke(c, path([('M', x_ * .5, SH_Y + 300), ('Q', x_ * 1.1, -1000, x_ * 1.35 + w, Y)]), C(LINE, 70), 3)
    fill(c, path([('M', 0, SH_Y - 80), ('L', S + 200, SH_Y - 80), ('L', S + 200, Y + 80), ('L', 30, Y + 80), ('Z',)]), skia.Color(0, 0, 0, 45))
    c.restore(); stroke(c, p, LINE, 5)
    em = o.get("emblem"); cy = SH_Y + 520
    if em == "wing":      # a winged blade, stitched in grey
        col = C('#8A8C92'); c.save(); c.translate(0, cy)
        stroke(c, path([('M', 0, -110), ('L', 0, 120)]), col, 7); fill(c, path([('M', -14, -110), ('L', 0, -150), ('L', 14, -110), ('Z',)]), col)
        for sd in (-1, 1):
            for k_ in range(4): stroke(c, path([('M', 8 * sd, -40 + k_ * 26), ('Q', (60 + k_ * 18) * sd, -90 + k_ * 20, (120 - k_ * 14) * sd, -60 + k_ * 34)]), col, 6 - k_)
        stroke(c, path([('M', -40, 40), ('L', 40, 40)]), col, 6); c.restore()
    elif em == "rune":    # a star-rune embroidered in gold-white
        col = C('#D8C8B0', 220); c.save(); c.translate(0, cy + 300)
        for a_ in range(8):
            r1 = 90 if a_ % 2 == 0 else 55; ang = a_ * math.pi / 4
            stroke(c, path([('M', 0, 0), ('L', math.sin(ang) * r1, -math.cos(ang) * r1)]), col, 4)
        cr = skia.Path(); cr.addCircle(0, 0, 40); stroke(c, cr, col, 3)
        stroke(c, path([('M', 0, 95), ('L', 0, 210)]), col, 3); stroke(c, path([('M', -30, 180), ('L', 30, 180)]), col, 3); c.restore()

def cloak_side(c, o, t, walk=None, run=None, front=False):
    """Profile: the cloak streams back from the shoulders. front=False: the long drape behind everything; True: the panel over the back of the torso."""
    ph = (walk if walk is not None else run)
    w = _cloak_wind(t, ph) * 30 + (90 if run is not None else 30 if walk is not None else 0)
    Y = o.get("cloak_len", -380) + (120 if run is not None else 0)
    if not front:
        hem = _hem(140, -260 - w, Y, 10, o.get("ragged"), t, seed=2)
        cm = [('M', 40, SH_Y - 20), ('C', 120, SH_Y + 300, 150, -900, hem[0][0], hem[0][1])] + [('L', x, y) for x, y in hem[1:]]
        cm += [('C', -230 - w * .6, -900, -170, SH_Y + 200, -90, SH_Y - 40), ('Z',)]
        p = path(cm); fill(c, p, o.get("cloak_in", o["cloak_sh"])); fill(c, p, skia.Color(0, 0, 0, 50)); stroke(c, p, LINE, 4.5)
        return
    hem = _hem(20, -210 - w * .8, Y + 40, 7, o.get("ragged"), t, seed=9)
    cm = [('M', 60, SH_Y - 30), ('C', 70, SH_Y + 200, 40, -1000, hem[0][0], hem[0][1])] + [('L', x, y) for x, y in hem[1:]]
    cm += [('C', -190 - w * .5, -1000, -150, SH_Y + 150, -96, SH_Y - 46), ('Q', -20, SH_Y - 80, 60, SH_Y - 30), ('Z',)]
    p = path(cm); fill(c, p, o["cloak"])
    c.save(); c.clipPath(p, doAntiAlias=True)
    for k_ in range(3): stroke(c, path([('M', -40 - k_ * 40, SH_Y + 200), ('Q', -60 - k_ * 50 - w * .3, -1000, -40 - k_ * 70 - w * .7, Y)]), C(LINE, 80), 3)
    c.restore(); stroke(c, p, LINE, 4.5)
    hd = path([('M', -100, SH_Y - 50), ('C', -150, SH_Y - 30, -150, SH_Y + 110, -80, SH_Y + 130), ('Q', -20, SH_Y + 60, 40, SH_Y - 40), ('Q', -30, SH_Y - 70, -100, SH_Y - 50), ('Z',)])
    fill(c, hd, o["cloak"]); fill(c, hd, skia.Color(0, 0, 0, 40)); stroke(c, hd, LINE, 4)

def draw_gear(c, o, S, side=False):
    """Belts, the sheathed sword and the pendant (front view unless side=True)."""
    if o.get("belt"):
        if side:
            b = path([('M', -112, WAIST_Y + 10), ('L', 100, WAIST_Y + 10), ('L', 100, WAIST_Y + 50), ('L', -112, WAIST_Y + 50), ('Z',)]); fill(c, b, o["belt"]); stroke(c, b, LINE, 3)
        else:
            b = path([('M', -S + 28, WAIST_Y + 10), ('L', S - 28, WAIST_Y + 10), ('L', S - 26, WAIST_Y + 54), ('L', -S + 26, WAIST_Y + 54), ('Z',)]); fill(c, b, o["belt"]); stroke(c, b, LINE, 3)
            bk = skia.Rect(-22, WAIST_Y + 6, 22, WAIST_Y + 58); c.drawRect(bk, skia.Paint(Color=C('#9A8A6A'), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=6))
            if o.get("strap"): stroke(c, path([('M', S - 50, SH_Y + 40), ('L', -S + 50, WAIST_Y - 40)]), C(o["belt"]), 22); stroke(c, path([('M', S - 50, SH_Y + 30), ('L', -S + 50, WAIST_Y - 50)]), C(LINE, 120), 2)
            for sd in (-1, 1):
                if o.get("pouches"):
                    pk = path([('M', (S - 80) * sd, WAIST_Y + 50), ('L', (S - 20) * sd, WAIST_Y + 50), ('L', (S - 24) * sd, WAIST_Y + 150), ('L', (S - 76) * sd, WAIST_Y + 150), ('Z',)])
                    fill(c, pk, o["belt"]); stroke(c, pk, LINE, 3)
    if o.get("sword"):
        if side:
            c.save(); c.translate(-50, WAIST_Y + 50); c.rotate(14)
        else:
            c.save(); c.translate(-S + 30, WAIST_Y + 40); c.rotate(8)
        sc = path([('M', -16, 0), ('L', 16, 0), ('L', 13, 620), ('L', 0, 652), ('L', -13, 620), ('Z',)]); fill(c, sc, '#2A2420'); stroke(c, sc, LINE, 3.5)
        stroke(c, path([('M', -14, 570), ('L', 14, 570)]), C('#8A7A5A'), 5)
        gd = path([('M', -48, -6), ('L', 48, -6), ('L', 44, 10), ('L', -44, 10), ('Z',)]); fill(c, gd, '#7A7468'); stroke(c, gd, LINE, 3)
        hl = path([('M', -10, -10), ('L', 10, -10), ('L', 9, -140), ('L', -9, -140), ('Z',)]); fill(c, hl, '#3A2A22'); stroke(c, hl, LINE, 3)
        for k_ in range(5): stroke(c, path([('M', -9, -24 - k_ * 24), ('L', 9, -34 - k_ * 24)]), C('#6A5A4A'), 2.5)
        c.drawCircle(0, -150, 14, skia.Paint(Color=C('#7A7468'), AntiAlias=True)); c.restore()
    if o.get("pendant") and not side:
        stroke(c, path([('M', -50, SH_Y - 26), ('Q', 0, SH_Y + 120, 50, SH_Y - 26)]), C('#B8A47A'), 3)
        c.save(); c.translate(0, SH_Y + 150)
        st_ = path([(('M' if i == 0 else 'L'), math.sin(i * math.pi / 4) * (40 if i % 2 == 0 else 15), -math.cos(i * math.pi / 4) * (40 if i % 2 == 0 else 15)) for i in range(8)] + [('Z',)])
        fill(c, st_, '#C8B080'); stroke(c, st_, LINE, 2.5)
        c.drawCircle(0, 0, 13, skia.Paint(Color=C('#4A8AD8'), AntiAlias=True)); c.drawCircle(-4, -4, 4, skia.Paint(Color=C('#FFFFFF', 200), AntiAlias=True)); c.restore()

def draw_full(c, key, t, x, y, s, pose="idle", walk=None, emotion=None, look=(0, 0), blink=0.0, talk=0.0, head_tilt=0.0, extra=None,
              sit=False, turn=0.0, reach=None, arms=("L", "R"), body=True, chair=False, bed=False, outfit=None, items=None, back=False, tremble=0.0):
    """Front view (back=True: seen from behind). walk = phase (cycles at 1.0) when walking toward the camera. sit: seated on a chair (upper body drops 470).
    turn: 3/4 view (-1..1). reach: {"L"|"R": (x, y[, open])} hand targets in this character's unscaled coordinates (IK).
    arms/body: draw only some parts (to layer two characters: A body+one arm, B, then A's other arm)."""
    ch = dict(A.CHARS[key], **(extra or {})); o = dict(OUTFIT.get(key, OUTFIT["minato"]), **(OUTFITS.get(outfit, outfit) if outfit else {})); P = POSES[pose] if isinstance(pose, str) else pose
    skin = ch["skin"]; fem = ch["sex"] == "f"; k = .86 if fem else 1.0
    c.save(); c.translate(x, y); c.scale(s, s)
    ph = (walk % 1.0) if walk is not None else None
    bob = -abs(math.sin(ph * 2 * math.pi)) * 22 if ph is not None else math.sin(t * 2.1) * 3
    sway = math.sin(ph * 2 * math.pi) * 8 if ph is not None else 0
    sk = max(0.0, min(1.0, float(sit or 0))) if not bed else 1.0; D = 470 * sk
    c.translate(sway, bob)
    if chair and body: chair_front(c)
    if bed:
        sit = 1; ph = None
        if body: bed_back(c)
    tk = 1 - .13 * abs(turn); c.scale(tk, 1); c.translate(-14 * turn, 0)
    if body and not bed:
        c.drawOval(skia.Rect(-210, -30 - bob, 210, 30 - bob), skia.Paint(Color=skia.Color(0, 0, 0, 70), AntiAlias=True, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 14)))
        if o.get("cloak") and not back and sk < .5: cloak_back_panel(c, o, t, 185 * k, ph)
        # ---- legs
        for side in (-1, 1):
            hx = 72 * side * k
            col = o.get("pants") or o.get("legs", skin); w0, w1, w2 = (78 * k, 62 * k, 50 * k) if o.get("pants") else (52, 40, 30)
            if sk > 0:      # blend standing -> seated (feet stay planted, hips drop, knees come toward the camera)
                L2 = lambda a, b: a + (b - a) * sk
                hip = (hx, HIP_Y + D); kx, ky = L2(hx + 8 * side, hx * 1.25 + 10 * side), L2(KNEE_Y, HIP_Y + 470 + 110); ax, ay = L2(hx + 6 * side, hx * 1.15 + 6 * side), ANK_Y; scale = 1.0
                tapered(c, (kx, ky), (ax, ay), w1, w2, col)
                tapered(c, hip, (kx, ky - 10), w0 * 1.08, w1 * 1.18, col)
                stroke(c, path([('M', kx - w1 * .8, ky - 6), ('Q', kx, ky + 20, kx + w1 * .8, ky - 6)]), C(LINE, 130), 3)
            else:
                if ph is not None:
                    st = math.sin(ph * 2 * math.pi + (0 if side < 0 else math.pi))
                    fy = -bob + st * 26 + (max(0, -st) * -60); kx = hx + 18 * side + max(0, -st) * 22 * side
                    ky = KNEE_Y + max(0, -st) * 40; scale = 1 + st * .05
                else:
                    fy, kx, ky, scale = 0, hx + 8 * side, KNEE_Y, 1.0
                ax, ay = hx + 6 * side, ANK_Y + fy
                tapered(c, (hx, HIP_Y), (kx, ky), w0, w1, col); tapered(c, (kx, ky), (ax, ay), w1, w2, col)
            shoe = path([('M', ax - 52 * scale, ay - 10), ('C', ax - 60 * scale, ay + 46, ax + 60 * scale, ay + 46, ax + 52 * scale, ay - 10),
                         ('Q', ax, ay - 34, ax - 52 * scale, ay - 10), ('Z',)])
            fill(c, shoe, o["shoes"]); stroke(c, shoe, LINE, 4)
            fill(c, path([('M', ax - 30, ay + 4), ('Q', ax, ay - 10, ax + 30, ay + 4), ('Q', ax, ay + 2, ax - 30, ay + 4), ('Z',)]), C('#FFFFFF', 40))
    c.translate(0, D)
    S = 185 * k; L_ = o["coat_len"]
    L_ = L_ + (min(L_, HIP_Y + 60) - L_) * sk
    if body and ch["style"] in ("long", "bun") and not back:     # back hair sits behind the torso
        c.save(); c.translate(0, HEAD_Y - (ch.get('head_k', 1) - 1) * 130); c.scale(1 / tk, 1); c.scale(HEAD_K * ch.get('head_k', 1), HEAD_K * ch.get('head_k', 1)); c.rotate(head_tilt); c.translate(10 * turn, 0)
        turned(c, turn, lambda cv: A.draw_hair_back(cv, ch, t), box=(-300, -330, 300, 560)); c.restore()
    if body:
        if o.get("skirt"):
            if sk > .5:
                sk_p = path([('M', -150 * k, WAIST_Y), ('L', 150 * k, WAIST_Y), ('C', 200, WAIST_Y + 120, 220, HIP_Y + 100, 200, HIP_Y + 150), ('Q', 0, HIP_Y + 175, -200, HIP_Y + 150), ('C', -220, HIP_Y + 100, -200, WAIST_Y + 120, -150 * k, WAIST_Y), ('Z',)])
            else:
                sk_p = path([('M', -150 * k, WAIST_Y), ('L', 150 * k, WAIST_Y), ('C', 210, -700, 230, -560, 240 + sway, -470), ('Q', 0, -440, -240 + sway, -470), ('C', -230, -560, -210, -700, -150 * k, WAIST_Y), ('Z',)])
            fill(c, sk_p, o["skirt"]); stroke(c, sk_p, LINE, 4.5)
            if sk <= .5:
                for kx_ in (-120, -40, 40, 120): stroke(c, path([('M', kx_ * .6, WAIST_Y + 40), ('Q', kx_ * .9, -700, kx_ * 1.4 + sway, -480)]), C(LINE, 90), 2.5)
        torso = path([('M', -40, SH_Y - 30), ('C', -90 * k, SH_Y - 24, -S + 25, SH_Y - 10, -S, SH_Y + 40), ('C', -S - 8, SH_Y + 200, -S + 20, WAIST_Y - 120, -S + 30 - (20 if L_ < -900 else -20), WAIST_Y + 40),
                      ('L', -S + (10 if L_ > -900 else 40), L_), ('Q', 0, L_ + 24, S - (10 if L_ > -900 else 40), L_), ('L', S - 30 + (20 if L_ < -900 else -20), WAIST_Y + 40),
                      ('C', S - 20, WAIST_Y - 120, S + 8, SH_Y + 200, S, SH_Y + 40), ('C', S - 25, SH_Y - 10, 90 * k, SH_Y - 24, 40, SH_Y - 30), ('Z',)])
        fill(c, torso, o["top"])
        if back:     # seen from behind: a centre seam, the collar band and shoulder-blade shading instead of lapels and tie
            for sd in (-1, 1): stroke(c, path([('M', 60 * sd, SH_Y + 40), ('Q', 130 * sd, SH_Y + 120, 140 * sd, SH_Y + 300)]), C(LINE, 60), 2.5)     # shoulder-blade folds
            stroke(c, path([('M', 0, SH_Y - 20), ('L', 0, L_ + 10)]), C(LINE, 120), 3)
            if L_ > WAIST_Y + 80 and not fem: stroke(c, path([('M', 0, WAIST_Y + 120), ('L', 0, L_ + 10)]), C(LINE, 200), 4)          # back vent
            col_ = path([('M', -70, SH_Y - 34), ('Q', 0, SH_Y - 60, 70, SH_Y - 34), ('L', 76, SH_Y + 6), ('Q', 0, SH_Y - 18, -76, SH_Y + 6), ('Z',)]); fill(c, col_, o["top_sh"]); stroke(c, col_, LINE, 3.5)
        inner = path([('M', -42, SH_Y - 30), ('L', 0, SH_Y + 90), ('L', 42, SH_Y - 30), ('Z',)])
        if not fem: inner = path([('M', -46, SH_Y - 30), ('L', -30, WAIST_Y + 40), ('L', 30, WAIST_Y + 40), ('L', 46, SH_Y - 30), ('Z',)])
        if not back: fill(c, inner, o["inner"])
        if o.get("tie") and not back:
            t_ = path([('M', -11, SH_Y - 14), ('L', 11, SH_Y - 14), ('L', 17, SH_Y + 200), ('L', 0, SH_Y + 226), ('L', -17, SH_Y + 200), ('Z',)]); fill(c, t_, o["tie"]); stroke(c, t_, LINE, 3)
        if ch.get("chain") and not back:
            for i in range(15): a_ = math.pi * (.15 + .7 * i / 14); c.drawCircle(math.cos(a_) * 34, SH_Y - 20 + math.sin(a_) * 60, 4.2, skia.Paint(Color=C('#E8C25A'), AntiAlias=True))
        for sd in ((-1, 1) if not back else ()):
            lap = path([('M', 44 * sd, SH_Y - 30), ('C', 70 * sd, SH_Y - 20, 96 * sd, SH_Y, 104 * sd, SH_Y + 30), ('L', 60 * sd, SH_Y + 70), ('L', 30 * sd, WAIST_Y + 40), ('L', 46 * sd, SH_Y - 30), ('Z',)])
            fill(c, lap, o["top_sh"]); stroke(c, lap, LINE, 3.5)
        if not fem and not back: stroke(c, path([('M', -34, WAIST_Y + 40), ('L', -34 * 1.1, L_ + 10)]), C(LINE, 150), 3); stroke(c, path([('M', 34, WAIST_Y + 40), ('L', 34 * 1.1, L_ + 10)]), C(LINE, 150), 3)
        c.save(); c.clipPath(torso, doAntiAlias=True)
        fill(c, path([('M', 60, SH_Y + 120), ('C', 120, SH_Y + 90, S - 10, SH_Y + 100, S + 30, SH_Y + 110), ('L', S + 30, 0), ('L', 100, 0), ('Z',)]), skia.Color(0, 0, 0, 50))
        if turn: fill(c, path([('M', -S - 40, SH_Y - 60), ('L', -S + 90, SH_Y - 60), ('L', -S + 60, 200), ('L', -S - 40, 200), ('Z',)]) if turn > 0 else
                        path([('M', S + 40, SH_Y - 60), ('L', S - 90, SH_Y - 60), ('L', S - 60, 200), ('L', S + 40, 200), ('Z',)]), skia.Color(0, 0, 0, int(50 * abs(turn))))
        c.restore()
        stroke(c, torso, LINE, 5)
        if o.get("vest") and not back:      # waistcoat under the jacket (three-piece suit)
            v_ = path([('M', -40, SH_Y + 20), ('L', 0, SH_Y + 150), ('L', 40, SH_Y + 20), ('L', 60, WAIST_Y + 30), ('L', 0, WAIST_Y + 70), ('L', -60, WAIST_Y + 30), ('Z',)])
            fill(c, v_, o["vest"]); stroke(c, v_, LINE, 3)
            for k_ in range(3): c.drawCircle(0, SH_Y + 220 + k_ * 110, 6, skia.Paint(Color=C('#8A8A90'), AntiAlias=True))
            if o.get("tie"): fill(c, path([('M', -11, SH_Y - 14), ('L', 11, SH_Y - 14), ('L', 8, SH_Y + 140), ('L', -8, SH_Y + 140), ('Z',)]), o["tie"])
        if o.get("apron"):
            if back:       # the ties: a bow at the small of the back
                stroke(c, path([('M', -S + 40, WAIST_Y - 30), ('L', S - 40, WAIST_Y - 30)]), C(o["apron"]), 14)
                for sd in (-1, 1):
                    bw = path([('M', 0, WAIST_Y - 30), ('Q', 50 * sd, WAIST_Y - 80, 70 * sd, WAIST_Y - 30), ('Q', 50 * sd, WAIST_Y + 10, 0, WAIST_Y - 30), ('Z',)]); fill(c, bw, o["apron"]); stroke(c, bw, LINE, 3)
                    stroke(c, path([('M', 0, WAIST_Y - 30), ('Q', 20 * sd, WAIST_Y + 60, 30 * sd, WAIST_Y + 120)]), C(o["apron"]), 10)
            else:
                ap = path([('M', -80, SH_Y + 110), ('L', 80, SH_Y + 110), ('L', 90, WAIST_Y - 40), ('L', S - 10, WAIST_Y - 20), ('L', S + 10, -560), ('Q', 0, -540, -S - 10, -560),
                           ('L', -S + 10, WAIST_Y - 20), ('L', -90, WAIST_Y - 40), ('Z',)])
                fill(c, ap, o["apron"]); stroke(c, ap, LINE, 3.5)
                for sd in (-1, 1): stroke(c, path([('M', 80 * sd, SH_Y + 110), ('L', 70 * sd, SH_Y - 30)]), C(o["apron"]), 12)
                pk = path([('M', -70, WAIST_Y + 60), ('L', 70, WAIST_Y + 60), ('L', 66, WAIST_Y + 180), ('L', -66, WAIST_Y + 180), ('Z',)]); stroke(c, pk, C(LINE, 150), 2.5)
                stroke(c, path([('M', 0, WAIST_Y + 60), ('L', 0, WAIST_Y + 180)]), C(LINE, 150), 2.5)
        if not back: draw_gear(c, o, S)
        if o.get("cloak") and not back: cloak_front_flaps(c, o, t, S, ph)
        if o.get("stetho") and not back:
            stroke(c, path([('M', -70, SH_Y - 20), ('C', -110, SH_Y + 160, -60, SH_Y + 330, -20, SH_Y + 380)]), C('#2A2C30'), 9)
            stroke(c, path([('M', 70, SH_Y - 20), ('C', 110, SH_Y + 160, 60, SH_Y + 300, 30, SH_Y + 360)]), C('#2A2C30'), 9)
            c.drawCircle(-14, SH_Y + 392, 22, skia.Paint(Color=C('#B8BEC6'), AntiAlias=True)); c.drawCircle(-14, SH_Y + 392, 22, skia.Paint(Color=C(LINE), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=3))
    if bed and body:
        c.save(); c.translate(0, -D); bed_blanket(c); c.restore()
    # ---- arms (arms listed in P["front"] are drawn after the head: hands over the face)
    front_arms = P.get("front", "") if not back else ""
    def draw_arms(which):
        for side, sk_ in ((-1, "L"), (1, "R")):
            if sk_ not in arms or sk_ not in which: continue
            sh_a, el_b = P[sk_]
            if sk > 0 and P.get("rest", pose == "idle"): sh_a, el_b = sh_a + (2 - sh_a) * sk, el_b + (-28 - el_b) * sk     # forearms come to rest on the lap
            if ph is not None and not P.get("pockets"):
                sw = math.sin(ph * 2 * math.pi + (math.pi if side < 0 else 0))
                sh_a, el_b = 10 - 4 * sw, -8 - 14 * max(0, sw)
            sx = (S - 18) * side; sy = SH_Y + 40
            rt = (reach or {}).get(sk_)
            if rt:
                tx, ty = (rt[0] + 14 * turn) / tk, rt[1] - D - bob
                pts, end = ik((sx, sy), (tx, ty), 330, 290, side)
            else:
                pts, end = fk((sx, sy), [sh_a * side, el_b * side], [330 * P.get(sk_ + "_len", 1.0), 290])
            if P.get("pockets") and not rt:
                pts = [(sx, sy), (sx + 30 * side, sy + 320), (sx - 40 * side, WAIST_Y + 120)]
            limb(c, pts, 64 * k, o["top"])
            cuff = pts[-1]
            if P.get("pockets") and not rt:
                fill(c, path([('M', cuff[0] - 50, cuff[1] - 10), ('L', cuff[0] + 50, cuff[1] - 10), ('L', cuff[0] + 46, cuff[1] + 16), ('L', cuff[0] - 46, cuff[1] + 16), ('Z',)]), o["top_sh"])
                continue
            shp = (rt[2] if rt and len(rt) > 2 and isinstance(rt[2], str) else "open" if rt and len(rt) > 2 and rt[2] else "grip" if rt else
                   ("grip" if items and items.get(sk_) else None) or P.get(sk_ + "_hand") or ("point" if P.get(sk_ + "_point") else "open" if P.get(sk_ + "_open") else "relax"))
            hand(c, cuff[0], cuff[1] - 6, end, skin, .95, -side if P.get(sk_ + "_flip") else side, shape=shp, tremble=tremble, t=t + side * .37)
            if items and items.get(sk_): draw_item(c, items[sk_], cuff[0], cuff[1] + 40, end)
    draw_arms([a for a in ("L", "R") if a not in front_arms])
    if body and o.get("cloak"):
        if back: cloak_back_full(c, o, t, S, ph)
        cloak_hood(c, o, S, back)
    if body:
        c.save(); c.translate(0, HEAD_Y - (ch.get('head_k', 1) - 1) * 130); c.scale(1 / tk, 1); c.scale(HEAD_K * ch.get('head_k', 1), HEAD_K * ch.get('head_k', 1))
        c.rotate(head_tilt); c.translate(10 * turn, 0)
        def head(cv=None):
            cv = cv or c
            nx = -24 * turn
            neck = path([('M', -28 + nx, 95), ('L', -30 + nx * .4, 200), ('L', 30 + nx * .4, 200), ('L', 28 + nx, 95), ('Z',)]); fill(cv, neck, skin)
            fill(cv, path([('M', -30 + nx, 110), ('Q', nx, 165, 30 + nx, 110), ('L', 30 + nx * .4, 180), ('Q', nx * .4, 192, -30 + nx * .4, 180), ('Z',)]), ch["skin_sh"])
            stroke(cv, path([('M', -28 + nx, 112), ('L', -30 + nx * .4, 196)]), LINE, 4); stroke(cv, path([('M', 28 + nx, 112), ('L', 30 + nx * .4, 196)]), LINE, 4)
            if back: A.draw_head_back(cv, ch, t); return
            A.draw_face(cv, ch, t, blink, None, look, emotion, talk)
            A.draw_hair_front(cv, ch, t)
            if ch.get("cap"): A.draw_cap(cv, ch)
            if ch.get("bandage"): A.draw_bandage(cv, ch)
        turned(c, turn, head)
        c.restore()
    if front_arms: draw_arms(front_arms)
    c.restore()

def shoulder_at(x, y, s, side, fem=False, sit=False):
    """World position of a front-rig character's shoulder top (for a hand placed on it)."""
    k = .86 if fem else 1.0
    return x + (185 * k - 12) * side * s, y + (SH_Y + 0 + 470 * float(sit or 0)) * s
# ====================================================================== SIDE RIG (profile, facing right)
def profile_head(c, ch, t, blink=0.0, emotion=None, talk=0.0, wind=0.0):
    ex = A.EXPR.get(emotion or "neutral", A.EXPR["neutral"]); fem = ch["sex"] == "f"; skin = ch["skin"]
    st = ch["style"]; sway = math.sin(t * 1.6) * 3
    # back hair masses (behind the skull and the neck)
    if st in ("long", "side_long") or (fem and st not in ("bun", "crop")):
        ln = 330 if st == "long" else 110 if st == "bob" else 170
        bk = path(_wind([('M', 30, -196), ('C', -120, -200, -196, -90, -186, 40), ('C', -180, 150 + ln * .2, -150 + sway, ln - 40, -128 + sway, ln + 40),
                   ('L', -110 + sway, ln - 10), ('L', -86 + sway, ln + 28), ('L', -74 + sway * .6, ln - 30), ('L', -52 + sway * .5, ln + 4),
                   ('C', -50, ln - 120, -40, 140, -30, 60), ('Z',)], wind, ln, t))
        if st == "bob":      # smooth, cut straight at the jaw line, ends turned under
            bk = path(_wind([('M', 30, -196), ('C', -120, -200, -194, -90, -186, 10), ('C', -182, 80, -166, 124, -130, 138), ('Q', -80, 148, -30, 130), ('L', -30, 60), ('Z',)], wind, 120, t))
        fill(c, bk, ch["hair"]); fill(c, bk, C('#000000', 40)); stroke(c, bk, LINE, 4)
    if st == "bun":
        b = skia.Path(); b.addCircle(-92, -178, 52); fill(c, b, ch["hair"]); stroke(c, b, LINE, 4)
        stroke(c, path([('M', -132, -192), ('Q', -92, -160, -52, -186)]), C(LINE, 150), 3)
    # skull + nape (skin under the hair; the nape shows below short hair)
    skull = skia.Path(); skull.addCircle(-30, -50, 120); fill(c, skull, skin)
    # face profile (nose to the right)
    face = path([('M', -20, -150), ('C', 60, -158, 104, -100, 100, -30), ('C', 100, 0, 104, 22, 114, 46), ('Q', 124, 58, 119, 64), ('Q', 113, 70, 105, 70),
                 ('C', 108, 84, 104, 92, 106, 100), ('Q', 100, 108, 104, 116), ('C', 100, 140, 86, 150, 62, 152), ('C', 40, 150, 10, 132, -10, 110),
                 ('L', -30, 60), ('C', -90, 40, -110, -60, -20, -150), ('Z',)])
    fill(c, face, skin)
    c.save(); c.clipPath(face, doAntiAlias=True)
    fill(c, path([('M', -120, -200), ('L', 140, -200), ('L', 140, -60), ('Q', 40, -40, -120, -70), ('Z',)]), ch["skin_sh"])
    fill(c, path([('M', -40, 60), ('C', 10, 130, 50, 150, 70, 160), ('L', -60, 200), ('Z',)]), ch["skin_sh"]); c.restore()
    stroke(c, face, LINE, 4.5)
    # eye (profile): the same big anime eye as the front view, seen from the side ("<" shape, iris near the front)
    ok = ex.get("open", 1.0) * (1 - blink); old = bool(ch.get("age"))
    if ex.get("squeeze") or ex.get("happy") or ok < .14:
        stroke(c, path([('M', 46, 32), ('Q', 70, 40 if not ex.get("happy") else 18, 92, 28)]), LINE, 5.5)
    else:
        H_ = ((27 if fem else 20) - (5 if old else 0)) * ok
        w_ = path([('M', 46, 32), ('C', 58, 32 - H_ * 1.05, 80, 30 - H_ * 1.15, 94, 20 - H_ * .25), ('L', 92, 32 + H_ * .3),
                   ('C', 84, 30 + H_ * .95, 60, 34 + H_ * .7, 46, 32), ('Z',)])
        c.save(); c.clipPath(w_, doAntiAlias=True); fill(c, w_, '#FFFFFF')
        lk = ex.get("look", (0, 0)); ps = ex.get("pupil", 1.0); ix, iy = 80 + lk[0] * .4, 32 + lk[1]
        ry = (24 if fem else 20) * ps ** .5; rx = 11 * ps ** .5
        ir = skia.Path(); ir.addOval(skia.Rect(ix - rx, iy - ry, ix + rx, iy + ry))
        c.drawPath(ir, skia.Paint(Shader=skia.GradientShader.MakeLinear([(ix, iy - ry), (ix, iy + ry)], [C(LINE), C(ch["eyes"]), C(ch["eyes"])], [0, .45, 1]), AntiAlias=True))
        pu = skia.Path(); pu.addOval(skia.Rect(ix - 4 * ps, iy - 8 * ps, ix + 4 * ps, iy + 8 * ps)); fill(c, pu, LINE)
        fill(c, path([('M', 40, 0), ('L', 100, 0), ('L', 100, 30 - H_ * .5), ('Q', 70, 30 - H_ * .3, 40, 32 - H_ * .4), ('Z',)]), C('#8A93B0', 90))   # lid shadow
        hls = [(-3, -9, 4.6), (3, 7, 2.2)] if ps > .6 else [(-2, -4, 2.2)]
        if ex.get("shine"):
            j = math.sin(t * 23) * 1.2; hls = [(-3 + j, -9, 5.5), (3, 7 + j, 3), (-1, 10, 2)]
            fill(c, path([('M', 40, 32 + H_ * .35), ('Q', 70, 34 + H_ * .5 + math.sin(t * 9) * 1.5, 100, 30 + H_ * .3), ('L', 100, 60), ('L', 40, 60), ('Z',)]), C('#DDF2FF', 150))
        for dx, dy, r in hls: c.drawCircle(ix + dx, iy + dy, r, skia.Paint(Color=C('#FFFFFF'), AntiAlias=True))
        c.restore()
        stroke(c, path([('M', 44, 33), ('C', 58, 32 - H_ * 1.1 - 3, 80, 30 - H_ * 1.2 - 3, 96, 19 - H_ * .25)]), LINE, 8.5 if fem else 7)     # upper lash line
        if fem: stroke(c, path([('M', 46, 30), ('L', 34, 22)]), LINE, 5)
        stroke(c, path([('M', 58, 34 + H_ * .6), ('Q', 76, 32 + H_ * .85, 90, 32 + H_ * .35)]), C(LINE, 160), 2.2)                 # lower lid
        if ch.get("bags"): stroke(c, path([('M', 56, 40 + H_), ('Q', 72, 44 + H_, 88, 38 + H_)]), C(ch["skin_sh"]), 2.5)
    if ch.get("glasses"):
        lens = skia.RRect.MakeRectXY(skia.Rect(56, 10, 96, 52), 10, 10)
        c.drawRRect(lens, skia.Paint(Color=C('#DDEEFF', 40), AntiAlias=True)); c.drawRRect(lens, skia.Paint(Color=C('#3A3E46'), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=4))
        stroke(c, path([('M', 56, 26), ('L', -4, 20)]), C('#3A3E46'), 4)
    # mouth
    mk = ex.get("mouth", "line")
    if talk > .05 or mk in ("shout", "o", "smile_open", "sob", "grit_open"):
        op = max(talk, .7 if mk in ("shout", "sob") else .4)
        m = path([('M', 104, 98), ('L', 86, 100), ('Q', 92, 100 + 22 * op, 102, 100 + 14 * op), ('Z',)]); fill(c, m, '#6E3030'); stroke(c, m, LINE, 2.5)
    elif mk in ("smile", "smirk", "grin"): stroke(c, path([('M', 102, 100), ('Q', 94, 104, 86, 96)]), LINE, 3)
    elif mk == "frown": stroke(c, path([('M', 102, 100), ('Q', 94, 96, 86, 102)]), LINE, 3)
    else: stroke(c, path([('M', 102, 100), ('L', 88, 100)]), LINE, 3)
    if ex.get("tears"):
        tr = path([('M', 60, 44), ('C', 56, 80, 64, 110, 58, 140), ('L', 64, 140), ('C', 70, 110, 62, 80, 66, 44), ('Z',)]); fill(c, tr, C('#BFE6FF', 180))
    if ex.get("blush") or fem:
        c.drawOval(skia.Rect(46, 58, 84, 74), skia.Paint(Color=C('#F07A7A', 90), AntiAlias=True, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 5)))
    # hair cap: a round skull mass that runs down to the nape, with locks falling over the forehead and the temple
    cap = path([('M', -150, 76), ('C', -196, -90, -96, -206, 22, -200), ('C', 104, -194, 132, -120, 114, -44), ('L', 96, -52),
                ('C', 74, -96, 20, -100, -2, -54), ('L', -4, 14), ('L', -34, -2), ('C', -52, 30, -70, 84, -92, 112), ('Q', -126, 112, -150, 76), ('Z',)])
    L = [cap, A.blade(70, -150, 118, -24, 30, 6), A.blade(30, -160, 86, -40, 28, 4), A.blade(-6, -110, 4, -6, 16, -4)]     # fringe + sideburn
    if st == "messy":
        for a in [(-100, -130, -184, -126, 30), (-120, -50, -198, -16, 28), (-120, 20, -186, 70, 24), (-40, -170, -66, -228, 22), (30, -176, 52, -224, 16)]:
            L.append(spike(a[0], a[1], a[2] + sway * .5, a[3], a[4]))
        L.append(A.blade(90, -130, 126 + sway * .4, 0, 22, 4))
    elif st == "part_right":
        L.append(path([('M', -110, -160), ('C', 0, -214, 130, -180, 124, -70), ('L', 100, -80), ('C', 80, -140, 20, -170, -110, -140), ('Z',)]))
        for a in [(-120, -60, -190, -10, 20), (-120, 20, -180, 70, 18)]: L.append(spike(*a))
    elif st == "long":
        L.append(A.blade(80, -140, 124 + sway * .4, 0, 28, 6))
        L.append(path(_wind([('M', -20, -60), ('C', -30, 60, -20 + sway, 200, -40 + sway, 290), ('L', -8 + sway, 250), ('C', 10, 160, 14, 40, 16, -70), ('Z',)], wind, 330, t)))   # lock in front of the ear
    elif st == "bun":
        L[0] = path([('M', -150, 60), ('C', -196, -90, -96, -206, 22, -200), ('C', 104, -194, 132, -120, 114, -44), ('L', 96, -52),
                     ('C', 74, -96, 20, -100, -2, -54), ('L', -4, 14), ('L', -34, -2), ('C', -60, 30, -90, 60, -150, 60), ('Z',)])
    elif st == "slick":
        L = [path([('M', -150, 70), ('C', -196, -90, -96, -210, 22, -204), ('C', 96, -198, 118, -150, 108, -96), ('C', 50, -120, 0, -100, -4, -40),
                   ('L', -4, 14), ('L', -34, -2), ('C', -52, 30, -70, 84, -92, 106), ('Q', -126, 106, -150, 70), ('Z',)])]
    elif st == "side_long":
        for a in [(80, -130, 130 + sway * .4, 40, 34), (-100, -110, -200, -40, 26), (-120, -20, -196, 60, 22)]: L.append(spike(*a))
    elif st == "bob":       # a curtain of hair over the ear down to the jaw
        L.append(path(_wind([('M', -90, -80), ('C', -110, 20, -100, 100, -90 + sway * .4, 136), ('Q', -30, 146, 20, 128), ('C', 16, 60, 18, 0, 20, -80), ('Z',)], wind, 120, t)))
    elif st == "crop":
        L = [path([('M', -146, 50), ('C', -190, -90, -96, -200, 22, -196), ('C', 96, -192, 124, -130, 108, -70), ('L', 92, -76),
                   ('C', 70, -110, 20, -108, 0, -60), ('L', -4, 10), ('L', -34, -2), ('C', -60, 30, -90, 60, -146, 50), ('Z',)])]
    FR = {   # the fringe over the forehead, matching the front view: zig-zag tips down to the brows
        "messy": [(-20, -150), (112, -96), (118, -40), (102, -16), (106, 8), (88, -22), (74, 14), (62, -26), (42, 6), (34, -40), (10, -20), (-4, -70)],
        "long": [(-20, -150), (112, -96), (116, -40), (110, 0), (98, -30), (88, 4), (76, -32), (62, 0), (50, -34), (34, -8), (24, -40), (-2, -60)],
        "part_right": [(-20, -150), (116, -110), (126, -60), (118, -18), (104, -44), (92, -24), (80, -56), (56, -40), (30, -70), (-4, -70)],
        "side_long": [(-20, -150), (116, -100), (124, -40), (122, 40), (104, -6), (90, -36), (60, -30), (30, -60), (-4, -70)],
        "bob": [(-20, -150), (112, -98), (118, -40), (114, -10), (102, -24), (90, -6), (76, -24), (56, -8), (40, -30), (20, -40), (-4, -70)],
        "crop": [(-20, -150), (108, -110), (112, -70), (98, -50), (84, -70), (64, -56), (40, -76), (-4, -80)],
    }.get(st)
    if FR:
        pts = [(x + (sway * .3 if y > -60 else 0), y) for x, y in FR]
        L.append(path([('M', *pts[0])] + [('L', *p) for p in pts[1:]] + [('Z',)]))
    hair = A.union(L)
    b = hair.getBounds()
    c.drawPath(hair, skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, b.top()), (0, b.bottom())], [C(ch["hair_hi"]), C(ch["hair"]), C(ch["hair"])], [0, .35, 1]), AntiAlias=True))
    c.save(); c.clipPath(hair, doAntiAlias=True)
    fill(c, path([('M', -170, -40), ('C', -150, 40, -110, 100, -60, 120), ('L', -200, 200), ('Z',)]), C('#000000', 45))                   # shade at the nape
    stroke(c, path([('M', -150, -126), ('Q', -40, -186, 80, -150)]), C('#FFFFFF', 80), 16)                                                    # sheen band
    for a in [(-120, -30, -40, -150), (-90, 40, 0, -120), (20, -170, 90, -60)]: stroke(c, path([('M', a[0], a[1]), ('Q', (a[0] + a[2]) / 2 - 20, (a[1] + a[3]) / 2, a[2], a[3])]), C(LINE, 70), 3)
    c.restore()
    stroke(c, hair, LINE, 4.2)
    # ear (in front of the hair)
    if st != "bob":
        ear = path([('M', -4, 8), ('C', -40, -4, -50, 56, -8, 66), ('Z',)]); fill(c, ear, skin); stroke(c, ear, LINE, 3.5)
        stroke(c, path([('M', -14, 22), ('Q', -32, 30, -16, 50)]), C(ch["skin_sh"]), 4)
    if ch.get("age"):          # grey streaks (as in the front view)
        c.save(); c.clipPath(hair, doAntiAlias=True)
        for x in (-110, -70, -30, 20): stroke(c, path([('M', x + 40, -196), ('Q', x - 10, -130, x - 40, -40)]), C('#A8A2A4', 210), 2.4)
        c.restore()
    bi, bo = ex.get("brow", (0, 0)); ba = ch.get("brow_angle", 0)        # brows sit over the fringe, like the front view
    stroke(c, path([('M', 50, -6 + ba * .5 + bo * .6), ('Q', 72, -14 + (bi + bo) * .3, 96, -10 - ba * .2 + bi * .6)]), LINE, 4.5)
    if ch.get("age"): stroke(c, path([('M', 104, 74), ('Q', 92, 90, 96, 108)]), C(ch["skin_sh"]), 2.4)
    if ch.get("cap"):
        cp = path([('M', -80, -170), ('Q', 10, -214, 84, -164), ('L', 70, -118), ('Q', 0, -146, -66, -128), ('Z',)]); fill(c, cp, '#FFFFFF'); stroke(c, cp, LINE, 3.5)
        stroke(c, path([('M', -30, -170), ('L', -24, -138)]), C('#D04848'), 8); stroke(c, path([('M', -42, -152), ('L', -12, -156)]), C('#D04848'), 8)
    if ch.get("bandage"):
        band = path([('M', -150, -70), ('Q', 0, -124, 110, -80), ('L', 108, -48), ('Q', 0, -92, -150, -38), ('Z',)]); fill(c, band, '#F4F4F0'); stroke(c, band, LINE, 3.5)

def _wind(cmds, wind, ln, t):
    """Blow hair back: points lower down the hair move back and up, with a flutter."""
    if not wind: return cmds
    out = []
    for cm in cmds:
        v = list(cm[1:])
        for i in range(0, len(v), 2):
            x, y = v[i], v[i + 1]; f = max(0.0, min(1.4, (y - 20) / ln))
            v[i] = x - wind * (150 * f + 16 * math.sin(t * 15 + y * .02) * f)
            v[i + 1] = y - wind * (80 * f * f + 12 * math.sin(t * 13 + x * .03) * f)
        out.append((cm[0], *v))
    return out

def walk_angles(ph):
    """Side walk cycle. Returns (thighA, kneeA, footA, thighB, kneeB, footB, armA, armB, bob)."""
    w = 2 * math.pi * ph
    def leg(p):
        thigh = 21 * math.sin(p)                                   # + = forward
        swing = max(0.0, math.sin(p + math.pi / 2))                 # bend the knee while the leg swings forward
        knee = -(8 + 52 * swing ** 1.5)
        foot = 0 if math.cos(p) > 0 else -15 * math.sin(p)
        return thigh, knee, foot
    a, b = leg(w), leg(w + math.pi)
    bob = -14 * abs(math.cos(w))
    return a, b, -17 * math.sin(w), 17 * math.sin(w), bob

def run_angles(ph):
    """Side run cycle: high knees, long stride, bent pumping arms. Returns legs A/B, arms A/B (shoulder, elbow)."""
    w = 2 * math.pi * ph
    def leg(p):
        thigh = 14 + 36 * math.sin(p)
        swing = max(0.0, math.cos(p))
        knee = -(22 + 100 * swing ** 1.2)
        foot = -22 * max(0.0, -math.sin(p)) * max(0.0, -math.cos(p)) * 2
        return thigh, knee, foot
    a, b = leg(w), leg(w + math.pi)
    return a, b, (-48 * math.sin(w), 92 + 10 * math.sin(w)), (48 * math.sin(w), 92 - 10 * math.sin(w))

THIGH_L, SHIN_L = HIP_Y * -1 + KNEE_Y, -KNEE_Y + ANK_Y

def _ank_y(th, kn):
    return HIP_Y + THIGH_L * math.cos(math.radians(th)) + SHIN_L * math.cos(math.radians(th + kn))

def chair_side(c, wood="#5A4030"):
    seat = path([('M', -190, -470), ('L', 300, -470), ('L', 300, -425), ('L', -190, -425), ('Z',)])
    for lx in (-170, 270): fill(c, path([('M', lx, -440), ('L', lx + 26, -440), ('L', lx + 22, 0), ('L', lx + 4, 0), ('Z',)]), wood)
    bk = path([('M', -200, -470), ('L', -160, -470), ('L', -150, -1280), ('Q', -180, -1300, -205, -1270), ('Z',)])
    fill(c, bk, wood); stroke(c, bk, LINE, 4); fill(c, seat, wood); stroke(c, seat, LINE, 4)
    fill(c, path([('M', -190, -470), ('L', 300, -470), ('L', 300, -460), ('L', -190, -460), ('Z',)]), C('#FFFFFF', 40))

def draw_side(c, key, t, x, y, s, facing=1, walk=None, emotion=None, blink=0.0, talk=0.0, extra=None, arm_pose=None,
              run=None, sit=False, lean=None, near_arm=None, far_arm=None, parts=("far", "body", "near"), chair=False, head_turn=0.0, outfit=None, items=None):
    """Profile rig facing +x (facing=-1 mirrors). walk/run = cycle phase. sit: on a chair (hip at knee height).
    near_arm/far_arm = (shoulder, elbow) angles from down (+ = forward). parts: draw only some layers (for hugs)."""
    ch = dict(A.CHARS[key], **(extra or {})); o = dict(OUTFIT.get(key, OUTFIT["minato"]), **(OUTFITS.get(outfit, outfit) if outfit else {})); skin = ch["skin"]; fem = ch["sex"] == "f"; k = .9 if fem else 1.0
    c.save(); c.translate(x, y); c.scale(s * facing, s)
    armA = armB = None
    if run is not None:
        (tA, kA, fA), (tB, kB, fB), armA, armB = run_angles(run % 1.0); aA = aB = 0
        low = max(_ank_y(tA, kA), _ank_y(tB, kB))
        bob = (ANK_Y - low) - 34 * max(0.0, math.sin(4 * math.pi * (run % 1.0) - .6)) ** 2
        lean = 16 if lean is None else lean
    elif walk is not None:
        (tA, kA, fA), (tB, kB, fB), aA, aB, bob = walk_angles(walk % 1.0)
    elif sit is not None and sit is not False:
        sk = max(0.0, min(1.0, float(sit)))
        Lb = lambda a, b: a + (b - a) * sk
        (tA, kA, fA), (tB, kB, fB), aA, aB, bob = (Lb(3, 86), Lb(-6, -84), 0), (Lb(-3, 80), Lb(-6, -78), 0), 0, 0, 0
        armA, armB = (Lb(4, 10), Lb(14, 30)), (Lb(-4, 6), Lb(12, 34))
        lean = (lean or 0) + 30 * math.sin(math.pi * sk) if sk < 1 else lean     # people lean forward to stand up / sit down
    else:
        (tA, kA, fA), (tB, kB, fB), aA, aB, bob = (3, -6, 0), (-3, -6, 0), 4, -4, math.sin(t * 2.1) * 3
    armA = near_arm or armA; armB = far_arm or armB
    lean = lean or 0; D = 0; shift = 0.0
    if sit is not None and sit is not False and run is None and walk is None:      # hips drop until the lower foot touches the floor; the feet stay planted
        D = ANK_Y - max(_ank_y(tA, kA), _ank_y(tB, kB))
        ax_ = lambda th, kn: THIGH_L * math.sin(math.radians(th)) + SHIN_L * math.sin(math.radians(th + kn))
        shift = ax_(86, -84) - ax_(tA, kA)
    if chair and "body" in parts: chair_side(c)
    c.translate(shift, 0)
    if "body" in parts and float(sit or 0) < .99:
        c.drawOval(skia.Rect(-190, -26, 190, 26), skia.Paint(Color=skia.Color(0, 0, 0, int(70 * (1 + min(0, bob) / 120))), AntiAlias=True, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 14)))
    c.translate(0, bob)
    hipY = HIP_Y + D
    def legdraw(th, kn, ft, far):
        pts, end = fk((0, hipY), [th, kn], [THIGH_L, SHIN_L])
        col = o.get("pants") or o.get("legs", skin)
        if o.get("pants"):
            w0, w1 = 74, 56
            lg = A.union([_seg(pts[0], pts[1], w0 * k, (w0 - 10) * k), _seg(pts[1], pts[2], (w0 - 10) * k, w1 * k)])
        else:                   # bare legs: full thigh, slim knee, a calf, a thin ankle
            kx, ky = pts[1]; ax_, ay_ = pts[2]; cm = (kx + (ax_ - kx) * .32, ky + (ay_ - ky) * .32)
            lg = A.union([_seg(pts[0], pts[1], 60 * k, 36 * k), _seg(pts[1], cm, 36 * k, 42 * k), _seg(cm, pts[2], 42 * k, 22 * k)])
        fill(c, lg, col); stroke(c, lg, LINE, 4)
        if o.get("pants"):      # a crease and a knee fold
            stroke(c, path([('M', *pts[1]), ('L', pts[2][0] + (pts[1][0] - pts[2][0]) * .1, pts[2][1] - 60)]), C(LINE, 60), 3)
        ax, ay = pts[2]
        c.save(); c.translate(ax, ay); c.rotate(-ft)
        shoe = path([('M', -46, -30), ('C', -60, 10, -50, 44, -30, 50), ('L', 120, 50), ('C', 140, 50, 146, 20, 120, 4), ('C', 80, -14, 40, -24, 30, -40), ('Z',)])
        fill(c, shoe, o["shoes"]); stroke(c, shoe, LINE, 4); fill(c, path([('M', -40, 38), ('L', 128, 38), ('L', 124, 50), ('L', -32, 50), ('Z',)]), C('#000000', 80))
        c.restore()
        if far: c.drawPath(path([('M', -400, hipY - 200), ('L', 700, hipY - 200), ('L', 700, 160), ('L', -400, 160), ('Z',)]), skia.Paint(Color=skia.Color(0, 0, 0, 55), BlendMode=skia.BlendMode.kSrcATop))
    def upper():          # lean the upper body around the hip; sitting lowers it
        c.translate(0, D); c.translate(0, HIP_Y); c.rotate(lean); c.translate(0, -HIP_Y)
    def armdraw(sw, far, ang=None):
        c.save(); upper()
        sh = (6, SH_Y + 40)
        if arm_pose == "pockets" and ang is None: pts = [sh, (30, SH_Y + 330), (60, WAIST_Y + 90)]; end = 0
        elif ang is not None and ang[0] == "ik":       # ("ik", x, y[, open]): hand target in this rig's facing-right coordinates
            gx, gy = ang[1], ang[2] - D - bob
            gx, gy = (gx * math.cos(math.radians(-lean)) - (gy - HIP_Y) * math.sin(math.radians(-lean)), gx * math.sin(math.radians(-lean)) + (gy - HIP_Y) * math.cos(math.radians(-lean)) + HIP_Y)
            pts, end = ik(sh, (gx, gy), 320, 280, -1); ang = (0, 0, ang[3] if len(ang) > 3 else True)
        elif ang is not None: pts, end = fk(sh, [ang[0], ang[1]], [320, 280])
        else: pts, end = fk(sh, [sw, 14 + max(0, sw) * 1.1], [320, 280])
        limb(c, pts, 70 * k, o["top"] if not far else o["top_sh"])
        stroke(c, path([('M', pts[1][0] - 20, pts[1][1] - 10), ('Q', pts[1][0], pts[1][1] + 6, pts[1][0] + 22, pts[1][1] - 14)]), C(LINE, 80), 3)
        if arm_pose != "pockets" or ang is not None: hand(c, pts[-1][0], pts[-1][1] - 6, end, skin, .9, 1, bool(ang and len(ang) > 2 and ang[2]))
        if items and not far and (items.get("R") or items.get("near")): draw_item(c, items.get("R") or items.get("near"), pts[-1][0], pts[-1][1] + 40, end)
        if far: c.drawPaint(skia.Paint(Color=skia.Color(0, 0, 0, 40), BlendMode=skia.BlendMode.kSrcATop))
        c.restore()
    if "body" in parts and o.get("cloak"):
        c.save(); c.translate(0, D); cloak_side(c, o, t, walk, run, front=False); c.restore()
    if "far" in parts:
        c.saveLayer(None, None); armdraw(aB, True, armB); c.restore()
        c.saveLayer(None, None); legdraw(tB, kB, fB, True); c.restore()
    if "body" in parts:
        legdraw(tA, kA, fA, False)
        c.save(); upper()
        c.save(); c.translate(0, HEAD_Y - (ch.get('head_k', 1) - 1) * 130); c.scale(HEAD_K * ch.get('head_k', 1), HEAD_K * ch.get('head_k', 1)); c.rotate((2 if (walk is not None or run is not None) else 0) * .5 - lean * .25 + head_turn * .3)
        neck = path([('M', -84, 10), ('C', -66, 130, -70, 190, -90, 250), ('L', 70, 250), ('C', 44, 200, 34, 160, 40, 118), ('L', 20, 30), ('Z',)])
        fill(c, neck, skin); c.save(); c.clipPath(neck, doAntiAlias=True); fill(c, path([('M', -90, 60), ('L', 60, 120), ('L', 60, 150), ('L', -90, 120), ('Z',)]), ch["skin_sh"]); c.restore()
        stroke(c, neck, LINE, 3.5); c.restore()
        L_ = o["coat_len"]
        if o.get("skirt"):
            if float(sit or 0) > .5:
                sk = path([('M', -100, WAIST_Y), ('L', 90, WAIST_Y), ('C', 200, HIP_Y - 40, 360, HIP_Y - 20, 470, HIP_Y + 30), ('L', 470, HIP_Y + 100), ('L', -150, HIP_Y + 90), ('C', -150, HIP_Y - 20, -120, WAIST_Y + 60, -100, WAIST_Y), ('Z',)])
            else:
                fx_, bx_, fy_, by_ = 190, -170, -470, -470
                if run is not None or walk is not None:      # the hem follows the knees
                    kn_ = [fk((0, HIP_Y), [th_], [THIGH_L])[0][1] for th_ in (tA, tB)]
                    fx_ = max(190, max(p[0] for p in kn_) + 70); bx_ = min(-170, min(p[0] for p in kn_) - 70)
                    fy_ = -470 - (fx_ - 190) * .45; by_ = -470 + (bx_ + 170) * .35 + math.sin(t * 12) * 12
                sk = path([('M', -80, WAIST_Y), ('L', 90, WAIST_Y), ('C', 150, -760, fx_ - 20, -600, fx_, fy_), ('Q', (fx_ + bx_) / 2, (fy_ + by_) / 2 + 34, bx_, by_), ('C', bx_ + 20, -600, -110, -760, -80, WAIST_Y), ('Z',)])
            fill(c, sk, o["skirt"]); stroke(c, sk, LINE, 4.5)
        if sit: L_ = L_ + (min(L_, HIP_Y + 40) - L_) * float(sit)
        fl_ = 26 if L_ < -900 else 8; bust = 26 if fem else 0
        torso = path([('M', -74, SH_Y - 40), ('C', -20, SH_Y - 62, 50, SH_Y - 52, 74, SH_Y - 30), ('C', 112 * k + bust, SH_Y + 30, 126 * k + bust, SH_Y + 170, 112 * k + bust * .4, SH_Y + 300),
                      ('C', 100, WAIST_Y - 160, 86, WAIST_Y - 40, 94, WAIST_Y + 60), ('L', 112 + fl_, L_), ('Q', -10, L_ + 10, -132 - fl_, L_), ('L', -112, WAIST_Y + 60),
                      ('C', -100, WAIST_Y - 60, -96, WAIST_Y - 220, -114, SH_Y + 280), ('C', -130 * k, SH_Y + 130, -124 * k, SH_Y - 10, -74, SH_Y - 40), ('Z',)])
        if run is not None and L_ > HIP_Y + 300:   # the coat tail flies back while running
            f1, f2 = math.sin(t * 13) * 18, math.sin(t * 9 + 1) * 24
            fl = path([('M', -110, WAIST_Y + 20), ('C', -170, WAIST_Y + 160, -240 + f1, L_ - 160, -300 + f2, L_ - 110), ('L', -250 + f2, L_ - 70), ('L', -230 + f1, L_ - 20),
                       ('L', -170 + f1, L_ - 40), ('Q', -60, L_ + 6, 40, L_ - 10), ('L', 40, WAIST_Y + 60), ('Z',)])
            fill(c, fl, o["top_sh"]); stroke(c, fl, LINE, 4)
        fill(c, torso, o["top"])
        c.save(); c.clipPath(torso, doAntiAlias=True); fill(c, path([('M', -200, SH_Y), ('L', -30, SH_Y), ('L', -40, 0), ('L', -200, 0), ('Z',)]), skia.Color(0, 0, 0, 50))
        fill(c, path([('M', 60, SH_Y - 40), ('L', 110, SH_Y - 40), ('L', 96, SH_Y + 140), ('Z',)]), C(o["inner"])); c.restore()
        stroke(c, torso, LINE, 5)
        stroke(c, path([('M', 70, SH_Y - 10), ('L', 40, SH_Y + 140), ('L', 70, WAIST_Y + 60)]), C(LINE, 150), 3)
        stroke(c, path([('M', -40, SH_Y + 60), ('Q', -10, SH_Y + 400, -30, WAIST_Y + 40)]), C(LINE, 70), 3)               # side seam / fold
        if o.get("apron"):
            ap = path([('M', 70, SH_Y + 110), ('L', 118 + bust * .4, SH_Y + 130), ('C', 120, WAIST_Y - 100, 100, WAIST_Y, 112, WAIST_Y + 40), ('L', 150, -560), ('L', 60, -560), ('L', 60, SH_Y + 120), ('Z',)])
            fill(c, ap, o["apron"]); stroke(c, ap, LINE, 3.5)
            stroke(c, path([('M', 60, WAIST_Y - 30), ('L', -112, WAIST_Y - 30)]), C(o["apron"]), 12)
        if not o.get("skirt") or L_ < WAIST_Y:
            col_ = path([('M', -86, SH_Y - 30), ('L', -76, SH_Y - 96), ('Q', -10, SH_Y - 104, 40, SH_Y - 70), ('L', 70, SH_Y - 26), ('Q', -10, SH_Y - 50, -86, SH_Y - 30), ('Z',)])
            fill(c, col_, o["top"]); fill(c, col_, C('#000000', 30)); stroke(c, col_, LINE, 3.5)
        draw_gear(c, o, 0, side=True)
        if o.get("cloak"): cloak_side(c, o, t, walk, run, front=True)
        if float(sit or 0) > .5 and not o.get("skirt") and o["coat_len"] > HIP_Y + 60:     # coat tail lying over the thigh
            ext = (o["coat_len"] - HIP_Y) * .8
            fl = path([('M', -130, HIP_Y - 30), ('L', 90, HIP_Y - 50), ('L', 60 + ext, HIP_Y - 70), ('L', 70 + ext, HIP_Y + 20), ('L', -150, HIP_Y + 70), ('Z',)])
            fill(c, fl, o["top"]); stroke(c, fl, LINE, 4)
        c.restore()
    if "near" in parts: armdraw(aA, False, armA)
    if "body" in parts:
        c.save(); upper()
        c.translate(0, HEAD_Y - (ch.get('head_k', 1) - 1) * 130); c.scale(HEAD_K * ch.get('head_k', 1), HEAD_K * ch.get('head_k', 1))
        c.rotate((2 if (walk is not None or run is not None) else 0) - lean * .5 + head_turn)
        profile_head(c, ch, t, blink, emotion, talk, 1.0 if run is not None else (.3 if walk is not None else 0.0))
        c.restore()
    c.restore()
