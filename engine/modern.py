"""Modern war kit (PRO 4.20): tanks and humvees, a moving column, a statue pulled down, a hideout dug under the ground,
a countdown, night raids with weapon lights, a night-vision grade, and the cast of a modern war story.
Hooked from epic2.setup / draw_pre / draw_post (so every shot kind that runs the epic kit gets it).

Shot keys:
  "convoy":   {"vehicles": ["tank", "humvee", "tank"], "dir": 1, "at": cue, "until": cue, "s": .5, "y": floor, "gap": 90, "dust": true, "color": "#B49A6A"}
              a column drives across the frame under its dust (drawn behind the actors)
  "vehicles": [{"type": "tank"|"humvee"|"recovery", "x": 960, "y": floor, "s": .6, "dir": 1, "move": [x0, x1], "at": cue, "until": cue,
                "fire_at": cue, "color": "#B49A6A", "front": false}]   single vehicles; a tank fires at "fire_at"
  "statue":   {"x": 960, "who": "saddam", "fall_at": cue, "dir": 1, "chain": true, "vehicle": true, "crowd": 8, "s": 1.0}
              a bronze statue on a tall plinth; a chain to an armoured vehicle pulls it down at the cue; the crowd cheers
  "hole":     {"x": 960, "ground": 640, "found_at": cue, "who": "saddam", "depth": "2 م", "vent": true,
               "marks": [{"text": "ولفرين 1", "x": 700, "at": cue, "miss": true}, ...]}
              the ground cut open: a shaft and a small chamber with a man inside, a vent pipe; the lid slides off at the cue.
              actors without their own "y" stand on the ground line
  "insert": {"type": "countdown", "from": 48, "to": 0, "unit": "ساعة", "dur": 4.0, "title": "مهلة"}   a digital clock runs down
  "search": {..., "light": "flashlight", "role": "us_soldier"}   night raid: soldiers with weapon lights, beams cut the dark
Grade "nightvision": green, grainy, dark edges.
Roles: saddam, bush, us_soldier, us_soldier_b, us_officer, iraqi_soldier, uday, qusay, iraqi_man, iraqi_man_b, iraqi_woman, judge_iq."""
import math
from functools import lru_cache
import numpy as np
import skia
from .kit import (fp, sp, ink, shape, rect, circ, oval, poly, line, label, linear, radial, fit_size, shade, lerp, K, ease, ease_out,
                  W, H, LW, INK, GOLD, NARROW, VW, make_look, draw_char, walk_legs)

DESERT = '#B49A6A'


def _vis_half(shot):
    from . import epic as EP; return EP._vis_half(shot)


def _floor(shot): return (getattr(shot, "info", None) or {}).get("floor") or 1010


# ------------------------------------------------------------------ the modern combat helmet (a new hat)
def combat_helmet(c, spec, R, lw, face):
    hc = spec.get('hat_col', DESERT)
    p = skia.Path(); p.moveTo(-R - 10, -18); p.cubicTo(-R - 8, -R - 70, R + 8, -R - 70, R + 10, -18)
    p.quadTo(R + 18, -4, R + 4, -2); p.lineTo(-R - 4, -2); p.quadTo(-R - 18, -4, -R - 10, -18); p.close()
    shape(c, p, hc, lw)
    c.save(); c.clipPath(p, doAntiAlias=True)
    for (bx, by, r_) in ((-50, -R - 10, 34), (30, -R + 4, 28), (70, -R - 40, 22), (-10, -R - 50, 20)):
        c.drawOval(skia.Rect(bx - r_ * 1.4, by - r_, bx + r_ * 1.4, by + r_), fp(shade(hc, .78), 150))
    c.restore(); c.drawPath(p, ink(lw))
    c.drawLine(-R - 4, -24, R + 4, -24, ink(lw * .6, shade(hc, .6)))
    # goggles strapped on the front
    gx = face * 30
    rect(c, gx - 62, -R - 2, gx + 62, -R + 26, '#3A3A3E', lw * .6, r=10)
    for sx in (-1, 1): c.drawOval(skia.Rect(gx + sx * 32 - 24, -R + 1, gx + sx * 32 + 24, -R + 23), fp('#6A8AA0'))
    # chin strap
    for sx in (-1, 1): c.drawLine(sx * (R - 6), -6, sx * (R - 26), 60, ink(lw * .55, '#3A2E22'))


HATS_W = ('combat_helmet',)


def _register_hats():
    from . import kit_extra as KX
    if 'combat_helmet' in KX.HATS: return
    KX.HATS = tuple(KX.HATS) + HATS_W
    _orig = KX.hat

    def hat(c, name, spec, R, lw, face):
        if name == 'combat_helmet': return combat_helmet(c, spec, R, lw, face)
        return _orig(c, name, spec, R, lw, face)
    KX.hat = hat


