"""Modern war kit III (PRO 4.23), made for the fall-of-Assad story but general: a towed field gun and an armed pickup, shells
landing on a city, a four-engine transport plane that flies with its lights off, a radar screen where a plane disappears, a
prison corridor whose steel doors open one by one and a great prison gate, four city skylines (Aleppo with its citadel,
Hama with its water wheels, Damascus under Mount Qasioun, Moscow with the Kremlin), a "day N of 12" counter under the calendar,
a verdict in absentia (an empty cage, his photo, a stamp), and the cast. Hooked from modern2.setup / draw_pre / draw_post.

Story keys:
  "day_count": {"from": "2024-11-27", "days": 12, "label": "اليوم"}   under the tear-off calendar: "اليوم 4 من 12"
Shot keys:
  "vehicles": [{"type": "howitzer" | "pickup", "fire_at": cue | [cue, ...], "fire_every": 1.6, ...}]   (the existing key)
              a towed field gun (barrel raised; it recoils, flashes and smokes at each shot), a pickup with a heavy machine gun
  "shelling":  {"at": cue, "until": cue, "n": 4, "y": horizon, "night": false}   shells land on the city: whistle, flash, dirt, smoke
  "aircraft":  [{"type": "cargo", "at": cue, "dur": 4.5, "y": 300, "dir": 1, "s": .55, "lights_off_at": cue}]   (the existing key)
               a big four-engine transport crosses the sky; its beacon and wing lights blink, then go dark at the cue
  "cellblock": {"open_at": cue, "doors": 4, "gap": .5, "people": true, "light": true}
               a prison corridor: heavy steel doors open one after another, light falls out, prisoners step into the corridor
  "prison_gate": {"open_at": cue, "dur": 1.6, "light": true, "crowd": 5}   a great double gate swings open on a blaze of light
  "skyline":   {"city": "aleppo" | "hama" | "damascus" | "moscow", "y": horizon, "night": false, "s": 1.0, "snow": true}
               (the existing key) Aleppo: the citadel on its mound; Hama: turning norias on the river; Damascus: Mount Qasioun and
               the Umayyad Mosque; Moscow: the red Kremlin wall, the Spasskaya tower and onion domes (snow falls by default)
  "verdict":   {"x": 960, "s": .8, "portrait": "<actor id or role>", "stamp": "حكم غيابي بالإعدام", "stamp_at": cue, "cage": true}
               the trial of a man who is not there: an empty dock, his framed photo on the wall, a red stamp at the cue
  "insert":    {"type": "radar", "label": "IL-76", "off": 2.4, "title": "رادار", "lost": "اختفت الإشارة", "dur": 4.5}
               a green radar screen: the sweep turns, blips glow; the plane's blip goes dark "off" seconds in, a red ring marks it
Flags (modern2): "syria" (the old flag), "syria_rev" (the revolution flag), "russia", "iran"; map sides "regime" / "opposition" /
"russia" / "iran" (epic factions) fly the real flag over a city pin and change it on "capture".
Roles: assad, hafez, sharaa, opp_fighter, opp_fighter_b, syr_soldier, syr_officer, iran_adviser, ru_pilot, detainee, detainee_b,
sy_official, judge_sy."""
import math
import random
import skia
from .kit import (fp, sp, ink, shape, rect, circ, oval, line, label, linear, radial, fit_size, shade, lerp, K, ease, ease_out,
                  W, H, LW, INK, GOLD, NARROW, make_look, draw_char, text_w, walk_legs)


def _vis_half(shot):
    from . import epic as EP; return EP._vis_half(shot)


def _floor(shot): return (getattr(shot, "info", None) or {}).get("floor") or 1010


# ================================================================== the cast
SYRIA_ROLES = dict(
    assad=dict(outfit="suit", color="#2A2E38", tie="#2A3A5A", hair="short", hair_col="#3A3026", moustache="pencil", skin="fair", build="tall"),
    hafez=dict(outfit="suit", color="#3A3A40", tie="#5A2A2A", hair="short", hair_col="#8A8A8A", moustache=True, skin="tan", build="average"),
    sharaa=dict(outfit="camo", color="#5E6248", hair="short", hair_col="#1A1412", beard="full", skin="tan", build="average"),
    opp_fighter=dict(outfit="camo", color="#6A6A4A", hat="bandana", hat_col="#1E1E22", beard="full", hair_col="#1A1412", skin="tan", item="rifle"),
    opp_fighter_b=dict(outfit="jacket", color="#4A4A3E", hat="beanie", hat_col="#2E3A2A", beard="stubble", hair_col="#1A1412", skin="tan", item="rifle"),
    syr_soldier=dict(outfit="camo", color="#5A6A4A", hat="helmet", plume=False, hat_col="#4A5A3A", moustache=True, skin="tan", item="rifle"),
    syr_officer=dict(outfit="uniform", color="#4E5A3A", hat="officer_cap", hat_col="#3A4A2A", moustache=True, skin="tan"),
    iran_adviser=dict(outfit="jacket", color="#3E4238", hair="short", hair_col="#2A2622", beard="full", skin="tan"),
    ru_pilot=dict(outfit="jumpsuit", color="#5A6A7A", hat="flight_helmet", hat_col="#E8E4D6", skin="fair"),
    detainee=dict(outfit="tshirt", color="#8A8A86", shirt="#A8A8A2", hair="messy", hair_col="#2A2622", beard="full", skin="tan", build="slim"),
    detainee_b=dict(outfit="tshirt", color="#6E6A62", shirt="#8A867E", hair="short", hair_col="#5A5650", beard="stubble", skin="tan", build="slim"),
    sy_official=dict(outfit="suit", color="#4A4A52", tie="#7A1E24", hair="short", hair_col="#2A2622", moustache=True, skin="tan", build="heavy"),
    judge_sy=dict(outfit="judge", color="#1E1E22", hair="short", hair_col="#2A2420", beard="stubble", skin="tan"))
SYRIA_ROLES_AR = {"بشار": "assad", "بشار الأسد": "assad", "الأسد": "assad", "حافظ الأسد": "hafez", "الشرع": "sharaa", "أحمد الشرع": "sharaa",
                  "الجولاني": "sharaa", "مقاتل معارض": "opp_fighter", "مقاتل": "opp_fighter", "جندي سوري": "syr_soldier", "ضابط سوري": "syr_officer",
                  "مستشار إيراني": "iran_adviser", "طيار روسي": "ru_pilot", "معتقل": "detainee", "سجين": "detainee", "مسؤول": "sy_official",
                  "قاض سوري": "judge_sy"}


