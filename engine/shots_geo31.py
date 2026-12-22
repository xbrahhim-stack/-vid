"""PRO 3.1 dynamic map renderer for the existing `geomap` shot (engine/shots_geo.py calls into this when a spec uses a 3.1 feature).

New spec keys (all optional; a geomap without them renders exactly as in PRO 3.0):
 "style": modern | paper | dark | night | realistic | documentary_dark | political | historical_paper | stickman
 "camera": [ {"view": "world"|"arabia"|{"country":"Saudi Arabia"}|{"city":"Riyadh","span":3}|{"countries":[..]}|{"places":[..]}|{"bbox":[w,s,e,n]}|{"follow":0,"span":8}, "at": "+1.5", "dur": 2.0, "fly": true} ... ]
            the first entry is the starting view (its "at"/"dur" are ignored); later entries are moves: world -> country -> city is three entries.
 "routes": [ {"places": ["Riyadh","Dubai",{"city":"London"}], "mode": "great_circle|straight|spline", "color": "#FF5A47", "width": 8, "style": "solid|dash|dots|glow",
              "at": "+1", "dur": 3, "vehicle": "plane|ship|car|train|camel|horse|dot|arrow|none", "label": true, "trail": true, "arrow": true} ]
 "fill": {"Saudi Arabia": "#2E7DD7", "gcc": {"color": "#E8503A", "alpha": .8}, "Asia": "#FFD54A"}         colour countries / groups / continents
 "highlight": [...]  as before (animated), now also groups and continents;   "focus": true  dims everything that is not highlighted / filled
 "layers": {"borders": true, "labels": true, "cities": "auto"|true|false, "rivers": "auto", "lakes": true, "terrain": "auto", "admin1": "auto", "graticule": true, "country_names": "auto"}
 "lang": "ar"|"en"|"both" (names), "overlays": [{"geojson": "my_borders.json", "color": "#8E2B1E", "alpha": .35, "label": "..."}], "scalebar": true, "compass": true
Projection is Web-Mercator-like (so that the camera can zoom continuously from the world to a city)."""
import math
import numpy as np
import skia
from .kit import *
from . import geo, geo31, i18n, typo
from .shots import colr

NEW_KEYS = ("era", "journey", "camera", "routes", "layers", "fill", "overlays", "dynamic", "focus", "scalebar", "compass", "lang", "map_title")


def is_dynamic(sp):
    if any(k in sp for k in NEW_KEYS): return True
    if any(isinstance(q, dict) and (q.get("capture") or q.get("flag")) for q in sp.get("places", [])): return True   # city flags (epic kit)
    st = str(sp.get("style", "modern")).lower()
    return st in geo31.STYLE_ALIAS and geo31.STYLE_ALIAS[st] in geo31.NEW_STYLES


def _ease(u): return ease(max(0.0, min(1.0, u)))


def journey_stops(tl):
    """The story's journey: story["journey"] = {"stops": [city | {"city"/"lat"/"lon", "label"}...], "color", "vehicle", "style", "width"}."""
    j = (getattr(tl, "story", None) or {}).get("journey")
    if not j: return None, []
    j = {"stops": j} if isinstance(j, list) else dict(j); st = j.get("stops") or []
    if len(st) < 2: raise ValueError("story journey: needs at least 2 stops")
    return j, st


def _stop_index(stops, ref, what):
    if isinstance(ref, int): 
        if not -len(stops) <= ref < len(stops): raise ValueError(f"journey {what}: stop {ref} out of range (0..{len(stops) - 1})")
        return ref % len(stops)
    key = str(ref).strip().lower()
    for i, s_ in enumerate(stops):
        names = [s_] if isinstance(s_, str) else [s_.get("city"), s_.get("name"), s_.get("label"), s_.get("id")]
        if key in [str(n).strip().lower() for n in names if n]: return i
    for i, s_ in enumerate(stops):   # Arabic / English name of the resolved city
        p = geo31.resolve_place(s_)
        if key in (str(p.get("name_ar", "")).strip().lower(), str(p.get("name_en", "")).strip().lower()): return i
    raise ValueError(f"journey {what}: '{ref}' is not one of the story's journey stops")


def _prev_upto(shot, stops, up):
    """Default "from": where the previous journey map of the story stopped (so part 3 picks up where part 2 ended), else the stop before "upto"."""
    prev = None
    for s_ in getattr(shot.tl, "shots", []):
        if s_ is shot.sh or s_.get("k") == shot.sh.get("k"): break
        j = (s_.get("spec") or {}).get("journey")
        if j:
            j = {"upto": j} if isinstance(j, (str, int)) else j
            try: prev = _stop_index(stops, j.get("upto", len(stops) - 1), "upto")
            except ValueError: pass
    return prev if prev is not None and prev <= up else max(0, up - 1)


