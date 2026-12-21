"""Per-character lighting for the anime scenes (cel shading, rim light, fire up-light, bold outer line).

Every character is drawn into its own layer; on restore an image filter built here adds
  - a hard shadow band on the side away from the light (multiplied),
  - a rim of light on the lit edge (screen-blended; both edges when the light is behind them),
  - a thicker outer contour (anime: bold silhouette, thinner inner lines).
Fire scenes also get a flickering warm up-light painted over the character from below.

The light comes from the shot: "light": {"x": 1500, "rim": "#FFB060", "shade": "#6A3A48", "k": 1.0, "back": false, "up": "#FF8A3A"}
or "light": "none". Without it, it is chosen from the place / grade / fx (fire, lamp, night, rain, hospital...).
"""
import math
import skia
import anime_draw as A

W = 1920

def _rgb(h):
    h = h.lstrip('#'); return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)

def auto_light(sh):
    """The lighting for a shot (dict) or None."""
    L = sh.get("light")
    if L == "none": return None
    fx = set(sh.get("fx", [])); g = sh.get("grade", "none"); place = sh.get("place")
    if place == "burning_village": fx = fx | {"fire"}
    if place == "cliff_dusk" and not fx & {"fire", "fire_back", "fire_low"}:
        base = dict(x=W * .29, rim="#FFC890", shade="#5A3A5E", k=1.0, back=True)          # the low sun behind, on the left
    elif place in ("snow_peaks", "gothic_town") and not fx & {"fire", "fire_back", "fire_low"}:
        base = dict(x=W * (.77 if place == "snow_peaks" else .54), rim="#C8DCFF", shade="#3A4A70", k=1.0, back=True)   # cold moonlight
    elif fx & {"fire", "fire_back", "fire_low"} or g == "fire":
        base = dict(x=W / 2, rim="#FFB060", shade="#6E3E4E", k=1.0, back=True, up="#FF8A3A", flicker=True)
    elif g == "dusk" or place == "cemetery":
        base = dict(x=W * .75, rim="#FFC080", shade="#6A4A6A", k=.95)
    elif place == "cafe":
        base = dict(x=W * .5, rim="#FFD49A", shade="#8A6050", k=.7)
    elif place == "tower":
        base = dict(x=W * .5, rim="#9EC2FF", shade="#3A4060", k=.9, back=True)
    elif place in ("station", "apartment", "washitsu"):
        base = dict(x=W * (.7 if place == "washitsu" else .3), rim="#FFF6E4" if place == "washitsu" else "#FFFFFF", shade="#9A98AE", k=.6)
    elif "lamp" in fx or g == "lamp":
        base = dict(x=sh.get("lamp_x", 1000), rim="#FFD9A0", shade="#5A5070", k=.85)
    elif g == "night" or place in ("port", "street") or "rain" in fx:
        base = dict(x=W * .8, rim="#A8CCFF", shade="#4A5578", k=.85)
    elif g == "red":
        base = dict(x=W * .7, rim="#FF7070", shade="#5A3040", k=.9)
    elif g in ("day", "cold", "office", "screen") or place in ("hospital", "corridor", "office", "dining", "mirror"):
        base = dict(x=W * .25, rim="#FFFFFF", shade="#98A0BC", k=.55)
    else:
        base = dict(x=W * .3, rim="#FFF4E0", shade="#9C98B0", k=.5)
    if isinstance(L, dict): base.update(L)
    return base

def _sil(hexc, a):
    r, g, b = _rgb(hexc)
    return skia.ImageFilters.ColorFilter(skia.ColorFilters.Blend(skia.Color(r, g, b, int(max(0, min(255, a)))), skia.BlendMode.kSrcIn), None)

def _band(hexc, a, dx, dy):
    """The part of the silhouette NOT covered by itself shifted by (dx, dy): an edge band on the opposite side."""
    return skia.ImageFilters.Xfermode(skia.BlendMode.kDstOut, _sil(hexc, a), skia.ImageFilters.Offset(dx, dy, None))

def make_filter(L, side, px, t=0.0):
    """side: +1 light on the character's right of screen, -1 left. px: the character's height on screen in pixels."""
    k = L.get("k", 1.0)
    if L.get("flicker"): k *= .85 + .15 * math.sin(t * 13.0) * math.sin(t * 7.3 + 1)
    ws = max(3.0, min(30.0, px * .011)); wr = max(1.5, min(4.5, px * .003)); ol = max(1.0, min(3.0, px * .0015))
    shade = _band(L["shade"], 175 * k, side * ws, -ws * .25)
    out = skia.ImageFilters.Xfermode(skia.BlendMode.kMultiply, None, shade)
    rims = [_band(L["rim"], 165 * k, -side * wr, wr * .5)]
    if L.get("back"): rims.append(_band(L["rim"], 120 * k, side * wr, wr * .5))
    for r in rims: out = skia.ImageFilters.Xfermode(skia.BlendMode.kScreen, out, r)
    ring = skia.ImageFilters.Xfermode(skia.BlendMode.kDstOut, skia.ImageFilters.Dilate(ol, ol, _sil('#' + A.LINE.lstrip('#'), 255)), None)
    return skia.ImageFilters.Merge([ring, out])

def up_light(c, L, x, y, s, t):
    """Warm flickering light from below (fire), painted over what was just drawn in the layer (SrcATop)."""
    if not L.get("up"): return
    r, g, b = _rgb(L["up"]); f = .75 + .25 * math.sin(t * 11.0) * math.sin(t * 5.1 + 2)
    sh = skia.GradientShader.MakeLinear([(x, y), (x, y - 2100 * s)], [skia.Color(r, g, b, int(120 * f)), skia.Color(r, g, b, int(30 * f)), skia.Color(r, g, b, 0)], [0, .55, 1])
    c.drawRect(skia.Rect(x - 900 * s, y - 2600 * s, x + 900 * s, y + 200 * s), skia.Paint(Shader=sh, BlendMode=skia.BlendMode.kSrcATop))
