"""PRO 4.26: documentary tools for long chaptered episodes (made for the Abdulmalik al-Houthi story, general).

Story keys:
  "chapters": [{"from": 0, "n": 0, "title": "المقدمة"}, {"from": "الفصل الأول", "n": 1, "title": "البدايات وعلاقة إيران"}, ...]
      a small card top right for the whole chapter (chapter number, title, a thin progress bar);
      python3 -m engine chapters <P> writes P/out/chapters.txt (YouTube timestamps, the first one 0:00)
  "timeline": {"marks": [{"year": "2004", "label": "حروب صعدة", "at": 12}, ...], "always": false}
      a ribbon of years at the top: past years filled, the current one lit with its label (on shots with "timeline": true,
      or on every shot with "always": true)
Shot keys:
  "chapter_card": {"n": 3, "title": "من شعار مكافحة الفساد إلى السيطرة على صنعاء", "dur": 3.0}
      a full-screen chapter title (gold "الفصل الثالث", a line drawing out, the title); without "dur" it holds the whole shot
  "fact":   {"kind": "documented" | "claim" | "disputed", "at": cue, "text": "...", "source": "تقرير فريق خبراء الأمم المتحدة 2024"}
      a stamp top left: موثّق (green, a tick) / ادعاء (orange, a speech mark) / محل خلاف (violet, scales); the source chip under it
  "source": "..."            the source chip alone
  "contrast": {"first": {"year": "2009", "title": "قال", "text": "...", "who": "abdulmalik"},
               "then":  {"year": "2024", "title": "تقرير أممي", "text": "...", "doc": "تقرير فريق الخبراء"}, "then_at": cue}
      a split screen read right to left: what was said (right, a portrait and a quote box), an arrow, what came after (left)
  "alliance": {"a": "abdulmalik", "b": "saleh", "at": cue, "break_at": cue, "label": "تحالف", "year": "2014", "break_label": "2017"}
      two men shake hands inside a photo frame; at "break_at" the photo cracks down the middle and the halves drift apart, grey
  "fuel":   {"from": 3500, "to": 5000, "unit": "ريال", "at": cue, "dur": 2.2, "label": "سعر الوقود"}   a pump whose price board counts up
  "chart":  {"title": "...", "values": [..], "labels": [..], "at": cue, "dur": 2.5, "color": "#E0503A", "suffix": "%"}   a line drawing out
  "wallet": {"at": cue, "label": "راتب لم يصل"}   an empty wallet falls open, a moth flutters out
  "flashback": {"year": "1962", "label": "ثورة 26 سبتمبر"}   the whole frame in old sepia film: vignette, scratches, a year chip"""
import math
import random
import skia
from .kit import (fp, ink, shape, rect, circ, oval, line, label, fit_size, shade, lerp, K, ease, ease_out, wrap, W, H, LW, INK,
                  NARROW, VW, FPS, make_look, draw_char, text_w, linear, sp)

ORD = ["المقدمة", "الأول", "الثاني", "الثالث", "الرابع", "الخامس", "السادس", "السابع", "الثامن", "التاسع", "العاشر", "الحادي عشر", "الثاني عشر"]
GOLD2 = '#D9B24A'
_NUMF = None


def numf():
    global _NUMF
    if _NUMF is None:
        from . import kit
        _NUMF = kit._face("Lalezar-Regular.ttf", "Lalezar-Regular.ttf", ar_scale=.98)
    return _NUMF


def SW(): return VW if NARROW else W


def chapter_name(n): return "المقدمة" if not n else ("الخاتمة" if n == "end" else f"الفصل {ORD[n] if isinstance(n, int) and n < len(ORD) else n}")


def _at(tl, v):
    from . import series as SER
    return SER._at(tl, v)


# ================================================================== chapters
def chapter_spans(tl):
    ch = (tl.story or {}).get("chapters") or []
    if not ch: return []
    out = sorted(((_at(tl, c_.get("from", 0)), c_) for c_ in ch), key=lambda q: q[0])
    end = getattr(tl, "duration", 0.0)
    return [(t0, (out[i + 1][0] if i + 1 < len(out) else end), c_) for i, (t0, c_) in enumerate(out)]


def chapters_txt(tl):
    """YouTube chapter list: one line per chapter, the first at 0:00."""
    def ts(x): x = int(round(x)); h, m, s = x // 3600, (x % 3600) // 60, x % 60; return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"
    lines = []
    for i, (t0, t1, c_) in enumerate(chapter_spans(tl)):
        n = c_.get("n", i); head = chapter_name(n) if n not in (0, None) else (c_.get("title") or "المقدمة")
        title = c_.get("title", "")
        lines.append(f"{ts(0 if i == 0 else t0)} {head}" + (f" – {title}" if title and title != head else ""))
    return "\n".join(lines) + "\n"


def chapter_ribbon(shot, c, t):
    sp_ = chapter_spans(shot.tl)
    if not sp_ or shot.spec.get("chapter_card") or shot.kind in ("outro", "title") or shot.spec.get("no_chapter_card"): return
    cur = next(((t0, t1, c_) for t0, t1, c_ in sp_ if t0 <= t < t1), None)
    if not cur: return
    t0, t1, c_ = cur; n = c_.get("n", 0); top = chapter_name(n); title = c_.get("title", "")
    sz = 30 if not NARROW else 26; s1 = sz * .8; maxw = (VW - 80) if NARROW else 640; s2 = fit_size(title, sz, maxw)
    w = max(text_w(top, s1), text_w(title, s2)) + 44; h = s1 * 1.25 + s2 * 1.3 + 34
    x1 = SW() - 24; x0 = x1 - w; y0 = 26 if not NARROW else 30; y1 = y0 + h; k = ease(K(t, t0, .5))
    c.save(); c.translate(0, -16 * (1 - k))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x0, y0, x1, y1), 12, 12), fp('#0A0C10', int(225 * k)))
    c.drawRect(skia.Rect(x1 - 8, y0 + 12, x1 - 3, y1 - 12), fp(GOLD2, int(255 * k)))
    label(c, top, x1 - 22, y0 + 10 + s1, s1, GOLD2, align='right', skew=0, alpha=k * .9)
    label(c, title, x1 - 22, y0 + 12 + s1 * 1.25 + s2 * 1.02, s2, '#F2EEE4', align='right', skew=0, alpha=k)
    u = max(0.0, min(1.0, (t - t0) / max(.1, t1 - t0)))   # progress through the chapter (fills right to left)
    c.drawRect(skia.Rect(x0 + 14, y1 - 8, x1 - 14, y1 - 5), fp('#FFFFFF', int(40 * k)))
    c.drawRect(skia.Rect(x1 - 14 - (x1 - x0 - 28) * u, y1 - 8, x1 - 14, y1 - 5), fp(GOLD2, int(220 * k)))
    c.restore()


