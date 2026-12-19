"""Epic kit (PRO 4.17): riders, armies, banners, small story inserts, a night search and a year counter.

Actor keys (in "chars"):
  "ride": true | "#8A5A38" | {"color", "mane", "gait": "gallop"|"walk"|"stand", "dust": true, "scale": 1.05}
          the actor sits on a horse; with walk / enter / exit the horse gallops (hooves, dust); standing it waits and breathes.
  "banner": faction | "#hex"   the actor carries his side's flag (abbasid = black, umayyad = white, ...)

Shot keys:
  "battle": {"left": {"faction": "umayyad", "riders": 5, "foot": 8}, "right": {"faction": "fihri"}, "charge_at": cue, "clash_at": cue, "dust": true, "rows": 2}
  "flags":  [{"faction": "umayyad", "x": 960, "y": 1010, "h": 560, "raise_at": cue, "s": 1}]   big waving flags on poles (raise_at: the cloth goes up)
  "insert": {"type": "poster" | "letter" | "ring" | "counter", ...} (or a list)   a close-up object in the middle of the frame
  "meet":   {"a": "abd", "b": "son", "at": cue}   two actors walk to each other and hug (the father-son reunion)
  "search": {"torches": 3, "from": "left", "dark": .62}   a night search: soldiers with torches cross the frame, their light the only light
Story keys:
  "years": [{"at": unit | "12.5s", "year": 750, "label": "سقوط دمشق"}]   a small year counter, top left (rolls to each new year); shot "year": 755 also works."""
import math
from functools import lru_cache
import skia
from .kit import (fp, sp, ink, shape, rect, circ, oval, poly, line, label, linear, radial, fit_size, text_w, shade, lerp, K, ease, ease_out, back,
                  W, H, LW, INK, GOLD, NARROW, VW, FPS, make_look, draw_char, walk_legs, HEAD_CY)

# ------------------------------------------------------------------ factions (point 5: one colour per side, used by flags, armies, the map)
FACTIONS = dict(
    abbasid=dict(banner="#141416", cloth="#2A2A30", hat_col="#18181C", ar="العباسيون", en="Abbasids"),
    umayyad=dict(banner="#F7F4EA", cloth="#EDE8DA", hat_col="#FFFFFF", ar="الأمويون", en="Umayyads"),
    fihri=dict(banner="#8E2B22", cloth="#7A4A36", hat_col="#E8DCC4", ar="جيش الفهري", en="al-Fihri"),
    yemeni=dict(banner="#2F6B4A", cloth="#5E7A52", hat_col="#EDE4CC", ar="اليمانية", en="Yemenis"),
    berber=dict(banner="#C9A04A", cloth="#8A6A4A", hat_col="#5A4632", hat="hood", ar="البربر", en="Berbers"),
    byzantine=dict(banner="#6A3F94", cloth="#7A5A9A", hat="helmet", hat_col="#9AA0A8", ar="الروم", en="Byzantines"),
    franks=dict(banner="#3E6AA8", cloth="#56708E", hat="helmet", hat_col="#9AA0A8", ar="الفرنجة", en="Franks"),
    # 4.23 (Syria kit): modern sides fly their real flag ("design") on maps and banners
    regime=dict(banner="#CE1126", cloth="#5A6A4A", hat_col="#3A4A2A", design="syria", ar="النظام", en="the regime"),
    opposition=dict(banner="#007A3D", cloth="#6A6A4A", hat_col="#2A2A2A", design="syria_rev", ar="المعارضة", en="the opposition"),
    russia=dict(banner="#0039A6", cloth="#5A6A7A", hat_col="#3A4A5A", design="russia", ar="روسيا", en="Russia"),
    iran=dict(banner="#239F40", cloth="#4A5A40", hat_col="#2A3A2A", design="iran", ar="إيران", en="Iran"),
    # 4.26 (Yemen kit)
    houthi=dict(banner="#C8323A", cloth="#6A6448", hat_col="#E8E0C8", design="houthi", ar="الحوثيون", en="the Houthis"),
    government=dict(banner="#2E8B3E", cloth="#5A6A4A", hat_col="#3A4A2A", design="yemen", ar="الحكومة", en="the government"),
    stc=dict(banner="#2F7FC4", cloth="#5A6A5A", hat_col="#2A3A4A", design="south_yemen", ar="الانتقالي الجنوبي", en="the STC"),
    saleh=dict(banner="#E58A2B", cloth="#5A5A48", hat_col="#3A3A2A", design="yemen", ar="قوات صالح", en="Saleh's forces"))
FACTION_AR = {"العباسيون": "abbasid", "العباسي": "abbasid", "الأمويون": "umayyad", "الأموي": "umayyad", "الفهري": "fihri", "اليمانية": "yemeni", "اليمنية": "yemeni",
              "البربر": "berber", "الروم": "byzantine", "الفرنجة": "franks", "abbasids": "abbasid", "umayyads": "umayyad", "byzantium": "byzantine",
              "النظام": "regime", "المعارضة": "opposition", "الثوار": "opposition", "روسيا": "russia", "إيران": "iran",
              "الحوثيون": "houthi", "الحوثي": "houthi", "أنصار الله": "houthi", "الحكومة": "government", "الشرعية": "government", "الانتقالي": "stc", "صالح": "saleh"}


def faction(v):
    """faction name (English / Arabic) -> its dict; a '#hex' -> a plain side in that colour; None -> None."""
    if not v: return None
    if isinstance(v, dict): return v
    s = str(v).strip()
    if s.startswith("#"): return dict(banner=s, cloth=shade(s, .9) if s.upper() not in ("#FFFFFF", "#F7F4EA") else "#EDE8DA", hat_col="#EDE4CC", ar="", en="")
    k = FACTION_AR.get(s, s.lower())
    if k not in FACTIONS: raise ValueError(f"unknown faction '{v}'. Factions: {', '.join(FACTIONS)} (or a #hex colour)")
    return FACTIONS[k]


