"""TRICKAT STICKMAN PRO 4.15 - journey kit for history series (the river crossing, Andalusia and the Maghreb).

sets
  river     a wide river seen from the side: a bank on the left, a bank on the right, palms and reeds, hills far away.
            options: "x0" / "x1" (where the water starts / ends, default 600 / 1320), "time": day | dusk | dawn | night
            people standing on a bank stand on it by themselves (floor 780); a swimmer is put in the water by himself.

  landing      the beach where he steps ashore (sea, rocky headland, sand); "boat": true = a beached boat. default time dawn
  walled_city  an Andalusian city from outside its walls: towers, crenels, a horseshoe-arch gate, white houses, a minaret;
               "gate": "open" | "closed", "banner": "#FFFFFF" (flags on the towers)
  mosque       inside the great mosque: rows of red-and-white horseshoe arches, a golden mihrab, carpets, lamps ("mihrab": false)
  berber_camp  dark striped tents in the Maghreb, the Atlas far off, a fire pit, a palm

shot keys
  "sail": {"from": 2300, "to": 1300, "y": 760, "s": .8}   a boat with a lateen sail comes in over the sea (9:16 default 1700 -> 1080)
  "fire": {"x": 760, "y": 990}                              a camp fire burns (berber_camp has the pit at x 760)

actor pose
  "swim"    front crawl in the water: head and shoulders above the surface, arms come over and dig in, splashes and rings.
            move him with "walk": [700, 1250] (he faces the way he swims); swimming back = "walk": [1000, 700].
            the water in front hides the body (a little see-through, so you sense the legs kicking).

All of it only draws when a story asks for it."""
import math
import random
import skia
from . import sets as _sets_first   # noqa: F401  (load the set library first: scenes_modern imports it)
from .kit import fp, sp, linear, ink, shape, rect, circ, oval, line, lerp, K, W, H, LW, rgb, NARROW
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


# ------------------------------------------------------------------ 4.15b: Andalusia and the Maghreb
def _hills(c, y, cols, seed=1, amp=60, step=240):
    r = random.Random(seed)
    for k, col in enumerate(cols):
        p = skia.Path(); base = y + k * 40; p.moveTo(-900, base + 200)
        for i in range(int((W + 1800) / step) + 2): p.lineTo(-900 + i * step, base - amp * (1 - k * .3) * r.uniform(.3, 1.0))
        p.lineTo(W + 900, base + 200); p.lineTo(W + 900, H + 600); p.lineTo(-900, H + 600); p.close(); c.drawPath(p, fp(col))


def _sky(c, time, h):
    from .sets import sky, stars, moon, sun
    sky(c, time, h)
    if time == 'night': stars(c); moon(c, 1500, 150, 44)
    elif time == 'day': sun(c, 1560, 170, 56)


