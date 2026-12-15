"""PRO 3.1 geography data layer (extends engine/geo.py, does not replace it).

Data: engine/data/geo31.json, built by scripts/build_geo31.py from Natural Earth 1:50m (public domain):
  countries meta (Arabic names from Wikidata via Natural Earth, continent, ISO codes) - 1251 populated places with real coordinates, Arabic and English names -
  lakes, rivers, terrain regions (ranges / deserts / plateaus / plains), first-level admin borders.
Nothing is invented: places come from the data (or from the 190-city curated list in geo.py, which wins when a name is in both), routes are great-circle
geometry between real coordinates, and anything that is not in the data (historical borders, roads) must be supplied by the user as GeoJSON or waypoints.
"""
import json, math, os, re
from functools import lru_cache
import skia
from . import geo
from .geo import _norm

_D = None


def data():
    global _D
    if _D is None:
        with open(os.path.join(geo.HERE, "data", "geo31.json"), encoding="utf-8") as f: _D = json.load(f)
    return _D


# ------------------------------------------------------------------ names
def country_meta(key): return data()["countries"].get(key, {})


def country_ar(key):
    m = country_meta(key); return geo.COUNTRY_AR.get(key) or m.get("ar") or key  # the curated Arabic name wins


def country_name(key, lang="ar"): return country_ar(key) if lang == "ar" else key


def continents():
    out = {}
    for n, m in data()["countries"].items(): out.setdefault(m.get("continent"), []).append(n)
    return out


CONT_AR = {"Asia": "آسيا", "Africa": "أفريقيا", "Europe": "أوروبا", "North America": "أمريكا الشمالية", "South America": "أمريكا الجنوبية", "Oceania": "أوقيانوسيا", "Antarctica": "القارة القطبية الجنوبية"}
CONT_ALIAS = {"آسيا": "Asia", "اسيا": "Asia", "أفريقيا": "Africa", "افريقيا": "Africa", "أوروبا": "Europe", "اوروبا": "Europe", "أمريكا الشمالية": "North America", "امريكا الشمالية": "North America",
              "أمريكا الجنوبية": "South America", "امريكا الجنوبية": "South America", "أوقيانوسيا": "Oceania", "اوقيانوسيا": "Oceania", "asia": "Asia", "africa": "Africa", "europe": "Europe",
              "north america": "North America", "south america": "South America", "oceania": "Oceania", "antarctica": "Antarctica"}


def group_countries(spec):
    """'Asia' | 'continent:Asia' | 'subregion:Western Asia' | 'gcc' | [names...] -> list of Natural Earth country names."""
    if isinstance(spec, (list, tuple)): return [k for k in (geo.country_key(x) for x in spec) if k]
    s = str(spec); low = s.lower().strip()
    if low.startswith("continent:"): s = s[10:]; low = s.lower().strip()
    if low.startswith("subregion:"):
        sub = s[10:].strip(); return [n for n, m in data()["countries"].items() if (m.get("sub") or "").lower() == sub.lower()]
    c = CONT_ALIAS.get(low) or CONT_ALIAS.get(s.strip())
    if c: return [n for n, m in data()["countries"].items() if m.get("continent") == c]
    if low in GROUPS: return [n for n in GROUPS[low] if n in data()["countries"]]
    k = geo.country_key(s); return [k] if k else []