def chapter_bottom(tl):
    return (150 if not NARROW else 150) if (tl.story or {}).get("chapters") else 0


def chapter_card(shot, c, t, o):
    t0 = shot.t0; dur = float(o.get("dur", shot.t1 - shot.t0)); t1 = t0 + dur
    if t > t1 + .01: return
    fade = 1.0 - ease(K(t, t1 - .45, .45)) if o.get("dur") else 1.0
    sw = SW(); cx = sw / 2
    if (o.get("style") or (shot.tl.story or {}).get("chapter_style")) == "map": return _card_map(shot, c, t, o, t0, fade, sw, cx)
    c.saveLayerAlpha(None, int(255 * fade))
    c.drawRect(skia.Rect(0, 0, sw, H), fp('#08090D'))
    c.drawRect(skia.Rect(0, 0, sw, H), sp_radial(cx, H * .45, H * .8))
    r = random.Random(int(t * FPS) % 7)   # a little film grain
    for _ in range(90): c.drawCircle(r.uniform(0, sw), r.uniform(0, H), r.uniform(.8, 1.8), fp('#FFFFFF', r.randint(8, 26)))
    n = o.get("n", 1); head = chapter_name(n); title = o.get("title", "")
    k1 = ease_out(K(t, t0 + .1, .6)); k2 = ease_out(K(t, t0 + .5, .7)); k3 = ease(K(t, t0 + .8, .6))
    hs = 64 if not NARROW else 52; ts_ = fit_size(title, 84 if not NARROW else 58, sw - (240 if not NARROW else 60))
    lines = wrap(title, ts_, sw - (240 if not NARROW else 60)) if title else []
    if NARROW and len(lines) > 1: ts_ = min(ts_, 54); lines = wrap(title, ts_, sw - 60)
    ty = H * .44
    label(c, head, cx, ty - 70 - 20 * (1 - k1), hs, GOLD2, font=numf(), align='center', skew=0, alpha=k1)
    lw_ = (sw * (.5 if not NARROW else .7)) * k2; c.drawRect(skia.Rect(cx - lw_ / 2, ty - 30, cx + lw_ / 2, ty - 26), fp(GOLD2, 230))
    for i, ln in enumerate(lines):
        label(c, ln, cx, ty + 50 + ts_ * .35 + i * ts_ * 1.25 + 18 * (1 - k3), ts_, '#F4F0E6', font=numf(), align='center', skew=0, alpha=k3)
    if isinstance(n, int) and n > 0:
        tot = len([q for q in (shot.tl.story or {}).get("chapters", []) if isinstance(q.get("n"), int) and q.get("n") > 0])
        if tot: label(c, f"{n} / {tot}", cx, H - 90, 30, '#8A8474', font=numf(), align='center', skew=0, alpha=k3)
    c.restore()