# ------------------------------------------------------------------ the cast
MODERN_ROLES = dict(
    saddam=dict(outfit="uniform", color="#4E5A3A", hat="beret", hat_col="#1E1E22", moustache=True, hair="short", hair_col="#1A1412", skin="tan", build="heavy"),
    saddam_captured=dict(outfit="robe", color="#5A4A3A", hair="messy", hair_col="#3A3430", beard=True, skin="tan", build="heavy"),
    bush=dict(outfit="suit", color="#22304A", hair="short", hair_col="#A8A8AE", skin="fair", tie="#B0262E"),
    us_soldier=dict(outfit="camo", color="#C2A878", hat="combat_helmet", hat_col=DESERT, skin="fair", item="rifle"),
    us_soldier_b=dict(outfit="camo", color="#C2A878", hat="combat_helmet", hat_col=DESERT, skin="brown", item="rifle"),
    us_officer=dict(outfit="camo", color="#C2A878", hat="cap", hat_col="#A88E5E", skin="fair", item="radio"),
    iraqi_soldier=dict(outfit="uniform", color="#5A6640", hat="beret", hat_col="#3A4A2A", moustache=True, skin="tan", item="rifle"),
    uday=dict(outfit="suit", color="#2A2A30", hair="short", hair_col="#1A1412", moustache=True, beard="stubble", skin="tan"),
    qusay=dict(outfit="suit", color="#3A3A42", hair="short", hair_col="#1A1412", moustache=True, skin="tan"),
    iraqi_man=dict(outfit="thobe", color="#E8E2D4", hat="shemagh", hat_col="#FFFFFF", hat_band="#B0262E", moustache=True, skin="tan"),
    iraqi_man_b=dict(outfit="jacket", color="#6A5A4A", hair="short", hair_col="#1A1412", moustache=True, skin="tan"),
    iraqi_woman=dict(outfit="dress", color="#2A2A30", hat="hood", hat_col="#1E1E22", skin="tan"),
    judge_iq=dict(outfit="judge", color="#1E1E22", hair="short", hair_col="#2A2420", moustache=True, skin="tan"))
MODERN_ROLES_AR = {"صدام": "saddam", "صدام حسين": "saddam", "صدام المعتقل": "saddam_captured", "بوش": "bush", "جندي أمريكي": "us_soldier",
                   "ضابط أمريكي": "us_officer", "جندي عراقي": "iraqi_soldier", "عدي": "uday", "قصي": "qusay", "رجل عراقي": "iraqi_man",
                   "امرأة عراقية": "iraqi_woman", "قاض عراقي": "judge_iq"}


def _register_roles():
    from . import kit_extra as KX
    for k, v in MODERN_ROLES.items(): KX.ROLES.setdefault(k, v)
    for k, v in MODERN_ROLES_AR.items(): KX.ROLE_AR.setdefault(k, v)


# ------------------------------------------------------------------ vehicles (drawn facing +x; d=-1 mirrors). (x, y) = the middle of the tracks on the ground
def _wheels(c, xs, y, r, t, roll, col='#3A3A3E'):
    for wx in xs:
        circ(c, wx, y, r, col, LW * .55); circ(c, wx, y, r * .42, '#6A6A6E', LW * .4)
        a = roll / max(r, 1)
        for k in range(3):
            aa = a + k * 2 * math.pi / 3; c.drawLine(wx, y, wx + math.cos(aa) * r * .8, y + math.sin(aa) * r * .8, ink(LW * .35, '#1E1E22'))


def tank(c, t, col=DESERT, roll=0.0, gun=True, recoil=0.0, kind="tank"):
    """An M1-like main battle tank, 700 long, ~330 tall (turret top), origin at the ground under its middle."""
    dk = shade(col, .72)
    # tracks
    tr = skia.Path(); tr.addRRect(skia.RRect.MakeRectXY(skia.Rect(-330, -118, 330, 0), 56, 56)); shape(c, tr, '#2E2E32', LW * .8)
    c.save(); c.clipPath(tr, doAntiAlias=True)
    off = roll % 34
    for i in range(-12, 13): x0 = i * 34 - off; c.drawLine(x0, -118, x0 + 6, -104, ink(LW * .4, '#56565C')); c.drawLine(x0, -14, x0 + 6, 0, ink(LW * .4, '#56565C'))
    c.restore()
    _wheels(c, [-262, -168, -76, 16, 108, 200], -46, 40, t, roll)
    circ(c, 290, -76, 30, '#3A3A3E', LW * .5); circ(c, -290, -70, 32, '#3A3A3E', LW * .5)
    # hull with side skirts
    hull = skia.Path(); hull.moveTo(-350, -112); hull.lineTo(360, -112); hull.lineTo(400, -170); hull.lineTo(250, -196); hull.lineTo(-330, -196); hull.lineTo(-366, -150); hull.close()
    shape(c, hull, col, LW * .9)
    sk = skia.Path(); sk.moveTo(-340, -112); sk.lineTo(340, -112); sk.lineTo(330, -72); sk.lineTo(-330, -72); sk.close(); shape(c, sk, dk, LW * .7)
    for i in range(6): c.drawLine(-300 + i * 120, -112, -300 + i * 120, -74, ink(LW * .35, shade(col, .55)))
    if kind == "recovery":   # an armoured recovery vehicle: a box cabin and an A-frame crane, a winch at the back
        rect(c, -160, -300, 190, -196, col, LW * .9, r=14); rect(c, 60, -280, 160, -236, '#6A8AA0', LW * .5, r=6)
        c.drawLine(-140, -300, -330, -430, ink(LW * 1.4, INK)); c.drawLine(-140, -300, -330, -430, ink(LW * .7, dk))
        c.drawLine(-60, -300, -330, -430, ink(LW * 1.4, INK)); c.drawLine(-60, -300, -330, -430, ink(LW * .7, dk))
        circ(c, -340, -150, 26, '#5A5A60', LW * .6)
        return (-340, -150)   # the winch: where a chain is hooked
    # turret
    tu = skia.Path(); tu.moveTo(-250, -196); tu.lineTo(-230, -282); tu.lineTo(140, -290); tu.lineTo(250, -232); tu.lineTo(220, -196); tu.close()
    shape(c, tu, col, LW * .9); c.drawLine(-200, -246, 150, -250, ink(LW * .4, dk))
    rect(c, -150, -322, -60, -288, dk, LW * .6, r=8)                        # commander's hatch
    c.drawLine(-210, -290, -240, -460, ink(LW * .45, INK))                  # antenna
    if gun:
        bx = 240 - recoil * 40
        rect(c, bx - 30, -262, bx + 40, -226, dk, LW * .7, r=6)
        rect(c, bx + 30, -254, bx + 420, -236, col, LW * .7, r=6)
        rect(c, bx + 380, -258, bx + 430, -232, dk, LW * .6, r=4)
        return (bx + 432, -245)   # muzzle
    return (240, -245)