GROUPS = {"gcc": ["Saudi Arabia", "United Arab Emirates", "Qatar", "Bahrain", "Kuwait", "Oman"], "خليجي": ["Saudi Arabia", "United Arab Emirates", "Qatar", "Bahrain", "Kuwait", "Oman"],
          "دول الخليج": ["Saudi Arabia", "United Arab Emirates", "Qatar", "Bahrain", "Kuwait", "Oman"], "levant": ["Syria", "Lebanon", "Jordan", "Palestine", "Israel"], "g7": ["United States of America", "Canada", "United Kingdom", "France", "Germany", "Italy", "Japan"],
          "eu": ["Austria", "Belgium", "Bulgaria", "Croatia", "Cyprus", "Czechia", "Denmark", "Estonia", "Finland", "France", "Germany", "Greece", "Hungary", "Ireland", "Italy", "Latvia", "Lithuania", "Luxembourg", "Malta", "Netherlands", "Poland", "Portugal", "Romania", "Slovakia", "Slovenia", "Spain", "Sweden"],
          "brics": ["Brazil", "Russia", "India", "China", "South Africa", "Egypt", "Ethiopia", "Iran", "United Arab Emirates"], "arab league": ["Saudi Arabia", "United Arab Emirates", "Qatar", "Bahrain", "Kuwait", "Oman", "Yemen", "Iraq", "Syria", "Jordan", "Lebanon", "Palestine", "Egypt", "Libya", "Tunisia", "Algeria", "Morocco", "Mauritania", "Sudan", "Somalia", "Djibouti", "Comoros"],
          "الجامعة العربية": ["Saudi Arabia", "United Arab Emirates", "Qatar", "Bahrain", "Kuwait", "Oman", "Yemen", "Iraq", "Syria", "Jordan", "Lebanon", "Palestine", "Egypt", "Libya", "Tunisia", "Algeria", "Morocco", "Mauritania", "Sudan", "Somalia", "Djibouti"]}


@lru_cache(maxsize=1)
def _place_index():
    idx = {}
    for i, p in enumerate(data()["places"]):
        for nm in (p[0], p[1]):
            if nm: idx.setdefault(_norm(nm), []).append(i)
    return idx


def find_place(name, country=None):
    """-> dict(en, ar, lat, lon, pop, capital, iso2, country, curated) or None.  `country` (name or ISO code) disambiguates ("Cordoba" + "Spain")."""
    name = str(name).strip()
    if "," in name and country is None: name, country = [x.strip() for x in name.split(",", 1)]
    c = geo.city(name)
    if c is not None and country:   # "Cordoba, Spain": trust the curated entry only when the data has no better match for that country
        ck = geo.country_key(country)
        if not [i for i in (_place_index().get(_norm(name)) or []) if data()["places"][i][8] == ck or data()["places"][i][7] == str(country).upper()]: pass
        else: c = None
    if c is not None: return dict(en=c["en"], ar=c["ar"], lat=c["lat"], lon=c["lon"], pop=0, capital=0, iso2=None, country=None, curated=True)
    k = _norm(name); cand = _place_index().get(k) or (_place_index().get(k[2:]) if k.startswith("ال") else None) or []
    P = data()["places"]
    if country:
        ck = geo.country_key(country); iso = (country_meta(ck).get("iso2") if ck else None) or str(country).upper()
        f = [i for i in cand if P[i][7] == iso or P[i][8] == ck]; cand = f or cand
    if not cand: return None
    i = max(cand, key=lambda j: P[j][5] or 0); p = P[i]
    return dict(en=p[0], ar=p[1] or p[0], lat=p[2], lon=p[3], pop=p[5], capital=p[6], iso2=p[7], country=p[8], curated=False)


def resolve_place(p, country=None):
    """Like geo.resolve_place but also knows the 1251 Natural Earth cities. Accepts str or dict(city|name, lat, lon, label, ...)."""
    if isinstance(p, str): p = {"city": p}
    p = dict(p); ref = p.get("city") or (p.get("name") if "lat" not in p else None)
    if ref:
        f = find_place(ref, p.get("country") or country)
        if f is None and "lat" not in p: raise ValueError(f"unknown place '{ref}'. Use another spelling, add the country ('Cordoba, Spain'), or give lat/lon. Search: python3 -m engine find '{ref}'")
        if f: p.setdefault("lat", f["lat"]); p.setdefault("lon", f["lon"]); p.setdefault("name_en", f["en"]); p.setdefault("name_ar", f["ar"])
    p.setdefault("name_en", p.get("name", "")); p.setdefault("name_ar", p.get("name", "")); return p


def search(q, limit=10):
    k = _norm(q); out = []
    for i, p in enumerate(data()["places"]):
        if k in _norm(p[0]) or (p[1] and k in _norm(p[1])): out.append((p[5] or 0, p[0], p[1], p[8], p[2], p[3]))
    for c in geo._CITY_LIST:
        if k in _norm(c["en"]) or k in _norm(c["ar"]): out.append((1e9, c["en"], c["ar"], "(curated)", c["lat"], c["lon"]))
    out.sort(reverse=True); return out[:limit]


