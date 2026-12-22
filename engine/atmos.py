"""Atmosphere and finishing: weather layers, shot transitions, colour grades, burned-in captions, camera moves.

Any shot may use:
  "weather":  "rain" | "storm" | "snow" | "sandstorm" | "fog" | "dust" | "embers" | "fireflies" | "leaves" | "birds" | "clouds" | "smoke" | "shooting_star"
              (or {"type": "rain", "amount": 1.5})
  "grade":    "warm" | "cold" | "sepia" | "vintage" | "bw" | "noir" | "dream" | "neon" | "faded"   (colour look for this shot; story-level "grade" is the default)
  "flashback": true     sepia + grain + heavier vignette (a quick way to say "long ago")
  "transition": "fade" | "fade_white" | "iris" | "wipe" | "flash" | "glitch" | "none"   (how this shot ends; default hard cut / whip)
  "cam": {"move": "push" | "pull" | "pan_left" | "pan_right" | "rise" | "fall" | "drift" | "handheld" | "dolly_zoom", "zoom": [a, b], "focus": [[x,y],[x,y]]}
  "shake": [{"at": "word", "power": 1.0}]      camera shake on a cue (explosions, hooves, impacts)
  "flash": [{"at": "word"}]                    white flash on a cue (lightning, blast)
Story-level: "captions": {...}, "letterbox": true, "grain": 0.0-1.0, "grade": "..."
"""
import math, random
import numpy as np, skia
from . import fastpix as _FP
from .kit import *

_R = random.Random(11)


# ---------------------------------------------------------------- weather (vector, per frame, cheap)
def _seeded(n, seed, wmax=VW, hmax=H):
    r = random.Random(seed); return [(r.uniform(0, wmax), r.uniform(0, hmax), r.uniform(.4, 1.0), r.uniform(0, 6.28)) for _ in range(n)]


_PARTS = {}


def _parts(kind, n):
    k = (kind, n)
    if k not in _PARTS: _PARTS[k] = _seeded(n, hash(kind) % 997)
    return _PARTS[k]