def _register_roles():
    from . import kit_extra as KX
    for k, v in SYRIA_ROLES.items(): KX.ROLES.setdefault(k, v)
    for k, v in SYRIA_ROLES_AR.items(): KX.ROLE_AR.setdefault(k, v)


def _look(shot, who, default="assad"):
    who = who or default; c_ = getattr(shot, "cast", {}) or {}
    if who in c_: return c_[who]
    return make_look({"role": who}) if who in SYRIA_ROLES else make_look(SYRIA_ROLES[default])


# ================================================================== 1. vehicles: a towed field gun, an armed pickup
def howitzer(c, t, col='#6A6E52', roll=0.0, recoil=0.0):
    """A towed field gun (drawn facing +x, ground at y=0). The barrel is raised 28 degrees; recoil 1 -> 0 slides it back,
    with a flash and a smoke ball. -> the muzzle point."""
    dk = shade(col, .7); el = math.radians(-28)
    # trail legs to the spade on the ground behind
    leg = skia.Path(); leg.moveTo(-30, -96); leg.lineTo(-420, -8); leg.lineTo(-440, 0); leg.lineTo(-400, 0); leg.lineTo(-20, -70); leg.close(); shape(c, leg, dk, LW * .7)
    rect(c, -470, -34, -410, 0, dk, LW * .6, r=4)
    # cradle and barrel
    px, py = 20, -150; back = 70 * recoil
    c.save(); c.translate(px, py); c.rotate(math.degrees(el))
    rect(c, -150 - back, -26, 120 - back, 26, col, LW * .7, r=8)                       # recuperator / cradle
    rect(c, -120 - back, -14, 520 - back, 14, shade(col, .85), LW * .7, r=6)           # the tube
    rect(c, 500 - back, -22, 560 - back, 22, dk, LW * .7, r=6)                         # muzzle brake
    c.restore()
    shield = skia.Path(); shield.moveTo(-60, -60); shield.lineTo(-40, -250); shield.lineTo(110, -268); shield.lineTo(120, -60); shield.close()
    shape(c, shield, col, LW * .8); c.drawLine(-50, -160, 115, -170, ink(LW * .35, dk))
    for wx in (-40,):
        circ(c, wx, -64, 64, '#2A2A2E', LW * .8); circ(c, wx, -64, 26, '#8A8A8E', LW * .5)
    mx = px + math.cos(el) * (560 - back); my = py + math.sin(el) * (560 - back)
    if recoil > .02:   # flash + a smoke ball drifting from the muzzle
        g = 1 - recoil
        if recoil > .55:
            fl = skia.Path(); n = 9
            for i in range(n * 2):
                a = el + (i / (n * 2)) * 2 * math.pi; r = (150 if i % 2 == 0 else 60) * (1.2 - g)
                (fl.moveTo if i == 0 else fl.lineTo)(mx + math.cos(a) * r * (1.6 if abs(math.cos(a - el)) > .8 else .8), my + math.sin(a) * r)
            fl.close(); c.drawPath(fl, fp('#FFD860', 230)); c.drawCircle(mx, my, 70 * (1.2 - g), fp('#FFFFFF', 220))
        for k in range(4):
            c.drawCircle(mx + math.cos(el) * (60 + 120 * g + k * 40), my + math.sin(el) * (60 + 120 * g + k * 40) - g * 60, (50 + 90 * g + k * 14), fp('#C8C2B4', int(170 * recoil), blur=10))
    return mx, my


def pickup(c, t, col='#D8D2C4', roll=0.0):
    """A pickup with a heavy machine gun on a post in the bed (a 'technical'). -> the gun muzzle."""
    dk = shade(col, .7)
    body = skia.Path(); body.moveTo(-270, -70); body.lineTo(270, -70); body.lineTo(275, -140); body.lineTo(170, -150); body.lineTo(120, -230)
    body.lineTo(10, -232); body.lineTo(-10, -150); body.lineTo(-272, -150); body.close(); shape(c, body, col, LW * .9)
    rect(c, 25, -220, 110, -160, '#6A8AA0', LW * .55, r=8)
    c.drawLine(-262, -150, -262, -186, ink(LW * .7, dk)); c.drawLine(-262, -186, -20, -186, ink(LW * .7, dk))   # the bed rail
    c.drawLine(-130, -150, -130, -280, ink(LW * .9, INK))                                                       # the gun post
    rect(c, -170, -300, 40, -272, '#2A2A2E', LW * .6, r=6); c.drawLine(40, -286, 170, -290, ink(LW * .8, INK))  # the gun
    rect(c, -150, -270, -110, -230, '#3A3A3E', LW * .5, r=4)
    for wx in (-170, 170):
        circ(c, wx, -58, 58, '#2A2A2E', LW * .8); circ(c, wx, -58, 24, '#8A8A8E', LW * .5)
        a = roll / 58
        for k in range(4): aa = a + k * math.pi / 2; c.drawLine(wx, -58, wx + math.cos(aa) * 20, -58 + math.sin(aa) * 20, ink(LW * .35))
    return 170, -290


def _register_vehicles():
    from . import modern as MW
    MW.VEH.setdefault("howitzer", (howitzer, 900)); MW.VEH.setdefault("pickup", (pickup, 560))
    MW.ANTENNA.setdefault("howitzer", (100, -480)); MW.ANTENNA.setdefault("pickup", (-240, -420)); MW.RECOILS.add("howitzer")


# ================================================================== 2. shells landing on a city
def shelling_plan(shot, o):
    t0, t1 = o["_t"], o["_t1"]; n = int(o.get("n", 4)); hw = _vis_half(shot); r = random.Random(int(o.get("seed", 7)))
    out = []
    for i in range(n):
        ti = lerp(t0 + .9, max(t0 + 1.0, t1 - .6), (i + .5) / n) + r.uniform(-.15, .15)
        x = 960 + r.uniform(-.8, .8) * hw; out.append((ti, x, r.uniform(.8, 1.2)))
    return out


