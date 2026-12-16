"""Work recipes (engine/work.py). Run: python3 -m tests.test_work
1. timing: the result lands on its time, the steps squeeze into short shots, a default result when none is given
2. arms: reach() puts the hand exactly on the target in the character's own frame (with any body width)
3. every recipe draws, ok and fail, at every phase, at every head turn and body width, and the things on the table change
4. the draft finds the work in the narration (verb, or 'makes' + a noun), the fail words and the result word
5. off switch: TS_WORK=0 -> not a work pose (plain idle frames); old arm names unchanged"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, skia
from engine import work as WK, kit, hands as HD, draft as D

ok = []


def check(name, cond, info=""):
    ok.append(bool(cond)); print(("PASS " if cond else "FAIL ") + name + (f"  [{info}]" if info else ""))


# 1. timing
j = WK.Job("mix_chem", 10.0, 18.0, 14.0)
check("result lands on its time", abs(j.tr - 14.0) < 1e-6 and j.phase(14.2)[0] == 'res' and j.phase(13.9)[0] == 'loop')
j2 = WK.Job("cook", 0.0, 3.0, 1.6)
check("steps squeeze into a short shot", j2.k < 1 and j2.prep < 1.6 and j2.phase(1.0)[0] == 'prep')
j3 = WK.Job("fix", 0.0, 8.0)
check("default result inside the shot, after the steps", j3.prep < j3.tr < 8.0 - .4, f"tr={j3.tr:.2f}")
j4 = WK.Job("write", 0.0, 6.0, 99.0)
check("a late result is pulled inside the shot", j4.tr <= 5.5)
check("aliases", WK.norm("chem") == "mix_chem" and WK.norm("cooking") == "cook" and WK.is_work("repair"))
check("sounds: one result sound inside the shot", sum(1 for n, t in j.sfx() if n == "magic") == 1 and all(10 <= t < 18 for _, t in j.sfx()))
check("fail sound", WK.Job("mix_chem", 0, 6, 3, fail=True).sfx()[0][0] == "explosion")


# 2. arms land on the target
def hand_local(spec, side, bk):
    e, h, _ = kit._arm(spec); m = 1 if side < 0 else -1; return h[0] * m * bk, h[1]


errs = []
for bk in (1.0, 1.3, .8):
    for side in (-1, 1):
        for tx, ty in ((side * 150, -200), (0, -300), (side * 40, -360), (-side * 90, -180)):
            hx, hy = hand_local(WK.reach(side, tx, ty, bk), side, bk)
            if abs(hx - tx) > .01 or abs(hy - ty) > .01: errs.append((bk, side, tx, ty, hx, hy))
check("reach() puts the hand on the target", not errs, str(errs[:2]))
check("reach() hand shape", HD.hand_of(WK.reach(1, 100, -200, 1, 'thumb')) == 'thumb')
check("old arm names unchanged", kit._arm('down') == kit.ARM['down'] and kit._arm(('lerp', 'down', 'up', 0))[1] == kit.ARM['down'][1])

# 3. every recipe draws and changes
look = kit.make_look(dict(outfit='labcoat'))


def frame(name, t, fail=False, face=.3, lk=look, bk=1.0):
    job = WK.Job(name, 0.0, 6.0, 3.6, fail)
    arms, emo, paint = WK.frame(job, t, bk)
    s = skia.Surface(700, 760); c = s.getCanvas(); c.clear(skia.ColorWHITE)
    kit.draw_char(c, 350, 720, 1.0, lk, arms=arms, face=face, clock=t)
    WK.draw_front(c, 350, 720, 1.0, lk, paint, t, arms, HD.draw)
    return s.makeImageSnapshot().toarray(), emo


errs = []; diff = []
heavy = kit.make_look(dict(outfit='suit', build='heavy'))
for name in WK.RECIPES:
    imgs = []
    for fail in (False, True):
        for t in (0.0, .2, .9, 1.8, 2.6, 3.2, 3.7, 4.4, 5.9):
            for face, lk in ((.3, look), (-.7, heavy), (0, look)):
                try:
                    im, emo = frame(name, t, fail, face, lk)
                    if face == .3 and not fail: imgs.append(im)
                except Exception as e: errs.append(f"{name}/{t}/{fail}: {e!r}")
    if imgs and len({im[::7, ::7].tobytes() for im in imgs}) < len(imgs) - 1: diff.append(name)
check("every recipe draws (ok / fail, phases, head turns, builds)", not errs, "; ".join(errs[:2]))
check("the table changes over time in every recipe", not diff, str(diff))
check("emotions: focus while working, happy / shocked at the result",
      frame('mix_chem', 1.0)[1] == 'focus' and frame('mix_chem', 4.5)[1] == 'happy' and frame('mix_chem', 4.5, True)[1] == 'shocked')

# 4. the draft finds the work
F = D.find_work
check("verb: يطبخ -> cook", (F("وكان يطبخ لأهله كل يوم") or {}).get("recipe") == "cook")
check("'makes' + noun: يصنع مواد كيماوية -> mix_chem", (F("كان يصنع مواد كيماوية في معمله") or {}).get("recipe") == "mix_chem")
check("fix + result word", F("جلس يصلح الماكينة حتى اشتغلت") == dict(recipe="fix", fail=False, result_word="اشتغلت"))
check("fail word", (F("He was mixing chemicals when it exploded") or {}).get("fail") is True)
check("no false hit: مكتبة is not كتب", F("ثم انتقل إلى مكتبة المدينة") is None and F("the plan was simple") is None)

# 5. off switch
WK.LIVE = False; check("TS_WORK=0 -> not a work pose", not WK.is_work("mix_chem")); WK.LIVE = True

print(f"\n{sum(ok)}/{len(ok)} passed")
sys.exit(0 if all(ok) else 1)
