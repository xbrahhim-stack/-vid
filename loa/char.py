"""The LAST ONE ALIVE main character, drawn to the official reference sheet.

Units: the character stands with feet at (0, 0) and is ~1000 units tall (head top at y = -1000).
draw(c, x, y, s, pose) draws him with his feet at (x, y), scaled by s.

pose keys (all optional):
  view   'front' | 'q' (three-quarter) | 'side' | 'back'      dir  +1 faces screen-right, -1 screen-left
  hands  ((lx, ly), (rx, ry))  hand targets relative to the shoulder, or None for hanging arms
  legs   ((hip_dx, foot_dx, lift), ...) per leg (same meaning as a walk cycle frame)
  bob    vertical body offset (up is +)      lean   torso tilt in degrees
  expr   'neutral' | 'smile' | 'worried' | 'surprised' | 'scared' | 'tired' | 'determined' | 'relief' | 'sad' | 'focused'
  look   (dx, dy) eye shift in -1..1        blink  0..1
  dirt   0..1 (scuffs on the clothes)      prop   ('flashlight' | 'bottle' | 'phone' | 'radio' | 'can' | 'jug', hand index)
"""
import math
import skia

OLIVE = '#4F5A2C'; OLIVE_D = '#3C4521'; OLIVE_L = '#5E6A36'
BLACK = '#17171A'; PACK = '#1E1F22'; PACK_D = '#121214'
TROUSER = '#2A2A2D'; TROUSER_D = '#1D1D20'
SHOE = '#5B3F27'; SHOE_D = '#47301D'; SOLE = '#2B2019'
WHITE = '#FFFFFF'; SHADE = '#D9D9DB'; LINE = '#141416'
LW = 8.0
FEAT = {}
V2 = False        # Episode 02 onwards: arms grow out of the shoulders (no seam), natural elbows. Episode 01 keeps its approved poses.
DEFAULT_PAL = None

HEAD_Y = -872; HEAD_R = 122
SHOULDER_Y = -726; HEM_Y = -452; HIP_Y = -470
UPPER, LOWER = 150, 140          # arm bones
THIGH, SHIN = 210, 200           # leg bones