def humvee(c, t, col=DESERT, roll=0.0):
    """A HMMWV-like 4x4, ~520 long, origin at the ground under its middle."""
    dk = shade(col, .72)
    body = skia.Path(); body.moveTo(-270, -70); body.lineTo(270, -70); body.lineTo(280, -150); body.lineTo(150, -168); body.lineTo(110, -250)
    body.lineTo(-160, -252); body.lineTo(-200, -170); body.lineTo(-272, -160); body.close(); shape(c, body, col, LW * .9)
    for (x0, x1) in ((-140, -30), (-10, 90)): rect(c, x0, -238, x1, -178, '#6A8AA0', LW * .55, r=8)
    c.drawLine(-20, -250, -20, -80, ink(LW * .4, dk)); c.drawLine(110, -168, 110, -80, ink(LW * .4, dk))
    rect(c, 200, -150, 286, -112, dk, LW * .6, r=6)                                # grille
    rect(c, -60, -300, 40, -252, dk, LW * .7, r=10)                                # gun ring
    c.drawLine(10, -282, 150, -292, ink(LW * .9, INK))
    for wx in (-180, 180):
        circ(c, wx, -58, 62, '#2A2A2E', LW * .8); circ(c, wx, -58, 28, '#8A8A8E', LW * .5)
        a = roll / 62
        for k in range(4): aa = a + k * math.pi / 2; c.drawLine(wx, -58, wx + math.cos(aa) * 24, -58 + math.sin(aa) * 24, ink(LW * .35))
    return (150, -292)


VEH = {"tank": (tank, 720), "humvee": (humvee, 560), "recovery": (lambda c, t, col=DESERT, roll=0.0: tank(c, t, col, roll, kind="recovery"), 720)}


ANTENNA = {"tank": (-240, -460), "humvee": (-250, -430), "recovery": (-120, -470)}
RECOILS = set()   # vehicle kinds whose drawer takes recoil= (the Syria kit adds "howitzer")


def draw_vehicle(c, kind, x, y, s, d, t, col=DESERT, roll=0.0, recoil=0.0, flag=None):
    """-> the world point of the muzzle / winch. flag: "usa" | "uk" | "iraq2003" ... flies from the antenna."""
    fn = VEH.get(kind, VEH["tank"])[0]
    c.save(); c.translate(x, y); c.scale(s * d, s)
    c.drawOval(skia.Rect(-380, -22, 380, 22), fp((0, 0, 0), 60))
    if flag and kind != "tank":
        ax, ay = ANTENNA.get(kind, ANTENNA["tank"]); c.drawLine(ax + 10, ay + 260, ax, ay, ink(LW * .45, INK))
    if kind == "tank": px, py = tank(c, t, col, roll, recoil=recoil)
    elif kind in RECOILS: px, py = fn(c, t, col, roll, recoil=recoil)   # 4.23: the field gun draws its own recoil / flash
    else: px, py = fn(c, t, col, roll)
    if flag:
        from . import modern2 as MW2
        ax, ay = ANTENNA.get(kind, ANTENNA["tank"]); MW2.mini_flag(c, flag, ax, ay, t + x * .002, 1.25, -1)
    c.restore(); return (x + px * s * d, y + py * s)


def _dust(c, x, y, d, t, s, a=130):
    from . import epic as EP; EP.dust(c, x, y, d, t, s, n=7, a=a)


# ------------------------------------------------------------------ the column
def convoy_pos(shot, o, t):
    d = int(o.get("dir", 1)); s = float(o.get("s", .62)); vs = o.get("vehicles") or ["tank", "humvee", "tank", "humvee", "tank"]
    gap = float(o.get("gap", 90)); lens = [VEH.get(v, VEH["tank"])[1] * s for v in vs]
    hw = _vis_half(shot); u = K(t, o["_t"], max(.5, o["_t1"] - o["_t"]))
    total = sum(lens) + gap * (len(vs) - 1)
    x_lead = 960 - d * (hw + lens[0] / 2 + 40) + d * u * (2 * hw + total + 80)
    out = []; x = x_lead
    for i, v in enumerate(vs):
        out.append((v, x, lens[i])); x -= d * (lens[i] / 2 + gap + (lens[i + 1] / 2 if i + 1 < len(vs) else 0))
    return out, s, d, u


