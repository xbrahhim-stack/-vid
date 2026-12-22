"""PRO 3.1 ADVANCED TYPOGRAPHY ENGINE (built on engine/artext.py: HarfBuzz shaping + the Arabic/Latin run ordering is untouched).

What is new
  * FONTS: 19 licensed families (all SIL OFL 1.1, see fonts/pro31/licenses and docs/FONTS_AND_MAPS_LICENSES.md) + the 6 original hand-lettering fonts.
    Variable fonts honour any weight 100-900; static fonts snap to the nearest real weight.
  * font themes for the WHOLE film:  story.json  "fonts": {"ar": "cairo", "en": "montserrat", "weight": 700}   (labels, captions, titles, everything that
    already uses the engine's text roles switches font; omit it and nothing changes)
  * "texts": [ ... ] in ANY shot: free text blocks and documentary templates with full control (see TEMPLATES / STYLE below), animation, timing, sync highlight.

A text item
  {"template": "title|heading|subheading|person|place|date|quote|stat|subtitle|lower_third|info_card|alert|plain",
   "text": "...", "text2": "second line / role / author / body",
   "font_ar": "cairo", "font_en": "montserrat", "weight": 700, "size": 64, "color": "#FFFFFF", "alpha": 1,
   "shadow": {"dx": 0, "dy": 4, "blur": 8, "color": "#000000", "alpha": .6} | false,  "stroke": {"w": 6, "color": "#000000"} | false,
   "bg": {"color": "#000000", "alpha": .55, "pad": 22, "radius": 18} | false,
   "tracking": 0, "line_height": 1.25, "align": "center|start|end|left|right", "dir": "auto|rtl|ltr", "digits": "auto|arabic|latin",
   "pos": "top|upper|center|lower|bottom|top_left|top_right|bottom_left|bottom_right"  or  "x": px, "y": px  or  "fx": 0-1, "fy": 0-1,   "w": max width px,
   "at": "word | +1.2 | .3",  "until": "word | +4"  |  "dur": seconds,
   "anim": {"in": "fade|slide|zoom|typewriter|words|none", "out": "fade|slide|zoom|none", "dur": .6, "out_dur": .4, "dir": "up|down|left|right|start", "dist": 80, "speed": 1.0},
   "highlight": {"color": "#FFD54A", "scale": 1.0}  (the word being spoken is lit: uses the shot's real word timings) }
Coordinates are SCREEN coordinates: 1920x1080 in 16:9, and the visible phone frame (about 607 x 1080) in 9:16.
"""
import math, os, re
import skia
from .kit import *
from . import kit
from . import artext
from .artext import Face, is_rtl
from .kit import fp, ink

FD31 = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fonts", "pro31") + os.sep
OLD = dict(marhey=("Marhey-Bold.ttf", "ar"), lalezar=("Lalezar-Regular.ttf", "ar"), aref=("ArefRuqaa-Bold.ttf", "ar"), kalam=("Kalam-Bold.ttf", "en"), caveat=("CaveatBrush-Regular.ttf", "en"), marker=("PermanentMarker-Regular.ttf", "en"))


def _f(file, lang, family, weights=None, axes=None, style="sans", ar_scale=1.0, ar_dy=0.0):
    return dict(file=file, lang=lang, family=family, weights=weights, axes=axes, style=style, ar_scale=ar_scale, ar_dy=ar_dy, license="SIL OFL 1.1")


FONTS = {
    # ---- Arabic
    "cairo": _f("Cairo-VF.ttf", "ar", "Cairo", axes={"wght": (200, 1000)}), "tajawal": _f("Tajawal", "ar", "Tajawal", weights={400: "Tajawal-Regular.ttf", 700: "Tajawal-Bold.ttf", 800: "Tajawal-ExtraBold.ttf"}),
    "plex_arabic": _f("IBMPlexSansArabic", "ar", "IBM Plex Sans Arabic", weights={400: "IBMPlexSansArabic-Regular.ttf", 700: "IBMPlexSansArabic-Bold.ttf"}),
    "noto_sans_arabic": _f("NotoSansArabic-VF.ttf", "ar", "Noto Sans Arabic", axes={"wght": (100, 900)}),
    "almarai": _f("Almarai", "ar", "Almarai", weights={400: "Almarai-Regular.ttf", 700: "Almarai-Bold.ttf", 800: "Almarai-ExtraBold.ttf"}),
    "changa": _f("Changa-VF.ttf", "ar", "Changa", axes={"wght": (200, 800)}), "alexandria": _f("Alexandria-VF.ttf", "ar", "Alexandria", axes={"wght": (100, 900)}),
    "amiri": _f("Amiri", "ar", "Amiri", weights={400: "Amiri-Regular.ttf", 700: "Amiri-Bold.ttf"}, style="serif", ar_scale=1.0),
    "noto_naskh": _f("NotoNaskhArabic-VF.ttf", "ar", "Noto Naskh Arabic", axes={"wght": (400, 700)}, style="serif"),
    # ---- English
    "roboto": _f("Roboto-VF.ttf", "en", "Roboto", axes={"wght": (100, 900)}), "montserrat": _f("Montserrat-VF.ttf", "en", "Montserrat", axes={"wght": (100, 900)}),
    "poppins": _f("Poppins", "en", "Poppins", weights={400: "Poppins-Regular.ttf", 600: "Poppins-SemiBold.ttf", 700: "Poppins-Bold.ttf"}),
    "oswald": _f("Oswald-VF.ttf", "en", "Oswald", axes={"wght": (200, 700)}), "bebas": _f("BebasNeue-Regular.ttf", "en", "Bebas Neue", weights={400: "BebasNeue-Regular.ttf"}),
    "inter": _f("Inter-VF.ttf", "en", "Inter", axes={"wght": (100, 900)}), "open_sans": _f("OpenSans-VF.ttf", "en", "Open Sans", axes={"wght": (300, 800)}),
    "lato": _f("Lato", "en", "Lato", weights={400: "Lato-Regular.ttf", 700: "Lato-Bold.ttf"}),
    "merriweather": _f("Merriweather-VF.ttf", "en", "Merriweather", axes={"wght": (300, 900)}, style="serif"), "playfair": _f("PlayfairDisplay-VF.ttf", "en", "Playfair Display", axes={"wght": (400, 900)}, style="serif"),
}
for _k, (_fn, _lg) in OLD.items(): FONTS[_k] = dict(file=_fn, lang=_lg, family=_k.title(), weights={400: _fn}, axes=None, style="hand", ar_scale=.8 if _k in ("marhey",) else 1.0, ar_dy=0.0, license="SIL OFL 1.1 / Apache 2.0 (original engine fonts)", old=True)
AR_FONTS = [k for k, v in FONTS.items() if v["lang"] == "ar"]; EN_FONTS = [k for k, v in FONTS.items() if v["lang"] == "en"]
WEIGHT_NAMES = {"thin": 100, "light": 300, "regular": 400, "medium": 500, "semibold": 600, "bold": 700, "extrabold": 800, "black": 900}
VF_PATH = {}


