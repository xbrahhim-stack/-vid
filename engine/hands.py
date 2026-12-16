"""Hands and gestures (4.9): real hand shapes instead of a ball, new gesture poses, and hands that move while talking.

Hand shapes (picked from the arm pose, drawn as one cartoon-glove silhouette with a single outline):
  ball    the old round hand (holding things, hands at rest)
  fist    a closed hand (celebrate, chin)
  point   index finger out along the forearm (pose "point")
  open    palm with the fingers along the forearm (present, explain, shrug)
  up      palm out, fingers up (wave, stop, push)
  thumb   thumbs up                          (pose "thumbs_up")
  count   1-5 fingers up                     (poses "count1".."count5"; a list card counts its number on the host's fingers)
New poses: thumbs_up, count1..count5, stop, palms, idea (index up), fist_pump, talk (hands move with the speech).
While a character talks with pose "explain" or "talk", the hands change gesture every 1-2 s (its own rhythm).
TS_HANDS=0 gives back the round hands and still arms exactly."""
import math, os, random
from functools import lru_cache
import skia

LIVE = os.environ.get("TS_HANDS", "1") != "0"
INK_C = skia.Color(26, 22, 26)
G = 1.35   # gesture hand scale

# extra arm positions (left arm: elbow, hand, show_hand; mirrored for the right arm)
ARM4 = {
    'thumb': ((-124, -262), (-160, -318), True), 'stop': ((-126, -292), (-196, -330), True),
    'palm': ((-118, -248), (-180, -262), True), 'point_up': ((-126, -286), (-146, -372), True),
    'fist_up': ((-140, -300), (-150, -396), True), 'talk_a': ((-122, -262), (-168, -300), True),
    'talk_b': ((-112, -250), (-150, -248), True),
}
for _n in range(1, 6): ARM4[f'count{_n}'] = ((-126, -286), (-150, -366), True)

HAND = {'point': 'point', 'present': 'open', 'gesture': 'open', 'shrug': 'open', 'palm': 'open', 'talk_a': 'open', 'talk_b': 'open',
        'wave': 'up', 'push': 'up', 'stop': 'up', 'head': 'open', 'up': 'fist', 'fist_up': 'fist', 'chin': 'fist', 'cheer': 'fist',
        'thumb': 'thumb', 'point_up': 'idx_up', 'reach': 'open', 'give': 'open', 'receive': 'open', 'shake': 'open', 'shake_b': 'open'}
for _n in range(1, 6): HAND[f'count{_n}'] = f'count{_n}'

POSES4 = dict(thumbs_up=('down', 'thumb'), stop=('down', 'stop'), palms=('palm', 'palm'), idea=('down', 'point_up'),
              fist_pump=('down', 'fist_up'), talk=('gesture', 'down'), **{f'count{n}': ('down', f'count{n}') for n in range(1, 6)})


def hand_of(spec):
    """Hand shape for an arm spec: 'name', ('from', 'to', k) or ('lerp', a, b, k)."""
    if isinstance(spec, str): return HAND.get(spec, 'ball')
    if spec[0] == 'at': return spec[4]
    if spec[0] == 'lerp': return hand_of(spec[2] if spec[3] > .5 else spec[1])
    return hand_of(spec[1] if spec[2] > .5 else spec[0])


def _paints(lw, skin):
    o = skia.Paint(AntiAlias=True, Color=INK_C, Style=skia.Paint.kStroke_Style, StrokeCap=skia.Paint.kRound_Cap)
    f = skia.Paint(AntiAlias=True, Color=skin if isinstance(skin, int) else _col(skin), Style=skia.Paint.kStroke_Style, StrokeCap=skia.Paint.kRound_Cap)
    return o, f


def _col(v):
    from .kit import col
    return col(v, 255)


