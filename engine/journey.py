"""TRICKAT STICKMAN PRO 4.15 - journey kit for history series (first piece: the river crossing).

sets
  river     a wide river seen from the side: a bank on the left, a bank on the right, palms and reeds, hills far away.
            options: "x0" / "x1" (where the water starts / ends, default 600 / 1320), "time": day | dusk | dawn | night
            people standing on a bank stand on it by themselves (floor 780); a swimmer is put in the water by himself.

actor pose
  "swim"    front crawl in the water: head and shoulders above the surface, arms come over and dig in, splashes and rings.
            move him with "walk": [700, 1250] (he faces the way he swims); swimming back = "walk": [1000, 700].
            the water in front hides the body (a little see-through, so you sense the legs kicking).

All of it only draws when a story asks for it."""
import math
import random
import skia
from . import sets as _sets_first   # noqa: F401  (load the set library first: scenes_modern imports it)
from .kit import fp, ink, shape, rect, circ, oval, line, lerp, K, W, H, LW, rgb
from .scenes_modern import _info

SURF = 800.0          # the water surface (design units)
BANK = 780.0          # the top of both banks: people stand here
WATER = dict(day='#3C7FA6', dawn='#4E6E96', dusk='#4A5E86', night='#1C2C5C')
SOIL = dict(day='#B8966A', dawn='#9A7E6A', dusk='#8A6A5A', night='#4A4052')


def _banks(o):
    return float(o.get('x0', 600)), float(o.get('x1', 1320))


def _bank_path(x0, x1, left=True):
    p = skia.Path()
    if left:
        p.moveTo(-900, BANK); p.lineTo(x0 - 80, BANK); p.cubicTo(x0 - 30, BANK + 6, x0 + 20, BANK + 40, x0 + 40, 860); p.lineTo(x0 + 70, H + 600); p.lineTo(-900, H + 600)
    else:
        p.moveTo(W + 900, BANK); p.lineTo(x1 + 80, BANK); p.cubicTo(x1 + 30, BANK + 6, x1 - 20, BANK + 40, x1 - 40, 860); p.lineTo(x1 - 70, H + 600); p.lineTo(W + 900, H + 600)
    p.close(); return p


def _water_path(x0, x1, top=SURF):
    """The water from the surface down; under the surface it spreads over the banks (they go on under the water)."""
    p = skia.Path(); p.moveTo(x0 - 52, top); p.lineTo(x1 + 52, top); p.lineTo(x1 + 160, H + 600); p.lineTo(x0 - 160, H + 600); p.close(); return p


def _reeds(c, x, y, n, seed, col='#5E8A3E'):
    r = random.Random(seed)
    for i in range(n):
        xx = x + r.uniform(-60, 60); h = r.uniform(70, 150); lean = r.uniform(-18, 18)
        line(c, xx, y, xx + lean, y - h, LW * .45, col)
        if r.random() < .4: oval(c, xx + lean - 6, y - h - 26, xx + lean + 6, y - h + 6, '#7A5A34', LW * .3)