def _blur_screen(c, sigma):
    """Read back the canvas, blur it (at half size: fast) and paint it over itself."""
    import numpy as np, cv2
    info = c.imageInfo(); w_, h_ = info.width(), info.height(); a = np.empty((h_, w_, 4), np.uint8)
    if not c.readPixels(info, a): return
    sm = cv2.resize(a, (w_ // 2, h_ // 2), interpolation=cv2.INTER_AREA); sm = cv2.GaussianBlur(sm, (0, 0), sigma / 2)
    a = cv2.resize(sm, (w_, h_), interpolation=cv2.INTER_LINEAR)
    c.save(); c.resetMatrix(); c.drawImage(skia.Image.fromarray(a, colorType=info.colorType()), 0, 0); c.restore()


def _card_map(shot, c, t, o, t0, fade, sw, cx):
    """4.28: chapter card over the shot itself (put it on a blurred map: "dof"): a dark veil, the chapter's year huge and faint,
    the chapter name, the title and a sub line. Chapter keys: "year", "sub"."""
    bl = float(o.get("blur", 14)) * fade
    if bl > .5: _blur_screen(c, bl)   # blur what is already on screen (the map), fading in with the card
    c.saveLayerAlpha(None, int(255 * fade))
    c.drawRect(skia.Rect(0, 0, sw, H), fp('#04060B', 150))
    n = o.get("n", 1); head = chapter_name(n); title = o.get("title", ""); yr = o.get("year"); sub = o.get("sub")
    k0 = ease_out(K(t, t0, .9)); k1 = ease_out(K(t, t0 + .15, .6)); k2 = ease_out(K(t, t0 + .45, .7)); k3 = ease(K(t, t0 + .8, .6))
    if yr: label(c, str(yr), cx, H * .52 + 40 * (1 - k0), 380 if not NARROW else 240, GOLD2, font=numf(), align='center', skew=0, alpha=.16 * k0)
    label(c, head, cx, H * .33 - 20 * (1 - k1), 60 if not NARROW else 48, GOLD2, font=numf(), align='center', skew=0, alpha=k1, stroke=6, stroke_col='#05070E')
    ts_ = fit_size(title, 120 if not NARROW else 70, sw - 200)
    label(c, title, cx, H * .555 + 20 * (1 - k2), ts_, '#FFFFFF', font=numf(), align='center', skew=0, alpha=k2, stroke=10, stroke_col='#05070E')
    if sub: label(c, sub, cx, H * .665 + 14 * (1 - k3), fit_size(sub, 50, sw - 240), '#C9D2E6', font=numf(), align='center', skew=0, alpha=k3, stroke=6, stroke_col='#05070E')
    c.restore()


def sp_radial(cx, cy, r):
    from .kit import radial, sp
    return sp(radial(cx, cy, r, [skia.Color(40, 34, 22, 150), skia.Color(0, 0, 0, 0)]))


# ================================================================== the timeline ribbon
def timeline_marks(tl):
    o = (tl.story or {}).get("timeline") or {}
    return [(_at(tl, m.get("at", 0)), m) for m in o.get("marks", [])]


def timeline_draw(shot, c, t):
    o = (shot.tl.story or {}).get("timeline")
    if not o or shot.spec.get("chapter_card") or not (shot.spec.get("timeline") or (o.get("always") and shot.spec.get("timeline") is not False)): return
    ms = timeline_marks(shot.tl)
    if not ms: return
    cur = -1
    for i, (tm, m) in enumerate(ms):
        if tm <= t + .05: cur = i
    k = ease(K(t, shot.t0, .4))
    bottom = o.get("pos") == "bottom" and not NARROW   # 4.28: a ribbon along the bottom of a landscape frame
    if NARROW: x0, x1, y = 40, VW - 40, H - 330
    elif bottom: x0, x1, y = 180, W - 180, H - 64
    else:
        from . import modern2 as MW2
        left = 260 if MW2.date_spans(shot.tl) or (shot.tl.story or {}).get("years") else 60
        x0, x1, y = left, W - (720 if (shot.tl.story or {}).get("chapters") else 60), 74
    n = len(ms)
    if bottom: c.drawRect(skia.Rect(0, y - 70, W, H), sp(linear(0, y - 70, 0, H, [skia.Color(4, 6, 12, 0), skia.Color(4, 6, 12, int(210 * k)), skia.Color(4, 6, 12, int(230 * k))], [0, .35, 1])))
    else: c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x0 - 26, y - 48, x1 + 26, y + 46), 22, 22), fp('#0A0C10', int(190 * k)))
    xs = [x1 - (x1 - x0) * i / max(1, n - 1) for i in range(n)]   # right to left: the earliest year on the right
    c.drawLine(xs[0], y, xs[-1], y, ink(4, '#FFFFFF', int(60 * k)))
    if cur >= 0:
        u = ease(K(t, ms[cur][0], .6)); xa = xs[max(0, cur - 1)] if cur else xs[0]; xb = lerp(xa, xs[cur], u if cur else 1)
        c.drawLine(xs[0], y, xb, y, ink(5, GOLD2, int(255 * k)))
    for i, ((tm, m), x) in enumerate(zip(ms, xs)):
        past = i <= cur; lit = i == cur; r_ = 9 if not lit else 13
        c.drawCircle(x, y, r_, fp(GOLD2 if past else '#3A3C44', int(255 * k))); c.drawCircle(x, y, r_, ink(3, '#0A0C10', int(255 * k)))
        if lit: c.drawCircle(x, y, 20 + 4 * math.sin(t * 4), ink(3, GOLD2, int(120 * k)))
        if bottom:
            label(c, str(m.get("year", "")), x, y - 22, 30 if not lit else 40, GOLD2 if lit else ('#D8D2C4' if past else '#6A6A70'), font=numf(), align='center', skew=0, alpha=k)
            if lit and m.get("label"): label(c, m["label"], x, y + 46, fit_size(m["label"], 28, 300), '#FFFFFF', font=numf(), align='center', skew=0, alpha=k * ease(K(t, tm, .5)))
            continue
        label(c, str(m.get("year", "")), x, y + 36, 24 if not lit else 28, GOLD2 if lit else ('#D8D2C4' if past else '#6A6A70'), font=numf(), align='center', skew=0, alpha=k)
        if lit and m.get("label"):
            ls = fit_size(m["label"], 26, 360); label(c, m["label"], x, y - 20, ls, '#FFFFFF', align='center', skew=0, alpha=k * ease(K(t, tm, .5)))


# ================================================================== fact stamps + the source chip
FACT = {"documented": ("موثّق", '#2E9E58', "tick"), "claim": ("ادعاء", '#E0862A', "quote"), "disputed": ("محل خلاف", '#8A5AC8', "scales"),
        "موثق": ("موثّق", '#2E9E58', "tick"), "ادعاء": ("ادعاء", '#E0862A', "quote"), "محل خلاف": ("محل خلاف", '#8A5AC8', "scales")}


def _icon(c, kind, x, y, r, col):
    if kind == "tick":
        p = skia.Path(); p.moveTo(x - r * .55, y); p.lineTo(x - r * .1, y + r * .45); p.lineTo(x + r * .6, y - r * .45); c.drawPath(p, ink(r * .28, col))
    elif kind == "quote":
        for dx in (-r * .35, r * .3):
            c.drawCircle(x + dx, y - r * .1, r * .26, fp(col)); p = skia.Path(); p.moveTo(x + dx + r * .2, y - r * .05); p.quadTo(x + dx + r * .1, y + r * .5, x + dx - r * .25, y + r * .55); c.drawPath(p, ink(r * .16, col))
    else:   # scales
        c.drawLine(x, y - r * .6, x, y + r * .6, ink(r * .14, col)); c.drawLine(x - r * .7, y - r * .4, x + r * .7, y - r * .4, ink(r * .14, col))
        for sx in (-1, 1):
            p = skia.Path(); p.addArc(skia.Rect(x + sx * r * .7 - r * .3, y - r * .1, x + sx * r * .7 + r * .3, y + r * .4), 0, 180); c.drawPath(p, fp(col))
            c.drawLine(x + sx * r * .7, y - r * .4, x + sx * r * .7 - r * .25, y + r * .1, ink(r * .06, col)); c.drawLine(x + sx * r * .7, y - r * .4, x + sx * r * .7 + r * .25, y + r * .1, ink(r * .06, col))
        c.drawLine(x - r * .4, y + r * .6, x + r * .4, y + r * .6, ink(r * .14, col))


