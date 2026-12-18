"""Epic kit, part 2 (PRO 4.18): a real embrace, a sword duel, a horseback pursuit, the pledge (bay'a) crowd, sensitive moments told
without showing them (silhouette / blackout), the sea crossing, and its open-sea set. Hooked from epic.setup / draw_pre / draw_post / screen.

Shot keys:
  "meet":   (epic.py) now ends in an embrace: bodies close, the front one's arm round the other; a child is lifted up.
  "duel":   {"a": "abd", "b": "enemy", "at": cue, "until": cue, "winner": "a"|"b"|null, "a_shield": true, "b_shield": true}
  "pursuit":{"hero": "abd", "riders": 3, "faction": "abbasid", "dir": 1, "speed": 1.0, "gain": 0.0}   the hero gallops, riders chase him; the ground runs past
  "pledge": {"at": cue, "rows": 3, "per_row": 7, "faction": "umayyad", "hands": "right"}   rows of seated men seen from behind raise their hands at the cue
  "veil":   {"type": "silhouette", "sky": "#8E2B22"}  |  {"type": "blackout", "at": cue, "dur": 2.5, "text": "..."}   tell a hard moment without showing it
  "approach": {"faction": "abbasid", "riders": 7, "side": "right", "at": cue, "until": cue, "s": .3, "horizon": y, "near": y, "x": 1300}
            riders with black banners appear small on the horizon and grow as they come closer, under a cloud of dust (drawn behind the actors)
  "voyage": {"boat": true, "storm": false, "x": 960, "s": 2.6, "rock": 1.0}   a boat on the open sea; actors stand on its deck and rock with it
Set:  "open_sea" (time day | dusk | dawn | night | storm)."""
import math
from functools import lru_cache
import skia
from .kit import (fp, sp, ink, shape, rect, circ, oval, poly, line, label, linear, radial, fit_size, text_w, shade, lerp, K, ease, ease_out, back,
                  W, H, LW, INK, GOLD, NARROW, VW, FPS, make_look, draw_char, walk_legs, ARM, POSES)

# ------------------------------------------------------------------ 1. the embrace: arms that reach round the other body
ARM.setdefault('wrap', ((-140, -300), (-262, -276), False))      # reaches sideways across the partner's back (hand hidden behind him)
ARM.setdefault('wrap_lo', ((-130, -262), (-236, -236), False))
ARM.setdefault('lift', ((-120, -250), (-150, -320), False))       # both arms under a lifted child
ARM.setdefault('pledge', ((-170, -440), (-210, -660), True))      # a hand raised high above the head (seen from behind too)
POSES.setdefault('embrace_l', ('hug', 'wrap'))   # standing on the left, facing right: the right arm goes round the partner
POSES.setdefault('embrace_r', ('wrap', 'hug'))
POSES.setdefault('embrace_lift_l', ('lift', 'wrap_lo'))
POSES.setdefault('embrace_lift_r', ('wrap_lo', 'lift'))


def embrace(shot, A, B, tm, t, mid, emotion):
    """Called by epic.meet_ov once they have met: close the gap, arms round, lift a child; the bigger one is drawn in front."""
    _h = lambda a_: (getattr(a_, 'look', None) or {}).get('h', 1.0); ha = _h(A) * A.s; hb = _h(B) * B.s
    child = min(ha, hb) < .75 * max(ha, hb); big, small = (A, B) if ha >= hb else (B, A)
    u = ease(K(t, tm, .45)); gap = lerp(88 * max(A.s, B.s) + 18, 62 * max(A.s, B.s), u)
    for act, sgn in ((A, -1), (B, 1)):
        ov = act.ov or {}; x = mid + sgn * gap; ov.update(x=x, walking=False, face=-sgn * .55, tb=tm, prev_pose="idle", emotion=emotion, noidle=True)
        left = sgn < 0
        if child and act is small:
            ov.update(pose="embrace_l" if left else "embrace_r", y=act.y - 150 * big.s * u * _h(big))
        elif child: ov.update(pose="embrace_lift_l" if left else "embrace_lift_r")
        else: ov.update(pose="embrace_l" if left else "embrace_r")
        act.ov = ov
    # the bigger (or the left) one in front: shots draw actors sorted by y (stable), so move him last
    front = big if child else A
    if shot.actors and shot.actors[-1] is not front: shot.actors.remove(front); shot.actors.append(front)


