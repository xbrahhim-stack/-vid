"""Modern war kit IV (PRO 4.24), the second half of the Syria kit: what the fall-of-Assad story still needed, kept general.

Flags (epic "flags" key, more options):
  {"design": "syria", "swap_to": "syria_rev", "swap_at": cue, "on": "citadel"}   the flag on the pole comes down and the new one goes
       up at the cue ("design" / "swap_to" take a flag design or a side: "regime", "opposition" ...). "on": "citadel" stands the pole
       on the top of the Aleppo citadel when the shot has "skyline": {"city": "aleppo"}; else "x" / "y" as before.
Map (geomap shots):
  "control":   {"side": "opposition", "base": "regime", "country": "Syria", "km": 70, "grow": 1.4, "alpha": .5}
               the side's area spreads from every city it holds or captures (it grows when the city falls), clipped to the country
  "spotlight": {"country": "Lebanon" | "city": .. | "lon"/"lat", "at": cue, "until": cue, "r": 150, "label": "وقف إطلاق النار"}
               the rest of the map goes dark: all eyes on one place
  "sneak":     {"from": "Idlib", "to": "Aleppo", "at": cue, "dur": 2.2, "side": "opposition"}   a thin dashed arrow, the move nobody saw
  (9:16) the map frame starts under the calendar / day counter / part card, map flags are bigger, names keep off the calendar.
Scenes (shot keys):
  "boarding":  {"who": "assad", "at": cue, "takeoff_at": cue, "night": true, "case": true, "sign": "قاعدة حميميم", "flag": "russia",
                "lights_off_at": cue}   a night runway: he walks to the parked plane with a suitcase, climbs the stairs, the door shuts,
               the plane rolls and lifts off (with "sign" / "flag" the place is an air base: hangars, a sign, a flag)
  "celebration": {"at": cue, "n": 9, "flag": "syria_rev", "time": "06:00 صباحاً", "confetti": true}   a square at dawn: a cheering crowd
               waving flags, a clock chip at the top
  "exec_office": {"x": 960, "flag": "syria", "portrait": "hafez", "spin_at": cue, "empty": false}   a ruler's office: desk, big chair,
               flag, a portrait on the wall; "spin_at": the empty chair turns by itself
Story keys:
  "subscribe": {"after": 9, "dur": 7.2, "y": .6, "w": .9, "file": "subscribe.mov"}   in every part the band where the subscribe button
               will go is kept free of texts after "after" seconds; `python3 -m engine cut <P>` cuts the parts and lays the button in
  "thumbs":    {"title": "سقوط الأسد", "sub": "12 يوماً هزّت دمشق", "hero": "assad", "city": "damascus", "flag": "syria_rev"}
               `python3 -m engine thumbs <P>` -> P/out/thumbs/<title>_الجزء_N.png (same design as before, only N changes)
Roles: assad (now tall, long neck, high forehead), assad_coat, sharaa (fighter), sharaa_suit, asma, assad_son, assad_daughter."""
import math
import os
import random
import skia
from .kit import (fp, sp, ink, shape, rect, circ, oval, label, linear, radial, fit_size, shade, lerp, K, ease, ease_out,
                  W, H, LW, INK, GOLD, NARROW, VW, make_look, draw_char, text_w, walk_legs)


def _vis_half(shot):
    from . import epic as EP; return EP._vis_half(shot)


def _floor(shot): return (getattr(shot, "info", None) or {}).get("floor") or 1010


def design_of(v):
    """A flag design from a design name or a side ("regime" -> "syria")."""
    if not v: return None
    from . import modern2 as MW2, epic as EP
    if v in MW2.FLAG_DESIGNS: return v
    fa = EP.faction(v) or {}; return fa.get("design")


# ================================================================== the cast (more of it)
ROLES = dict(
    assad=dict(outfit="suit", color="#2A2E38", tie="#2A3A5A", hair="short", hair_col="#3A3026", moustache="pencil", skin="fair", build="tall",
               neck=46, forehead=16, face_shape="long"),
    assad_coat=dict(outfit="winter", color="#2A2C32", hair="short", hair_col="#3A3026", moustache="pencil", skin="fair", build="tall", neck=46,
                    forehead=16, face_shape="long", scarf="#5A5A62"),
    sharaa_suit=dict(outfit="suit", color="#2E3036", tie="none", shirt="#EDEAE2", hair="short", hair_col="#1A1412", beard="full", skin="tan"),
    asma=dict(outfit="dress", color="#2E3A52", hair="bob", hair_col="#B8925A", skin="fair", build="slim", lashes=True),
    asma_coat=dict(outfit="winter", color="#5A4A42", hair="bob", hair_col="#B8925A", skin="fair", build="slim", lashes=True),
    assad_son=dict(outfit="winter", color="#2A3442", hair="short", hair_col="#2A2420", skin="fair", build="teen"),
    assad_daughter=dict(outfit="winter", color="#6A3A4A", hair="long", hair_col="#4A3628", skin="fair", build="teen", lashes=True))
ROLES_AR = {"أسماء": "asma", "أسماء الأسد": "asma", "زوجة الأسد": "asma", "ابن الأسد": "assad_son", "ابنة الأسد": "assad_daughter",
            "الشرع ببدلة": "sharaa_suit", "الأسد بمعطف": "assad_coat"}


def _register_roles():
    from . import kit_extra as KX, syria as SY
    for k, v in ROLES.items():
        KX.ROLES[k] = v; SY.SYRIA_ROLES[k] = v   # assad is replaced by the new, recognisable look
    for k, v in ROLES_AR.items(): KX.ROLE_AR.setdefault(k, v)


def _look(shot, who, default="assad"):
    from . import syria as SY; return SY._look(shot, who, default)