def _top_left_y(shot):
    from . import syria2 as SY2, modern2 as MW2
    y = 40
    if MW2.date_spans(shot.tl) or (shot.tl.story or {}).get("years"): y = SY2.date_card_bottom(shot.tl) + (20 if not NARROW else 20)
    if NARROW and (shot.tl.story or {}).get("chapters"): y = max(y, 200)
    o = (shot.tl.story or {}).get("timeline")
    if o and not NARROW and (shot.spec.get("timeline") or (o.get("always") and shot.spec.get("timeline") is not False)): y = max(y, 150)   # under the timeline ribbon
    return y


def fact_draw(shot, c, t, f):
    ta = f["_t"]
    if t < ta: return
    kind = FACT.get(f.get("kind", "documented"), FACT["documented"]); txt, col, ic = kind
    k = K(t, ta, .35); sc = lerp(1.7, 1.0, ease_out(k)); a = min(1.0, k * 2.5)
    if f.get("_t1") is not None: a *= 1 - ease(K(t, f["_t1"], .4))
    if a <= 0: return
    x0 = 30 if not NARROW else 24; y0 = _top_left_y(shot); sz = 40 if not NARROW else 34
    tw = text_w(txt, sz, numf()); w = tw + sz * 2.2; h = sz * 1.55
    c.save(); c.translate(x0 + w / 2, y0 + h / 2); c.rotate(-4 * (1 - .3 * ease(k))); c.scale(sc, sc); c.translate(-(x0 + w / 2), -(y0 + h / 2))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x0, y0, x0 + w, y0 + h), 12, 12), fp('#0A0C10', int(200 * a)))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x0 + 4, y0 + 4, x0 + w - 4, y0 + h - 4), 10, 10), ink(5, col, int(255 * a)))
    _icon(c, ic, x0 + sz * .9, y0 + h / 2, sz * .55, col)
    label(c, txt, x0 + w - 16, y0 + h / 2 + sz * .38, sz, col, font=numf(), align='right', skew=0, alpha=a)
    c.restore()
    yy = y0 + h + 12
    if f.get("text"):
        ts_ = 28 if not NARROW else 24; mw = 560 if not NARROW else VW - 60; ls = wrap(f["text"], ts_, mw)
        bw = max(text_w(l_, ts_) for l_ in ls) + 30; bh = len(ls) * ts_ * 1.35 + 18
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x0, yy, x0 + bw, yy + bh), 10, 10), fp('#0A0C10', int(170 * a)))
        for i, l_ in enumerate(ls): label(c, l_, x0 + bw - 15, yy + 10 + ts_ * 1.02 + i * ts_ * 1.35, ts_, '#F2EEE4', align='right', skew=0, alpha=a)
        yy += bh + 10
    if f.get("source"): source_chip(c, f["source"], x0, yy, a)


def source_chip(c, txt, x0, y0, a=1.0):
    sz = 24 if not NARROW else 21; mw = 620 if not NARROW else VW - 70; sz = fit_size(txt, sz, mw); tw = text_w(txt, sz)
    w = tw + sz * 2.6; h = sz * 1.7
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x0, y0, x0 + w, y0 + h), h / 2, h / 2), fp('#F2EEE4', int(235 * a)))
    dx, dy = x0 + sz * .95, y0 + h / 2   # a document icon
    rect(c, dx - sz * .35, dy - sz * .45, dx + sz * .35, dy + sz * .45, '#FFFFFF', 2, v='#2A2C34')
    for j in range(3): c.drawLine(dx - sz * .2, dy - sz * .2 + j * sz * .18, dx + sz * .2, dy - sz * .2 + j * sz * .18, ink(1.6, '#2A2C34'))
    label(c, "المصدر: " + txt if not txt.startswith("المصدر") else txt, x0 + w - sz * .7, y0 + h / 2 + sz * .36, sz, '#1A1C22', align='right', skew=0, alpha=a)


# ================================================================== the split screen: said ... then
def _panel(c, x0, y0, x1, y1, o, k, shot, t, side):
    if k <= 0: return
    c.save(); c.translate(0, 30 * (1 - k)); a = k
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x0, y0, x1, y1), 22, 22), fp('#141821', int(240 * a)))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x0, y0, x1, y1), 22, 22), ink(4, GOLD2 if side == 0 else '#E0503A', int(220 * a)))
    yr = str(o.get("year", "")); ys = 104 if not NARROW else 70
    label(c, yr, (x0 + x1) / 2, y0 + ys + 10, ys, GOLD2 if side == 0 else '#E0503A', font=numf(), align='center', skew=0, alpha=a)
    tt = o.get("title", ""); ts_ = fit_size(tt, 54 if not NARROW else 38, x1 - x0 - 40)
    label(c, tt, (x0 + x1) / 2, y0 + ys + 80, ts_, '#FFFFFF', align='center', skew=0, alpha=a)
    by = y0 + ys + 120
    if o.get("who"):   # head and shoulders, clipped to the panel
        cast = getattr(shot, "cast", {}) or {}; look = cast.get(o["who"]) or make_look({"role": o["who"]})
        ps = .8 if not NARROW else .5; hx = (x0 + x1) / 2; c.save(); c.clipRect(skia.Rect(x0 + 6, by, x1 - 6, by + 300 * ps / .55))
        draw_char(c, hx, by + 520 * ps, ps, look, face=.1, mouth='mid' if int(t * 4) % 2 else 'flat', arms=('down', 'down')); c.restore()
        by += 300 * ps / .55 + 10
    elif o.get("doc"):   # a report: a page with a header bar
        dw, dh = min(340, (x1 - x0) * .55), 250; dx = (x0 + x1) / 2
        rect(c, dx - dw / 2 + 10, by + 10, dx + dw / 2 + 10, by + dh + 10, '#000000', 0)
        rect(c, dx - dw / 2, by, dx + dw / 2, by + dh, '#F4F1E8', LW * .4, r=6); c.drawRect(skia.Rect(dx - dw / 2, by, dx + dw / 2, by + 40), fp('#3A7AB8'))
        label(c, fit_text(o["doc"], 22, dw - 20), dx, by + 29, 22, '#FFFFFF', align='center', skew=0)
        for j in range(5): c.drawLine(dx - dw / 2 + 22, by + 66 + j * 24, dx + dw / 2 - 22 - (60 if j == 4 else 0), by + 66 + j * 24, ink(4, '#B8B2A4'))
        by += dh + 30
    txt = o.get("text", "")
    if txt:
        qs = 46 if not NARROW else 32; mw = x1 - x0 - 60; ls = wrap(txt, qs, mw)
        while len(ls) * qs * 1.35 > y1 - by - 20 and qs > 20: qs -= 2; ls = wrap(txt, qs, mw)
        for i, l_ in enumerate(ls): label(c, l_, (x0 + x1) / 2, by + qs + i * qs * 1.35, qs, '#EDE8DC', align='center', skew=0, alpha=a * ease(K(t, o["_t"] + .3, .5)))
    c.restore()