def _path(fid, weight):
    f = FONTS[fid]; base = FD if f.get("old") else FD31
    if f["axes"]: return base + f["file"], {"wght": weight}
    ws = f["weights"]; w = min(ws, key=lambda k: abs(k - weight)); return base + ws[w], None


_FACES = {}


def get_face(ar="cairo", en="montserrat", weight=700, ar_weight=None, ar_scale=None, ar_dy=None):
    """A cached Face: Arabic typeface + Latin typeface at the requested weight (number 100-900 or a name like 'bold')."""
    weight = WEIGHT_NAMES.get(weight, weight); weight = int(weight or 700); aw = int(WEIGHT_NAMES.get(ar_weight, ar_weight) or weight)
    if ar not in FONTS or FONTS[ar]["lang"] != "ar": raise ValueError(f"unknown Arabic font '{ar}'. Known: {', '.join(AR_FONTS)}")
    if en not in FONTS or FONTS[en]["lang"] != "en": raise ValueError(f"unknown English font '{en}'. Known: {', '.join(EN_FONTS)}")
    key = (ar, en, weight, aw, ar_scale, ar_dy)
    if key not in _FACES:
        ap, av = _path(ar, aw); lp, lv = _path(en, weight)
        _FACES[key] = Face(ap, lp, ar_scale=FONTS[ar]["ar_scale"] if ar_scale is None else ar_scale, ar_dy=FONTS[ar]["ar_dy"] if ar_dy is None else ar_dy, ar_var=av, lat_var=lv)
    return _FACES[key]


# ----------------------------------------------------------------------------- whole-film font theme
THEME_SIG = ""
_ORIG = {}


def apply_theme(story):
    set_look(story)
    """story["fonts"] = {"ar": id, "en": id, "weight": 700, "roles": {"label": {...}, "marker": {...}, "hand": {...}}}  -> the engine's own text roles use these fonts."""
    global THEME_SIG
    th = (story or {}).get("fonts")
    roles = {"label": kit.KALAM, "marker": kit.MARKER, "hand": kit.FONT_HAND}
    for r, face in roles.items():
        if r not in _ORIG: _ORIG[r] = (face.ar, face.lat, face.ar_scale, face.ar_dy)
        face.ar, face.lat, face.ar_scale, face.ar_dy = _ORIG[r]
    THEME_SIG = ""
    if th:
        for r, face in roles.items():
            o = dict({k: v for k, v in th.items() if k != "roles"}, **(th.get("roles", {}).get(r, {})))
            if not any(k in o for k in ("ar", "en", "weight")): continue
            nf = get_face(o.get("ar", "cairo"), o.get("en", "montserrat"), o.get("weight", 700))
            face.ar, face.lat, face.ar_scale, face.ar_dy = nf.ar, nf.lat, nf.ar_scale, nf.ar_dy
        THEME_SIG = repr(sorted((k, str(v)) for k, v in th.items()))
    artext.layout.cache_clear(); return THEME_SIG


# ----------------------------------------------------------------------------- helpers
AR_DIGITS = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩"); LAT_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")


def conv_digits(s, mode):
    if mode == "arabic": return s.translate(AR_DIGITS)
    if mode == "latin": return s.translate(LAT_DIGITS)
    return s


def screen_size(): return (VW if NARROW else W), H


def _col(v, a=1.0):
    if isinstance(v, str): v = NAMED.get(v, v)
    return fp(v, int(255 * max(0, min(1, a))))


def _paint_text(c, blob, x, y, st, alpha, clip=None):
    if blob is None: return
    sh = st.get("shadow")
    if sh:
        sc = sh.get("color", "#000000"); sa = sh.get("alpha", .6) * alpha
        p = fp(sc, int(255 * sa), blur=sh.get("blur", 8) / 2)
        c.drawTextBlob(blob, x + sh.get("dx", 0), y + sh.get("dy", 4), p)
    stk = st.get("stroke")
    if stk and stk.get("w", 0) > 0:
        sc_ = stk.get("color", "#000000"); sc_ = NAMED.get(sc_, sc_); p = ink(stk["w"], sc_, int(255 * alpha)); p.setStrokeJoin(skia.Paint.kRound_Join)
        c.drawTextBlob(blob, x, y, p)
    c.drawTextBlob(blob, x, y, _col(st["color"], alpha * st.get("alpha", 1)))


