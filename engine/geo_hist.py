"""Historical maps (PRO 4.16): a geomap with "era" hides today's borders, country names and cities, keeps the coasts,
names the old regions (الشام، العراق، إفريقية، الأندلس ...) and can colour the realms of the time.

Spec keys on a geomap (all optional except era):
  "era": 755                      turns historical mode on (any truthy value; the number is only for your notes)
  "realms": ["abbasid", {"realm": "andalus", "color": "#FFFFFF", "at": "قرطبة", "label": true}, "byzantium"]
  "regions": "auto" | false | ["الشام", "العراق", ...]   old region names (auto = all that fit)
  "legend": true                  a small key of the realms (default on when realms are shown)
The outlines are approximate (the 8th century, drawn by hand from historical atlases): good for a story, not for a scholar's atlas."""
import math
from functools import lru_cache
import skia
from .kit import fp, ink, label, K, ease, NARROW, text_w
from . import geo31

# realm -> (rings [(lon, lat)...], default colour, alpha, Arabic name, English name). Rings may run over the sea: they are clipped to the land.
REALMS = {
    "abbasid": ([[(15, 33.2), (15, 29), (25, 22), (37.6, 22), (38.8, 19), (41.5, 15), (43.3, 12.6), (52, 12), (60, 22), (66, 25), (71, 30), (72.5, 36), (70.5, 42),
                  (60, 44.5), (54, 42), (49, 41.5), (46.5, 42), (43.5, 41), (40.6, 39.4), (38.2, 38.2), (36.6, 37.3), (36.0, 36.3), (34, 35.6), (28, 34), (20, 33.2)]],
                "#1E1E22", .22, "الدولة العباسية", "Abbasid Caliphate"),
    "umayyad": ([[(-10, 33), (-10, 28), (15, 25), (25, 22), (37.6, 22), (38.8, 19), (41.5, 15), (43.3, 12.6), (52, 12), (60, 22), (66, 25), (71, 30), (72.5, 36), (70.5, 42),
                  (60, 44.5), (54, 42), (49, 41.5), (46.5, 42), (43.5, 41), (40.6, 39.4), (38.2, 38.2), (36.6, 37.3), (36.0, 36.3), (34, 35.6), (28, 34), (12, 38), (7.5, 37.6),
                  (1, 37.2), (-1.5, 36.05), (-6, 35.97), (-11, 35.5)],
                 [(-9.8, 36.05), (-6, 36.02), (-2, 36.45), (0, 37.6), (1.2, 40.2), (3.4, 42.0), (3.2, 43.4), (-1.5, 43.2), (-5.5, 43.2), (-9.8, 42.6)]],
                "#F4F1E8", .62, "الدولة الأموية", "Umayyad Caliphate"),
    "andalus": ([[(-9.8, 36.05), (-6, 36.02), (-2, 36.45), (0, 37.6), (1.2, 40.2), (3.4, 42.0), (3.0, 42.45), (0, 42.75), (-2.5, 42.4), (-5.5, 41.6), (-8, 41.5), (-9.8, 41.4)]],
                "#F4F1E8", .62, "الأندلس", "al-Andalus"),
    "ifriqiya": ([[(7.6, 37.6), (12, 37.6), (15.5, 33.5), (15, 29), (8, 29), (7.6, 33)]], "#C06A3A", .28, "إفريقية", "Ifriqiya"),
    "maghreb": ([[(-11, 27.5), (-11, 35.5), (-6, 35.97), (-1.5, 36.05), (1, 37.2), (7.6, 37.6), (7.6, 29), (-2, 27)]], "#C9A04A", .28, "بلاد البربر", "Berber lands"),
    "byzantium": ([[(36.0, 36.3), (36.6, 37.3), (38.2, 38.2), (40.6, 39.4), (42, 41.4), (41.5, 43), (33, 43), (29, 42.6), (28.2, 43.4), (26, 42.3), (23, 41.6), (20.5, 41.2),
                    (19.2, 40.2), (21, 36.2), (23, 34.6), (27, 34.6), (29, 35.6), (34, 35.6)],
                   [(12, 36.4), (15.9, 36.4), (16.2, 38.6), (15.4, 40.1), (17.3, 41.2), (18.8, 40.1), (17, 37.8), (15.7, 36.4)], [(12.2, 36.5), (15.8, 36.5), (15.7, 38.4), (12.2, 38.3)]],
                  "#7A4FA0", .26, "بلاد الروم", "Byzantine Empire"),
    "franks": ([[(-2, 43.35), (3.2, 42.4), (7.6, 43.7), (7.2, 46), (10.5, 47.5), (14, 47.6), (15.2, 51), (11, 54.3), (8.5, 55.2), (4, 52), (-1, 49.7), (-5, 48.6), (-1.5, 46), (-1.4, 43.4)]],
               "#3E6AA8", .24, "بلاد الفرنجة", "Frankish Kingdom"),
    "asturias": ([[(-9.8, 42.6), (-8, 41.5), (-5.5, 41.6), (-2.5, 42.4), (-1.5, 43.4), (-5.5, 43.6), (-9.8, 43.9)]], "#4E8A5A", .26, "أشتورياس", "Asturias"),
}
ALIASES = {"abbasids": "abbasid", "العباسيون": "abbasid", "العباسية": "abbasid", "الأمويون": "umayyad", "الأموية": "umayyad", "الأندلس": "andalus", "al-andalus": "andalus",
           "إفريقية": "ifriqiya", "البربر": "maghreb", "berbers": "maghreb", "maghrib": "maghreb", "الروم": "byzantium", "byzantine": "byzantium", "rum": "byzantium",
           "الفرنجة": "franks", "frankish": "franks"}