def weather(c, spec, t, t0):
    """Draw weather in screen space (design 1920x1080). Call from Shot.screen_weather (after the grade)."""
    if not spec: return
    if isinstance(spec, str): spec = dict(type=spec)
    kind = spec.get("type", "rain"); amt = float(spec.get("amount", 1.0)); u = t - t0
    fade = min(1.0, u / .6)
    if kind in ("rain", "storm"):
        n = int(160 * amt * (1.6 if kind == "storm" else 1))
        for (x, y, s, ph) in _parts("rain", n):
            yy = (y + u * (1400 + 700 * s)) % (H + 200) - 100; xx = (x - u * 260 * s) % (VW + 300) - 100
            c.drawLine(xx, yy, xx - 22 * s, yy + 62 * s, ink(2.4 + s, '#CFE0FF', 150 * fade))
        c.drawRect(skia.Rect(0, 0, VW, H), fp('#1A2A55', 34 * fade * (1.6 if kind == "storm" else 1)))
        if kind == "storm" and (u * .55) % 4.3 < .12: c.drawRect(skia.Rect(0, 0, VW, H), fp('#FFFFFF', 200 * (1 - ((u * .55) % 4.3) / .12)))
    elif kind == "snow":
        for (x, y, s, ph) in _parts("snow", int(150 * amt)):
            yy = (y + u * (90 + 120 * s)) % (H + 80) - 40; xx = (x + math.sin(u * .9 + ph) * 46 + u * 30) % (VW + 100) - 50
            c.drawCircle(xx, yy, 2.6 + 5 * s, fp('#FFFFFF', 210 * fade))
    elif kind == "sandstorm":
        c.drawRect(skia.Rect(0, 0, VW, H), fp('#C9954E', 70 * fade * amt))
        for (x, y, s, ph) in _parts("sand", int(130 * amt)):
            xx = (x - u * (1500 + 900 * s)) % (VW + 400) - 200; yy = y + math.sin(u * 3 + ph) * 18
            c.drawLine(xx, yy, xx + 120 * s, yy + 6, ink(3 + 3 * s, '#E8C68A', 160 * fade))
        for (x, y, s, ph) in _parts("sand2", 22):
            xx = (x - u * 900 * s) % (VW + 800) - 400; c.drawOval(skia.Rect(xx, y - 90 * s, xx + 520 * s, y + 90 * s), fp('#D9A45E', 40 * fade * amt))
    elif kind == "fog":
        for (x, y, s, ph) in _parts("fog", 10):
            xx = (x + u * 24 * s) % (VW + 900) - 450; yy = 250 + (y % 700); c.drawOval(skia.Rect(xx - 420, yy - 90 * s - 40, xx + 420, yy + 90 * s + 40), fp('#E8EEF8', 42 * fade * amt))
        c.drawRect(skia.Rect(0, 0, VW, H), fp('#DCE4F2', 26 * fade * amt))
    elif kind == "dust":
        for (x, y, s, ph) in _parts("dust", int(60 * amt)):
            xx = (x + u * 40 * s + math.sin(u + ph) * 30) % VW; yy = (y - u * 14 * s) % H; c.drawCircle(xx, yy, 1.8 + 3 * s, fp('#FFE9B0', 140 * fade))
    elif kind == "embers":
        for (x, y, s, ph) in _parts("embers", int(70 * amt)):
            yy = (y - u * (120 + 180 * s)) % (H + 60); xx = (x + math.sin(u * 2 + ph) * 40) % VW; a = 120 + 120 * abs(math.sin(u * 5 + ph)); c.drawCircle(xx, yy, 2 + 3.4 * s, fp('#FFB24A', a * fade))
    elif kind == "fireflies":
        for (x, y, s, ph) in _parts("ff", int(26 * amt)):
            xx = (x + math.sin(u * .7 + ph) * 90) % VW; yy = (500 + (y % 520) + math.cos(u * .9 + ph) * 60); a = 255 * max(0, math.sin(u * 2.2 + ph)) ** 2
            c.drawCircle(xx, yy, 14, fp('#E8FF8A', a * .22 * fade)); c.drawCircle(xx, yy, 4.5, fp('#F6FFB0', a * fade))
    elif kind == "leaves":
        for (x, y, s, ph) in _parts("leaf", int(30 * amt)):
            yy = (y + u * (100 + 120 * s)) % (H + 80) - 40; xx = (x + math.sin(u * 1.4 + ph) * 120 + u * 70) % (VW + 100) - 50
            c.save(); c.translate(xx, yy); c.rotate(math.degrees(u * 1.6 + ph)); c.drawOval(skia.Rect(-10 * s - 4, -5, 10 * s + 4, 5), fp(['#C9702A', '#E8B84A', '#9A5A2A', '#7FA03A'][int(ph * 3) % 4], 235 * fade)); c.restore()
    elif kind == "birds":
        for i in range(int(7 * amt)):
            x = (-200 + (u * (110 + 24 * i) + i * 260)) % (VW + 500) - 250; y = 150 + i * 46 + math.sin(u * .8 + i) * 30; fl = math.sin(u * 9 + i) * 14
            p = skia.Path(); p.moveTo(x - 24, y + fl); p.quadTo(x - 10, y - 10, x, y); p.quadTo(x + 10, y - 10, x + 24, y + fl); c.drawPath(p, ink(5, INK, 230 * fade))
    elif kind == "clouds":
        for (x, y, s, ph) in _parts("clouds", 6):
            xx = (x + u * 26 * s) % (VW + 700) - 350; yy = 70 + (y % 150) * .9
            for (dx, dy, r) in ((-60, 8, 34), (-20, -12, 46), (30, -4, 38), (66, 10, 28)): c.drawCircle(xx + dx * s * 1.6, yy + dy * s * 1.6, r * s * 1.6, fp('#FFFFFF', 120 * fade))
    elif kind == "smoke":
        for (x, y, s, ph) in _parts("smoke", 16):
            yy = (H - ((u * (60 + 90 * s) + y) % (H + 200))); xx = x + math.sin(u + ph) * 60; r = 60 + 90 * (1 - yy / H); c.drawCircle(xx, yy, r, fp('#2A2630', 46 * fade * amt))
    elif kind == "shooting_star":
        k = (u * .4) % 3.0
        if k < .5:
            x = 1500 - k * 2400; y = 90 + k * 900; c.drawLine(x, y, x + 260, y - 260 * .35, ink(7, '#FFFFFF', 220 * (1 - k * 2))); c.drawCircle(x, y, 7, fp('#FFFFFF'))