# ================================================================== 1. the flag swap on a pole
def flag_state(f, t):
    """-> (design, up 0..1) of a pole flag that may swap at "swap_at"."""
    d0 = design_of(f.get("design") or f.get("faction")); sw = f.get("_swap")
    ra = f.get("_raise"); up = 1.0 if ra is None else ease_out(K(t, ra, 1.6))
    if sw is None or t < sw: return d0, up
    if t < sw + 1.1: return d0, up * (1 - ease(K(t, sw, 1.0)))
    return design_of(f.get("swap_to")), ease_out(K(t, sw + 1.15, 1.4))


def citadel_top(shot):
    """Where a pole on the Aleppo citadel stands (the top of the second tower), or None."""
    o = getattr(shot, "city_sky", None)
    if not o or o.get("city") != "aleppo": return None
    from .syria import _floor as F
    s = float(o.get("s", .62 if NARROW else 1.0)); ms = s * (1.0 if not NARROW else .9); y = float(o.get("y", F(shot) - 230)); cx = 960 + float(o.get("dx", 0))
    return cx - 80 * ms, y - 420 * ms, ms


def flags_setup(shot):
    for f in getattr(shot, "flags_", []) or []:
        f["_swap"] = shot.cue(f["swap_at"]) if f.get("swap_at") is not None and f.get("swap_to") else None
        if f["_swap"] is not None: shot.events += [("whoosh", f["_swap"]), ("whoosh", f["_swap"] + 1.15), ("cheer", f["_swap"] + 2.0)]
        if f.get("on") == "citadel":
            ct = citadel_top(shot)
            if ct: f.setdefault("x", ct[0]); f.setdefault("y", ct[1]); f.setdefault("s", .55 * ct[2]); f.setdefault("h", 520)


# ================================================================== 2. the area a side holds, spreading on the map
def _km_units(km, lat): return km / 6371.0 / max(.2, math.cos(math.radians(lat)))


def map_control(dyn, c, t, px):
    """Called in map space (after overlays): the base side fills the country, the "side" spreads from its cities."""
    o = dyn.sp.get("control")
    if not o or getattr(dyn, "prov", None): return   # 4.25: provinces replace the spreading blobs
    from . import geo31, epic as EP
    o = {"side": o} if isinstance(o, str) else o
    side = o.get("side", "opposition"); names = geo31.group_countries(o.get("country", "Syria"))
    clip = skia.Path()
    for nm in names:
        rec = dyn.countries.get(nm)
        if rec is not None: clip.addPath(rec["path"])
    if clip.isEmpty(): return
    a = float(o.get("alpha", .5)); km = float(o.get("km", 85)); grow = float(o.get("grow", 1.4))
    c.save(); c.clipPath(clip, doAntiAlias=True)
    if o.get("base"):
        c.drawPath(clip, fp(EP.banner_color(o["base"]) or '#CE1126', int(255 * float(o.get("base_alpha", .22)))))
    blob = skia.Path(); edge = []
    for p in dyn.places:
        if p.get("flag") == side and t >= p["t"]: k = 1.0 if p.get("capture") in (None, side) else (1.0 - ease(K(t, p.get("ct", 1e9), .6)))
        elif p.get("capture") == side and p.get("ct") is not None and t >= p["ct"]: k = ease_out(K(t, p["ct"], grow))
        else: continue
        if k <= .01: continue
        from . import geo31 as G
        x, y = G.merc(p["lon"], p["lat"]); r = _km_units(float(p.get("km", km)), p["lat"]) * k
        blob.addCircle(x, y, r); edge.append((x, y, r))
        for j in range(5):   # a lumpy edge, not a perfect disc
            aa = j * 1.256 + (sum(map(ord, p.get("name_en", "") or "x")) % 7); blob.addCircle(x + math.cos(aa) * r * .55, y + math.sin(aa) * r * .55, r * .62)
    if not blob.isEmpty():
        b = skia.Op(blob, blob, skia.PathOp.kUnion_PathOp) or blob
        col = EP.banner_color(side) or '#007A3D'
        c.drawPath(b, fp(col, int(255 * a))); c.drawPath(b, ink(px(3.0), shade(col, .7), 230))
    c.restore()


# ================================================================== 2b. provinces (4.25): governorates coloured by who holds them
PROV_COL = {"regime": "#D7262E", "opposition": "#1F9D4C", "sdf": "#E2B53A", "neutral": "#9A9A9A",
            "houthi": "#C8323A", "government": "#2E8B3E", "stc": "#2F7FC4", "saleh": "#E58A2B", "contested": "#B9A27A"}
GOV_FILES = {"syria": "syria_gov.json", "yemen": "yemen_gov.json"}
_GOV = {}


def gov_data(country="Syria"):
    """A country's governorates: [{"id", "ar", "en", "rings"}] (Natural Earth admin-1, simplified). Syria (14), Yemen (21)."""
    key = str(country or "Syria").lower()
    if key not in _GOV:
        import json
        f = GOV_FILES.get(key)
        if not f: raise ValueError(f"no governorate data for '{country}'. Have: {', '.join(GOV_FILES)}")
        _GOV[key] = json.load(open(os.path.join(os.path.dirname(__file__), "data", f), encoding="utf-8"))["gov"]
    return _GOV[key]


def _ring_area_centroid(r):
    a = cx = cy = 0.0
    for (x0, y0), (x1, y1) in zip(r, r[1:] + r[:1]):
        f = x0 * y1 - x1 * y0; a += f; cx += (x0 + x1) * f; cy += (y0 + y1) * f
    if abs(a) < 1e-12: return 0.0, (r[0][0], r[0][1])
    return abs(a) / 2, (cx / (3 * a), cy / (3 * a))


