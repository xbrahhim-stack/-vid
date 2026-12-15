"""PRO 4.0 lip-sync: continuous mouth parameters from the real voice, not three held shapes.

For every video frame of the voice we estimate (LPC, order 12, 16 kHz):
  energy  -> how loud (jaw opening)
  F1, F2  -> vowel quality: high F1 = open 'aa'; low F1 + high F2 = spread 'ee'; low F1 + low F2 = rounded 'oo'
  HF/LF   -> fricatives (s, sh, f): small opening, teeth showing
and turn them into (open 0..1, wide -1..1).  `wide` < 0 is rounded lips, > 0 spread lips.
No speech model is used: this is acoustic analysis, so it follows the actual sounds of any language, but it cannot know which letter was said.
Mouth drawing: draw_vis().  A silent frame gives open 0 (closed lips)."""
import math
import numpy as np, skia
from scipy.linalg import solve_toeplitz

ORDER = 12


def _formants(frame, sr):
    x = np.append(frame[0], frame[1:] - .95 * frame[:-1]) * np.hamming(len(frame))
    r = np.correlate(x, x, "full")[len(x) - 1:len(x) + ORDER]
    if r[0] < 1e-9: return None
    try: a = solve_toeplitz(r[:ORDER], r[1:ORDER + 1])
    except Exception: return None
    roots = np.roots(np.concatenate(([1.0], -a))); roots = roots[np.imag(roots) > .01]
    ang = np.angle(roots) * sr / (2 * math.pi); bw = -.5 * sr / (2 * math.pi) * 2 * np.log(np.abs(roots) + 1e-9)
    f = sorted(float(fr) for fr, b in zip(ang, bw) if 90 < fr < 3600 and b < 500)
    return f[:3] if len(f) >= 2 else None


def analyze(x, sr, hop, n):
    """x: mono float audio; hop: samples per video frame; n: frames. -> (open[n], wide[n]) floats."""
    win = int(sr * .032); op = np.zeros(n); wd = np.zeros(n); en = np.zeros(n); hf = np.zeros(n); f1 = np.zeros(n); f2 = np.zeros(n)
    for i in range(n):
        c0 = int((i + .5) * hop); seg = x[max(0, c0 - win // 2):c0 + win // 2]
        if len(seg) < win: continue
        en[i] = math.sqrt(float(np.mean(seg ** 2)) + 1e-12)
        sp = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))) ** 2; fr = np.fft.rfftfreq(len(seg), 1 / sr)
        hf[i] = sp[fr > 3500].sum() / (sp[(fr > 80) & (fr < 3500)].sum() + 1e-9)
        ff = _formants(seg, sr)
        if ff: f1[i], f2[i] = ff[0], ff[1]
    ref = np.percentile(en[en > 0], 95) if (en > 0).any() else 1.0; floor = .06 * ref
    for i in range(n):
        e = en[i]
        if e < floor: continue
        lvl = min(1.0, (e / ref) ** .7)
        if hf[i] > .55 and f1[i] == 0 or hf[i] > 1.2:                   # s / sh / f: narrow gap, teeth
            op[i] = .18 * lvl + .06; wd[i] = .8; continue
        a = f1[i] if f1[i] else 550.0; b = f2[i] if f2[i] else 1500.0
        jaw = float(np.clip((a - 250) / 550, .18, 1.0))
        op[i] = float(np.clip(lvl * (.35 + .75 * jaw), 0, 1))
        wd[i] = float(np.clip((b - 1350) / 700, -1, 1))                  # F2 low = round, high = spread
        if a > 650: wd[i] *= .4                                           # open vowels stay neutral
    # smoothing: fast attack, slower release (lips do not snap shut between phonemes)
    so = np.zeros(n); sw = np.zeros(n); po = 0.0; pw = 0.0
    for i in range(n):
        po = op[i] if op[i] > po else po + (op[i] - po) * .55; pw += (wd[i] - pw) * .5; so[i] = po; sw[i] = pw
    return so, sw


def draw_vis(c, mx, my, lw, o, w, smile=0.0):
    """Mouth from parameters. o: opening 0..1, w: -1 rounded .. +1 spread, smile: resting curve (pixels)."""
    ink = lambda wid=lw * .8: _ink(wid)
    if o < .05:
        p = skia.Path(); hw = 12 + 4 * max(w, 0); p.moveTo(mx - hw, my + 2); p.quadTo(mx, my + 2 + smile, mx + hw, my + 2); c.drawPath(p, _ink(lw * .8)); return
    hw = 15 + 11 * w + 5 * o if w >= 0 else 15 + 7 * w + 5 * o       # rounded -> narrower
    hh = 3 + 30 * o * (1.0 - .25 * max(w, 0))
    top = my + 2 - hh * .35; bot = my + 2 + hh * .65
    if w < -.25: hw = max(hw, 7) * (1 - .15 * o)
    p = skia.Path(); p.moveTo(mx - hw, my + 2)
    p.cubicTo(mx - hw * .85, top - hh * .25, mx + hw * .85, top - hh * .25, mx + hw, my + 2)
    k = .9 if w >= -.25 else 1.25                                        # rounder bottom for 'oo'
    p.cubicTo(mx + hw * .8, bot + hh * .2 * k, mx - hw * .8, bot + hh * .2 * k, mx - hw, my + 2); p.close()
    c.drawPath(p, _fill('#5A1A1E')); c.save(); c.clipPath(p, doAntiAlias=True)
    if o > .22 and w > -.2: c.drawRect(skia.Rect(mx - hw, top - 2, mx + hw, top + min(hh * .38, 9)), _fill('#FAFAF4'))   # upper teeth
    if o > .4: c.drawOval(skia.Rect(mx - hw * .55, bot - hh * .45, mx + hw * .55, bot + hh * .4), _fill('#D05860'))        # tongue
    c.restore(); c.drawPath(p, _ink(lw * .7))


def _ink(wid):
    p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=wid, StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join, Color=skia.Color(24, 22, 27)); return p


def _fill(col):
    col = col.lstrip('#'); r, g, b = int(col[0:2], 16), int(col[2:4], 16), int(col[4:6], 16); return skia.Paint(AntiAlias=True, Color=skia.Color(r, g, b))