def col(h, a=255):
    h = h.lstrip('#'); return skia.Color(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def fill(h, a=255):
    p = skia.Paint(AntiAlias=True, Color=col(h, a)); return p


def stroke(w, h=LINE, a=255, cap=skia.Paint.kRound_Cap):
    p = skia.Paint(AntiAlias=True, Color=col(h, a), Style=skia.Paint.kStroke_Style, StrokeWidth=w)
    p.setStrokeCap(cap); p.setStrokeJoin(skia.Paint.kRound_Join); return p


def shape(c, path, h, lw=LW):
    c.drawPath(path, fill(h)); c.drawPath(path, stroke(lw))


def tube(c, pts, w, h, lw=LW, cap=True):
    """A thick limb (sleeve / trouser leg) through pts, with an ink outline."""
    p = skia.Path(); p.moveTo(*pts[0]); [p.lineTo(*q) for q in pts[1:]]
    c.drawPath(p, stroke(w + lw * 2, LINE)); c.drawPath(p, stroke(w, h))


def ik(sx, sy, tx, ty, a, b, bend):
    """Two-bone IK: elbow/knee position. bend +1/-1 picks the side."""
    dx, dy = tx - sx, ty - sy; d = max(1e-3, math.hypot(dx, dy)); d2 = min(d, a + b - 1e-3)
    if d > d2: tx, ty = sx + dx / d * d2, sy + dy / d * d2; d = d2
    ca = (a * a + d * d - b * b) / (2 * a * d); ang = math.atan2(ty - sy, tx - sx) + bend * math.acos(max(-1, min(1, ca)))
    return (sx + math.cos(ang) * a, sy + math.sin(ang) * a), (tx, ty)


# ------------------------------------------------------------------ parts
JACKET = '#34373E'; JACKET_D = '#25272D'; JACKET_L = '#454952'
SCARF = '#8E3B30'; SCARF_D = '#6E2B23'; GLOVE = '#3C3F47'


def _poly(pts, close=True):
    p = skia.Path(); p.moveTo(*pts[0]); [p.quadTo(*q) if len(q) == 4 else p.lineTo(*q) for q in pts[1:]]
    if close: p.close()
    return p


def hood_back(c, view, d):
    """The raised hood behind the face (dark lining visible around the head), as on the channel picture."""
    k = {'front': 0, 'q': .55, 'side': 1.0, 'back': 0}[view] * d; m = lambda x: x - k * 22
    out = _poly([(m(-96), 150), (m(-150), 96), (m(-166), 10, m(-150), -70), (m(-118), -140, m(-30), -166), (m(10), -176, m(60), -160),
                 (m(130), -132, m(150), -62), (m(164), 14, m(146), 96), (m(92), 150)])
    shape(c, out, OLIVE); c.save(); c.clipPath(out, doAntiAlias=True)
    c.drawPath(_poly([(m(-170), 160), (m(-170), -30), (m(-120), -110, m(-96), -60), (m(-130), 40, m(-70), 160)]), fill(OLIVE_D, 190))
    c.drawPath(_poly([(m(-60), -170), (m(20), -186, m(110), -140), (m(40), -160, m(-60), -170)]), fill(OLIVE_L)); c.restore(); c.drawPath(out, stroke(LW))
    if view != 'back':   # dark opening
        o = k * 16; c.drawOval(skia.Rect(o - 128, -128, o + 128, 146), fill('#0E0F0B'))


def hood_front(c, view, d):
    """Shadow the hood throws on the forehead, and its front rim."""
    if view == 'back': return
    k = {'front': 0, 'q': .55, 'side': 1.0}[view] * d; hp = skia.Path(); hp.addCircle(0, 0, HEAD_R)
    lit = skia.Path(); lit.addOval(skia.Rect(k * 34 - 116, -92, k * 34 + 116, 190))
    c.save(); c.clipPath(hp, doAntiAlias=True); c.drawPath(skia.Op(hp, lit, skia.kDifference_PathOp), fill('#0E0F0B')); 
    sh = skia.Path(); sh.addOval(skia.Rect(k * 34 - 108, -76, k * 34 + 112, 196)); band = skia.Op(lit, sh, skia.kDifference_PathOp)
    c.drawPath(band, fill('#8C8C94', 120)); c.restore()


def head(c, view, d, expr, look, blink, tilt=0.0):
    c.save(); c.translate(0, HEAD_Y); c.rotate(tilt)
    hood = FEAT.get('hood')
    if hood and view == 'back': hood_back(c, view, d); c.drawLine(0, -168, 0, 60, stroke(5, OLIVE_D)); c.restore(); return
    if hood: hood_back(c, view, d)
    c.drawCircle(0, 0, HEAD_R, fill(WHITE))
    sh = skia.Path(); sh.addCircle(0, 0, HEAD_R); cl = skia.Path(); cl.addCircle(-d * 26 + 10, -26, HEAD_R * 1.02)
    c.save(); c.clipPath(sh, doAntiAlias=True); cr = skia.Path(); cr.addCircle(0, 0, HEAD_R + 10)
    c.drawPath(skia.Op(cr, cl, skia.kDifference_PathOp) or cr, fill(SHADE)); c.restore()
    c.drawCircle(0, 0, HEAD_R, stroke(LW))
    if view != 'back':
        face(c, view, d, expr, look, blink)
        if hood: hood_front(c, view, d)
    else:
        c.save(); hp = skia.Path(); hp.addCircle(0, 0, HEAD_R); c.clipPath(hp, doAntiAlias=True)
        c.drawCircle(0, 0, HEAD_R + 10, fill(SHADE, 120))                       # back of the head is in shadow
        c.restore(); c.drawCircle(0, 0, HEAD_R, stroke(LW))
        for sx in (-1, 1):   # ears seen from behind
            e = skia.RRect.MakeRectXY(skia.Rect(sx * HEAD_R - 14 - (8 if sx < 0 else -8), -20, sx * HEAD_R + 14 - (8 if sx < 0 else -8), 30), 12, 12)
            c.drawRRect(e, fill(WHITE)); c.drawRRect(e, stroke(LW * .8))
    c.restore()


def face(c, view, d, expr, look, blink):
    k = {'front': 0.0, 'q': .45, 'side': .78}[view] * d
    lx, ly = look; ex = 44; ey = -6; fx = k * 70 + lx * 10; fy = ly * 8
    eyes = [(-ex, 1.0), (ex, 1.0)] if view != 'side' else [(ex * d * .55, 1.0)]
    if view == 'q': eyes = [(-ex + fx * .2, .82 if d > 0 else 1.0), (ex + fx * .2, 1.0 if d > 0 else .82)]
    E = dict(neutral=(0, 0, 'flat', 1.0), calm=(0, 0, 'soft', 1.0), hopeful=(1, 0, 'soft', 1.1), pain=(1, 1, 'wobble', .5), exhausted=(1, 0, 'flat', .4), smile=(0, 0, 'smile', 1.0), worried=(1, 0, 'flat', 1.0), surprised=(2, 0, 'o', 1.2),
             scared=(2, 1, 'wobble', 1.25), tired=(-1, 0, 'flat', .45), determined=(-2, 0, 'flat', 1.0), relief=(1, 0, 'smile', .0),
             sad=(1, 1, 'frown', 1.0), focused=(-1, 0, 'flat', 1.0), thirsty=(1, 0, 'o_small', .7))[expr if expr in (
             'neutral', 'smile', 'worried', 'surprised', 'scared', 'tired', 'determined', 'relief', 'sad', 'focused', 'thirsty', 'calm', 'hopeful', 'pain', 'exhausted') else 'neutral']
    brow, sweat, mouth, open_ = E
    op = open_ * (1 - blink)
    for i, (x0, w) in enumerate(eyes):
        x = x0 + fx * (1 if view != 'side' else 0) + (0 if view != 'side' else lx * 6)
        if op < .12: c.drawLine(x - 12 * w, ey + fy, x + 12 * w, ey + fy, stroke(7))
        else: c.drawOval(skia.Rect(x - 13 * w, ey + fy - 23 * op, x + 13 * w, ey + fy + 23 * op), fill(LINE))
        side = -1 if x0 < 0 else 1
        if view == 'side': side = d
        by = ey - 52; inner = brow * 9 * side * 0  # brow shapes
        p = skia.Path()
        if brow > 0:     # worried: inner ends raised
            p.moveTo(x - 24 * side * -1 if False else x - 24, by + (8 if side < 0 else -6) * brow * .8 + (0 if side > 0 else 0))
        x1, x2 = x - 26 * w, x + 26 * w
        y_out, y_in = by, by
        if brow == 1: y_in, y_out = by - 12, by + 2
        elif brow == 2: y_in, y_out = by - 18, by - 14
        elif brow == -1: y_in, y_out = by + 6, by + 4
        elif brow == -2: y_in, y_out = by + 12, by - 4
        if side < 0: ya, yb = y_out, y_in
        else: ya, yb = y_in, y_out
        p = skia.Path(); p.moveTo(x1, ya); p.quadTo(x, min(ya, yb) - 10, x2, yb); c.drawPath(p, stroke(9))
    mx = fx * .9 + (d * 40 if view == 'side' else 0); my = 50
    if mouth == 'smile': p = skia.Path(); p.moveTo(mx - 22, my); p.quadTo(mx, my + 10, mx + 22, my - 4); c.drawPath(p, stroke(6.5))
    elif mouth == 'flat': c.drawLine(mx - 16, my + 2, mx + 16, my + 2, stroke(6.5))
    elif mouth == 'soft': p = skia.Path(); p.moveTo(mx - 16, my + 2); p.quadTo(mx, my + 6, mx + 16, my + 1); c.drawPath(p, stroke(6.5))
    elif mouth == 'frown': p = skia.Path(); p.moveTo(mx - 20, my + 8); p.quadTo(mx, my - 6, mx + 20, my + 8); c.drawPath(p, stroke(6.5))
    elif mouth == 'o': c.drawOval(skia.Rect(mx - 11, my - 10, mx + 11, my + 16), fill(LINE))
    elif mouth == 'o_small': c.drawOval(skia.Rect(mx - 7, my - 4, mx + 7, my + 10), fill(LINE))
    elif mouth == 'wobble':
        p = skia.Path(); p.moveTo(mx - 20, my + 4)
        for i in range(1, 5): p.lineTo(mx - 20 + i * 10, my + (-4 if i % 2 else 4))
        c.drawPath(p, stroke(6))
    if FEAT.get('glasses'):
        for (x0, w) in eyes:
            x = x0 + fx * (1 if view != 'side' else 0); c.drawRoundRect(skia.Rect(x - 30, ey - 30 + fy, x + 30, ey + 26 + fy), 10, 10, stroke(6))
        if view != 'side': c.drawLine(eyes[0][0] + fx + 30, ey - 6, eyes[-1][0] + fx - 30, ey - 6, stroke(5))
    if FEAT.get('stubble'):
        import random as _r
        rr = _r.Random(4)
        for _ in range(26): c.drawCircle(mx + rr.uniform(-46, 46), my + rr.uniform(8, 40), 2.4, fill('#6A6A70'))
    if sweat:
        sx = (HEAD_R - 26) * (1 if d >= 0 else -1) * (-1); p = skia.Path(); p.moveTo(sx, -60); p.quadTo(sx - 12, -34, sx, -28); p.quadTo(sx + 12, -34, sx, -60)
        c.drawPath(p, fill('#9CC7E6')); c.drawPath(p, stroke(4))


def shoe(c, x, y, d, view, lift):
    c.save(); c.translate(x, y)
    if view in ('front', 'back'):
        r = skia.RRect.MakeRectXY(skia.Rect(-52, -60, 52, 0), 30, 26); c.drawRRect(r, fill(SHOE)); c.drawRRect(r, stroke(LW))
        c.drawLine(-44, -10, 44, -10, stroke(5, SOLE))
        for i in range(3): c.drawLine(-16, -50 + i * 11, 16, -50 + i * 11, stroke(4, SHOE_D))
    else:
        c.rotate(-lift * .12 * d); p = skia.Path(); p.moveTo(-40 * d, 0); p.lineTo(-40 * d, -66); p.lineTo(20 * d, -62)
        p.quadTo(84 * d, -46, 86 * d, -14); p.lineTo(86 * d, 0); p.close(); shape(c, p, SHOE)
        c.drawLine(-40 * d, -10, 86 * d, -10, stroke(5, SOLE))
        for i in range(3): c.drawLine((8 + i * 12) * d, -58 + i * 6, (26 + i * 12) * d, -48 + i * 6, stroke(4, SHOE_D))
    c.restore()


def leg(c, hip, foot, d, view, lift, far):
    hx, hy = hip; fx, fy = foot; ky = 1 if view in ('front', 'back') else d
    knee, ank = ik(hx, hy, fx, fy - 62, THIGH, SHIN, -ky if view not in ('front', 'back') else (1 if hx > 0 else -1) * .15)
    h = TROUSER_D if far else TROUSER
    tube(c, [hip, knee, ank], 74, h)
    c.drawLine(knee[0] - 8, knee[1] + 30, knee[0] + 8, knee[1] + 60, stroke(3.5, '#3A3A3E'))
    shoe(c, fx, fy, d, view, lift)


def elbow_v2(sx, sy, tx, ty, d, view):
    """Of the two possible elbows take the anatomical one: pointing down, and backwards (side) or outwards (front)."""
    best = None
    for b in (1, -1):
        el, wr = ik(sx, sy, tx, ty, UPPER, LOWER, b); ex, ey = el[0] - sx, el[1] - sy
        sc = ey + (.55 * ex * (1 if sx > 0 else -1) if view in ('front', 'back') else -.5 * d * ex)
        if best is None or sc > best[0]: best = (sc, el, wr)
    return best[1], best[2]


def shoulder_blend(c, sh, el, h, view, far):
    """Remove the outline where the sleeve leaves the body so the shoulder is one continuous piece of cloth."""
    if far: return
    sx, sy = sh; a = math.atan2(el[1] - sy, el[0] - sx); ex, ey = sx + math.cos(a) * 26, sy + math.sin(a) * 26
    inx = 0 if view == 'side' else (-6 if sx > 0 else 6)
    p = skia.Paint(AntiAlias=True, Color=col(h), Style=skia.Paint.kStroke_Style, StrokeWidth=65); p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
    c.save(); cl = skia.Path(); cl.addRect(skia.Rect(-400, SHOULDER_Y + (4 if view in ('side', 'q') else -2), 400, 0))
    if ey > sy: c.clipPath(cl)
    if view == 'side' or view == 'q':
        c.drawCircle(sx, sy + 4, 41, fill(h)); c.drawLine(sx, sy, ex, ey, p)
    else: c.drawPath(_poly([(sx + inx, sy + 2), (sx, sy + 2), (ex, ey)], False), p)
    c.restore()


def carried_logs(c, view, d, n):
    """Firewood resting on both forearms, held against the chest."""
    if view == 'side':     # the logs lie across the arms: we see their cut ends, stacked
        spots = [(92, 0), (146, 0), (200, 0), (118, -47), (172, -47), (145, -94), (92, -94)][:n]
        for (x, y) in spots:
            x *= d; y += -556; c.drawCircle(x, y, 28, fill('#7A5434')); c.drawCircle(x, y, 28, stroke(7)); c.drawCircle(x, y, 20, fill('#D9B27C')); c.drawCircle(x, y, 11, stroke(3, '#A87C48')); c.drawCircle(x, y, 3, fill('#A87C48'))
    else:
        for i in range(n): log(c, 10 * d + (-14, 12, 0, 18, -8, 6)[i % 6], -548 - i * 43, 330, (0, 2, -2, 1, -1, 2)[i % 6])


def arm(c, sh, hand, d, view, far, prop=None, elbow=None):
    sx, sy = sh; tx, ty = hand
    # elbows bend backwards (towards the back of the body), so the forearm always angles forward
    if elbow is not None: el, wr = (sx + elbow[0], sy + elbow[1]), (tx, ty)   # explicitly placed elbow (e.g. phone at the ear)
    elif V2: el, wr = elbow_v2(sx, sy, tx, ty, d, view)
    else: el, wr = ik(sx, sy, tx, ty, UPPER, LOWER, ((1 if sx < 0 else -1) * .25) if view in ('front', 'back') else d)
    h = OLIVE_D if far else OLIVE
    if FEAT.get('jacket'): h = JACKET_D if far else JACKET
    tube(c, [sh, el, wr], 66, h)
    if V2: shoulder_blend(c, sh, el, h, view, far)
    # cuff
    ang = math.atan2(wr[1] - el[1], wr[0] - el[0]); cx, cy = wr[0] - math.cos(ang) * 14, wr[1] - math.sin(ang) * 14
    c.save(); c.translate(cx, cy); c.rotate(math.degrees(ang)); r = skia.RRect.MakeRectXY(skia.Rect(-14, -37, 12, 37), 10, 10)
    c.drawRRect(r, fill(OLIVE_D)); c.drawRRect(r, stroke(LW * .8)); c.restore()
    hx, hy = wr[0] + math.cos(ang) * 22, wr[1] + math.sin(ang) * 22
    if prop: draw_prop(c, prop, hx, hy, d)
    c.drawCircle(hx, hy, 34, fill(GLOVE if FEAT.get('gloves') else WHITE)); c.drawCircle(hx, hy, 34, stroke(LW))
    return hx, hy


def log(c, x, y, w=230, rot=0, r=24):
    """A split piece of firewood, seen from the side with one cut end."""
    c.save(); c.translate(x, y); c.rotate(rot)
    rr = skia.RRect.MakeRectXY(skia.Rect(-w / 2, -r, w / 2, r), 12, 12); c.drawRRect(rr, fill('#7A5434')); c.drawRRect(rr, stroke(6))
    c.drawLine(-w * .36, -r * .3, w * .1, -r * .3, stroke(4, '#5A3B23')); c.drawLine(-w * .1, r * .35, w * .28, r * .35, stroke(4, '#5A3B23'))
    c.drawOval(skia.Rect(w / 2 - 16, -r, w / 2 + 14, r), fill('#D9B27C')); c.drawOval(skia.Rect(w / 2 - 16, -r, w / 2 + 14, r), stroke(5))
    c.drawOval(skia.Rect(w / 2 - 7, -r * .5, w / 2 + 6, r * .5), stroke(3, '#A87C48')); c.restore()


def draw_prop(c, kind, x, y, d):
    c.save(); c.translate(x, y)
    if kind == 'flashlight':
        c.rotate(-8 * d); r = skia.RRect.MakeRectXY(skia.Rect(-20 if d > 0 else -110, -16, 110 if d > 0 else 20, 16), 8, 8); c.drawRRect(r, fill('#2B2B30')); c.drawRRect(r, stroke(6))
        hx = 110 * d; hp = skia.Path(); hp.moveTo(hx, -16); hp.lineTo(hx + 28 * d, -26); hp.lineTo(hx + 28 * d, 26); hp.lineTo(hx, 16); hp.close(); shape(c, hp, '#3A3A40', 6)
    elif kind == 'bottle':
        r = skia.RRect.MakeRectXY(skia.Rect(-24, -110, 24, 30), 14, 14); c.drawRRect(r, fill('#BFE3F5', 230)); c.drawRRect(r, stroke(6))
        c.drawRect(skia.Rect(-24, -60, 24, -30), fill('#2F7FC1')); c.drawRect(skia.Rect(-12, -134, 12, -110), fill('#2F7FC1')); c.drawRect(skia.Rect(-12, -134, 12, -110), stroke(6))
    elif kind == 'jug':
        r = skia.RRect.MakeRectXY(skia.Rect(-48, -150, 48, 20), 18, 18); c.drawRRect(r, fill('#DDEEF6', 235)); c.drawRRect(r, stroke(6))
        c.drawRect(skia.Rect(-14, -178, 14, -150), fill('#2F7FC1')); c.drawRect(skia.Rect(-14, -178, 14, -150), stroke(6))
    elif kind == 'phone':
        r = skia.RRect.MakeRectXY(skia.Rect(-26, -96, 26, 4), 8, 8); c.drawRRect(r, fill('#202024')); c.drawRRect(r, stroke(6))
        c.drawRect(skia.Rect(-19, -86, 19, -8), fill('#9FB8D6'))
    elif kind == 'phone_back':   # the phone seen from behind: screen turned towards his face or ear
        r = skia.RRect.MakeRectXY(skia.Rect(-26, -96, 26, 4), 9, 9); c.drawRRect(r, fill('#2A2B31')); c.drawRRect(r, stroke(6))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-17, -86, 3, -62), 6, 6), fill('#17181C'))
        c.drawCircle(-11, -79, 4, fill('#4A5060')); c.drawCircle(-3, -69, 4, fill('#4A5060'))
        c.drawLine(24, -88, 24, -6, stroke(3, '#8FA6C8', 150))   # screen light leaking at the edge
    elif kind == 'radio':
        r = skia.RRect.MakeRectXY(skia.Rect(-70, -100, 70, 0), 10, 10); c.drawRRect(r, fill('#4A3A2A')); c.drawRRect(r, stroke(6))
        c.drawCircle(-30, -50, 26, fill('#2A2A2A')); c.drawCircle(-30, -50, 26, stroke(5)); c.drawRect(skia.Rect(12, -78, 56, -58), fill('#C9B37A'))
        c.drawLine(50, -100, 90, -170, stroke(5))
    elif kind == 'bag':   # shopping bag hanging from the hand
        bp = skia.Path(); bp.moveTo(-70, 40); bp.lineTo(-80, 200); bp.lineTo(80, 200); bp.lineTo(70, 40); bp.close(); c.drawPath(bp, fill('#D8CDB4')); c.drawPath(bp, stroke(6))
        c.drawLine(-30, 40, -10, 0, stroke(6)); c.drawLine(30, 40, 10, 0, stroke(6))
        c.drawRect(skia.Rect(-50, 20, -14, 60), fill('#2F7FC1')); c.drawRect(skia.Rect(10, 26, 46, 60), fill('#B33A2E'))
    elif kind in ('log', 'logs'):
        n = 1 if kind == 'log' else max(1, int(FEAT.get('nlogs', 4)))
        for i in range(n): log(c, 10 * d + (i % 2) * 26 * d, -14 - i * 42, 230, (i % 3 - 1) * 5)
    elif kind == 'shovel':
        c.rotate(FEAT.get('shovel_ang', 30) * d); c.drawLine(-190 * d, 0, 210 * d, 0, stroke(24, LINE)); c.drawLine(-190 * d, 0, 210 * d, 0, stroke(13, '#8A6238'))
        c.drawLine(-190 * d, -34, -190 * d, 34, stroke(20, LINE)); bl = _poly([(200 * d, -52), (300 * d, -60), (350 * d, 0), (300 * d, 60), (200 * d, 52)]); shape(c, bl, '#8D949C', 7)
    elif kind == 'can':
        r = skia.Rect(-26, -70, 26, 4); c.drawRect(r, fill('#B8B8BC')); c.drawRect(skia.Rect(-26, -54, 26, -16), fill('#B33A2E')); c.drawRect(r, stroke(6))
    c.restore()