# ------------------------------------------------------------------ geometry
def great_circle(a, b, n=64):
    """[(lon, lat)...] along the great circle from a=(lon,lat) to b (real geodesic, not drawn by hand). Longitudes are unwrapped to stay continuous."""
    lo1, la1, lo2, la2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    d = 2 * math.asin(min(1, math.sqrt(math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2)))
    if d < 1e-9: return [tuple(a), tuple(b)]
    out = []; prev = None
    for i in range(n + 1):
        f = i / n; A = math.sin((1 - f) * d) / math.sin(d); B = math.sin(f * d) / math.sin(d)
        x = A * math.cos(la1) * math.cos(lo1) + B * math.cos(la2) * math.cos(lo2); y = A * math.cos(la1) * math.sin(lo1) + B * math.cos(la2) * math.sin(lo2); z = A * math.sin(la1) + B * math.sin(la2)
        lat = math.degrees(math.atan2(z, math.hypot(x, y))); lon = math.degrees(math.atan2(y, x))
        if prev is not None:
            while lon - prev > 180: lon -= 360
            while lon - prev < -180: lon += 360
        out.append((lon, lat)); prev = lon
    return out


def spline(pts, n=24):
    """Catmull-Rom through user waypoints [(lon, lat)...] (a schematic road / trade-route line between REAL places, not surveyed geometry)."""
    if len(pts) < 3: return [pts[0], pts[-1]] if len(pts) == 2 else list(pts)
    P = [pts[0]] + list(pts) + [pts[-1]]; out = []
    for i in range(1, len(P) - 2 + 1):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
        for k in range(n):
            t = k / n; t2 = t * t; t3 = t2 * t
            out.append(tuple(.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    out.append(tuple(pts[-1])); return out


def polyline_len(pts):
    return sum(math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1))


def point_at(pts, f):
    """Point and heading at fraction f along a polyline (in whatever units pts are)."""
    if len(pts) == 1: return pts[0], 0.0
    L = polyline_len(pts); target = max(0.0, min(1.0, f)) * L; acc = 0.0
    for i in range(len(pts) - 1):
        seg = math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1])
        if acc + seg >= target or i == len(pts) - 2:
            u = 0 if seg == 0 else max(0.0, min(1.0, (target - acc) / seg)); x = pts[i][0] + (pts[i + 1][0] - pts[i][0]) * u; y = pts[i][1] + (pts[i + 1][1] - pts[i][1]) * u
            return (x, y), math.atan2(pts[i + 1][1] - pts[i][1], pts[i + 1][0] - pts[i][0])
        acc += seg


def haversine_km(a, b):
    lo1, la1, lo2, la2 = map(math.radians, (a[0], a[1], b[0], b[1])); h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 12742 * math.asin(min(1, math.sqrt(h)))


# ------------------------------------------------------------------ projected skia paths (unit Mercator coordinates, built once per process, drawn with a matrix every frame)
def merc(lon, lat):
    lat = max(-85, min(85, lat)); return math.radians(lon), math.log(math.tan(math.pi / 4 + math.radians(lat) / 2))


def _split_ring(ring):
    """Split a lon/lat ring at the antimeridian: [[(lon, lat)...], ...]; each piece ends exactly on +-180 so a filled piece never draws a chord across the map."""
    pieces = [[]]; prev = None
    for (lo, la) in ring:
        if prev is not None and abs(lo - prev[0]) > 180:
            plo, pla = prev; e = 180.0 if plo > 0 else -180.0; lo2 = lo + 360 if lo < 0 else lo - 360   # lo on the same side as prev
            t = (e - plo) / (lo2 - plo) if lo2 != plo else 0.5; ya = pla + (la - pla) * t
            pieces[-1].append((e, ya)); pieces.append([(-e, ya)])
        pieces[-1].append((lo, la)); prev = (lo, la)
    if len(pieces) >= 3 or (len(pieces) == 2 and False):
        if abs(ring[0][0] - ring[-1][0]) < 1e-6 and abs(ring[0][1] - ring[-1][1]) < 1e-6:   # closed ring that started in the middle of a piece: its last and first pieces are ONE contour
            pieces = [pieces[-1] + pieces[0][1:]] + pieces[1:-1]
    return pieces