def shelling_draw(c, shot, o, t):
    y = float(o.get("y", _floor(shot) - 230)); s = float(o.get("s", .55 if NARROW else .8)); night = bool(o.get("night", False))
    for (ti, x, k) in o["_plan"]:
        if t < ti - .25: continue
        if t < ti:   # the shell falls in a streak
            u = K(t, ti - .25, .25); c.drawLine(x - 120 * (1 - u), y - 600 * (1 - u) - 40, x - 100 * (1 - u), y - 520 * (1 - u), ink(5 * s, '#FFE6A0', 200)); continue
        g = t - ti
        if g > .25 and o.get("damage", True):   # 4.29: the hit stays: a burnt hole in the wall, rubble, a fire and a column of smoke that keeps rising
            a_ = int(255 * min(1.0, (g - .25) / .4)); rr = random.Random(int(x * 7)); R_ = 150 * s * k
            pts = [(x + math.cos(i * math.pi / 6) * R_ * rr.uniform(.55, 1.15), y - 120 * s + math.sin(i * math.pi / 6) * R_ * .8 * rr.uniform(.55, 1.15)) for i in range(12)]
            p_ = skia.Path(); p_.moveTo(*pts[0]); [p_.lineTo(*q) for q in pts[1:]]; p_.close()
            c.drawPath(p_, fp('#2A2420', int(a_ * .55), blur=18 * s)); c.drawPath(p_, fp('#141110', int(a_ * .8)))
            for j in range(7):   # rubble at the foot of the wall
                bx = x + (j - 3) * 34 * s + rr.uniform(-10, 10) * s; c.drawRect(skia.Rect(bx, y + 30 * s - rr.uniform(10, 34) * s, bx + rr.uniform(26, 46) * s, y + 30 * s), fp('#6A5E52', a_))
            for j in range(5):   # flames licking up from the hole
                fx = x + (j - 2) * 38 * s; fl_ = (.7 + .3 * math.sin(t * 13 + j * 2.1 + x)) * (150 - abs(j - 2) * 30) * s
                fp_ = skia.Path(); fp_.moveTo(fx - 26 * s, y - 70 * s); fp_.quadTo(fx - 8 * s, y - 70 * s - fl_ * .6, fx + 3 * s * math.sin(t * 9 + j), y - 70 * s - fl_)
                fp_.quadTo(fx + 8 * s, y - 70 * s - fl_ * .6, fx + 26 * s, y - 70 * s); fp_.close()
                c.drawPath(fp_, fp('#FF7A1E', int(a_ * .9))); c.drawCircle(fx, y - 82 * s, 14 * s, fp('#FFD25A', int(a_ * .8)))
            for j in range(6):   # smoke column, always rising
                q = ((t - ti) * .22 + j / 6.0) % 1.0
                c.drawCircle(x + math.sin(q * 5 + j) * 30 * s + q * 90 * s, y - 160 * s - q * 620 * s, (50 + 110 * q) * s, fp('#3E3A38', int(a_ * .55 * (1 - q)), blur=14 * s))
        if g < .18: c.drawCircle(x, y - 40 * s, 260 * s * k, fp('#FFF2C0', int(255 * (1 - g / .18)), blur=30 * s))
        if g < 1.1:   # a fan of dirt and debris
            u = ease_out(K(g, 0, 1.1))
            for j in range(9):
                a = math.radians(-90 + (j - 4) * 13); L = (180 + 120 * (j % 3)) * s * k * u
                c.drawLine(x, y - 10, x + math.cos(a) * L, y - 10 + math.sin(a) * L + 200 * u * u * s, ink(10 * s, '#5A4632' if not night else '#2A2420', int(220 * (1 - u * .7))))
            c.drawCircle(x, y - 30 * s, 120 * s * k * (.5 + u), fp('#FF8A30', int(200 * (1 - u)), blur=14 * s))
        if g < 4.0:   # smoke rising and spreading
            u = K(g, .1, 3.9)
            for j in range(6):
                c.drawCircle(x + (j - 2.5) * 50 * s * (1 + u), y - 60 * s - u * 380 * s * (1 + j % 2 * .3), (90 + 180 * u) * s * k,
                             fp('#4A4642' if not night else '#2A2830', int(190 * (1 - u)), blur=16 * s))


# ================================================================== 3. a transport plane flying dark
def cargo_shape(c, t, lights=True, col='#8A948E'):
    """An Il-76-like four-engine transport, side view facing +x, origin mid-fuselage. ~1000 long."""
    dk = shade(col, .72)
    tail = skia.Path(); tail.moveTo(-420, -30); tail.lineTo(-520, -250); tail.lineTo(-440, -250); tail.lineTo(-330, -40); tail.close(); shape(c, tail, col, LW * .8)
    rect(c, -560, -270, -400, -244, col, LW * .7, r=8)                                         # the T-tail plane
    body = skia.Path(); body.moveTo(-500, -10); body.cubicTo(-300, -70, 300, -70, 420, -40); body.cubicTo(500, -20, 520, 20, 460, 40)
    body.cubicTo(300, 70, -300, 70, -470, 30); body.close(); shape(c, body, col, LW * .9)
    glass = skia.Path(); glass.moveTo(440, -32); glass.cubicTo(480, -20, 500, 0, 470, 24); glass.lineTo(430, 0); glass.close(); shape(c, glass, '#2A3A4A', LW * .5)
    for i in range(7): rect(c, 330 - i * 30, -30, 350 - i * 30, -12, '#2A3A4A', LW * .3, r=3)       # cockpit windows
    wing = skia.Path(); wing.moveTo(-60, -52); wing.lineTo(160, -56); wing.lineTo(60, -76); wing.lineTo(-120, -72); wing.close(); shape(c, wing, dk, LW * .7)
    for ex in (-40, 90):   # engine pods under the high wing
        rect(c, ex - 70, -44, ex + 70, -10, dk, LW * .6, r=16); c.drawCircle(ex + 70, -27, 12, fp('#1A1A1E'))
    rect(c, -100, 40, 40, 62, dk, LW * .5, r=10)                                               # the gear fairing
    c.drawPath(_star5(-480, -170, 30), fp('#C8262E'))                                            # a red star on the fin
    if lights:
        if int(t * 2.4) % 2 == 0: c.drawCircle(-40, -64, 14, fp('#FF3030', 240, blur=4)); c.drawCircle(-40, -64, 40, fp('#FF3030', 60, blur=14))
        if (t * 1.3) % 1 < .12: c.drawCircle(-540, -270, 16, fp('#FFFFFF', 255, blur=3)); c.drawCircle(-540, -270, 60, fp('#FFFFFF', 80, blur=20))
        c.drawCircle(150, -58, 9, fp('#30FF60', 220, blur=3))


def _star5(x, y, r):
    p = skia.Path()
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5; rr = r if i % 2 == 0 else r * .42
        (p.moveTo if i == 0 else p.lineTo)(x + math.cos(a) * rr, y + math.sin(a) * rr)
    p.close(); return p