def torso(c, view, d, dirt):
    top, bot = SHOULDER_Y, HEM_Y
    k = {'front': 1.0, 'q': .9, 'side': .62, 'back': 1.0}[view]
    W1, W2 = 112 * k, 106 * k
    off = {'front': 0, 'q': 10 * d, 'side': 4 * d, 'back': 0}[view]
    p = skia.Path(); p.moveTo(-W1 + off, top + 30); p.quadTo(-W1 + off, top, -W1 + 40 + off, top - 6); p.lineTo(W1 - 40 + off, top - 6)
    p.quadTo(W1 + off, top, W1 + off, top + 30); p.lineTo(W2 + off + 4, bot - 26); p.quadTo(W2 + off + 4, bot, W2 - 30 + off, bot)
    p.lineTo(-W2 + 30 + off, bot); p.quadTo(-W2 - 4 + off, bot, -W2 - 4 + off, bot - 26); p.close()
    shape(c, p, OLIVE)
    # side shading
    c.save(); c.clipPath(p, doAntiAlias=True); c.drawRect(skia.Rect(W1 * .55 + off, top - 10, W1 + 20 + off, bot + 10), fill(OLIVE_D, 150)); c.restore()
    hb = skia.Path(); hb.moveTo(-W2 + off, bot - 30); hb.lineTo(W2 + off, bot - 30); c.drawPath(hb, stroke(5))
    if view in ('front', 'q'):
        # hood collar + white undershirt V
        hood = skia.Path(); hood.moveTo(-86 * k + off, top - 4); hood.quadTo(-70 * k + off, top + 70, 0 + off, top + 86); hood.quadTo(70 * k + off, top + 70, 86 * k + off, top - 4)
        hood.quadTo(0 + off, top - 40, -86 * k + off, top - 4); hood.close(); shape(c, hood, OLIVE_L, 6)
        v = skia.Path(); v.moveTo(-34 * k + off, top - 6); v.lineTo(0 + off, top + 50); v.lineTo(34 * k + off, top - 6); v.close(); shape(c, v, WHITE, 6)
        for sx in (-1, 1):
            x0 = off + sx * 26 * k; c.drawLine(x0, top + 70, x0 + sx * 2, top + 150, stroke(4.5)); c.drawRect(skia.Rect(x0 - 4, top + 148, x0 + 6, top + 164), fill(LINE))
        pk = skia.Path(); pk.moveTo(-70 * k + off, bot - 34); pk.lineTo(-52 * k + off, bot - 120); pk.lineTo(52 * k + off, bot - 120); pk.lineTo(70 * k + off, bot - 34)
        c.drawPath(pk, stroke(5))
    elif view == 'side':
        hood = skia.Path(); hood.moveTo(-50 * d, top + 10); hood.quadTo(-80 * d, top - 50, -20 * d, top - 50); hood.quadTo(30 * d, top - 30, 40 * d, top + 6)
        shape(c, hood, OLIVE_L, 6)
    else:
        hood = skia.Path(); hood.moveTo(-90, top + 4); hood.quadTo(-80, top - 70, 0, top - 76); hood.quadTo(80, top - 70, 90, top + 4); hood.quadTo(0, top + 110, -90, top + 4); hood.close()
        shape(c, hood, OLIVE_L, 6)
    if dirt > 0:
        for (x, y, r) in ((-60, -600, 16), (40, -520, 12), (70, -680, 9), (-20, -490, 10)):
            c.drawCircle(x * k + off, y, r * (.6 + dirt), fill('#5E4E36', int(120 * dirt)))


