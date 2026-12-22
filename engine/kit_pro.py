"""TRICKAT STICKMAN PRO 3.0 - character extensions (kept apart from kit.py so old stories render exactly as before).

* BUILDS / AGES     body build, height, head size / shape            ("build": "heavy", "age": "senior", "h": 1.1 ...)
* HAIR3             extra hairstyles                                  ("hair": "afro" | "ponytail" | "bob" | "braid" | "mohawk" | ...)
* face features     nose, lashes, freckles, wrinkles, blush, ears     ("nose": "long", "lashes": true, "freckles": true ...)
* beards / moustaches in several styles                              ("beard": "goatee", "moustache": "handlebar")
* EMOTIONS3         more facial expressions (cry, laugh, doubt, focus, sleepy, disgust, surprise, scared, mocking ...)
* MOUTHS3           extra mouth shapes used by those emotions
* OUTFITS3          sports, tracksuit, winter, summer, polo, cardigan, tuxedo, evening gown, kimono, poncho, sari, tartan, dashiki, redcoat, legion ...
* ACTIONS           full-body action poses (run, jump, sit, lie, fall, get_up, pick_up, carry, phone, type, drive, hug, handshake, give, receive ...)
* ACCESSORIES       scarf, backpack, necklace, earrings, watch
All of it is called from kit.draw_char / shots.Actor and only active when a story uses the new keys."""
import math
import skia
from .kit import (eye_x, fp, ink, shape, rect, circ, oval, poly, line, shade, lerp, ease, K, back, INK, LW, EMOTIONS, label, KALAM)
from . import kit_extra as KX

# ------------------------------------------------------------------ builds & ages
BUILDS = dict(
    average={}, slim=dict(bw=66, h=1.04), thin=dict(bw=58, h=1.06), heavy=dict(bw=116, h=.97, head_k=1.06), fat=dict(bw=130, h=.94, head_k=1.08),
    muscular=dict(bw=104, h=1.05), tall=dict(bw=76, h=1.14), short=dict(bw=88, h=.86), stocky=dict(bw=108, h=.9),
    kid=dict(bw=62, h=.6, head_k=1.32), toddler=dict(bw=54, h=.46, head_k=1.45), teen=dict(bw=72, h=.86, head_k=1.1),
    elder=dict(bw=78, h=.93, head_k=1.0, wrinkles=True, hair_col='#D8D8DE'), senior=dict(bw=78, h=.93, wrinkles=True, hair_col='#D8D8DE'))
AGES = dict(child='kid', kid='kid', toddler='toddler', teen='teen', teenager='teen', adult='average', senior='senior', elder='elder', old='elder')
FACE_SHAPES = dict(round=(1.08, .98), long=(.9, 1.1), square=(1.05, .95), narrow=(.86, 1.04), oval=(1.0, 1.0), wide=(1.14, .96))


def apply_look(d):
    """Called from kit.make_look: expand build / age / face_shape into the numeric keys draw_char reads."""
    b = d.get('build') or AGES.get(d.get('age'))
    if b:
        if b not in BUILDS: raise ValueError(f"unknown build '{b}'. Known: {', '.join(sorted(BUILDS))}")
        for k, v in BUILDS[b].items(): d.setdefault(k, v)
    if d.get('face_shape'):
        w, h = FACE_SHAPES[d['face_shape']]; d.setdefault('head_w', w); d.setdefault('head_h', h)
    if d.get('beard') is True: d['beard'] = 'full'
    return d


# ------------------------------------------------------------------ hair
HAIR3 = ('afro', 'ponytail', 'bob', 'braid', 'mohawk', 'spiky', 'side_part', 'receding', 'wavy', 'pigtails', 'topknot', 'buzz', 'flat_top', 'long_wavy', 'bangs', 'bald_sides', 'forelock', 'swept_back')


def _cap(c, R, colr, lw, top=0, fringe=-60, face=0.0, depth=0):
    fs = face * 14; hp = skia.Path(); hp.moveTo(-R - 4, -14 + depth)
    hp.arcTo(skia.Rect(-R - 4, -R - 6, R + 4, R + 4), 188, 164, False)
    hp.cubicTo(R - 8, -44, 46 + fs, fringe - 8, fs, fringe); hp.cubicTo(-44 + fs, fringe + 4, -R + 6, -40, -R - 4, -14 + depth); hp.close()
    shape(c, hp, colr, lw)


def hair_back(c, style, spec, R, lw, face):
    """Hair that sits behind the head disc."""
    col = spec.get('hair_col', '#1C1B22')
    if style == 'afro': circ(c, 0, -22, R + 34, col, lw)
    elif style == 'ponytail':
        sx = -1 if face >= 0 else 1; t = skia.Path(); t.moveTo(sx * R * .6, -R * .6); t.cubicTo(sx * (R + 90), -R * .9, sx * (R + 120), 20, sx * (R + 70), 110); t.cubicTo(sx * (R + 30), 40, sx * (R + 10), -10, sx * R * .6, -R * .1); t.close(); shape(c, t, col, lw)
    elif style in ('bob', 'bangs'):
        p = skia.Path(); p.addRRect(skia.RRect.MakeRectXY(skia.Rect(-R - 14, -R - 4, R + 14, 56), 56, 56)); shape(c, p, col, lw)
    elif style == 'long_wavy':
        p = skia.Path(); p.addRRect(skia.RRect.MakeRectXY(skia.Rect(-R - 18, -R - 6, R + 18, 158), 62, 62)); shape(c, p, col, lw)
        for i in range(4): c.drawLine(-R + 4 + i * 54, 70, -R + 14 + i * 54, 140, ink(lw * .4, shade(col, 1.5)))
    elif style == 'braid':
        sx = -1 if face >= 0 else 1
        for i in range(6): circ(c, sx * (R * .7 + i * 4), 20 + i * 30, 22 - i * 1.5, col, lw * .8)
    elif style == 'pigtails':
        for sx in (-1, 1): circ(c, sx * (R + 34), -20, 38, col, lw); circ(c, sx * (R + 26), 40, 30, col, lw * .9)
    elif style == 'topknot': circ(c, 0, -R - 30, 36, col, lw)