def fit_text(txt, size, w):
    if text_w(txt, size) <= w: return txt
    while txt and text_w(txt + "…", size) > w: txt = txt[:-1]
    return txt + "…"


def contrast_draw(c, shot, o, t):
    from . import epic as EP
    hw = EP._vis_half(shot); fl = (getattr(shot, "info", None) or {}).get("floor") or 1010
    c.drawRect(skia.Rect(-2000, -2000, W + 2000, H + 2000), fp('#0C0E14'))
    a_, b_ = o.get("first", {}), o.get("then", {})
    a_["_t"] = o["_t"]; b_["_t"] = o["_t1"]
    ka = ease_out(K(t, o["_t"], .5)); kb = ease_out(K(t, o["_t1"], .5))
    if not NARROW:
        m = 60; pw = (2 * hw - 3 * m - 120) / 2; top, bot = 150, 940
        rx0 = 960 + hw - m - pw; lx0 = 960 - hw + m
        _panel(c, rx0, top, rx0 + pw, bot, a_, ka, shot, t, 0); _panel(c, lx0, top, lx0 + pw, bot, b_, kb, shot, t, 1)
        ax = 960; ay = (top + bot) / 2; ka2 = ease(K(t, o["_t1"] - .4, .5))
        if ka2 > 0:   # the arrow, pointing from the first panel (right) to what came after (left)
            p = skia.Path(); L = 70 * ka2; p.moveTo(ax + 50, ay); p.lineTo(ax + 50 - L, ay); c.drawPath(p, ink(12, '#FFFFFF', int(230 * ka2)))
            h_ = skia.Path(); h_.moveTo(ax + 50 - L - 26, ay); h_.lineTo(ax + 50 - L + 6, ay - 26); h_.lineTo(ax + 50 - L + 6, ay + 26); h_.close(); c.drawPath(h_, fp('#FFFFFF', int(230 * ka2)))
    else:
        x0, x1 = 960 - hw + 30, 960 + hw - 30; mid = 560
        _panel(c, x0, 180, x1, mid - 30, a_, ka, shot, t, 0); _panel(c, x0, mid + 50, x1, H - 330, b_, kb, shot, t, 1)


# ================================================================== the alliance that cracks
def alliance_draw(c, shot, o, t):
    from . import epic as EP
    hw = EP._vis_half(shot); fl = (getattr(shot, "info", None) or {}).get("floor") or 1010
    s = float(o.get("s", .8 if not NARROW else .55)); cx = 960; gap = 300 * s
    cast = getattr(shot, "cast", {}) or {}
    la = cast.get(o.get("a", "abdulmalik")) or make_look({"role": o.get("a", "abdulmalik")})
    lb = cast.get(o.get("b", "saleh")) or make_look({"role": o.get("b", "saleh")})
    ta = o["_t"]; tb = o.get("_tb"); ks = ease(K(t, ta, .8))
    capt = bool(getattr(shot.tl, "captions", None)) and not shot.spec.get("no_captions")
    fw, fh = gap * 2 + 360 * s, 700 * s; fx0, fy0 = cx - fw / 2, fl - fh - 30 * s - (150 if capt else 0)
    fl = fy0 + fh + 30 * s   # the photo's own floor
    def scene(cc, grey=0.0):
        rect(cc, fx0 - 22, fy0 - 22, fx0 + fw + 22, fy0 + fh + 90 * s, '#F4F0E6', LW * .5)
        cc.save(); cc.clipRect(skia.Rect(fx0, fy0, fx0 + fw, fy0 + fh))
        cc.drawRect(skia.Rect(fx0, fy0, fx0 + fw, fy0 + fh), fp('#C9B48A'))
        draw_char(cc, cx - gap + 40 * s * ks, fl - 40 * s, s, la, face=.4, mouth='smile', arms=('down', 'point' if ks > .5 else 'down'))
        draw_char(cc, cx + gap - 40 * s * ks, fl - 40 * s, s, lb, face=-.4, mouth='smile', arms=('point' if ks > .5 else 'down', 'down'))
        if ks > .5: cc.drawCircle(cx, fl - 40 * s - 306 * s, 26 * s, fp(la['skin'])); cc.drawCircle(cx, fl - 40 * s - 306 * s, 26 * s, ink(LW * .5))
        cc.restore()
        if o.get("label"): label(cc, o["label"] + (f" {o['year']}" if o.get("year") else ""), cx, fy0 + fh + 62 * s, 46 * s / .8 * .8, '#2A2420', align='center', skew=0)
        if grey: cc.drawRect(skia.Rect(fx0 - 22, fy0 - 22, fx0 + fw + 22, fy0 + fh + 90 * s), fp('#808080', int(255 * grey), blend=skia.BlendMode.kColor))
    if tb is None or t < tb:
        scene(c); return
    kb = ease_out(K(t, tb, .9)); zig = [(cx + (14 if i % 2 else -14) * (1 if i else 0), fy0 - 30 + i * (fh + 150 * s) / 9) for i in range(10)]
    for side in (-1, 1):
        p = skia.Path(); p.moveTo(cx + side * 3000, fy0 - 100)
        for zx, zy in zig: p.lineTo(zx, zy)
        p.lineTo(cx + side * 3000, fy0 + fh + 300); p.close()
        c.save(); c.clipPath(p, doAntiAlias=True); c.translate(side * 70 * kb, 20 * kb); c.rotate(side * 4 * kb); scene(c, grey=.85 * kb); c.restore()
    if kb < 1: c.drawCircle(cx, fl - 400 * s, 260 * s * kb, fp('#FFFFFF', int(150 * (1 - kb))))
    if o.get("break_label"):
        bs = 60 if not NARROW else 46; label(c, o["break_label"], cx, fy0 - 50, bs, '#E0503A', font=numf(), align='center', skew=0, alpha=ease(K(t, tb + .3, .4)), stroke=8, stroke_col=(10, 10, 12))