def banner_color(v):
    """A walled city's / an actor's banner: faction name or colour -> colour."""
    f = faction(v); return f["banner"] if f else None


# ------------------------------------------------------------------ the horse (shared by riders and armies)
def horse(c, t, gait, col='#8A5A38', mane='#2A1E16', flip=False, s=1.0):
    from .props_extra import draw_horse
    if gait == "stand": draw_horse(c, 0.0, False, col, mane, flip, s); _breathe = 0
    else: draw_horse(c, t * (1.0 if gait == "gallop" else .45), True, col, mane, flip, s)


def ride_opts(d):
    r = d.get("ride")
    if not r: return None
    if r is True: return {}
    if isinstance(r, str): return {"color": r}
    return dict(r)


RIDER_SEAT = 72


def rider_frame(o, t, t0, moving, face, ss):
    """-> dict for the rider (dy: where his feet-origin goes relative to the ground, legs, arms, hipdrop, bob, face) and the horse (gait, hs, hb)."""
    gait = o.get("gait") or ("gallop" if moving else "stand")
    if gait != "stand" and not moving and not o.get("gait"): gait = "stand"
    d = 1 if face >= 0 else -1; hs = ss * float(o.get("scale", 1.55))
    if gait == "gallop": hb = 10 * abs(math.sin((t - t0) * 9)) * hs
    elif gait == "walk": hb = 3 * abs(math.sin((t - t0) * 4)) * hs
    else: hb = 1.5 * math.sin(t * 1.6) * hs   # a standing horse breathes
    seat_y = -(154 + 50) * hs - hb            # the saddle, from the ground
    legs = ((-8, d * 22, -40, d * 50, -24), (8, d * 30, -38, d * 58, -22))   # side view: thighs down the flank, feet by the belly
    return dict(gait=gait, hs=hs, hb=hb, d=d, dy=seat_y + RIDER_SEAT * ss, legs=legs, hipdrop=136 - RIDER_SEAT, bob=-(136 - RIDER_SEAT) + (2 * abs(math.sin((t - t0) * 9)) if gait == "gallop" else 0), face=float(d))


def draw_ride_back(c, o, rf, x, yy, t, t0):
    """Shadow, dust and the horse (the rider is drawn after, on top)."""
    hs = rf["hs"]; d = rf["d"]
    c.drawOval(skia.Rect(x - 230 * hs, yy - 20 * hs, x + 250 * hs, yy + 20 * hs), fp((0, 0, 0), 90, blur=8))
    if rf["gait"] == "gallop" and o.get("dust", True): dust(c, x - d * 120 * hs, yy, d, t, hs)
    c.save(); c.translate(x, yy - 154 * hs - rf["hb"]); horse(c, t - t0, rf["gait"], o.get("color", "#8A5A38"), o.get("mane", "#2A1E16"), d < 0, hs); c.restore()


def draw_reins(c, rf, x, yy, ss):
    hs = rf["hs"]; d = rf["d"]; hy = yy + rf["dy"] + (-214 + rf["hipdrop"]) * ss
    mx, my = x + d * 214 * hs, yy - 154 * hs - rf["hb"] - 100 * hs
    p = skia.Path(); p.moveTo(x + d * 40 * ss, hy); p.quadTo((x + d * 40 * ss + mx) / 2, max(hy, my) + 30 * hs, mx, my); c.drawPath(p, ink(3.5 * hs, '#3A2414'))


def dust(c, x, y, d, t, s=1.0, n=7, a=150):
    """Puffs kicked up behind a galloping horse (x, y = hooves on the ground, d = direction of travel)."""
    for i in range(n):
        age = ((t * 2.6 + i / n) % 1.0)
        px = x - d * (40 + age * 300) * s + math.sin(i * 7.3) * 30 * s; py = y - (8 + age * 70 + (i % 3) * 14) * s; r = (24 + age * 70) * s
        c.drawCircle(px, py, r, fp('#A88A62', int(a * (1 - age) ** 1.2), blur=5 * s))


# ------------------------------------------------------------------ armies (point 3): sprites drawn once, stamped many times
@lru_cache(maxsize=64)
def _sprite(kind, fac_key, look_key, frame, d):
    """A soldier (foot) or a rider, facing d, at walk/gallop frame 0..7 (-1 = standing), drawn at scale .5 into an image."""
    fac = FACTIONS.get(fac_key) or faction(fac_key)
    lk = dict(look_key)
    sc = .5; w, h = 760, 760; surf = skia.Surface(w, h); c = surf.getCanvas(); c.clear(skia.ColorTRANSPARENT)
    gx, gy = w / 2, h - 40
    look = make_look(dict(dict(skin="tan", outfit="tunic", color=fac["cloth"], hat=fac.get("hat", "turban"), hat_col=fac["hat_col"], beard=True), **lk))
    if kind == "rider":
        o = {"color": ('#8A5A38', '#5A3A26', '#C9B8A0', '#3A2A22')[hash((fac_key, look_key)) % 4]}
        t = frame / 8 * (2 * math.pi / 9) if frame >= 0 else 0.0
        rf = rider_frame(o, t, 0.0, frame >= 0, d, sc)
        c.save(); c.translate(gx, gy - 154 * rf["hs"] - rf["hb"]); horse(c, t, rf["gait"], o["color"], '#2A1E16', d < 0, rf["hs"]); c.restore()
        draw_char(c, gx, gy + rf["dy"], sc, look, face=rf["face"], arms=('hold', 'hold'), legs=rf["legs"], hipdrop=rf["hipdrop"], bob=rf["bob"], eyes='dot', mouth='flat', brow=-.3)
    else:
        legs = walk_legs(frame / 8 * 2 * math.pi) if frame >= 0 else None; bob = 7 * abs(math.sin(frame / 8 * 2 * math.pi)) if frame >= 0 else 0
        draw_char(c, gx, gy, sc, look, face=.8 * d, arms=('hold', 'hold') if lk.get("item") else ('down', 'down'), legs=legs, bob=bob, eyes='dot', mouth='flat', brow=-.3)
    return surf.makeImageSnapshot(), gx, gy, sc