def hair_front(c, style, spec, R, lw, face):
    """Hair drawn on top of the head disc (before the head outline)."""
    col = spec.get('hair_col', '#1C1B22')
    if style in ('afro', 'bob', 'ponytail', 'braid', 'pigtails', 'long_wavy', 'topknot'): _cap(c, R, col, lw, fringe=-58, face=face)
    elif style == 'wavy':
        _cap(c, R, col, lw, fringe=-62, face=face)
        for i in range(7): a = math.radians(190 + i * 26); circ(c, (R + 2) * math.cos(a), (R + 2) * math.sin(a) + 6, 20, col, lw * .7)
    elif style == 'bangs':
        _cap(c, R, col, lw, fringe=-30, face=face)
        for i in range(5): c.drawLine(-70 + i * 35, -34, -70 + i * 35 + 8, -50, ink(lw * .5))
    elif style == 'buzz': _cap(c, R, col, lw * .8, fringe=-86, face=face)
    elif style == 'flat_top':
        _cap(c, R, col, lw, fringe=-70, face=face); poly(c, [(-80, -R + 26), (80, -R + 26), (72, -R - 40), (-72, -R - 40)], col, lw)
    elif style == 'forelock':   # short sides, a deep side part and one lock falling diagonally across the forehead
        _cap(c, R, col, lw, fringe=-74, face=face)
        lk = skia.Path(); lk.moveTo(-48, -82); lk.cubicTo(-6, -86, 54, -74, 72, -24); lk.cubicTo(44, -42, 4, -58, -44, -64); lk.close(); shape(c, lk, col, lw * .8)
    elif style == 'swept_back':   # thick hair combed straight back, high and full on top, no fringe
        hp = skia.Path(); hp.moveTo(-R - 4, -20); hp.cubicTo(-R - 14, -R - 74, R + 14, -R - 80, R + 4, -20)
        hp.cubicTo(R - 14, -60, 40, -86, 0, -84); hp.cubicTo(-40, -86, -R + 14, -60, -R - 4, -20); hp.close(); shape(c, hp, col, lw)
        for i in range(5): x0 = -56 + i * 28; c.drawLine(x0, -90 - (2 - abs(i - 2)) * 3, x0 * 1.1, -112 - (2 - abs(i - 2)) * 10, ink(lw * .4, shade(col, 1.5)))
    elif style == 'side_part':
        _cap(c, R, col, lw, fringe=-52, face=face); c.drawLine(-30, -R + 2, -22, -62, ink(lw * .6, shade(col, 1.6)))
    elif style == 'spiky':
        _cap(c, R, col, lw, fringe=-70, face=face)
        for i in range(7):
            x0 = -76 + i * 25; poly(c, [(x0 - 15, -R + 6), (x0, -R - 44 - (i % 2) * 14), (x0 + 15, -R + 6)], col, lw * .9)
    elif style == 'mohawk':
        for i in range(5): x0 = -44 + i * 22; poly(c, [(x0 - 16, -R + 14), (x0 + 3, -R - 84 - (i % 3) * 14), (x0 + 22, -R + 14)], col, lw * .8)
    elif style in ('receding', 'bald_sides'):
        for sx in (-1, 1):
            tf = skia.Path(); tf.moveTo(sx * 84, -50)
            for (px, py) in ((108, -36), (96, -14), (112, 4), (92, 22)): tf.lineTo(sx * px, py)
            tf.lineTo(sx * 70, 8); tf.lineTo(sx * 74, -30); tf.close(); shape(c, tf, col, lw * .8)


# ------------------------------------------------------------------ beards / moustaches / face features
def beard(c, style, spec, R, lw, face, mx, my):
    col = spec.get('hair_col', '#1C1B22')
    if style == 'goatee':
        p = skia.Path(); p.moveTo(mx - 22, my + 22); p.quadTo(mx, my + 14, mx + 22, my + 22); p.quadTo(mx + 26, R - 2, mx, R + 22); p.quadTo(mx - 26, R - 2, mx - 22, my + 22); p.close(); shape(c, p, col, lw * .8)
    elif style == 'chinstrap':
        p = skia.Path(); p.moveTo(-R + 4, 0); p.quadTo(-R + 6, R - 6, mx, R + 6); p.quadTo(R - 6, R - 6, R - 4, 0); p.lineTo(R - 14, 0); p.quadTo(R - 18, R - 26, mx, R - 20); p.quadTo(-R + 18, R - 26, -R + 14, 0); p.close(); shape(c, p, col, lw * .8)
    elif style == 'stubble':
        r = __import__('random').Random(5)
        for _ in range(70):
            a = r.uniform(.15, .85) * math.pi; rr = r.uniform(.66, .97) * R; x = rr * math.cos(a); y = rr * math.sin(a) * .95 + 8
            if y > my + 4 or (abs(x) > 40 and y > 0): c.drawCircle(x + face * 6, y, 1.6, fp(shade(col, 1.0), 200))
    elif style == 'soul':
        shape(c, _tri(mx, my + 26, 12, 16), col, lw * .6)


def _tri(x, y, w, h):
    p = skia.Path(); p.moveTo(x - w, y); p.lineTo(x + w, y); p.lineTo(x, y + h); p.close(); return p