def backpack_back(c, view, d):
    """The bag itself, drawn behind the body in front/3-4 views and on the back in side/back views."""
    if view == 'front': return
    if view == 'side':
        x0 = -d * 138; r = skia.RRect.MakeRectXY(skia.Rect(x0 - 72, -744, x0 + 72, -466), 40, 40); c.drawRRect(r, fill(PACK)); c.drawRRect(r, stroke(LW))
        pk = skia.RRect.MakeRectXY(skia.Rect(x0 - 92 if d > 0 else x0 + 28, -650, x0 - 28 if d > 0 else x0 + 92, -506), 18, 18); c.drawRRect(pk, fill(PACK_D)); c.drawRRect(pk, stroke(6))
        c.drawLine(x0 - 50, -706, x0 + 50, -706, stroke(5, '#3A3A40')); return
    if view == 'q':
        x0 = -d * 120; r = skia.RRect.MakeRectXY(skia.Rect(x0 - 70, -740, x0 + 70, -470), 40, 40); c.drawRRect(r, fill(PACK)); c.drawRRect(r, stroke(LW))
        pk = skia.RRect.MakeRectXY(skia.Rect(x0 - 62 - 20 * d, -620, x0 + 10 - 20 * d, -500), 18, 18); c.drawRRect(pk, fill(PACK_D)); c.drawRRect(pk, stroke(6))


