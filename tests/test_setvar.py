"""Set variations (engine/setvar.py). Run: python3 -m tests.test_setvar
1. variant 0 draws every set exactly as the set itself (classic look, pixel for pixel)
2. every set draws in every variant, day and night, without errors; indoor sets really change
3. which variant: the shot's, else the story's, else one from the title (same title = same look); TS_SETVAR off = 0
4. the repaint swaps a big area of the main colour but leaves thin lines and small details of that colour alone"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, skia
from engine.sets import SETS
from engine import setvar as SV

ok = []


def check(name, cond, info=""):
    ok.append(bool(cond)); print(("PASS " if cond else "FAIL ") + name + (f"  [{info}]" if info else ""))


def draw(fn, o):
    s = skia.Surface(420, 240); c = s.getCanvas(); c.clear(skia.ColorWHITE); c.scale(.2, .2); c.translate(60, 60); fn(c, o)
    return s.makeImageSnapshot().toarray()


names = sorted(n for n in SETS if n not in SV.SKIP)
same = [n for n in names if np.array_equal(draw(SETS[n], {"time": "day"}), draw(SETS[n].__wrapped__, {"time": "day"}))]
check("variant 0 = the classic set, every set", len(same) == len(names), f"{len(same)}/{len(names)}")
errs = []; changed = {}
for n in names:
    base = draw(SETS[n], {"time": "day"})
    for v in range(1, SV.N):
        for tm in ("day", "night"):
            try:
                im = draw(SETS[n], {"time": tm, "variant": v})
                if tm == "day": changed.setdefault(n, 0); changed[n] += int(not np.array_equal(im, base))
            except Exception as e: errs.append(f"{n}/{v}/{tm}: {e!r}")
check("every set draws in every variant, day and night", not errs, "; ".join(errs[:3]))
ind = [n for n in SV.REPAINT if n in changed]
check("indoor sets change in every variant", all(changed[n] == SV.N - 1 for n in ind), str({n: changed[n] for n in ind if changed[n] < SV.N - 1}))


class Fake:
    def __init__(self, spec, story): self.spec = spec; self.story = story


check("same title, same variant", SV.variant_of(Fake({}, {"title": "قصة"})) == SV.variant_of(Fake({"set": "home"}, {"title": "قصة"})))
vs = {SV.variant_of(Fake({}, {"title": f"video {i}"})) for i in range(40)}
check("titles spread over the variants", len(vs) >= 5, str(sorted(vs)))
check("shot variant wins", SV.variant_of(Fake({"variant": 2}, {"title": "x", "variant": 4})) == 2)
check("story variant", SV.variant_of(Fake({}, {"title": "x", "variant": 4})) == 4)
check("variant 0 on the story = classic", SV.variant_of(Fake({}, {"title": "x", "variant": 0})) == 0)
check("no title = classic", SV.variant_of(Fake({}, {})) == 0)
SV.LIVE = False; off = SV.variant_of(Fake({"variant": 3}, {"title": "x"})); SV.LIVE = True
check("TS_SETVAR off = classic", off == 0)

a = np.zeros((200, 300, 4), np.uint8); a[..., 3] = 255; a[..., :3] = (60, 90, 120)        # the wall
a[60:140, 100:200, :3] = (230, 230, 230)                                                   # a white board on it
a[99:101, 110:190, :3] = (60, 90, 120)                                                     # a thin line in the wall colour
b = a.copy(); SV._remap(b, slice(0, 200), "#9A5A43")
check("repaint changes the big wall", not np.array_equal(b[10, 10, :3], a[10, 10, :3]))
check("repaint leaves the thin line alone", np.array_equal(b[100, 150, :3], a[100, 150, :3]))
check("repaint leaves other colours alone", np.array_equal(b[80, 150, :3], a[80, 150, :3]))
print(f"\n{sum(ok)}/{len(ok)} passed"); sys.exit(0 if all(ok) else 1)