def prov_time(tl, ev):
    """When a province event happens: "date" (one of the story's dates), or "at" (unit index / phrase / "12.5s")."""
    from . import series as SER, modern2 as MW2
    if ev.get("date") is not None:
        want = str(ev["date"])
        for d in (tl.story or {}).get("dates", []) or []:
            if str(d.get("date")) == want:
                at = d.get("at", 0); return float(at[:-1]) if isinstance(at, str) and at.endswith("s") else SER._at(tl, at)
        return None
    at = ev.get("at")
    if at is None: return None
    return float(at[:-1]) if isinstance(at, str) and at.endswith("s") else SER._at(tl, at)


def prov_setup(dyn, shot):
    """geomap "provinces": true (or {"names": false, "alpha": .5}) + story "provinces" -> dyn.prov."""
    o = dyn.sp.get("provinces"); cfg = (shot.tl.story or {}).get("provinces")
    if not o or not cfg: dyn.prov = None; return
    from . import geo31
    o = {} if o is True else dict(o); base = cfg.get("base", "regime"); side0 = {}; country = cfg.get("country", "Syria")
    for g in gov_data(country): side0[g["id"]] = base
    for sd, ids in (cfg.get("start") or {}).items():
        for i in ids: side0[i] = sd
    govs = []
    for g in gov_data(country):
        pth = skia.Path(); best = (0, None)
        for r in g["rings"]:
            pth.addPath(geo31._ring_path(r)); ar_, cc = _ring_area_centroid(r)
            if ar_ > best[0]: best = (ar_, cc)
        govs.append(dict(g, path=pth, area=best[0], cen=tuple((o.get("label_at") or cfg.get("label_at") or {}).get(g["id"]) or best[1])))
    govs.sort(key=lambda q: -q["area"])
    evs = []
    for ev in cfg.get("events", []) or []:
        te = prov_time(shot.tl, ev)
        if te is None: continue
        te += float(ev.get("delay", 0))
        # in step with a city of that province flipping its flag in this shot
        for p in dyn.places:
            if p.get("capture") == ev.get("side") and p.get("ct") is not None and abs(p["ct"] - te) < 30:
                g = next((q for q in govs if q["id"] == ev["gov"]), None)
                if g is not None and g["path"].contains(*geo31.merc(p["lon"], p["lat"])): te = p["ct"] + float(ev.get("delay", 0))
        evs.append((te, ev["gov"], ev.get("side", "opposition")))
    evs.sort()
    cols = dict(PROV_COL, **(cfg.get("colors") or {}))
    dyn.prov = dict(o=o, cfg=cfg, govs=govs, side0=side0, evs=evs, country=country, cols=cols)


def prov_state(dyn, gid, t):
    """(side before, side now, k 0..1 of the change in progress, t of the last change)."""
    P_ = dyn.prov; cur = P_["side0"].get(gid, "regime"); prev = cur; tc = None
    for te, g, sd in P_["evs"]:
        if g != gid or te > t: continue
        prev, cur, tc = cur, sd, te
    if tc is None: return cur, cur, 1.0, None
    return prev, cur, ease(K(t, tc, .9)), tc


def _mix(a, b, k):
    ca, cb = skia.Color4f(skia.Color(*_rgb(a))), skia.Color4f(skia.Color(*_rgb(b)))
    return tuple(int(255 * lerp(x, y, k)) for x, y in ((ca.fR, cb.fR), (ca.fG, cb.fG), (ca.fB, cb.fB)))


def _rgb(h):
    h = h.lstrip("#"); return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def map_provinces(dyn, c, t, px):
    """Map space: every governorate filled with its holder's colour; a captured one turns over in ~1 s with a white pulse."""
    P_ = getattr(dyn, "prov", None)
    if not P_: return
    a = float(P_["o"].get("alpha", P_["cfg"].get("alpha", .55)))
    from . import geo31
    clip = skia.Path()
    for nm in geo31.group_countries(P_.get("country", "Syria")):
        rec = dyn.countries.get(nm)
        if rec is not None: clip.addPath(rec["path"])
    c.save()
    if not clip.isEmpty(): c.clipPath(clip, doAntiAlias=True)
    for g in P_["govs"]:
        s0, s1, k, tc = prov_state(dyn, g["id"], t)
        CL = P_.get("cols", PROV_COL)
        col = _mix(CL.get(s0, s0), CL.get(s1, s1), k) if s0 != s1 else _rgb(CL.get(s1, s1))
        c.drawPath(g["path"], fp(col, int(255 * a)))
        if tc is not None and t - tc < 1.6:   # the moment it changes hands: a white flash fading out
            fl = math.sin(math.pi * min(1.0, (t - tc) / 1.6)); c.drawPath(g["path"], fp((255, 255, 255), int(120 * fl)))
            c.drawPath(g["path"], ink(px(6), (255, 255, 255), int(230 * fl)))
    for g in P_["govs"]: c.drawPath(g["path"], ink(px(2.2), (255, 255, 255), 170))
    c.restore()


def map_prov_names(dyn, c, v, t, occ):
    """Screen space: each governorate's Arabic name at its centre (skipped where it would sit on a city name or a card)."""
    P_ = getattr(dyn, "prov", None)
    if not P_ or not P_["o"].get("names", P_["cfg"].get("names", True)): return
    shown = {(p.get("label") or p.get("name_ar") or p.get("name") or "") for p in dyn.places}
    for g in P_["govs"]:
        b = g["path"].computeTightBounds(); (x0, y0), (x1, y1) = v.uxy(b.left(), b.top()), v.uxy(b.right(), b.bottom())
        if abs(x1 - x0) < 46 * (1.0 if NARROW else 1.4): continue      # too small on screen (Damascus city, Quneitra)
        x, y = v.xy(*g["cen"]); nm = g["ar"]
        if any(nm == s_ for s_ in shown): continue                       # the city of the same name is already labelled
        sz = 30 if NARROW else 40; tw = text_w(nm, sz); r = (x - tw / 2 - 6, y - sz * .9, x + tw / 2 + 6, y + sz * .35)
        if r[0] < 960 - (VW / 2 if NARROW else 960) + 4 or r[2] > 960 + (VW / 2 if NARROW else 960) - 4: continue
        if any(not (r[2] < q[0] or r[0] > q[2] or r[3] < q[1] or r[1] > q[3]) for q in occ): continue
        label(c, nm, x, y, sz, '#FFFFFF', align='center', stroke=7, stroke_col=(20, 16, 14), skew=0); occ.append(r)
    prov_legend(dyn, c, t, occ)