def backpack_front(c, view, d):
    if view == 'side-old':
        x0 = -d * 108; r = skia.RRect.MakeRectXY(skia.Rect(x0 - 70, -740, x0 + 70, -470), 38, 38); c.drawRRect(r, fill(PACK)); c.drawRRect(r, stroke(LW))
        pk = skia.RRect.MakeRectXY(skia.Rect(x0 - 84 if d > 0 else x0 + 20, -640, x0 - 20 if d > 0 else x0 + 84, -500), 18, 18); c.drawRRect(pk, fill(PACK_D)); c.drawRRect(pk, stroke(6))
        c.drawLine(x0 - 50, -700, x0 + 50, -700, stroke(5, '#3A3A40'))
    elif view == 'side': 
        c.drawLine(-60 * d, SHOULDER_Y + 4, -100 * d, SHOULDER_Y + 200, stroke(30, LINE)); c.drawLine(-60 * d, SHOULDER_Y + 4, -100 * d, SHOULDER_Y + 200, stroke(18, PACK))
    elif view == 'back':
        r = skia.RRect.MakeRectXY(skia.Rect(-100, -740, 100, -470), 46, 46); c.drawRRect(r, fill(PACK)); c.drawRRect(r, stroke(LW))
        pk = skia.RRect.MakeRectXY(skia.Rect(-70, -610, 70, -490), 22, 22); c.drawRRect(pk, fill(PACK_D)); c.drawRRect(pk, stroke(6))
        c.drawLine(-60, -570, 60, -570, stroke(5, '#3A3A40'))
    elif V2:
        k = .9 if view == 'q' else 1.0; off = 10 * d if view == 'q' else 0
        for sx in (-1, 1):
            p = skia.Path(); p.moveTo(sx * 60 * k + off, SHOULDER_Y - 6); p.quadTo(sx * 80 * k + off, SHOULDER_Y + 70, sx * 72 * k + off, SHOULDER_Y + 230)
            c.drawPath(p, stroke(32, LINE)); c.drawPath(p, stroke(20, PACK))
    else:   # straps over the shoulders
        k = .9 if view == 'q' else 1.0; off = 10 * d if view == 'q' else 0
        for sx in (-1, 1):
            p = skia.Path(); p.moveTo(sx * 84 * k + off, SHOULDER_Y - 6); p.quadTo(sx * 104 * k + off, SHOULDER_Y + 80, sx * 100 * k + off, SHOULDER_Y + 210)
            c.drawPath(p, stroke(32, LINE)); c.drawPath(p, stroke(20, PACK))


