"""Series parts and the Alcatraz scenes (engine/series.py + 4.14 additions in prison.py / work.py). Run: python3 -m tests.test_series
1. parts: each part starts on a shot cut, the card is found for any time, cuts.txt text, a hard cut (no whip) into a part
2. the part card draws only in the top-right corner, and only when the story has parts
3. raincoat pile grows, floating debris, search boats (with a siren), morning cell, dummy land/roll, the stuck recipe, the comment end card"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, skia
from engine import series as SER, prison as PB, work as WK, kit, hands as HD
from engine.timeline import Timeline
from engine.sets import SETS

ok = []


def check(name, cond, info=""):
    ok.append(bool(cond)); print(("PASS " if cond else "FAIL ") + name + (f"  [{info}]" if info else ""))


def canvas(w=1920, h=1080):
    s = skia.Surface(w, h); c = s.getCanvas(); c.clear(skia.ColorWHITE); return s, c


def snap(fn, w=1920, h=1080, bg=skia.ColorWHITE):
    s = skia.Surface(w, h); c = s.getCanvas(); c.clear(bg); fn(c); return s.makeImageSnapshot().toarray()


# 1. parts
sents = [dict(i=i, text=f"جملة {i}", start=i * 2.0, end=i * 2.0 + 1.9, words=[]) for i in range(8)]
timing = dict(duration=16.0, sentences=sents)
story = dict(parts=[dict(top="الجزء الأول", title="البداية"), dict({"from": 4}, top="الجزء الثاني", title="النهاية")],
             shots=[dict(kind="wide", s=[0, 1], set="cell"), dict(kind="wide", s=[2, 3], set="sea"), dict(kind="wide", s=[4, 5], set="cell"), dict(kind="wide", s=[6, 7], set="sea")])
tl = Timeline(story, timing); sp = SER.spans(tl)
check("two parts, the 2nd starts exactly on the cut of the shot that opens with its unit", len(sp) == 2 and abs(sp[1][0] - tl.shots[2]["f0"] / 30) < 1e-6, f"{sp[1][0]:.3f}")
check("the active part follows the time", SER.active(tl, 1.0)[1]["title"] == "البداية" and SER.active(tl, sp[1][0] + .01)[1]["title"] == "النهاية")
txt = SER.cuts(tl)
check("cuts text: one line per part with start and end", txt.count("\n") == 2 and "0:00.00" in txt and "النهاية" in txt, txt.strip().replace("\n", " | "))
from engine.render import whip_flags
wf = whip_flags(tl)
check("hard cut into a part (no whip), whips elsewhere stay", wf[1] is False and wf[0] is True, str(wf))


# 2. the card
class FakeShot:
    kind = "wide"
    def __init__(self, tl, spec=None): self.tl = tl; self.spec = spec or {}


img = snap(lambda c: SER.draw(FakeShot(tl), c, 1.0), bg=skia.ColorWHITE)
dark = (img[:, :, :3] < 60).all(axis=2); ys, xs = np.where(dark)
check("the card is drawn top-right", dark.sum() > 2000 and xs.min() > 1920 * .5 and ys.max() < 260, f"x>{xs.min() if len(xs) else -1} y<{ys.max() if len(ys) else -1}")
g_ = lambda R, G, B: ((R.astype(int) > 150) & (G.astype(int) > 120) & (B.astype(int) < 90)).sum()   # RGBA or BGRA
gold = max(g_(img[:, :, 0], img[:, :, 1], img[:, :, 2]), g_(img[:, :, 2], img[:, :, 1], img[:, :, 0]))
check("the text is dark yellow", gold > 200)
tl2 = Timeline(dict(story, parts=None), timing)
img2 = snap(lambda c: SER.draw(FakeShot(tl2), c, 1.0))
check("no parts: nothing drawn, no space reserved", (img2 < 250).sum() == 0 and SER.bottom(tl2) == 0)
check("no_part_card hides it on one shot", (snap(lambda c: SER.draw(FakeShot(tl, {"no_part_card": True}), c, 1.0)) < 250).sum() == 0)


# 3. scenes
class Shot3:
    def __init__(self, spec, t0=0.0, t1=6.0):
        self.spec = spec; self.t0, self.t1 = t0, t1; self.info = {}; self.events = []; self.actors = []; self.cw = 1920
        self.cast = {"frank": kit.make_look(dict(role="inmate"))}
    def cue(self, at, default=0.0): return float(at[1:]) if isinstance(at, str) and at.startswith("+") else default
    def vmap(self, x): return x


sh = Shot3({"coats": {"n": [1, 10], "x": 960, "y": 1000}})
a = snap(lambda c: PB.draw_pre(sh, c, .2)); b = snap(lambda c: PB.draw_pre(sh, c, 5.5))
check("the raincoat pile grows", (b < 240).sum() > (a < 240).sum() * 2, f"{(a < 240).sum()} -> {(b < 240).sum()}")
d1 = snap(lambda c: PB.draw_pre(Shot3({"debris": True}), c, 1.0)); d2 = snap(lambda c: PB.draw_pre(Shot3({"debris": True}), c, 2.0))
check("debris floats and bobs", (d1 < 240).sum() > 5000 and not np.array_equal(d1, d2))
sb = Shot3({"search_boats": [{"from": 0, "to": 1900, "y": 700}]}); PB.setup(sb)
b1 = snap(lambda c: PB.draw_pre(sb, c, 1.0), bg=skia.ColorBLACK); b2 = snap(lambda c: PB.draw_pre(sb, c, 4.0), bg=skia.ColorBLACK)
check("search boats cross the water", not np.array_equal(b1, b2) and (b1[:, :, :3] > 100).any(axis=2).sum() > 5000)
check("... with a siren", [n for n, _ in sb.events] == ["siren"])
night = snap(lambda c: SETS["cell"](c, {"time": "night"})); morn = snap(lambda c: SETS["cell"](c, {"time": "morning"}))
inf = SETS["cell"](canvas()[1], {"time": "morning"})
check("morning cell: window + sun, warm light", not np.array_equal(night, morn) and inf["ambient"] == '#F4E2C4')
dm = Shot3({"dummy": [{"x": 900, "y": 700, "fall_at": "+1", "land": -40, "roll": 60}]})
far = Shot3({"dummy": [{"x": 900, "y": 700, "fall_at": "+1"}]})
e1 = snap(lambda c: PB.draw_pre(dm, c, 4.0)); e2 = snap(lambda c: PB.draw_pre(far, c, 4.0))
lo = lambda im: np.where((im[:, :, :3] < 200).any(axis=2)[900:])[1]
check("the dummy head can land closer (land / roll)", len(lo(e1)) and len(lo(e2)) and lo(e1).max() < lo(e2).max() - 100)
look = kit.make_look(dict(role="inmate")); errs = []
for kw in (dict(), dict(fail=True)):
    for t in (0, .4, 1.2, 2.5, 3.7, 5.0):
        try:
            job = WK.Job("stuck_vent", 0.0, 6.0, 3.6, **kw); arms, emo, paint = WK.frame(job, t, 1.0)
            s, c = canvas(800, 800); WK.draw_back(c, 400, 760, 1.0, look, paint, t); kit.draw_char(c, 400, 760, 1.0, look, arms=arms, face=.6, clock=t)
            WK.draw_front(c, 400, 760, 1.0, look, paint, t, arms, HD.draw)
        except Exception as e: errs.append(f"{kw}/{t}: {e!r}")
check("stuck recipe draws at every phase", not errs, "; ".join(errs[:2]))
check("stuck: pulls (knocks) then gives up sad", WK.frame(WK.Job("stuck", 0, 6, 3.6), 5.0, 1.0)[1] == "sad" and any(n == "knock" for n, _ in WK.Job("stuck", 0, 6, 3.6).sfx()))
from engine.shots_extra import comment_icon
ci = snap(lambda c: comment_icon(c, 960, 540, 1.0, .5), bg=skia.ColorBLACK)
check("comment end-card icon", (ci[:, :, 1] > 120).sum() > 20000)

print(f"\n{sum(ok)}/{len(ok)} passed")
sys.exit(0 if all(ok) else 1)