# ------------------------------------------------------------------ 2. sword duel
def duel_ov(shot, d, t):
    acts = {a.d["id"]: a for a in shot.actors}; A, B = acts.get(d.get("a")), acts.get(d.get("b"))
    if not A or not B: return
    t0, t1 = d["_t"], d["_t1"]; per = float(d.get("beat", .9))
    if t < t0:
        for act, o in ((A, B), (B, A)): act.ov = dict(x=act.x, face=.6 if o.x > act.x else -.6, look=_armed(act, d, o), noidle=False)
        return
    n = int((min(t, t1) - t0) / per); ph = ((min(t, t1) - t0) % per) / per; atk = A if n % 2 == 0 else B; dfn = B if atk is A else A
    for act in (A, B):
        o = B if act is A else A; dr = 1 if o.x > act.x else -1; fwd = 'point'; up = 'up'
        if act is atk:
            k = ease(min(1, ph / .35)) if ph < .35 else 1 - ease((ph - .35) / .65) * .6    # wind up (up) -> strike (point) -> back
            arm = ('lerp', up, fwd, k)
            lunge = dr * 34 * math.sin(math.pi * min(1, ph / .5))
        else:
            arm = ('lerp', 'down', up, min(1, ph / .25) if ph < .7 else 1 - (ph - .7) / .3)   # the parry: blade up to meet it
            lunge = -dr * 14 * math.sin(math.pi * min(1, max(0, ph - .25) / .5))
        arms = ('down', arm) if dr > 0 else (arm, 'down')
        ov = dict(x=act.x + lunge, face=.85 * dr, look=_armed(act, d, o), noidle=True, arms=arms, emotion="angry")
        act.ov = ov
    w = d.get("winner")
    if w in ("a", "b") and t >= t1:
        loser = B if w == "a" else A; winner_ = A if w == "a" else B
        loser.ov = dict(loser.ov, pose="fall", prev_pose="idle", tb=t1, arms=None); winner_.ov = dict(winner_.ov, arms=None, pose="celebrate", prev_pose="idle", tb=t1 + .5, emotion="determined")


def _armed(act, d, o):
    """Sword in the hand toward the opponent, shield on the other arm (item = right hand, item_l = left hand)."""
    dr = 1 if o.x > act.x else -1; key = "a_shield" if act.d["id"] == d.get("a") else "b_shield"; sh = d.get(key, True)
    return dict(item="sword", item_l="shield" if sh else None) if dr > 0 else dict(item_l="sword", item="shield" if sh else None)


def duel_sparks(c, shot, d, t):
    acts = {a.d["id"]: a for a in shot.actors}; A, B = acts.get(d.get("a")), acts.get(d.get("b"))
    if not A or not B or not (d["_t"] <= t <= d["_t1"] + .2): return
    per = float(d.get("beat", .9)); ph = ((t - d["_t"]) % per) / per
    if not (.3 < ph < .55): return
    k = 1 - (ph - .3) / .25; mx = ((A.ov or {}).get("x", A.x) + (B.ov or {}).get("x", B.x)) / 2; my = A.y - 360 * A.s
    for i in range(10):
        a = i * 2.4 + t * 3; r = (20 + 90 * (1 - k)) * A.s
        x2, y2 = mx + math.cos(a) * r, my + math.sin(a) * r * .8; c.drawLine(mx + math.cos(a) * r * .4, my + math.sin(a) * r * .32, x2, y2, ink(5 * A.s, '#FFE08A', int(255 * k)))
    c.drawCircle(mx, my, 40 * A.s * k, fp('#FFFFFF', int(200 * k), blur=10))