def _stamp(c, img, x, y, s):
    im, gx, gy, sc = img; k = s / sc
    c.drawImageRect(im, skia.Rect(x - gx * k, y - gy * k, x + (im.width() - gx) * k, y + (im.height() - gy) * k), skia.SamplingOptions(skia.FilterMode.kLinear))


def _vis_half(shot):
    return (VW / (2 * max(.5, getattr(shot, "vz", 1.0)))) if NARROW else 960


class Battle:
    def __init__(self, shot, spec):
        self.shot = shot; self.sp = spec; t0, t1 = shot.t0, shot.t1
        self.charge = shot.cue(spec.get("charge_at"), .25); self.clash = shot.cue(spec.get("clash_at"), .0) if spec.get("clash_at") is not None else self.charge + min(2.2, (t1 - self.charge) * .5)
        self.sides = []
        for side, d in (("left", 1), ("right", -1)):
            o = spec.get(side) or {}
            o = {"faction": o} if isinstance(o, str) else dict(o)
            fk = o.get("faction") or ("umayyad" if side == "left" else "abbasid")
            fac = faction(fk); fkey = fk if isinstance(fk, str) and not str(fk).startswith("#") and (FACTION_AR.get(fk, str(fk).lower()) in FACTIONS) else None
            fkey = FACTION_AR.get(fk, str(fk).lower()) if fkey else fk
            self.sides.append(dict(d=d, fac=fac, fkey=fkey, riders=int(o.get("riders", 3 if NARROW else 5)), foot=int(o.get("foot", 4 if NARROW else 8)), look=tuple(sorted((o.get("look") or {}).items())),
                                   charge=o.get("charge", True), banner=o.get("banner", True)))
        self.rows = int(spec.get("rows", 2))
        shot.events += [("drum", t0 + .15), ("horn", max(t0 + .1, self.charge - .4))]
        for i in range(int(max(0, self.clash - self.charge) / 1.4) + 1): shot.events.append(("hooves", self.charge + i * 1.4))
        for i in range(4): shot.events.append(("clash" if i % 2 == 0 else "sword", self.clash + .05 + i * .55))
        shot.events.append(("cheer", self.clash + .2))

    def _x(self, side, i, n, row, t):
        """x of soldier i of n in a row of one side at time t: lined up, then charging to the middle, then milling at the line."""
        d = side["d"]; hw = _vis_half(self.shot); gap = (hw - 60) / max(n, 1) * (1.0 if row else 1.15)
        home = 960 - d * (90 + gap * (i + .5) + row * gap * .5)
        if not side["charge"]: return home, False
        u = ease(K(t, self.charge, max(.3, self.clash - self.charge)))
        front = 960 - d * (12 + gap * .45 * (i + .5) + row * 26)
        x = lerp(home, front, u)
        if t > self.clash: x += math.sin((t - self.clash) * 5 + i * 1.7 + row) * 26   # the line surges back and forth
        return x, 0 < u < 1

    def draw(self, c, t, front=False):
        """Back rows (riders, smaller, higher on screen) before the actors; the front foot row after them (front=True)."""
        k_ = .72 if NARROW else 1.0
        rows = [(0, "rider", 900, .36 * k_), (1, "foot", 1005, .5 * k_)] if self.rows >= 2 else [(0, "foot", 990, .5 * k_)]
        if front: rows = [r for r in rows if r[1] == "foot"]
        else: rows = [r for r in rows if r[1] != "foot"]
        for row, kind, y, s in rows:
            for side in self.sides:
                n = side["riders"] if kind == "rider" else side["foot"]
                for i in reversed(range(n)):
                    x, moving = self._x(side, i, n, row, t)
                    if t > self.clash: moving = True
                    fr = int(((t * (9 if kind == "rider" else 11) / (2 * math.pi)) * 8 + i * 3) % 8) if moving else -1
                    lk = dict(side["look"]); lk.setdefault("item", "spear" if (kind == "rider" or i % 2) else "sword")
                    lk.setdefault("skin", ("tan", "brown", "light")[(i + row) % 3]); lk.setdefault("color", shade(side["fac"]["cloth"], (1.0, .88, 1.1)[(i * 2 + row) % 3]))   # 4.18: no two neighbours alike
                    if (i + row) % 4 == 1: lk.setdefault("beard", False)
                    if side["banner"] and i == 1: lk["item"] = "flag"; lk["flag"] = side["fac"]["banner"]
                    if kind == "foot" and i % 3 == 2: lk.setdefault("item_l", "shield")
                    img = _sprite(kind, side["fkey"] if isinstance(side["fkey"], str) and side["fkey"] in FACTIONS else side["fac"]["banner"], tuple(sorted(lk.items())), fr, side["d"])
                    yy = y + (i % 2) * 14
                    if moving and self.sp.get("dust", True) and kind == "rider" and i % 2 == 0: dust(c, x - side["d"] * 60 * s, yy, side["d"], t + i * .37, s * 1.3, n=4, a=80)
                    _stamp(c, img, x, yy, s)
        if front and t > self.clash and self.sp.get("dust", True):   # the cloud over the clash
            k = ease(K(t, self.clash, .8))
            for j in range(9):
                a = (t * .7 + j / 9) % 1; px = 960 + math.sin(j * 2.3 + t * .8) * 220; py = 930 - a * 180
                c.drawCircle(px, py, (70 + a * 90), fp('#C8B08A', int(70 * k * (1 - a)), blur=14))