# ================================================================== the economy: fuel price, a chart, an empty wallet
def _num(v):
    s_ = f"{int(round(v)):,}"; return s_


def fuel_draw(c, shot, o, t):
    from . import epic as EP
    hw = EP._vis_half(shot); fl = (getattr(shot, "info", None) or {}).get("floor") or 1010; s = float(o.get("s", 1.0 if not NARROW else .75))
    px = 960 - (280 * s if not NARROW else 0); ta = o["_t"]; u = ease(K(t, ta, float(o.get("dur", 2.2))))
    v0, v1 = float(o.get("from", 3500)), float(o.get("to", 5000)); v = lerp(v0, v1, u)
    rect(c, px - 150 * s, fl - 560 * s, px + 150 * s, fl, '#C8323A', LW * .6, r=18)          # the pump
    rect(c, px - 110 * s, fl - 500 * s, px + 110 * s, fl - 330 * s, '#101214', LW * .5, r=8)  # its price board
    label(c, _num(v), px, fl - 390 * s, 70 * s, '#FFB347' if u < 1 else '#FF5A3A', font=numf(), align='center', skew=0)
    label(c, o.get("unit", "ريال"), px, fl - 345 * s, 28 * s, '#C8C2B4', align='center', skew=0)
    rect(c, px - 120 * s, fl - 300 * s, px + 120 * s, fl - 260 * s, '#F4F0E6', LW * .3, r=6)
    label(c, o.get("label", "سعر الوقود"), px, fl - 270 * s, 26 * s, '#2A2420', align='center', skew=0)
    hose = skia.Path(); hose.moveTo(px + 150 * s, fl - 420 * s); hose.cubicTo(px + 260 * s, fl - 400 * s, px + 250 * s, fl - 160 * s, px + 200 * s, fl - 120 * s); c.drawPath(hose, ink(14 * s, '#1A1A1E'))
    rect(c, px + 180 * s, fl - 150 * s, px + 230 * s, fl - 100 * s, '#2A2A30', LW * .4)
    if u > .15:   # the big red arrow going up, with the rise in percent
        ka = ease_out(K(t, ta + .3, .6)); ax = px + (420 * s if not NARROW else 0); ay = fl - (300 * s if not NARROW else 700 * s)
        if NARROW: ax = 960; ay = fl - 760 * s
        L = 260 * s * ka; a_ = skia.Path(); a_.moveTo(ax - 40 * s, ay); a_.lineTo(ax - 40 * s, ay - L); a_.lineTo(ax - 90 * s, ay - L); a_.lineTo(ax, ay - L - 90 * s)
        a_.lineTo(ax + 90 * s, ay - L); a_.lineTo(ax + 40 * s, ay - L); a_.lineTo(ax + 40 * s, ay); a_.close(); shape(c, a_, '#E0503A', LW * .5)
        pct = (v1 - v0) / max(1, v0) * 100 * u
        label(c, f"+{int(round(pct))}%", ax, ay + 70 * s, 64 * s, '#E0503A', font=numf(), align='center', skew=0, stroke=8, stroke_col=(250, 246, 236), alpha=ka)


def chart_draw(c, shot, o, t):
    from . import epic as EP
    hw = EP._vis_half(shot); vals = [float(v) for v in o.get("values", [10, 30, 25, 60, 80])]; labs = o.get("labels") or [""] * len(vals)
    x0, x1 = 960 - hw + (120 if not NARROW else 40), 960 + hw - (120 if not NARROW else 40); y0, y1 = (220, 860) if not NARROW else (300, 820)
    rect(c, x0 - 40, y0 - 90, x1 + 40, y1 + 90, '#F6F2E8', LW * .5, r=20)
    tt = o.get("title", ""); label(c, tt, (x0 + x1) / 2, y0 - 40, fit_size(tt, 44, x1 - x0), '#2A2420', align='center', skew=0)
    vmax = max(vals) * 1.15 or 1; n = len(vals); col = o.get("color", "#E0503A"); suf = o.get("suffix", "")
    for j in range(5): yy = y1 - (y1 - y0) * j / 4; c.drawLine(x0, yy, x1, yy, ink(2, '#D8D0C0'))
    pts = [(x0 + (x1 - x0) * i / max(1, n - 1), y1 - (y1 - y0) * v / vmax) for i, v in enumerate(vals)]   # time runs left to right, as news charts do
    u = K(t, o["_t"], float(o.get("dur", 2.5))) * (n - 1)
    p = skia.Path(); p.moveTo(*pts[0]); last = pts[0]
    for i in range(1, n):
        f = max(0.0, min(1.0, u - (i - 1)))
        if f <= 0: break
        last = (lerp(pts[i - 1][0], pts[i][0], f), lerp(pts[i - 1][1], pts[i][1], f)); p.lineTo(*last)
    c.drawPath(p, ink(10, col))
    for i, (x, y) in enumerate(pts):
        if u >= i - .02:
            c.drawCircle(x, y, 13, fp(col)); c.drawCircle(x, y, 13, ink(3, '#FFFFFF'))
            label(c, _num(vals[i]) + suf, x, y - 28, 30, '#2A2420', font=numf(), align='center', skew=0)
        label(c, str(labs[i]), x, y1 + 50, 28, '#5A5248', font=numf(), align='center', skew=0)