def set_landing(c, o):
    """The beach at al-Munakkab (Almunecar): the sea, a rocky headland, the sand where he steps ashore.
    "boat": true puts a beached boat on the sand (use the shot key "sail" for a boat that comes in)."""
    time = o.get('time', 'dawn'); _sky(c, time, 600)
    sea = {'day': ('#4A9AD0', '#2E6E9E'), 'dawn': ('#6A7EA8', '#3E5A86'), 'dusk': ('#6A5E8A', '#3E3E6A'), 'night': ('#1C2C5C', '#101A3E')}[time]
    _hills(c, 520, [{'day': '#9AA8B8', 'dawn': '#8A8AA6', 'dusk': '#6E5E7E', 'night': '#24284A'}[time]], seed=4, amp=80)
    c.drawRect(skia.Rect(-900, 600, W + 900, 880), sp(linear(0, 600, 0, 880, [skia.Color(*rgb(sea[0])), skia.Color(*rgb(sea[1]))])))
    line(c, -900, 600, W + 900, 600, LW * .6)
    hd = skia.Path(); hd.moveTo(-900, 880); hd.lineTo(-900, 380); hd.cubicTo(-300, 360, 300, 420, 560, 520); hd.cubicTo(660, 600, 700, 700, 740, 880); hd.close()   # the headland
    rk = {'day': '#8A7A6A', 'dawn': '#7A6A66', 'dusk': '#5E4E5A', 'night': '#2E2A3A'}[time]; shape(c, hd, rk, LW)
    for (x, y, r_) in ((200, 520, 60), (460, 600, 46), (620, 760, 54), (-120, 640, 70)): circ(c, x, y, r_, shade_(rk, 1.12), LW * .6)
    for i in range(14): yy = 620 + i * 18; xx = (i * 233) % (W + 600) - 100; line(c, xx, yy, xx + 70, yy, 3, (255, 255, 255), 90)
    sand = {'day': '#E6CF9A', 'dawn': '#D6BC96', 'dusk': '#B89A84', 'night': '#5A5266'}[time]
    bp = skia.Path(); bp.moveTo(-900, 900); bp.cubicTo(300, 860, 1200, 900, W + 900, 870); bp.lineTo(W + 900, H + 600); bp.lineTo(-900, H + 600); bp.close(); shape(c, bp, sand, LW)
    fm = skia.Path(); fm.moveTo(-900, 898); fm.cubicTo(300, 858, 1200, 898, W + 900, 868); c.drawPath(fm, ink(LW * 1.4, (255, 255, 255), 200))
    for i in range(16): x = (i * 157) % (W + 200) - 100; y = 960 + (i * 37) % 90; c.drawCircle(x, y, 4, fp(shade_(sand, .85)))
    if o.get('boat'):
        c.save(); c.translate(o.get('boat_x', 1180), 930); c.rotate(-6); _boat(c, .9, sail=False); c.restore()
    lights = [('pool', 960, 500, 900, .6)] if time == 'night' else []
    return _info(time, lights, floor=1010, spots=[(520, 1010), (960, 1010), (1400, 1010)], day='#F6EEE2')


def _boat(c, s, sail=True, col='#7A5432', flip=1):
    c.save(); c.scale(s * flip, s)
    hull = skia.Path(); hull.moveTo(-170, -40); hull.lineTo(180, -40); hull.cubicTo(150, 10, 100, 30, 60, 34); hull.lineTo(-110, 34); hull.cubicTo(-150, 20, -165, -10, -170, -40); hull.close()
    shape(c, hull, col, LW); line(c, -160, -26, 170, -26, LW * .5, '#4A3220')
    if sail:
        line(c, 0, -40, 0, -330, LW * .8, '#5A3A22')
        sl = skia.Path(); sl.moveTo(-30, -330); sl.lineTo(150, -120); sl.lineTo(-120, -70); sl.close(); shape(c, sl, '#F0E6CC', LW * .8)   # lateen sail
    c.restore()


def shade_(col, k):
    r_, g_, b_ = rgb(col); return '#%02X%02X%02X' % tuple(int(max(0, min(255, v * k))) for v in (r_, g_, b_))


def _crenels(c, x0, x1, y, col, w=36, h=30):
    x = x0
    while x + w <= x1: rect(c, x, y - h, x + w, y + 2, col, LW * .6); x += w * 1.8


def _horseshoe(c, x, y_top, w, h, fill, lw=LW, voussoirs=None):
    """A horseshoe arch opening (Andalusian): the round top is a bit more than a half circle."""
    r_ = w / 2 * 1.08; p = skia.Path(); p.moveTo(x - w / 2, y_top + h); p.lineTo(x - w / 2, y_top + r_)
    p.arcTo(skia.Rect(x - r_, y_top, x + r_, y_top + 2 * r_), 160, 220, False); p.lineTo(x + w / 2, y_top + h); p.close()
    if voussoirs:   # red / white stones round the arch
        for i in range(11):
            a0 = math.radians(160 + i * 20); a1 = math.radians(160 + (i + 1) * 20); R0, R1 = r_ + 4, r_ + 34
            q = skia.Path(); cx, cy = x, y_top + r_
            q.moveTo(cx + math.cos(a0) * R0, cy + math.sin(a0) * R0); q.lineTo(cx + math.cos(a0) * R1, cy + math.sin(a0) * R1)
            q.lineTo(cx + math.cos(a1) * R1, cy + math.sin(a1) * R1); q.lineTo(cx + math.cos(a1) * R0, cy + math.sin(a1) * R0); q.close()
            shape(c, q, voussoirs[i % 2], lw * .4)
    shape(c, p, fill, lw); return p