# ------------------------------------------------------------------ big flags on poles (point 5)
def draw_flag(c, f, t, shot):
    fac = faction(f.get("faction") or f.get("color") or "umayyad"); colr = f.get("color") or fac["banner"]
    x = shot.vmap(f.get("x", 960)) if hasattr(shot, "vmap") else f.get("x", 960); y = f.get("y", 1010); s = f.get("s", 1.0); hgt = f.get("h", 560) * s
    from . import syria2 as SY2; des, up = SY2.flag_state(f, t)   # 4.24: "swap_to" / "swap_at" (one flag down, the other up)
    if des: f = dict(f, design=des)
    c.drawLine(x, y, x, y - hgt, ink(14 * s, INK)); c.drawLine(x, y, x, y - hgt, ink(7 * s, '#8A6A44'))
    circ(c, x, y - hgt - 8 * s, 13 * s, GOLD, LW * .6 * s)
    fw, fh = 300 * s, 190 * s; top = y - hgt + 10 * s + (1 - up) * (hgt - fh - 40 * s); d = f.get("dir", 1)
    p = skia.Path(); n = 16; amp = 16 * s
    pts_t = [(x + d * fw * i / n, top + math.sin(t * 4 - i * .55) * amp * (i / n)) for i in range(n + 1)]
    pts_b = [(x + d * fw * i / n, top + fh + math.sin(t * 4 - i * .55 + .3) * amp * (i / n)) for i in range(n + 1)]
    p.moveTo(*pts_t[0])
    for q in pts_t[1:]: p.lineTo(*q)
    for q in reversed(pts_b): p.lineTo(*q)
    p.close()
    if f.get("design"):   # 4.21: a real flag painted on the waving cloth
        from . import modern2 as MW2; c.drawPath(p, fp((0, 0, 0), 60, blur=6 * s)); MW2.flag_cloth(c, f["design"], pts_t, pts_b, s); c.drawPath(p, ink(LW * .8 * s))
    else: shape(c, p, colr, LW * .8 * s)
    # cloth shading: soft folds
    for i in range(2, n, 4):
        a, b = pts_t[i], pts_b[i]; c.drawLine(a[0], a[1] + 6 * s, b[0], b[1] - 6 * s, ink(10 * s, (0, 0, 0), 26))
    if f.get("text") and not f.get("design"):
        mx = x + d * fw * .5; my = top + fh * .55; tc = INK if colr.upper() in ("#F7F4EA", "#FFFFFF", "#EDE8DA") else '#F4EEDC'
        label(c, f["text"], mx, my + 14 * s, fit_size(f["text"], 46 * s, fw * .8), tc, align='center', skew=0)


# ------------------------------------------------------------------ inserts (point 6): close-up objects in the middle of the frame
def _paper(c, x0, y0, x1, y1, t, seed=0, col='#EFE0B8'):
    p = skia.Path(); n = 10
    p.moveTo(x0, y0)
    for i in range(1, n + 1): p.lineTo(x0 + (x1 - x0) * i / n, y0 + math.sin(i * 3.1 + seed) * 5)
    for i in range(1, n + 1): p.lineTo(x1 + math.sin(i * 2.3 + seed) * 5, y0 + (y1 - y0) * i / n)
    for i in range(1, n + 1): p.lineTo(x1 - (x1 - x0) * i / n, y1 + math.sin(i * 1.7 + seed) * 5)
    for i in range(1, n + 1): p.lineTo(x0 + math.sin(i * 2.9 + seed) * 5, y1 - (y1 - y0) * i / n)
    p.close()
    c.drawPath(p, fp((0, 0, 0), 70, blur=14)); shape(c, p, col, LW)
    c.save(); c.clipPath(p, doAntiAlias=True)
    c.drawRect(skia.Rect(x0, y0, x1, y1), sp(radial((x0 + x1) / 2, (y0 + y1) / 2, max(x1 - x0, y1 - y0) * .7, [skia.Color4f(0, 0, 0, 0).toColor(), skia.ColorSetARGB(70, 120, 80, 30)])))
    c.restore(); return p


def _insert_box(shot):
    cx = 960; hw = min(_vis_half(shot), 900) - 40
    return cx, hw


def draw_insert(c, ins, t, shot):
    typ = ins.get("type", "poster"); t_in = ins["_t"]; k = back(K(t, t_in, .45), 1.4)
    if k <= 0: return
    cx, hw = _insert_box(shot); cy = ins.get("y", 560); s = ins.get("s", min(1.0, hw / 360)) * k
    c.save(); c.translate(cx, cy); c.rotate(ins.get("rot", -3 if typ in ("poster", "letter") else 0) * k); c.scale(s, s)
    globals().get("_ins_" + typ, _ins_poster)(c, ins, t, t_in, shot)
    c.restore()


def _ins_poster(c, ins, t, t_in, shot):
    """The reward poster: 'مطلوب' + a face + a reward with coins, nailed on."""
    _paper(c, -300, -380, 300, 380, t, 1)
    for x, y in ((-262, -342), (262, -342)): circ(c, x, y, 11, '#6A6A72', LW * .6)
    ar = ins.get("lang", "ar") == "ar"
    label(c, ins.get("title", "مطلوب" if ar else "WANTED"), 0, -250, fit_size(ins.get("title", "مطلوب"), 96, 520), '#7A1E1A', align='center', skew=0)
    # the face: a sketch of the man (a cast look if "who" is given)
    who = ins.get("who"); look = shot.cast.get(who) if who and hasattr(shot, "cast") else None
    c.save(); c.clipRect(skia.Rect(-170, -200, 170, 90))
    c.drawRect(skia.Rect(-170, -200, 170, 90), fp('#E4D2A6'))
    if look: draw_char(c, 0, 250, .74, look, face=0, eyes='dot', mouth='flat', brow=-.2)
    else:
        circ(c, 0, -60, 90, '#D9B98C', LW); c.drawCircle(-30, -70, 8, fp(INK)); c.drawCircle(30, -70, 8, fp(INK)); line(c, -24, -20, 24, -20, LW * .8)
    c.restore(); c.drawRect(skia.Rect(-170, -200, 170, 90), ink(LW * .8, '#5A3A1E'))
    name = ins.get("name", "")
    if name: label(c, name, 0, 160, fit_size(name, 54, 540), INK, align='center', skew=0)
    rw = ins.get("reward", "مكافأة كبيرة" if ar else "BIG REWARD")
    label(c, rw, 0, 250, fit_size(rw, 64, 540), '#7A1E1A', align='center', skew=0)
    kk = K(t, t_in + .6, .8)
    for i in range(5):   # coins drop onto the bottom
        cy = lerp(-120, 318 - (i % 2) * 14, ease_out(min(1, kk * 1.6 - i * .12))) if kk > 0 else None
        if cy is not None and kk * 1.6 - i * .12 > 0: oval(c, -120 + i * 60 - 30, cy - 14, -120 + i * 60 + 30, cy + 14, GOLD, LW * .6)