def wallet_draw(c, shot, o, t):
    from . import epic as EP
    fl = (getattr(shot, "info", None) or {}).get("floor") or 1010; s = float(o.get("s", 1.0 if not NARROW else .7)); cx = 960; cy = fl - 420 * s
    ta = o["_t"]; kd = ease_out(K(t, ta, .6)); ko = ease(K(t, ta + .5, .5))
    yy = lerp(cy - 500, cy, kd)
    for side in (-1, 1):   # the two leaves of the wallet, opening
        ang = side * 32 * ko; c.save(); c.translate(cx, yy); c.rotate(ang)
        rect(c, (-300 if side < 0 else 0) * s, -150 * s, (0 if side < 0 else 300) * s, 150 * s, '#6A4228', LW * .6, r=18)
        rect(c, (-270 if side < 0 else 30) * s, -110 * s, (-30 if side < 0 else 270) * s, 0, '#4E2E1A', LW * .3, r=8)
        c.restore()
    if ko > .3:   # a moth flutters out of the empty wallet
        mt = t - ta - .7; mx = cx + math.sin(mt * 3) * 120 * s; my = yy - 80 * s - mt * 120 * s; fl_ = abs(math.sin(mt * 18))
        for sx in (-1, 1):
            w_ = skia.Path(); w_.moveTo(mx, my - 4 * s); w_.lineTo(mx + sx * 46 * s * (.3 + .7 * fl_), my - 30 * s); w_.lineTo(mx + sx * 40 * s * (.3 + .7 * fl_), my + 16 * s); w_.close()
            shape(c, w_, '#C8BEA6', LW * .25)
        oval(c, mx - 5 * s, my - 16 * s, mx + 5 * s, my + 18 * s, '#5A5248', LW * .2)
        for sx in (-1, 1): c.drawLine(mx, my - 14 * s, mx + sx * 12 * s, my - 30 * s, ink(2, '#5A5248'))
    if o.get("label"):
        ls = fit_size(o["label"], 56, 900); label(c, o["label"], cx, yy + 250 * s, ls, '#E0503A', align='center', skew=0, stroke=8, stroke_col=(250, 246, 236), alpha=ko)


# ================================================================== the flashback look
def flashback_draw(shot, c, t, o):
    sw = SW()
    c.drawRect(skia.Rect(0, 0, sw, H), fp('#704214', 255, blend=skia.BlendMode.kColor))      # sepia: keep the light, take the hue
    c.drawRect(skia.Rect(0, 0, sw, H), fp('#F4E2B8', 60, blend=skia.BlendMode.kMultiply))
    from .kit import radial, sp
    c.drawRect(skia.Rect(0, 0, sw, H), sp(radial(sw / 2, H / 2, max(sw, H) * .75, [skia.Color(0, 0, 0, 0), skia.Color(30, 18, 6, 200)])))
    r = random.Random(int(t * 12))
    for _ in range(3): x = r.uniform(0, sw); c.drawLine(x, 0, x + r.uniform(-8, 8), H, ink(1.4, '#2A1A0A', r.randint(40, 110)))
    for _ in range(25): c.drawCircle(r.uniform(0, sw), r.uniform(0, H), r.uniform(1, 3), fp('#2A1A0A', r.randint(40, 120)))
    yr = o.get("year")
    if yr:
        sz = 54 if not NARROW else 44; txt = str(yr) + ("  " + o["label"] if o.get("label") else ""); tw = text_w(txt, sz, numf())
        x1 = sw - 40; y0 = H - (230 if not NARROW else 400)
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x1 - tw - 50, y0, x1, y0 + sz * 1.5), 10, 10), fp('#1A1008', 200))
        label(c, txt, x1 - 25, y0 + sz * 1.08, sz, '#F0D9A8', font=numf(), align='right', skew=0)


# ================================================================== hooks
def setup(shot):
    sp_ = shot.spec
    def on(k):
        v = sp_.get(k); return {} if v is True or v == {} else (v if v else None)
    f = sp_.get("fact")
    shot.ye_facts = []
    for f_ in ([f] if isinstance(f, dict) else (f or [])):
        q = dict(f_); q["_t"] = shot.cue(q.get("at"), .15); q["_t1"] = shot.cue(q["until"]) if q.get("until") is not None else None
        shot.ye_facts.append(q); shot.events.append(("thud" if q.get("kind") == "documented" else "pop", q["_t"]))
    o = on("contrast"); shot.ye_contrast = dict(o) if o is not None else None
    if shot.ye_contrast is not None:
        o = shot.ye_contrast; o["_t"] = shot.cue(o.get("at"), .02); o["_t1"] = shot.cue(o.get("then_at"), .5); shot.events += [("whoosh", o["_t"]), ("whoosh", o["_t1"])]
    o = on("alliance"); shot.ye_alliance = dict(o) if o is not None else None
    if shot.ye_alliance is not None:
        o = shot.ye_alliance; o["_t"] = shot.cue(o.get("at"), .1); o["_tb"] = shot.cue(o["break_at"]) if o.get("break_at") is not None else None
        if o["_tb"] is not None: shot.events.append(("glass_break", o["_tb"]))
    for k in ("fuel", "chart", "wallet"):
        o = on(k); setattr(shot, "ye_" + k, dict(o) if o is not None else None)
        if o is not None:
            q = getattr(shot, "ye_" + k); q["_t"] = shot.cue(q.get("at"), .1); shot.events.append(("pop", q["_t"]))
    o = on("flashback"); shot.ye_flash = dict(o) if o is not None else None
    o = on("sub_card"); shot.ye_sub = dict(o) if o is not None else None   # 4.28: full-screen subscribe card
    if shot.ye_sub is not None:
        q = shot.ye_sub; q["_t"] = shot.cue(q.get("at"), .05); q["_tp"] = shot.cue(q.get("press_at"), .55); shot.events += [("pop", q["_t"]), ("tick", q["_tp"]), ("ding", q["_tp"] + .15)]
    o = on("chapter_card"); shot.ye_card = dict(o) if o is not None else None
    if shot.ye_card is not None: shot.events.append(("whoosh", shot.t0 + .05))