def set_walled_city(c, o):
    """An Andalusian city seen from outside its walls (Malaga, Seville, Cordoba): walls with crenels, towers, a gate with a
    horseshoe arch, white houses, a minaret and cypresses behind. "gate": "open" | "closed"; "banner": a colour for flags on the towers."""
    time = o.get('time', 'day'); _sky(c, time, 640)
    _hills(c, 520, [{'day': '#A8B894', 'dawn': '#9A92A0', 'dusk': '#7E6A82', 'night': '#262A4E'}[time]], seed=9, amp=50)
    wall = {'day': '#D8B888', 'dawn': '#C8A88A', 'dusk': '#A8887E', 'night': '#4A4258'}[time]; house = {'day': '#F4EEE2', 'dawn': '#E4D8D4', 'dusk': '#C8B4B4', 'night': '#5A5470'}[time]
    r = random.Random(12)
    for i in range(18):   # houses and roofs behind the wall
        x = 80 + i * 105 + r.uniform(-20, 20); h = r.uniform(80, 170); rect(c, x, 640 - h, x + 96, 660, house, LW * .5)
        if r.random() < .5: rect(c, x - 4, 640 - h - 14, x + 100, 640 - h, '#B85A3A' if time != 'night' else '#4A3040', LW * .4)
        for k in range(int(h / 60)): rect(c, x + 30, 640 - h + 20 + k * 50, x + 50, 640 - h + 46 + k * 50, '#3A3A48' if time != 'night' or r.random() < .6 else '#FFD98A', LW * .25)
    rect(c, 1210, 300, 1290, 660, house, LW * .7); rect(c, 1196, 280, 1304, 310, wall, LW * .6); rect(c, 1226, 220, 1274, 282, house, LW * .6); circ(c, 1250, 210, 14, '#C8A040', LW * .4)   # minaret
    for x in (420, 470, 1500, 1560): p = skia.Path(); p.moveTo(x, 660); p.quadTo(x - 26, 560, x, 470); p.quadTo(x + 26, 560, x, 660); p.close(); shape(c, p, '#2E5A3A' if time != 'night' else '#1A2A2A', LW * .5)
    rect(c, -900, 640, W + 900, 900, wall, LW)                                                                       # the wall
    for j in range(5):
        for i in range(-8, 30): x = i * 120 + (60 if j % 2 else 0); c.drawRect(skia.Rect(x, 650 + j * 50, x + 116, 696 + j * 50), fp((0, 0, 0), 16))
    _crenels(c, -900, W + 900, 640, wall)
    ban = o.get('banner')
    if ban: from .epic import banner_color; ban = banner_color(ban)   # 4.17: a faction name (umayyad = white, abbasid = black) or a colour
    for tx in (700, 1220, 120, 1800):                                                                               # towers
        rect(c, tx - 90, 520, tx + 90, 900, shade_(wall, .94), LW); _crenels(c, tx - 90, tx + 90, 520, shade_(wall, .94), w=30, h=26)
        rect(c, tx - 12, 600, tx + 12, 650, '#2A2A34', LW * .4)
        if ban: line(c, tx, 494, tx, 380, LW * .6, '#4A3A2A'); fl = skia.Path(); fl.moveTo(tx, 384); fl.cubicTo(tx + 50, 370, tx + 90, 410, tx + 130, 396); fl.lineTo(tx + 120, 446); fl.cubicTo(tx + 80, 456, tx + 40, 424, tx, 440); fl.close(); shape(c, fl, ban, LW * .6)
    gate = o.get('gate', 'open')
    _horseshoe(c, 960, 640, 200, 260, '#2A2430' if gate == 'open' else '#6A4A2A', voussoirs=(wall, '#B8503A'))
    if gate != 'open':
        for x in range(880, 1050, 30): line(c, x, 700, x, 900, LW * .4, '#3A2A1A')
    ground = {'day': '#C8A878', 'dawn': '#AA9282', 'dusk': '#8A7068', 'night': '#3A3446'}[time]
    rect(c, -900, 900, W + 900, H + 600, ground, LW); 
    for i in range(12): x = (i * 211) % (W + 400) - 200; line(c, x, 940 + (i % 4) * 30, x + 60, 940 + (i % 4) * 30, 3, '#000000', 30)
    lights = [('pool', 960, 760, 300, .7)] if time == 'night' else []
    return _info(time, lights, floor=1010, day='#F6EEE2')


