"""Arabic-aware text layout for the engine.

Every on-screen string goes through layout(): it splits the text into Arabic (RTL) and Latin/number (LTR)
runs, shapes each run with HarfBuzz using the right font (Arabic font for Arabic, the original hand-lettered
Latin font for English words and numbers), orders the runs right-to-left when the line is Arabic, and returns a
ready-to-draw skia.TextBlob plus its advance width. Results are cached, so per-frame drawing stays cheap.
"""
import os, re
from functools import lru_cache
import skia
import uharfbuzz as hb

AR_LETTER = re.compile(r"[؀-ٟٮ-ۓە-ۯۺ-ۿݐ-ݿࢠ-ࣿﭐ-﷿ﹰ-﻿]")
# tokens: Arabic word | Latin word / number (keeps 3.5, $26.49, 100%, 2/3 together) | spaces | anything else
TOKEN = re.compile(r"[؀-ٟٮ-ۓە-ۯۺ-ۿݐ-ݿࢠ-ࣿﭐ-﷿ﹰ-﻿ً-ٰٟـ]+"
                   r"|[A-Za-z0-9٠-٩۰-۹$€£%#+][A-Za-z0-9٠-٩۰-۹$€£%#+.,:/'\-]*(?<![.,:'\-])"
                   r"|\s+|.", re.S)


def is_rtl(s): return bool(AR_LETTER.search(s or ""))


class Face:
    """A font role (hand / body / marker): an Arabic typeface + a Latin typeface, with size trims."""

    def __init__(self, ar_path, lat_path, ar_scale=1.0, ar_dy=0.0, ar_var=None, lat_var=None):
        self.ar = self._load(ar_path, ar_var); self.lat = self._load(lat_path, lat_var); self.ar_scale = ar_scale; self.ar_dy = ar_dy
        self.name = os.path.basename(ar_path)

    @staticmethod
    def _load(path, var=None):
        """PRO 3.1: `var` = {"wght": 700, ...} selects an instance of a variable font (HarfBuzz and Skia both get the same axes)."""
        if not os.path.exists(path): raise SystemExit(f"font missing: {path}")
        data = open(path, "rb").read(); face = hb.Face(hb.Blob(data)); font = hb.Font(face)
        tf = skia.Typeface.MakeFromFile(path)
        if tf is None: raise SystemExit(f"font unreadable: {path}")
        keep = None
        if var:
            axes = {bytes(ax.tag.to_bytes(4, "big")).decode() if isinstance(ax.tag, int) else ax.tag: ax for ax in tf.getVariationDesignParameters() or []}
            use = {k: max(axes[k].min, min(axes[k].max, float(v))) for k, v in var.items() if k in axes}
            if use:
                font.set_variations(use)
                VP = skia.FontArguments.VariationPosition
                keep = VP.Coordinates([VP.Coordinate(int.from_bytes(k.encode(), "big"), v) for k, v in use.items()])
                fa = skia.FontArguments(); fa.setVariationDesignPosition(VP(keep)); t2 = tf.makeClone(fa)
                if t2 is not None: tf = t2
        return dict(hb=font, upem=face.upem, tf=tf, keep=keep)

    def __repr__(self): return f"Face({self.name})"


def _shape(f, text, rtl):
    buf = hb.Buffer(); buf.add_str(text); buf.guess_segment_properties()
    buf.direction = "rtl" if rtl else "ltr"
    hb.shape(f["hb"], buf, {"kern": True, "liga": True})
    return buf.glyph_infos, buf.glyph_positions


def _classify(tok):
    if AR_LETTER.search(tok): return "R"
    if re.match(r"[A-Za-z0-9٠-٩۰-۹$€£%#+]", tok): return "L"
    return "N"