class Block:
    """A laid-out paragraph: wrapped lines, each with its own direction, widths and baseline."""

    def __init__(self, text, st, maxw, max_lines=None):
        self.st = st; text = conv_digits(str(text), st.get("digits", "auto")); self.face = get_face(st["font_ar"], st["font_en"], st["weight"], st.get("ar_weight"))
        size = float(st["size"]); track = float(st.get("tracking", 0)); force = None if st.get("dir", "auto") == "auto" else st["dir"]
        self.track, self.force = track, force
        s0 = size
        for _ in range(12):
            self.lines = self._wrap(text, size, maxw)
            if (max_lines and len(self.lines) > max_lines) and st.get("fit", True) and size > s0 * .4: size *= .92; continue
            break
        self.size = size; self.lh = size * float(st.get("line_height", 1.25)); self.maxw = maxw
        self.w = max([artext.width(l, self.face, size, track, force) for l in self.lines] or [0]); self.h = self.lh * len(self.lines)

    def _wrap(self, text, size, maxw):
        out = []
        for para in text.split("\n"):
            words = para.split(); cur = ""
            for w in words:
                t = (cur + " " + w).strip()
                if cur and artext.width(t, self.face, size, self.track, self.force) > maxw: out.append(cur); cur = w
                else: cur = t
            out.append(cur)
        return out or [""]

    def rtl(self, line): return (self.force == "rtl") if self.force else is_rtl(line)

    def line_x(self, line, left, right, align):
        """x of the line's left edge inside [left, right] for the requested alignment."""
        w = artext.width(line, self.face, self.size, self.track, self.force); a = align
        if a == "start": a = "right" if self.rtl(line) else "left"
        if a == "end": a = "left" if self.rtl(line) else "right"
        return (left + right) / 2 - w / 2 if a == "center" else left if a == "left" else right - w, w

    def draw(self, c, left, right, y_top, align, alpha=1.0, reveal=None, words=None, hl=None, wcount=None):
        """Draws every line. reveal = 0..1 of the whole text (typewriter) ; wcount = number of words shown ; hl = (word_index, colour) to light a word."""
        total_chars = sum(len(l) for l in self.lines) or 1; shown = 0; widx = 0
        for i, ln in enumerate(self.lines):
            base = y_top + self.lh * (i + .8); x, w = self.line_x(ln, left, right, align); blob, _ = artext.layout(ln, self.face, round(self.size, 2), self.track, self.force)
            nw = len(ln.split())
            frac = 1.0
            if reveal is not None: frac = max(0.0, min(1.0, (reveal * total_chars - shown) / max(1, len(ln)))); frac = math.floor(frac * len(ln) + 1e-6) / max(1, len(ln)) if reveal < 1 else 1.0
            if wcount is not None: frac = max(0.0, min(1.0, (wcount - widx) / max(1, nw))); frac = math.floor(frac + 1e-6) * 1.0 if nw == 0 else min(1.0, max(0.0, (wcount - widx) / nw))
            shown += len(ln); widx_before = widx; widx += nw
            if frac <= 0: continue
            c.save()
            if frac < 1.0:
                if self.rtl(ln): c.clipRect(skia.Rect(x + w * (1 - frac), base - self.size * 1.3, x + w + 4, base + self.size * .5))
                else: c.clipRect(skia.Rect(x - 4, base - self.size * 1.3, x + w * frac, base + self.size * .5))
            _paint_text(c, blob, x, base, self.st, alpha)
            if hl is not None and widx_before <= hl[0] < widx:
                k = hl[0] - widx_before; ws = ln.split(); logical = [artext.width(q, self.face, self.size, self.track, self.force) for q in ws]; sp = artext.width("a a", self.face, self.size) - 2 * artext.width("a", self.face, self.size)
                pre = sum(logical[:k]) + sp * k; x0 = (x + w - pre - logical[k]) if self.rtl(ln) else (x + pre)
                c.save(); c.clipRect(skia.Rect(x0 - 3, base - self.size * 1.3, x0 + logical[k] + 3, base + self.size * .5))
                st2 = dict(self.st, color=hl[1], shadow=self.st.get("shadow"), stroke=self.st.get("stroke")); _paint_text(c, blob, x, base, st2, alpha); c.restore()
            c.restore()
        return widx


# ----------------------------------------------------------------------------- templates
BASE = dict(font_ar="cairo", font_en="montserrat", weight=700, size=64, color="#FFFFFF", alpha=1.0, align="center", dir="auto", tracking=0, line_height=1.25, shadow={"dx": 0, "dy": 4, "blur": 10, "color": "#000000", "alpha": .55},
            stroke=False, bg=False, pos="center", digits="auto", anim={"in": "fade", "out": "fade", "dur": .6, "out_dur": .4, "dir": "up", "dist": 60, "speed": 1.0})
TEMPLATES = {
    "plain": dict(),
    "title": dict(size=96, weight=800, pos="upper", shadow={"dx": 0, "dy": 6, "blur": 16, "color": "#000000", "alpha": .7}, anim={"in": "zoom", "out": "fade", "dur": .8}, accent=True),
    "heading": dict(size=64, weight=800, pos="top", anim={"in": "slide", "dir": "down", "dist": 50}, accent=True),
    "subheading": dict(size=40, weight=500, color="#E8ECF4", pos="upper", anim={"in": "fade"}),
    "person": dict(size=44, weight=700, pos="bottom_left", align="start", kind="chip", chip="#2E7DD7", anim={"in": "slide", "dir": "start", "dist": 140}),
    "place": dict(size=44, weight=700, pos="bottom_left", align="start", kind="chip", chip="#2FA36B", icon="pin", anim={"in": "slide", "dir": "start", "dist": 140}),
    "date": dict(size=120, weight=800, pos="upper", color="#FFD54A", kind="date", anim={"in": "zoom", "out": "fade"}),
    "quote": dict(size=52, weight=600, font_ar="amiri", font_en="playfair", pos="center", kind="quote", line_height=1.4, anim={"in": "words", "out": "fade"}),
    "stat": dict(size=150, weight=800, pos="center", color="#4FE3FF", kind="stat", anim={"in": "zoom", "out": "fade"}),
    "subtitle": dict(size=46, weight=600, pos="bottom", bg={"color": "#08101C", "alpha": .72, "pad": 20, "radius": 14}, shadow=False, anim={"in": "fade", "out": "fade", "dur": .25, "out_dur": .2}),
    "lower_third": dict(size=46, weight=800, pos="bottom_left", align="start", kind="lower_third", anim={"in": "slide", "dir": "start", "dist": 220, "dur": .55}),
    "info_card": dict(size=40, weight=700, pos="center", kind="card", card="#1B2A44", accent_col="#4FE3FF", anim={"in": "zoom", "out": "fade"}),
    # 4.28: a note / letter seen close: a sheet of paper (ruled lines, fold, shadow, a slight tilt), the words written by hand
    "note": dict(size=84, weight=700, font_ar="aref", font_en="caveat", color="#1E2A44", pos="center", kind="note", shadow=False, line_height=1.5,
                 paper="#F3EAD3", anim={"in": "typewriter", "out": "fade", "dur": 1.2}),
    "alert": dict(size=40, weight=800, pos="upper", kind="card", card="#5B1620", accent_col="#FF4D5E", icon="alert", anim={"in": "slide", "dir": "down", "dist": 80}),
}
POS = {"top": (.5, .09), "upper": (.5, .24), "center": (.5, .5), "lower": (.5, .72), "bottom": (.5, .88), "top_left": (.06, .09), "top_right": (.94, .09), "bottom_left": (.06, .86), "bottom_right": (.94, .86)}


# 4.28: one look for the whole video. story "look": {"font_ar", "font_en", "accent", "card", "strict"} (or just story "fonts"
# {"ar", "en"}): every template takes these fonts and this accent instead of its own (an alert keeps its red, a note its hand
# writing). "strict": true also overrides fonts written on single texts, so a video never mixes more than two families.
LOOK = {}
_KEEP_FONT = ("note", "quote")          # templates whose own font is their meaning
_SEMANTIC = ("alert",)                  # templates whose colour is their meaning