def duel_events(shot, d):
    per = float(d.get("beat", .9)); n = int((d["_t1"] - d["_t"]) / per) + 1
    for i in range(n): shot.events.append(("clash" if i % 2 == 0 else "sword", d["_t"] + i * per + .38 * per))
    if d.get("winner") in ("a", "b"): shot.events += [("fall_thud", d["_t1"] + .6), ("cheer", d["_t1"] + .9)]


# ------------------------------------------------------------------ 3. horseback pursuit
def pursuit_ov(shot, p, t):
    acts = {a.d["id"]: a for a in shot.actors}; hero = acts.get(p.get("hero"))
    if not hero: return
    d = int(p.get("dir", 1)); hx = 960 + d * (150 if NARROW else 360)   # the hero runs ahead of the centre so his pursuers fit behind him
    hero.ov = dict(x=hx + math.sin(t * 1.3) * 16, walking=True, face=float(d), noidle=True)


def pursuit_pre(c, shot, p, t):
    """The ground runs past (stones, tufts and streaks at the floor line), so riders galloping in place travel."""
    d = int(p.get("dir", 1)); v = 900 * float(p.get("speed", 1.0)); fl = (shot.info or {}).get("floor") or 1010
    span = 2600; x_ = lambda base, k: ((base - t * v * k * d) % span) - 340
    for i in range(14):
        x = x_(i * 197, .6); c.drawLine(x, fl + 8 + (i % 3) * 22, x + 160, fl + 8 + (i % 3) * 22, ink(4, '#000000', 40))
    for i in range(7):
        x = x_(i * 377 + 90, .8); c.drawOval(skia.Rect(x - 34, fl - 16, x + 34, fl + 10), fp('#8A7A62')); c.drawOval(skia.Rect(x - 34, fl - 16, x + 34, fl + 10), ink(4, INK))


def pursuit_riders(c, shot, p, t):
    from . import epic as EP
    acts = {a.d["id"]: a for a in shot.actors}; hero = acts.get(p.get("hero"))
    if not hero: return
    d = int(p.get("dir", 1)); n = int(p.get("riders", 3)); hx = (hero.ov or {}).get("x", hero.x); s = hero.s
    gain = float(p.get("gain", 0.0)); u = K(t, shot.t0, shot.t1 - shot.t0)
    fac = p.get("faction", "abbasid"); fkey = EP.FACTION_AR.get(fac, str(fac).lower())
    for i in reversed(range(n)):
        back_ = ((330 + i * 190) if NARROW else (440 + i * 260) - gain * 260 * u) * s; x = hx - d * back_ + math.sin(t * 1.7 + i * 2) * 30 * s
        y = hero.y - (i % 2) * 34 * s; fr = int(((t * 9 / (2 * math.pi)) * 8 + i * 3) % 8)
        img = EP._sprite("rider", fkey, tuple(sorted({"item": "spear" if i % 2 else "sword"}.items())), fr, d)
        EP.dust(c, x - d * 100 * s, y, d, t + i * .41, s * 1.2, n=5, a=110); EP._stamp(c, img, x, y, .5 * s * (1 - .06 * (i % 2)))


def pursuit_post(c, shot, p, t):
    """Fast tufts of grass in the foreground (parallax), and speed streaks in the air."""
    d = int(p.get("dir", 1)); v = 900 * float(p.get("speed", 1.0)) * 1.6; span = 2600; fl = (shot.info or {}).get("floor") or 1010
    for i in range(5):
        x = ((i * 523 - t * v * d) % span) - 340
        for j in range(5): c.drawLine(x + j * 9, fl + 70, x + j * 9 - 14 + j * 7, fl + 20 - (j % 2) * 18, ink(6, '#5E6B2E'))
    for i in range(6):
        x = ((i * 431 - t * v * 1.4 * d) % span) - 340; y = 420 + (i * 97) % 380
        c.drawLine(x, y, x + 220 * d, y, ink(3, '#FFFFFF', 70))