def visual_runs(text, rtl_par):
    """Split a line into direction runs, in VISUAL (left-to-right) order: [[text, "R"|"L"], ...]."""
    toks = TOKEN.findall(text)
    cls = [_classify(t) for t in toks]
    if not rtl_par: cls = ["L"] * len(toks)
    else:
        # brackets (UBA rule N0, simplified): a matched pair takes the paragraph direction (R) when its content has Arabic or only numbers/symbols; it is L only for Latin words
        OPEN, CLOSE = "([{«", ")]}»"; st_ = []
        for i, t in enumerate(toks):
            if t in OPEN: st_.append(i)
            elif t in CLOSE and st_:
                j = st_.pop(); inner = cls[j + 1:i]
                if "R" in inner or not any(re.match(r"[A-Za-z]", toks[q]) for q in range(j + 1, i)): cls[j] = cls[i] = "R"
  # neutrals take the direction of their strong neighbours, else the paragraph's (RTL)
        for i, c in enumerate(cls):
            if c != "N": continue
            prev = next((cls[j] for j in range(i - 1, -1, -1) if cls[j] != "N"), None)
            nxt = next((cls[j] for j in range(i + 1, len(cls)) if cls[j] != "N"), None)
            cls[i] = "L" if prev == "L" and nxt == "L" else "R"
    runs = []
    for t, c in zip(toks, cls):
        if runs and runs[-1][1] == c: runs[-1][0] += t
        else: runs.append([t, c])
    if rtl_par:
        runs = runs[::-1]
        if runs: runs[0][0] = runs[0][0].rstrip() if runs[0][1] == "R" else runs[0][0]
    return runs


_FB = []


def _fallback():
    """PRO 3.1: symbol fallback (arrows, bullets, check marks ...) when neither the Arabic nor the Latin font of a face has the glyph."""
    if not _FB:
        pth = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fonts", "pro31", "Inter-VF.ttf")
        _FB.append(Face._load(pth) if os.path.exists(pth) else None)
    return _FB[0]


def _covers(infos): return all(i.codepoint != 0 for i in infos)


def _segments(t, rtl, order):
    """Shape run `t` with the first font that has every glyph; if none does, shape token by token (each token with a font that covers it, else the symbol fallback)
    so that one missing symbol never turns a whole Arabic phrase into boxes.  -> [(font, infos, positions)] in visual order."""
    for f in order:
        infos, poss = _shape(f, t, rtl)
        if _covers(infos): return [(f, infos, poss)]
    toks = TOKEN.findall(t); out = []
    for tok in toks:
        pick = None
        for f in list(order) + [_fallback()]:
            if f is None: continue
            infos, poss = _shape(f, tok, rtl)
            if _covers(infos): pick = (f, infos, poss); break
        if pick is None: f = order[-1]; infos, poss = _shape(f, tok, rtl); pick = (f, infos, poss)
        out.append(pick)
    return out[::-1] if rtl else out


@lru_cache(maxsize=8192)
def layout(text, face, size, track=0.0, force=None):
    """-> (blob or None, width). Blob origin: x=0 at the left edge, y=0 on the baseline.
    PRO 3.1: `track` = extra letter spacing in px (applied to Latin / digit runs only: Arabic letters must stay joined);
    `force` = "rtl" | "ltr" overrides the automatic paragraph direction."""
    text = str(text)
    if not text.strip(): return None, 0.0
    rtl_par = is_rtl(text) if force is None else (force == "rtl")
    runs = visual_runs(text, rtl_par)
    pieces = []; x = 0.0
    for t, c in runs:
        rtl = c == "R"
        order = (face.ar, face.lat) if rtl else (face.lat, face.ar)
        for seg in _segments(t, rtl, order):
            f, infos, poss = seg
            is_ar = f is face.ar
            sz = size * (face.ar_scale if is_ar else 1.0); k = sz / f["upem"]; dy = face.ar_dy * size if is_ar else 0.0
            gl, pts = [], []
            tr = 0.0 if (is_ar or not track) else track
            for i, p in zip(infos, poss):
                gl.append(i.codepoint); pts.append(skia.Point(x + p.x_offset * k, dy - p.y_offset * k)); x += p.x_advance * k + tr
            if gl: pieces.append((skia.Font(f["tf"], sz), gl, pts))
    if not pieces: return None, 0.0
    b = skia.TextBlobBuilder()
    for fnt, gl, pts in pieces:
        fnt.setSubpixel(True); fnt.setEdging(skia.Font.Edging.kAntiAlias); b.allocRunPos(fnt, gl, pts)
    return b.make(), x


def width(text, face, size, track=0.0, force=None): return layout(text, face, round(size, 2), track, force)[1]


def draw(c, text, x, y, face, size, paint, track=0.0, force=None):
    """Draw with the left edge at x and the baseline at y."""
    blob, _ = layout(text, face, round(size, 2), track, force)
    if blob is not None: c.drawTextBlob(blob, x, y, paint)