def set_look(story):
    global LOOK
    lk = dict((story or {}).get("look") or {}); f = (story or {}).get("fonts") or {}
    if "font_ar" not in lk and f.get("ar"): lk["font_ar"] = f["ar"]
    if "font_en" not in lk and f.get("en"): lk["font_en"] = f["en"]
    LOOK = lk
    from . import kit as _K   # 4.28: "all": every label (map names, cards, dates) in the look's typeface
    _K.FORCE_FACE = get_face(lk.get("font_ar", "cairo"), lk.get("font_en", "montserrat"), lk.get("weight", 700)) if lk.get("all") else None
    return LOOK


def font_families(story):
    """The font families a story will use on screen (for the plan / lint: more than 3 reads as no design)."""
    fam = set(); lk = LOOK
    for sh in (story or {}).get("shots", []):
        for it in sh.get("texts", []) or []:
            t = TEMPLATES.get(it.get("template", "plain"), {})
            for k in ("font_ar", "font_en"):
                v = (lk.get(k) if (lk.get("strict") or k not in it) and t is not None and it.get("template") not in _KEEP_FONT and lk.get(k) else None) or it.get(k) or t.get(k) or BASE[k]
                fam.add(v)
    return fam


def resolve(item):
    t = TEMPLATES.get(item.get("template", "plain"))
    if t is None: raise ValueError(f"unknown text template '{item.get('template')}'. Known: {', '.join(TEMPLATES)}")
    st = dict(BASE); an = dict(BASE["anim"]); st.update({k: v for k, v in t.items()})
    if LOOK:
        tn = item.get("template", "plain")
        if tn not in _KEEP_FONT:
            for k in ("font_ar", "font_en"):
                if LOOK.get(k): st[k] = LOOK[k]
        if tn not in _SEMANTIC and LOOK.get("accent"):
            for k in ("accent_col", "chip"):
                if k in st or k == "accent_col": st[k] = LOOK["accent"]
            if tn in ("date", "stat"): st["color"] = LOOK["accent"]
        if tn not in _SEMANTIC and LOOK.get("card") and "card" in st: st["card"] = LOOK["card"]
        if LOOK.get("strict"): item = {k: v for k, v in item.items() if k not in ("font_ar", "font_en") or tn in _KEEP_FONT}
    an.update(t.get("anim", {})); st.update({k: v for k, v in item.items() if k not in ("anim", "template")}); an.update(item.get("anim", {})); st["anim"] = an; st["template"] = item.get("template", "plain")
    return st


def _ease(u): return ease(max(0.0, min(1.0, u)))


def _anim_state(st, t, ta, tb):
    """-> (alpha, dx, dy, scale, reveal, wcount_fraction) for time t of an item visible in [ta, tb]."""
    an = st["anim"]; sp = float(an.get("speed", 1.0)) or 1.0; din = float(an.get("dur", .6)) / sp; dout = float(an.get("out_dur", .4)) / sp
    ui = (t - ta) / max(.01, din); uo = (tb - t) / max(.01, dout); a = 1.0; dx = dy = 0.0; sc = 1.0; rv = None; wc = None
    d = an.get("dir", "up"); dist = float(an.get("dist", 60)); vx, vy = {"up": (0, 1), "down": (0, -1), "left": (1, 0), "right": (-1, 0)}.get(d, (0, 1))
    def vec(u, sign):
        nonlocal dx, dy
        k = 1 - _ease(u); dx += vx * dist * k * sign; dy += vy * dist * k * sign
    ki = an.get("in", "fade")
    if ki == "start": ki = "slide"
    if ui < 1:
        e = _ease(ui)
        if ki in ("fade", "slide", "zoom"): a *= e
        if ki == "slide":
            if d == "start": dx += (1 if st.get("_rtl") else -1) * dist * (1 - e)
            else: vec(ui, 1)
        if ki == "zoom": sc *= .7 + .3 * e
        if ki == "typewriter": rv = max(0.0, ui)
        if ki == "words": wc = "w"
    ko = an.get("out", "fade")
    if uo < 1 and ko != "none":
        e = _ease(uo); a *= e if ko in ("fade", "slide", "zoom") else 1.0
        if ko == "zoom": sc *= .85 + .15 * e
        if ko == "slide": dy += (1 - e) * -dist * .5
    if ko == "none" and t > tb: a = 0
    if ki in ("typewriter", "words") and ui >= 1: pass
    return a, dx, dy, sc, rv, (ui if ki == "words" else None)


def _numparse(s):
    m = re.search(r"[0-9٠-٩][0-9٠-٩,.٬٫]*", s)
    if not m: return None
    raw = m.group(0); lat = raw.translate(LAT_DIGITS).replace("٬", ",").replace("٫", ".")
    try: val = float(lat.replace(",", ""))
    except ValueError: return None
    dec = len(lat.split(".")[1]) if "." in lat else 0
    return m.start(), m.end(), val, dec, ("," in lat), raw