def prov_legend(dyn, c, t, occ):
    """Screen space: story provinces "legend": {"houthi": "الحوثيون", "government": "الحكومة"} -> colour keys, bottom right."""
    P_ = getattr(dyn, "prov", None); lg = (P_ or {}).get("cfg", {}).get("legend")
    if not lg or P_["o"].get("legend") is False: return
    sz = 28 if NARROW else 34; rows = list(lg.items()); w = max(text_w(v, sz) for _, v in rows) + 34 + sz
    x1 = (960 + VW / 2 - 24) if NARROW else W - 40; y1 = H - (300 if NARROW else 150); h = len(rows) * sz * 1.45 + 24
    x0, y0 = x1 - w, y1 - h
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x0, y0, x1, y1), 14, 14), fp('#000000', 175))
    for i, (sd, txt) in enumerate(rows):
        yy = y0 + 12 + i * sz * 1.45; col = P_["cols"].get(sd, sd)
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x1 - 16 - sz, yy + 6, x1 - 16, yy + 6 + sz * .9), 6, 6), fp(col, 235))
        label(c, txt, x1 - 26 - sz, yy + sz * 1.0, sz, '#FFFFFF', align='right', skew=0)
    occ.append((x0, y0, x1, y1))


# ================================================================== 3. 9:16 maps: under the calendar, bigger flags
def date_card_bottom(tl):
    """The lowest y (screen) the calendar + its label + the day counter reach, or 0 when the story has no dates."""
    st = tl.story or {}
    from . import modern2 as MW2
    if not MW2.date_spans(tl) and not st.get("years"): return 0
    w = (st.get("date_card") or {}).get("w", 132 if NARROW else 150); h = 34 + w * 1.18 + 12
    if any(d[2] for d in MW2.date_spans(tl)): h += w * .2 * 1.5 + 8
    if st.get("day_count"): h += w * .2 * 1.55 + 8
    return h + 8


def date_card_rect(tl):
    b = date_card_bottom(tl)
    if not b: return None
    w = ((tl.story or {}).get("date_card") or {}).get("w", 132 if NARROW else 150); return (0, 0, 24 + max(w, w * 1.45) + 10, b)


def narrow_box(tl, nb):
    """The 9:16 map frame: below the calendar and the part card, down to the captions."""
    if not NARROW: return nb
    from . import series as SER
    top = max(nb[1], date_card_bottom(tl) + 14, (SER.bottom(tl) + 24) if (tl.story or {}).get("parts") else 0)
    if top <= nb[1]: return nb
    return (nb[0], top, nb[2], 1000 if (tl.story or {}).get("captions") is False else 900)


def occ_rects(dyn):
    """Screen rectangles (design coordinates) the map labels keep off: the calendar block."""
    r = date_card_rect(dyn.s.tl)
    if not r: return []
    x0 = 960 - (VW / 2 if NARROW else 960); return [(x0 + r[0], r[1], x0 + r[2], r[3])]


FLAG_K = 1.25 if NARROW else 1.0


# ================================================================== 9. map spotlight + the sneaky arrow
def _where(o):
    from . import geo31
    if o.get("country"):
        b = geo31.bbox_of_country(geo31.group_countries(o["country"])[0], 0); return ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)
    p = geo31.resolve_place(o); return p["lon"], p["lat"]


def map_setup(dyn, shot):
    sp_ = dyn.sp
    o = sp_.get("spotlight")
    if o:
        o = dict(o); o["_ll"] = _where(o); o["_t"] = shot.cue(o.get("at"), .1); o["_t1"] = shot.cue(o.get("until"), 1.0) if o.get("until") is not None else None
        dyn.spot = o; shot.events.append(("whoosh", o["_t"]))
    else: dyn.spot = None
    s = sp_.get("sneak")
    if s:
        s = dict(s); s["_a"] = _where({"city": s["from"]} if isinstance(s["from"], str) else s["from"]); s["_b"] = _where({"city": s["to"]} if isinstance(s["to"], str) else s["to"])
        s["_t"] = shot.cue(s.get("at"), .3); dyn.sneak = s
    else: dyn.sneak = None


