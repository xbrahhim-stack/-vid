"""Set variations (4.10): the same kind of place looks different from video to video, and stays the same inside one video.

A variant is a number. 0 is the classic look (exactly as before). Others change, per set:
  options  the set's own knobs when it has them: wall colour (office, home, board, hospital), window / building / star
           seeds (15 sets), the shop awning, the hall and cave colours, where the ship / plane / tent stand
  repaint  indoor sets: the main wall colour and the floor colour are swapped for another palette colour, keeping every
           shade, stripe and shadow (found from the picture itself, so it works on every indoor set)
  tone     a light warm, cool or neutral tint on the whole set (never on the characters)
Which variant:
  "variant": n on a shot        that shot (a second, different office: "variant": 2)
  "variant": n on the story     every set of the video
  nothing                       taken from the title, so every video gets its own look; the same set keeps its look
                                in every shot of that video (continuity)
  "variant": 0 / TS_SETVAR=0    the classic look, pixel for pixel."""
import os, zlib
import numpy as np
import skia

LIVE = os.environ.get("TS_SETVAR", "1") != "0"
N = 6                     # variants 0..5
CURRENT = 0               # set by Shot.prepare for the shot being built
SKIP = ("void", "black", "table", "map")
NATIVE_WALL = ("office", "home", "board", "hospital")
REPAINT = ("office", "home", "hospital", "court", "police_station", "kitchen", "classroom", "lab", "newsroom", "factory",
           "mall", "bank", "prison", "warehouse", "hall", "airport")   # not train_station: its main colour is the sky
WALL_KEYS = ["green", "blue", "plum", "teal", "sand", "grey", "brick", "cream"]
WALL_PAL = ['#5E7A64', '#9A5A43', '#2E3E66', '#B08A3A', '#8A5A6A', '#4A5563', '#C8B48E', '#3F6E78']
FLOOR_PAL = ['#8A5A3A', '#B08A60', '#5A5F66', '#6E4A3A', '#A89A86', '#4E3A30']
AWNINGS = ['#C8242C', '#2F6B45', '#2E5A8A', '#D08A1E', '#7A3A8A', '#2F7A7A']
TONES = [None, (1.045, 1.0, .94), (.95, .99, 1.05)]       # neutral, warm, cool (r, g, b gains)


def _h(s): return zlib.crc32(s.encode("utf-8")) & 0xFFFF


def variant_of(shot):
    """Variant for this shot: the shot's, else the story's, else one from the title (0 when off)."""
    if not LIVE: return 0
    st = getattr(shot, "story", None) or {}
    v = shot.spec.get("variant", st.get("variant"))
    if v is None:
        title = st.get("title")
        v = _h(str(title)) % N if title else 0
    try: return int(v) % N if int(v) >= 0 else 0
    except (TypeError, ValueError): return 0


def options(name, v):
    """Set knobs for variant v (only used where the story did not set them)."""
    if not v: return {}
    k = v + _h(name) % 7; o = {}
    if name == "hospital": o["wall"] = ('#DCE8E6', '#E6DDCC', '#D8E0EE', '#E8E0D8', '#DDE6D6')[k % 5]   # takes a colour, kept clinical-light
    elif name in NATIVE_WALL: o["wall"] = WALL_KEYS[k % len(WALL_KEYS)]
    o["seed"] = 101 + 37 * v + _h(name) % 13
    if name == "street": o["awning"] = AWNINGS[k % len(AWNINGS)]
    if name == "hall": o["wall_col"] = WALL_PAL[k % len(WALL_PAL)]
    if name in ("sea", "port"): o["ship_x"] = (1250, 1450, 700, 1600, 950)[v % 5]
    if name == "airport": o["plane_x"] = (500, 820, 560, 760, 690)[v % 5]   # inside the glass wall (120-1260)
    if name == "desert": o["tent_x"] = (1400, 600, 1550, 800, 1250)[v % 5]
    return o


def _box(m, r):
    """Mean of a 0/1 mask over a (2r+1) square: a fast box filter (cumulative sums)."""
    p = np.pad(m.astype(np.float32), r + 1, mode="edge"); cs = p.cumsum(0).cumsum(1); k = 2 * r + 1
    out = cs[k:, k:] - cs[:-k, k:] - cs[k:, :-k] + cs[:-k, :-k]
    return out[:m.shape[0], :m.shape[1]] / (k * k)