def _ins_letter(c, ins, t, t_in, shot):
    """A letter: lines written one after the other, then a wax seal stamped on it (seal_at)."""
    _paper(c, -320, -390, 320, 390, t, 2, '#F2E6C6')
    lines = ins.get("lines") or ["بسم الله الرحمن الرحيم", "إلى أهل الأندلس من موالي بني أمية", "إني قادم إليكم", "…"]
    dur = float(ins.get("write", 2.4)); per = dur / max(1, len(lines))
    for i, s_ in enumerate(lines):
        u = K(t, t_in + .3 + i * per, per)
        if u <= 0: break
        y = -300 + i * 92 + (40 if i else 0); size = fit_size(s_, 50 if i else 44, 560)
        c.save(); w = text_w(s_, size); c.clipRect(skia.Rect(280 - w * u - 4, y - size, 290, y + size * .5))   # Arabic is written right to left
        label(c, s_, 280 if i else 0, y, size, '#2A1E16', align='right' if i else 'center', skew=0); c.restore()
        if 0 < u < 1:   # the pen
            px = 280 - w * u; c.save(); c.translate(px, y - 6); c.rotate(-35); line(c, 0, 0, 0, -120, 7, '#5A3A1E'); line(c, 0, -10, 0, -120, 3, '#E8DCC0'); c.restore()
    ts = ins.get("_seal")
    if ts is not None and t >= ts:
        kk = back(K(t, ts, .3), 2.2); c.save(); c.translate(150, 260); c.scale(kk, kk)
        p = skia.Path()
        for i in range(24):
            a = i / 24 * 2 * math.pi; r = 92 + (8 if i % 2 else 0); (p.moveTo if i == 0 else p.lineTo)(math.cos(a) * r, math.sin(a) * r)
        p.close(); shape(c, p, '#9A1E22', LW * .8); circ(c, 0, 0, 62, '#B8282C', LW * .5)
        label(c, ins.get("seal_text", "ع"), 0, 22, 64, '#F2C9B0', align='center', skew=0); c.restore()


def _ins_ring(c, ins, t, t_in, shot):
    """The ring and its inscription: a gold band, an oval stone, the words engraved; a glint runs over it."""
    c.drawOval(skia.Rect(-230, 150, 230, 210), fp((0, 0, 0), 60, blur=12))
    band = skia.Path(); band.addOval(skia.Rect(-210, -40, 210, 200)); hole = skia.Path(); hole.addOval(skia.Rect(-150, 10, 150, 170))
    ring = skia.Op(band, hole, skia.PathOp.kDifference_PathOp); c.drawPath(ring, sp(linear(-210, 0, 210, 0, [skia.Color(184, 134, 40), skia.Color(255, 222, 130), skia.Color(160, 110, 30)])))
    c.drawPath(ring, ink(LW, INK))
    st = skia.Path(); st.addOval(skia.Rect(-190, -310, 190, -20)); c.drawPath(st, sp(linear(0, -310, 0, -20, [skia.Color(214, 170, 70), skia.Color(150, 104, 30)]))); c.drawPath(st, ink(LW, INK))
    gem = skia.Path(); gem.addOval(skia.Rect(-160, -285, 160, -45)); c.drawPath(gem, sp(radial(-40, -210, 220, [skia.Color(196, 70, 64), skia.Color(110, 24, 28)]))); c.drawPath(gem, ink(LW * .7, '#5A1414'))
    txt = ins.get("text", "عبد الرحمن|بقضاء الله راضٍ").split("|"); u = K(t, t_in + .4, 1.4)
    for i, s_ in enumerate(txt):
        uu = min(1, max(0, u * len(txt) - i))
        if uu <= 0: break
        y = -190 + i * 74 + (0 if len(txt) > 1 else 36); size = fit_size(s_, 54, 280)
        label(c, s_, 0, y, size, '#F7D9A0', align='center', skew=0, alpha=uu, stroke=3, stroke_col='#4A0E10')
    g = (t - t_in - 1.6) % 3.2
    if 0 < g < .7:   # glint across the stone
        gx = lerp(-200, 200, g / .7); c.save(); c.clipPath(gem, doAntiAlias=True)
        c.drawRect(skia.Rect(gx - 30, -320, gx + 30, 0), fp('#FFFFFF', 90, blur=10)); c.restore()


def _ins_counter(c, ins, t, t_in, shot):
    """An army count: rows of 'number + word' that count up, each with little figures filling in."""
    rows = ins.get("rows") or [{"n": ins.get("n", 3000), "label": ins.get("label", "فارس"), "icon": ins.get("icon", "rider")}]
    _paper(c, -330, -110 - 150 * len(rows) / 2 - 40, 330, -110 + 150 * len(rows) / 2 + 160, t, 3, '#F4EAD0')
    y0 = -110 - 150 * len(rows) / 2 + 60
    for i, r in enumerate(rows):
        u = ease_out(K(t, t_in + .3 + i * .7, float(ins.get("dur", 1.6)))); n = int(round(r.get("n", 0) * u)); y = y0 + i * 170
        num = f"{n:,}".replace(",", "٬") if ins.get("lang", "ar") == "ar" else f"{n:,}"
        label(c, num, 40, y + 30, 86, '#7A1E1A', align='right', skew=0); label(c, r.get("label", ""), 70, y + 26, 56, INK, align='left', skew=0)
        icons = int(14 * u)
        for j in range(icons):
            x = -290 + j * 42; _mini(c, x, y + 100, r.get("icon", "foot"), r.get("color", '#5A3A1E'))