def jacket(c, view, d, t=0.0, wind=0.0):
    k = {'front': 1.0, 'q': .9, 'side': .62, 'back': 1.0}[view]; off = {'front': 0, 'q': 10 * d, 'side': 4 * d, 'back': 0}[view]
    top, bot = SHOULDER_Y - 2, HEM_Y + 34; fl = lambda q: wind * (16 + 10 * math.sin(t * 13 + q))
    if view == 'back':
        shape(c, _poly([(-108, top + 24), (-96, top - 6, -60, top - 6), (60, top - 6), (96, top - 6, 108, top + 24), (116 + fl(0), bot), (-116 + fl(1), bot)]), JACKET); return
    if view == 'side':   # open at the front: covers the back two thirds of the body
        p = _poly([(-74 * d, top + 18), (-60 * d, top - 8), (20 * d, top - 8), (30 * d, top + 120), ((24 + fl(0) * .8) * d, bot), ((-78 - fl(1)) * d, bot)]); shape(c, p, JACKET)
        c.drawLine((14 + fl(0) * .5) * d, bot - 90, 18 * d, top + 60, stroke(4, JACKET_L)); return
    for sx in (-1, 1):
        w_in = 46 if sx == d or view == 'front' else 34
        p = _poly([(off + sx * 60 * k, top - 8), (off + sx * 112 * k, top - 4, off + sx * 116 * k, top + 34), (off + sx * 116 * k + fl(sx), bot),
                   (off + sx * w_in * k + fl(sx + 2) * 1.2, bot + 4), (off + sx * (w_in - 2) * k, top + 90)]); shape(c, p, JACKET)
        c.drawPath(_poly([(off + sx * 60 * k, top - 8), (off + sx * (w_in - 6) * k, top + 92), (off + sx * 92 * k, top + 60)]), fill(JACKET_L)); c.drawPath(_poly([(off + sx * 60 * k, top - 8), (off + sx * (w_in - 6) * k, top + 92), (off + sx * 92 * k, top + 60)]), stroke(5))
        c.drawLine(off + sx * 72 * k, bot - 90, off + sx * 100 * k, bot - 96, stroke(5, JACKET_D))