def set_river(c, o):
    from .sets import sky
    from .scenery import palm
    time = o.get('time', 'day'); x0, x1 = _banks(o); wcol = o.get('water', WATER.get(time, WATER['day'])); soil = SOIL.get(time, SOIL['day'])
    sky(c, time, 700)
    far = {'day': ('#A8B89A', '#8EA684'), 'dawn': ('#9A92A0', '#7E7A90'), 'dusk': ('#8A7488', '#6E5E7A'), 'night': ('#2A3058', '#232848')}[time]
    hp = skia.Path(); hp.moveTo(-900, 700)
    for i in range(16): hp.lineTo(-900 + i * 260, 640 - 50 * math.sin(i * 1.3) - 20 * math.cos(i * 2.1))
    hp.lineTo(W + 900, 700); hp.lineTo(W + 900, 820); hp.lineTo(-900, 820); hp.close(); c.drawPath(hp, fp(far[0]))
    hp2 = skia.Path(); hp2.moveTo(-900, 730)
    for i in range(20): hp2.lineTo(-900 + i * 200, 700 - 22 * math.sin(i * 1.9))
    hp2.lineTo(W + 900, 730); hp2.lineTo(W + 900, 820); hp2.lineTo(-900, 820); hp2.close(); c.drawPath(hp2, fp(far[1]))
    for i, x in enumerate((180, 420, 1500, 1760, 2100, -160)):   # far palms, small, flat
        c.save(); c.translate(x, 730); c.scale(.32, .32); palm(c, 0, 0, 1.0, 30 + 10 * (i % 2), col=far[1], lw=LW * 1.2); c.restore()
    for left in (True, False):
        bp = _bank_path(x0, x1, left); shape(c, bp, soil, LW)
        c.save(); c.clipPath(bp)
        for i in range(10): yy = BANK + 40 + i * 30; c.drawLine(-900, yy, W + 900, yy + 6, ink(3, '#000000', 22))
        c.restore()
    c.drawPath(_water_path(x0, x1, SURF - 4), fp(wcol, 228))                                  # the water, over the banks' feet (the front layer repeats it over swimmers)
    line(c, x0 - 52, SURF - 4, x1 + 52, SURF - 4, LW * .6, (255, 255, 255), 90)
    for i in range(18): yy = SURF + 30 + i * 16; xx = lerp(x0 - 100, x1 + 20, (i * .37) % 1.0); line(c, xx, yy, xx + 60 + i * 2, yy, 3, (255, 255, 255), 60)
    gcol = '#6E9A46' if time != 'night' else '#2E4A3A'
    for x in list(range(-860, int(x0 - 80), 70)) + list(range(int(x1 + 90), W + 900, 70)): line(c, x, BANK, x + 8, BANK - 18, LW * .4, gcol)
    _reeds(c, x0 - 40, SURF + 6, 7, 3, gcol); _reeds(c, x1 + 40, SURF + 6, 7, 5, gcol)
    palm(c, x0 - 330, BANK + 4, 1.05, 50, col='#3E9A56' if time != 'night' else '#22483A'); palm(c, x1 + 300, BANK + 4, 1.1, -40, col='#3E9A56' if time != 'night' else '#22483A')
    lights = [('pool', 960, 300, 900, .5)] if time == 'night' else []
    info = _info(time, lights, floor=BANK, spots=[(x0 - 250, BANK), (960, SURF), (x1 + 250, BANK)], day='#F4EEE4')
    info.update(surface=SURF, banks=(x0, x1), water=wcol)
    return info


JOURNEY_SETS = dict(river=set_river)
JOURNEY_FLOORS = dict(river=BANK)
JOURNEY_TIME = dict(river='day')


# ------------------------------------------------------------------ in the shot
def swim_y(s):
    """Feet y for a swimmer of scale s: the surface cuts him just under the shoulders."""
    return SURF + 300 * s


def water_of(shot):
    o = shot.spec; t = o.get('time') or getattr(shot, 'time', None) or 'day'
    return o.get('water') or WATER.get(t, WATER['day'])


def draw_post(shot, c, t):
    """The water in front of swimmers (it hides the body), with rings round each swimmer."""
    if shot.spec.get('set') != 'river': return
    from .work import norm
    x0, x1 = _banks(shot.spec); wc = rgb(water_of(shot)) if isinstance(water_of(shot), str) else water_of(shot)
    swimmers = [a for a in getattr(shot, 'actors', []) if norm(a.d.get('pose', '')) == 'swim']
    if not swimmers: return
    wp = _water_path(x0, x1, SURF); c.save(); c.clipPath(wp)
    pt = skia.Paint(AntiAlias=True); pt.setShader(skia.GradientShader.MakeLinear([skia.Point(0, SURF), skia.Point(0, SURF + 140)], [skia.Color(*wc, 232), skia.Color(*wc, 250)]))
    c.drawPath(wp, pt)
    for i in range(14): yy = SURF + 24 + i * 18; xx = lerp(x0 + 60, x1 - 120, (i * .41 + t * .03) % 1.0); line(c, xx, yy, xx + 70, yy, 3, (255, 255, 255), 70)
    c.restore()
    for a in swimmers:
        x = a.pos_at(t) if hasattr(a, 'pos_at') else a.x; s = a.s
        for k in range(3):
            u = ((t * .9 + k / 3.0 + a.ph) % 1.0); rx = (90 + 160 * u) * s; ry = rx * .16
            c.drawOval(skia.Rect(x - rx, SURF - ry + 2, x + rx, SURF + ry + 2), ink(3.2, (255, 255, 255), int(150 * (1 - u))))
        line(c, x - 120 * s, SURF + 2, x + 120 * s, SURF + 2, LW * .5, (255, 255, 255), 150)


def _register():
    from . import sets as _S, scenes_modern as _SM
    _S.SETS.update(JOURNEY_SETS); _SM.FLOORS.update(JOURNEY_FLOORS); _SM.DEFAULT_TIME.update(JOURNEY_TIME)


_register()