def _mini(c, x, y, icon, col):
    """A pictogram: a foot soldier (head, body, spear) or a rider (horse + man)."""
    if icon == "rider":
        oval(c, x - 18, y - 26, x + 18, y - 8, col, 0); line(c, x - 12, y - 12, x - 14, y + 4, 4, col); line(c, x + 12, y - 12, x + 14, y + 4, 4, col)
        line(c, x + 14, y - 22, x + 22, y - 36, 6, col); c.drawCircle(x, y - 44, 7, fp(col)); line(c, x, y - 38, x, y - 24, 5, col); line(c, x + 8, y - 60, x + 8, y - 18, 2.5, col)
    else:
        c.drawCircle(x, y - 40, 8, fp(col)); line(c, x, y - 32, x, y - 10, 7, col); line(c, x - 6, y - 10, x - 8, y + 4, 4, col); line(c, x + 6, y - 10, x + 8, y + 4, 4, col); line(c, x + 12, y - 56, x + 12, y + 2, 2.5, col)


# ------------------------------------------------------------------ the night search (point 7)
def search_torches(shot, o, t):
    """-> [(x, y, flicker)] of the torch-bearers at time t: they walk across in a loose file and look around."""
    n = int(o.get("torches", 3)); t0, t1 = shot.t0, shot.t1; frm = o.get("from", "left"); d = 1 if frm == "left" else -1
    hw = _vis_half(shot); out = []
    for i in range(n):
        u = K(t, t0 + i * .7, max(1.0, (t1 - t0) * float(o.get("speed", .9))))
        x0 = 960 - d * (hw + 220 + i * 160); x1 = 960 + d * (hw + 220 - i * 60)
        if o.get("stop"): x1 = 960 + d * (i - (n - 1) / 2) * 260
        x = lerp(x0, x1, u); out.append((x, float(o.get("y", 1010)), .85 + .15 * math.sin(t * 17 + i * 2.1), d, 0 < u < 1))
    return out


def torch_xy(x, y, d, s): return x + d * 252 * s, y - 430 * s   # the hand of the 'point' arm is at (±250, -310)


def torch(c, fx, fy, s, t):
    """A hand torch: a stick from the hand up to a flickering flame at (fx, fy)."""
    line(c, fx - 14 * s, fy + 150 * s, fx, fy + 16 * s, 14 * s, INK); line(c, fx - 14 * s, fy + 150 * s, fx, fy + 16 * s, 7 * s, '#6A4A2E')
    for k_, colr_, r_ in ((1.0, '#E8501E', 46), (.75, '#F2A23A', 34), (.5, '#FFE6A0', 20)):
        fl = 1 + .18 * math.sin(t * 19 + k_ * 3); p = skia.Path(); r = r_ * s * fl
        p.moveTo(fx - r, fy + 10 * s); p.quadTo(fx - r, fy - r * 1.4, fx + math.sin(t * 11) * 8 * s, fy - r * 2.6); p.quadTo(fx + r, fy - r * 1.4, fx + r, fy + 10 * s); p.close()
        c.drawPath(p, fp(colr_))


@lru_cache(maxsize=16)
def _torch_look(fk):
    fac = faction(fk); return make_look(dict(skin="tan", outfit="tunic", color=fac["cloth"], hat=fac.get("hat", "turban"), hat_col=fac["hat_col"], beard=True))


def draw_search(c, shot, o, t):
    look = _torch_look(o.get("faction", "abbasid"))
    for x, y, fl, d, mov in search_torches(shot, o, t):
        ph = (t - shot.t0) * 9; legs = walk_legs(ph) if mov else None
        s = o.get("s", .78); draw_char(c, x, y, s, look, face=.8 * d, arms=('down', 'point') if d > 0 else ('point', 'down'), legs=legs, bob=6 * abs(math.sin(ph)) if mov else 0, eyes='dot', mouth='flat', brow=-.5, clock=t)
        torch(c, *torch_xy(x, y, d, s), s, t + x * .01)


def search_dark(c, shot, o, t):
    """The dark with holes of torch light: drawn over the world (actors included), under the screen layer."""
    a = int(255 * float(o.get("dark", .62))); s = o.get("s", .78)
    c.saveLayer(None, None)
    c.drawRect(skia.Rect(-2000, -2000, W + 2000, H + 2000), fp('#05070F', a))
    for x, y, fl, d, mov in search_torches(shot, o, t):
        tx, ty = torch_xy(x, y, d, s); r = 560 * s * fl
        p = skia.Paint(Shader=radial(tx, ty, r, [skia.Color(0, 0, 0, 255), skia.Color(0, 0, 0, 160), skia.Color(0, 0, 0, 0)], [0, .45, 1])); p.setBlendMode(skia.BlendMode.kDstOut)
        c.drawCircle(tx, ty, r, p)
    for e in o.get("lights", []) or []:   # a lamp in a window, the moon on the hideout ...
        p = skia.Paint(Shader=radial(e["x"], e["y"], e.get("r", 220), [skia.Color(0, 0, 0, 200), skia.Color(0, 0, 0, 0)])); p.setBlendMode(skia.BlendMode.kDstOut); c.drawCircle(e["x"], e["y"], e.get("r", 220), p)
    c.restore()
    for x, y, fl, d, mov in search_torches(shot, o, t):   # warm glow on top
        tx, ty = torch_xy(x, y, d, s); ty -= 30 * s
        c.drawCircle(tx, ty, 380 * s * fl, sp(radial(tx, ty, 380 * s * fl, [skia.Color(255, 170, 70, 120), skia.Color(255, 140, 40, 40), skia.Color(255, 140, 40, 0)], [0, .4, 1]), blend=skia.BlendMode.kPlus))


