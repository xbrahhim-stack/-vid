"""TRICKAT STICKMAN PRO 4.13 - the prison-break kit: places and shot overlays for an escape story.

sets
  cell       inside one cell: cot, sink, toilet, shelf, the air vent low in the back wall
             options: "vent": "grille" (default) | "hole" | "cardboard" | "none" (when a "dig" pose draws its own vent)
  catwalk    the dark service corridor behind the cells: pipes, the backs of the cells, a ladder up to the roof
  alcatraz   the island at night across the bay: rocks, the cell house, the water tower, the lighthouse, the city lights far away
             options: "view": "island" (default, from the water) | "shore" (on the rocks at the water's edge)

shot keys (any shot)
  "searchlight": true            the lighthouse / tower beam sweeps the scene (alcatraz sets know where it is; else {"x", "y"})
  "bars": true | {"x0": .., "gap": ..}   cell bars in front of everything (seen from the corridor, through the bars)
  "dummy": [{"x", "y", "s", "who": cast id, "fall_at": word}]   the fake sleeper in the bed: a blanket hump and a plaster head on
                                 the pillow (it copies "who"'s skin and hair); with "fall_at" the head rolls off onto the floor
actor keys
  "beam": true | {"aim": 12}      a guard's flashlight beam (the arm points it; the hand holds the torch)
All of it only draws when a story asks for it."""
import math
import random
import skia
from . import sets as _sets_first   # noqa: F401  (load the set library before scenes_modern: it imports sets)
from .kit import fp, ink, shape, rect, circ, oval, poly, line, lerp, ease, ease_out, K, rgb, INK, LW, W, H, shade, ARM, make_look
from .scenes_modern import _info, room


# ------------------------------------------------------------------ cell
def set_cell(c, o):
    time = o.get('time', 'night'); fy = 860
    room(c, '#8E9198', '#5C6068', fy, plank=False, base='#70747C')
    r = random.Random(7)
    for j in range(13):   # concrete blocks
        for i in range(30):
            x = -300 + i * 120 - (60 if j % 2 else 0); y = -80 + j * 72
            c.drawRect(skia.Rect(x + 3, y + 3, x + 117, y + 69), fp(shade('#8E9198', r.uniform(.92, 1.06))))
    c.drawRect(skia.Rect(-900, fy - 26, W + 900, fy), fp('#70747C')); line(c, -900, fy - 26, W + 900, fy - 26, LW * .6); line(c, -900, fy, W + 900, fy, LW)
    for k in range(5): c.drawLine(-900, fy + 30 + k * k * 9, W + 900, fy + 30 + k * k * 9, ink(3, '#4E525A'))
    # the cot
    rect(c, 170, 690, 820, 720, '#E8E4D6', LW * .8, r=10); rect(c, 160, 720, 830, 748, '#6A6E7A', LW)
    for x in (180, 800): rect(c, x, 748, x + 16, 900, '#5A5E6A', LW * .7)
    rect(c, 182, 660, 330, 702, '#F4F2EA', LW * .8, r=16)                                    # pillow
    if not o.get('dummy_bed'): rect(c, 340, 680, 812, 724, '#6E7A66', LW * .8, r=10)           # folded blanket
    # shelf with a cup and books
    rect(c, 980, 420, 1260, 436, '#7A5A3A', LW * .8)
    for i, (col, h) in enumerate((('#8A3A32', 70), ('#2F4A6A', 60), ('#6A7A3A', 66))): rect(c, 1000 + i * 30, 420 - h, 1026 + i * 30, 420, col, LW * .6)
    rect(c, 1160, 380, 1206, 420, '#E8E4D6', LW * .6, r=6)
    # sink, its pipe, and the vent under it
    rect(c, 1340, 560, 1500, 616, '#E8E8E2', LW, r=18); rect(c, 1410, 616, 1430, 700, '#8A8E9A', LW * .6); rect(c, 1404, 528, 1416, 562, '#A0A4B0', LW * .5)
    v = o.get('vent', 'grille')
    if v != 'none':
        rect(c, 1358, 743, 1482, 847, '#60646E', LW * .8, r=4)
        if v in ('hole', 'open'):
            p = skia.Path(); p.addOval(skia.Rect(1372, 756, 1468, 836)); c.drawPath(p, fp((14, 14, 20)))
            c.save(); c.translate(1520, 880); c.rotate(14); rect(c, -50, -40, 50, 40, '#787E8A', LW * .8, r=4); c.restore()
        else:
            col = '#82807A' if v == 'cardboard' else '#787E8A'; rect(c, 1370, 755, 1470, 835, col, LW * .8, r=4)
            for i in range(6): line(c, 1380, 765 + i * 12 + (2 if v == 'cardboard' and i % 2 else 0), 1460, 765 + i * 12, LW * .45, '#32343C')
    # toilet
    rect(c, 1600, 700, 1700, 760, '#E8E8E2', LW, r=12); oval(c, 1580, 690, 1720, 720, '#F4F4EE', LW); rect(c, 1620, 760, 1680, 870, '#E8E8E2', LW)
    # the ceiling bulb
    line(c, 760, -200, 760, 70, LW * .6); circ(c, 760, 84, 18, '#FFF0B4', LW * .6)
    return _info(time, [('pool', 760, 400, 640, .7), ('oval', 960, 1010, 900, 110, .5)], bulbs=[(760, 84, 110, '#FFE8A8', 90)], floor=1010, day='#D0D2D8')