def convoy_draw(c, shot, o, t):
    y = float(o.get("y", _floor(shot) - 20)); col = o.get("color", DESERT)
    items, s, d, u = convoy_pos(shot, o, t)
    roll = (t - o["_t"]) * 600 * s
    fl_ = o.get("flag")   # "usa" (every other vehicle) or a list of designs, one per vehicle
    for i in range(len(items) - 1, -1, -1):
        v, x, ln = items[i]
        if o.get("dust", True) and 0 < u < 1: _dust(c, x - d * ln * .45, y, d, t + x * .003, s * 2.4, a=140)
        fi = (fl_ if i % 2 == 0 else None) if isinstance(fl_, str) else (fl_[i % len(fl_)] if isinstance(fl_, list) and fl_ else None)
        draw_vehicle(c, v, x, y + math.sin(t * 9 + x * .01) * 2, s, d, t, col, roll, flag=fi)


def vehicles_draw(c, shot, front, t):
    for v in getattr(shot, "vehicles_", []):
        if bool(v.get("front")) != front: continue
        d = int(v.get("dir", 1)); s = float(v.get("s", .55 if NARROW else .6)); y = float(v.get("y", _floor(shot) - 20))
        mv = v.get("move"); u = ease(K(t, v["_t"], max(.3, v["_t1"] - v["_t"]))) if mv else 0
        x = lerp(mv[0], mv[1], u) if mv else float(v.get("x", 960))
        if hasattr(shot, "vmap") and not v.get("raw_x"): x = shot.vmap(x)
        fa = max([f for f in v.get("_fires") or [] if f <= t] or [v.get("_fire")]) if v.get("_fires") else v.get("_fire"); rec = 0.0
        if fa is not None and t >= fa: rec = max(0.0, 1 - (t - fa) / .35)
        roll = (x - (mv[0] if mv else x)) * 1.0
        mz = draw_vehicle(c, v.get("type", "tank"), x, y, s, d, t, v.get("color", DESERT), roll, rec, flag=v.get("flag"))
        if mv and 0 < u < 1: _dust(c, x - d * 300 * s, y, d, t, s * 2.2)
        if fa is not None and fa <= t < fa + 1.6 and v.get("type", "tank") not in RECOILS: _muzzle(c, mz, d, s, t - fa)


def _muzzle(c, p, d, s, a):
    x, y = p
    if a < .18:
        k = 1 - a / .18
        for r_, col in ((150, '#FFB040'), (90, '#FFE8A0'), (40, '#FFFFFF')):
            q = skia.Path(); q.addOval(skia.Rect(x, y - r_ * .5 * s, x + d * r_ * 2.2 * s, y + r_ * .5 * s)); c.drawPath(q, fp(col, int(255 * k)))
    for i in range(5):   # smoke puffs drifting forward
        g = min(1.0, a / 1.6); r_ = (40 + i * 18 + 120 * g) * s
        c.drawCircle(x + d * (60 + i * 70) * s * (.4 + g), y - (10 + i * 8 + 60 * g) * s, r_, fp('#8A8580', int(170 * (1 - g)), blur=6 * s))


# ------------------------------------------------------------------ the statue
@lru_cache(maxsize=8)
def _bronze_filter():
    m = [.30, .48, .10, 0, .07,
         .21, .34, .07, 0, .035,
         .11, .17, .04, 0, .01,
         0, 0, 0, 1, 0]
    return skia.ColorFilters.Matrix(m)


def statue_parts(shot, o):
    s = float(o.get("s", .9 if NARROW else 1.0)); fl = _floor(shot); x = float(o.get("x", 960 - int(o.get("dir", 1)) * (_vis_half(shot) * .5 if NARROW else 300)))
    ph = 430 * s; return x, fl, s, fl - ph   # top of the plinth


def statue_angle(o, t):
    fa = o["_fall"]; d = int(o.get("dir", 1))
    pre = K(t, fa - 2.2, 2.2) * 14             # the chain tightens: it leans
    fall = ease(K(t, fa, .85)) ** 1.6 * 80     # then it goes
    a = min(94.0, pre + fall); return a * d