# ------------------------------------------------------------------ the reunion (meet)
def meet_ov(shot, m, t):
    """Set per-frame overrides: a and b walk toward each other, meet in the middle and hug (a little lift for a child)."""
    acts = {a.d["id"]: a for a in shot.actors}; A, B = acts.get(m.get("a")), acts.get(m.get("b"))
    if not A or not B: return
    tm = m["_t"]; t0 = shot.t0; mid = shot.vmap(m.get("x", 960)) if NARROW else m.get("x", 960)
    for act, sgn in ((A, -1), (B, 1)):
        xs = act.x; xe = mid + sgn * (88 * act.s + 18)
        u = K(t, t0 + .2, max(.4, tm - t0 - .2)); x = lerp(xs, xe, ease(u)); walking = 0 < u < 1
        face = (1 if xe > xs else -1) * (.7 if walking else .5)
        act.ov = dict(x=x, walking=walking, face=face, noidle=walking)
    if t >= tm:
        from . import epic2 as EP2
        EP2.embrace(shot, A, B, tm, t, mid, m.get("emotion", "happy"))   # 4.18: a real embrace (a child is lifted)


# ------------------------------------------------------------------ year counter (point 9)
def year_spans(tl):
    """-> [(t, year, label)] sorted: story "years" + every shot's "year"."""
    from . import series as SER
    out = []
    for y in (tl.story or {}).get("years", []) or []:
        at = y.get("at", 0); t = float(at[:-1]) if isinstance(at, str) and at.endswith("s") else SER._at(tl, at)
        out.append((t, int(y["year"]), y.get("label", ""), y.get("suffix")))
    for s in getattr(tl, "shots", []):
        yv = (s.get("spec") or {}).get("year")
        if yv is not None: out.append((s["f0"] / FPS, int(yv if not isinstance(yv, dict) else yv["year"]), (yv.get("label", "") if isinstance(yv, dict) else ""), None))
    return sorted(out, key=lambda z: z[0])


def draw_years(shot, c, t):
    from . import modern2 as MW2
    if MW2.draw_dates(shot, c, t): return   # 4.21: a day-month-year calendar replaces the year chip
    tl = shot.tl; ys = year_spans(tl)
    if not ys or shot.spec.get("no_year") or shot.kind == "outro": return
    cur = [y for y in ys if y[0] <= t + 1e-6]
    if not cur: return
    t1, y1, lab, suf = cur[-1]; y0 = cur[-2][1] if len(cur) > 1 else y1
    u = ease_out(K(t, t1, .9)); yv = int(round(lerp(y0, y1, u)))
    st = (tl.story or {}).get("year_card", {}); ar = (tl.story or {}).get("lang", "ar") == "ar"
    suf = suf if suf is not None else st.get("suffix", " م" if ar else " AD")
    txt = f"{yv}{suf}"; sz = st.get("size", 40 if NARROW else 46); x0 = 24; y0_ = 30
    w = text_w(txt, sz) + 40; h = sz * 1.45 + (sz * .9 if lab else 0)
    if lab: w = max(w, text_w(lab, sz * .6) + 40)
    pop = back(K(t, t1, .35), 1.6) if len(cur) > 1 and t - t1 < .5 else 1.0
    c.save(); c.translate(x0 + w / 2, y0_ + h / 2); c.scale(pop, pop); c.translate(-(x0 + w / 2), -(y0_ + h / 2))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x0, y0_, x0 + w, y0_ + h), 12, 12), fp(st.get("bg", "#000000"), 225))
    col = st.get("color", "#C9A227"); c.drawRect(skia.Rect(x0 + 3, y0_ + 12, x0 + 8, y0_ + h - 12), fp(col))
    label(c, txt, x0 + w / 2 + 3, y0_ + sz * 1.12, sz, col, align='center', skew=0)
    if lab: label(c, lab, x0 + w / 2 + 3, y0_ + sz * 1.45 + sz * .62, sz * .6, '#E8DCC0', align='center', skew=0, alpha=.9)
    c.restore()


def year_events(tl, shot):
    """A tick when the year changes inside this shot."""
    for t, y, _, _ in year_spans(tl)[1:]:
        if shot.t0 - 1e-6 <= t < shot.t1: shot.events.append(("tick", t))


# ------------------------------------------------------------------ hooks (shots.py)
def setup(shot):
    sp_ = shot.spec
    shot.battle = Battle(shot, sp_["battle"]) if sp_.get("battle") else None
    shot.flags_ = [dict(f, _raise=shot.cue(f["raise_at"]) if f.get("raise_at") is not None else None) for f in (sp_.get("flags") or [])]
    for f in shot.flags_:
        if f["_raise"] is not None: shot.events.append(("whoosh", f["_raise"])); shot.events.append(("cheer", f["_raise"] + 1.0))
    ins = sp_.get("insert"); ins = [ins] if isinstance(ins, dict) else (ins or [])
    shot.inserts = []
    for i in ins:
        i = dict(i); i["_t"] = shot.cue(i.get("at"), .08); typ = i.get("type", "poster")
        shot.events.append(({"poster": "thud", "letter": "paper", "ring": "ding", "counter": "drum"}.get(typ, "pop"), i["_t"]))
        if typ == "letter":
            i["_seal"] = shot.cue(i["seal_at"]) if i.get("seal_at") is not None else i["_t"] + float(i.get("write", 2.4)) + .6
            shot.events += [("scribble", i["_t"] + .3), ("thud", i["_seal"])]
        if typ == "poster": shot.events.append(("coins", i["_t"] + .7))
        if typ == "counter": shot.events.append(("tick", i["_t"] + .4))
        shot.inserts.append(i)
    m = sp_.get("meet")
    shot.meet = dict(m, _t=shot.cue(m.get("at"), .55)) if m else None
    if shot.meet: shot.events.append(("cloth_rustle", shot.meet["_t"]))
    shot.search = sp_.get("search")
    if shot.search:
        shot.search = {"torches": 3} if shot.search is True else dict(shot.search)
        shot.events += [("step", shot.t0 + .3 + i * .55) for i in range(int((shot.t1 - shot.t0) / .55))][:30] + ([] if shot.search.get("light") == "flashlight" else [("fire_whoosh", shot.t0 + .2)])
    for a in (sp_.get("chars") or []):
        o = ride_opts(a) if isinstance(a, dict) else None
        if o is not None and (a.get("walk") or a.get("enter") or a.get("exit") or o.get("gait") in ("gallop", "walk")):
            n = max(1, int((shot.t1 - shot.t0) / 1.4)); shot.events += [("hooves", shot.t0 + .1 + i * 1.4) for i in range(n)]
    year_events(shot.tl, shot)
    from . import epic2 as EP2; EP2.setup(shot)