def cargo_draw(c, shot, a, t):
    dur = float(a.get("dur", 4.5)); u = K(t, a["_t"], dur)
    if not (0 < u < 1): return
    hw = _vis_half(shot); d = int(a.get("dir", 1)); s = float(a.get("s", .42 if NARROW else .55)); y = float(a.get("y", 300))
    x = lerp(960 - d * (hw + 700 * s), 960 + d * (hw + 700 * s), u); yy = y - 60 * u
    off = a.get("_off"); lights = off is None or t < off
    c.save(); c.translate(x, yy); c.rotate(-3 * d); c.scale(s * d, s); cargo_shape(c, t, lights, a.get("color", '#8A948E')); c.restore()
    if off is not None and off <= t < off + .5:   # the moment it goes dark: a small ring where the beacon was
        g = K(t, off, .5); c.drawCircle(x - 40 * s * d, yy - 64 * s, (20 + 80 * g) * s, ink(4, '#FF5040', int(200 * (1 - g))))


# ================================================================== 4. the radar screen
def ins_radar(c, ins, t, t_in, shot):
    R = 290; rel = t - t_in; off = float(ins.get("off", 2.4)); per = float(ins.get("period", 2.0))
    rect(c, -340, -380, 340, 340, '#16181A', LW, r=18); rect(c, -340, -380, 340, -312, '#0E1012', 0, r=18)
    title = ins.get("title", "رادار"); label(c, title, 0, -330, fit_size(title, 40, 560), '#8AF0A0', align='center', skew=0)
    cy = 10; c.drawCircle(0, cy, R, fp('#06200E')); c.drawCircle(0, cy, R, ink(6, '#2A5A34'))
    for k in (1, 2, 3): c.drawCircle(0, cy, R * k / 4, ink(2, '#1E6A30', 160))
    c.drawLine(-R, cy, R, cy, ink(2, '#1E6A30', 140)); c.drawLine(0, cy - R, 0, cy + R, ink(2, '#1E6A30', 140))
    ang = (rel / per) * 2 * math.pi - math.pi / 2
    c.save(); c.clipPath(_circle(0, cy, R), doAntiAlias=True)
    for j in range(24):   # the sweep: a fading wedge behind the line
        a0 = ang - j * .045; p = skia.Path(); p.moveTo(0, cy); p.lineTo(math.cos(a0) * R, cy + math.sin(a0) * R); p.lineTo(math.cos(a0 - .05) * R, cy + math.sin(a0 - .05) * R); p.close()
        c.drawPath(p, fp('#40FF70', int(90 * (1 - j / 24))))
    c.drawLine(0, cy, math.cos(ang) * R, cy + math.sin(ang) * R, ink(4, '#9CFFB0'))
    def glow(bx, by, bright=1.0):
        ba = math.atan2(by - cy, bx); since = ((ang - ba) % (2 * math.pi)) / (2 * math.pi) * per
        a_ = max(0.0, 1 - since / per) * bright
        if a_ > .02: c.drawCircle(bx, by, 9, fp('#A0FFB8', int(255 * a_))); c.drawCircle(bx, by, 22, fp('#40FF70', int(90 * a_), blur=6))
    r = random.Random(3)
    for _ in range(6): glow(r.uniform(-.8, .8) * R * .8, cy + r.uniform(-.8, .8) * R * .8, .55)
    u = K(rel, 0, float(ins.get("dur", 4.5))); tx = lerp(-170, 150, u); ty = cy + lerp(150, -120, u)
    lost = rel >= off
    if not lost:
        glow(tx, ty, 1.0)
        lab = ins.get("label", "IL-76"); label(c, lab, tx + 26, ty - 18, 26, '#C8FFD4', skew=0)
    c.restore()
    if lost:   # where it vanished: a red ring and the words
        lx = lerp(-170, 150, K(off, 0, float(ins.get("dur", 4.5)))); ly = cy + lerp(150, -120, K(off, 0, float(ins.get("dur", 4.5))))
        k = rel - off; c.drawCircle(lx, ly, 26 + 8 * math.sin(k * 8), ink(5, '#FF4A3A', 230))
        if int(k * 3) % 2 == 0 or k > 1.5:
            txt = ins.get("lost", "اختفت الإشارة"); sz = fit_size(txt, 44, 600)
            rect(c, -text_w(txt, sz) / 2 - 24, 250, text_w(txt, sz) / 2 + 24, 250 + sz * 1.45, '#000000', 0, r=10)
            label(c, txt, 0, 250 + sz * 1.08, sz, '#FF5A4A', align='center', skew=0)


def _circle(x, y, r): p = skia.Path(); p.addCircle(x, y, r); return p


# ================================================================== 5. the prison: a corridor of steel doors, the great gate
def cellblock_layout(shot, o):
    hw = _vis_half(shot); n = int(o.get("doors", 3 if NARROW else 5)); span = 2 * hw * .9; step = span / n
    return [960 - span / 2 + step * (i + .5) for i in range(n)], min(step * .62, 260)


def cellblock_draw(c, shot, o, t):
    fl = _floor(shot); xs, dw = cellblock_layout(shot, o); dh = dw * 1.75
    c.drawRect(skia.Rect(-2000, -2000, W + 2000, fl), fp('#6E6C66'))                         # concrete wall
    for i in range(-10, 40): c.drawLine(i * 140, 0, i * 140, fl, ink(2, '#5E5C56'))
    c.drawRect(skia.Rect(-2000, fl, W + 2000, H + 2000), fp('#4A4844')); c.drawLine(-2000, fl, W + 2000, fl, ink(LW * .6))
    c.drawRect(skia.Rect(-2000, 0, W + 2000, 120), fp('#4E4C48'))
    for i in range(-4, 16): x = i * 300; c.drawCircle(x, 150, 16, fp('#F4E8B0', 200)); c.drawCircle(x, 150, 80, fp('#F4E8B0', 30, blur=20))   # caged bulbs
    for i, x in enumerate(xs):
        ot = o["_opens"][i]; u = ease(K(t, ot, .9)) if ot is not None else 0.0
        x0, x1, y0 = x - dw / 2, x + dw / 2, fl - dh
        rect(c, x0 - 16, y0 - 16, x1 + 16, fl, '#4A4A4E', LW * .7)                             # the frame
        c.drawRect(skia.Rect(x0, y0, x1, fl), fp('#0C0C0E'))                                     # the dark cell
        if u > 0 and o.get("light", True):
            c.drawRect(skia.Rect(x0, y0, x1, fl), fp('#FFF4D0', int(200 * u)))
            beam = skia.Path(); beam.moveTo(x0, fl); beam.lineTo(x1, fl); beam.lineTo(x1 + 160 * u, fl + 160); beam.lineTo(x0 - 160 * u, fl + 160); beam.close()
            c.drawPath(beam, fp('#FFF4D0', int(70 * u)))
        # the steel door swings open toward us (it narrows as it turns)
        wdoor = dw * (1 - .86 * u); dx0 = x0; dx1 = x0 + wdoor
        door = skia.Path(); door.moveTo(dx0, y0); door.lineTo(dx1, y0 - 18 * u); door.lineTo(dx1, fl + 18 * u); door.lineTo(dx0, fl); door.close()
        shape(c, door, shade('#5A5E62', 1 - .25 * u), LW * .7)
        if wdoor > 30:
            rect(c, dx0 + wdoor * .3, y0 + dh * .2, dx0 + wdoor * .7, y0 + dh * .28, '#2A2A2E', LW * .4, r=3)   # the slot
            for k in range(3): c.drawCircle(dx0 + wdoor * (.2 + k * .3), y0 + dh * .62, 6, fp('#3A3A3E'))
        if o.get("people", True) and ot is not None and t > ot + .6:   # someone steps out into the corridor
            g = K(t, ot + .6, 2.4); look = _prisoner(shot, i); s = dw / 300 * .7
            px = x + (g * dw * .9) * (1 if i % 2 == 0 else -1); py = fl - 4
            draw_char(c, px, py, s, look, face=(.4 if i % 2 == 0 else -.4), eyes='half' if g < .5 else 'dot', mouth='flat', brow=.25,
                      arms=('down', 'down'), legs=walk_legs((t - ot) * 7) if g < 1 else None, clock=t)