# ------------------------------------------------------------------ the service corridor behind the cells
def set_catwalk(c, o):
    time = o.get('time', 'night'); fy = 830
    room(c, '#55585F', '#3A3C42', fy, plank=False, base='#4A4C52')
    for i in range(7):   # the backs of the cells, a vent hole in each
        x = -120 + i * 330; rect(c, x, 100, x + 300, fy - 30, '#62656C', LW * .6)
        rect(c, x + 110, 620, x + 190, 690, '#2A2C32', LW * .6, r=4)
        if i % 3 == 1: c.drawCircle(x + 150, 655, 26, fp((255, 214, 140), 90, blur=8))
    for y, w_ in ((170, 30), (240, 22)): rect(c, -900, y - w_ / 2, W + 900, y + w_ / 2, '#7A6A5A', LW * .7)        # pipes
    for x in (280, 940, 1600):
        rect(c, x - 16, -300, x + 16, fy, '#8A7A6A', LW * .7)
        for y in (260, 520): rect(c, x - 22, y, x + 22, y + 16, '#6A5A4A', LW * .5)
    for x in (1380, 1480):   # the ladder up to the roof
        rect(c, x - 9, -400, x + 9, fy + 40, '#9AA0AA', LW * .6)
    for y in range(-380, fy, 70): line(c, 1380, y, 1480, y, LW * .9)
    c.drawRect(skia.Rect(-900, fy, W + 900, fy + 24), fp('#6A6E78')); line(c, -900, fy, W + 900, fy, LW)                  # the grating
    for x in range(-900, W + 900, 26): line(c, x, fy + 30, x + 10, H + 300, 3, '#2A2C32', 160)
    for x in (520, 1180): line(c, x, -300, x, 50, LW * .5); circ(c, x, 64, 14, '#FFE8A8', LW * .5)
    return _info(time, [('pool', 520, 300, 520, .6), ('pool', 1180, 300, 520, .6)], bulbs=[(520, 64, 90, '#FFE8A8', 80), (1180, 64, 90, '#FFE8A8', 80)], floor=1010, day='#9A9CA6')