# old region names: (Arabic, English, lon, lat, weight: bigger shows first)
REGIONS = [("الشام", "al-Sham", 37.6, 34.6, 9), ("العراق", "Iraq", 44.6, 32.3, 9), ("الجزيرة", "al-Jazira", 41.0, 36.6, 6), ("مصر", "Egypt", 30.6, 26.6, 9),
           ("الحجاز", "Hejaz", 39.4, 24.6, 8), ("اليمن", "Yemen", 46.2, 15.6, 7), ("نجد", "Najd", 44.5, 25.6, 5), ("فارس", "Persia", 53.0, 30.0, 8),
           ("خراسان", "Khurasan", 60.5, 35.2, 7), ("ما وراء النهر", "Transoxiana", 66.0, 40.6, 5), ("أرمينية", "Armenia", 44.5, 40.2, 4),
           ("إفريقية", "Ifriqiya", 9.6, 33.4, 8), ("المغرب", "al-Maghrib", -5.6, 31.6, 9), ("المغرب الأوسط", "Central Maghrib", 2.6, 34.4, 5),
           ("الأندلس", "al-Andalus", -4.6, 38.9, 9), ("بلاد الروم", "Rum", 32.4, 39.2, 8), ("بلاد الفرنجة", "Francia", 2.4, 46.8, 7), ("صقلية", "Sicily", 14.2, 37.55, 3),
           ("بلاد البربر", "Berber lands", -1.0, 29.6, 4), ("السودان", "Bilad al-Sudan", 30.5, 16.5, 3)]
SEAS = [("بحر الروم", "Mediterranean", 18.5, 34.6, 8), ("البحر المحيط", "the Ocean", -14.5, 37.5, 6), ("بحر القلزم", "Red Sea", 38.4, 20.3, 4),
        ("بحر فارس", "Persian Gulf", 51.2, 27.2, 4), ("بحر الخزر", "Caspian", 51.0, 41.8, 3)]


def realm_key(r):
    k = str(r).strip().lower(); k = ALIASES.get(k, ALIASES.get(str(r).strip(), k))
    if k not in REALMS: raise ValueError(f"unknown realm '{r}'. Realms: {', '.join(REALMS)}")
    return k


@lru_cache(maxsize=None)
def realm_path(key):
    p = skia.Path()
    for ring in REALMS[key][0]:
        for i, (lo, la) in enumerate(ring):
            x, y = geo31.merc(lo, la); (p.moveTo if i == 0 else p.lineTo)(x, y)
        p.close()
    return p


@lru_cache(maxsize=1)
def land_path():
    p = skia.Path()
    for rec in geo31.country_paths().values(): p.addPath(rec["path"])
    return p


def prepare(dyn):
    """Read the era keys into the Dyn state; turn the modern layers off."""
    sp = dyn.sp; dyn.era = sp.get("era")
    if not dyn.era: return
    for k in ("borders", "country_names", "cities", "admin1"):
        if k not in sp.get("layers", {}): dyn.L[k] = False
    dyn.realms = []
    for i, r in enumerate(sp.get("realms", [])):
        r = {"realm": r} if isinstance(r, str) else dict(r); key = realm_key(r.get("realm") or r.get("name"))
        _, col, a, ar, en = REALMS[key]
        r.update(key=key, col=r.get("color", col), a=float(r.get("alpha", a)), ar=r.get("label_ar", ar), en=r.get("label_en", en),
                 t=dyn.s.cue(r["at"], .1) if r.get("at") is not None else dyn.s.t0 - 1)
        if r.get("at") is not None: dyn.s.events.append(("pop", r["t"]))
        dyn.realms.append(r)
    rg = sp.get("regions", "auto"); dyn.regions = [] if rg is False else (REGIONS + SEAS if rg in ("auto", True) else [x for x in REGIONS + SEAS if x[0] in rg or x[1] in rg])
    dyn.legend = sp.get("legend", bool(dyn.realms))