def moustache(c, style, spec, mx, my, lw):
    col = spec.get('hair_col', '#1C1B22'); p = skia.Path(); my += float(spec.get('moustache_dy', 9))   # sits under the nose, not over it
    if style == 'handlebar':
        p.moveTo(mx, my - 20); p.cubicTo(mx - 20, my - 26, mx - 44, my - 18, mx - 54, my - 36); p.cubicTo(mx - 46, my - 6, mx - 20, my - 8, mx, my - 14)
        p.cubicTo(mx + 20, my - 8, mx + 46, my - 6, mx + 54, my - 36); p.cubicTo(mx + 44, my - 18, mx + 20, my - 26, mx, my - 20)
    elif style == 'pencil':
        p.moveTo(mx - 30, my - 22); p.lineTo(mx + 30, my - 22); p.lineTo(mx + 28, my - 15); p.lineTo(mx - 28, my - 15)
    elif style == 'toothbrush':   # 4.28: a short square moustache under the nose
        p.moveTo(mx - 13, my - 25); p.lineTo(mx + 13, my - 25); p.lineTo(mx + 12, my - 13); p.lineTo(mx - 12, my - 13)
    elif style == 'walrus':
        p.moveTo(mx, my - 22); p.cubicTo(mx - 30, my - 30, mx - 52, my - 10, mx - 46, my + 12); p.cubicTo(mx - 30, my - 2, mx - 10, my - 6, mx, my - 12)
        p.cubicTo(mx + 10, my - 6, mx + 30, my - 2, mx + 46, my + 12); p.cubicTo(mx + 52, my - 10, mx + 30, my - 30, mx, my - 22)
    else: return False
    p.close(); c.drawPath(p, fp(col)); return True


def face_pro(c, spec, R, lw, face, eyy, mx, my, extras, t):
    fx = face * 40; sk = spec.get('skin_d', '#C99F70')
    nose = spec.get('nose')
    if nose:
        nx = face * 36; ny = 18
        if nose == 'round': circ(c, nx, ny, 9, spec['skin'], lw * .6)
        elif nose == 'long':
            p = skia.Path(); p.moveTo(nx - 4, eyy + 6); p.quadTo(nx + 12 * (1 if face >= 0 else -1), ny + 14, nx - 8, ny + 22); c.drawPath(p, ink(lw * .65))
        elif nose == 'pointed': poly(c, [(nx - 10, ny + 10), (nx + 2 * (1 if face >= 0 else -1), ny - 14), (nx + 10, ny + 10)], spec['skin'], lw * .6)
        elif nose == 'big': oval(c, nx - 17, ny - 6, nx + 17, ny + 18, sk, lw * .65)
        elif nose == 'button': circ(c, nx, ny + 2, 6, sk, lw * .5)
    if spec.get('lashes'):
        for ex0 in (-30, 30):
            ex = eye_x(ex0, face)
            for k in range(3): a = math.radians(-125 + k * 28 + (0 if ex0 < 0 else 0)); c.drawLine(ex + 12 * math.cos(a) * (1 if ex0 > 0 else 1), eyy + 12 * math.sin(a), ex + 22 * math.cos(a), eyy + 22 * math.sin(a), ink(lw * .55))
    if spec.get('freckles'):
        for (a, b) in ((-46, 20), (-38, 28), (-54, 28), (46, 20), (38, 28), (54, 28)): c.drawCircle(a + fx * .6, b, 2.4, fp(shade(sk, .85)))
    if spec.get('blush') or extras.get('blush'):
        for sx in (-1, 1): c.drawOval(skia.Rect(sx * 56 + fx * .5 - 15, 22, sx * 56 + fx * .5 + 15, 40), fp('#FF7A8A', 120))
    if spec.get('wrinkles'):
        for k in range(2): p = skia.Path(); p.moveTo(-44, -66 + k * 12); p.quadTo(0, -74 + k * 12, 44, -66 + k * 12); c.drawPath(p, ink(lw * .35, sk))
        for sx in (-1, 1):
            for k in range(2): c.drawLine(sx * 62 + fx, eyy + 6 + k * 8, sx * 78 + fx, eyy + 2 + k * 12, ink(lw * .35, sk))
        c.drawLine(mx - 24, my - 10, mx - 28, my + 6, ink(lw * .35, sk)); c.drawLine(mx + 24, my - 10, mx + 28, my + 6, ink(lw * .35, sk))
    if spec.get('eyeshadow'): [c.drawOval(skia.Rect(eye_x(ex0, face) - 18, eyy - 18, eye_x(ex0, face) + 18, eyy - 8), fp(spec['eyeshadow'], 120)) for ex0 in (-30, 30)]
    if spec.get('lipstick'): pass
    # --- emotion extras
    if extras.get('tears') or extras.get('tears_joy'):
        for ex0 in (-30, 30):
            for k in range(2):
                u = ((t * 1.6) + k * .5 + (0 if ex0 < 0 else .25)) % 1.0; ty = eyy + 12 + u * 70; tx = eye_x(ex0, face) + (14 if ex0 > 0 else -14) * u * (1 if extras.get('tears_joy') else .5)
                d = skia.Path(); d.moveTo(tx, ty - 11); d.cubicTo(tx + 8, ty - 1, tx + 7, ty + 7, tx, ty + 7); d.cubicTo(tx - 7, ty + 7, tx - 8, ty - 1, tx, ty - 11); d.close(); c.drawPath(d, fp('#7FC8F8', int(230 * (1 - u * .5)))); c.drawPath(d, ink(lw * .35, '#3E86B8'))
    if extras.get('vein'):
        x, y = 62 * (1 if face >= 0 else -1) + fx * .3, -64; s = 1 + .15 * math.sin(t * 14)
        for (a, b) in ((-1, -1), (1, -1), (-1, 1), (1, 1)): c.drawLine(x + a * 3 * s, y + b * 3 * s, x + a * 15 * s, y + b * 15 * s, ink(lw * .7, '#C8242C'))
    if extras.get('green'):
        c.drawOval(skia.Rect(-70, 12, 70, 62), fp('#7FD06A', 70))
    if extras.get('zzz'):
        for k in range(3):
            u = ((t * .6) + k * .33) % 1.0; label(c, 'z', 84 + u * 54, -70 - u * 90 - k * 8, 26 + k * 12, '#FFFFFF', font=KALAM, stroke=4, alpha=1 - u * .6)
    if extras.get('hearts'):
        for k in range(3):
            u = ((t * .7) + k * .33) % 1.0; hx_, hy_ = -60 + k * 60 + 10 * math.sin(t * 3 + k), -R - 20 - u * 90; s = 11 + 4 * k
            p = skia.Path(); p.moveTo(hx_, hy_ + s); p.cubicTo(hx_ - 2 * s, hy_ - s * .2, hx_ - s * .5, hy_ - s * 1.2, hx_, hy_ - s * .4); p.cubicTo(hx_ + s * .5, hy_ - s * 1.2, hx_ + 2 * s, hy_ - s * .2, hx_, hy_ + s); p.close()
            c.drawPath(p, fp('#FF4F7A', int(255 * (1 - u * .6))))
    if extras.get('question'):
        label(c, '?', 74 * (1 if face >= 0 else -1), -R + 10 + 6 * math.sin(t * 4), 70, '#FFE27A', font=KALAM, stroke=6, skew=0)