def map_extras(dyn, c, v, t):
    """Screen space, after the markers: the sneaky arrow (under the dark), then the spotlight."""
    from . import epic as EP
    s = getattr(dyn, "sneak", None)
    if s and t >= s["_t"]:
        u = ease(K(t, s["_t"], float(s.get("dur", 2.2)))); (ax, ay), (bx, by) = v.xy(*s["_a"]), v.xy(*s["_b"])
        col = EP.banner_color(s.get("side", "opposition")) or '#007A3D'; ex, ey = lerp(ax, bx, u), lerp(ay, by, u)
        pth = skia.Path(); pth.moveTo(ax, ay); mx_, my_ = (ax + ex) / 2 - (ey - ay) * .25, (ay + ey) / 2 + (ex - ax) * .25; pth.quadTo(mx_, my_, ex, ey)
        pa = ink(7 * FLAG_K, col, 230); pa.setPathEffect(skia.DashPathEffect.Make([18 * FLAG_K, 12 * FLAG_K], 0)); c.drawPath(pth, pa)
        if u > .05:
            ang = math.atan2(ey - my_, ex - mx_); hd = skia.Path(); L = 26 * FLAG_K
            hd.moveTo(ex + math.cos(ang) * L * .6, ey + math.sin(ang) * L * .6)
            for da in (2.5, -2.5): hd.lineTo(ex + math.cos(ang + da) * L, ey + math.sin(ang + da) * L)
            hd.close(); c.drawPath(hd, fp(col, 240))
    o = getattr(dyn, "spot", None)
    if o and t >= o["_t"]:
        k = ease(K(t, o["_t"], .6))
        if o["_t1"] is not None: k *= 1 - ease(K(t, o["_t1"], .5))
        if k <= .01: return
        x, y = v.xy(*o["_ll"]); r = float(o.get("r", 150)) * (1.0 if not NARROW else .8) * lerp(1.6, 1.0, k)
        dark = skia.Path(); dark.addRect(skia.Rect(-2000, -2000, W + 2000, H + 2000)); hole = skia.Path(); hole.addCircle(x, y, r)
        c.drawPath(skia.Op(dark, hole, skia.PathOp.kDifference_PathOp), fp((0, 0, 0), int(170 * k)))
        c.drawCircle(x, y, r, ink(6, '#FFE08A', int(230 * k))); c.drawCircle(x, y, r + 14, ink(2, '#FFE08A', int(120 * k)))
        txt = o.get("label")
        if txt:
            sz = fit_size(txt, 46, (VW if NARROW else 900) * .8); tw = text_w(txt, sz); ly = y + r + 26
            if ly + sz * 1.5 > H - 60: ly = y - r - 26 - sz * 1.5
            lx = max(960 - (VW / 2 if NARROW else 960) + 20 + tw / 2 + 20, min(x, 960 + (VW / 2 if NARROW else 960) - 20 - tw / 2 - 20))
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(lx - tw / 2 - 20, ly, lx + tw / 2 + 20, ly + sz * 1.45), 12, 12), fp('#000000', int(220 * k)))
            label(c, txt, lx, ly + sz * 1.08, sz, '#FFE08A', align='center', skew=0, alpha=k)


# ================================================================== 4. the night boarding (and the air base)
def _runway(c, shot, o, t, fl, hw, night):
    sky_ = [(10, 14, 30), (30, 36, 62)] if night else [(120, 170, 220), (220, 230, 236)]; sky = [skia.Color(*q) for q in sky_]
    c.drawRect(skia.Rect(-2000, -2000, W + 2000, fl - 150), sp(linear(0, 0, 0, fl - 150, sky)))
    if night:
        r = random.Random(5)
        for _ in range(70): c.drawCircle(r.uniform(960 - hw - 50, 960 + hw + 50), r.uniform(20, fl - 300), r.uniform(1.2, 2.6), fp('#FFFFFF', r.randint(90, 220)))
        c.drawCircle(960 + hw * .55, 200, 46, fp('#EDEAD8')); c.drawCircle(960 + hw * .55 + 18, 190, 42, fp(sky_[0]))
    hy = fl - 150
    if o.get("sign") or o.get("flag"):   # an air base: hangars on the horizon
        for i, hx in enumerate((-.8, -.25, .35)):
            x = 960 + hw * hx; w_ = 220 * (.7 if NARROW else 1)
            p = skia.Path(); p.moveTo(x - w_, hy); p.cubicTo(x - w_, hy - 150, x + w_, hy - 150, x + w_, hy); p.close(); shape(c, p, '#1E2228' if night else '#8A9098', LW * .4)
            rect(c, x - w_ * .45, hy - 70, x + w_ * .45, hy, '#121418' if night else '#5A6068', LW * .3)
    c.drawRect(skia.Rect(-2000, hy, W + 2000, H + 2000), fp('#14161A' if night else '#5E6266'))
    c.drawRect(skia.Rect(-2000, hy, W + 2000, hy + 14), fp('#2A3A2A' if night else '#7A8A5A'))
    y1 = fl + 30
    for i in range(-12, 30): c.drawRect(skia.Rect(i * 170 - (t * 0) % 170, y1 - 6, i * 170 + 90, y1 + 6), fp('#E8E4D0', 200))   # the centre line
    for i in range(-12, 30):   # the edge lights blink in a chase toward the take-off end
        x = i * 120; on = night and (int(t * 8) - i) % 6 == 0
        for yy in (hy + 30, H - 20):
            c.drawCircle(x, yy, 6, fp('#FFD27A' if (yy < H - 30) else '#FF6A40', 230)); c.drawCircle(x, yy, 22, fp('#FFD27A', 90 if on else 30, blur=8))
    if o.get("sign"):
        txt = o["sign"]; sz = fit_size(txt, 44, hw * 1.1); tw = text_w(txt, sz); sx = 960 - hw * .45; sy = hy - 210
        c.drawLine(sx - tw * .3, sy + sz * 1.5, sx - tw * .3, hy, ink(8, '#3A3E44')); c.drawLine(sx + tw * .3, sy + sz * 1.5, sx + tw * .3, hy, ink(8, '#3A3E44'))
        rect(c, sx - tw / 2 - 22, sy, sx + tw / 2 + 22, sy + sz * 1.5, '#E8E6DE', LW * .4, r=8); label(c, txt, sx, sy + sz * 1.1, sz, '#1A1A20', align='center', skew=0)
    if o.get("flag"):
        from . import modern2 as MW2
        fx = 960 + hw * .72; c.drawLine(fx, hy + 6, fx, hy - 330, ink(8, '#9A9AA2')); MW2.mini_flag(c, design_of(o["flag"]), fx, hy - 326, t, s=.9 if NARROW else 1.1, d=-1)