def _ring_path(ring, close=True, shift=0.0):
    """Filled path of a ring (pieces closed along the antimeridian)."""
    p = skia.Path()
    for pc in _split_ring(ring):
        first = True
        for (lo, la) in pc:
            x, y = merc(lo + shift, la)
            if first: p.moveTo(x, y); first = False
            else: p.lineTo(x, y)
        if close: p.close()
    return p


def _ring_stroke(ring, shift=0.0):
    """Outline of a ring: a ring that crosses the antimeridian is drawn as open pieces (no vertical line along 180 deg)."""
    pcs = _split_ring(ring); p = skia.Path()
    for pc in pcs:
        first = True
        for (lo, la) in pc:
            x, y = merc(lo + shift, la)
            if first: p.moveTo(x, y); first = False
            else: p.lineTo(x, y)
        if len(pcs) == 1: p.close()
    return p


@lru_cache(maxsize=1)
def country_paths():
    out = {}
    for rec in geo.countries():
        if rec["n"] == "Antarctica": continue
        p = skia.Path(); sp_ = skia.Path()
        for ring in rec["r"]: p.addPath(_ring_path(ring)); sp_.addPath(_ring_stroke(ring))
        big = max(rec["r"], key=lambda r_: (max(q[0] for q in r_) - min(q[0] for q in r_)) * (max(q[1] for q in r_) - min(q[1] for q in r_)))
        lo = [q[0] for q in big]; la = [q[1] for q in big]; out[rec["n"]] = dict(path=p, spath=sp_, centre=((max(lo) + min(lo)) / 2, (max(la) + min(la)) / 2), bounds=(min(lo), min(la), max(lo), max(la)), rings=rec["r"])
    return out


@lru_cache(maxsize=1)
def lake_paths(): return [(l, _ring_path(l["r"])) for l in data()["lakes"]]


@lru_cache(maxsize=1)
def river_paths():
    out = []
    for r in data()["rivers"]:
        p = skia.Path(); first = True
        for (lo, la) in r["l"]:
            x, y = merc(lo, la)
            if first: p.moveTo(x, y); first = False
            else: p.lineTo(x, y)
        out.append((r, p))
    return out


@lru_cache(maxsize=1)
def region_paths(): return [(r, _ring_path(r["r"])) for r in data()["regions"]]


@lru_cache(maxsize=1)
def admin1_paths(): return [(r, _ring_path(r["r"])) for r in data()["admin1"]]


def bbox_of_country(name, pad=.12):
    k = geo.country_key(name)
    if k is None: raise ValueError(f"unknown country '{name}'")
    rec = country_paths().get(k)
    if rec is None: raise ValueError(f"no geometry for '{k}'")
    # use the rings that hold most of the area (ignore far islands: France's Guiana, USA's Hawaii/Alaska stay in the box unless `main_only`)
    w, s, e, n = rec["bounds"]
    big = []
    for ring in rec["rings"]:
        xs = [q[0] for q in ring]; ys = [q[1] for q in ring]; big.append(((max(xs) - min(xs)) * (max(ys) - min(ys)), min(xs), min(ys), max(xs), max(ys)))
    tot = sum(b[0] for b in big) or 1; keep = [b for b in big if b[0] > tot * .02] or big
    w, s, e, n = min(b[1] for b in keep), min(b[2] for b in keep), max(b[3] for b in keep), max(b[4] for b in keep)
    dw, dh = (e - w) * pad, (n - s) * pad; return (w - dw, s - dh, e + dw, n + dh)


def grid_step(span):
    for st in (.1, .25, .5, 1, 2, 5, 10, 15, 30):
        if span / st <= 14: return st
    return 30