def draw_land(dyn, c, px, shifts):
    """Map space: one land colour with a coast line (outer stroke under the fill, so inner borders vanish), then the realms clipped to the land."""
    S = dyn.style; land = S["land"][0] if isinstance(S["land"], (list, tuple)) else S["land"]; coast = S["border"]; recs = dyn.countries.values()
    for dx in shifts:
        c.save(); c.translate(dx, 0)
        cp = ink(px(S.get("border_w", 1.6) * 2.6), coast, 255); cp.setStrokeJoin(skia.Paint.kRound_Join)
        for rec in recs: c.drawPath(rec["path"], cp)
        lp = fp(land)
        for rec in recs: c.drawPath(rec["path"], lp)
        c.restore()


def draw_realms(dyn, c, t, px):
    if not dyn.realms: return
    c.save(); c.clipPath(land_path(), skia.ClipOp.kIntersect, True)
    for r in dyn.realms:
        k = ease(K(t, r["t"], .6))
        if k <= 0: continue
        p = realm_path(r["key"]); c.drawPath(p, fp(r["col"], int(255 * r["a"] * k)))
        e = ink(px(3.2), r.get("edge", "#3A2A1A" if r["col"].upper() in ("#F4F1E8", "#FFFFFF") else r["col"]), int(210 * k))
        e.setPathEffect(skia.DashPathEffect.Make([px(14), px(9)], 0)); c.drawPath(p, e)
    c.restore()


def draw_names(dyn, c, v, t, occ):
    """Screen space: old region names (wide letters, ink colour) and sea names (italic blue); bigger regions first, never over a city or route label."""
    if not dyn.regions: return
    lr = legend_rect(dyn, t)
    if lr: occ.append(lr[:4])
    S = dyn.style; span = v.span_deg; ar = dyn.lang != "en"
    base = max(24, min(56, 1300 / max(span, 1) ** .62)) * (.8 if NARROW else 1); bx0, by0, bx1, by1 = dyn.box
    for nm_ar, nm_en, lo, la, wgt in sorted(dyn.regions, key=lambda z: -z[4]):
        if span > 60 and wgt < 6: continue
        if span > 30 and wgt < 4: continue
        x, y = v.xy(lo, la)
        if not dyn._inside(x, y, 40): continue
        sea = (nm_ar, nm_en, lo, la, wgt) in SEAS; txt = nm_ar if ar else nm_en; size = base * (.62 + .05 * wgt) * (.8 if sea else 1)
        w = text_w(txt, size, dyn.face); x = max(bx0 + 30 + w / 2, min(x, bx1 - 30 - w / 2))   # an edge name slides in instead of vanishing
        col_ = ("#3F6E9A" if not S["dark"] else "#9CC4E8") if sea else ("#5A3A1E" if not S["dark"] else "#F0E2C0")
        for dx_, dy_ in ((0, 0), (0, -1.5), (0, 1.5), (.7, 0), (-.7, 0)):   # a city name in the way: try just above / below / aside
            xx = max(bx0 + 30 + w / 2, min(x + dx_ * w, bx1 - 30 - w / 2))
            if dyn._put(c, txt, xx, y + dy_ * size, size, col_, occ, halo=not sea, alpha=.78 if not sea else .7, pad=12): break


def legend_rect(dyn, t):
    """-> (x0, y0, x1, y1, shown rows, row height, size) of the realm key, or None."""
    if not getattr(dyn, "legend", False) or not dyn.realms: return None
    shown = [r for r in dyn.realms if t >= r["t"] and r.get("legend", True)]
    if not shown: return None
    bx0, by0, bx1, by1 = dyn.box; ar = dyn.lang != "en"; sz = 23 if NARROW else 28; rowh = sz + 12
    w = max(text_w(r["ar"] if ar else r["en"], sz, dyn.face) for r in shown) + 80; h = rowh * len(shown) + 20
    x1 = bx1 - 26 if ar else bx0 + 26 + w; x0 = x1 - w; y1 = by1 - 26; y0 = y1 - h
    if not NARROW: x0, x1 = (bx0 + 26, bx0 + 26 + w) if ar else (x0, x1)
    return x0, y0, x1, y1, shown, rowh, sz


def draw_legend(dyn, c, t):
    lr = legend_rect(dyn, t)
    if not lr: return
    x0, y0, x1, y1, shown, rowh, sz = lr; ar = dyn.lang != "en"
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x0, y0, x1, y1), 14, 14), fp("#FBF5E6", 225)); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x0, y0, x1, y1), 14, 14), ink(2.5, "#5A3A1E", 200))
    for i, r in enumerate(shown):
        k = ease(K(t, r["t"], .5)); yy = y0 + 12 + rowh * i + rowh / 2
        sx = x1 - 40 if ar else x0 + 16
        c.drawRect(skia.Rect(sx, yy - 10, sx + 24, yy + 10), fp(r["col"], int(255 * min(1, r["a"] + .35) * k))); c.drawRect(skia.Rect(sx, yy - 10, sx + 24, yy + 10), ink(2, "#3A2A1A", int(220 * k)))
        txt = r["ar"] if ar else r["en"]
        label(c, txt, sx - 12 if ar else sx + 36, yy + sz * .36, sz, "#3A2A1A", font=dyn.face, align="right" if ar else "left", stroke=0, skew=0, alpha=k)