def _prisoner(shot, i):
    roles = ["detainee", "detainee_b"]; return make_look(SYRIA_ROLES[roles[i % 2]])


def gate_draw(c, shot, o, t):
    fl = _floor(shot); hw = _vis_half(shot); gw = min(hw * .82, 620); gh = gw * 1.25; x = 960
    ot = o["_open"]; u = ease(K(t, ot, float(o.get("dur", 1.6)))) if ot is not None else 0.0
    c.drawRect(skia.Rect(-2000, -2000, W + 2000, fl), fp('#5E5A52'))
    for r_ in range(16):
        for q in range(-8, 30): c.drawRect(skia.Rect(q * 160 + (r_ % 2) * 80, r_ * 70, q * 160 + (r_ % 2) * 80 + 156, r_ * 70 + 66), ink(2, '#4E4A44'))
    c.drawRect(skia.Rect(-2000, fl, W + 2000, H + 2000), fp('#3E3A34'))
    rect(c, x - gw - 40, fl - gh - 60, x + gw + 40, fl, '#3A3834', LW)                    # the arch frame
    c.drawRect(skia.Rect(x - gw, fl - gh, x + gw, fl), fp('#FFF6DA' if u > 0 else '#0A0A0A'))
    if u > 0 and o.get("light", True):
        p = skia.Path(); op = gw * u; p.moveTo(x - op, fl - gh); p.lineTo(x + op, fl - gh); p.lineTo(x + op * 2.4, H + 200); p.lineTo(x - op * 2.4, H + 200); p.close()
        c.drawPath(p, fp('#FFF6DA', int(110 * u))); c.drawCircle(x, fl - gh * .5, gw * 1.5, fp('#FFF6DA', int(60 * u), blur=60))
        n = int(o.get("crowd", 5))
        for i in range(n):   # silhouettes walking out of the light
            g = K(t, ot + .5 + i * .3, 2.6); s = (.42 + .22 * g) * (gw / 620)
            if g <= 0: continue
            px = x + (i - (n - 1) / 2) * gw * .32 * (1 + g * .3); py = fl - gh * .05 + 60 * g
            c.saveLayer(None, skia.Paint(ColorFilter=skia.ColorFilters.Blend(skia.Color(30, 26, 22), skia.BlendMode.kSrcIn)))
            draw_char(c, px, py, s, make_look(SYRIA_ROLES["detainee" if i % 2 else "detainee_b"]), arms=('down', 'down'), legs=walk_legs((t - ot) * 6 + i), clock=t)
            c.restore()
    for sg in (-1, 1):   # the two leaves swing outward (they get narrower as they turn)
        lw_ = gw * (1 - .9 * u); x0 = x + sg * gw; x1 = x0 - sg * lw_
        leaf = skia.Path(); leaf.moveTo(x0, fl - gh); leaf.lineTo(x1, fl - gh - 30 * u); leaf.lineTo(x1, fl + 30 * u); leaf.lineTo(x0, fl); leaf.close()
        shape(c, leaf, '#4A4C50', LW * .8)
        if lw_ > 40:
            for k in range(1, 6): c.drawLine(x0 - sg * lw_ * k / 6, fl - gh - 30 * u * k / 6, x0 - sg * lw_ * k / 6, fl + 30 * u * k / 6, ink(6, '#2E3034'))
            for k in range(3): yy = fl - gh + gh * (k + 1) / 4; c.drawLine(x0, yy, x1, yy, ink(10, '#2E3034'))
            for k in range(8): c.drawCircle(x0 - sg * lw_ * (k + .5) / 8, fl - gh * .5, 7, fp('#2A2A2E'))


# ================================================================== 6. city skylines
SKY_CITIES = ("aleppo", "hama", "damascus", "moscow", "sanaa", "saada", "aden")


def _sky_col(night, day, nightc): return nightc if night else day


def city_skyline(c, shot, o, t):
    city = o.get("city"); hw = _vis_half(shot); fl = _floor(shot); y = float(o.get("y", fl - 230)); s = float(o.get("s", .62 if NARROW else 1.0))
    night = bool(o.get("night", getattr(shot, "night", False))); ol = '#0E0E12' if night else INK
    x0, x1 = 960 - hw - 60, 960 + hw + 60
    from . import yemen as YE   # 4.26: Sanaa, Saada, Aden
    dict({"aleppo": _aleppo, "hama": _hama, "damascus": _damascus, "moscow": _moscow}, **YE.SKY_YEMEN)[city](c, shot, o, t, y, s, night, ol, x0, x1, hw)


def _roofs(c, x0, x1, y, s, night, ol, cols=('#D9C9A0', '#CDB990'), seed=3, hmin=50, hvar=60):
    r = random.Random(seed); x = x0
    while x < x1:
        w_ = r.uniform(60, 110) * s; h = (hmin + r.random() * hvar) * s
        rect(c, x, y - h, x + w_, y, '#1E1E24' if night else cols[int(x) % 2], LW * .3 * s, v=ol)
        if night and r.random() < .5: c.drawRect(skia.Rect(x + 12 * s, y - h * .6, x + 24 * s, y - h * .6 + 12 * s), fp('#E8B860', 190))
        x += w_ + 4 * s


