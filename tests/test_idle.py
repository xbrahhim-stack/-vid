"""Living idle motion (engine/idle.py). Run: python3 -m tests.test_idle
1. blinks come at uneven gaps (1.8-5.5 s, plus quick doubles), each closed for about 0.1 s, the same every run
2. two characters never blink, breathe or sway in step
3. breath, weight shift and glances are small and smooth (no jump between frames), glances are rare
4. the weight shift keeps the feet planted: the shoes are drawn at the same pixels
5. glance=0 / shift=0 draw exactly as before"""
import os, sys, math, hashlib
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, skia
from engine import idle as I, kit

ok = []


def check(name, cond, info=""):
    ok.append(bool(cond)); print(("PASS " if cond else "FAIL ") + name + (f"  [{info}]" if info else ""))


ph = 1.7; bl = I._blinks(I._seed(ph), 120); gaps = np.diff(bl)
check("blink gaps uneven, 1.8-5.5 s or a double", all(1.8 <= g <= 5.5 or abs(g - .26) < 1e-6 for g in gaps) and np.std(gaps) > .5, f"{len(bl)} blinks / 120 s")
fr = [I.eyes_at(f / 30, ph, 'dot') for f in range(0, 30 * 60)]
runs = []; n = 0
for e in fr:
    if e == 'closed': n += 1
    elif n: runs.append(n); n = 0
check("each blink closed 2-4 frames", runs and all(2 <= r <= 4 for r in runs), str(sorted(set(runs))))
check("a half-closed frame on the way", 'half' in fr)
check("wide eyes never go 'half'", 'half' not in [I.eyes_at(f / 30, ph, 'wide') for f in range(0, 30 * 30)])
check("deterministic", fr == [I.eyes_at(f / 30, ph, 'dot') for f in range(0, 30 * 60)])
tc = next(x for x in np.arange(5, 60, .05) if all(abs(b - (x + .12)) > .9 for b in bl))
check("blink after a pose change", I.eyes_at(tc + .12 + .08, ph, 'dot', tc) == 'closed')
near = bl[3] - .12; check("no extra blink when one is already close", I.eyes_at(near + .2, ph, 'dot', near + .3) == I.eyes_at(near + .2, ph, 'dot'))
closed_s = sum(I.eyes_at(f / 30, ph, 'dot', (f / 30) // 1.5 * 1.5) == 'closed' for f in range(30 * 30)) / 30
check("eyes closed under 7% of the time even with a change every 1.5 s", closed_s / 30 < .07, f"{closed_s / 30:.1%}")
ph2 = 2.3; fr2 = [I.eyes_at(f / 30, ph2, 'dot') for f in range(0, 30 * 60)]
same = sum(a == b == 'closed' for a, b in zip(fr, fr2)); check("two characters blink apart", same <= 3, f"{same} shared closed frames")
b1 = [I.breath(f / 30, ph)[0] for f in range(300)]; b2 = [I.breath(f / 30, ph2)[0] for f in range(300)]
check("breath out of step", abs(np.corrcoef(b1, b2)[0, 1]) < .9)
check("breath small", max(b1) <= 3.3 and min(b1) >= -.01 and all(-.012 <= I.breath(f / 30, ph)[1] <= 0 for f in range(300)))
w = [I.weight(f / 30, ph) for f in range(30 * 30)]
check("weight shift small", max(abs(a) for a, _ in w) < 3.6 and max(abs(b) for _, b in w) < 1.5)
check("weight shift smooth", max(abs(w[i + 1][0] - w[i][0]) for i in range(len(w) - 1)) < .5)
g = [I.glance(f / 30, ph) for f in range(30 * 60)]
check("glances rare", .05 < sum(x != 0 for x in g) / len(g) < .3, f"{sum(x != 0 for x in g) / len(g):.0%} of frames")
check("glance steps at most 1/3 per frame", max(abs(g[i + 1] - g[i]) for i in range(len(g) - 1)) <= .9 / 2.4 + 1e-6)

look = kit.make_look(dict(outfit='suit'))


def draw(**kw):
    s = skia.Surface(400, 600); c = s.getCanvas(); c.clear(skia.ColorWHITE); kit.draw_char(c, 200, 560, 1.0, look, face=.3, clock=1.0, **kw)
    return s.makeImageSnapshot().toarray()


a, b = draw(), draw(shift=3.0)
check("shift keeps the shoes in place", np.array_equal(a[546:, :], b[546:, :]))
check("shift moves the body", not np.array_equal(a[200:400, :], b[200:400, :]))
check("glance=0 and shift=0 draw as before", np.array_equal(a, draw(glance=0.0, shift=0.0)))
check("glance moves the pupils", not np.array_equal(a, draw(glance=.8)))
print(f"\n{sum(ok)}/{len(ok)} passed"); sys.exit(0 if all(ok) else 1)