def journey_routes(shot, sp):
    """geomap "journey": {"upto": stop, "from": stop, "future": "faint"|"hidden", "view": "leg"|"all"|"follow", "at", "dur", "vehicle"}  (or just "journey": "Cordoba").
    The travelled part (start .. from) is already drawn when the shot opens, the new leg (from .. upto) draws itself with the vehicle,
    the rest of the trip is a faint dashed line (or hidden): the same route continues from part to part."""
    js = sp.get("journey")
    if not js: return [], None
    js = {"upto": js} if isinstance(js, (str, int)) else dict(js)
    J, stops = journey_stops(shot.tl)
    if J is None: raise ValueError('geomap "journey": the story has no "journey": {"stops": [...]}')
    up = _stop_index(stops, js.get("upto", len(stops) - 1), "upto"); fr = _stop_index(stops, js["from"], "from") if "from" in js else _prev_upto(shot, stops, up)
    if fr > up: raise ValueError(f"journey: 'from' ({fr}) is after 'upto' ({up})")
    col = js.get("color") or J.get("color") or "#E8503A"; wd = js.get("width", J.get("width", 9)); mode = J.get("mode", "spline")
    base = dict(color=col, width=wd, mode=mode)
    out = []
    if fr > 0: out.append(dict(base, places=stops[:fr + 1], at=0, dur=.01, vehicle="none", sfx=False, style=J.get("past_style", "solid"), role="past", label_only=[0]))
    if up > fr: out.append(dict(base, places=stops[fr:up + 1], at=js.get("at", .1), dur=js.get("dur", J.get("dur")), vehicle=js.get("vehicle", J.get("vehicle", "horse")), style=js.get("style", J.get("style", "solid")), role="leg", label=True, park=True))
    fut = js.get("future", J.get("future", "faint"))
    if fut and fut != "hidden" and up < len(stops) - 1:
        out.append(dict(base, places=stops[up:], at=0, dur=.01, vehicle="none", sfx=False, style="dash", alpha=.42, width=wd * .7, label=False, role="future"))
    for r in out:
        if r.get("dur") is None: r.pop("dur")
    if js.get("view") == "all":   # the whole trip on one map: only the ends of the new leg get names (the rest are dots), so names never pile up
        for r in out:
            if r["role"] == "leg": r["label_only"] = [0, len(r["places"]) - 1]
    if fr == up and fr > 0: out[0]["vehicle"] = "dot"   # a recap shot: the head sits on the current stop
    view = js.get("view", "leg"); n = len(out)
    li = next((i for i, r in enumerate(out) if r["role"] == "leg"), None); ri = len(sp.get("routes", []))
    if view == "all": cam = [{"places": list(stops), "pad": .18}]
    elif view == "follow" and li is not None: cam = [{"follow": ri + li, "span": js.get("span", 9)}]
    else:
        lo = max(0, fr - js.get("back", 1)); cam = [{"places": list(stops[lo:up + 1]) if up > lo else list(stops[max(0, up - 1):up + 2]), "pad": js.get("pad", .42 if NARROW else .3)}]
    return out, cam


def _calm(colr, pal, S, k):
    """A country that is not the subject: toward one muted land colour (the mean of the palette, a little greyer)."""
    if k <= 0: return colr
    def rgb(h): h = h.lstrip("#"); return [int(h[i:i + 2], 16) for i in (0, 2, 4)]
    m = [sum(rgb(p)[i] for p in pal) / len(pal) for i in range(3)]; g = sum(m) / 3; m = [v_ * .7 + g * .3 for v_ in m]
    if S.get("dark"): m = [v_ * .85 for v_ in m]
    a = rgb(colr); out = [round(a[i] + (m[i] - a[i]) * k) for i in range(3)]
    return "#%02X%02X%02X" % tuple(max(0, min(255, v_)) for v_ in out)


class DynView:
    """Visible window in unit-Mercator coordinates: centre (cx, cy), visible width wu -> screen mapping inside the shot's map box."""

    def __init__(self, box, cx, cy, wu):
        self.box = box; self.cx, self.cy, self.wu = cx, cy, wu; bx0, by0, bx1, by1 = box; self.k = (bx1 - bx0) / wu
        self.ox = (bx0 + bx1) / 2 - self.k * cx; self.oy = (by0 + by1) / 2 + self.k * cy

    def xy(self, lon, lat): x, y = geo31.merc(lon, lat); return self.ox + self.k * x, self.oy - self.k * y
    def uxy(self, x, y): return self.ox + self.k * x, self.oy - self.k * y

    @property
    def span_deg(self): return math.degrees(self.wu)

    def bounds_lonlat(self):
        bx0, by0, bx1, by1 = self.box; x0 = (bx0 - self.ox) / self.k; x1 = (bx1 - self.ox) / self.k; y1 = (self.oy - by0) / self.k; y0 = (self.oy - by1) / self.k
        lat = lambda y: math.degrees(2 * math.atan(math.exp(y)) - math.pi / 2)
        return math.degrees(x0), lat(y0), math.degrees(x1), lat(y1)


def _box_ar(box):
    """4.24: the frame's own aspect in 9:16 (in 16:9 None keeps the old framing)."""
    return ((box[2] - box[0]) / max(1, box[3] - box[1])) if NARROW else None


def fit_bbox(box, bbox, pad=0.0):
    w, s, e, n = bbox; x0, y0 = geo31.merc(w, s); x1, y1 = geo31.merc(e, n); bw, bh = box[2] - box[0], box[3] - box[1]
    wu = max((x1 - x0), (y1 - y0) * bw / bh) * (1 + pad); return ((x0 + x1) / 2, (y0 + y1) / 2, max(wu, math.radians(.05)))


def city_view(box, lon, lat, span):
    cx, cy = geo31.merc(lon, lat); return (cx, cy, math.radians(span))


