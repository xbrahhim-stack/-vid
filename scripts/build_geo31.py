"""Builds engine/data/geo31.json from Natural Earth (public domain) GeoJSON files.  python3 scripts/build_geo31.py <dir with ne_*.geojson>
Natural Earth: https://www.naturalearthdata.com  (public domain, no attribution required; credited anyway in docs/FONTS_AND_MAPS_LICENSES.md)"""
import json, sys, os
src = sys.argv[1] if len(sys.argv) > 1 else "/tmp/ne"
out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "engine", "data", "geo31.json")
def load(n): return json.load(open(os.path.join(src, n + ".geojson"), encoding="utf-8"))["features"]
def dp(pts, eps):
    if len(pts) < 4 or eps <= 0: return pts
    keep = [0, len(pts) - 1]; stack = [(0, len(pts) - 1)]
    while stack:
        a, b = stack.pop(); (x1, y1), (x2, y2) = pts[a], pts[b]; dx, dy = x2 - x1, y2 - y1; d2 = dx * dx + dy * dy or 1e-12; md, mi = -1, None
        for i in range(a + 1, b):
            x, y = pts[i]; t = max(0, min(1, ((x - x1) * dx + (y - y1) * dy) / d2)); e = (x - (x1 + t * dx)) ** 2 + (y - (y1 + t * dy)) ** 2
            if e > md: md, mi = e, i
        if md > eps * eps: keep.append(mi); stack += [(a, mi), (mi, b)]
    return [pts[i] for i in sorted(keep)]
def rings(geom, eps=.03, closed=True):
    t = geom["type"]; cs = geom["coordinates"]; res = []
    polys = [cs] if t == "Polygon" else cs if t == "MultiPolygon" else []
    for poly in polys:
        for r in poly[:1]:  # outer ring only (holes are tiny lakes already provided separately)
            q = dp([(round(x, 2), round(y, 2)) for x, y in r], eps)
            if len(q) >= 4: res.append(q)
    return res
def lines(geom, eps=.04):
    t = geom["type"]; cs = geom["coordinates"]; ls = [cs] if t == "LineString" else cs if t == "MultiLineString" else []
    return [dp([(round(x, 2), round(y, 2)) for x, y in l], eps) for l in ls if len(l) >= 2]
D = dict(source="Natural Earth 1:50m (public domain) - https://www.naturalearthdata.com", countries={}, places=[], lakes=[], rivers=[], regions=[], admin1=[])
for f in load("ne_50m_admin_0_countries"):
    p = f["properties"]; D["countries"][p["NAME"]] = dict(ar=p.get("NAME_AR") or "", continent=p.get("CONTINENT"), sub=p.get("SUBREGION"), iso2=p.get("ISO_A2"), iso3=p.get("ISO_A3"), pop=p.get("POP_EST"), type=p.get("TYPE"), long=p.get("NAME_LONG"))
for f in load("ne_50m_populated_places"):
    p = f["properties"]; D["places"].append([p["NAME"], p.get("NAME_AR") or "", round(p["LATITUDE"], 3), round(p["LONGITUDE"], 3), p.get("SCALERANK", 9), p.get("POP_MAX", 0), 1 if p.get("ADM0CAP") == 1 else 0, p.get("ISO_A2"), p.get("ADM0NAME"), p.get("MIN_ZOOM", 7)])
for f in load("ne_50m_lakes"):
    p = f["properties"]
    for r in rings(f["geometry"], .02): D["lakes"].append(dict(n=p.get("name_en") or p.get("name"), ar=p.get("name_ar") or "", sr=p.get("scalerank", 5), r=r))
for f in load("ne_50m_rivers_lake_centerlines"):
    p = f["properties"]
    for l in lines(f["geometry"]): D["rivers"].append(dict(n=p.get("name_en") or p.get("name") or "", sr=p.get("scalerank", 5), l=l))
for f in load("ne_50m_geography_regions_polys"):
    p = f["properties"]
    if p["FEATURECLA"] not in ("Range/mtn", "Desert", "Plateau", "Plain", "Basin"): continue
    for r in rings(f["geometry"], .08): D["regions"].append(dict(n=p.get("NAME_EN") or p.get("NAME"), ar=p.get("NAME_AR") or "", cls=p["FEATURECLA"], sr=p.get("SCALERANK", 5), r=r))
for f in load("ne_50m_admin_1_states_provinces"):
    p = f["properties"]
    for r in rings(f["geometry"], .06): D["admin1"].append(dict(n=p.get("name"), iso=p.get("iso_a2"), r=r))
json.dump(D, open(out, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print(out, os.path.getsize(out) // 1024, "KB", {k: (len(v) if hasattr(v, "__len__") else v) for k, v in D.items() if k != "source"})