def scarf(c, view, d, t=0.0, wind=0.0):
    k = {'front': 1.0, 'q': .95, 'side': .7, 'back': 1.0}[view]; o = {'front': 0, 'q': 8 * d, 'side': 6 * d, 'back': 0}[view]; y = SHOULDER_Y
    tx = -d * (60 + 190 * wind); fl = 26 * math.sin(t * 9) * (.2 + wind)
    tail = _poly([(o - d * 30, y + 6), (o + tx * .5, y + 60 * (1 - wind) + fl, o + tx, y + 170 * (1 - wind) - 20 * wind - fl), (o + tx + 8, y + 170 * (1 - wind) + 34 - fl), (o + tx * .5, y + 60 * (1 - wind) + 46 + fl, o + d * 6, y + 40)])
    shape(c, tail, SCARF_D, 6)
    r = skia.RRect.MakeRectXY(skia.Rect(o - 92 * k, y - 38, o + 92 * k, y + 26), 32, 32); c.drawRRect(r, fill(SCARF)); c.drawRRect(r, stroke(LW))
    for q in (-46, 0, 46): c.drawLine(o + q * k - 8, y - 26, o + q * k + 8, y + 14, stroke(4, SCARF_D))


def vest(c, view, d):
    k = {'front': 1.0, 'q': .9, 'side': .62, 'back': 1.0}[view]; off = {'front': 0, 'q': 10 * d, 'side': 4 * d, 'back': 0}[view]
    for sx in ((-1, 1) if view != 'side' else (1,)):
        x0 = off + sx * (30 if view != 'side' else 0) * k; xa = off + sx * 104 * k if view != 'side' else off + 60 * d; xb = x0
        p = skia.Path(); p.moveTo(min(xa, xb), SHOULDER_Y + 4); p.lineTo(max(xa, xb), SHOULDER_Y + 4); p.lineTo(max(xa, xb) + 4, HEM_Y - 30); p.lineTo(min(xa, xb) - 4, HEM_Y - 30); p.close()
        shape(c, p, '#F27A1A', 6)
        for yy in (-640, -560): c.drawLine(min(xa, xb), yy, max(xa, xb), yy, stroke(16, '#E8E8D8'))


# ------------------------------------------------------------------ public
def walk_frame(ph, stride=1.0):
    """Walk cycle at phase ph (radians). Returns legs, bob, arm swing."""
    s = math.sin(ph); cs = math.cos(ph)
    legs = ((0, 70 * s * stride, max(0, cs) * 50 * stride), (0, -70 * s * stride, max(0, -cs) * 50 * stride))
    return legs, abs(math.sin(ph)) * 14 * stride, s


def draw(c, x, y, s, pose=None):
    P = dict(view='front', dir=1, hands=None, legs=None, bob=0.0, lean=0.0, expr='neutral', look=(0, 0), blink=0.0, dirt=0.0, prop=None, swing=0.0, head_tilt=0.0)
    P.update(pose or {}); v, d = P['view'], (1 if P['dir'] >= 0 else -1)
    pal = P.get('pal'); g = globals(); saved = {k: g[k] for k in ('OLIVE', 'OLIVE_D', 'OLIVE_L', 'TROUSER', 'TROUSER_D', 'SHOE', 'SHOE_D')}
    if pal: g.update({k: v_ for k, v_ in pal.items() if k in saved})
    FEAT.clear(); FEAT.update(P.get('feat') or {}); FEAT['pack'] = P.get('pack', True)
    try: _draw(c, x, y, s, P, v, d)
    finally: g.update(saved)


