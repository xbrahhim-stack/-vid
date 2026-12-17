"""TRICKAT STICKMAN PRO 4.14 - series parts: one long video that the user cuts into parts.

story level
    "parts": [{"from": 0, "top": "الجزء الأول", "title": "السجن اللي ما أحد يهرب منه"},
              {"from": 14, "top": "الجزء الثاني", "title": "الحفر بالسر"}, ...]
    "from" is the first sentence unit of the part (as in timing.json, or a time in seconds as "24.2s").
    "part_card": {"bg": "#000000", "color": "#C9A227", "size": 34}   (optional look)

The card sits in the top-right corner, black with dark-yellow text, two lines (the part on top, its title under it),
and stays for the whole part. In the phone frame (9:16) the shot tags, lower thirds and labels move down below it.
python3 -m engine parts <P> writes cuts.txt: where each part starts and ends, to cut the long video."""
import skia
from .kit import fp, label, fit_size, text_w, K, ease_out, W, H, NARROW, VW, FPS

PAD = 24          # distance from the frame edge (design units)
TOP = 30


def _at(tl, v):
    """Part start in output time: the cut of the shot that starts with unit v (so a part always opens on a new shot)."""
    if isinstance(v, str) and v.endswith("s"): return float(v[:-1])
    v = int(v)
    if v == 0: return 0.0
    for s in getattr(tl, "shots", []):
        if s["sents"] and s["sents"][0] == v: return s["f0"] / FPS
    return tl.out(tl.S[v]["start"]) if v in tl.S else 0.0


def spans(tl):
    """-> [(t0, t1, part)] for the story's parts, sorted, covering the video to its end."""
    ps = (tl.story or {}).get("parts") or []
    if not ps: return []
    out = sorted(((_at(tl, p.get("from", 0)), p) for p in ps), key=lambda q: q[0])
    end = getattr(tl, "duration", 0.0)
    return [(t0, (out[i + 1][0] if i + 1 < len(out) else end + 60), p) for i, (t0, p) in enumerate(out)]


def active(tl, t):
    for t0, t1, p in spans(tl):
        if t0 <= t < t1: return t0, p
    return None


def box(tl, p):
    """-> (x0, y0, x1, y1, s1, s2) of the card for part p in screen-layer units."""
    st = (tl.story or {}).get("part_card", {}); sz = st.get("size", 34 if NARROW else 40)
    right = (VW if NARROW else W) - PAD; maxw = (VW - 2 * PAD - 40) if NARROW else 760
    s1 = fit_size(p.get("top", ""), sz * .82, maxw); s2 = fit_size(p.get("title", ""), sz, maxw)
    w = max(text_w(p.get("top", ""), s1), text_w(p.get("title", ""), s2)) + 40
    h = s1 * 1.25 + s2 * 1.3 + 30
    return right - w, TOP, right, TOP + h, s1, s2


def bottom(tl):
    """Lowest y the cards of this story reach (0 when the story has no parts): the tag and labels go under it."""
    if not (tl.story or {}).get("parts"): return 0
    return max(box(tl, p)[3] for _, _, p in spans(tl))


def draw(shot, c, t):
    tl = shot.tl; a_ = active(tl, t)
    if not a_ or shot.spec.get("no_part_card") or shot.kind == "outro": return
    t0, p = a_; st = (tl.story or {}).get("part_card", {})
    x0, y0, x1, y1, s1, s2 = box(tl, p); k = 1.0   # full from the part's first frame, so a cut part opens with its card
    c.save(); c.translate(0, -18 * (1 - k))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x0, y0, x1, y1), 12, 12), fp(st.get("bg", "#000000"), 235 * k))
    col = st.get("color", "#C9A227")
    c.drawRect(skia.Rect(x1 - 8, y0 + 12, x1 - 3, y1 - 12), fp(col, 255 * k))
    label(c, p.get("top", ""), x1 - 22, y0 + 12 + s1, s1, col, align='right', skew=0, alpha=k * .85)
    label(c, p.get("title", ""), x1 - 22, y0 + 12 + s1 * 1.25 + s2 * 1.05, s2, col, align='right', skew=0, alpha=k)
    c.restore()


def sig(tl):
    st = tl.story or {}; return [st.get("parts"), st.get("part_card"), st.get("journey")]


def cuts(tl):
    """Text for cuts.txt: one line per part with its start, end and length."""
    def ts(x): m = int(x // 60); return f"{m}:{x - 60 * m:05.2f}"
    end = tl.duration; lines = []
    for i, (t0, t1, p) in enumerate(spans(tl)):
        t1 = min(t1, end); lines.append(f"{i + 1}. {ts(t0)} -> {ts(t1)}  ({t1 - t0:.1f}s)  {p.get('top', '')}: {p.get('title', '')}")
    return "\n".join(lines) + "\n"
