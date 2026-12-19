"""geomap: a real map. Country borders, cities, routes and highlights are placed by latitude / longitude, so it is accurate
for whatever the story talks about. Also reached through `"kind": "map"` when the shot gives `region`, `bbox` or cities by name.

{ "kind": "geomap", "s": [3],
  "region": "arabia",                       # world | arabia | gulf | middle_east | mena | levant | egypt | africa | europe | mediterranean | silk_road | asia | usa ...
  "bbox": [west, south, east, north],       # or your own box instead of region (omit both: the map fits your places)
  "style": "modern",                        # modern | paper | dark | night
  "places": ["Riyadh", {"city": "Jeddah", "at": "جدة"}, {"name": "My town", "lat": 24.5, "lon": 39.6, "label": "بلدتي"}],
  "route": true, "route_style": "dots",     # dots | line | dash | sea     ("route": false = markers only)
  "vehicle": "camel",                       # camel | horse | ship | plane | car | train
  "highlight": ["Saudi Arabia", {"country": "Egypt", "color": "#E8503A", "at": "مصر"}],
  "country_labels": true,                   # country names (true | false | "auto"); "labels" stays the usual pop-up words
  "arrows": [ ... see engine/marks.py ] }
"""
import math
import skia
from .kit import *
from . import geo
from . import i18n
from .shots import Shot, Map, PADX, PADY, colr
from .fx import poplabel

BOX = (70, 100, 1850, 880)


def _path(view, rings, bb=None):
    p = skia.Path()
    for ring in rings:
        if bb is not None:  # skip rings wholly outside the (padded) view
            lons = [q[0] for q in ring]; lats = [q[1] for q in ring]
            if max(lons) < bb[0] or min(lons) > bb[2] or max(lats) < bb[1] or min(lats) > bb[3]: continue
        first = True; prev = None
        for (lo, la) in ring:
            if prev is not None and abs(lo - prev) > 180: first = True
            x, y = view.xy(lo, la)
            if first: p.moveTo(x, y); first = False
            else: p.lineTo(x, y)
            prev = lo
        p.close()
    return p


def _bez(p0, p1, bend):
    mx, my = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2; dx, dy = p1[0] - p0[0], p1[1] - p0[1]; d = math.hypot(dx, dy) or 1
    nx, ny = dy / d, -dx / d
    if ny > 0: nx, ny = -nx, -ny  # bulge upwards
    cx, cy = mx + nx * d * bend, my + ny * d * bend
    return lambda f: ((1 - f) ** 2 * p0[0] + 2 * (1 - f) * f * cx + f * f * p1[0], (1 - f) ** 2 * p0[1] + 2 * (1 - f) * f * cy + f * f * p1[1])