def boarding_geom(shot, o):
    hw = _vis_half(shot); fl = _floor(shot); ps = float(o.get("s", 1.35 if NARROW else 1.1))
    dx_ = 960 + hw * float(o.get("door_x", .12 if NARROW else -.05))   # the door; the plane's nose points left, its tail runs off the frame
    px = dx_ + 250 * ps; py = fl - 62 * ps - 8
    door = (dx_, py - 34 * ps); foot = (door[0] - 190 * ps, fl)
    return hw, fl, ps, px, py, door, foot


def boarding_times(shot, o):
    t0 = o["_t"]; hw, fl, ps, px, py, door, foot = boarding_geom(shot, o)
    walk = abs(foot[0] - (960 - hw - 120)) / 230.0; climb = 1.6   # about 230 px / s
    if o.get("_off_t") is not None:   # he must be inside before the plane rolls: walk faster if the shot is short
        k = min(1.0, max(.25, (o["_off_t"] - t0 - .9) / (walk + climb + .5))); walk *= k; climb *= k
    t_foot = t0 + walk; t_door = t_foot + climb; t_shut = t_door + .5
    t_off = o.get("_off_t") if o.get("_off_t") is not None else t_shut + 1.0
    return t_foot, t_door, t_shut, t_off


def boarding_draw(c, shot, o, t):
    night = bool(o.get("night", True)); hw, fl, ps, px, py, door, foot = boarding_geom(shot, o)
    _runway(c, shot, o, t, fl, hw, night)
    t_foot, t_door, t_shut, t_off = boarding_times(shot, o)
    from .syria import cargo_shape
    # the plane: still, then rolling left (accelerating), then lifting off
    g = max(0.0, t - t_off); dx = -110 * g * g; lift = max(0.0, g - 2.2); dy = -120 * lift * lift; rot = -min(9.0, lift * 7)
    off = o.get("_lights_off"); lights = off is None or t < off
    c.save(); c.translate(px + dx, py + dy); c.rotate(rot); c.scale(-ps, ps); cargo_shape(c, t, lights, o.get("color", '#B4BCB8' if night else '#8A948E'))
    shut = K(t, t_shut - .45, .45)
    dw = 46; rect(c, 250 - dw, -34, 250 + dw, 34, '#F2E2B0' if night else '#2A2A2E', LW * .4, r=6)   # the open door (lit from inside)
    if shut > 0: rect(c, 250 - dw, -34, 250 - dw + 2 * dw * ease(shut), 34, shade(o.get("color", '#8A948E'), .9), LW * .4, r=6)
    rect(c, -100, 40, 40, 62, '#2A2A2E', 0, r=10)
    for wx in (-60, 0, 330): circ(c, wx, 70, 16, '#1A1A1E', LW * .4)
    c.restore()
    _stairs(c, door, foot, ps)   # the stairs stand in front of the fuselage, up to the door (left on the tarmac when it rolls)
    if g > 0 and lift < .3:   # engine heat / dust behind it on the roll
        for j in range(4): c.drawCircle(px + dx + 520 * ps + j * 60, fl - 20, (30 + j * 18) * ps * 2, fp('#8A8A8A' if not night else '#3A3A40', int(60 * min(1, g)), blur=12))
    # the man with his suitcase
    if night and K(t, t_shut - .45, .45) < 1:   # light spilling from the open door
        c.drawCircle(door[0], door[1], 90 * ps, fp('#F2E2B0', 50, blur=30))
    if t < t_shut - .3:
        look = _look(shot, o.get("who"), "assad"); cs = float(o.get("cs", .3 if NARROW else .34))
        x0 = 960 - hw - 120
        if t < o["_t"]: x, y, ph, k = x0, fl, None, 0.0
        elif t < t_foot: u = K(t, o["_t"], t_foot - o["_t"]); x, y, ph = lerp(x0, foot[0], u), fl, (t - o["_t"]) * 7
        else:
            u = K(t, t_foot, t_door - t_foot); x, y, ph = lerp(foot[0], door[0] - 10 * ps, u), lerp(fl, door[1] + 34 * ps, u), (t - t_foot) * 6
        a_ = 1.0 - K(t, t_door, .3)
        if a_ > .02:
            if a_ < 1: c.saveLayerAlpha(None, int(255 * a_))
            bob = 6 * abs(math.sin(ph)) if ph is not None else 0
            draw_char(c, x, y, cs, look, face=.55, eyes='dot', mouth='flat', brow=-.2, arms=('down', 'down'), legs=walk_legs(ph) if ph is not None else None, bob=bob, clock=t)
            if o.get("case", True):   # the suitcase in his left hand (on the far side: drawn in front, low)
                hx, hy = x - 96 * cs * 1.14 * .9, y - 168 * cs * 1.14 + 10 * cs
                rect(c, hx - 34 * cs, hy, hx + 38 * cs, hy + 70 * cs, '#4A3A2A', LW * .5, r=6); c.drawLine(hx - 8 * cs, hy, hx - 8 * cs, hy - 14 * cs, ink(5 * cs + 1))
            if a_ < 1: c.restore()


def _stairs(c, door, foot, ps):
    (dx, dy), (fx, fy) = door, foot; n = 9
    side = skia.Path(); side.moveTo(fx, fy); side.lineTo(dx, dy + 34 * ps); side.lineTo(dx, fy); side.close(); shape(c, side, '#C8C8C0', LW * .4)
    for i in range(1, n):
        u = i / n; x = lerp(fx, dx, u); y = lerp(fy, dy + 34 * ps, u); c.drawLine(x, y, x + (dx - fx) / n, y, ink(5, '#5A5A60'))
    c.drawLine(fx, fy - 70 * ps, dx, dy + 34 * ps - 70 * ps, ink(5, '#8A8A90')); c.drawLine(fx, fy, fx, fy - 70 * ps, ink(5, '#8A8A90'))
    for wx in (fx + 30 * ps, dx - 30 * ps): circ(c, wx, fy - 12 * ps, 14 * ps + 3, '#2A2A2E', LW * .3)