MOUTHS3 = ('frown', 'wavy', 'tongue', 'grin', 'sob', 'pout', 'teeth')


def mouth(c, m, mx, my, lw, t=0.0):
    if m == 'frown': p = skia.Path(); p.moveTo(mx - 17, my + 10); p.quadTo(mx, my - 6, mx + 17, my + 10); c.drawPath(p, ink(lw * .8))
    elif m == 'wavy':
        p = skia.Path(); p.moveTo(mx - 20, my + 4)
        for i in range(4): p.quadTo(mx - 20 + i * 10 + 5, my + (-4 if i % 2 == 0 else 12), mx - 20 + (i + 1) * 10, my + 4)
        c.drawPath(p, ink(lw * .8))
    elif m == 'tongue':
        mp = skia.Path(); mp.moveTo(mx - 18, my - 2); mp.lineTo(mx + 18, my - 2); mp.cubicTo(mx + 16, my + 14, mx - 16, my + 14, mx - 18, my - 2); mp.close(); shape(c, mp, '#5A1A1E', lw * .7)
        oval(c, mx - 9, my + 4, mx + 11, my + 26, '#E0606C', lw * .6)
    elif m == 'grin':
        mp = skia.Path(); mp.moveTo(mx - 26, my - 8); mp.lineTo(mx + 26, my - 8); mp.cubicTo(mx + 24, my + 30, mx - 24, my + 30, mx - 26, my - 8); mp.close()
        c.drawPath(mp, fp('#5A1A1E')); c.save(); c.clipPath(mp, doAntiAlias=True); c.drawRect(skia.Rect(mx - 28, my - 9, mx + 28, my + 3), fp('#FAFAF4'))
        c.drawOval(skia.Rect(mx - 14, my + 14, mx + 14, my + 36), fp('#D05860')); c.restore(); c.drawPath(mp, ink(lw * .7))
    elif m == 'sob':
        p = skia.Path(); p.moveTo(mx - 18, my + 12); p.quadTo(mx, my - 14 + 3 * math.sin(t * 22), mx + 18, my + 12); p.quadTo(mx, my + 2, mx - 18, my + 12); c.drawPath(p, fp('#5A1A1E')); c.drawPath(p, ink(lw * .7))
    elif m == 'pout': oval(c, mx - 9, my - 2, mx + 9, my + 8, '#E07A86', lw * .6)
    elif m == 'teeth':
        rect(c, mx - 20, my - 6, mx + 20, my + 10, '#FAFAF4', lw * .6, r=4); c.drawLine(mx - 20, my + 2, mx + 20, my + 2, ink(lw * .3)); c.drawLine(mx, my - 6, mx, my + 10, ink(lw * .3))
    else: c.drawLine(mx - 12, my + 2, mx + 12, my + 2, ink(lw * .8))


EMOTIONS3 = {  # eyes, mouth, brow, brow_tilt, extras
    'cry': ('half', 'sob', 0.0, -1.0, {'tears': 1}), 'laugh': ('closed', 'grin', 0.5, 0.0, {'tears_joy': 1}),
    'doubt': ('half', 'flat', 1.0, 0.7, {'pupil': 1}), 'suspicious': ('half', 'flat', .9, .7, {'pupil': 1}),
    'focus': ('dot', 'flat', -0.4, 0.5, {}), 'sleepy': ('closed', 'mid', -0.3, -0.4, {'zzz': 1}),
    'disgust': ('half', 'wavy', -0.2, 0.7, {'green': 1}), 'surprise': ('wide', 'o', 1.0, 0.0, {}),
    'scared': ('wide', 'wavy', 1.0, -1.0, {'sweat': True}), 'mocking': ('half', 'tongue', 0.6, 0.4, {}),
    'confused': ('wide', 'wavy', 0.6, -0.5, {'question': 1}), 'love': ('closed', 'smile', 0.4, 0.0, {'hearts': 1, 'blush': 1}),
    'bored': ('half', 'frown', -0.3, -0.2, {}), 'proud': ('half', 'smile', 0.7, 0.2, {}), 'furious': ('dot', 'teeth', 0.0, 1.0, {'vein': 1}),
    'laughing': ('closed', 'grin', 0.5, 0.0, {'tears_joy': 1}), 'crying': ('half', 'sob', 0.0, -1.0, {'tears': 1}), 'frown': ('dot', 'frown', 0.0, 0.3, {}),
    'fear': ('wide', 'wavy', 1.0, -1.0, {'sweat': True}), 'shock': ('wide', 'o', 1.0, 0.0, {}), 'doubtful': ('half', 'flat', 1.0, 0.7, {'pupil': 1}),
    'disgusted': ('half', 'wavy', -0.2, 0.7, {'green': 1}), 'concentrating': ('dot', 'flat', -0.4, 0.5, {}), 'sleeping': ('closed', 'mid', -0.3, -0.4, {'zzz': 1})}
EMOTIONS.update({k: v for k, v in EMOTIONS3.items() if k not in EMOTIONS})