# ---------------------------------------------------------------- colour grades (numpy, in place, after finish)
def _lum(buf): return (buf[..., :3].astype(np.float32) * LUM).sum(-1, keepdims=True)


def _tint(buf, mul, add=(0, 0, 0), mix=1.0, desat=0.0, contrast=1.0):
    if _FP.OK and buf.flags.c_contiguous:   # 4.27: one float32 pass per pixel (same pixels as below)
        _FP.tint(buf, mul if not BGR else mul[::-1], add if not BGR else add[::-1], mix, desat, contrast, LUM); return
    x = buf[..., :3].astype(np.float32)
    if desat: l = _lum(buf); x = x * (1 - desat) + l * desat
    if contrast != 1.0: x = (x - 128) * contrast + 128
    m = np.array(mul if not BGR else mul[::-1], np.float32); a = np.array(add if not BGR else add[::-1], np.float32)
    y = x * m + a; buf[..., :3] = np.clip(x * (1 - mix) + y * mix, 0, 255).astype(np.uint8)


_GRAIN = {}


def grain(buf, amount, frame):
    if amount <= 0: return
    k = frame % 4
    if k not in _GRAIN:
        rr = np.random.default_rng(100 + k); _GRAIN[k] = rr.normal(0, 1, (OH // 2, OW // 2)).astype(np.float32)
    if buf.shape[0] != OH or buf.shape[1] != OW:   # 4.28: a background cache (grade_bg) is larger than the frame
        kk = (k, buf.shape[0], buf.shape[1])
        if kk not in _GRAIN: _GRAIN[kk] = np.random.default_rng(200 + k).normal(0, 1, (buf.shape[0], buf.shape[1], 1)).astype(np.float32)
        buf[..., :3] = np.clip(buf[..., :3].astype(np.float32) + _GRAIN[kk] * (amount * 22), 0, 255).astype(np.uint8); return
    if _FP.OK and buf.flags.c_contiguous and buf.shape[0] == OH and buf.shape[1] == OW: _FP.grain(buf, _GRAIN[k], amount * 22); return
    g = np.repeat(np.repeat(_GRAIN[k], 2, 0), 2, 1)[:OH, :OW, None] * (amount * 22)
    buf[..., :3] = np.clip(buf[..., :3].astype(np.float32) + g, 0, 255).astype(np.uint8)


def grade(buf, name, frame=0):
    if not name or name == "none": return
    if name == "warm": _tint(buf, (1.06, 1.0, .88), (6, 2, -4))
    elif name == "cold": _tint(buf, (.9, .98, 1.1), (-4, 0, 8))
    elif name == "sepia": _tint(buf, (1.0, .86, .62), (22, 12, -6), desat=1.0, contrast=1.05)
    elif name == "vintage": _tint(buf, (1.04, .94, .78), (14, 6, -4), desat=.55, contrast=.95); grain(buf, .35, frame)
    elif name in ("bw", "noir"): _tint(buf, (1, 1, 1), desat=1.0, contrast=1.18 if name == "noir" else 1.0)
    elif name == "dream": _tint(buf, (1.04, .96, 1.1), (14, 6, 18), contrast=.88)
    elif name == "neon": _tint(buf, (1.05, .9, 1.18), (0, 0, 10), contrast=1.22)
    elif name == "faded": _tint(buf, (1, 1, 1), (18, 18, 18), desat=.4, contrast=.82)
    elif name == "nightvision": from . import modern as _MW; _MW.nightvision(buf, frame)   # 4.20: green night-vision
    elif name == "chronicle": _tint(buf, (1.05, .97, .84), (12, 5, -6), desat=.28, contrast=1.04); grain(buf, .22, frame)   # 4.18: an old chronicle - warm, a little faded, film grain


def letterbox(c, h=84):
    c.drawRect(skia.Rect(0, 0, VW, h), fp('#000000')); c.drawRect(skia.Rect(0, H - h, VW, H), fp('#000000'))


# ---------------------------------------------------------------- transitions (numpy on the finished frame)
def transition(buf, kind, k, frame=0):
    """k = 0..1 progress of the outgoing transition (1 = fully gone)."""
    if k <= 0 or kind in (None, "none", ""): return
    k = min(k, 1.0)
    if kind == "fade": buf[..., :3] = (buf[..., :3].astype(np.float32) * (1 - k)).astype(np.uint8)
    elif kind == "fade_white": buf[..., :3] = np.clip(buf[..., :3].astype(np.float32) * (1 - k) + 255 * k, 0, 255).astype(np.uint8)
    elif kind == "flash": f = max(0.0, 1 - abs(k - .5) * 2) if k < 1 else 0; buf[..., :3] = np.clip(buf[..., :3].astype(np.float32) + 255 * f, 0, 255).astype(np.uint8)
    elif kind == "iris":
        yy, xx = np.mgrid[0:OH, 0:OW].astype(np.float32); r = np.hypot(xx - OW / 2, yy - OH / 2); rad = (1 - ease(k)) * np.hypot(OW / 2, OH / 2) * 1.02
        buf[..., :3][r > rad] = 0
    elif kind == "wipe":
        x = int(OW * ease(k)); buf[:, :x, :3] = 0
    elif kind == "glitch":
        r = np.random.default_rng(frame); h = OH
        for _ in range(int(3 + 14 * k)):
            y0 = int(r.uniform(0, h - 20)); hh = int(r.uniform(6, 50)); dx = int(r.uniform(-200, 200) * k); buf[y0:y0 + hh, :, :3] = np.roll(buf[y0:y0 + hh, :, :3], dx, axis=1)
        if k > .85: buf[..., :3] = (buf[..., :3].astype(np.float32) * (1 - (k - .85) / .15)).astype(np.uint8)


# ---------------------------------------------------------------- camera moves
def move_camera(move, u, cam):
    """-> (zoom, fx, fy, rot, dx, dy) override or None. u = 0..1 across the shot."""
    e = ease(u); z0, z1 = cam.get("zoom", [1.0, None]) if cam.get("zoom") else (1.0, None)
    f = cam.get("focus", [[960, 545], [960, 545]])
    if isinstance(f[0], (int, float)): f = [f, f]
    fx, fy = lerp(f[0][0], f[1][0], e), lerp(f[0][1], f[1][1], e)
    if move == "push": return lerp(1.0, 1.18, e), fx, fy, 0, 0, 0
    if move == "pull": return lerp(1.2, 1.0, e), fx, fy, 0, 0, 0
    if move == "pan_left": return 1.12, lerp(1180, 740, u), fy, 0, 0, 0
    if move == "pan_right": return 1.12, lerp(740, 1180, u), fy, 0, 0, 0
    if move == "rise": return 1.1, fx, lerp(680, 420, e), 0, 0, 0
    if move == "fall": return 1.1, fx, lerp(420, 680, e), 0, 0, 0
    if move == "drift": return 1.08, fx + 90 * math.sin(u * 2.4), fy + 40 * math.sin(u * 1.7), 0, 0, 0
    if move == "handheld": return 1.07, fx + 8 * math.sin(u * 55) + 14 * math.sin(u * 9), fy + 8 * math.cos(u * 47), 0, 0, 0
    if move == "dolly_zoom": return lerp(1.0, 1.35, e), fx, fy, 0, 0, 0
    return None


# ---------------------------------------------------------------- captions (burned-in subtitles, karaoke highlight)
CAP_BG = 212   # 4.28: caption plate opacity (was 170: thin on light sets)


def draw_captions(c, cap, t, since=None):
    """cap = dict(units=[(t0, t1, text, words[(t, w)])...], style).  Drawn at the bottom, one unit at a time.
    since: units that ended before this time are not drawn (a series part starts clean, 4.14)."""
    if not cap: return
    cur = None
    for u in cap["units"]:
        if since is not None and (u[1] < since - .01 or u[0] < since - .06): continue   # began in the previous part
        if u[0] - .02 <= t <= u[1] + .12: cur = u; break
    if cur is None: return
    a, b, text, words = cur
    if cap.get("mode") == "keywords": return _keyword_caps(c, cap, cur, t)
    size = cap.get("size", 46); y = H - cap.get("bottom", 78); maxw = 1600
    if NARROW: maxw = VW - 70; size = min(size, 44) if VW < 800 else size; y = H - cap.get("bottom_narrow", 250)  # keep clear of the app buttons at the bottom of a phone screen
    sec = next((u for u in cap.get("second_units", []) if u[0] - .02 <= t <= u[1] + .1), None)
    if sec:  # second language under the main line
        s2 = size * .78; l2 = wrap(sec[2], s2, maxw, KALAM)[:2]; lh2 = s2 * 1.25
        for i, ln in enumerate(l2):
            w = text_w(ln, s2, KALAM); x = VW / 2 - w / 2; yy = y + i * lh2
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x - 22, yy - s2 * .9, x + w + 22, yy + s2 * .32), 12, 12), fp((8, 10, 20), CAP_BG)); label(c, ln, x, yy, s2, '#FFFFFF', font=KALAM, skew=0)
        y -= (len(l2) * lh2 + size * .55)
    lines = wrap(text, size, maxw, KALAM)
    if len(lines) > (3 if NARROW else 2): size = size * .86; lines = wrap(text, size, maxw, KALAM)
    lh = size * 1.28; y0 = y - lh * (len(lines) - 1)
    spoken = [w for (tw, w) in words if tw <= t]
    hi = cap.get("highlight", True)
    for i, ln in enumerate(lines):
        w = text_w(ln, size, KALAM); x = VW / 2 - w / 2
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x - 26, y0 + i * lh - size * .92, x + w + 26, y0 + i * lh + size * .34), 14, 14), fp((8, 10, 20), CAP_BG))
        label(c, ln, x, y0 + i * lh, size, CREAM, font=KALAM, skew=0, stroke=size * .1, stroke_col='#05070E')   # 4.28: firmer plate + a thin outline (same size)
    if hi and spoken:
        part = " ".join(spoken); done = 0
        # highlight the words already spoken, line by line (cumulative word count)
        for i, ln in enumerate(lines):
            lw_ = ln.split(); n = max(0, min(len(lw_), len(spoken) - done)); done += len(lw_)
            if n <= 0: continue
            w = text_w(ln, size, KALAM); x = VW / 2 - w / 2; seg = " ".join(lw_[:n])
            if is_rtl(ln): sx = x + w - text_w(seg, size, KALAM)
            else: sx = x
            label(c, seg, sx, y0 + i * lh, size, GOLD, font=KALAM, skew=0)