class TextItem:
    def __init__(self, shot, item, k):
        self.sh = shot; self.item = item; st = resolve(item); self.st = st; self.k = k
        t0, t1 = shot.t0, shot.t1; self.ta = shot.cue(item.get("at"), .08 if item.get("at") is None else 0)
        if "dur" in item: self.tb = self.ta + float(item["dur"])
        elif item.get("until") is not None: self.tb = shot.cue(item["until"], 1.0)
        else: self.tb = t1 - .05
        self.tb = max(self.tb, self.ta + .3); self.text = str(item.get("text", "")); self.text2 = str(item.get("text2", "")); st["_rtl"] = is_rtl(self.text)
        self.words = None; self._ext = {}; self.final = None; self._placed = False; self.manual = any(k in item or k in st for k in ("x", "y", "fx", "fy")) and not item.get("auto_place")
        if item.get("highlight"):
            hl = item["highlight"]; self.hl = dict(color="#FFD54A") if hl is True else dict(hl); self.words = self._sync_words()
        else: self.hl = None
        shot.events.append(("pop", self.ta)) if st.get("sfx", False) else None

    def _sync_words(self):
        """Align this text's words to the narration words of the shot (greedy, in order) -> [(t_start, t_end)] per text word (or None when not found)."""
        from .timing import norm as _norm
        tl = self.sh.tl; ws = []
        for si in self.sh.sh["sents"]:
            for w in tl.S[si]["words"]: ws.append((_norm(w["w"]), tl.out(w["t"]), tl.out(w["e"])))
        mine = self.text.split(); res = []; j = 0
        for w in mine:
            n = _norm(w); found = None
            for q in range(j, len(ws)):
                if ws[q][0] == n or (n and ws[q][0].startswith(n[:4]) and len(n) > 3): found = q; break
            if found is None: res.append(None)
            else: res.append((ws[found][1], ws[found][2])); j = found + 1
        return res if any(res) else None

    # ---- geometry
    def box(self):
        sw, sh_ = screen_size(); st = self.st; margin = 60 if not NARROW else 36
        maxw = float(st.get("w", sw - 2 * margin if st.get("kind") not in ("chip", "lower_third", "card") else min(sw - 2 * margin, 1100 if not NARROW else sw - 2 * margin)))
        if "x" in st or "y" in st or "fx" in st or "fy" in st:
            fx = st["fx"] * sw if "fx" in st else st.get("x", sw / 2); fy = st["fy"] * sh_ if "fy" in st else st.get("y", sh_ / 2)
        else:
            px, py = POS.get(st.get("pos", "center"), POS["center"]); fx, fy = px * sw, py * sh_
            if NARROW and st.get("pos") in ("bottom", "bottom_left", "bottom_right", "lower"): fy = min(fy, sh_ - 300)  # phone UI owns the bottom
        return fx, fy, maxw

    def draw(self, c, t):
        if t < self.ta - .02 or t > self.tb + .5: return
        st = self.st; a, dx, dy, sc, rv, wprog = _anim_state(st, t, self.ta, self.tb)
        if a <= .003: return
        _, _, maxw = self.box(); kind = st.get("kind"); st = self._narrow_st(st)
        self._place_check(t); fx, fy = self.anchor_final()
        c.save(); c.translate(fx + dx, fy + dy); c.scale(sc, sc)
        self._drawer(kind)(c, st, maxw, a, rv, wprog, t, fx)
        c.restore()

    def _narrow_st(self, st):
        size = float(st["size"])
        if NARROW: size = min(size, {"title": 70, "date": 96, "stat": 110, "quote": 44}.get(st.get("template"), size * .85 if size > 60 else size)); st = dict(st, size=size)
        return st

    def _drawer(self, kind):
        return {"chip": self._chip, "date": self._date, "quote": self._quote, "stat": self._stat, "lower_third": self._lower, "card": self._card, "note": self._note}.get(kind, self._plain)

    # ---- PRO 3.1 stabilisation: measured extents, safe area, face / text / caption avoidance
    def extent(self, pos=None):
        """Real drawn bounding box (l, t, r, b) relative to the anchor, measured by drawing the finished text (all words, end of animation) into a half-size surface."""
        key = pos or self.st.get("pos")
        if key in self._ext: return self._ext[key]
        sw, sh_ = screen_size(); S = .4; st = dict(self.st); st.pop("x", None); st.pop("y", None); st.pop("fx", None); st.pop("fy", None)
        if key: st["pos"] = key
        st = self._narrow_st(st); _, _, maxw = self.box()
        a_, surf = np_surface(int(3 * sw * S), int(3 * sh_ * S)); c = surf.getCanvas(); c.clear(C((0, 0, 0), 0)); c.scale(S, S); c.translate(1.5 * sw, 1.5 * sh_)   # 3x3 screens: a plate hanging off its anchor is still measured whole
        try: self._drawer(st.get("kind"))(c, st, maxw, 1.0, None, None, self.tb + 5, sw / 2)
        except Exception: pass
        al = a_[..., 3] > 10; ys, xs = al.any(1).nonzero()[0], al.any(0).nonzero()[0]
        e = (-sw / 2, -sh_ / 2, sw / 2, sh_ / 2) if len(xs) == 0 else ((xs[0] - 1) / S - 1.5 * sw, (ys[0] - 1) / S - 1.5 * sh_, (xs[-1] + 2) / S - 1.5 * sw, (ys[-1] + 2) / S - 1.5 * sh_)
        self._ext[key] = e; return e

    def anchor_final(self):
        return self.final if self.final is not None else self.box()[:2]

    def screen_box(self, anchor=None, pos=None):
        fx, fy = anchor or self.anchor_final(); l, t_, r, b = self.extent(pos); return (fx + l, fy + t_, fx + r, fy + b)

    def _place_check(self, t):  # lazily resolved once, before the first frame of this item
        if self.final is None and not self._placed: _resolve_all(self.sh)

    def _wc(self, blk, wprog):
        if wprog is None: return None
        n = sum(len(l.split()) for l in blk.lines); return wprog * n * 1.08

    def _hl(self, blk, t):
        if not self.words: return None
        for i, w in enumerate(self.words):
            if w and w[0] <= t <= w[1] + .12: return (i, self.hl.get("color", "#FFD54A"))
        return None

    def _plain(self, c, st, maxw, a, rv, wprog, t, fx):
        blk = Block(self.text, st, maxw, st.get("max_lines")); bg = st.get("bg")
        left, right = -maxw / 2, maxw / 2; ytop = -blk.h / 2
        if st.get("pos", "").endswith("left") and "x" not in st and "fx" not in st: left, right = 0, maxw; c.translate(0, 0)
        if st.get("pos", "").endswith("right") and "x" not in st and "fx" not in st: left, right = -maxw, 0
        if bg:
            pad = bg.get("pad", 20); ww = blk.w; x0 = (left + right) / 2 - ww / 2 - pad if st["align"] == "center" else (left - pad if not st.get("pos", "").endswith("right") else right - ww - pad)
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x0, ytop - pad * .6, x0 + ww + 2 * pad, ytop + blk.h + pad * .4), bg.get("radius", 14), bg.get("radius", 14)), _col(bg.get("color", "#000000"), bg.get("alpha", .6) * a))
        if st.get("accent") and st["template"] in ("title", "heading"):
            aw = min(blk.w, maxw) * .5; c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-aw / 2, ytop + blk.h + 8, aw / 2, ytop + blk.h + 16), 4, 4), _col(st.get("accent_col", "#FFD54A"), a))
        blk.draw(c, left, right, ytop, st["align"], a, reveal=rv, wcount=self._wc(blk, wprog), hl=self._hl(blk, t))
        if self.text2:
            st2 = dict(st, size=st["size"] * .55, weight=max(400, st["weight"] - 200), color=st.get("color2", "#DDE3EE")); b2 = Block(self.text2, st2, maxw); b2.draw(c, left, right, ytop + blk.h + (24 if st.get("accent") else 6), st["align"], a * .95)

    def _chip(self, c, st, maxw, a, rv, wprog, t, fx):
        """person / place: coloured bar + name (+ role) on a dark plate, anchored to the side it starts on."""
        sw, _ = screen_size(); b1 = Block(self.text, st, min(maxw, sw * .86)); s2 = dict(st, size=st["size"] * .62, weight=500, color="#DDE3EE"); b2 = Block(self.text2, s2, min(maxw, sw * .86)) if self.text2 else None
        icon = 70 if st.get("icon") else 0; pad = 22; w = max(b1.w, b2.w if b2 else 0) + pad * 2 + icon + 22; h = b1.h * .86 + (b2.h * .82 if b2 else 0) + pad
        rtl = st["_rtl"]; pos = st.get("pos", "center")
        if "x" in st or "fx" in st: x0 = -w if rtl else 0                      # explicit anchor: the chip grows away from it, in reading direction
        elif pos.endswith("left"): x0 = 0                                       # preset anchors name the SCREEN side the chip sits on
        elif pos.endswith("right"): x0 = -w
        else: x0 = -w / 2
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x0, -h / 2, x0 + w, h / 2), 14, 14), _col("#08101C", .82 * a)); bar = x0 + w - 12 if rtl else x0
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(bar, -h / 2, bar + 12, h / 2), 6, 6), _col(st.get("chip", "#2E7DD7"), a))
        if icon: self._icon(c, st["icon"], (x0 + w - 12 - icon / 2 - 8) if rtl else (x0 + 12 + icon / 2 + 8), 0, icon * .42, st.get("chip", "#2E7DD7"), a)
        tl = x0 + 12 + 22 + icon * (0 if rtl else 1) - (0 if not rtl else 0); tr = x0 + w - 12 - 22 - icon * (1 if rtl else 0)
        al = "right" if rtl else "left"
        b1.draw(c, tl, tr, -h / 2 + pad * .3, al, a, reveal=rv, wcount=self._wc(b1, wprog), hl=self._hl(b1, t))
        if b2: b2.draw(c, tl, tr, -h / 2 + pad * .3 + b1.h * .86, al, a)

    def _icon(self, c, name, x, y, r, col, a):
        if name == "pin":
            p = skia.Path(); p.moveTo(x, y + r * 1.5); p.cubicTo(x - r * 1.6, y - r * .2, x - r * 1.1, y - r * 1.6, x, y - r * 1.6); p.cubicTo(x + r * 1.1, y - r * 1.6, x + r * 1.6, y - r * .2, x, y + r * 1.5); p.close()
            c.drawPath(p, _col(col, a)); c.drawCircle(x, y - r * .5, r * .5, _col("#FFFFFF", a))
        elif name == "alert":
            p = skia.Path(); p.moveTo(x, y - r * 1.4); p.lineTo(x + r * 1.5, y + r * 1.1); p.lineTo(x - r * 1.5, y + r * 1.1); p.close(); c.drawPath(p, _col(col, a))
            c.drawRect(skia.Rect(x - r * .12, y - r * .6, x + r * .12, y + r * .35), _col("#FFFFFF", a)); c.drawCircle(x, y + r * .7, r * .13, _col("#FFFFFF", a))

    def _date(self, c, st, maxw, a, rv, wprog, t, fx):
        txt = conv_digits(self.text, st.get("digits", "auto")); blk = Block(txt, st, maxw)
        blk.draw(c, -maxw / 2, maxw / 2, -blk.h / 2, "center", a, reveal=rv)
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-blk.w / 2, blk.h / 2 + 4, blk.w / 2, blk.h / 2 + 10), 3, 3), _col(st.get("color", "#FFD54A"), a))
        if self.text2:
            b2 = Block(self.text2, dict(st, size=st["size"] * .36, weight=500, color="#FFFFFF"), maxw); b2.draw(c, -maxw / 2, maxw / 2, blk.h / 2 + 24, "center", a)

    def _quote(self, c, st, maxw, a, rv, wprog, t, fx):
        sw, _ = screen_size(); mw = min(maxw, sw - 160); blk = Block(self.text, st, mw - 40, st.get("max_lines", 6)); rtl = st["_rtl"]
        h = blk.h + (blk.size * .9 if self.text2 else 0)
        qs = st["size"] * 1.8; col = st.get("accent_col", "#FFD54A"); qf = get_face("amiri", "playfair", 700)
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-mw / 2 - 20, -h / 2 - qs * .5, mw / 2 + 20, h / 2 + qs * .35), 22, 22), _col("#0B1424", .55 * a))
        artext.draw(c, "“" if not rtl else "”", -mw / 2 + 6, -h / 2 + qs * .35, qf, qs, _col(col, .9 * a))
        blk.draw(c, -mw / 2 + 20, mw / 2 - 20, -h / 2 + qs * .22, "center", a, reveal=rv, wcount=self._wc(blk, wprog), hl=self._hl(blk, t))
        if self.text2:
            b2 = Block("— " + self.text2, dict(st, size=st["size"] * .55, weight=500, font_ar="cairo", font_en="montserrat", color=col), mw); b2.draw(c, -mw / 2, mw / 2, h / 2 - blk.size * .55, "center", a)

    def _stat(self, c, st, maxw, a, rv, wprog, t, fx):
        """Big number that counts up (any prefix / suffix text is kept), with a label under it."""
        np_ = _numparse(self.text); u = _ease((t - self.ta) / float(st["anim"].get("count", 1.4)))
        if np_ and st.get("count", True):
            s, e, val, dec, comma, raw = np_; cur = val * u; txt = f"{cur:,.{dec}f}" if comma else f"{cur:.{dec}f}"
            if re.search("[٠-٩]", raw): txt = txt.translate(AR_DIGITS)
            shown = self.text[:s] + txt + self.text[e:]
        else: shown = self.text
        shown = conv_digits(shown, st.get("digits", "auto")); blk = Block(shown, st, maxw)
        c.drawCircle(0, 0, 0, fp("#000000", 0)); blk.draw(c, -maxw / 2, maxw / 2, -blk.h / 2 - (blk.size * .25 if self.text2 else 0), "center", a)
        if self.text2:
            b2 = Block(self.text2, dict(st, size=st["size"] * .3, weight=500, color="#FFFFFF"), maxw); b2.draw(c, -maxw / 2, maxw / 2, blk.h / 2 - blk.size * .05, "center", a)

    def _lower(self, c, st, maxw, a, rv, wprog, t, fx):
        """Classic documentary lower third: accent block + title line + subtitle line, slides in from the reading-start side."""
        sw, _ = screen_size(); mw = min(maxw, sw * .88); b1 = Block(self.text, st, mw - 60, 1); b2 = Block(self.text2, dict(st, size=st["size"] * .6, weight=500, color="#DDE3EE"), mw - 60, 1) if self.text2 else None
        h = b1.h * .9 + (b2.h * .85 if b2 else 0) + 26; w = max(b1.w, b2.w if b2 else 0) + 70; rtl = st["_rtl"]; x0 = -w if rtl else 0
        if "x" not in st and "fx" not in st and st.get("pos") in ("bottom_left", "top_left"): x0 = 0 if not rtl else 0
        c.drawRect(skia.Rect(x0, -h / 2, x0 + w, h / 2), _col("#0A1220", .86 * a)); bx = x0 + w - 16 if rtl else x0
        c.drawRect(skia.Rect(bx, -h / 2, bx + 16, h / 2), _col(st.get("accent_col", "#E8503A"), a))
        l, r = x0 + 16 + 24, x0 + w - 16 - 24
        if not rtl: l, r = x0 + 40, x0 + w - 24
        else: l, r = x0 + 24, x0 + w - 40
        al = "right" if rtl else "left"; b1.draw(c, l, r, -h / 2 + 8, al, a, reveal=rv); b2 and b2.draw(c, l, r, -h / 2 + 8 + b1.h * .9, al, a)

    def _card(self, c, st, maxw, a, rv, wprog, t, fx):
        sw, _ = screen_size(); mw = min(maxw, sw - 120, 900 if not NARROW else sw - 100); pad = 34; icon = 90 if st.get("icon") else 0
        b1 = Block(self.text, st, mw - 2 * pad - icon); b2 = Block(self.text2, dict(st, size=st["size"] * .72, weight=500, color="#DDE3EE", shadow=False), mw - 2 * pad) if self.text2 else None
        h = pad * 2 + b1.h + (b2.h + 8 if b2 else 0); col = st.get("accent_col", "#4FE3FF")
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-mw / 2, -h / 2, mw / 2, h / 2), 26, 26), _col(st.get("card", "#1B2A44"), .94 * a))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-mw / 2, -h / 2, mw / 2, h / 2), 26, 26), ink(4, col, int(255 * a)))
        rtl = st["_rtl"]
        if icon: self._icon(c, st["icon"], (mw / 2 - pad - icon / 2) if rtl else (-mw / 2 + pad + icon / 2), -h / 2 + pad + b1.h / 2, icon * .36, col, a)
        l = -mw / 2 + pad + (0 if rtl else icon); r = mw / 2 - pad - (icon if rtl else 0)
        b1.draw(c, l, r, -h / 2 + pad, "right" if rtl else "left", a, reveal=rv, wcount=self._wc(b1, wprog), hl=self._hl(b1, t))
        if b2: b2.draw(c, -mw / 2 + pad, mw / 2 - pad, -h / 2 + pad + b1.h + 8, "right" if rtl else "left", a)


    def _note(self, c, st, maxw, a, rv, wprog, t, fx):
        """4.28: the paper itself fills the middle of the frame: shadow, sheet, ruled lines, a fold, then the handwriting."""
        sw, sh_ = screen_size(); pw = min(sw * (.62 if not NARROW else .86), 1150); ph = min(sh_ * (.66 if not NARROW else .42), pw * .78)
        blk = Block(self.text, st, pw * .8, st.get("max_lines"))
        if not self.item.get("size") and blk.w > 0:   # the words fill the sheet (one or two lines), unless a size was asked for
            k = min(2.4, (pw * .74) / blk.w, (ph * .5) / max(blk.h, 1)); st = dict(st, size=st["size"] * k); blk = Block(self.text, st, pw * .8, st.get("max_lines"))
        ph = max(ph, blk.h + 220)
        c.save(); c.rotate(st.get("tilt", -2.2))
        r = skia.Rect(-pw / 2, -ph / 2, pw / 2, ph / 2); al = int(255 * a)
        sh = skia.Paint(Color=skia.ColorSetARGB(int(150 * a), 0, 0, 0), AntiAlias=True); sh.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 22))
        c.drawRect(r.makeOffset(14, 22), sh)
        pc = st.get("paper", "#F3EAD3"); g = skia.GradientShader.MakeLinear([skia.Point(0, -ph / 2), skia.Point(0, ph / 2)], [_col(pc, a).getColor(), _col(_shade_hex(pc, -.07), a).getColor()])
        c.drawRect(r, skia.Paint(Shader=g, AntiAlias=True))
        lp = skia.Paint(Color=skia.ColorSetARGB(int(70 * a), 90, 120, 170), StrokeWidth=2, AntiAlias=True); step = st["size"] * st.get("line_height", 1.5)
        y = -ph / 2 + 110
        while y < ph / 2 - 40: c.drawLine(-pw / 2 + 50, y, pw / 2 - 50, y, lp); y += step
        c.drawLine(pw / 2 - 90, -ph / 2 + 20, pw / 2 - 90, ph / 2 - 20, skia.Paint(Color=skia.ColorSetARGB(int(90 * a), 200, 70, 70), StrokeWidth=2.5, AntiAlias=True))   # the margin line (right: Arabic)
        fold = skia.Paint(Color=skia.ColorSetARGB(int(40 * a), 0, 0, 0), StrokeWidth=3, AntiAlias=True); c.drawLine(-pw / 2, -ph * .08, pw / 2, -ph * .02, fold)
        c.drawRect(r, skia.Paint(Color=skia.ColorSetARGB(int(110 * a), 60, 45, 30), Style=skia.Paint.kStroke_Style, StrokeWidth=2.5, AntiAlias=True))
        blk.draw(c, -pw * .4, pw * .4, -blk.h / 2, st["align"], a, reveal=rv, wcount=self._wc(blk, wprog), hl=self._hl(blk, t))
        c.restore()