# ------------------------------------------------------------------ outfits
OUTFITS3 = ('sports', 'tracksuit', 'winter', 'summer', 'polo', 'cardigan', 'tuxedo', 'gown', 'kimono', 'poncho', 'sari', 'tartan', 'dashiki', 'redcoat', 'legion', 'raincoat', 'tanktop', 'overcoat', 'swimsuit')
LONG3 = dict(gown=-8, kimono=-14, sari=-10, poncho=-150, overcoat=-90, raincoat=-110, legion=-170, redcoat=-120)
def merge_kx():
    """Called once kit_extra is fully loaded (either import order works)."""
    if getattr(KX, 'OUTFITS', None) is None or not hasattr(KX, 'LONG'): return
    if not set(OUTFITS3) <= set(KX.OUTFITS): KX.OUTFITS = tuple(KX.OUTFITS) + tuple(o for o in OUTFITS3 if o not in KX.OUTFITS)
    KX.LONG.update(LONG3)


try: merge_kx()
except Exception: pass


def skirt3(c, spec, lw, BOT):
    o = spec.get('outfit'); col = spec['suit']; hem = LONG3.get(o)
    if hem is None: return
    flare = {'gown': 118, 'kimono': 104, 'sari': 104, 'poncho': 120, 'overcoat': 100, 'raincoat': 102, 'legion': 96, 'redcoat': 96}.get(o, 100)
    sk = skia.Path(); sk.moveTo(-78, BOT - 60); sk.lineTo(78, BOT - 60); sk.lineTo(flare, hem); sk.lineTo(-flare, hem); sk.close(); shape(c, sk, col, lw)
    sh = skia.Path(); sh.moveTo(26, BOT - 50); sh.lineTo(78, BOT - 60); sh.lineTo(flare, hem); sh.lineTo(48, hem); sh.close(); c.save(); c.clipPath(sk, doAntiAlias=True); c.drawPath(sh, fp(spec['suit_d']))
    if o == 'legion':
        for k in range(5): c.drawRect(skia.Rect(-80 + k * 32, hem - 60, -64 + k * 32, hem), fp(shade(col, .7)))
    if o == 'tartan':
        pass
    c.restore(); c.drawPath(sk, ink(lw))
    if o == 'redcoat': c.drawLine(0, BOT - 40, 0, hem, ink(lw * .55, spec['suit_d']))