def _aleppo(c, shot, o, t, y, s, night, ol, x0, x1, hw):
    cx = 960 + float(o.get("dx", 0)); ms = s * (1.0 if not NARROW else .9)
    mound = skia.Path(); mound.moveTo(cx - 520 * ms, y); mound.cubicTo(cx - 380 * ms, y - 40 * ms, cx - 330 * ms, y - 250 * ms, cx - 240 * ms, y - 260 * ms)
    mound.lineTo(cx + 240 * ms, y - 260 * ms); mound.cubicTo(cx + 330 * ms, y - 250 * ms, cx + 380 * ms, y - 40 * ms, cx + 520 * ms, y); mound.close()
    shape(c, mound, '#2A2620' if night else '#C8B080', LW * .5 * ms, v=ol)
    for k in range(6): c.drawLine(cx - 300 * ms + k * 120 * ms, y - 240 * ms, cx - 360 * ms + k * 140 * ms, y - 20 * ms, ink(3 * ms, '#3A3428' if night else '#A8925E', 140))
    wall = '#24242A' if night else '#B89A66'
    rect(c, cx - 250 * ms, y - 360 * ms, cx + 250 * ms, y - 255 * ms, wall, LW * .5 * ms, v=ol)                  # the walls on top
    for i in range(10): rect(c, cx - 245 * ms + i * 50 * ms, y - 382 * ms, cx - 220 * ms + i * 50 * ms, y - 360 * ms, wall, LW * .3 * ms, v=ol)
    for tx in (-250, -80, 90, 250): rect(c, cx + (tx - 30) * ms, y - 420 * ms, cx + (tx + 30) * ms, y - 255 * ms, shade(wall, .92), LW * .5 * ms, v=ol)
    mn = skia.Path(); mn.addRect(skia.Rect(cx + 150 * ms, y - 520 * ms, cx + 172 * ms, y - 360 * ms)); shape(c, mn, wall, LW * .4 * ms, v=ol)   # the minaret
    rect(c, cx - 470 * ms, y - 300 * ms, cx - 330 * ms, y - 160 * ms, shade(wall, .95), LW * .5 * ms, v=ol)      # the gate tower
    br = skia.Path(); br.moveTo(cx - 600 * ms, y - 60 * ms); br.lineTo(cx - 470 * ms, y - 200 * ms); br.lineTo(cx - 470 * ms, y - 170 * ms); br.lineTo(cx - 600 * ms, y - 30 * ms); br.close()
    shape(c, br, wall, LW * .4 * ms, v=ol)                                                                         # the bridge ramp
    for i in range(3): c.drawLine(cx - 580 * ms + i * 40 * ms, y - 50 * ms - i * 40 * ms, cx - 580 * ms + i * 40 * ms, y, ink(10 * ms, wall))
    _roofs(c, x0, cx - 560 * ms, y, s, night, ol, seed=5); _roofs(c, cx + 540 * ms, x1, y, s, night, ol, seed=9)


def _hama(c, shot, o, t, y, s, night, ol, x0, x1, hw):
    _roofs(c, x0, x1, y - 60 * s, s, night, ol, seed=11, hmin=40, hvar=50)
    wy = y + 40 * s; c.drawRect(skia.Rect(x0, wy - 10 * s, x1, wy + 220 * s), fp('#1A2A4A' if night else '#4E8AA8'))     # the Orontes
    for i in range(8): line(c, x0 + i * 170, wy + 40 * s + (i % 3) * 30 * s, x0 + i * 170 + 70, wy + 40 * s + (i % 3) * 30 * s, 3, '#9AC8DA' if not night else '#3A5A7A', 160)
    rot = t * float(o.get("turn", 25))
    for k, (dx, R) in enumerate(((-.5, 230), (.15, 170), (.62, 120))):
        cx = 960 + hw * dx; cy = wy - 30 * s; rr = R * s * (.78 if NARROW else 1.0)
        rect(c, cx - 60 * s, cy - 10 * s, cx + 60 * s, wy + 30 * s, '#2A2620' if night else '#B8A070', LW * .4 * s, v=ol)     # the stone pier
        wood = '#2A2420' if night else '#6A4A2A'
        c.drawCircle(cx, cy, rr, ink(14 * s, wood)); c.drawCircle(cx, cy, rr * .8, ink(6 * s, wood))
        for j in range(16):
            a = math.radians(rot * (1 if k % 2 == 0 else -1) + j * 22.5)
            c.drawLine(cx, cy, cx + math.cos(a) * rr, cy + math.sin(a) * rr, ink(5 * s, wood))
            bx, by = cx + math.cos(a) * rr, cy + math.sin(a) * rr; rect(c, bx - 12 * s, by - 9 * s, bx + 12 * s, by + 9 * s, wood, LW * .25 * s, v=ol)
        c.drawCircle(cx, cy, 22 * s, fp(wood)); c.drawCircle(cx, cy, 22 * s, ink(LW * .3 * s, ol))
        aq = skia.Path(); aq.moveTo(cx + rr * .1, cy - rr - 8 * s); aq.lineTo(cx + rr * 1.6, cy - rr - 8 * s); aq.lineTo(cx + rr * 1.6, cy - rr + 22 * s); aq.lineTo(cx + rr * .1, cy - rr + 22 * s); aq.close()
        shape(c, aq, '#2A2620' if night else '#C8B080', LW * .4 * s, v=ol)                                                     # the aqueduct it fills


def _damascus(c, shot, o, t, y, s, night, ol, x0, x1, hw):
    mt = skia.Path(); mt.moveTo(x0, y - 120 * s); r = random.Random(4)
    for i in range(14): mt.lineTo(lerp(x0, x1, i / 13), y - (300 + 90 * math.sin(i * 1.3) + r.uniform(0, 40)) * s)
    mt.lineTo(x1, y); mt.lineTo(x0, y); mt.close(); shape(c, mt, '#20222A' if night else '#A89478', LW * .4 * s, v=ol)          # Mount Qasioun
    if night:
        rr = random.Random(9)
        for _ in range(60): c.drawCircle(rr.uniform(x0, x1), y - rr.uniform(20, 240) * s, 3 * s, fp('#F4D27A', rr.randint(120, 230)))
    _roofs(c, x0, x1, y, s, night, ol, seed=21, hmin=40, hvar=70)
    cx = 960 + float(o.get("dx", 0)); wall = '#24242A' if night else '#D8CCAA'
    rect(c, cx - 300 * s, y - 120 * s, cx + 300 * s, y, wall, LW * .5 * s, v=ol)                              # the Umayyad Mosque
    for i in range(7): oval(c, cx - 270 * s + i * 80 * s, y - 100 * s, cx - 230 * s + i * 80 * s, y - 40 * s, '#2A2A30' if night else '#8A7A5A', LW * .25 * s, v=ol)
    d = skia.Path(); d.moveTo(cx - 80 * s, y - 120 * s); d.cubicTo(cx - 90 * s, y - 230 * s, cx + 90 * s, y - 230 * s, cx + 80 * s, y - 120 * s); d.close()
    shape(c, d, '#2A2A30' if night else '#4A6A5A', LW * .5 * s, v=ol)
    for mx, h in ((-280, 380), (280, 340), (0, 300)):   # three minarets
        rect(c, cx + (mx - 16) * s, y - h * s, cx + (mx + 16) * s, y - 120 * s, wall, LW * .4 * s, v=ol)
        rect(c, cx + (mx - 24) * s, y - (h - 60) * s, cx + (mx + 24) * s, y - (h - 74) * s, wall, LW * .35 * s, v=ol)
        cone = skia.Path(); cone.moveTo(cx + (mx - 16) * s, y - h * s); cone.lineTo(cx + mx * s, y - (h + 50) * s); cone.lineTo(cx + (mx + 16) * s, y - h * s); cone.close()
        shape(c, cone, '#2A2A30' if night else '#4A6A5A', LW * .35 * s, v=ol)