def _shade_hex(h, k):
    h = h.lstrip("#"); r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4)); f = (lambda v: max(0, min(255, int(v + (255 - v) * k if k > 0 else v * (1 + k)))))
    return "#%02X%02X%02X" % (f(r), f(g), f(b))


SAFE = 28          # px kept free at every screen edge
def _safe_rect():
    sw, sh_ = screen_size(); return (SAFE, SAFE + (14 if NARROW else 0), sw - SAFE, sh_ - SAFE)


def _overlap(a, b):
    w = min(a[2], b[2]) - max(a[0], b[0]); h = min(a[3], b[3]) - max(a[1], b[1]); return w * h if w > 0 and h > 0 else 0.0


def _actor_rects(shot, t0, t1, n=7):
    """Screen-space rectangles of every actor's FACE and BODY at several moments of [t0, t1] (camera + walking included): [(face_rect, body_rect, name)]."""
    from .kit import HEAD_CY, HEAD_R
    out = []; saved = getattr(shot, "persp", 0.0)
    for q in range(n):
        t = t0 + (t1 - t0) * q / max(1, n - 1); u = min(1.0, max(0.0, (t - shot.t0) / max(.01, shot.t1 - shot.t0)))
        try: z, fx, fy, _r = shot.camera(u)[:4]
        except Exception: continue
        for a in shot.actors:
            try: x = a.pos_at(t)
            except Exception: x = a.x
            if getattr(a, "ov", None) and isinstance(a.ov, dict) and "alpha" in a.ov and a.ov["alpha"] <= .05: continue
            sx = (x - fx) * z + screen_size()[0] / 2; hy = (a.y + HEAD_CY * a.s - fy) * z + H / 2; r = (HEAD_R + 8) * a.s * z; by = (a.y - fy) * z + H / 2
            out.append(((sx - r, hy - r * 1.05, sx + r, hy + r * 1.05), (sx - r * 1.15, hy + r, sx + r * 1.15, by), getattr(a, "d", {}).get("id", "actor")))
    try: shot.persp = saved
    except Exception: pass
    return out