def _draw(c, x, y, s, P, v, d):
    c.save(); c.translate(x, y); c.rotate(P.get('rot', 0.0)); c.scale(s, s)
    # ground shadow
    P.get('shadow', 1) and c.drawOval(skia.Rect(-150, -14, 150, 14), fill('#000000', 60))
    hip_x = {'front': 46, 'q': 40, 'side': 14, 'back': 46}[v]
    legs = P['legs'] or ((0, 0, 0), (0, 0, 0))
    by = -P['bob'] + P.get('crouch', 0.0)
    sit = P.get('sit', 0)
    if sit:   # sitting: the body drops onto a seat, knees forward
        by += sit; ff = 150 if v in ('side', 'q') else 0
        legs = ((0, ff, 0), (0, ff, 0)) if v in ('side', 'q') else legs
    def leg_i(i, far):
        lg = legs[i]; sx = -1 if i == 0 else 1
        if v in ('front', 'back'):
            hx = sx * hip_x * (1.25 if sit else 1); fx = hx * (1.5 if sit else 1) + lg[1] * .25; return leg(c, (hx, HIP_Y + by), (fx, -lg[2] * .6), d, v, lg[2], far)
        hx = sx * hip_x * (-d) + lg[0]; fx = lg[1] * d; leg(c, (hx, HIP_Y + by), (fx, -lg[2]), d, v, lg[2], far)
    if v in ('side', 'q'):
        leg_i(0, True); leg_i(1, False)
    else:
        leg_i(0, False); leg_i(1, False)
    lean = P['lean'] + (3.0 if v == 'side' and P['legs'] and not sit else 0.0)
    c.save(); c.translate(0, by); c.rotate(lean * d, 0, HIP_Y) if V2 else c.rotate(lean * d)     # the torso bends at the hips, so it never leaves the legs
    sw = P['swing']
    shL = (-128 if v != 'side' else -10 * d, SHOULDER_Y + 40); shR = (128 if v != 'side' else 10 * d, SHOULDER_Y + 40)
    if v == 'q': shL = (shL[0] + 26 * d, shL[1]); shR = (shR[0] + 26 * d, shR[1])
    if V2:
        if v in ('front', 'back'): shL, shR = (-94, SHOULDER_Y + 32), (94, SHOULDER_Y + 32)
        elif v == 'q':     # the near arm sits on the body, the far one comes out from behind the chest
            near, far = (-62 * d, SHOULDER_Y + 34), (92 * d, SHOULDER_Y + 40); shL, shR = (far, near) if d > 0 else (near, far)
        else: shL, shR = [((-6 if (i == (0 if d < 0 else 1)) else 22) * d, SHOULDER_Y + 38) for i in (0, 1)]
    hands = P['hands']
    prop = P['prop']
    far_i = 0 if d > 0 else 1   # the arm on the far side
    elbows = P.get('elbows') or (None, None)
    if P.get('phone_ear'):
        # phone held to the ear: hand at the jaw, phone up against the ear, elbow down and out from the body
        if v == 'front' and V2: ni, hand, elb = 1, (34, -58), (92, 74)
        elif v == 'q' and V2: ni, hand, elb = 1 - far_i, (8 * d, -62), (-52 * d, 84)
        elif v == 'front': ni, hand, elb = 1, (-10, -54), (62, 86)
        else: ni, hand, elb = 1 - far_i, (-44 * d, -54), (60 * d, 86)
        hl = [None, None]; hl[ni] = hand; el_ = [None, None]; el_[ni] = elb
        hands, elbows, prop = tuple(hl), tuple(el_), (P.get('phone_kind', 'phone_back'), ni)
    if v in ('side', 'q') and hands and hands[far_i] is not None and hands[1 - far_i] is None:
        # a single posed hand is always the visible (near) one, so the gesture is never hidden behind the body
        hands = (hands[1], hands[0])
        elbows = (elbows[1], elbows[0])
        if prop and prop[1] == far_i: prop = (prop[0], 1 - far_i)
    carry = P.get('carry', 0)
    if carry:   # forearms level under the wood, elbows at the sides
        prop = None; ni_ = 1 - far_i
        if v == 'side': hh = {ni_: (212 * d, 176), far_i: (196 * d, 168)}
        elif v == 'q': hh = {ni_: (176 * d, 182), far_i: (-40 * d, 176)}
        else: hh = {0: (24, 186), 1: (-24, 186)}
        hands = (hh[0], hh[1]); elbows = (None, None)
    def hand_t(i, sh):
        if hands and hands[i] is not None: return sh[0] + hands[i][0], sh[1] + hands[i][1]
        side = -1 if i == 0 else 1
        if V2 and v in ('front', 'back'): return sh[0] + side * 40, sh[1] + 278
        if V2 and v == 'q': return sh[0] + (-20 * d if i != far_i else 14 * d) + sw * (1 if i else -1) * 60 * d, sh[1] + 278
        if v == 'side': return sh[0] + ((sw * (1 if i else -1)) * 90 + 18) * d, sh[1] + 278
        return sh[0] + side * 8 + (sw * (1 if i else -1) * 40 * d if v == 'q' else 0), sh[1] + 284 - abs(sw) * 10
    if v in ('side', 'q'):
        sh_far = shL if far_i == 0 else shR
        arm(c, sh_far, hand_t(far_i, sh_far), d, v, True, prop[0] if prop and prop[1] == far_i else None, elbows[far_i])
    if FEAT['pack']: backpack_back(c, v, d)
    torso(c, v, d, P['dirt'])
    if FEAT.get('vest'): vest(c, v, d)
    if FEAT.get('jacket'): jacket(c, v, d, P.get('t', 0.0), P.get('wind', 0.0))
    if FEAT['pack']: backpack_front(c, v, d)
    if FEAT.get('scarf') and v == 'back': scarf(c, v, d, P.get('t', 0.0), P.get('wind', 0.0))
    head(c, v, d, P['expr'], P['look'], P['blink'], P['head_tilt'])
    if FEAT.get('scarf') and v != 'back': scarf(c, v, d, P.get('t', 0.0), P.get('wind', 0.0))
    if carry: carried_logs(c, v, d, carry)
    if v in ('side', 'q'):
        sh_near = shR if far_i == 0 else shL; ni = 1 - far_i
        arm(c, sh_near, hand_t(ni, sh_near), d, v, False, prop[0] if prop and prop[1] == ni else None, elbows[ni])
    else:
        if V2 and FEAT['pack'] and v == 'front':
            for i, sh in ((0, shL), (1, shR)): arm(c, sh, hand_t(i, sh), d, v, False, prop[0] if prop and prop[1] == i else None, elbows[i])
            if not hands: c.save(); c.clipRect(skia.Rect(-76, SHOULDER_Y - 8, 76, SHOULDER_Y + 80)); backpack_front(c, v, d); c.restore()
            c.restore(); c.restore(); return
        if V2 and v == 'back' and FEAT['pack']:
            for i, sh in ((0, shL), (1, shR)): arm(c, sh, hand_t(i, sh), d, v, False, prop[0] if prop and prop[1] == i else None, elbows[i])
            backpack_front(c, v, d); c.restore(); c.restore(); return
        for i, sh in ((0, shL), (1, shR)): arm(c, sh, hand_t(i, sh), d, v, False, prop[0] if prop and prop[1] == i else None, elbows[i])
    c.restore(); c.restore()