def _moscow(c, shot, o, t, y, s, night, ol, x0, x1, hw):
    red = '#5A1E1C' if night else '#B0362C'; dkr = shade(red, .8); cx = 960 + float(o.get("dx", 0))
    for i in range(int((x1 - x0) / (90 * s)) + 2):   # the Kremlin wall with its swallow-tail merlons
        x = x0 + i * 90 * s; rect(c, x, y - 120 * s, x + 90 * s, y, red, LW * .3 * s, v=ol)
        m = skia.Path(); m.moveTo(x + 20 * s, y - 120 * s); m.lineTo(x + 20 * s, y - 150 * s); m.lineTo(x + 40 * s, y - 138 * s); m.lineTo(x + 60 * s, y - 150 * s); m.lineTo(x + 60 * s, y - 120 * s); m.close()
        shape(c, m, red, LW * .25 * s, v=ol)
        if o.get("snow", True): c.drawRect(skia.Rect(x + 18 * s, y - 154 * s, x + 62 * s, y - 146 * s), fp('#F4F6FA'))
    tx = cx - 200 * s   # the Spasskaya tower
    rect(c, tx - 70 * s, y - 380 * s, tx + 70 * s, y - 100 * s, dkr, LW * .5 * s, v=ol); rect(c, tx - 54 * s, y - 520 * s, tx + 54 * s, y - 380 * s, red, LW * .45 * s, v=ol)
    c.drawCircle(tx, y - 450 * s, 34 * s, fp('#E8E0C8')); c.drawCircle(tx, y - 450 * s, 34 * s, ink(LW * .3 * s, ol)); c.drawLine(tx, y - 450 * s, tx + 18 * s, y - 462 * s, ink(4 * s, INK))
    sp_ = skia.Path(); sp_.moveTo(tx - 46 * s, y - 520 * s); sp_.lineTo(tx, y - 700 * s); sp_.lineTo(tx + 46 * s, y - 520 * s); sp_.close(); shape(c, sp_, '#2E5A3A' if not night else '#1E2A22', LW * .4 * s, v=ol)
    c.drawPath(_star5(tx, y - 730 * s, 30 * s), fp('#E02A22')); c.drawCircle(tx, y - 730 * s, 50 * s, fp('#FF4030', 60, blur=12 * s))
    bx = cx + 250 * s   # Saint Basil's onion domes
    rect(c, bx - 190 * s, y - 220 * s, bx + 190 * s, y - 100 * s, '#C8A87A' if not night else '#2A2622', LW * .4 * s, v=ol)
    for k, (dx, h, rr, col) in enumerate(((-130, 330, 55, '#2E7A4A'), (-45, 400, 62, '#C8262E'), (45, 480, 70, '#E8C24A'), (130, 360, 58, '#2E5AA8'), (0, 560, 46, '#2E7A4A'))):
        x = bx + dx * s; rect(c, x - rr * .55 * s, y - (h - 40) * s, x + rr * .55 * s, y - 210 * s, '#D8C8A0' if not night else '#2A2622', LW * .35 * s, v=ol)
        on = skia.Path(); on.moveTo(x, y - (h + rr * 1.5) * s); on.cubicTo(x + rr * 1.2 * s, y - (h + rr * .4) * s, x + rr * 1.1 * s, y - (h - rr * .6) * s, x, y - (h - 40) * s)
        on.cubicTo(x - rr * 1.1 * s, y - (h - rr * .6) * s, x - rr * 1.2 * s, y - (h + rr * .4) * s, x, y - (h + rr * 1.5) * s); on.close()
        shape(c, on, col if not night else shade(col, .45), LW * .4 * s, v=ol)
        for j in range(3): c.drawLine(x - rr * .9 * s, y - (h - j * 20) * s, x + rr * .9 * s, y - (h - 20 - j * 20) * s, ink(5 * s, '#FFFFFF', 90))
    if o.get("snow", True):
        c.drawRect(skia.Rect(x0, y - 6 * s, x1, y + 10 * s), fp('#F4F6FA'))


# ================================================================== 7. "day N of 12" under the calendar
def _day_of(dt, start):
    import datetime as _d
    try:
        a = _d.date(*[int(x) for x in str(start).split("-")[:3]])
        b = _d.date(*[int(x) for x in dt]) if isinstance(dt, (tuple, list)) else _d.date(*[int(x) for x in str(dt).split("-")[:3]])
    except Exception: return None
    return (b - a).days + 1


def day_chip(shot, c, t, dt, x0, y_top, w, ar=True):
    """Draw "اليوم 4 من 12" under the calendar page when the story has "day_count". -> the height used."""
    dc = (shot.tl.story or {}).get("day_count")
    if not dc or not dt: return 0
    n = _day_of(dt, dc.get("from")); tot = int(dc.get("days", 12))
    if n is None or n < 1 or n > tot: return 0
    lab = dc.get("label", "اليوم" if ar else "DAY"); txt = f"{lab} {n} من {tot}" if ar else f"{lab} {n} / {tot}"
    sz = w * .2; tw = text_w(txt, sz) + 26; ww = max(w, tw); h = sz * 1.55
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x0, y_top, x0 + ww, y_top + h), 8, 8), fp('#B0262E', 235))
    k = n / tot; c.drawRect(skia.Rect(x0 + 6, y_top + h - 7, x0 + 6 + (ww - 12) * k, y_top + h - 3), fp('#FFD27A'))
    label(c, txt, x0 + ww / 2, y_top + sz * 1.1, sz, '#FFFFFF', align='center', skew=0); return h + 8