def _caption_rect(shot):
    cp = getattr(shot.tl, "captions", None)
    if not cp or shot.spec.get("no_captions"): return None
    sw, sh_ = screen_size(); return (0, sh_ - (200 if not NARROW else 260), sw, sh_)


def _clamp(box, anchor):
    """Shift an anchor so the measured box lies inside the safe area; returns (anchor, moved?)."""
    sx0, sy0, sx1, sy1 = _safe_rect(); l, t_, r, b = box; dx = dy = 0.0
    if r - l > sx1 - sx0: dx = (sx0 + sx1) / 2 - (l + r) / 2
    else: dx = (sx0 - l) if l < sx0 else ((sx1 - r) if r > sx1 else 0)
    if b - t_ > sy1 - sy0: dy = (sy0 + sy1) / 2 - (t_ + b) / 2
    else: dy = (sy0 - t_) if t_ < sy0 else ((sy1 - b) if b > sy1 else 0)
    return (anchor[0] + dx, anchor[1] + dy), (abs(dx) > .5 or abs(dy) > .5)


def _warn(shot, msg):
    import sys
    m = f"TEXT-LAYOUT warning (shot {getattr(shot, 'k', '?')}): {msg}"
    try: shot.tl.warn.append(m)
    except Exception: pass
    print(m, file=sys.stderr)