def body_detail(c, spec, lw, TOP, BOT):
    o = spec.get('outfit'); col = spec['suit']; dk = spec['suit_d']; acc = spec.get('shirt', '#F4EFE2'); tie = spec.get('tie', '#A8232B')
    if o == 'sports':
        c.drawRect(skia.Rect(-90, TOP + 70, 90, TOP + 98), fp(acc)); c.drawRect(skia.Rect(-90, TOP + 106, 90, TOP + 120), fp(acc))
        label(c, str(spec.get('number', 10)), 0, BOT - 40, 120, acc, font=KALAM, align='center', stroke=0, skew=0)
        v = skia.Path(); v.moveTo(-30, TOP - 4); v.lineTo(0, TOP + 36); v.lineTo(30, TOP - 4); c.drawPath(v, fp(spec['skin_d']))
    elif o == 'tracksuit':
        for sx in (-1, 1): c.drawRect(skia.Rect(sx * 70 - 8, TOP, sx * 70 + 8, BOT), fp(acc))
        c.drawLine(0, TOP + 10, 0, BOT, ink(lw * .7, dk)); circ(c, 0, TOP + 12, 6, acc, lw * .4)
    elif o == 'winter':
        for yy in range(int(TOP) + 40, int(BOT), 52): c.drawLine(-84, yy, 84, yy, ink(lw * .8, dk))
        c.drawRect(skia.Rect(-60, TOP - 4, 60, TOP + 34), fp(spec.get('scarf', '#C8242C'))); c.drawLine(40, TOP + 30, 50, TOP + 120, ink(lw * 1.5, spec.get('scarf', '#C8242C')))
    elif o == 'summer':
        for (x, y) in ((-50, 60), (30, 40), (-10, 130), (50, 150), (-56, 210), (20, 240)): circ(c, x, TOP + y, 11, spec.get('flower', '#FFB04A'), lw * .3)
        v = skia.Path(); v.moveTo(-34, TOP - 4); v.lineTo(0, TOP + 60); v.lineTo(34, TOP - 4); c.drawPath(v, fp(spec['skin_d']))
    elif o == 'polo':
        poly(c, [(-34, TOP - 4), (-6, TOP + 18), (-6, TOP + 70), (6, TOP + 70), (6, TOP + 18), (34, TOP - 4)], shade(col, 1.18), lw * .6); c.drawLine(0, TOP + 18, 0, TOP + 70, ink(lw * .5))
    elif o == 'cardigan':
        c.drawRect(skia.Rect(-60, TOP - 4, 60, BOT), fp(acc)); c.drawLine(0, TOP + 4, 0, BOT, ink(lw * .8))
        for k in range(4): circ(c, 12, TOP + 50 + k * 50, 5, '#E8D8A8', lw * .4)
    elif o == 'tuxedo':
        v = skia.Path(); v.moveTo(-34, TOP - 4); v.lineTo(0, TOP + 120); v.lineTo(34, TOP - 4); v.close(); c.drawPath(v, fp('#FAFAF4'))
        for sx in (-1, 1): poly(c, [(sx * 36, TOP - 2), (sx * 4, TOP + 120), (sx * 14, TOP + 120), (sx * 56, TOP + 20)], shade(col, .55), lw * .6)
        b = skia.Path(); b.moveTo(0, TOP + 28); b.lineTo(-22, TOP + 16); b.lineTo(-22, TOP + 40); b.close(); b.moveTo(0, TOP + 28); b.lineTo(22, TOP + 16); b.lineTo(22, TOP + 40); b.close(); shape(c, b, '#14141A', lw * .6)
        for k in range(3): circ(c, 0, TOP + 60 + k * 22, 3.5, '#14141A', lw * .3)
    elif o == 'gown':
        nk = skia.Path(); nk.addArc(skia.Rect(-44, TOP - 36, 44, TOP + 34), 12, 156); c.drawPath(nk, ink(lw * .7)); c.drawRect(skia.Rect(-84, BOT - 38, 84, BOT - 22), fp(spec.get('sash', '#F2C14E')))
    elif o == 'kimono':
        poly(c, [(-34, TOP - 4), (14, BOT), (-8, BOT), (-52, TOP + 6)], shade(col, 1.2), lw * .6); poly(c, [(34, TOP - 4), (-14, BOT), (8, BOT), (52, TOP + 6)], shade(col, .85), lw * .6)
        c.drawRect(skia.Rect(-90, BOT - 70, 90, BOT - 20), fp(spec.get('sash', '#F2C14E'))); c.drawLine(-90, BOT - 70, 90, BOT - 70, ink(lw * .5))
    elif o == 'poncho':
        for k in range(5): c.drawRect(skia.Rect(-90, TOP + 40 + k * 46, 90, TOP + 54 + k * 46), fp(spec.get('stripe', '#F2C14E') if k % 2 == 0 else acc))
        poly(c, [(-24, TOP - 4), (0, TOP + 30), (24, TOP - 4)], spec['skin_d'], lw * .6)
    elif o == 'sari':
        poly(c, [(-84, TOP + 30), (84, BOT - 60), (84, BOT - 30), (-84, TOP + 76)], spec.get('drape', '#F2C14E'), lw * .6)
        c.drawRect(skia.Rect(-84, BOT - 22, 84, BOT), fp(spec.get('drape', '#F2C14E')))
    elif o == 'tartan':
        for k in range(6): c.drawRect(skia.Rect(-90, TOP + 8 + k * 42, 90, TOP + 16 + k * 42), fp(shade(col, .55), 190)); c.drawRect(skia.Rect(-80 + k * 32, TOP, -72 + k * 32, BOT), fp(shade(col, .55), 190))
        c.drawRect(skia.Rect(-84, TOP + 14, 84, TOP + 20), fp(acc, 150))
    elif o == 'dashiki':
        poly(c, [(-44, TOP - 4), (0, TOP + 60), (44, TOP - 4)], spec.get('trim', '#F2C14E'), lw * .6)
        for k in range(4): c.drawLine(-60 + k * 40, TOP + 110, -40 + k * 40, TOP + 150, ink(lw * 1.2, spec.get('trim', '#F2C14E')))
        c.drawRect(skia.Rect(-84, BOT - 40, 84, BOT - 26), fp(spec.get('trim', '#F2C14E')))
    elif o == 'redcoat':
        for sx in (-1, 1): poly(c, [(sx * 6, TOP + 6), (sx * 66, TOP + 150), (sx * 56, TOP + 160), (sx * 0, TOP + 40)], '#F4EFE2', lw * .6)
        for k in range(5): circ(c, 0, TOP + 50 + k * 34, 5, '#E8B84A', lw * .4)
        c.drawRect(skia.Rect(-90, BOT - 40, 90, BOT - 28), fp('#F4EFE2'))
    elif o == 'legion':
        for k in range(5): c.drawLine(-84, TOP + 30 + k * 36, 84, TOP + 30 + k * 36, ink(lw * .8, '#6A6E7C'))
        c.drawRect(skia.Rect(-90, BOT - 46, 90, BOT - 26), fp('#7A4E2E'))
    elif o == 'raincoat':
        c.drawLine(0, TOP + 6, 0, BOT, ink(lw * .8, dk)); poly(c, [(-60, TOP - 4), (0, TOP + 40), (60, TOP - 4), (80, TOP + 34), (-80, TOP + 34)], shade(col, 1.12), lw * .6)
    elif o == 'tanktop':
        c.drawRect(skia.Rect(-90, TOP - 6, -50, TOP + 60), fp(spec['skin'])); c.drawRect(skia.Rect(50, TOP - 6, 90, TOP + 60), fp(spec['skin']))
        v = skia.Path(); v.addArc(skia.Rect(-50, TOP - 40, 50, TOP + 50), 10, 160); c.drawPath(v, ink(lw * .6))
    elif o == 'overcoat':
        poly(c, [(-50, TOP - 4), (0, TOP + 80), (50, TOP - 4), (70, TOP + 40), (0, TOP + 120), (-70, TOP + 40)], shade(col, 1.15), lw * .6); c.drawLine(0, TOP + 80, 0, BOT, ink(lw * .7, dk))
        for k in range(3): circ(c, 10, TOP + 130 + k * 36, 5, '#14141A', lw * .4)
    elif o == 'swimsuit': c.drawRect(skia.Rect(-90, BOT - 60, 90, BOT), fp(spec.get('trunks', '#2F7ACB')))


def accessories(c, spec, lw, TOP, BOT, SHOULDER):
    """Drawn over the torso."""
    if spec.get('scarf') and spec.get('outfit') != 'winter':
        col = spec['scarf'] if isinstance(spec['scarf'], str) else '#C8242C'
        c.drawRect(skia.Rect(-58, TOP - 8, 58, TOP + 28), fp(col)); c.drawRect(skia.Rect(-58, TOP - 8, 58, TOP + 28), ink(lw * .7)); c.drawLine(38, TOP + 26, 48, TOP + 110, ink(lw * 2.4, col)); c.drawLine(38, TOP + 26, 48, TOP + 110, ink(lw * .5))
    if spec.get('necklace'): p = skia.Path(); p.addArc(skia.Rect(-34, TOP - 20, 34, TOP + 50), 15, 150); c.drawPath(p, ink(lw * .5, '#F2C14E')); circ(c, 0, TOP + 49, 6, '#C8242C', lw * .4)
    if spec.get('backpack'):
        for sx in (-1, 1): c.drawLine(sx * 40, TOP + 6, sx * 44, TOP + 130, ink(lw * 1.8, spec['backpack'] if isinstance(spec['backpack'], str) else '#2F5A9A'))