def _remap(a, rows, pal_col, share=.16, sx=1.0):
    """Swap the most common colour in rows (and its shades) for a muted pal_col, keeping every shade ratio.
    Only large areas change: thin lines, writing and small details in the same colour are left alone."""
    reg = a[rows, :, :3]
    if reg.size == 0: return False
    q = (reg[::3, ::3] >> 3).reshape(-1, 3).astype(np.int32); key = q[:, 0] * 1024 + q[:, 1] * 32 + q[:, 2]
    vals, cnt = np.unique(key, return_counts=True); i = int(np.argmax(cnt))
    if cnt[i] < share * len(key): return False                    # no clear main colour: leave it
    m = np.array([(vals[i] // 1024) * 8 + 4, (vals[i] // 32 % 32) * 8 + 4, (vals[i] % 32) * 8 + 4], np.float32)
    x = reg.astype(np.float32); s = x.sum(-1, keepdims=True) + 1e-3; ms = m.sum() + 1e-3
    chroma = np.abs(x / s - m / ms).sum(-1); lum = s[..., 0] / ms
    grey = m.max() - m.min() < 34                                   # a white / grey wall: steel and paper are grey too
    sel = (chroma < (.022 if grey else .05)) & (lum > (.82 if grey else .5)) & (lum < (1.18 if grey else 1.5))
    r = max(2, int(6 * sx)); core = sel & (_box(sel, r) > .7)      # inside a big area of that colour
    sel = sel & (_box(core, max(1, int(3 * sx))) > 0)              # plus its own edge pixels, not far-off specks
    t = np.array([int(pal_col[j:j + 2], 16) for j in (1, 3, 5)], np.float32)
    if _bgr(): t = t[::-1].copy()
    t = t * (ms / (t.sum() + 1e-3)); g = t.mean(); t = np.clip(g + (t - g) * .38, 0, 255)   # same brightness as the old wall, muted hue
    new = np.clip(t[None, None, :] * lum[..., None], 0, 255)
    x[sel] = new[sel]; a[rows, :, :3] = x.astype(np.uint8); return True


def _draw_variant(fn, name, c, o, v):
    o2 = dict(o); o2.update({k: val for k, val in options(name, v).items() if k not in o})
    tone = TONES[(v + _h(name)) % 3]
    if name not in REPAINT:
        if tone:
            cm = [tone[0], 0, 0, 0, 0, 0, tone[1], 0, 0, 0, 0, 0, tone[2], 0, 0, 0, 0, 0, 1, 0]
            c.saveLayer(None, skia.Paint(ColorFilter=skia.ColorFilters.Matrix(cm)))
            info = fn(c, o2); c.restore(); return info
        return fn(c, o2)
    from .kit import np_surface, np_image
    m = c.getTotalMatrix(); sx = max(.05, abs(m.getScaleX())); X0, Y0, X1, Y1 = -700, -500, 1920 + 700, 1080 + 400
    w, h = int((X1 - X0) * sx), int((Y1 - Y0) * sx)
    a, surf = np_surface(w, h); oc = surf.getCanvas(); oc.clear(skia.Color(0, 0, 0)); oc.scale(sx, sx); oc.translate(-X0, -Y0)
    info = fn(oc, o2) or {}
    fl = info.get("floor") or 1010; fy = int((fl - Y0) * sx); top = int((0 - Y0) * sx)
    k = v + _h(name) % 7
    if name not in NATIVE_WALL and o.get("wall") is None: _remap(a, slice(top, max(top + 1, fy - int(30 * sx))), WALL_PAL[k % len(WALL_PAL)], sx=sx)
    _remap(a, slice(fy + int(10 * sx), h), FLOOR_PAL[(k * 3 + 1) % len(FLOOR_PAL)], .22, sx=sx)
    if tone: a[..., :3] = np.clip(a[..., :3].astype(np.float32) * np.array(tone[::-1] if _bgr() else tone, np.float32), 0, 255).astype(np.uint8)
    c.save(); c.translate(X0, Y0); c.scale(1 / sx, 1 / sx); c.drawImage(np_image(a), 0, 0); c.restore()
    return info


_BGR = None


def _bgr():
    """True when the pixel buffer is BGRA (skia's N32 on little-endian machines)."""
    global _BGR
    if _BGR is None:
        from .kit import np_surface
        a, s = np_surface(1, 1); s.getCanvas().clear(skia.Color(255, 0, 0)); _BGR = bool(a[0, 0, 2] == 255 and a[0, 0, 0] == 0)
    return _BGR


def install(SETS):
    """Wrap every set so it draws its variant (CURRENT, or "variant" in its options). Variant 0 calls the set as it is."""
    for name, fn in list(SETS.items()):
        if getattr(fn, "_setvar", False) or name in SKIP: continue

        def g(c, o, fn=fn, name=name):
            v = o.get("variant", CURRENT) if LIVE else 0
            try: v = int(v) % N
            except (TypeError, ValueError): v = 0
            return fn(c, o) if not v else _draw_variant(fn, name, c, o, v)
        g._setvar = True; g.__doc__ = fn.__doc__; g.__wrapped__ = fn; SETS[name] = g