# ================================================================== 8. the verdict in absentia
def verdict_draw(c, shot, o, t):
    fl = _floor(shot); hw = _vis_half(shot); s = float(o.get("s", .7 if NARROW else .85)); x = float(o.get("x", 960))
    if o.get("cage", True):   # the empty dock
        w = 200 * s; top = fl - 680 * s
        rect(c, x - w, fl - 240 * s, x + w, fl + 6, '#2A2A30', LW * .6, r=6)
        for i in range(9):
            bx = x - w + i * (2 * w) / 8; c.drawLine(bx, top, bx, fl - 240 * s, ink(12 * s + 2, '#1A1A1E')); c.drawLine(bx - 2, top, bx - 2, fl - 240 * s, ink(4 * s + 1, '#8A8A92'))
        c.drawLine(x - w - 8, top, x + w + 8, top, ink(18 * s + 2, '#1A1A1E'))
        c.drawLine(x - w - 8, top + (fl - 240 * s - top) * .45, x + w + 8, top + (fl - 240 * s - top) * .45, ink(10 * s + 2, '#2A2A30'))
    look = _look(shot, o.get("portrait"), "assad")   # his framed photo on the wall above
    px, py, pw, ph = x, fl - 880 * s, 150 * s, 185 * s
    rect(c, px - pw - 14 * s, py - ph - 14 * s, px + pw + 14 * s, py + ph + 14 * s, '#6A4A26', LW * .7, r=6)
    c.save(); c.clipRect(skia.Rect(px - pw, py - ph, px + pw, py + ph)); c.drawRect(skia.Rect(px - pw, py - ph, px + pw, py + ph), fp('#C8C2B4'))
    ps = .95 * s; draw_char(c, px, py - 30 * s + 419 * ps, ps, look, face=0, eyes='dot', mouth='flat', brow=-.1)
    c.restore()
    st = o.get("stamp"); sa = o.get("_stamp")
    if st and sa is not None and t >= sa:
        k = K(t, sa, .25); sc = lerp(1.8, 1.0, ease_out(k)); sz = fit_size(st, 64, 2 * hw * .8)
        c.save(); c.translate(960, fl - 520 * s); c.rotate(-12); c.scale(sc, sc)
        tw = text_w(st, sz); col = '#C8262E'
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-tw / 2 - 30, -sz * 1.1, tw / 2 + 30, sz * .55), 10, 10), ink(8, col, int(230 * k)))
        label(c, st, 0, 0, sz, col, align='center', skew=0, alpha=k); c.restore()


# ================================================================== hooks
def setup(shot):
    sp_ = shot.spec
    def on(k):
        v = sp_.get(k); return {} if v is True or v == {} else (v if v else None)
    o = on("shelling")
    shot.shelling = dict(o, _t=shot.cue(o.get("at"), 0.0), _t1=shot.cue(o.get("until"), 1.0)) if o is not None else None
    if shot.shelling is not None:
        shot.shelling["_plan"] = shelling_plan(shot, shot.shelling)
        for (ti, _, _) in shot.shelling["_plan"]:
            shot.events.append(("shell", max(shot.t0, ti - 1.0)))
            if hasattr(shot, "shakes"): shot.shakes.append(ti)
    for a in getattr(shot, "aircraft_", []) or []:
        if a.get("type") == "cargo":
            a["_off"] = shot.cue(a["lights_off_at"]) if a.get("lights_off_at") is not None else None
            shot.events.append(("cargo", a["_t"]))
    o = on("cellblock"); shot.cellblock = dict(o) if o is not None else None
    if shot.cellblock is not None:
        cb = shot.cellblock; xs, _ = cellblock_layout(shot, cb); t0 = shot.cue(cb.get("open_at"), .2) if cb.get("open_at") is not None else None
        cb["_opens"] = [(t0 + i * float(cb.get("gap", .5))) if t0 is not None else None for i in range(len(xs))]
        shot.events += [("steel_door", tt - .1) for tt in cb["_opens"] if tt is not None]
    o = on("prison_gate"); shot.prison_gate = dict(o) if o is not None else None
    if shot.prison_gate is not None:
        g = shot.prison_gate; g["_open"] = shot.cue(g.get("open_at"), .25) if g.get("open_at", True) is not None else None
        if g["_open"] is not None: shot.events += [("steel_door", g["_open"] - .2), ("cheer", g["_open"] + 1.0)]
    o = on("verdict"); shot.verdict = dict(o) if o is not None else None
    if shot.verdict is not None:
        v = shot.verdict; v["_stamp"] = shot.cue(v.get("stamp_at"), .55) if v.get("stamp") else None
        if v["_stamp"] is not None: shot.events += [("gavel", v["_stamp"] - .3), ("thud", v["_stamp"])]
    for i in getattr(shot, "inserts", []):
        if i.get("type") == "radar":
            per = float(i.get("period", 2.0)); dur = float(i.get("dur", 4.5))
            shot.events += [("radar", i["_t"] + .1 + k * per) for k in range(max(1, int(dur / per) + 1))] + [("error", i["_t"] + float(i.get("off", 2.4)))]
    sk = getattr(shot, "skyline", None)
    if sk is not None and sk.get("city") in SKY_CITIES: shot.city_sky = sk; shot.skyline = None
    else: shot.city_sky = None
    if shot.city_sky is not None and shot.city_sky.get("city") == "moscow" and shot.city_sky.get("snow", True) and not getattr(shot, "weather", None):
        shot.weather = "snow"
    from . import syria2 as SY2; SY2.setup(shot)   # 4.24


def draw_pre(shot, c, t):
    from . import syria2 as SY2; SY2.draw_pre(shot, c, t)
    if getattr(shot, "cellblock", None) is not None: cellblock_draw(c, shot, shot.cellblock, t)
    if getattr(shot, "prison_gate", None) is not None: gate_draw(c, shot, shot.prison_gate, t)
    if getattr(shot, "city_sky", None) is not None: city_skyline(c, shot, shot.city_sky, t)
    if getattr(shot, "shelling", None) is not None: shelling_draw(c, shot, shot.shelling, t)


def draw_post(shot, c, t):
    if getattr(shot, "verdict", None) is not None: verdict_draw(c, shot, shot.verdict, t)
    from . import syria2 as SY2; SY2.draw_post(shot, c, t)


def _register():
    from . import epic as EP
    EP._ins_radar = ins_radar
    _register_roles(); _register_vehicles()


_register()
from . import syria2 as _SY2  # noqa: E402,F401  (4.24: more roles, registered before the cast is built)