def set_mosque(c, o):
    """The great mosque inside (the oath of allegiance, the bay'a): rows of columns with red-and-white horseshoe arches,
    a golden mihrab in the middle, carpets, hanging lamps. "mihrab": false to leave it out."""
    time = o.get('time', 'day')
    c.drawRect(skia.Rect(-900, -600, W + 900, 1010), fp('#E8DCC4'))
    for row, (k, y0) in enumerate(((.62, 300), (.8, 200), (1.0, 60))):   # three rows of arches, far to near
        sp_ = 300 * k; n = int((W + 1800) / sp_) + 2; col = shade_('#D8C8A8', .86 + row * .07)
        for i in range(n):
            x = -900 + i * sp_ + (sp_ / 2 if row % 2 else 0)
            rect(c, x - 14 * k, y0 + 200 * k, x + 14 * k, 1010, col, LW * .4 * k)
            _horseshoe(c, x + sp_ / 2, y0 + 80 * k, sp_ - 40 * k, 220 * k, shade_('#F2E8D4', .96 + row * .02), lw=LW * .5 * k, voussoirs=('#B8503A', '#F4EEDC'))
    if o.get('mihrab', True):
        rect(c, 860, 480, 1060, 1010, '#C8A84A', LW); _horseshoe(c, 960, 560, 130, 450, '#3A5A6A', voussoirs=('#E0C060', '#2E6A5A'))
        for i in range(6): line(c, 880, 520 + i * 70, 1040, 520 + i * 70, LW * .3, '#8A6A2A')
    for x in (520, 1400):
        line(c, x, -300, x, 220, LW * .4); circ(c, x, 240, 22, '#FFE6A0', LW * .5)
    c.drawRect(skia.Rect(-900, 1010, W + 900, H + 600), fp('#B8442E')); line(c, -900, 1010, W + 900, 1010, LW)
    for i in range(-8, 30): line(c, i * 140, 1010, i * 140 - 60, H + 400, 3, '#8A2E22', 180)
    for i in range(6): line(c, -900, 1030 + i * i * 6, W + 900, 1030 + i * i * 6, 3, '#E0B060', 120)
    return _info(time, [('pool', 520, 300, 520, .8), ('pool', 1400, 300, 520, .8), ('pool', 960, 700, 400, .6)], bulbs=[(520, 240, 100, '#FFE6A0', 120), (1400, 240, 100, '#FFE6A0', 120)], floor=1010, day='#F6EEE4')