def statue_draw(c, shot, o, t):
    x, fl, s, ptop = statue_parts(shot, o); d = int(o.get("dir", 1))
    # plinth: a tall stepped column
    for (w_, y0, y1, colr_) in ((210, fl - 60, fl, '#B8B0A0'), (150, ptop + 40, fl - 60, '#CFC6B4'), (190, ptop, ptop + 40, '#B8B0A0')):
        rect(c, x - w_ * s, y0, x + w_ * s, y1, colr_, LW * .8)
    for i in range(1, 6): c.drawLine(x - 150 * s, ptop + 40 + i * (fl - 100 - ptop) / 6, x + 150 * s, ptop + 40 + i * (fl - 100 - ptop) / 6, ink(LW * .3, '#8A8274'))
    who = o.get("who"); look = (shot.cast.get(who) if who and hasattr(shot, "cast") else None) or make_look(MODERN_ROLES["saddam"])
    ang = statue_angle(o, t); ss = (.8 if NARROW else 1.0) * s
    drop = ease(K(t, o["_fall"] + .45, .4)) * (fl - 170 - ptop)   # it slides off the plinth and lands on the ground
    c.save(); c.translate(x + d * 160 * ss * K(t, o["_fall"] + .45, .4), ptop + drop); c.rotate(ang); c.translate(-x, -ptop)
    c.saveLayer(None, skia.Paint(ColorFilter=_bronze_filter()))
    draw_char(c, x, ptop, ss, look, face=0.0, arms=('wave', 'down'), eyes='dot', mouth='flat', brow=0)
    c.restore()
    # bronze shine
    c.drawLine(x - 40 * ss, ptop - 520 * ss, x - 40 * ss, ptop - 140 * ss, ink(10 * ss, (255, 230, 170), 60))
    if o.get("_drape"):
        from . import modern2 as MW2; MW2.statue_drape(c, o, x, ptop, ss, t)   # 4.22: a flag over the face
    c.restore()
    neck = _rot(x, ptop - 330 * ss, x, ptop, ang); neck = (neck[0], neck[1] + drop)
    if o.get("vehicle", True):
        hw = _vis_half(shot); vx0 = x + d * min(hw * .78, 520 * s); back = ease(K(t, o["_fall"] - 2.4, 2.6)) * 90 * s
        vx = vx0 + d * back; vs = .46 * s if NARROW else .55 * s
        hook = draw_vehicle(c, "recovery", vx, fl - 10, vs, -d, t, o.get("vcolor", DESERT), back * 3)
        if o.get("chain", True) and ang * d < 85: _chain(c, neck, hook, K(t, o["_fall"] - 2.2, 1.6))
    # impact dust
    fa = o["_fall"]
    if t > fa + .8:
        g = K(t, fa + .8, 1.6); hx = x + d * 300 * ss
        for i in range(7):
            c.drawCircle(hx + (i - 3) * 70 * s * (1 + g), fl - 30 - g * 90 * s * (1 + i % 3 * .3), (50 + 140 * g) * s, fp('#B8A888', int(170 * (1 - g)), blur=8 * s))


def _rot(px, py, ox, oy, deg):
    a = math.radians(deg); dx, dy = px - ox, py - oy
    return (ox + dx * math.cos(a) - dy * math.sin(a), oy + dx * math.sin(a) + dy * math.cos(a))


def _chain(c, a, b, taut):
    (x0, y0), (x1, y1) = a, b; sag = (1 - taut) * 120 + 10
    n = 26; pts = []
    for i in range(n + 1):
        u = i / n; pts.append((lerp(x0, x1, u), lerp(y0, y1, u) + sag * 4 * u * (1 - u)))
    for i in range(n):
        (ax, ay), (bx, by) = pts[i], pts[i + 1]; mx, my = (ax + bx) / 2, (ay + by) / 2
        ang = math.degrees(math.atan2(by - ay, bx - ax)); L_ = math.hypot(bx - ax, by - ay)
        c.save(); c.translate(mx, my); c.rotate(ang)
        if i % 2: c.drawOval(skia.Rect(-L_ * .62, -3, L_ * .62, 3), ink(5, '#5A5A60'))
        else: c.drawOval(skia.Rect(-L_ * .62, -9, L_ * .62, 9), ink(5, '#7A7A80'))
        c.restore()


CROWD_LOOKS = ("iraqi_man", "iraqi_man_b", "iraqi_man", "iraqi_man_b")


def statue_crowd(c, shot, o, t):
    n = int(o.get("crowd", 8))
    if n <= 0: return
    hw = _vis_half(shot); fl = _floor(shot); fa = o["_fall"]; s = .4 if NARROW else .5
    for i in range(n):
        x = 960 - hw * .95 + (2 * hw * .95) * (i + .5) / n + (18 if i % 2 else -18); y = fl + 110 + (i % 2) * 22
        cheer = t > fa + .7 and (i + int(t * 2)) % 3 != 0
        lk = make_look(dict(MODERN_ROLES[CROWD_LOOKS[i % 4]], color=("#E8E2D4", "#6A5A4A", "#D8CFB8", "#4A5A6A")[i % 4]))
        bob = 10 * abs(math.sin(t * 6 + i)) if cheer else 0
        draw_char(c, x, y, s, lk, face=(0.15 if i % 2 else -0.15), arms=('cheer' if cheer else 'down', 'fist_up' if cheer else 'down'), bob=bob, eyes='dot', mouth='smile' if cheer else 'flat', brow=0, rear=True)


# ------------------------------------------------------------------ the hideout under the ground
def hole_geom(shot, o):
    g = float(o.get("ground", 640)); x = float(o.get("x", 960)); return x, g, g + 300, g + 420   # ground, chamber top, chamber floor