# ------------------------------------------------------------------ new map styles (the 4 old ones stay in geo.STYLES)
NEW_STYLES = {
    "realistic": dict(ocean="#2F78B4", ocean2="#1E5A94", land=("#8DB36B",), border="#4F6A3A", grid="#5C95C8", hi="#FFB000", dark=False, terrain=True, rivers=True, lakes="#58A4DA", shade=True, label="#10231A", border_w=1.6, halo="#FFFFFF"),
    "documentary_dark": dict(ocean="#070B16", ocean2="#0B1224", land=("#17233B", "#1B2A46", "#15203A"), border="#3C5A8E", grid="#101A30", hi="#4FE3FF", dark=True, rivers=False, lakes="#0B1224", label="#DCE6FF", border_w=1.5, halo="#050810", glow=True),
    "political": dict(ocean="#BFE0F4", ocean2="#A8D2EC", land=("#F4B183", "#A9D18E", "#FFD966", "#9DC3E6", "#C9A7E0", "#F4A6A6", "#8FD9C7", "#E6D3A3"), border="#FFFFFF", grid="#9CC6E0", hi="#D9302C", dark=False, lakes="#BFE0F4", label="#1B2230", border_w=2.4, halo="#FFFFFF"),
    "historical_paper": dict(ocean="#D9C593", ocean2="#CDB77D", land=("#EEDFB6", "#E9D7A8", "#F1E4BE"), border="#7A5C34", grid="#B79F66", hi="#8E2B1E", dark=False, rivers=True, lakes="#CDB77D", label="#4A3418", border_w=1.8, halo="#F1E4BE", paper=True, font=("amiri", "playfair"), compass=True, frame=True, sepia=True),
    "stickman": dict(ocean="#9AD8F2", ocean2="#8CCDEA", land=("#FFE9A8", "#C9EBA0", "#FFC9A0", "#D5C8F5", "#FFD0E0"), border="#18161B", grid="#7CC3E4", hi="#FF5A47", dark=False, lakes="#9AD8F2", label="#18161B", border_w=3.6, halo="#FFFFFF", cartoon=True, font=("marhey", "kalam")),
}
NEW_STYLES["night"] = None  # (the original 'night' is kept as is)
del NEW_STYLES["night"]
STYLE_ALIAS = {"realistic": "realistic", "real": "realistic", "واقعي": "realistic", "documentary": "documentary_dark", "documentary_dark": "documentary_dark", "وثائقي": "documentary_dark",
               "political": "political", "سياسي": "political", "historical": "historical_paper", "historical_paper": "historical_paper", "تاريخي": "historical_paper", "ورقي": "historical_paper",
               "stickman": "stickman", "ستيكمان": "stickman"}


def style_for(name):
    n = STYLE_ALIAS.get(str(name or "modern").lower(), str(name or "modern").lower())
    if n in NEW_STYLES: return dict(geo.STYLES["modern"], **NEW_STYLES[n]), n
    if n in geo.STYLES: return dict(geo.STYLES[n]), n
    raise ValueError(f"unknown map style '{name}'. Known: {', '.join(list(geo.STYLES) + list(NEW_STYLES))}")


ALL_STYLES = lambda: list(geo.STYLES) + list(NEW_STYLES)


def load_overlay(path):
    """User-supplied GeoJSON (Polygon / MultiPolygon / LineString) -> [(kind, rings)]: how historical borders, roads or custom areas are added without inventing data."""
    with open(path, encoding="utf-8") as f: gj = json.load(f)
    feats = gj["features"] if gj.get("type") == "FeatureCollection" else [gj if gj.get("type") == "Feature" else {"geometry": gj, "properties": {}}]
    out = []
    for ft in feats:
        g = ft["geometry"]; pr = ft.get("properties", {}) or {}
        if g["type"] == "Polygon": out.append(("poly", [[tuple(q[:2]) for q in g["coordinates"][0]]], pr))
        elif g["type"] == "MultiPolygon": out.append(("poly", [[tuple(q[:2]) for q in poly[0]] for poly in g["coordinates"]], pr))
        elif g["type"] == "LineString": out.append(("line", [[tuple(q[:2]) for q in g["coordinates"]]], pr))
        elif g["type"] == "MultiLineString": out.append(("line", [[tuple(q[:2]) for q in l] for l in g["coordinates"]], pr))
        elif g["type"] == "Point": out.append(("point", [[tuple(g["coordinates"][:2])]], pr))
    return out