def set_berber_camp(c, o):
    """A Berber camp in the Maghreb: dark striped tents, the Atlas mountains far off, a fire, a palm."""
    from .scenery import palm
    time = o.get('time', 'day'); _sky(c, time, 640)
    _hills(c, 470, [{'day': '#B8A890', 'dawn': '#9A8A9A', 'dusk': '#7A6278', 'night': '#262848'}[time], {'day': '#C89E70', 'dawn': '#AA8A80', 'dusk': '#8A6A68', 'night': '#2E2C44'}[time]], seed=21, amp=120, step=300)
    ground = {'day': '#D8B47E', 'dawn': '#B89A86', 'dusk': '#987A6E', 'night': '#3E3648'}[time]
    rect(c, -900, 760, W + 900, H + 600, ground, LW)
    for i in range(20): x = (i * 173) % (W + 600) - 300; y = 800 + (i * 53) % 200; line(c, x, y, x + 50, y, 3, '#000000', 30)
    for (x, w, h, col) in ((560, 380, 200, '#3A2A24'), (1380, 420, 220, '#4A3428'), (980, 300, 150, '#5A3E2E')):   # tents
        y = 760 if x == 980 else 900; p = skia.Path(); p.moveTo(x - w / 2, y); p.lineTo(x - w / 2 + 30, y - h * .7); p.quadTo(x, y - h - 20, x + w / 2 - 30, y - h * .7); p.lineTo(x + w / 2, y); p.close()
        shape(c, p, col, LW); c.save(); c.clipPath(p)
        for k in range(6): c.drawRect(skia.Rect(x - w / 2, y - h + k * 44, x + w / 2, y - h + k * 44 + 14), fp('#C8A060', 90))
        c.restore(); rect(c, x - 40, y - h * .5, x + 40, y, '#1A120E', LW * .5)
        line(c, x - w / 2, y, x - w / 2 - 50, y + 10, LW * .4); line(c, x + w / 2, y, x + w / 2 + 50, y + 10, LW * .4)
    palm(c, 1200, 780, .9, 40, col='#3E8A4E' if time != 'night' else '#22483A')
    for k in range(5): a = k * 1.25; line(c, 760 + math.cos(a) * 30, 1000 + math.sin(a) * 6, 760 - math.cos(a) * 30, 984, LW * .6, '#5A3A22')   # the fire pit
    lights = [('pool', 760, 960, 380, .9)] if time in ('night', 'dusk') else []
    bulbs = [(760, 960, 120, '#FFB060', 140)] if time in ('night', 'dusk') else []
    return _info(time, lights, bulbs=bulbs, floor=1010, day='#F8EEDC')


JOURNEY_SETS = dict(river=set_river, landing=set_landing, walled_city=set_walled_city, mosque=set_mosque, berber_camp=set_berber_camp)
JOURNEY_FLOORS = dict(river=BANK, landing=1010, walled_city=1010, mosque=1010, berber_camp=1010)
JOURNEY_TIME = dict(river='day', landing='dawn', walled_city='day', mosque='day', berber_camp='day')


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


def draw_pre(shot, c, t):
    """Shot keys of the journey kit drawn behind the actors: "sail" (a boat comes in over the sea), "fire" (the camp fire burns)."""
    sl = shot.spec.get("sail")
    if sl:
        k = sl if isinstance(sl, dict) else {}; u = K(t, shot.t0, max(1.0, (shot.t1 - shot.t0) * k.get("dur", .9)))
        f0, f1 = k.get("from", 1700 if NARROW else 2300), k.get("to", 1080 if NARROW else 1300); x = lerp(f0, f1, 1 - (1 - u) ** 2); y = k.get("y", 760) + 6 * math.sin(t * 1.8); s = k.get("s", .8)
        c.save(); c.translate(x, y); c.rotate(2 * math.sin(t * 1.3)); _boat(c, s, flip=-1 if f0 > f1 else 1); c.restore()
        for i in range(3): line(c, x + (180 + i * 50) * s, y + 30 * s + i * 6, x + (240 + i * 50) * s, y + 30 * s + i * 6, 3, (255, 255, 255), 140 - i * 40)
    fi = shot.spec.get("fire")
    if fi:
        k = fi if isinstance(fi, dict) else {}; x, y, s = k.get("x", 760), k.get("y", 990), k.get("s", 1.2)
        for i in range(5):
            ph = (t * 2.2 + i * .37) % 1.0; h = (70 + 30 * math.sin(t * 7 + i)) * s * (1 - ph * .3)
            p = skia.Path(); xx = x + (i - 2) * 14 * s; p.moveTo(xx - 18 * s, y); p.quadTo(xx - 10 * s, y - h * .6, xx + 4 * s * math.sin(t * 9 + i), y - h); p.quadTo(xx + 12 * s, y - h * .5, xx + 18 * s, y); p.close()
            c.drawPath(p, fp(('#FFB040', '#FF7A2A', '#FFD060')[i % 3], 220))
        c.drawCircle(x, y - 30 * s, 140 * s, fp((255, 170, 80), 60, blur=30, blend=skia.BlendMode.kScreen))


def _register():
    from . import sets as _S, scenes_modern as _SM
    _S.SETS.update(JOURNEY_SETS); _SM.FLOORS.update(JOURNEY_FLOORS); _SM.DEFAULT_TIME.update(JOURNEY_TIME)


_register()
