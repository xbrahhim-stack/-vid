"""4.27: data packs - a new country / topic as one JSON file, with no code.

A pack is engine/data/packs/<name>.json (always loaded) or <project>/packs/*.json (loaded for that project only), or a file
named in story.json "packs": ["lebanon", "my_pack.json"].  Every key is optional:

{
  "name": "lebanon",
  "roles":    {"lebanese_man": {"outfit": "jacket", "color": "#4A5A6A", "moustache": true, "skin": "tan"}, ...},
  "roles_ar": {"لبناني": "lebanese_man", ...},
  "cities":   [{"en": "Tripoli LB", "ar": "طرابلس", "lat": 34.44, "lon": 35.83}, ...],      (or "Tripoli LB|طرابلس|34.44|35.83")
  "aliases":  {"طرابلس الشام": "Tripoli LB"},
  "flags":    {"lebanon": {"stripes": ["#ED1C24", "#FFFFFF", "#ED1C24"], "sizes": [1, 2, 1], "dir": "h",
                           "triangle": null, "stars": [], "emblem": {"shape": "tree", "col": "#00A651", "r": .16}}},
  "factions": {"lb_army": {"banner": "#ED1C24", "cloth": "#5A6A4A", "hat_col": "#3A4A2A", "design": "lebanon", "ar": "الجيش", "en": "the army"}},
  "factions_ar": {"الجيش اللبناني": "lb_army"},
  "provinces": {"country": "Lebanon", "file": "lebanon_gov.json"}       (same format as data/syria_gov.json, path relative to the pack)
}

Roles are made from the existing outfit / hat / face parts (any key make_look accepts), so a role never needs new drawing code.
A pack can add, never replace: a key that already exists in the engine (a role, a city, a faction, a flag) is kept as it was
and reported, so old videos render the same.
"""
import os
import json
import glob

HERE = os.path.dirname(os.path.abspath(__file__))
PACK_DIR = os.path.join(HERE, "data", "packs")
FLAGS = {}         # design name -> flag spec (drawn by draw_flag below, from modern2.flag_cloth)
LOADED = {}        # pack file -> summary
NOTES = []         # what was skipped (already existed)


def _read(path):
    with open(path, encoding="utf-8") as f: return json.load(f)


def _city(rec):
    if isinstance(rec, str):
        en, ar, la, lo = rec.split("|"); return dict(en=en.strip(), ar=ar.strip(), lat=float(la), lon=float(lo))
    return dict(en=rec["en"], ar=rec.get("ar", rec["en"]), lat=float(rec["lat"]), lon=float(rec["lon"]))


def load(path):
    """Register one pack file. Returns a summary dict; safe to call twice (the second call does nothing)."""
    path = os.path.abspath(path)
    if path in LOADED: return LOADED[path]
    d = _read(path); base = os.path.dirname(path); name = d.get("name") or os.path.splitext(os.path.basename(path))[0]
    from . import kit_extra as KX, geo, epic as EP, modern2 as MW2, syria2 as S2
    from .kit import make_look
    n = dict(name=name, roles=0, cities=0, flags=0, factions=0, provinces=None)
    for k, v in (d.get("roles") or {}).items():
        if k in KX.ROLES: NOTES.append(f"pack {name}: role '{k}' already exists, kept the engine's"); continue
        make_look(dict(v)); KX.ROLES[k] = dict(v); n["roles"] += 1          # make_look raises on an unknown part: a bad pack fails here, early
    for k, v in (d.get("roles_ar") or {}).items(): KX.ROLE_AR.setdefault(k, v)
    for rec in d.get("cities") or []:
        c = _city(rec); key_en, key_ar = geo._norm(c["en"]), geo._norm(c["ar"])
        if key_en in geo._CITY_INDEX: NOTES.append(f"pack {name}: city '{c['en']}' already exists, kept the engine's"); continue
        geo._CITY_LIST.append(c); geo._CITY_INDEX[key_en] = c; geo._CITY_INDEX.setdefault(key_ar, c); n["cities"] += 1
    for k, v in (d.get("aliases") or {}).items():
        c = geo.city(v)
        if c: geo._CITY_INDEX.setdefault(geo._norm(k), c)
    for k, v in (d.get("flags") or {}).items():
        if k in MW2.FLAG_DESIGNS: NOTES.append(f"pack {name}: flag '{k}' already exists, kept the engine's"); continue
        FLAGS[k] = dict(v); MW2.FLAG_DESIGNS = tuple(MW2.FLAG_DESIGNS) + (k,); n["flags"] += 1
    for k, v in (d.get("factions") or {}).items():
        if k in EP.FACTIONS: NOTES.append(f"pack {name}: faction '{k}' already exists, kept the engine's"); continue
        f = dict(v); f.setdefault("cloth", "#5A6A4A"); f.setdefault("hat_col", "#3A4A2A"); f.setdefault("ar", k); f.setdefault("en", k)
        EP.FACTIONS[k] = f; S2.PROV_COL.setdefault(k, f.get("banner", "#9A9A9A")); n["factions"] += 1
    for k, v in (d.get("factions_ar") or {}).items(): EP.FACTION_AR.setdefault(k, v)
    pv = d.get("provinces")
    if pv:
        key = str(pv["country"]).lower()
        if key in S2.GOV_FILES: NOTES.append(f"pack {name}: provinces of '{pv['country']}' already exist, kept the engine's")
        else: S2.GOV_FILES[key] = os.path.join(base, pv["file"]); n["provinces"] = pv["country"]
    LOADED[path] = n; return n


