"""What every full LAST ONE ALIVE episode carries, whatever its story:
1. English subtitles of the narration at the bottom, in the look of the channel (same lettering as the Shorts: heavy capitals, black edge, the spoken word lit in lime).
2. The like/subscribe button three times: twice inside the episode in two different places, and once at the end on the word "Subscribe".
3. The channel picture as a small see-through mark in the top left corner, from the first frame to the last (also in the Shorts).
None of them may cover a character, a sign or the clock; check with a contact sheet before rendering.

    CAP = brand.Captions([(word as written, start, end), ...]);  CAP.draw(c, t)
    brand.mark(c);  brand.button(c, t, [(start, x, y, speed), ...])"""
import io, math, os, zipfile
import numpy as np, skia
from PIL import Image

LIME = '#C9DB5C'; FONT = None; SIZE = 54; Y = 988; MAXW = 1500; LETTERS = 40
_fr = None; _logo = None


def _font():
    global FONT
    if FONT is None: from .shorts import BLACK; FONT = BLACK
    return FONT


def _paint(colr, stroke=0, blur=0, a=255):
    r, g, b = (int(colr[i:i + 2], 16) for i in (1, 3, 5)); p = skia.Paint(AntiAlias=True, Color=skia.Color(r, g, b, a))
    if stroke: p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(stroke); p.setStrokeJoin(skia.Paint.kRound_Join)
    if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    return p


def split(ws):
    """One clause into lines of at most LETTERS characters, as even as possible, never ending on a small linking word."""
    n = len(ws); L = lambda i, j: len(' '.join(w[0] for w in ws[i:j])); k = max(1, math.ceil(L(0, n) / LETTERS))
    weak = {'a', 'an', 'the', 'of', 'to', 'and', 'but', 'in', 'on', 'is', 'are', 'your', 'its', 'their', 'toward', 'with', 'for', 'from', 'than', 'how', 'through', 'behind', 'between', "you're", 'you', 'against', 'maintenance', 'air', 'rooftop', 'massive'}
    best = {(0, 0): (0, [])}
    for part in range(1, n + 1):
        for j in range(1, n + 1):
            o = [(best[i, part - 1][0] + (L(i, j) - L(0, n) / k) ** 2 + (400 if j < n and ws[j - 1][0].strip('.,!?').lower() in weak else 0) + 350, best[i, part - 1][1] + [ws[i:j]]) for i in range(j) if (i, part - 1) in best and L(i, j) <= LETTERS]
            if o: best[j, part] = min(o, key=lambda q: q[0])
    return min((best[n, p] for p in range(1, n + 1) if (n, p) in best), key=lambda q: q[0])[1]


class Captions:
    def __init__(self, words):
        lines, cur = [], []
        for w in words:
            cur.append(w)
            if w[0][-1] in '.,!?': lines.append(cur); cur = []
        if cur: lines.append(cur)
        clauses, lines = lines, []
        for l in clauses:       # short clauses said in one breath share a line: "Then, you hear something."
            p = lines[-1] if lines else None
            if p and p[-1][0][-1] == ',' and l[0][1] - p[-1][2] < .4 and len(' '.join(w[0] for w in p + l)) <= LETTERS: lines[-1] = p + l
            else: lines.append(l)
        lines = [q for l in lines for q in split(l)]
        self.lines = []
        for i, l in enumerate(lines):
            nxt = lines[i + 1][0][1] if i + 1 < len(lines) else 1e9; end = l[-1][2] + .4; self.lines.append((l[0][1], nxt if nxt - end < .25 else end, l))

    def draw(self, c, t, y=Y):
        for t0, t1, l in self.lines:
            if not t0 <= t < t1: continue
            f = skia.Font(_font(), SIZE); P = [w[0].upper() for w in l]; sp = f.measureText(' '); W_ = [f.measureText(p) for p in P]; tw = sum(W_) + sp * (len(P) - 1)
            if tw > MAXW: f.setSize(SIZE * MAXW / tw); sp = f.measureText(' '); W_ = [f.measureText(p) for p in P]; tw = sum(W_) + sp * (len(P) - 1)
            q = min(1, (t - t0) / .09); k = .92 + .08 * (1 - (1 - q) ** 3); cur = max(i for i, w in enumerate(l) if w[1] <= t + 1e-6); c.save(); c.translate(960, y); c.scale(k, k); x = -tw / 2; X = []
            for w in W_: X.append(x); x += w + sp
            for p, x in zip(P, X): c.drawString(p, x, 5, f, _paint('#000000', blur=9, a=180))
            for p, x in zip(P, X): c.drawString(p, x, 0, f, _paint('#000000', stroke=12))
            for i, (p, x) in enumerate(zip(P, X)): c.drawString(p, x, 0, f, _paint(LIME if i == cur else '#FFFFFF'))
            c.restore()


def frames():
    global _fr
    if _fr is None:
        z = zipfile.ZipFile(os.path.join(os.path.dirname(__file__), 'subscribe_frames.zip')); _fr = [skia.Image.fromarray(np.ascontiguousarray(np.asarray(Image.open(io.BytesIO(z.read(n))).convert('RGBA'))), colorType=skia.kRGBA_8888_ColorType) for n in sorted(z.namelist())]
    return _fr


def button(c, t, plan):
    """plan: (start, x, y, speed) - x, y is the left top corner of the 554x336 clip; the bar itself fills x..x+540, y+62..y+175. It lasts 6.9 s / speed; the like is pressed at 2.3 s, subscribe at 3.7 s, the bell at 5.0 s (all / speed)."""
    for s, x, y, v in plan:
        i = int((t - s) * 30 * v + 1e-6)
        if t >= s and 0 <= i < len(frames()): c.drawImage(frames()[i], x, y)


def mark(c, x=36, y=78, d=92, a=.5):
    """The channel picture, small and half see-through, top left. In an episode it sits just under the black bar."""
    global _logo
    if a <= 0: return
    if _logo is None: _logo = skia.Image.fromarray(np.ascontiguousarray(np.asarray(Image.open(os.path.join(os.path.dirname(__file__), 'logo.png')).convert('RGBA').resize((d * 2, d * 2), Image.LANCZOS))), colorType=skia.kRGBA_8888_ColorType)
    p = skia.Paint(AntiAlias=True); p.setAlphaf(a); c.drawImageRect(_logo, skia.Rect.MakeXYWH(x, y, d, d), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), p)