def _resolve_all(shot):
    """Decide the final anchor of every text item of a shot, once.
    * every item is kept inside the safe area (manual positions too: a text cut by the frame edge is a bug, so it is shifted back and reported);
    * items placed by a preset (`pos`) move to the nearest free spot when they would cover a face, burned-in captions or another text;
    * items placed by x/y/fx/fy are NEVER moved because of faces or other texts: a clear warning is printed instead."""
    items = getattr(shot, "_texts", [])
    for it in items: it._placed = True
    sw, sh_ = screen_size(); fixed = []            # (box, t0, t1, name)
    from . import syria2 as _SY2
    for zr, z0, z1 in _SY2.subscribe_zones(shot.tl, sw, sh_): fixed.append((zr, z0, z1, "subscribe button"))   # 4.24: kept free for the button
    cap = _caption_rect(shot)
    order = sorted(items, key=lambda i: (not i.manual, i.k))   # manual items are obstacles first
    for it in order:
        a0, a1 = it.ta, it.tb; faces = _actor_rects(shot, a0, a1); name = (it.text or "")[:24]
        def penalty(anchor):
            bx = it.screen_box(anchor); pen = 0.0
            for fr, br, who in faces: pen += 12 * _overlap(bx, fr) + 1.0 * _overlap(bx, br)
            if cap: pen += 20 * _overlap(bx, cap)
            for ob, o0, o1, nm in fixed:
                if o0 < a1 and a0 < o1: pen += 300 * _overlap(bx, ob)
            return pen
        for _try in range(8):   # a text wider than the safe area (plates / padding included) is wrapped narrower instead of being cut
            b_ = it.screen_box(it.box()[:2]); sx0, _y0, sx1, _y1 = _safe_rect()
            if b_[2] - b_[0] <= sx1 - sx0 + .5: break
            it.st["w"] = (it.box()[2] if "w" in it.st else it.box()[2]) * .92; it._ext = {}
        base = it.box()[:2]; anchor, moved = _clamp(it.screen_box(base), base)
        if moved and it.manual: _warn(shot, f"text '{name}' was partly outside the frame: shifted back inside (x,y {base[0]:.0f},{base[1]:.0f} -> {anchor[0]:.0f},{anchor[1]:.0f})")
        if it.manual:
            pen = penalty(anchor)
            if pen > 0: _warn(shot, f"text '{name}' (manual position) overlaps " + ("a face/body of the cast" if any(_overlap(it.screen_box(anchor), f[0]) + _overlap(it.screen_box(anchor), f[1]) > 0 for f in faces) else "another text or the captions") + ": kept where you put it; move it (x/y) or drop `x,y` to let the engine place it")
        else:
            p0 = penalty(anchor); best = anchor
            if p0 > 0:
                cands = []
                px0 = base[0]
                for fy in (.09, .16, .24, .33, .42, .5, .58, .66, .72, .78, .84, .9):
                    for fxn in ({base[0] / sw} | ({.5} if True else set())):
                        cands.append((fxn * sw, fy * sh_))
                scored = []
                for cx, cy in cands:
                    an, _m = _clamp(it.screen_box((cx, cy)), (cx, cy)); d = math.hypot((an[0] - base[0]) / sw, (an[1] - base[1]) / sh_)
                    scored.append((penalty(an) + d * 40, an))
                scored.sort(key=lambda z: z[0]); best = scored[0][1] if scored[0][0] < p0 else anchor
                if penalty(best) > 0 and penalty(best) >= p0 * .9: _warn(shot, f"text '{name}' could not find a free spot (overlaps cast / other text): set `pos` or x/y yourself")
            anchor = best
        it.final = anchor; fixed.append((it.screen_box(anchor), a0, a1, name))


def prepare(shot):
    """Called once per shot: compiles spec["texts"] into TextItems (validates fonts / templates early)."""
    items = []
    for k, it in enumerate(shot.spec.get("texts", [])):
        if it.get("show_in") and not (shot.setname or "").startswith(it["show_in"]): pass
        items.append(TextItem(shot, it, k))
    shot._texts = items
    return items


def draw_texts(shot, c, t):
    if not hasattr(shot, "_texts"): shot._texts = prepare(shot)
    for it in shot._texts: it.draw(c, t)