def back_accessories(c, spec, lw, TOP, BOT):
    if spec.get('backpack'): rect(c, -62, TOP + 10, 62, BOT - 40, spec['backpack'] if isinstance(spec['backpack'], str) else '#2F5A9A', lw, r=28); rect(c, -36, TOP + 90, 36, BOT - 70, shade('#2F5A9A', 1.2), lw * .6, r=12)


# ------------------------------------------------------------------ poses / actions
ARM3 = {  # left arm (elbow, hand, show_hand); right arm is mirrored.   x<0 = away from the body centre
    'sw1': ((-98, -236), (-122, -192), True), 'sw2': ((-86, -236), (-74, -150), True),
    'run_f': ((-120, -300), (-170, -350), True), 'run_b': ((-80, -250), (-46, -168), True),
    'carry': ((-100, -236), (-30, -214), True), 'phone': ((-124, -330), (-98, -414), True),
    'wheel': ((-92, -262), (-44, -240), True), 'type_a': ((-92, -252), (-40, -212), True), 'type_b': ((-92, -250), (-40, -228), True),
    'hug': ((-126, -290), (-26, -300), True), 'shake': ((-128, -268), (-232, -262), True), 'shake_b': ((-128, -262), (-232, -282), True),
    'give': ((-120, -258), (-240, -236), True), 'receive': ((-120, -250), (-210, -262), True), 'low': ((-110, -200), (-132, -100), True),
    'reach': ((-130, -300), (-236, -340), True), 'sit_hands': ((-84, -226), (-40, -170), True), 'open_door': ((-128, -280), (-220, -300), True),
    'cheer': ((-138, -392), (-158, -508), True), 'fall': ((-150, -330), (-206, -420), True), 'guard': ((-96, -282), (-52, -346), True)}


def _raw(a, b, k): return ('lerp', a, b, k)


def A_walk(tt, f, **k): ph = tt * 11; return dict(legs=_walk(ph, 46, 20), bob=7 * abs(math.sin(ph)), arms=(_raw('sw1', 'sw2', .5 + .5 * math.sin(ph)), _raw('sw2', 'sw1', .5 + .5 * math.sin(ph))))


def _walk(phase, stride, lift):
    a = math.sin(phase); return ((-10, a * stride, max(0, math.cos(phase)) * lift), (10, -a * stride, max(0, -math.cos(phase)) * lift))


def A_run(tt, f, **k):
    ph = tt * 16; s = .5 + .5 * math.sin(ph); d = 1 if f >= 0 else -1
    return dict(legs=_walk(ph, 84, 58), bob=16 * abs(math.sin(ph)), arms=(_raw('run_f', 'run_b', s), _raw('run_b', 'run_f', s)), rot=-7 * d)


def A_jump(tt, f, **k):
    u = (tt * 1.5) % 1.0; h = 130 * math.sin(math.pi * u)
    return dict(legs=((-24, -12, 36 + h), (24, 12, 36 + h)), bob=h, hipdrop=-h, arms=('cheer', 'cheer'), squash=.1 if u < .1 else 0)


SEAT = 72   # default seat height above the floor (actor scale): hips there, thighs level, shins to the floor


def sit_legs(f, seat=SEAT):
    """legs of a seated body whose hips are `seat` above the floor. 3/4 / side view: thighs forward and level, shins down
    (feet hang if the seat is higher than the shin). Front view: thighs come toward the camera, so the knees sit just
    under the hips and a little apart."""
    from .kit import SHIN
    hy = -seat
    if abs(f) >= .3:   # the thighs reach past the round body so the lap shows; shins hang from the knees
        d = 1 if f >= 0 else -1; fl = min(0.0, hy + 6 + SHIN * 1.25)
        return ((-8, d * 124, -fl, d * 112, hy + 6), (8, d * 136, -fl, d * 124, hy + 8))
    fl = min(0.0, hy + 26 + SHIN * 1.1)
    return ((-30, -16, -fl, -14, hy + 26), (30, 16, -fl, 14, hy + 26))


SIT_T = .35   # seconds to sit down / stand up


def _seated(f, seat, u):
    """u = 0 standing .. 1 seated: the hips go down and the knees come forward together (no pop between the two)."""
    u = ease(min(max(u, 0.0), 1.0)); hd = (136 - seat) * u; S = sit_legs(f, seat)
    d = (1 if f >= 0 else -1) if abs(f) >= .3 else 0
    T = [(lg[0], 0.0, 0.0, d * 9 + (0 if d else lg[3] * .3), -68.0) for lg in S]   # a standing leg as hip / foot / knee
    legs = tuple(tuple(lerp(a, b, u) for a, b in zip(t_, s_)) for t_, s_ in zip(T, S))
    arms = ('sit_hands', 'sit_hands') if u > .5 else ('down', 'down')
    return dict(hipdrop=hd, bob=-hd, legs=legs, arms=arms if u in (0.0, 1.0) else (_raw('down', 'sit_hands', u), _raw('down', 'sit_hands', u)), legs_front=abs(f) >= .3 and u > .5)


def A_sit(tt, f, **k): return _seated(f, k.get('seat') or SEAT, K(tt, 0, SIT_T))


def A_stand_up(tt, f, **k): return _seated(f, k.get('seat') or SEAT, 1 - K(tt, 0, SIT_T))


def A_lie(tt, f, **k):
    d = 1 if f >= 0 else -1; u = K(tt, 0, .6)
    return dict(rot=90 * d * ease(u), dy=46 * ease(u), legs=((-22, 0, 0), (22, 0, 0)), arms=('down', 'down'))


def A_fall(tt, f, **k):
    d = 1 if f >= 0 else -1; u = K(tt, 0, .7)
    return dict(rot=-95 * d * u * u, dy=46 * u * u, arms=('fall', 'fall'), legs=((-24, 20 * u, 0), (24, 36 * u, 0)))


def A_get_up(tt, f, **k):
    d = 1 if f >= 0 else -1; u = K(tt, 0, .9)
    return dict(rot=-95 * d * (1 - ease(u)), dy=46 * (1 - ease(u)), arms=('fall' if u < .5 else 'down', 'fall' if u < .5 else 'down'))