# ------------------------------------------------------------------ the island
def _cellhouse(c, x0, x1, top, bot, lit=.25, seed=5):
    r = random.Random(seed); rect(c, x0, top, x1, bot, '#C8C4B8', LW)
    rect(c, x0 - 10, top - 18, x1 + 10, top + 4, '#9A968C', LW * .8)
    cols = int((x1 - x0) / 44)
    for row in range(2):
        for i in range(cols):
            x = x0 + 18 + i * 44; y = top + 26 + row * 46; on = r.random() < lit
            rect(c, x, y, x + 22, y + 30, '#FFE29A' if on else '#3A4058', LW * .4)


def set_alcatraz(c, o):
    from .sets import sky, stars, moon, far_city   # late: sets.py imports this module
    time = o.get('time', 'night'); view = o.get('view', 'island')
    sky(c, time, 640)
    if time == 'night': stars(c); moon(c, 300, 150, 40)
    if view == 'island':
        c.save(); c.translate(0, 470); c.scale(1, .55); far_city(c, 600, time, seed=11); c.restore()                            # the city lights across the bay
        for i in range(60): c.drawCircle(-80 + (i * 37) % 820, 560 + (i * 13) % 50, 3, fp('#FFE29A', 200))
        wa = ('#16286E', '#0A1240') if time == 'night' else ('#58B4E4', '#2A7CB8')
        c.drawRect(skia.Rect(-900, 610, W + 900, H + 600), fp(wa[1])); c.drawRect(skia.Rect(-900, 610, W + 900, 700), fp(wa[0])); line(c, -900, 610, W + 900, 610, LW)
        c.save(); c.translate(1290, 640); c.scale(1.35, 1.35); c.translate(-1290, -640)
        isl = skia.Path(); isl.moveTo(760, 660); isl.cubicTo(820, 560, 900, 480, 1040, 470); isl.lineTo(1560, 460); isl.cubicTo(1660, 470, 1760, 560, 1820, 660); isl.close()
        shape(c, isl, '#4A4440', LW)
        for (x, y, rr) in ((860, 600, 40), (1000, 560, 46), (1700, 600, 38), (1300, 610, 60), (1560, 590, 44)): circ(c, x, y, rr, '#5A524C', LW * .6)
        _cellhouse(c, 1010, 1500, 360, 470)
        rect(c, 880, 330, 940, 470, '#B8B0A0', LW * .8); oval(c, 860, 290, 960, 340, '#C8C0B0', LW * .8)                      # water tower
        rect(c, 1580, 250, 1618, 470, '#E8E4D6', LW * .8); rect(c, 1570, 226, 1628, 252, '#3A3A44', LW * .6); circ(c, 1599, 238, 12, '#FFF0B4', LW * .4)
        c.restore()
        for i in range(28): yy = 640 + i * 14; xx = (i * 211) % (W + 400) - 200; line(c, xx, yy, xx + 40 + i * 2, yy, 3.2, '#F2D88C', 120 - i * 3)
        beacon = (1290 + (1599 - 1290) * 1.35, 640 + (238 - 640) * 1.35); floor = 1010
    else:   # on the rocks at the water's edge, the cell house wall high above
        c.drawRect(skia.Rect(-900, 640, W + 900, H + 600), fp('#0E1A50')); line(c, -900, 640, W + 900, 640, LW)
        for i in range(26): yy = 660 + i * 12; xx = (i * 173) % (W + 400) - 200; line(c, xx, yy, xx + 50, yy, 3, '#F2D88C', 110 - i * 3)
        rect(c, 1240, -400, 2400, 520, '#B8B4A8', LW)
        for row in range(4):
            for i in range(6): x = 1300 + i * 110; y = -260 + row * 160; rect(c, x, y, x + 46, y + 70, '#3A4058' if (i + row) % 4 else '#FFE29A', LW * .5)
        rk = skia.Path(); rk.moveTo(-900, 1100); rk.lineTo(-900, 880); rk.cubicTo(-200, 820, 400, 900, 820, 930); rk.cubicTo(1100, 860, 1300, 600, 2400, 560); rk.lineTo(2400, 1100); rk.close()
        shape(c, rk, '#4A4440', LW)
        for (x, y, rr) in ((200, 900, 50), (620, 940, 40), (1120, 820, 60), (1560, 640, 70), (1820, 600, 50)): circ(c, x, y, rr, '#5A524C', LW * .6)
        beacon = (1650, 120); floor = 1010
    info = dict(floor=floor, ambient='#5A69B6' if time == 'night' else '#FFFFFF', lights=[('pool', beacon[0], beacon[1], 300, .8)] if time == 'night' else [],
                bulbs=[(beacon[0], beacon[1], 140, '#FFF0B4', 160)] if time == 'night' else [], spots=[(520, floor), (960, floor), (1400, floor)])
    info['beacon'] = beacon
    return info


