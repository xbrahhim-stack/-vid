"""Hands and gestures (engine/hands.py). Run: python3 -m tests.test_hands
1. every arm pose picks a sensible hand (pointing finger, open palm, fist, thumb, 1-5 fingers); things held keep the round hand
2. every new gesture pose draws in every turn of the head without errors, and looks different from the round hand
3. talking hands: a new gesture every 1-2 s, never the same twice, smooth (no jump between frames), the same every run"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, skia
from engine import hands as HD, kit

ok = []


def check(name, cond, info=""):
    ok.append(bool(cond)); print(("PASS " if cond else "FAIL ") + name + (f"  [{info}]" if info else ""))


check("point -> pointing finger", HD.hand_of('point') == 'point')
check("present / wave -> open hands", HD.hand_of('present') == 'open' and HD.hand_of('wave') == 'up')
check("down / hold -> round hand", HD.hand_of('down') == 'ball' and HD.hand_of('hold') == 'ball')
check("blend picks the nearer pose", HD.hand_of(('down', 'point', .3)) == 'ball' and HD.hand_of(('lerp', 'down', 'point', .7)) == 'point')
check("count3 -> three fingers", HD.hand_of('count3') == 'count3')
new = ['thumbs_up', 'stop', 'palms', 'idea', 'fist_pump', 'talk'] + [f'count{n}' for n in range(1, 6)]
check("new poses registered", all(p in kit.POSES for p in new))
look = kit.make_look(dict(outfit='suit'))


def draw(arms, face=.3, lk=look):
    s = skia.Surface(500, 700); c = s.getCanvas(); c.clear(skia.ColorWHITE); kit.draw_char(c, 250, 650, 1.0, lk, arms=arms, face=face, clock=1.0)
    return s.makeImageSnapshot().toarray()


errs = []
for p in new + ['point', 'present', 'wave', 'shrug', 'celebrate', 'think']:
    for f in (-.7, 0, .7):
        try: draw(kit.POSES[p], f)
        except Exception as e: errs.append(f"{p}/{f}: {e!r}")
check("all gesture poses draw at every head turn", not errs, "; ".join(errs[:3]))
base = draw(('down', 'point'))
os.environ["TS_HANDS"] = "0"; HD.LIVE = False; old = draw(('down', 'point')); HD.LIVE = True; del os.environ["TS_HANDS"]
check("pointing hand differs from the round one", not np.array_equal(base, old))
c1, c3 = draw(kit.POSES['count1']), draw(kit.POSES['count3'])
check("one finger and three fingers look different", not np.array_equal(c1, c3))
held = draw(('down', 'point'), lk=dict(look, item='phone')); HD.LIVE = False; held_old = draw(('down', 'point'), lk=dict(look, item='phone')); HD.LIVE = True
check("a hand holding an item stays round", np.array_equal(held, held_old))

seq = [HD.talk_arms(f / 30, 1.7, 'explain', 0.0) for f in range(30 * 12)]
hand = lambda a: kit._arm(a)[1]
jumps = [math.dist(hand(seq[i][0]), hand(seq[i + 1][0])) for i in range(len(seq) - 1)]
check("talking hands move smoothly", max(jumps) < 30, f"max {max(jumps):.1f} px/frame")
keys = HD._keys(1700, 'explain', 20); gaps = np.diff([k for k, _ in keys])
check("a new gesture every 1-1.9 s", all(1.0 <= g <= 1.9 for g in gaps), f"{len(keys)} gestures / 20 s")
check("never the same gesture twice in a row", all(keys[i][1] != keys[i + 1][1] for i in range(len(keys) - 1)))
check("talking hands deterministic", seq == [HD.talk_arms(f / 30, 1.7, 'explain', 0.0) for f in range(30 * 12)])
other = [HD.talk_arms(f / 30, 2.9, 'explain', 0.0) for f in range(30 * 12)]
check("two characters gesture apart", sum(a == b for a, b in zip(seq, other)) < len(seq) * .7)
print(f"\n{sum(ok)}/{len(ok)} passed"); sys.exit(0 if all(ok) else 1)