def hole_draw(c, shot, o, t):
    x, g, ct, cb = hole_geom(shot, o)
    # the soil, cut open
    c.drawRect(skia.Rect(-2000, g, W + 2000, H + 200), fp('#7A5A3A'))
    for i, yy in enumerate(range(int(g) + 40, H + 100, 46)):
        p = skia.Path(); p.moveTo(-2000, yy)
        for xx in range(-1900, W + 2001, 120): p.lineTo(xx, yy + math.sin(xx * .01 + i) * 8)
        c.drawPath(p, ink(4, '#6A4A2E', 150))
    for k in range(60):
        px = (k * 397) % (W + 600) - 300; py = g + 30 + (k * 211) % int(H - g)
        c.drawOval(skia.Rect(px - 10, py - 6, px + 10, py + 6), fp('#5A4028', 170))
    c.drawRect(skia.Rect(-2000, g - 12, W + 2000, g + 14), fp('#9A7A50'))
    c.drawLine(-2000, g - 12, W + 2000, g - 12, ink(LW * .8))
    # shaft + chamber
    sh = skia.Path(); sh.addRect(skia.Rect(x - 70, g, x + 70, ct + 10)); sh.addRRect(skia.RRect.MakeRectXY(skia.Rect(x - 190, ct, x + 190, cb), 30, 30))
    lit = K(t, o["_found"] + .3, .8) if o.get("_found") is not None else 0.0
    c.drawPath(sh, fp((int(30 + 60 * lit), int(24 + 50 * lit), int(18 + 34 * lit))))
    c.drawPath(sh, ink(LW * .8, '#2A1E12'))
    # the man inside, crouched (only the upper body shows)
    who = o.get("who"); look = (shot.cast.get(who) if who and hasattr(shot, "cast") else None) or make_look(MODERN_ROLES["saddam_captured"])
    c.save(); c.clipPath(sh, doAntiAlias=True)
    em = 'scared' if lit > .5 else 'worried'
    draw_char(c, x + 30, cb + 150, .5, look, face=-0.3, arms=('hold', 'down'), eyes='wide' if lit > .5 else 'dot', mouth='o' if lit > .5 else 'flat', brow=.6 if lit > .5 else -.2)
    if lit < 1: c.drawRect(skia.Rect(x - 200, g, x + 200, cb + 10), fp((0, 0, 0), int(150 * (1 - lit))))
    c.restore()
    # the vent pipe
    if o.get("vent", True):
        vx = x + 140; rect(c, vx - 12, g - 60, vx + 12, ct + 20, '#8A8E92', LW * .5)
        rect(c, vx - 26, g - 80, vx + 26, g - 56, '#6A6E72', LW * .5, r=6)
        lab = o.get("vent_label", "تهوية"); label(c, lab, vx + 40, g - 70, 34, '#F4EEDC', align='left', stroke=6, stroke_col=(20, 16, 12), skew=0)
    # the lid (bricks and dirt) slides off at the cue
    f = o.get("_found"); off = ease(K(t, f, .7)) * 210 if f is not None else 0
    rect(c, x - 90 + off, g - 20, x + 90 + off, g + 4, '#8A6A48', LW * .7, r=4)
    for k in range(3): rect(c, x - 70 + off + k * 50, g - 34, x - 30 + off + k * 50, g - 20, '#A88A62', LW * .4, r=3)
    if f is not None and t > f + .2:   # a beam of light down the shaft
        a = int(140 * K(t, f + .2, .5)); b = skia.Path(); b.moveTo(x - 50, g - 60); b.lineTo(x + 40, g - 60); b.lineTo(x + 170, cb); b.lineTo(x - 120, cb); b.close()
        c.drawPath(b, fp((255, 250, 220), a))
    # depth arrow
    dx = x - 260; c.drawLine(dx, g + 10, dx, cb - 6, ink(5, '#F4EEDC'))
    for yy, sg in ((g + 10, 1), (cb - 6, -1)): p = skia.Path(); p.moveTo(dx - 16, yy + sg * 22); p.lineTo(dx, yy); p.lineTo(dx + 16, yy + sg * 22); c.drawPath(p, ink(5, '#F4EEDC'))
    label(c, o.get("depth", "2 م"), dx - 20, (g + cb) / 2 + 16, 48, '#F4EEDC', align='right', stroke=8, stroke_col=(20, 16, 12), skew=0)
    # the places searched before (Wolverine 1 / 2)
    for m in o.get("marks", []) or []:
        mt = m.get("_t", 0)
        if t < mt: continue
        k = back(K(t, mt, .4)); mx = m.get("x", 700); c.drawLine(mx, g - 12, mx, g - 170 * k, ink(8, INK)); c.drawLine(mx, g - 12, mx, g - 170 * k, ink(4, '#8A6A44'))
        fs = fit_size(m.get("text", ""), 56, 340); w_ = 30 + len(m.get("text", "")) * fs * .42
        rect(c, mx - w_ / 2, g - 230 * k, mx + w_ / 2, g - 170 * k, '#F4EEDC', LW * .6, r=8)
        label(c, m.get("text", ""), mx, g - 186 * k, fs * k, INK, align='center', skew=0)
        if m.get("miss", True) and t > mt + .7:
            q = back(K(t, mt + .7, .35)) * 46
            for sg in (-1, 1): c.drawLine(mx - q, g - 200 - q * sg, mx + q, g - 200 + q * sg, ink(12, '#D8302A'))


def back(u, k=1.4):
    from .kit import back as _b; return _b(u, k)