# ================================================================== 8. the dawn celebration
def celebration_draw(c, shot, o, t):
    hw = _vis_half(shot); fl = _floor(shot); n = int(o.get("n", 7 if NARROW else 11)); t0 = o["_t"]; k = ease(K(t, t0, .6))
    if k <= 0: return
    from . import modern2 as MW2
    des = design_of(o.get("flag", "syria_rev")); r = random.Random(13); s0 = .3 if NARROW else .36
    roles = ["opp_fighter", "detainee", "opp_fighter_b", "detainee_b", "sy_official"]
    for row in (1, 0):   # the back row first, smaller and higher
        m = n if row == 0 else n - 2
        for i in range(m):
            x = 960 + (i - (m - 1) / 2) * (2 * hw * .92 / max(1, m - 1)) + (30 if row else 0); s = s0 * (.82 if row else 1.0)
            y = fl - (90 if row else 0) + 20; jump = abs(math.sin(t * 5 + i * 1.7)) * 26 * s * k
            look = make_look({"role": roles[(i + row) % len(roles)]}); up = ('cheer', 'down') if (i + row) % 2 else ('down', 'cheer')
            draw_char(c, x, y - jump, s, look, face=r.uniform(-.3, .3), eyes='closed' if i % 3 == 0 else 'dot', mouth='open', brow=.4, arms=up, clock=t)
            if (i + row) % 2 == 0 or row == 0:   # a flag on a stick in the raised hand
                side = -1 if up[0] == 'cheer' else 1; hx = x + side * 152 * s * 1.0; hy = y - jump - 350 * s
                c.drawLine(hx, hy, hx, hy - 260 * s, ink(5, '#6A5A44')); MW2.mini_flag(c, des, hx, hy - 258 * s, t + i, s=s * 1.7, d=side)
    if o.get("confetti", True):
        rr = random.Random(21); cols = ['#007A3D', '#FFFFFF', '#CE1126', '#FFD54A']
        for j in range(60):
            x = 960 + rr.uniform(-1, 1) * hw; sp_ = rr.uniform(120, 260); y = (rr.uniform(0, H) + (t - t0) * sp_) % (fl + 50) - 40
            c.save(); c.translate(x + math.sin(t * 3 + j) * 20, y); c.rotate((t * 200 + j * 37) % 360); c.drawRect(skia.Rect(-7, -4, 7, 4), fp(cols[j % 4], int(230 * k))); c.restore()
    txt = o.get("time")
    if txt:   # the clock chip at the top
        sz = fit_size(txt, 54, hw * 1.3); tw = text_w(txt, sz) + sz * 1.4; cx = 960; cy = float(o.get("chip_y", max(150, date_card_bottom(shot.tl) + sz + 20) if NARROW else 150))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(cx - tw / 2 - 20, cy - sz, cx + tw / 2 + 20, cy + sz * .6), 16, 16), fp('#000000', int(215 * k)))
        ccx = cx + tw / 2 - sz * .45; ccy = cy - sz * .2; rr_ = sz * .42
        c.drawCircle(ccx, ccy, rr_, ink(4, '#FFD27A', int(255 * k))); c.drawLine(ccx, ccy, ccx, ccy - rr_ * .7, ink(4, '#FFD27A', int(255 * k))); c.drawLine(ccx, ccy, ccx + rr_ * .5, ccy, ink(4, '#FFD27A', int(255 * k)))
        label(c, txt, cx - sz * .35, cy + sz * .28, sz, '#FFFFFF', align='center', skew=0, alpha=k)