def load_builtin():
    for f in sorted(glob.glob(os.path.join(PACK_DIR, "*.json"))): load(f)


def load_for_project(P, story):
    """engine packs + <project>/packs/*.json + the story's "packs" list (a name in data/packs, or a path relative to the project)."""
    load_builtin()
    for f in sorted(glob.glob(os.path.join(P, "packs", "*.json"))): load(f)
    for p in story.get("packs") or []:
        cand = [p if os.path.isabs(p) else os.path.join(P, p), os.path.join(PACK_DIR, p if p.endswith(".json") else p + ".json")]
        f = next((c for c in cand if os.path.isfile(c)), None)
        if not f: raise SystemExit(f"story \"packs\": no pack '{p}' (looked in the project and in engine/data/packs)")
        load(f)


# ------------------------------------------------------------------ the generic flag (stripes + triangle + stars + emblem)
def draw_flag(c, m, spec, s, star_fn, band, uvpoly):
    """m: (u, v) -> screen on the waving cloth, u from the pole outward, v from top to bottom."""
    from .kit import fp
    cols = spec.get("stripes") or ["#FFFFFF"]; sz = spec.get("sizes") or [1] * len(cols); tot = float(sum(sz)); a = 0.0
    for col, w in zip(cols, sz):
        b = a + w / tot
        if spec.get("dir", "h") == "v": band(c, m, a, b, 0, 1, col)
        else: band(c, m, 0, 1, a, b, col)
        a = b
    tri = spec.get("triangle")
    if tri: uvpoly(c, m, [(0, 0), (float(spec.get("triangle_w", .38)), .5), (0, 1)], tri)
    for st in spec.get("stars") or []:   # [u, v, r, col]
        x, y = m(st[0], st[1]); c.drawPath(star_fn(x, y, st[2] * 100 * s), fp(st[3] if len(st) > 3 else "#FFFFFF"))
    em = spec.get("emblem")
    if em:
        x, y = m(em.get("u", .5), em.get("v", .5)); r = em.get("r", .15) * 100 * s
        if em.get("shape") == "star": c.drawPath(star_fn(x, y, r), fp(em.get("col", "#FFFFFF")))
        elif em.get("shape") == "tree":   # a cedar / pine: three stacked tiers and a trunk, in the flag's uv space
            import skia
            u, v, k = em.get("u", .5), em.get("v", .5), em.get("r", .15)
            for i, (wd, top, bot) in enumerate(((.10, -.95, -.35), (.15, -.55, .1), (.2, -.15, .55))):
                pts = [m(u, v + top * k * 1.6), m(u + wd * k * 4.2, v + bot * k * 1.6), m(u - wd * k * 4.2, v + bot * k * 1.6)]
                pa = skia.Path(); pa.moveTo(*pts[0]); pa.lineTo(*pts[1]); pa.lineTo(*pts[2]); pa.close(); c.drawPath(pa, fp(em.get("col", "#00A651")))
            band(c, m, u - .012, u + .012, v + .55 * k * 1.6, v + .85 * k * 1.6, em.get("trunk", em.get("col", "#00A651")))
        else: c.drawCircle(x, y, r, fp(em.get("col", "#FFFFFF")))