def A_pick_up(tt, f, **k):
    u = K(tt, 0, 1.3); lo = math.sin(math.pi * min(u, 1)) ; return dict(arms=(_raw('down', 'low', lo), _raw('down', 'low', lo)), squash=.14 * lo, bob=-10 * lo)


def A_carry(tt, f, **k): return dict(arms=('carry', 'carry'))


def A_phone(tt, f, **k): return dict(arms=('down', 'phone'))


def A_type(tt, f, **k): s = .5 + .5 * math.sin(tt * 15); return dict(**A_sit(tt, f, **k) | dict(arms=(_raw('type_a', 'type_b', s), _raw('type_b', 'type_a', s))))


def A_drive(tt, f, **k):
    d = A_sit(tt, f); d['arms'] = ('wheel', 'wheel'); d['legs'] = None; d['legs_front'] = False; return d


def A_hug(tt, f, **k): return dict(arms=('hug', 'hug'), squash=.03 * math.sin(tt * 4))


def A_handshake(tt, f, **k): s = .5 + .5 * math.sin(tt * 9); return dict(arms=('down', _raw('shake', 'shake_b', s)))


def A_give(tt, f, **k): u = K(tt, 0, .5); return dict(arms=('down', _raw('down', 'give', ease(u))))


def A_receive(tt, f, **k): u = K(tt, 0, .5); return dict(arms=('down', _raw('down', 'receive', ease(u))))


def A_open_door(tt, f, **k): u = K(tt, 0, .6); return dict(arms=('down', _raw('down', 'open_door', ease(u))), legs=_walk(tt * 6, 16, 6) if u < 1 else None)


def A_cheer(tt, f, **k): s = .5 + .5 * math.sin(tt * 8); return dict(arms=(_raw('cheer', 'up', s), _raw('up', 'cheer', s)), bob=8 * abs(math.sin(tt * 8)))


def A_guard(tt, f, **k): return dict(arms=('guard', 'guard'))


def A_cry(tt, f, **k): return dict(arms=('head', 'head'), squash=.03 * math.sin(tt * 20))


def A_sneak(tt, f, **k):
    """PRO 4.13: tiptoe, crouched, hands up at the chest (move it with "walk")."""
    ph = tt * 6.5; return dict(legs=_walk(ph, 26, 14), bob=3 * abs(math.sin(ph)) - 10, arms=('hold', 'hold'), squash=.06)


def A_crawl(tt, f, **k):
    """PRO 4.13: on hands and knees, the hands reaching forward in turn (move it with "walk" toward the hole). Drawn side-on."""
    from .work import reach
    d = 1 if f >= 0 else -1; u = ease(K(tt, 0, .5)); ph = tt * 6; a = math.sin(ph); th = 66 * d * u
    hands = [(d * (118 + 22 * a * sg), -262 + 10 * sg) for sg in (-1, 1)]
    legs = ((-6, d * 70 - 10 * a, 44, d * 82, -120), (6, d * 70 + 10 * a, 44, d * 82, -120)) if u > .3 else None   # knees down toward the floor, shins back
    pts = [hands[0], hands[1], (-6 + 82 * d, -120), (6 + 82 * d, -120), (-6 + 70 * d, -44), (6 + 70 * d, -44)]
    r = math.radians(th); ys = [-130 + (px * math.sin(r) + (py + 130) * math.cos(r)) for px, py in pts]
    return dict(rot=th, dy=-max(ys) * u, legs=legs, arms=(reach(-1, *hands[0], 1.0, 'open'), reach(1, *hands[1], 1.0, 'open')), bob=2 * abs(a), squash=0.0)


def A_climb(tt, f, **k):
    """PRO 4.13: climbing a pipe or a ladder, hand over hand (move it up with "climb": [y_from, y_to])."""
    ph = tt * 5.5; a = .5 + .5 * math.sin(ph)
    return dict(arms=(_raw('up', 'hat', a), _raw('hat', 'up', a)), legs=((-18, 0, 50 * a), (18, 0, 50 * (1 - a))), bob=10 * a)


ACTIONS = dict(stand_up=A_stand_up, walk_in_place=A_walk, run=A_run, jump=A_jump, sit=A_sit, lie=A_lie, fall=A_fall, get_up=A_get_up, pick_up=A_pick_up, carry=A_carry, phone_call=A_phone,
               type=A_type, drive=A_drive, hug=A_hug, handshake=A_handshake, give=A_give, receive=A_receive, open_door=A_open_door, cheer=A_cheer, guard=A_guard, sob=A_cry, sneak=A_sneak, crawl=A_crawl, climb=A_climb)
SEATED = ('sit', 'type', 'drive')
PROFILE = ('crawl',)   # poses drawn side-on (the face turns fully to the side it moves)  # poses that expect a seat under the character


def rear_head(c, spec, R, lw):
    """Back of the head (rear_view / over-the-shoulder): hair or skin covers the whole disc, plus ears."""
    hair = spec.get('hair', 'short')
    for sx in (-1, 1): circ(c, sx * (R - 2), 4, 16, spec['skin'], lw * .7)
    if hair in ('bald', 'receding', 'bald_sides', 'none'):
        c.drawCircle(0, 0, R - 2, fp(spec['skin'])); c.drawCircle(0, 0, R - 2, fp(spec['skin_d'], 90))
        if hair in ('receding', 'bald_sides'): c.drawArc(skia.Rect(-R, -R, R, R), 150, 240, True, fp(spec.get('hair_col', '#1C1B22')))
    else: c.drawCircle(0, 0, R - 2, fp(spec.get('hair_col', '#1C1B22'))); c.drawArc(skia.Rect(-R + 18, -R + 12, R - 18, R - 30), 200, 60, False, ink(lw * 1.2, (92, 96, 122)))
    c.drawCircle(0, 0, R, ink(lw))