def draw_pre(shot, c, t):
    from . import epic2 as EP2; EP2.draw_pre(shot, c, t)
    if getattr(shot, "meet", None): meet_ov(shot, shot.meet, t)
    for f in getattr(shot, "flags_", []): draw_flag(c, f, t, shot)
    if getattr(shot, "battle", None): shot.battle.draw(c, t, front=False)


def draw_post(shot, c, t):
    if getattr(shot, "battle", None): shot.battle.draw(c, t, front=True)
    from . import epic2 as EP2; EP2.draw_post(shot, c, t)
    if getattr(shot, "search", None) and shot.search.get("light") != "flashlight": draw_search(c, shot, shot.search, t); search_dark(c, shot, shot.search, t)
    for i in getattr(shot, "inserts", []): draw_insert(c, i, t, shot)


def screen(shot, c, t):
    from . import epic2 as EP2
    draw_years(shot, c, t); EP2.screen(shot, c, t)


def silhouette(shot):
    from . import epic2 as EP2; return EP2.silhouette_on(shot)


def sig(tl): return [(tl.story or {}).get("years"), (tl.story or {}).get("year_card")]


# ------------------------------------------------------------------ the series' cast (point 4): "role": "abd_rahman_young" in a cast entry
EPIC_ROLES = dict(
    abd_rahman_young=dict(age="teen", outfit="thobe", color="#F2EEE2", hat="turban", hat_col="#FFFFFF", hair="short", hair_col="#1E140E", skin="tan", beard=False),
    abd_rahman=dict(outfit="robe", color="#EDE8DA", hat="turban", hat_col="#FFFFFF", hair="short", hair_col="#1E140E", skin="tan", beard=True, build="tall"),
    abd_rahman_old=dict(age="senior", outfit="robe", color="#EDE8DA", hat="turban", hat_col="#FFFFFF", skin="tan", beard=True, hair_col="#D8D8DE", wrinkles=True),
    brother_teen=dict(age="teen", outfit="thobe", color="#CFDCE6", hat="turban", hat_col="#EEF2F6", hair="short", hair_col="#1E140E", skin="tan", beard=False),
    son_child=dict(age="kid", outfit="thobe", color="#E6DCC4", hat="kufi", hat_col="#FFFFFF", hair="short", hair_col="#1E140E", skin="tan"),
    son_young=dict(age="teen", outfit="thobe", color="#E6DCC4", hat="turban", hat_col="#F4EEE0", hair="short", hair_col="#1E140E", skin="tan", beard=False),
    yusuf_fihri=dict(age="senior", build="heavy", hair_col="#D8D8DE", wrinkles=True, outfit="robe", color="#8E2B22", hat="turban", hat_col="#E8DCC4", skin="tan", beard=True),
    ibn_habib=dict(outfit="cloak", color="#3E4A2E", hat="turban", hat_col="#2A2E22", hair="short", hair_col="#140E0A", skin="tan", beard=True, build="slim"),
    badr=dict(outfit="tunic", color="#8A6A4A", hat="turban", hat_col="#D8CCB4", hair="short", hair_col="#140E0A", skin="brown", beard=True, build="muscular"),
    young_wife=dict(outfit="dress", color="#7A5A8A", hat="hood", hat_col="#5E4470", hair="long", hair_col="#1E140E", skin="tan"),
    abbasid_soldier=dict(outfit="tunic", color="#2A2A30", hat="turban", hat_col="#18181C", skin="tan", beard=True, item="spear"),
    umayyad_soldier=dict(outfit="tunic", color="#EDE8DA", hat="turban", hat_col="#FFFFFF", skin="tan", beard=True, item="spear"),
    berber_warrior=dict(outfit="robe", color="#8A6A4A", hat="hood", hat_col="#5A4632", skin="brown", beard=True, item="spear"),
    yemeni_rider=dict(outfit="tunic", color="#5E7A52", hat="turban", hat_col="#EDE4CC", skin="tan", beard=True, item="spear"))
EPIC_ROLES_AR = {"عبد الرحمن الشاب": "abd_rahman_young", "عبد الرحمن": "abd_rahman", "عبد الرحمن الكبير": "abd_rahman_old", "الأخ": "brother_teen",
                 "سليمان الطفل": "son_child", "سليمان": "son_young", "يوسف الفهري": "yusuf_fihri", "ابن حبيب": "ibn_habib", "بدر": "badr", "الزوجة": "young_wife",
                 "جندي عباسي": "abbasid_soldier", "جندي أموي": "umayyad_soldier", "محارب بربري": "berber_warrior", "فارس يمني": "yemeni_rider"}


def _register_roles():
    from . import kit_extra as KX
    for k, v in EPIC_ROLES.items(): KX.ROLES.setdefault(k, v)
    for k, v in EPIC_ROLES_AR.items(): KX.ROLE_AR.setdefault(k, v)


_register_roles()

from . import modern as _MW  # noqa: E402,F401  (4.20: modern war kit registers its roles, hat and countdown insert)