def draw_pre(shot, c, t):
    if getattr(shot, "ye_contrast", None) is not None: contrast_draw(c, shot, shot.ye_contrast, t)


def draw_post(shot, c, t):
    if getattr(shot, "ye_alliance", None) is not None: alliance_draw(c, shot, shot.ye_alliance, t)
    if getattr(shot, "ye_fuel", None) is not None: fuel_draw(c, shot, shot.ye_fuel, t)
    if getattr(shot, "ye_chart", None) is not None: chart_draw(c, shot, shot.ye_chart, t)
    if getattr(shot, "ye_wallet", None) is not None: wallet_draw(c, shot, shot.ye_wallet, t)


def screen_pre(shot, c, t):
    """Screen layer, before the captions: the flashback tint (so the captions stay clean)."""
    if getattr(shot, "ye_flash", None) is not None: flashback_draw(shot, c, t, shot.ye_flash)


def screen(shot, c, t):
    """Screen layer (after the captions): the flashback tint, the chapter strip, the timeline, the fact stamps, a full chapter card."""
    if not hasattr(shot, "ye_card"):   # 4.28: a map shot is not set up by the stage kits - read its card here
        o = shot.spec.get("chapter_card"); shot.ye_card = dict(o) if o else None
    chapter_ribbon(shot, c, t); timeline_draw(shot, c, t)
    for f in getattr(shot, "ye_facts", []) or []: fact_draw(shot, c, t, f)
    src = shot.spec.get("source")
    if src and not getattr(shot, "ye_facts", None): source_chip(c, src, 30 if not NARROW else 24, _top_left_y(shot), ease(K(t, shot.t0 + .2, .4)))
    if getattr(shot, "ye_sub", None) is not None: sub_card(shot, c, t, shot.ye_sub)
    if getattr(shot, "ye_card", None) is not None: chapter_card(shot, c, t, shot.ye_card)


def _bell(c, x, y, r, col, a, rot=0.0):
    c.save(); c.translate(x, y - r * 1.1); c.rotate(rot); c.translate(-x, -(y - r * 1.1))
    p = skia.Path(); p.moveTo(x - r, y + r * .6); p.quadTo(x - r * .8, y - r * 1.1, x, y - r * 1.1); p.quadTo(x + r * .8, y - r * 1.1, x + r, y + r * .6); p.close()
    c.drawPath(p, fp(col, 255 * a)); c.drawCircle(x, y + r * .8, r * .25, fp(col, 255 * a)); c.drawRect(skia.Rect(x - r * 1.1, y + r * .5, x + r * 1.1, y + r * .7), fp(col, 255 * a)); c.restore()


def sub_card(shot, c, t, o):
    """4.28 "sub_card": {"q": question, "line": line under the button, "at", "press_at"} - a big subscribe button that pops in,
    is pressed (turns grey: "مشترك") and the bell rings. Sits over the shot (people stay visible at the sides)."""
    ta, tp = o["_t"], o["_tp"]; sw = SW(); cx = sw / 2
    k = ease_out(K(t, ta, .5)); kq = ease(K(t, shot.t0, .5))
    if o.get("q"): label(c, o["q"], cx, H * .27 + 20 * (1 - kq), fit_size(o["q"], 96 if not NARROW else 64, sw - 300), '#FFFFFF', font=numf(), align='center', skew=0, alpha=kq, stroke=9, stroke_col='#05070E')
    if k <= 0: return
    pr = t >= tp; dip = 1 - .12 * math.sin(math.pi * K(t, tp, .25)) if t < tp + .25 else 1.0
    sc = (.6 + .4 * k) * dip; bw, bh = 520 * sc, 150 * sc; by = H * .5
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(cx - bw / 2, by - bh / 2 + 10, cx + bw / 2, by + bh / 2 + 10), 28, 28), fp('#000000', 120 * k))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(cx - bw / 2, by - bh / 2, cx + bw / 2, by + bh / 2), 28 * sc, 28 * sc), fp('#5A5A60' if pr else '#E0312B', 255 * k))
    label(c, "مشترك" if pr else "اشترك", cx, by + 30 * sc, 86 * sc, '#FFFFFF', font=numf(), align='center', skew=0, alpha=k)
    ring = 18 * math.sin((t - tp) * 22) * math.exp(-(t - tp) * 2.2) if pr else 0.0
    _bell(c, cx + bw / 2 + 110, by - 10, 58 * sc, GOLD2, k, ring)
    if pr:   # a hand cursor taps the button
        hx, hy = cx + bw / 2 - 40, by + bh / 2 - 10 + 30 * (1 - ease_out(K(t, tp - .3, .3)))
        c.drawCircle(hx, hy, 30, fp('#FFFFFF', 220)); c.drawCircle(hx, hy, 30, ink(4, '#05070E', 220))
    if o.get("line"): label(c, o["line"], cx, H * .7, fit_size(o["line"], 58, sw - 400), GOLD2, font=numf(), align='center', skew=0, alpha=ease(K(t, ta + .4, .5)), stroke=6, stroke_col='#05070E')