def draw(c, shape, hx, hy, ang, side, skin, lw):
    """Draw hand `shape` at (hx, hy). ang = forearm direction (radians, screen coords). side -1 left arm, +1 right arm."""
    from .kit import circ
    if shape == 'ball' or not LIVE: circ(c, hx, hy, 13, skin, lw * .8); return
    ow = lw * .8; up = -math.pi / 2; fingers = []; r = 13.5
    c.save(); c.translate(hx, hy); c.scale(G, G); c.translate(-hx, -hy)   # gesture hands read a bit bigger than the round one
    out = 1 if math.cos(ang) >= 0 else -1          # the side the hand faces on screen
    if shape == 'fist': r = 14.5; fingers = [(ang + out * 1.9, 9, 9.5)]                                   # a thumb tucked on the side
    elif shape == 'point': fingers = [(ang, 30, 9), (ang - out * 1.25, 12, 9)]
    elif shape == 'idx_up': fingers = [(up, 31, 9), (up + out * 1.3, 12, 9)]
    elif shape in ('open', 'up'):
        a0 = ang if shape == 'open' else up
        fingers = [(a0 + d, 25 - abs(d) * 9, 8.5) for d in (-.42, -.14, .14, .42)] + [(a0 - out * 1.15, 19, 9)]
    elif shape == 'thumb': r = 14.5; fingers = [(up, 28, 10)]
    elif shape.startswith('count'):
        n = int(shape[5:]); spread = [(0,), (-.16, .16), (-.3, 0, .3), (-.4, -.14, .14, .4), (-.4, -.14, .14, .4)][n - 1]
        fingers = [(up + d, 27 - abs(d) * 8, 8.5) for d in spread] + ([(up - out * 1.2, 21, 9)] if n == 5 else [])
        r = 14.5
    o, f = _paints(lw, skin)
    if shape == 'thumb':          # a fist turned sideways: stacked fingers, the thumb up on top
        fx_ = hx + out * 3; tx = hx - out * 6
        o.setStrokeWidth(11 + ow); c.drawLine(tx, hy - 6, tx, hy - 30, o)
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(fx_ - 15 - ow / 2, hy - 12 - ow / 2, fx_ + 15 + ow / 2, hy + 16 + ow / 2), 12, 12), skia.Paint(AntiAlias=True, Color=INK_C))
        f.setStrokeWidth(11 - ow); c.drawLine(tx, hy - 6, tx, hy - 30, f)
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(fx_ - 15 + ow / 2, hy - 12 + ow / 2, fx_ + 15 - ow / 2, hy + 16 - ow / 2), 10, 10), skia.Paint(AntiAlias=True, Color=f.getColor()))
        for yy in (hy - 3, hy + 4, hy + 11): c.drawLine(fx_ + out * 2, yy, fx_ + out * 13, yy, skia.Paint(AntiAlias=True, Color=INK_C, Style=skia.Paint.kStroke_Style, StrokeWidth=ow * .6, StrokeCap=skia.Paint.kRound_Cap))
        c.restore(); return
    seg = [(hx, hy, hx + math.cos(a) * L, hy + math.sin(a) * L, w) for a, L, w in fingers]
    for x0, y0, x1, y1, w in seg: o.setStrokeWidth(w + ow); c.drawLine(x0, y0, x1, y1, o)
    c.drawCircle(hx, hy, r + ow / 2, skia.Paint(AntiAlias=True, Color=INK_C))
    for x0, y0, x1, y1, w in seg: f.setStrokeWidth(max(1.0, w - ow)); c.drawLine(x0, y0, x1, y1, f)
    c.drawCircle(hx, hy, r - ow / 2, skia.Paint(AntiAlias=True, Color=f.getColor()))
    kp = skia.Paint(AntiAlias=True, Color=INK_C, Style=skia.Paint.kStroke_Style, StrokeWidth=ow * .6, StrokeCap=skia.Paint.kRound_Cap)
    if shape == 'fist':          # finger gaps on top of the fist (straight lines: never reads as a face)
        for dx in (-4.5, 4.5): c.drawLine(hx + dx, hy - r * .85, hx + dx, hy - r * .35, kp)
    elif shape.startswith('count'):   # the folded fingers: short gaps at the bottom of the palm
        for dx in (-3.5, 3.5): c.drawLine(hx + dx, hy + r * .3, hx + dx, hy + r * .8, kp)
    c.restore()


# ---------------------------------------------------------------- talking hands
TALK_SETS = {'explain': [('gesture', 'down'), ('talk_a', 'down'), ('palm', 'down'), ('talk_b', 'down'), ('present', 'down')],
             'talk': [('gesture', 'down'), ('talk_a', 'palm'), ('palm', 'palm'), ('down', 'present'), ('talk_b', 'talk_a'), ('gesture', 'talk_b')]}


@lru_cache(maxsize=256)
def _keys(seed, pose, upto):
    r = random.Random(seed * 31337 + len(pose)); t = 0.0; out = []; opts = TALK_SETS[pose]; last = 0
    while t < upto:
        i = r.randrange(len(opts) - 1); i = i + 1 if i >= last else i; last = i      # never the same gesture twice
        out.append((t, opts[i])); t += r.uniform(1.0, 1.9)
    return tuple(out)


def talk_arms(t, ph, pose, t_start):
    """Arms while talking: a new gesture every 1-2 s, eased over 0.3 s from the one before."""
    u = t - t_start; keys = _keys(int(round(ph * 1000)), pose, int(u) + 6)
    prev = POSES4.get(pose, ('gesture', 'down')); cur, kt = prev, 0.0
    for k_t, arms in keys:
        if k_t > u: break
        prev, cur, kt = cur, arms, k_t
    k = min(max((u - kt) / .3, 0.0), 1.0); k = .5 - .5 * math.cos(math.pi * k)
    if k >= 1: return cur
    return tuple(('lerp', prev[i], cur[i], k) if prev[i] != cur[i] else cur[i] for i in range(2))