class GeoMap(Shot):
    kind = "geomap"; vig = .5; mk_in_world = True

    def __init__(self, *a):
        super().__init__(*a); sp = self.spec; self.setname = "geomap"; self.dark_ok = False
        from . import shots_geo31
        self.dyn = None
        if shots_geo31.is_dynamic(sp):  # PRO 3.1: continuous camera, routes, new styles, fills (everything else below is the PRO 3.0 static path)
            nb = (960 - self.cw / 2 + 10, 150, 960 + self.cw / 2 - 10, 800)
            if NARROW and (sp.get("journey") or sp.get("era")):   # vertical journey / historical map: use the tall frame, under the part card
                from . import series as SER
                nb = (nb[0], max(150, SER.bottom(self.tl) + 24), nb[2], 1000 if (self.tl.story or {}).get("captions") is False else 900)
            if NARROW and not (sp.get("journey") or sp.get("era")):
                from . import syria2 as SY2; nb = SY2.narrow_box(self.tl, nb)   # 4.24: under the calendar / day counter / part card
            self.box = tuple(sp.get("box", BOX if not NARROW else nb)); self.rt = self.cue(sp.get("at"), .15); self.mk = []; self.marks = []
            self.lang = i18n.LANG; self.time = "day"; self.night = False; self.view = geo.View(geo.REGIONS["world"], self.box, None)
            self.dyn = shots_geo31.Dyn(self); self.style = self.dyn.style; return
        self.style = STY = geo.STYLES.get(sp.get("style", "modern"), geo.STYLES["modern"]); self.time = sp.get("time", "day"); self.night = False
        self.lang = i18n.LANG
        self.places = [geo.resolve_place(p) for p in sp.get("places", [])]
        if sp.get("bbox"): bbox = tuple(sp["bbox"])
        elif sp.get("region"): bbox = geo.region_box(sp["region"])
        elif self.places: bbox = geo.bbox_for_places(self.places, sp.get("pad", .3))
        else: bbox = geo.REGIONS["world"]
        self.box = tuple(sp.get("box", BOX if not NARROW else (960 - self.cw / 2 + 10, 150, 960 + self.cw / 2 - 10, 800)))
        self.view = geo.View(bbox, self.box, sp.get("projection"))
        n = len(self.places); self.rt = self.cue(sp.get("at"), .15); self.dur = max(1.2, min(3.2, (self.t1 - self.rt) * .7))
        for i, p in enumerate(self.places):
            p["xy"] = self.view.xy(p["lon"], p["lat"])
            p["t"] = self.cue(p["at"], .1) if p.get("at") else (self.rt + (self.dur * i / max(1, n - 1) if sp.get("route", True) else .25 * i))
            self.events.append(("pop", p["t"]))
        self.route_on = sp.get("route", n > 1) and n > 1
        self._place_labels()
        if self.route_on: self.events.append(("whoosh", self.rt))
        # highlights (animated overlay)
        self.hi = []
        for h in sp.get("highlight", []):
            h = {"country": h} if isinstance(h, str) else dict(h); key = geo.country_key(h["country"])
            if key is None: raise ValueError(f"unknown country '{h['country']}' in highlight")
            rec = next(c for c in geo.countries() if c["n"] == key)
            h.update(key=key, path=_path(self.view, rec["r"]), t=self.cue(h.get("at"), .08 + .12 * len(self.hi)), col=h.get("color") or STY["hi"]); self.hi.append(h)
            if h.get("at"): self.events.append(("pop", h["t"]))
        self.marks = sp.get("arrows", [])
        from . import marks as M
        self.mk = [M.prepare(self, m) for m in self.marks]

    # ---- static base map (cached)
    def build_bg(self, c):
        if self.dyn is not None: c.drawRect(skia.Rect(-900, -700, W + 900, H + 700), fp(self.style["ocean"])); self.info = dict(floor=None, ambient=None, lights=[], bulbs=[]); return
        S = self.style; v = self.view; bb = (v.bbox[0] - 40, v.bbox[1] - 40, v.bbox[2] + 40, v.bbox[3] + 40)
        c.drawRect(skia.Rect(-900, -700, W + 900, H + 700), fp(S["ocean"]))
        span = v.bbox[2] - v.bbox[0]; step = 10 if span < 70 else 15 if span < 140 else 30
        for lo in range(int(v.bbox[0] // step) * step, int(v.bbox[2]) + step, step):
            pts = [v.xy(lo, v.bbox[1] + (v.bbox[3] - v.bbox[1]) * i / 40) for i in range(41)]
            c.drawPath(skia.Path.Polygon(pts, False), ink(2, S["grid"], 150))
        for la in range(int(v.bbox[1] // step) * step, int(v.bbox[3]) + step, step):
            pts = [v.xy(v.bbox[0] + (v.bbox[2] - v.bbox[0]) * i / 60, la) for i in range(61)]
            c.drawPath(skia.Path.Polygon(pts, False), ink(2, S["grid"], 150))
        shown = []
        for i, rec in enumerate(geo.countries()):
            if rec["n"] == "Antarctica" and v.bbox[1] > -60: continue
            p = _path(v, rec["r"], bb)
            if p.isEmpty(): continue
            pal = S["land"]; col = pal[sum(map(ord, rec["n"])) % len(pal)]
            c.drawPath(p, fp(col)); c.drawPath(p, ink(max(1.6, min(3.2, v.k * 3.2)), S["border"], 255)); shown.append((rec, p))
        # coast: heavier ink line round every country (cheap; interior borders stay thin because the thin line is drawn over it)
        for rec, p in shown: c.drawPath(p, ink(max(1.2, min(2.0, v.k * 2.4)), S["border"], 255))
        # country labels
        mode = self.spec.get("country_labels", "auto"); inkc = '#E8ECFF' if S["dark"] else '#5A4A32'; occupied = []
        if mode:
            hi_keys = {h["key"] for h in self.hi}; want = {geo.country_key(x if isinstance(x, str) else x.get("country", "")) for x in self.spec.get("label_countries", [])}
            cand = []
            for rec, p in shown:
                b = p.getBounds(); w_, h_ = b.width(), b.height()
                if rec["n"] in want or rec["n"] in hi_keys or (mode == "auto" or mode is True): cand.append((w_ * h_, rec, b))
            cand.sort(key=lambda z: -z[0])
            fx0, fy0, fx1, fy1 = self.box
            for area, rec, b in cand:
                forced = rec["n"] in want or rec["n"] in hi_keys
                world_ = (v.bbox[2] - v.bbox[0]) > 200
                if not forced and (mode is False or area < (16000 if world_ else 6500 if not NARROW else 3500)): continue
                if not forced and self.lang == "ar" and rec["n"] not in geo.COUNTRY_AR: continue
                # use the largest ring's own centre (so far islands do not drag the label away)
                big = max(rec["r"], key=lambda r_: (max(q[0] for q in r_) - min(q[0] for q in r_)) * (max(q[1] for q in r_) - min(q[1] for q in r_)))
                lo = (max(q[0] for q in big) + min(q[0] for q in big)) / 2; la = (max(q[1] for q in big) + min(q[1] for q in big)) / 2
                x, y = v.xy(lo, la)
                if not (fx0 + 20 < x < fx1 - 20 and fy0 < y < fy1): continue
                txt = geo.country_label(rec["n"], self.lang); size = max(22, min(54, math.sqrt(area) * .16)); size = fit_size(txt, size, max(90, b.width() * .92))
                tw = len(txt) * size * .55; box = (x - tw / 2, y - size * .7, x + tw / 2, y + size * .35)
                if not forced and any(not (box[2] < o[0] or box[0] > o[2] or box[3] < o[1] or box[1] > o[3]) for o in occupied): continue
                for _try in (0, 1, 2, 3, 4):
                    dy_ = (0, 70, -70, 130, -130)[_try]; bx = (box[0], box[1] + dy_, box[2], box[3] + dy_)
                    if not any(not (bx[2] < q["xy"][0] - 30 or bx[0] > q["xy"][0] + 30 or bx[3] < q["xy"][1] - 30 or bx[1] > q["xy"][1] + 30) for q in self.places) and not any(not (bx[2] < o[0] or bx[0] > o[2] or bx[3] < o[1] or bx[1] > o[3]) for o in occupied): break
                else: dy_ = 0; bx = box
                if _try and not forced and dy_ == 0: continue
                y += dy_; box = bx
                occupied.append(box); label(c, txt, x, y + size * .3, size, inkc, align='center', stroke=0, skew=0, alpha=.9)
        self.info = dict(floor=None, ambient=None, lights=[], bulbs=[])

    draw_bg = Shot.draw_bg

    def _place_labels(self):
        """Greedy label placement: try above, below, right, left of each marker and keep the first spot that hits no marker or earlier label."""
        obst = [(q["xy"][0] - 26, q["xy"][1] - 26, q["xy"][0] + 26, q["xy"][1] + 26) for q in self.places]
        for p in self.places:
            txt = self.pname(p); size = fit_size(txt, p.get("size", 54), 420); w = max(60, len(txt) * size * .5); x, y = p["xy"]
            cands = {"up": (x - w / 2, y - 34 - size * .9, x + w / 2, y - 24), "down": (x - w / 2, y + 74 - size * .9, x + w / 2, y + 86), "right": (x + 26, y + 18 - size * .9, x + 26 + w, y + 30),
                     "left": (x - 26 - w, y + 18 - size * .9, x - 26, y + 30)}
            order = [p["side"]] if p.get("side") in cands else ["up", "down", "right", "left"]
            pick = order[0]
            for sd in order:
                b = cands[sd]
                if all(b[2] < o[0] or b[0] > o[2] or b[3] < o[1] or b[1] > o[3] for o in obst): pick = sd; break
            p["side"] = pick; p["lsize"] = size; obst.append(cands[pick])

    def pname(self, p): return p.get("label") or (p["name_ar"] if self.lang == "ar" else p["name_en"])

    def world(self, c, t):
        from . import marks as M
        if self.dyn is not None: self.dyn.draw(c, t); return
        self.draw_bg(c); S = self.style
        for h in self.hi:  # highlighted countries fade/pulse in
            k = ease(K(t, h["t"], .5))
            if k <= 0: continue
            c.drawPath(h["path"], fp(h["col"], int(200 * k))); c.drawPath(h["path"], ink(5, h["col"], int(255 * k)))
            if h.get("name", True) and k > .9:
                pass
        pl = self.places; n = len(pl)
        if self.route_on:
            u = ease(K(t, self.rt, self.dur)) * (n - 1); rs = self.spec.get("route_style", "dots"); rc = self.spec.get("route_color") or ('#E8503A' if rs != 'sea' else '#2F6AB0')
            for j in range(n - 1):
                seg = min(max(u - j, 0), 1)
                if seg <= 0: continue
                f = _bez(pl[j]["xy"], pl[j + 1]["xy"], self.spec.get("bend", .18)); m = 60
                pts = [f(i / m) for i in range(int(m * seg) + 1)]
                if rs == "line": c.drawPath(skia.Path.Polygon(pts, False), ink(8, rc))
                elif rs in ("dash", "sea"):
                    for i in range(0, len(pts) - 1, 3): c.drawLine(*pts[i], *pts[min(i + 1, len(pts) - 1)], ink(8, rc))
                else:
                    for i in range(0, len(pts), 2): c.drawCircle(*pts[i], 6, fp(rc))
                if seg < 1 or j == n - 2:
                    if len(pts) > 2 and seg >= .98 and j == n - 2:  # arrow head at the end
                        a, b = pts[-3], pts[-1]; ang = math.atan2(b[1] - a[1], b[0] - a[0]); ah = skia.Path(); ah.moveTo(b[0] + 26 * math.cos(ang), b[1] + 26 * math.sin(ang))
                        ah.lineTo(b[0] + 26 * math.cos(ang + 2.5), b[1] + 26 * math.sin(ang + 2.5)); ah.lineTo(b[0] + 26 * math.cos(ang - 2.5), b[1] + 26 * math.sin(ang - 2.5)); ah.close(); shape(c, ah, rc, LW * .7)
            if self.spec.get("vehicle") and u > 0:
                j = min(int(u), n - 2); f = _bez(pl[j]["xy"], pl[j + 1]["xy"], self.spec.get("bend", .18)); ff = min(u - j, 1); pos = f(ff); ahead = f(min(ff + .02, 1)); back_ = f(max(ff - .02, 0))
                flip = -1 if ahead[0] < back_[0] else 1; vs = self.spec.get("vehicle_scale", max(.55, min(1.1, self.view.k * 140)))
                c.save(); c.translate(pos[0], pos[1]); c.scale(vs * flip, vs); c.translate(-pos[0], -pos[1]); Map.vehicle(self, c, pos, t); c.restore()
        for i, p in enumerate(pl):
            if t < p["t"]: continue
            k = back(K(t, p["t"], .35), 1.6); x, y = p["xy"]
            for r_, a_ in ((46, 30), (28, 60)): c.drawCircle(x, y, r_ * k, fp('#FFD98A', a_))
            circ(c, x, y, 13 * k, colr(p.get("color"), '#E8503A'), LW * .7)
            txt = self.pname(p); size = p["lsize"]; sd = p["side"]; tc = '#FFFFFF' if S["dark"] else INK; sc_ = INK if S["dark"] else '#FFFFFF'
            ox, oy, al = {"up": (0, -34, 'center'), "down": (0, 74, 'center'), "right": (28, 20, 'left'), "left": (-28, 20, 'right')}[sd]
            label(c, txt, x + ox, y + oy * k, size * k, tc, align=al, stroke=9, stroke_col=sc_, skew=0)
        for m in self.mk: M.draw(self, c, t, m)

    def default_zoom(self): return 1.04


def make_map(sh, tl, cast, env):
    """`map` shot: the old drawn map, unless the shot asks for a real one (region / bbox / cities by name / lat+lon)."""
    sp = sh["spec"]
    pls = sp.get("places", [])
    from . import shots_geo31
    if shots_geo31.is_dynamic(sp): return GeoMap(sh, tl, cast, env)
    geo_ = any(k in sp for k in ("region", "bbox", "projection", "highlight")) or any(isinstance(p, str) or (isinstance(p, dict) and ("city" in p or "lat" in p)) for p in pls)
    return (GeoMap if geo_ else Map)(sh, tl, cast, env)


def set_geomap(c, o):  # placeholder so `set: geomap` is a known name; GeoMap draws its own background
    c.drawRect(skia.Rect(-900, -700, W + 900, H + 700), fp('#7EC0E8')); return dict(floor=None, ambient=None, lights=[], bulbs=[])


GEO_KINDS = dict(geomap=GeoMap)