def hole_actors(shot, o):
    """Actors without their own y stand on the ground line of the cut."""
    g = hole_geom(shot, o)[1]
    for a in getattr(shot, "actors", []):
        if "y" not in a.d: a.y = g - 12


# ------------------------------------------------------------------ the countdown insert
def ins_countdown(c, ins, t, t_in, shot):
    f0 = float(ins.get("from", 48)); f1 = float(ins.get("to", 0)); dur = float(ins.get("dur", 4.0))
    u = ease(K(t, t_in + .4, dur)); hrs = f0 + (f1 - f0) * u
    tot = max(0, int(round(hrs * 3600))); hh, mm, ss_ = tot // 3600, (tot % 3600) // 60, tot % 60
    rect(c, -330, -190, 330, 190, '#141416', LW, r=30); rect(c, -300, -120, 300, 90, '#0A0A0C', LW * .6, r=16)
    txt = f"{hh:02d}:{mm:02d}:{ss_:02d}"; done = u >= 1
    colr_ = '#FF3A2A' if not done or int(t * 4) % 2 else '#7A1A14'
    label(c, txt, 0, 40, 150, colr_, align='center', skew=0, font=None)
    title = ins.get("title", "مهلة"); unit = ins.get("unit", "ساعة")
    label(c, f"{title} {int(f0)} {unit}", 0, -138, 46, '#F4EEDC', align='center', skew=0)
    label(c, ins.get("note", ""), 0, 158, 40, '#E8B84A', align='center', skew=0)


# ------------------------------------------------------------------ night raid: weapon lights
def _beam(x, y, d, s, ln=900, spread=.22, down=.12):
    p = skia.Path(); p.moveTo(x, y)
    a0 = down - spread / 2; a1 = down + spread / 2
    p.lineTo(x + d * ln * s * math.cos(a0), y + ln * s * math.sin(a0)); p.lineTo(x + d * ln * s * math.cos(a1), y + ln * s * math.sin(a1)); p.close(); return p


def raid_draw(c, shot, o, t):
    from . import epic as EP
    look = make_look({"role": o.get("role", "us_soldier")}) if o.get("role", "us_soldier") in MODERN_ROLES else make_look(MODERN_ROLES["us_soldier"])
    s = o.get("s", .78)
    for x, y, fl, d, mov in EP.search_torches(shot, o, t):
        ph = (t - shot.t0) * 7; legs = walk_legs(ph) if mov else None
        draw_char(c, x, y, s, look, face=.8 * d, arms=('hold', 'hold'), legs=legs, bob=5 * abs(math.sin(ph)) if mov else 0, eyes='dot', mouth='flat', brow=-.5, clock=t)


def raid_light_xy(x, y, d, s): return x + d * 330 * s, y - 300 * s


def raid_dark(c, shot, o, t):
    from . import epic as EP
    a = int(255 * float(o.get("dark", .5))); s = o.get("s", .78); lst = EP.search_torches(shot, o, t)
    c.saveLayer(None, None)
    c.drawRect(skia.Rect(-2000, -2000, W + 2000, H + 2000), fp('#04060C', a))
    for i, (x, y, fl, d, mov) in enumerate(lst):
        lx, ly = raid_light_xy(x, y, d, s); sw = math.sin(t * 1.3 + i * 1.7) * .1
        b = _beam(lx, ly, d, s, down=.14 + sw); p = skia.Paint(Shader=radial(lx, ly, 900 * s, [skia.Color(0, 0, 0, 255), skia.Color(0, 0, 0, 120), skia.Color(0, 0, 0, 0)], [0, .55, 1]), AntiAlias=True)
        p.setBlendMode(skia.BlendMode.kDstOut); c.drawPath(b, p)
        p2 = skia.Paint(Shader=radial(x, y - 200 * s, 260 * s, [skia.Color(0, 0, 0, 170), skia.Color(0, 0, 0, 0)])); p2.setBlendMode(skia.BlendMode.kDstOut); c.drawCircle(x, y - 200 * s, 260 * s, p2)
    for e in o.get("lights", []) or []:
        p = skia.Paint(Shader=radial(e["x"], e["y"], e.get("r", 220), [skia.Color(0, 0, 0, 200), skia.Color(0, 0, 0, 0)])); p.setBlendMode(skia.BlendMode.kDstOut); c.drawCircle(e["x"], e["y"], e.get("r", 220), p)
    c.restore()
    for i, (x, y, fl, d, mov) in enumerate(lst):   # the beams themselves, in the dust
        lx, ly = raid_light_xy(x, y, d, s); sw = math.sin(t * 1.3 + i * 1.7) * .1
        c.drawPath(_beam(lx, ly, d, s, down=.14 + sw), sp(radial(lx, ly, 900 * s, [skia.Color(220, 235, 255, 110), skia.Color(220, 235, 255, 0)]), blend=skia.BlendMode.kPlus))
        c.drawCircle(lx, ly, 14 * s, fp('#FFFFFF'))