def _keyword_caps(c, cap, cur, t):
    """Shorts captions: the 1-3 key words of the unit, small, each popping in when it is spoken (gold = the newest)."""
    a, b, text, words = cur
    shown = [(tw, w) for tw, w in words if tw - .05 <= t]
    if not shown: return
    size = cap.get("size", 50 if NARROW else 44); y = H - cap.get("bottom_narrow" if NARROW else "bottom", 215 if NARROW else 96)   # inside the band the engine keeps free for captions
    fade = min(1.0, max(0.0, (b + .12 - t) / .12 + .0)) if t > b else 1.0
    gap = size * .45; ws = [text_w(w, size, KALAM) for _, w in shown]; tot = sum(ws) + gap * (len(ws) - 1)
    rtl = is_rtl(text); x = VW / 2 + tot / 2 if rtl else VW / 2 - tot / 2
    c.save()
    for k, ((tw, w), wd) in enumerate(zip(shown, ws)):
        u = min(1.0, (t - tw + .05) / .18); sc = .6 + .4 * u + .12 * math.sin(math.pi * u)      # pop: grows past full size, settles
        x0 = x - wd if rtl else x; cx = x0 + wd / 2
        c.save(); c.translate(cx, y - size * .3); c.scale(sc, sc); c.translate(-cx, -(y - size * .3))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x0 - 16, y - size * .95, x0 + wd + 16, y + size * .32), 14, 14), fp((8, 10, 20), int(185 * fade)))
        label(c, w, x0, y, size, GOLD if k == len(shown) - 1 else CREAM, font=KALAM, skew=0, alpha=fade)
        c.restore()
        x = x - wd - gap if rtl else x + wd + gap
    c.restore()