PRISON_SETS = dict(cell=set_cell, catwalk=set_catwalk, alcatraz=set_alcatraz)
PRISON_FLOORS = dict(cell=1010, catwalk=1010, alcatraz=1010)
PRISON_TIME = dict(cell='night', catwalk='night', alcatraz='night')


# ------------------------------------------------------------------ shot overlays
def setup(shot):
    """Sounds for the things that happen on their own (a dummy head falling)."""
    for d in shot.spec.get("dummy", []) or []:
        if d.get("fall_at") is not None:
            tf = shot.cue(d["fall_at"]); shot.events += [("boing", tf), ("fall_thud", tf + .55)]


def _beacon(shot):
    sl = shot.spec.get("searchlight")
    if isinstance(sl, dict) and "x" in sl: return sl["x"], sl.get("y", 200)
    return (shot.info or {}).get("beacon", (1600, 200))


def draw_pre(shot, c, t):
    sl = shot.spec.get("searchlight")
    if sl:
        bx, by = _beacon(shot); k = sl if isinstance(sl, dict) else {}
        ang = math.radians(k.get("aim", 165) + k.get("sweep", 28) * math.sin((t - shot.t0) * k.get("speed", .55)))
        L = 3200; sp = math.radians(4.5)
        p = skia.Path(); p.moveTo(bx, by); p.lineTo(bx + math.cos(ang - sp) * L, by + math.sin(ang - sp) * L); p.lineTo(bx + math.cos(ang + sp) * L, by + math.sin(ang + sp) * L); p.close()
        c.drawPath(p, fp((255, 246, 210), 120, blur=10, blend=skia.BlendMode.kScreen))
        q = skia.Path(); q.moveTo(bx, by); q.lineTo(bx + math.cos(ang - sp * .4) * L, by + math.sin(ang - sp * .4) * L); q.lineTo(bx + math.cos(ang + sp * .4) * L, by + math.sin(ang + sp * .4) * L); q.close()
        c.drawPath(q, fp((255, 250, 230), 110, blur=4, blend=skia.BlendMode.kScreen)); c.drawCircle(bx, by, 36, fp((255, 250, 220), 230, blur=14))
    for d in shot.spec.get("dummy", []) or []: _dummy(shot, c, t, d)