# ------------------------------------------------------------------ night-vision grade
def nightvision(buf, frame=0):
    a = buf[..., :3].astype(np.float32)
    lum = a[..., 0] * .3 + a[..., 1] * .55 + a[..., 2] * .15
    lum = np.clip(lum * 1.25 + 12, 0, 255)
    rng = np.random.default_rng(frame + 7); lum = np.clip(lum + rng.normal(0, 10, lum.shape), 0, 255)
    h, w = lum.shape; yy, xx = np.ogrid[:h, :w]; r = ((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2
    lum *= np.clip(1.15 - .55 * r, .25, 1.0)
    lum[::3] *= .9   # scan lines
    buf[..., 0] = (lum * .32).astype(np.uint8); buf[..., 1] = np.clip(lum * 1.02, 0, 255).astype(np.uint8); buf[..., 2] = (lum * .30).astype(np.uint8)


# ------------------------------------------------------------------ hooks
def setup(shot):
    sp_ = shot.spec
    o = sp_.get("convoy")
    shot.convoy = dict({} if o is True else o, _t=shot.cue((o or {}).get("at") if isinstance(o, dict) else None, 0.0),
                       _t1=shot.cue((o or {}).get("until") if isinstance(o, dict) else None, 1.0)) if o else None
    if shot.convoy: shot.events += [("rumble", shot.convoy["_t"] + .1 + i * 2.2) for i in range(max(1, int((shot.t1 - shot.convoy["_t"]) / 2.2)))]
    shot.vehicles_ = []
    for v in sp_.get("vehicles") or []:
        v = dict(v); v["_t"] = shot.cue(v.get("at"), 0.0); v["_t1"] = shot.cue(v.get("until"), 1.0)
        fa_ = v.get("fire_at"); fa_ = fa_ if isinstance(fa_, list) else ([fa_] if fa_ is not None else [])   # 4.23: a list fires again and again
        if v.get("fire_every") and fa_:
            k0 = shot.cue(fa_[0]); fa_ = [f"+{k0 - shot.t0 + i * float(v['fire_every']):.3f}" for i in range(max(1, int((shot.t1 - k0) / float(v["fire_every"])) + 1))]
        v["_fires"] = sorted(shot.cue(f) for f in fa_); v["_fire"] = v["_fires"][0] if v["_fires"] else None
        for f in v["_fires"]:
            shot.events += ([("artillery", f)] if v.get("type") in RECOILS else [("boom", f), ("explosion", f + .05)])
            if hasattr(shot, "shakes"): shot.shakes.append(f)
        if v.get("move"): shot.events.append(("rumble", v["_t"] + .1))
        shot.vehicles_.append(v)
    o = sp_.get("statue")
    shot.statue = dict({} if o is True else o, _fall=shot.cue((o or {}).get("fall_at") if isinstance(o, dict) else None, .65)) if o else None
    if shot.statue:
        fa = shot.statue["_fall"]; shot.events += [("rumble", fa - 2.4), ("scrape", fa - 1.2), ("fall_thud", fa + .8), ("boom", fa + .82), ("cheer", fa + 1.0), ("applause", fa + 1.4)]
        if hasattr(shot, "shakes"): shot.shakes.append(fa + .82)
    o = sp_.get("hole")
    shot.hole = dict({} if o is True else o) if o else None
    if shot.hole:
        h = shot.hole; h["_found"] = shot.cue(h["found_at"]) if h.get("found_at") is not None else None
        if h["_found"] is not None: shot.events += [("scrape", h["_found"]), ("sting", h["_found"] + .5)]
        h["marks"] = [dict(m, _t=shot.cue(m.get("at"), .05 + .15 * i)) for i, m in enumerate(h.get("marks") or [])]
        for m in h["marks"]: shot.events.append(("pop", m["_t"])); shot.events.append(("error", m["_t"] + .7)) if m.get("miss", True) else None
    s = sp_.get("search")
    if isinstance(s, dict) and s.get("light") == "flashlight": shot.raid = s
    else: shot.raid = None
    for i in getattr(shot, "inserts", []):
        if i.get("type") == "countdown": shot.events += [("tick", i["_t"] + .4 + k * .5) for k in range(int(float(i.get("dur", 4.0)) / .5))] + [("siren", i["_t"] + .4 + float(i.get("dur", 4.0)))]
    from . import modern2 as MW2; MW2.setup(shot)


def draw_pre(shot, c, t):
    from . import modern2 as MW2; MW2.draw_pre(shot, c, t)
    if getattr(shot, "hole", None): hole_actors(shot, shot.hole); hole_draw(c, shot, shot.hole, t)
    if getattr(shot, "convoy", None): convoy_draw(c, shot, shot.convoy, t)
    if getattr(shot, "vehicles_", None): vehicles_draw(c, shot, False, t)
    if getattr(shot, "statue", None): statue_draw(c, shot, shot.statue, t)


def draw_post(shot, c, t):
    if getattr(shot, "vehicles_", None): vehicles_draw(c, shot, True, t)
    if getattr(shot, "statue", None): statue_crowd(c, shot, shot.statue, t)
    if getattr(shot, "raid", None): raid_draw(c, shot, shot.raid, t); raid_dark(c, shot, shot.raid, t)
    from . import modern2 as MW2; MW2.draw_post(shot, c, t)


def _register():
    _register_hats(); _register_roles()
    from . import epic as EP
    EP._ins_countdown = ins_countdown


_register()

from . import syria as _SY  # noqa: E402,F401  (4.23: the Syria kit registers its roles, vehicles and the radar insert)