# ------------------------------------------------------------------ 3b. the approach: banners on the horizon, coming closer
def approach_draw(c, shot, a, t):
    from . import epic as EP
    fac = a.get("faction", "abbasid"); fkey = EP.FACTION_AR.get(fac, str(fac).lower()); fc = EP.faction(fkey)
    flag_col = fc["banner"] if fc else "#141416"; key = fkey if fkey in EP.FACTIONS else flag_col
    side = -1 if str(a.get("side", "right")) == "left" else 1; d = -side      # they ride toward the centre
    fl = (shot.info or {}).get("floor") or 1010; hz = float(a.get("horizon", fl - 230)); vh = EP._vis_half(shot)
    u = ease(K(t, a["_t"], max(.5, a["_t1"] - a["_t"])))
    s = .09 + (float(a.get("s", .3)) - .09) * u
    gx = float(a.get("x", 960 + side * vh * .8)); x0 = gx + side * vh * .25 * (1 - u)
    y0 = hz + (float(a.get("near", fl - 110)) - hz) * u
    n = int(a.get("riders", 7)); rows = 2 if n > 4 else 1
    EP.dust(c, x0 + side * 120 * s * 2, y0, d, t, s * 3.2, n=9, a=int(120 + 60 * u))
    for i in sorted(range(n), key=lambda i: (i % rows) == 0):
        r = i % rows; col = i // rows
        x = x0 + side * (col * 150 - (n // rows) * 75) * s + d * r * 60 * s + math.sin(t * 2.1 + i) * 8 * s
        y = y0 - (rows - 1 - r) * 70 * s
        fr = int(((t * 9 / (2 * math.pi)) * 8 + i * 3) % 8)
        k_ = s * (1 - .1 * (rows - 1 - r))
        img = EP._sprite("rider", key, (("item", "spear"),), fr, d)
        EP._stamp(c, img, x, y, k_)
        if i % 2 == 0: _pole_banner(c, x + d * 40 * k_, y - 330 * k_, k_, flag_col, d, t + i * .7)
    EP.dust(c, x0, y0 + 6, d, t + .3, s * 2.2, n=6, a=int(90 + 60 * u))


def _pole_banner(c, x, y, k, col, d, t):
    """A tall war banner held up by a rider: pole from (x, y) upward, the cloth streaming back (away from d)."""
    hgt = 980 * k; top = y - hgt
    c.drawLine(x, y, x, top, ink(max(3, 16 * k), INK)); c.drawLine(x, y, x, top, ink(max(1.5, 8 * k), '#8A6A44'))
    fw, fh = 420 * k, 260 * k; n = 12; amp = 26 * k; b = -d
    pt = [(x + b * fw * i / n, top + 8 * k + math.sin(t * 6 - i * .6) * amp * i / n) for i in range(n + 1)]
    pb = [(x + b * fw * i / n * .94, top + 8 * k + fh + math.sin(t * 6 - i * .6 + .4) * amp * i / n) for i in range(n + 1)]
    p = skia.Path(); p.moveTo(*pt[0])
    for q in pt[1:]: p.lineTo(*q)
    for q in reversed(pb): p.lineTo(*q)
    p.close(); shape(c, p, col, LW * .7 * k * 2)
    circ(c, x, top - 6 * k, 11 * k, GOLD, LW * .5 * k * 2)


# ------------------------------------------------------------------ 4. the pledge (bay'a): a seated crowd seen from behind
PLEDGE_LOOKS = [dict(outfit="robe", color="#EDE8DA", hat="turban", hat_col="#FFFFFF"), dict(outfit="thobe", color="#D8CFB8", hat="turban", hat_col="#E8E0CC"),
                dict(outfit="robe", color="#B8A888", hat="turban", hat_col="#F4EEE0"), dict(outfit="thobe", color="#E8E2D2", hat="kufi", hat_col="#FFFFFF"),
                dict(outfit="robe", color="#8A6A4A", hat="turban", hat_col="#D8CCB4")]


@lru_cache(maxsize=64)
def _seated(v, k):
    """A seated man seen from behind, hand raised by k (0, .5, 1), drawn at .5 into an image."""
    from .kit_pro import sit_legs
    look = make_look(dict(PLEDGE_LOOKS[v % len(PLEDGE_LOOKS)], skin=("tan", "brown", "light")[v % 3], beard=True))
    sc = .5; w, h = 520, 620; surf = skia.Surface(w, h); c = surf.getCanvas(); c.clear(skia.ColorTRANSPARENT); gx, gy = w / 2, h - 30
    arm = 'down' if k <= 0 else 'pledge' if k >= 1 else ('lerp', 'down', 'pledge', k)
    draw_char(c, gx, gy, sc, look, face=0, arms=('down', arm), legs=sit_legs(0, 40), hipdrop=96, bob=-96, rear=True, eyes='dot', mouth='flat')
    return surf.makeImageSnapshot(), gx, gy, sc


def pledge_draw(c, shot, p, t):
    from . import epic as EP
    rows = int(p.get("rows", 3)); per = int(p.get("per_row", 5 if NARROW else 7)); ta = p["_t"]; hw = EP._vis_half(shot)
    for r in reversed(range(rows)):     # far rows first
        y = 1060 - (rows - 1 - r) * 0 - r * 58; s = .74 - r * .1; n = per + r
        for i in range(n):
            x = 960 - hw + (2 * hw) * (i + .5 + (.5 if r % 2 else 0)) / (n + .5)
            k = ease(K(t, ta + (i * .07 + r * .12), .45)) if p.get("hands", "right") else 0.0
            kk = 0 if k < .25 else .5 if k < .75 else 1
            EP._stamp(c, _seated(i * 3 + r * 7, kk), x, y + 120 * s, s)


# ------------------------------------------------------------------ 5. sensitive moments: silhouette / blackout
def silhouette_on(shot):
    v = getattr(shot, "veil", None); return bool(v and v.get("type") == "silhouette")


def silhouette_sky(c, shot, v, t):
    sky = v.get("sky", "#8E2B22")
    c.drawRect(skia.Rect(-2000, -2000, W + 2000, H + 2000), sp(linear(0, 0, 0, H, [skia.Color4f.FromColor(skia.Color(*_rgb(shade(sky, 1.35)), 255)).toColor(), skia.Color(*_rgb(sky), 255), skia.Color(*_rgb(shade(sky, .45)), 255)], [0, .62, 1])))
    sun = v.get("sun", True)
    if sun: c.drawCircle(960, 640, 210, fp('#FFD28A', 170, blur=30)); c.drawCircle(960, 640, 150, fp('#FFE2A8', 230))
    fl = (shot.info or {}).get("floor") or 1010
    c.drawRect(skia.Rect(-2000, fl - 6, W + 2000, H + 2000), fp('#120A08'))


def _rgb(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def silhouette_paint():
    p = skia.Paint(); p.setColorFilter(skia.ColorFilters.Blend(skia.Color(18, 10, 8), skia.BlendMode.kSrcIn)); return p


def blackout(shot, c, t):
    v = getattr(shot, "veil", None)
    if not v or v.get("type") != "blackout": return
    ta = v["_t"]; dur = float(v.get("dur", 2.5)); k = min(ease(K(t, ta, .35)), 1 - ease(K(t, ta + dur - .45, .45)))
    if k <= 0: return
    w = VW if NARROW else W; c.drawRect(skia.Rect(-10, -10, w + 10, H + 10), fp('#000000', int(255 * k)))
    if v.get("text"):
        tk = min(ease(K(t, ta + .4, .5)), 1 - ease(K(t, ta + dur - .6, .4)))
        label(c, v["text"], w / 2, H / 2 + 16, fit_size(v["text"], 52 if NARROW else 60, w - 80), '#E8DCC0', align='center', skew=0, alpha=max(0, tk))


# ------------------------------------------------------------------ 6. the sea crossing
def set_open_sea(c, o):
    """Open sea to the horizon: sky by time (storm = dark low clouds), far swell lines; actors stand on a boat (voyage)."""
    tm = o.get("time", "day")
    skies = dict(day=('#7FB6E2', '#CFE6F4'), dusk=('#3E3A6A', '#E89A6A'), dawn=('#6A8AB8', '#F4C99A'), night=('#0B1430', '#26365E'), storm=('#2E3440', '#5A6270'))
    seas = dict(day=('#2E6FA6', '#164A78'), dusk=('#3A4E78', '#1E2A48'), dawn=('#4A78A8', '#24456E'), night=('#0E1E3A', '#060E20'), storm=('#2E4652', '#16242C'))
    a, b = skies.get(tm, skies["day"]); sa, sb = seas.get(tm, seas["day"]); hz = 600
    c.drawRect(skia.Rect(-900, -700, W + 900, hz), sp(linear(0, -700, 0, hz, [skia.Color(*_rgb(a)), skia.Color(*_rgb(b))])))
    if tm == "storm":
        for i in range(9):
            x = -600 + i * 380; c.drawOval(skia.Rect(x - 260, 40 + (i % 3) * 60, x + 260, 260 + (i % 3) * 60), fp('#3A404C', 230))
    elif tm in ("day", "dawn", "dusk"):
        sx, sy = (1420, 300) if tm == "day" else (520, 540); c.drawCircle(sx, sy, 90, fp('#FFF0C0' if tm == "day" else '#FFC27A', 230))
    else:
        c.drawCircle(1400, 220, 60, fp('#F4F0E0', 230))
    c.drawRect(skia.Rect(-900, hz, W + 900, H + 700), sp(linear(0, hz, 0, H + 200, [skia.Color(*_rgb(sa)), skia.Color(*_rgb(sb))])))
    for i in range(16):
        y = hz + 12 + i * i * 2.4; c.drawLine(-900, y, W + 900, y, ink(2 + i * .2, '#FFFFFF', 30 if tm != "night" else 16))
    return dict(floor=1010, ambient=None if tm not in ("night", "storm") else ('#1A2440' if tm == "night" else '#3A4250'), lights=[], bulbs=[], horizon=hz)


def voyage_y(v, t):
    """Deck height and roll (degrees) at time t: swell + (storm) pitching."""
    st = v.get("storm"); r = float(v.get("rock", 1.0)) * (2.2 if st else 1.0)
    return 930 + math.sin(t * 1.3) * 14 * r, math.sin(t * 1.05 + .6) * 3.2 * r


def _vs(v): return float(v.get("s", 2.6))


def voyage_ov(shot, v, t):
    dy, rot = voyage_y(v, t); x0 = v.get("x", 960)
    for a in shot.actors:
        if a.d.get("aboard", True) is False: continue
        off = (a.x - x0); y = dy - 40 * _vs(v) + off * math.tan(math.radians(rot))
        a.ov = dict(a.ov or {}, y=y)


def voyage_pre(c, shot, v, t):
    """Back swells, then the boat."""
    from .journey import _boat
    st = v.get("storm"); x0 = v.get("x", 960); s = _vs(v); dy, rot = voyage_y(v, t)
    for j in range(3):
        _waves(c, t * (1.0 + j * .3) + j, 760 + j * 60, 40 + j * 10 + (40 if st else 0), '#1E5A8A' if not st else '#2A3E48', 150)
    if v.get("boat", True):
        c.save(); c.translate(x0, dy); c.rotate(rot); _boat(c, s, v.get("sail", True), v.get("color", '#7A5432'), 1 if v.get("dir", 1) > 0 else -1); c.restore()


def voyage_post(c, shot, v, t):
    st = v.get("storm")
    for j in range(2):
        _waves(c, t * (1.6 + j * .4) + 3 + j, 990 + j * 50, 50 + j * 16 + (50 if st else 0), '#2266A0' if not st else '#30444E', 235)
    if st:   # lightning
        ph = (t + 1.3) % 4.7
        if ph < .18: c.drawRect(skia.Rect(-900, -700, W + 900, H + 700), fp('#FFFFFF', int(150 * (1 - ph / .18))))


def _waves(c, t, y, amp, col, a):
    p = skia.Path(); p.moveTo(-900, H + 700); n = 48
    for i in range(n + 1):
        x = -900 + (W + 1800) * i / n; p.lineTo(x, y + math.sin(i * .9 + t * 1.6) * amp * .5 + math.sin(i * .37 - t) * amp * .3)
    p.lineTo(W + 900, H + 700); p.close(); c.drawPath(p, fp(col, a))
    for i in range(0, n, 3):   # white crests
        x = -900 + (W + 1800) * i / n; yy = y + math.sin(i * .9 + t * 1.6) * amp * .5 + math.sin(i * .37 - t) * amp * .3
        c.drawLine(x - 30, yy, x + 30, yy - 4, ink(5, '#FFFFFF', int(a * .55)))


def _register():
    from . import sets as _S, scenes_modern as _SM
    _S.SETS["open_sea"] = set_open_sea; _SM.FLOORS["open_sea"] = 1010; _SM.DEFAULT_TIME["open_sea"] = "day"


_register()


# ------------------------------------------------------------------ hooks (called from epic.py)
def setup(shot):
    sp_ = shot.spec
    d = sp_.get("duel")
    shot.duel = dict(d, _t=shot.cue(d.get("at"), .1), _t1=shot.cue(d.get("until"), .85)) if d else None
    if shot.duel: duel_events(shot, shot.duel)
    p = sp_.get("pursuit"); shot.pursuit = dict(p) if p else None
    if shot.pursuit and not sp_.get("cam"): shot.cam = {"zoom": [.8, .82] if NARROW else [.92, .94], "focus": [960, 600], "world": True}   # wide enough for the chase
    if shot.pursuit: shot.events += [("hooves", shot.t0 + .1 + i * 1.2) for i in range(max(1, int((shot.t1 - shot.t0) / 1.2)))]
    a = sp_.get("approach")
    shot.approach = dict({} if a is True else a, _t=shot.cue((a or {}).get("at") if isinstance(a, dict) else None, .0),
                         _t1=shot.cue((a or {}).get("until") if isinstance(a, dict) else None, 1.0)) if a else None
    if shot.approach:
        shot.events += [("horn", shot.approach["_t"] + .3)] + [("hooves", shot.approach["_t"] + .6 + i * 1.3) for i in range(max(1, int((shot.t1 - shot.approach["_t"]) / 1.3)))]
    p = sp_.get("pledge"); shot.pledge = dict(p, _t=shot.cue(p.get("at"), .4)) if p else None
    if shot.pledge: shot.events += [("cheer", shot.pledge["_t"] + .2), ("cloth_rustle", shot.pledge["_t"])]
    v = sp_.get("veil"); shot.veil = dict(v, _t=shot.cue(v.get("at"), .3)) if v else None
    v = sp_.get("voyage"); shot.voyage = ({} if v is True else dict(v)) if v else None
    if shot.voyage and shot.voyage.get("storm"):
        shot.events += [("thunder", shot.t0 + 1.3 + i * 4.7) for i in range(int((shot.t1 - shot.t0) / 4.7) + 1)]
    from . import modern as MW; MW.setup(shot)


def draw_pre(shot, c, t):
    from . import modern as MW; MW.draw_pre(shot, c, t)
    if getattr(shot, "veil", None) and shot.veil.get("type") == "silhouette": silhouette_sky(c, shot, shot.veil, t)
    if getattr(shot, "approach", None): approach_draw(c, shot, shot.approach, t)
    if getattr(shot, "pursuit", None): pursuit_ov(shot, shot.pursuit, t); pursuit_pre(c, shot, shot.pursuit, t); pursuit_riders(c, shot, shot.pursuit, t)
    if getattr(shot, "duel", None): duel_ov(shot, shot.duel, t)
    if getattr(shot, "voyage", None): voyage_ov(shot, shot.voyage, t); voyage_pre(c, shot, shot.voyage, t)


def draw_post(shot, c, t):
    from . import modern as MW; MW.draw_post(shot, c, t)
    if getattr(shot, "voyage", None): voyage_post(c, shot, shot.voyage, t)
    if getattr(shot, "duel", None): duel_sparks(c, shot, shot.duel, t)
    if getattr(shot, "pursuit", None): pursuit_post(c, shot, shot.pursuit, t)
    if getattr(shot, "pledge", None): pledge_draw(c, shot, shot.pledge, t)


def screen(shot, c, t): blackout(shot, c, t)