def _dummy(shot, c, t, d):
    from .work import fake_head
    x = shot.vmap(d.get("x", 470)) if hasattr(shot, "vmap") else d.get("x", 470); y = d.get("y", 700); s = d.get("s", 1.0)
    who = shot.cast.get(d.get("who")) if d.get("who") else None
    skin = d.get("skin") or (who or {}).get("skin", '#E8C39E'); hair = d.get("hair") or (who or {}).get("hair_col", '#2A1E16')
    c.save(); c.translate(x, y); c.scale(s, s)
    hump = skia.Path(); hump.moveTo(-120, 22); hump.cubicTo(-110, -44, 40, -70, 140, -46); hump.cubicTo(250, -30, 330, -20, 342, 22); hump.close()
    shape(c, hump, d.get("blanket", '#6E7A66'), LW * .8)
    for i in range(3): line(c, -40 + i * 90, -40 + i * 6, -10 + i * 90, 14, LW * .35, '#55604E')
    tf = shot.cue(d["fall_at"]) if d.get("fall_at") is not None else None
    if tf is None or t < tf:
        fake_head(c, -190, 8, 1.15, skin, hair, 1, 1, 1, 1, 1, LW, rot=-78)
    else:   # it pops off the pillow, drops to the floor, bounces and rolls
        u = t - tf; T1 = .55
        fl = d.get("floor", 230)
        if u < T1: v = u / T1; hx, hy = lerp(-190, 60, v), lerp(8, fl, v * v) - 140 * math.sin(math.pi * v); rot = -78 + 300 * v
        else:
            w = u - T1; b = 46 * math.exp(-w * 4) * abs(math.sin(w * 9)) if w < 1.6 else 0.0; e_ = 1 - math.exp(-w * 3.6) if w < 1.6 else 1.0; hx = 60 + 150 * e_; hy = fl - b; rot = 222 + 160 * e_
        fake_head(c, hx, hy, 1.15, skin, hair, 1, 1, 1, 1, 1, LW, rot=rot)
    c.restore()


def draw_post(shot, c, t):
    b = shot.spec.get("bars")
    if b:
        k = b if isinstance(b, dict) else {}; gap = k.get("gap", 170); x0 = k.get("x0", -300); col = k.get("color", '#2A2E3A')
        x = x0
        while x < W + 300:
            c.drawRect(skia.Rect(x - 13, -400, x + 13, H + 400), fp(col)); c.drawRect(skia.Rect(x - 6, -400, x - 1, H + 400), fp('#7A8090', 200)); x += gap
        for y in k.get("rails", (150, 980)): c.drawRect(skia.Rect(-400, y - 16, W + 400, y + 16), fp(col)); line(c, -400, y - 9, W + 400, y - 9, 4, '#7A8090', 200)


def beam_setup(arms, face, look):
    """The guard points the flashlight: left arm when facing left, right arm when facing right."""
    look = dict(look); has = 'flashlight' in (look.get('item'), look.get('item_l'))
    if face < 0: arms = ('point', arms[1]); look['item_l'] = 'flashlight'; look['item'] = look.get('item') if look.get('item') != 'flashlight' else None
    else: arms = (arms[0], 'point'); look['item'] = 'flashlight'; look['item_l'] = look.get('item_l') if look.get('item_l') != 'flashlight' else None
    return arms, look


def draw_beam(c, x, y, s, look, face, t, opt, ph=0.0):
    k = opt if isinstance(opt, dict) else {}
    bw = look.get('bw', 84); bk = 1 + (bw / 84 - 1) * .8; hk = look.get('h', 1.0); hxl, hyl = ARM['point'][1]
    d = -1 if face < 0 else 1; hx = x + d * (-hxl) * bk * s * hk; hy = y + hyl * s * hk
    ang = math.radians(k.get("aim", 12) + 5 * math.sin(t * 1.3 + ph)); L = 1300 * s; sp = math.radians(12)
    def ray(a_): return hx + d * math.cos(a_) * L, hy + math.sin(a_) * L
    p = skia.Path(); p.moveTo(hx + d * 20 * s, hy); p.lineTo(*ray(ang - sp)); p.lineTo(*ray(ang + sp)); p.close()
    c.drawPath(p, fp((255, 240, 190), 70, blur=10))
    q = skia.Path(); q.moveTo(hx + d * 20 * s, hy); q.lineTo(*ray(ang - sp * .45)); q.lineTo(*ray(ang + sp * .45)); q.close()
    c.drawPath(q, fp((255, 248, 220), 60, blur=5)); c.drawCircle(hx + d * 26 * s, hy, 16 * s, fp((255, 250, 220), 220, blur=6))


def _register():
    from . import sets as _S, scenes_modern as _SM
    _S.SETS.update(PRISON_SETS); _SM.FLOORS.update(PRISON_FLOORS); _SM.DEFAULT_TIME.update(PRISON_TIME)


_register()