# ================================================================== 10. the office
def office_draw(c, shot, o, t):
    hw = _vis_half(shot); fl = _floor(shot); x = float(o.get("x", 960)); s = float(o.get("s", .62 if NARROW else .9))
    c.drawRect(skia.Rect(-2000, -2000, W + 2000, fl), fp('#4A3424'))
    for i in range(-8, 30): c.drawLine(i * 160, 0, i * 160, fl, ink(3, '#3A2618'))
    c.drawRect(skia.Rect(-2000, fl - 160, W + 2000, fl - 150), fp('#2A1A10'))
    c.drawRect(skia.Rect(-2000, fl, W + 2000, H + 2000), fp('#6A1E22')); c.drawRect(skia.Rect(-2000, fl, W + 2000, fl + 8), fp('#2A1010'))
    look = _look(shot, o.get("portrait"), "hafez")   # the portrait on the wall
    pw, ph = 120 * s, 150 * s; ppx, ppy = x + float(o.get("portrait_dx", 0 if not NARROW else 0)), fl - 1010 * s
    rect(c, ppx - pw - 16 * s, ppy - ph - 16 * s, ppx + pw + 16 * s, ppy + ph + 16 * s, '#B8902A', LW * .6, r=4)
    c.save(); c.clipRect(skia.Rect(ppx - pw, ppy - ph, ppx + pw, ppy + ph)); c.drawRect(skia.Rect(ppx - pw, ppy - ph, ppx + pw, ppy + ph), fp('#C8C2B4'))
    ps = .78 * s; draw_char(c, ppx, ppy - 20 * s + 419 * ps, ps, look, face=0, eyes='dot', mouth='flat', brow=-.1); c.restore()
    if o.get("flag", "syria"):   # the flag on its stand by the desk
        from . import modern2 as MW2
        fx = x - 430 * s; c.drawLine(fx, fl, fx, fl - 620 * s, ink(9 * s + 2, '#C8A84A'))
        n = 10; fw, fh = 230 * s, 150 * s; top = fl - 600 * s
        pt = [(fx + fw * i / n, top + math.sin(t * 2 - i * .5) * 6 * s * i / n + 40 * s * (i / n) ** 2) for i in range(n + 1)]
        pb = [(fx + fw * .8 * i / n, top + fh + math.sin(t * 2 - i * .5 + .3) * 6 * s * i / n + 110 * s * (i / n) ** 1.5) for i in range(n + 1)]
        MW2.flag_cloth(c, design_of(o.get("flag", "syria")), pt, pb, s)
    # the big chair (it turns when "spin_at" comes)
    sa = o.get("_spin"); g = (t - sa) if (sa is not None and t >= sa) else 0.0
    turn = math.cos(g * 7.0) * math.exp(-g * .45) if g > 0 else 1.0
    cw = 150 * s * max(.12, abs(turn)); col = '#3A1E16' if turn > 0 else '#2A140E'
    rect(c, x - cw, fl - 560 * s, x + cw, fl - 250 * s, col, LW * .6 * s + 2, r=40 * s)
    if abs(turn) > .5:
        for k in range(3): c.drawCircle(x - cw * .6 + k * cw * .6, fl - 470 * s, 7 * s, fp('#B8902A'))
    c.drawLine(x, fl - 250 * s, x, fl - 120 * s, ink(12 * s + 2, '#2A2A2E'))
    # the desk in front of the chair
    rect(c, x - 330 * s, fl - 300 * s, x + 330 * s, fl - 270 * s, '#5A3A22', LW * .6 * s + 2, r=6)
    rect(c, x - 310 * s, fl - 270 * s, x + 310 * s, fl, '#4A2E1A', LW * .6 * s + 2, r=4)
    for k in (-1, 1): rect(c, x + k * 160 * s - 110 * s, fl - 240 * s, x + k * 160 * s + 110 * s, fl - 40 * s, '#3E2614', LW * .3 * s + 1, r=4)
    rect(c, x - 230 * s, fl - 330 * s, x - 120 * s, fl - 300 * s, '#E8E4D6', LW * .3 * s + 1)          # papers
    c.drawLine(x + 180 * s, fl - 300 * s, x + 200 * s, fl - 380 * s, ink(6 * s + 1, '#B8902A')); oval(c, x + 170 * s, fl - 400 * s, x + 260 * s, fl - 360 * s, '#E8D48A', LW * .3 * s + 1)   # the lamp


# ================================================================== 7. the subscribe band
def subscribe_cfg(tl):
    o = (tl.story or {}).get("subscribe")
    if not o: return None
    o = {} if o is True else dict(o); o.setdefault("after", 9.0); o.setdefault("y", .6); o.setdefault("w", .6); o.setdefault("aspect", .32)
    o.setdefault("speed", 1.6); o.setdefault("dur", 7.2 / float(o["speed"]))
    return o


def subscribe_zones(tl, sw, sh_):
    """[(screen rect, t0, t1)]: where the subscribe button will be laid in, in every part (or once for a film without parts)."""
    o = subscribe_cfg(tl)
    if not o or not o.get("clear"): return []   # 4.24.1: by default nothing moves for the button; `cut` times it into a free gap
    from . import series as SER
    starts = [q[0] for q in SER.spans(tl)] if (tl.story or {}).get("parts") else [0.0]
    bw = sw * float(o["w"]); bh = bw * float(o["aspect"]); cy = sh_ * float(o["y"])
    r = ((sw - bw) / 2, cy - bh / 2, (sw + bw) / 2, cy + bh / 2)
    return [(r, s0 + float(o["after"]) - .3, s0 + float(o["after"]) + float(o["dur"]) + .3) for s0 in starts]


# ================================================================== hooks
def setup(shot):
    sp_ = shot.spec
    def on(k):
        v = sp_.get(k); return {} if v is True or v == {} else (v if v else None)
    flags_setup(shot)
    o = on("boarding"); shot.boarding = dict(o) if o is not None else None
    if shot.boarding is not None:
        b = shot.boarding; b["_t"] = shot.cue(b.get("at"), .05)
        b["_off_t"] = shot.cue(b["takeoff_at"]) if b.get("takeoff_at") is not None else None
        b["_lights_off"] = shot.cue(b["lights_off_at"]) if b.get("lights_off_at") is not None else None
        tf, td, ts, to = boarding_times(shot, b)
        shot.events += [("step", b["_t"] + .2 + i * .5) for i in range(int((tf - b["_t"]) / .5))] + [("steel_door", ts - .3), ("cargo", to - .4), ("jet", to + 1.6)]
    o = on("celebration"); shot.celebration = dict(o) if o is not None else None
    if shot.celebration is not None:
        shot.celebration["_t"] = shot.cue(shot.celebration.get("at"), .02); shot.events += [("cheer", shot.celebration["_t"] + .1), ("cheer", shot.celebration["_t"] + 2.6)]
    o = on("exec_office"); shot.exec_office = dict(o) if o is not None else None
    if shot.exec_office is not None:
        e = shot.exec_office; e["_spin"] = shot.cue(e["spin_at"]) if e.get("spin_at") is not None else None
        if e["_spin"] is not None: shot.events.append(("whoosh", e["_spin"]))
    from . import yemen as YE; YE.setup(shot)   # 4.26


def draw_pre(shot, c, t):
    if getattr(shot, "exec_office", None) is not None: office_draw(c, shot, shot.exec_office, t)
    if getattr(shot, "boarding", None) is not None: boarding_draw(c, shot, shot.boarding, t)
    from . import yemen as YE; YE.draw_pre(shot, c, t)   # 4.26


def draw_post(shot, c, t):
    if getattr(shot, "celebration", None) is not None: celebration_draw(c, shot, shot.celebration, t)
    from . import yemen as YE; YE.draw_post(shot, c, t)   # 4.26


_register_roles()
from . import yemen as _YE  # noqa: E402,F401  (4.26: Yemen roles, chapters, fact stamps)