class Dyn:
    """All the 3.1 state of one GeoMap shot."""

    def __init__(self, shot):
        self.s = shot; sp = shot.spec; self.sp = sp
        self.style, self.style_name = geo31.style_for(sp.get("style", "modern")); S = self.style
        self.lang = sp.get("lang") or i18n.LANG; self.L = dict(dict(borders=True, labels=True, cities="auto", rivers="auto", lakes=True, terrain="auto", admin1="auto", graticule=True, country_names="auto"), **sp.get("layers", {}))
        f = S.get("font"); self.face = typo.get_face(f[0], f[1], 700) if f else (typo.get_face("cairo", "montserrat", 700) if self.style_name in ("realistic", "documentary_dark", "political") else KALAM)
        self.box = tuple(shot.box); self.countries = geo31.country_paths()
        from . import geo_hist as GH; self.GH = GH; GH.prepare(self)
        # ---- places and routes
        self.routes = []; jr, jcam = journey_routes(shot, sp)
        for i, r in enumerate(list(sp.get("routes", [])) + jr):
            r = dict(r); pls = [geo31.resolve_place(p, r.get("country")) for p in r.get("places", [])]
            if len(pls) < 2: raise ValueError(f"route {i}: needs at least 2 places")
            mode = r.get("mode", "great_circle"); ll = [(p["lon"], p["lat"]) for p in pls]; pts = []
            if mode == "spline": seq = geo31.spline(ll)
            elif mode == "straight": seq = ll
            else:
                seq = []
                for a, b in zip(ll, ll[1:]):
                    g = geo31.great_circle(a, b, 48); off = (seq[-1][0] - g[0][0]) if seq else 0
                    off = round(off / 360) * 360; seq += [(x + off, y) for x, y in g]
            # make longitudes continuous so the line never jumps across the map edge
            cont = [seq[0]]
            for lo, la in seq[1:]:
                while lo - cont[-1][0] > 180: lo -= 360
                while lo - cont[-1][0] < -180: lo += 360
                cont.append((lo, la))
            r["places_res"] = pls; r["ll"] = cont; r["upts"] = [geo31.merc(lo, la) for lo, la in cont]; r["km"] = sum(geo31.haversine_km(cont[j], cont[j + 1]) for j in range(len(cont) - 1))
            r["t0"] = shot.cue(r.get("at"), .12); r["dur"] = float(r.get("dur", max(1.5, min(5.0, (shot.t1 - r["t0"]) * .7)))); r["col"] = colr(r.get("color"), "#FF5A47")
            self.routes.append(r)
            if r.get("sfx", True): shot.events.append(("whoosh", r["t0"]))
        self.places = [geo31.resolve_place(p) for p in sp.get("places", [])]
        n = len(self.places)
        for i, p in enumerate(self.places):
            p["t"] = shot.cue(p["at"], .1) if p.get("at") else shot.rt + .35 * i; shot.events.append(("pop", p["t"]))
            if p.get("capture"):   # the city falls: its flag flips to the new side at the cue (epic kit)
                p["ct"] = max(p["t"] + .4, shot.cue(p.get("capture_at"), .5) if p.get("capture_at") else p["t"] + .8); shot.events.append(("drum", p["ct"]))
        # ---- fills / highlights
        self.fill = {}
        for k, v in sp.get("fill", {}).items():
            v = {"color": v} if isinstance(v, str) else dict(v)
            for name in geo31.group_countries(k): self.fill[name] = v
        self.hi = []
        for h in sp.get("highlight", []):
            h = {"country": h} if isinstance(h, str) else dict(h); names = geo31.group_countries(h.get("country") or h.get("group") or "")
            if not names: raise ValueError(f"unknown country / group '{h.get('country')}' in highlight")
            h.update(names=names, t=shot.cue(h.get("at"), .08 + .12 * len(self.hi)), col=h.get("color") or S["hi"]); self.hi.append(h)
            if h.get("at"): shot.events.append(("pop", h["t"]))
        self.hi_names = {nm for h in self.hi for nm in h["names"]} | set(self.fill)
        # 4.28: "focus": true dims the rest; "focus": "auto" (the default) does it softly when a few countries are highlighted
        # and nothing is filled: the rest of the map takes one calm colour, so the highlighted country reads first.
        fo = sp.get("focus", "auto")
        self.focus = fo is True or fo == 1
        self.calm = 1.0 if self.focus else (.75 if fo == "auto" and self.hi and not self.fill and len(self.hi_names) <= 4 else 0.0)
        # ---- overlays supplied by the user (historical borders, roads ...)
        self.over = []
        for o in sp.get("overlays", []):
            pth = o["geojson"]; pth = pth if os.path.isabs(pth) else os.path.join(getattr(shot.tl, "P", "."), pth)
            if not os.path.exists(pth): raise ValueError(f"overlay file not found: {pth}")
            for kind, rings, pr in geo31.load_overlay(pth):
                for ring in rings: self.over.append(dict(kind=kind, path=geo31._ring_path(ring, close=(kind == "poly")), color=o.get("color", "#8E2B1E"), alpha=o.get("alpha", .35), label=o.get("label") or pr.get("name"), ring=ring))
        # ---- camera
        self.keys = self._compile_camera(sp.get("camera", jcam))
        self.hist = {}
        self.dyn_labels = []
        from . import syria2 as SY2; self.SY2 = SY2; SY2.map_setup(self, shot)   # 4.24: spotlight, sneak
        SY2.prov_setup(self, shot)   # 4.25: governorates by holder

    # ------------------------------------------------------------------ camera
    def _view_spec(self, v):
        box = self.box
        if isinstance(v, str):
            try: return fit_bbox(box, geo.region_box(v))
            except ValueError: pass
            names = geo31.group_countries(v)
            if len(names) == 1: return fit_bbox(box, geo31.bbox_of_country(names[0]))
            if names: return self._union(names)
            f = geo31.find_place(v)
            if f: return city_view(box, f["lon"], f["lat"], 4.0)
            raise ValueError(f"camera view '{v}': not a region, country, group or city")
        v = dict(v)
        if "bbox" in v: return fit_bbox(box, v["bbox"], v.get("pad", 0))
        if "region" in v: return fit_bbox(box, geo.region_box(v["region"]), v.get("pad", 0))
        if "country" in v:
            names = geo31.group_countries(v["country"])
            if not names: raise ValueError(f"camera: unknown country '{v['country']}'")
            return self._union(names, v.get("pad", .12)) if len(names) > 1 else fit_bbox(box, geo31.bbox_of_country(names[0], v.get("pad", .12)))
        if "countries" in v: return self._union([k for x in v["countries"] for k in geo31.group_countries(x)], v.get("pad", .12))
        if "city" in v or "lat" in v:
            p = geo31.resolve_place(v); return city_view(box, p["lon"], p["lat"], float(v.get("span", 4.0)))
        if "places" in v:
            pl = [geo31.resolve_place(p) for p in v["places"]]; return fit_bbox(box, geo.bbox_for_places(pl, v.get("pad", .25), min_span=(2, 1.2), ar=_box_ar(box)))
        if "route" in v:
            r = self.routes[int(v["route"])]; lo = [q[0] for q in r["ll"]]; la = [q[1] for q in r["ll"]]; return fit_bbox(box, (min(lo), min(la), max(lo), max(la)), v.get("pad", .25))
        if "follow" in v: return ("follow", int(v["follow"]), math.radians(float(v.get("span", 8))))
        raise ValueError(f"camera view {v!r} not understood")

    def _union(self, names, pad=.12):
        bs = [geo31.bbox_of_country(n, 0) for n in names]; return fit_bbox(self.box, (min(b[0] for b in bs), min(b[1] for b in bs), max(b[2] for b in bs), max(b[3] for b in bs)), pad)

    def _compile_camera(self, cam):
        sp = self.sp
        if cam is None:
            if sp.get("bbox"): v = fit_bbox(self.box, tuple(sp["bbox"]))
            elif sp.get("region"): v = fit_bbox(self.box, geo.region_box(sp["region"]))
            elif self.places or self.routes:
                pl = self.places + [p for r in self.routes for p in r["places_res"]]; v = fit_bbox(self.box, geo.bbox_for_places(pl, sp.get("pad", .3), min_span=(4, 2.5), ar=_box_ar(self.box)))
            else: v = fit_bbox(self.box, geo.REGIONS["world"])
            return [dict(t=0, dur=0, view=v, fly=False)]
        if isinstance(cam, dict): cam = cam.get("keys", [cam])
        keys = []
        for i, k in enumerate(cam):
            k = dict(k); keys.append(dict(t=self.s.cue(k.get("at"), 0) if i else 0, dur=float(k.get("dur", 2.0)) if i else 0, view=self._view_spec(k.get("view", k)), fly=k.get("fly", None), ease=k.get("ease", "inout")))
        return keys

    def _eval(self, v, t):
        if isinstance(v, tuple) and v and v[0] == "follow":
            r = self.routes[v[1]]; f = _ease((t - r["t0"]) / r["dur"]) if True else 0; (x, y), _ = geo31.point_at(r["upts"], f); return (x, y, v[2])
        return v

    def view_at(self, t):
        keys = self.keys; cur = self._eval(keys[0]["view"], t)
        for k in keys[1:]:
            tgt = self._eval(k["view"], t)
            if t < k["t"]: break
            u = (t - k["t"]) / max(.01, k["dur"])
            if u >= 1: cur = tgt; continue
            e = _ease(u) if k["ease"] != "linear" else u
            (cx0, cy0, w0), (cx1, cy1, w1) = cur, tgt
            dist = math.hypot(cx1 - cx0, cy1 - cy0); fly = k["fly"] if k["fly"] is not None else (dist > 1.8 * max(w0, w1))
            lw = math.log(w0) + (math.log(w1) - math.log(w0)) * e
            if fly: lw += math.sin(math.pi * e) * min(1.6, math.log(1 + dist / max(w0, w1)) * .9)   # pull back, cross, push in
            cur = (cx0 + (cx1 - cx0) * e, cy0 + (cy1 - cy0) * e, math.exp(lw)); break
        return DynView(self.box, *cur)

    # ------------------------------------------------------------------ drawing
    def name(self, ar, en):
        if self.lang == "both": return f"{ar} · {en}" if ar and ar != en else en
        return (ar or en) if self.lang == "ar" else (en or ar)

    def draw(self, c, t):
        S = self.style; v = self.view_at(t); k = v.k; box = self.box; sh = self.s; span = v.span_deg; w, s_, e, n = v.bounds_lonlat()
        bx0, by0, bx1, by1 = box
        # ocean
        c.drawRect(skia.Rect(-900, -700, W + 900, H + 700), sp_ := fp(S["ocean"]))
        if S.get("ocean2"): c.drawRect(skia.Rect(-900, by0 - 50, W + 900, H + 700), sp(linear(0, by0, 0, by1 + 200, [col(S["ocean"], 0), col(S["ocean2"], 200)])))
        if S.get("paper"): self._paper(c, v)
        c.save()
        c.translate(v.ox, v.oy); c.scale(k, -k)
        px = lambda wpx: wpx / k       # screen px -> unit width
        bw = S.get("border_w", 1.6); dark = S["dark"]
        # graticule
        if self.L["graticule"]:
            st = geo31.grid_step(span); pg = ink(px(1.4), S["grid"], 150 if not dark else 90)
            lo0 = math.floor(max(-180, w) / st) * st; la0 = math.floor(max(-84, s_) / st) * st
            for lo in np.arange(lo0, min(540, e) + st, st): pa = skia.Path(); pa.moveTo(*geo31.merc(lo, -84)); pa.lineTo(*geo31.merc(lo, 84)); c.drawPath(pa, pg)
            for la in np.arange(la0, min(84, n) + st, st): pa = skia.Path(); pa.moveTo(math.radians(w - 360), geo31.merc(0, la)[1]); pa.lineTo(math.radians(e + 360), geo31.merc(0, la)[1]); c.drawPath(pa, pg)
        # land (the world repeats: draw the copies that are visible so a route over the date line never leaves the map)
        shifts = [0.0] + ([-math.radians(360)] if w < -180 else []) + ([math.radians(360)] if e > 180 else [])
        pal = S["land"]; names = sorted(self.countries)
        if self.era: self.GH.draw_land(self, c, px, shifts)
        for dx in (shifts if not self.era else []):
            c.save(); c.translate(dx, 0)
            for nm in names:
                rec = self.countries[nm]; fi = self.fill.get(nm); colr_ = (fi.get("color") if fi else None) or pal[sum(map(ord, nm)) % len(pal)]; alpha = int(255 * (fi.get("alpha", .9) if fi else 1))
                if self.calm and nm not in self.hi_names: colr_ = _calm(colr_, pal, S, self.calm * self._hk(t))
                if self.focus and nm not in self.hi_names: alpha = int(alpha * .35)
                c.drawPath(rec["path"], fp(colr_, alpha))
            c.restore()
        # terrain / lakes / rivers / admin1
        terrain = S.get("terrain", False) if self.L["terrain"] == "auto" else bool(self.L["terrain"])
        self._ck = self.calm * self._hk(t)          # 4.28: terrain quietens too while the map is on one country
        if terrain and span < 150: self._terrain(c, v, k)
        if self.L["lakes"] and span < 220:
            lc = S.get("lakes") or S["ocean"]
            for l, p in geo31.lake_paths():
                if l["sr"] <= (3 if span > 80 else 6): c.drawPath(p, fp(lc))
        rv = S.get("rivers", False) if self.L["rivers"] == "auto" else bool(self.L["rivers"])
        if rv and span < 110:
            pr = ink(px(1.6 if span > 40 else 2.4), S.get("lakes") or "#58A4DA", 200)
            for r, p in geo31.river_paths():
                if r["sr"] <= (3 if span > 60 else 5): c.drawPath(p, pr)
        a1 = (span < 55) if self.L["admin1"] == "auto" else bool(self.L["admin1"])
        if a1:
            ak = max(0.0, min(1.0, (55 - span) / 25)); pa1 = ink(px(1.0), S["border"], int(110 * ak))
            for r, p in geo31.admin1_paths(): c.drawPath(p, pa1)
        # borders
        if self.L["borders"]:
            if S.get("glow"):
                for nm in names: c.drawPath(self.countries[nm]["spath"], ink(px(bw * 3.2), S["border"], 38))
            pb = ink(px(bw * (1.0 if span > 30 else 1.25)), S["border"], 255)
            ck = self.calm * self._hk(t); pbc = ink(px(bw * (1.0 if span > 30 else 1.25) * (1 - .35 * ck)), S["border"], int(255 * (1 - .55 * ck)))
            for dx in shifts:
                c.save(); c.translate(dx, 0)
                for nm in names: c.drawPath(self.countries[nm]["spath"], pb if (not ck or nm in self.hi_names) else pbc)
                c.restore()
        # highlights
        for h in self.hi:
            kk = ease(K(t, h["t"], .5))
            if kk <= 0: continue
            pul = 1 + .08 * math.sin((t - h["t"]) * 4) if h.get("pulse", True) else 1
            for nm in h["names"]:
                rec = self.countries.get(nm)
                if rec is None: continue
                zf = max(.25, min(1.0, span / 12)); c.drawPath(rec["path"], fp(h["col"], int(h.get("alpha", .78) * 230 * kk * pul * zf))); c.drawPath(rec["spath"], ink(px(4.5), h["col"], int(255 * kk)))
        if self.era: self.GH.draw_realms(self, c, t, px)
        # overlays (user data)
        for o in self.over:
            if o["kind"] == "poly": c.drawPath(o["path"], fp(o["color"], int(255 * o["alpha"]))); c.drawPath(o["path"], ink(px(3), o["color"], 255))
            elif o["kind"] == "line": c.drawPath(o["path"], ink(px(4), o["color"], 255))
        self.SY2.map_provinces(self, c, t, px)   # 4.25: governorates coloured by who holds them
        self.SY2.map_control(self, c, t, px)   # 4.24: the area a side holds, spreading
        # routes (in map space so they follow the camera)
        for r in self.routes: self._route(c, v, r, t, px)
        c.restore()
        # ---- screen-space layers: labels, cities, markers, vehicles
        occ = list(self.SY2.occ_rects(self)) + self._text_rects(t)   # 4.24: names keep off the calendar block; 4.28: and off the cards / lower thirds on screen
        self._place_markers(c, v, t, occ)
        if self.L["labels"]: self._labels(c, v, t, occ)
        if self.era: self.GH.draw_names(self, c, v, t, occ)
        self.SY2.map_prov_names(self, c, v, t, occ)   # 4.25
        for r in self.routes: self._route_head(c, v, r, t, occ)
        self.SY2.map_extras(self, c, v, t)
        if self.sp.get("compass") or S.get("compass"): self._compass(c)
        if self.sp.get("scalebar"): self._scalebar(c, v)
        if self.era: self.GH.draw_legend(self, c, t)
        if S.get("frame"): self._frame(c)
        if self.sp.get("map_title"): self._title(c)

    # ---- helpers
    def _paper(self, c, v):
        bx0, by0, bx1, by1 = self.box; c.drawRect(skia.Rect(bx0 - 40, by0 - 40, bx1 + 40, by1 + 40), fp('#B88A4A', 40))

    def _hk(self, t):
        """How far the calm-down has come: it follows the first highlight in."""
        if not self.hi: return 1.0
        return ease(K(t, self.hi[0]["t"], .6))

    def _terrain(self, c, v, k):
        S = self.style; px = lambda wpx: wpx / k; cols = {"Desert": ("#E9D49A", 85), "Plain": ("#A9C97F", 70), "Plateau": ("#CDB27B", 120), "Basin": ("#B9C98F", 50), "Range/mtn": ("#8C7A63", 150)}
        if not S.get("terrain") and True: cols = {k_: (cc, int(a * .5)) for k_, (cc, a) in cols.items()}
        for r, p in geo31.region_paths():
            cc, a = cols.get(r["cls"], ("#999999", 60)); a = int(a * (1 - .55 * getattr(self, "_ck", 0))); c.drawPath(p, fp(cc, a if not S["dark"] else int(a * .5)))
        # mountain hachures: small triangles on a deterministic grid inside the range polygons
        tri = ink(px(1.4), "#5B4B3A", int(210 * (1 - .6 * getattr(self, "_ck", 0)))); cell = max(.12, px(26) )
        for r, p in geo31.region_paths():
            if r["cls"] != "Range/mtn": continue
            b = p.getBounds(); vx0, vx1 = (-v.ox + v.box[0]) / v.k, (-v.ox + v.box[2]) / v.k
            if b.right() < vx0 or b.left() > vx1: continue
            pts = _range_points(r["n"], p, b)
            step = max(1, int(round(cell / _range_points.base)))
            for i, (x, y) in enumerate(pts):
                if (i % step) or not (vx0 < x < vx1): continue
                if not (v.cy - (v.box[3] - v.box[1]) / v.k < y < v.cy + (v.box[3] - v.box[1]) / v.k): continue
                s_ = px(9); pa = skia.Path(); pa.moveTo(x - s_, y - s_ * .7); pa.lineTo(x, y + s_ * .9); pa.lineTo(x + s_, y - s_ * .7); c.drawPath(pa, tri)

    def _route(self, c, v, r, t, px):
        u = _ease((t - r["t0"]) / r["dur"]); r["_u"] = u
        if u <= 0: return
        pts = r["upts"]; L = geo31.polyline_len(pts); target = u * L; acc = 0.0; path = skia.Path(); path.moveTo(*pts[0])
        for i in range(len(pts) - 1):
            seg = math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1])
            if acc + seg <= target: path.lineTo(*pts[i + 1]); acc += seg
            else:
                f = (target - acc) / max(seg, 1e-12); path.lineTo(pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f); break
        wpx = float(r.get("width", 8)); st = r.get("style", "solid"); col_ = r["col"]
        if st == "glow" or self.style.get("glow"): c.drawPath(path, ink(px(wpx * 3), col_, 60)); c.drawPath(path, ink(px(wpx * 1.8), col_, 90))
        p = ink(px(wpx), col_, int(255 * r.get("alpha", 1.0))); p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
        if st == "dash": p.setPathEffect(skia.DashPathEffect.Make([px(wpx * 2.2), px(wpx * 1.4)], 0))
        elif st == "dots": p.setPathEffect(skia.DashPathEffect.Make([px(1), px(wpx * 1.9)], 0))
        c.drawPath(path, p)

    def _route_head(self, c, v, r, t, occ):
        u = r.get("_u", 0)
        if u <= 0: return
        (x, y), ang = geo31.point_at(r["upts"], u); sx, sy = v.uxy(x, y); veh = r.get("vehicle", "dot")
        if r.get("park") and u >= .999: veh = "dot"   # arrived: a dot, so the vehicle does not sit on the city's name
        if veh in (None, "none", False): return
        (xa, ya), _ = geo31.point_at(r["upts"], min(1, u + .01)); (xb, yb), _ = geo31.point_at(r["upts"], max(0, u - .01)); ax, ay = v.uxy(xa, ya); bx, by = v.uxy(xb, yb)
        if veh == "dot": circ(c, sx, sy, 15, r["col"], LW * .7); c.drawCircle(sx, sy, 28 + 6 * math.sin(t * 6), fp(r["col"], 60)); return
        if veh == "arrow":
            a = math.atan2(ay - by, ax - bx); pa = skia.Path(); pa.moveTo(sx + 30 * math.cos(a), sy + 30 * math.sin(a)); pa.lineTo(sx + 20 * math.cos(a + 2.5), sy + 20 * math.sin(a + 2.5)); pa.lineTo(sx + 20 * math.cos(a - 2.5), sy + 20 * math.sin(a - 2.5)); pa.close(); shape(c, pa, r["col"], LW * .7); return
        from .shots import Map
        flip = -1 if ax < bx else 1; vs = r.get("vehicle_scale", .62); sv = self.s.spec.get("vehicle")
        self.s.spec["vehicle"] = veh
        try:
            c.save(); c.translate(sx, sy); c.scale(vs * flip, vs); c.translate(-sx, -sy); Map.vehicle(self.s, c, (sx, sy), t); c.restore()
        finally:
            if sv is None: self.s.spec.pop("vehicle", None)
            else: self.s.spec["vehicle"] = sv

    def _label_fit(self, txt, size, maxw): return fit_size(txt, size, maxw, self.face)

    def _text_rects(self, t):
        """4.28: screen boxes of the shot's texts that are on screen now (a map name under an info card was half covered)."""
        sh = getattr(self, "s", None); out = []
        try:
            from . import typo as _TY
            if sh is None: return out
            if not hasattr(sh, "_texts"): sh._texts = _TY.prepare(sh)
            x0 = 960 - (VW / 2 if NARROW else 960)
            for it in sh._texts:
                if t < it.ta - .3 or t > it.tb + .5: continue
                l, tp, r, b = it.screen_box(); out.append((x0 + l - 12, tp - 12, x0 + r + 12, b + 12))
        except Exception: return []
        return out

    def _put(self, c, txt, x, y, size, color, occ, halo=True, align="center", force=False, alpha=1.0, pad=6):
        """Place one label: never outside the map box (a forced label is shifted / shrunk to fit instead of being cut), never over an earlier label unless forced."""
        bx0, by0, bx1, by1 = self.box; mx = 10
        w = text_w(txt, size, self.face)
        if w > (bx1 - bx0) - 2 * mx - 2 * pad: size *= ((bx1 - bx0) - 2 * mx - 2 * pad) / w; w = text_w(txt, size, self.face)
        x0 = x - w / 2 if align == "center" else x if align == "left" else x - w
        if force:
            x0 = max(bx0 + mx + pad, min(x0, bx1 - mx - pad - w)); y = max(by0 + size * .9 + mx, min(y, by1 - size * .35 - mx))
        box = (x0 - pad, y - size * .85, x0 + w + pad, y + size * .3)
        if any(not (box[2] < o[0] or box[0] > o[2] or box[3] < o[1] or box[1] > o[3]) for o in occ) and not force: return False
        if not force and not (bx0 + mx < box[0] and box[2] < bx1 - mx and by0 < box[1] and box[3] < by1): return False
        occ.append(box); S = self.style
        xc = x0 + w / 2 if align == "center" else (x0 if align == "left" else x0 + w)
        label(c, txt, xc, y, size, S.get("label", INK) if color is None else color, font=self.face, align=align, stroke=(size * .32 if halo else 0), stroke_col=S.get("halo", "#FFFFFF"), skew=0, alpha=max(0.0, min(1.0, alpha))); return True

    def _place_markers(self, c, v, t, occ):
        S = self.style; dark = S["dark"]; jobs = []
        for p in self.places:
            if t < p["t"]: continue
            kk = back(K(t, p["t"], .35), 1.6); x, y = v.xy(p["lon"], p["lat"])
            if not self._inside(x, y): continue
            for r_, a_ in ((46, 30), (28, 60)): c.drawCircle(x, y, r_ * kk, fp('#FFD98A', a_))
            pc = colr(p.get("color"), '#E8503A')
            if p.get("flag") or p.get("capture"): pc = self._city_flag(c, p, x, y, kk, t)
            circ(c, x, y, 13 * kk, pc, LW * .7)
            jobs.append((p, x, y, kk))
        for p, x, y, kk in jobs:   # 4.24: names after every pin and flag, so a later flag never covers an earlier name
            txt = p.get("label") or self.name(p["name_ar"], p["name_en"]); size = fit_size(txt, p.get("size", 50), 420, self.face)
            flg = bool(p.get("flag") or p.get("capture"))   # a flag stands above the pin: the name goes under it first
            fk = self.SY2.FLAG_K; up_ = -120 * fk
            if flg:   # 4.24: under the pin, then beside it (the flag flies above), then above the flag
                cands = [(x, y + 70 * kk, "center"), (x + 26 * kk, y + size * .35 * kk, "left"), (x - 26 * kk, y + size * .35 * kk, "right"),
                         (x, y + (70 + size) * kk, "center"), (x, y + up_ * kk, "center"), (x, y + (up_ - size) * kk, "center")]
                for j, (lx, ly, al) in enumerate(cands):
                    if self._put(c, txt, lx, ly, size * kk, None, occ, align=al, force=(j == len(cands) - 1)): break
                continue
            for dy_ in (-34, 70, -34 - size, 70 + size):
                if self._put(c, txt, x, y + dy_ * kk, size * kk, None, occ, force=(dy_ == 70 + size)): break
        # route endpoints (names), once the line reaches them
        for r in self.routes:
            if r.get("label", True) is False: continue
            pls = r["places_res"]; u = r.get("_u", 0); n = len(r["ll"]) - 1
            for i, p in enumerate(pls):
                reached = u >= (self._frac_to_place(r, i)) - 1e-6 and u > 0
                if not reached and i: continue
                if u <= 0 and i: continue
                x, y = v.xy(p["lon"], p["lat"])
                if not self._inside(x, y): continue
                circ(c, x, y, 11, r["col"], LW * .6)
                if r.get("label_only") is not None and i not in r["label_only"]: continue
                txt = p.get("label") or self.name(p["name_ar"], p["name_en"]); size = fit_size(txt, p.get("size", 44), 380, self.face)
                for dy_ in (-26, 64, -26 - size, 64 + size, 0):
                    if self._put(c, txt, x, y + dy_, size, None, occ, force=(dy_ == 0)): break

    def _city_flag(self, c, p, x, y, kk, t):
        """A small flag on a pole over the city pin. "flag": the side holding it; "capture": the side that takes it at "capture_at"
        (the cloth folds shut, comes back in the new colour, a ring bursts out). Returns the pin colour."""
        from . import epic as EP
        c0 = EP.banner_color(p.get("flag") or "fihri") or '#8E2B22'; c1 = EP.banner_color(p.get("capture")) if p.get("capture") else None
        ct = p.get("ct"); u = K(t, ct, .7) if (c1 and ct is not None) else 0.0
        col = c1 if u >= .5 else c0; sy = abs(1 - 2 * u) if 0 < u < 1 else 1.0
        from . import syria2 as SY2; kk = kk * SY2.FLAG_K   # 4.24: bigger in 9:16
        ph = 92 * kk; fw, fh = 58 * kk, 38 * kk; top = y - ph
        c.drawLine(x, y, x, top, ink(7 * kk, INK)); c.drawLine(x, y, x, top, ink(3.5 * kk, '#8A6A44'))
        if sy > .03:
            f = skia.Path(); n = 8
            pts_t = [(x + fw * i / n, top + 4 * kk + math.sin(t * 5 - i * .7) * 4 * kk * i / n) for i in range(n + 1)]
            mid = top + 4 * kk + fh / 2
            f.moveTo(x, mid - (fh / 2) * sy)
            for (px, py) in pts_t: f.lineTo(px, mid + (py - mid) * sy)
            for (px, py) in reversed(pts_t): f.lineTo(px, mid + (py + fh - mid) * sy)
            f.close()
            fa = EP.faction(p.get("capture") if u >= .5 and p.get("capture") else (p.get("flag") or "fihri")) or {}
            if fa.get("design"):   # 4.23: a real flag (the regime's / the opposition's ...) painted on the cloth
                from . import modern2 as MW2
                pt = [(px, mid + (py - mid) * sy) for (px, py) in pts_t]; pb = [(px, mid + (py + fh - mid) * sy) for (px, py) in pts_t]
                c.save(); c.clipPath(f, doAntiAlias=True); MW2.flag_cloth(c, fa["design"], pt, pb, .5 * kk); c.restore(); c.drawPath(f, ink(LW * .5 * kk, INK))
            else: shape(c, f, col, LW * .5 * kk)
        if c1 and ct is not None and t >= ct + .35:
            g = K(t, ct + .35, .9)
            if g < 1: c.drawCircle(x, y, (20 + 90 * ease_out(g)) * kk, ink(7 * kk, c1 if c1.upper() not in ("#F7F4EA", "#FFFFFF") else GOLD, int(220 * (1 - g))))
        return (c1 if (c1 and u >= .5) else c0) if (p.get("flag") or c1) else colr(p.get("color"), '#E8503A')

    def _inside(self, x, y, m=24):
        bx0, by0, bx1, by1 = self.box; return bx0 + m < x < bx1 - m and by0 + m < y < by1 - m

    def _frac_to_place(self, r, i):
        key = ("fr", id(r))
        if key not in self.hist:
            pts = r["upts"]; L = geo31.polyline_len(pts) or 1; fr = []; acc = 0.0; idx = [0]
            targets = [(p["lon"], p["lat"]) for p in r["places_res"]]; best = []
            for ti, (lo, la) in enumerate(targets):
                ux, uy = geo31.merc(lo, la); j = min(range(len(pts)), key=lambda q: (pts[q][0] - ux) ** 2 + (pts[q][1] - uy) ** 2 + (0 if q >= (best[-1] if best else 0) else 1e6))
                best.append(j)
            cum = [0.0]
            for q in range(len(pts) - 1): cum.append(cum[-1] + math.hypot(pts[q + 1][0] - pts[q][0], pts[q + 1][1] - pts[q][1]))
            self.hist[key] = [cum[j] / L for j in best]
        return self.hist[key][i]

    def _labels(self, c, v, t, occ):
        S = self.style; span = v.span_deg; box = self.box; bx0, by0, bx1, by1 = box; W_ = bx1 - bx0; mode = self.L["country_names"]
        # highlighted / filled countries always get a name
        forced = {nm for h in self.hi for nm in h["names"] if t >= h["t"] and len(h["names"]) <= 8} | (set(self.fill) if len(self.fill) <= 6 else set())
        cand = []
        for nm, rec in self.countries.items():
            x0, y0 = v.xy(rec["bounds"][0], rec["bounds"][3]); x1, y1 = v.xy(rec["bounds"][2], rec["bounds"][1]); area = abs(x1 - x0) * abs(y1 - y0)
            if mode is False and nm not in forced: continue
            cand.append((area, nm, rec, abs(x1 - x0)))
        cand.sort(key=lambda z: -z[0]); n_ok = 0; maxn = 22 if not NARROW else 12
        for area, nm, rec, wpx in cand:
            f = nm in forced
            thr = (14000 if span > 120 else 9000 if not NARROW else 5000)
            if not f and (mode is False or area < thr): continue
            fadec = 1.0 if f else max(0.0, min(1.0, (area - thr) / (thr * .6)))
            if fadec <= .02: continue
            if not f and n_ok >= maxn: break
            if self.lang == "ar" and not f and not (geo.COUNTRY_AR.get(nm) or geo31.country_meta(nm).get("ar")): continue
            lo, la = rec["centre"]; x, y = v.xy(lo, la); bx0_, by0_, bx1_, by1_ = box
            if not (bx0_ + 20 < x < bx1_ - 20 and by0_ < y < by1_): continue
            txt = geo31.country_name(nm, self.lang if self.lang != "both" else "ar") if self.lang != "both" else self.name(geo31.country_ar(nm), nm)
            size = max(22, min(60 if f else 50, math.sqrt(area) * .17)); size = self._label_fit(txt, size, max(110, wpx * .9))
            if self._put(c, txt, x, y + size * .3, size, None, occ, force=f, alpha=.95 * fadec): n_ok += 1
        # cities
        cm = self.L["cities"]
        if cm is False: return
        zl = math.log2(max(1e-6, 360 * (W_ / 256) / max(span, 1e-6))); cap = 28 if not NARROW else 14; shown = 0
        P = geo31.data()["places"]; order = sorted(range(len(P)), key=lambda i: -(P[i][5] or 0))
        dot = '#FFFFFF' if S["dark"] else '#2A2A33'
        for i in order:
            p = P[i]
            fade = 1.0
            if cm == "auto":
                if p[9] is None or p[9] > zl + .35: continue
                fade = max(0.0, min(1.0, (zl + .35 - p[9]) / .7))
                if fade <= .02: continue
            x, y = v.xy(p[3], p[2])
            if not (bx0 + 14 < x < bx1 - 14 and by0 + 10 < y < by1 - 10): continue
            txt = self.name(p[1], p[0]) if self.lang != "ar" or p[1] else p[0]; size = 30 if p[6] else 26
            if any(abs(q["lon"] - p[3]) < .05 and abs(q["lat"] - p[2]) < .05 for q in self.places + [q for r in self.routes for q in r["places_res"]]): continue
            if self._put(c, txt, x, y - 12, size, None, occ, alpha=.92 * fade, pad=10):
                c.drawCircle(x, y, 5 if p[6] else 3.6, fp(dot)); shown += 1
            if shown >= cap: break

    def _compass(self, c):
        bx0, by0, bx1, by1 = self.box; x, y = bx1 - 90, by1 - 90; S = self.style; ic = S.get("border", INK)
        c.save(); c.translate(x, y)
        for a, ln in ((0, 62), (90, 40), (180, 40), (270, 40)):
            c.save(); c.rotate(a); pa = skia.Path(); pa.moveTo(0, -ln); pa.lineTo(9, 0); pa.lineTo(-9, 0); pa.close(); c.drawPath(pa, fp(S.get("hi") if a == 0 else ic, 230)); c.drawPath(pa, ink(1.6, INK, 200)); c.restore()
        c.drawCircle(0, 0, 8, fp('#FFFFFF', 230)); c.drawCircle(0, 0, 8, ink(2, INK, 220)); label(c, "N" if self.lang != "ar" else "ش", 0, -74, 28, S.get("label", INK), font=self.face, align="center", skew=0); c.restore()

    def _scalebar(self, c, v):
        bx0, by0, bx1, by1 = self.box; lat = v.cy and math.degrees(2 * math.atan(math.exp(v.cy)) - math.pi / 2); kmpx = 111.32 * math.cos(math.radians(lat)) * math.degrees(1 / v.k)
        target = kmpx * 220; mag = 10 ** math.floor(math.log10(max(target, 1))); nice = min((1, 2, 5, 10), key=lambda q: abs(q * mag - target)) * mag; wpx = nice / kmpx; x, y = bx0 + 30, by1 - 40
        c.drawRect(skia.Rect(x, y, x + wpx, y + 8), fp('#FFFFFF', 230)); c.drawRect(skia.Rect(x, y, x + wpx, y + 8), ink(2, INK, 230)); label(c, f"{int(nice):,} km" if self.lang != "ar" else f"{int(nice):,} كم", x + wpx / 2, y - 8, 26, self.style.get("label", INK), font=self.face, align="center", skew=0, stroke=7, stroke_col=self.style.get("halo", "#FFFFFF"))

    def _frame(self, c):
        bx0, by0, bx1, by1 = self.box; S = self.style
        for i, (g, wd) in enumerate(((16, 5), (28, 2))):
            c.drawRect(skia.Rect(bx0 - g, by0 - g, bx1 + g, by1 + g), ink(wd, S["border"], 230))

    def _title(self, c):
        bx0, by0, bx1, by1 = self.box; txt = self.sp["map_title"]; size = fit_size(txt, 54, bx1 - bx0 - 40, self.face)
        label(c, txt, (bx0 + bx1) / 2, by0 + 56, size, self.style.get("label", INK), font=self.face, align="center", skew=0, stroke=size * .3, stroke_col=self.style.get("halo", "#FFFFFF"))


_RP = {}


def _range_points(name, path, b):
    """Deterministic mountain-symbol positions inside a range polygon (unit coords), computed once."""
    key = (name, round(b.left(), 3), round(b.top(), 3))
    if key in _RP: return _RP[key]
    step = _range_points.base; pts = []; x = b.left()
    rng = np.random.default_rng(abs(hash(name)) % 2 ** 32); ii = 0
    while x < b.right():
        y = b.top(); jj = 0
        while y < b.bottom():
            jx, jy = (rng.random() - .5) * step * .7, (rng.random() - .5) * step * .7
            if path.contains(x + jx, y + jy): pts.append((x + jx, y + jy))
            y += step; jj += 1
        x += step; ii += 1
    _RP[key] = pts; return pts


_range_points.base = math.radians(.35)
