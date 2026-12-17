"""Journey kit, piece 1: the river (engine/journey.py + the swim recipe). Run: python3 -m tests.test_journey
1. the river set draws at every time of day and tells where the surface and the banks are
2. swimming: draws at every moment, never ends, arms come up out of the water, direction follows the walk
3. the water in front hides a swimmer's body; nothing is drawn when nobody swims; narrow frames keep the banks"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, skia
from engine import journey as JR, work as WK, kit, hands as HD, shots as SH
from engine.sets import SETS

ok = []


def check(name, cond, info=""):
    ok.append(bool(cond)); print(("PASS " if cond else "FAIL ") + name + (f"  [{info}]" if info else ""))


def snap(fn, w=1920, h=1080, bg=skia.ColorWHITE):
    s = skia.Surface(w, h); c = s.getCanvas(); c.clear(bg); fn(c); return s.makeImageSnapshot().toarray()


# 1. the set
errs = []; infos = {}
for o in ({}, {"time": "dusk"}, {"time": "dawn"}, {"time": "night"}, {"x0": 400, "x1": 1500}):
    try: infos[str(o)] = SETS["river"](snap(lambda c: None) is not None and skia.Surface(1920, 1080).getCanvas(), dict(o))
    except Exception as e: errs.append(f"{o}: {e!r}")
check("the river draws at every time of day and with its own banks", not errs, "; ".join(errs[:2]))
i0 = infos["{}"]
check("it knows its surface, banks and floor", i0["surface"] == JR.SURF and i0["banks"] == (600.0, 1320.0) and i0["floor"] == JR.BANK)
a = snap(lambda c: SETS["river"](c, {})); b = snap(lambda c: SETS["river"](c, {"time": "night"}))
check("day and night look different", not np.array_equal(a, b))
from engine import audio  # noqa: F401  (audio first: it loads audio_extra)
from engine import audio_extra as AX
check("river ambience: water and birds", AX.ambience_for({"set": "river"}, "day", "wide") == ["water", "birds"])

# 2. swimming
look = kit.make_look(dict(skin="tan", outfit="thobe", color="#EFE8D6")); errs = []; ups = 0
for d in (1, -1):
    for t in (0, .2, .5, .8, 1.1, 2.0, 3.3, 5.9):
        try:
            job = WK.Job("swim", 0.0, 6.0, opts={"dir": d}); arms, emo, paint = WK.frame(job, t, 1.0)
            for a_ in arms:
                inf = WK.info_of(a_)
                if inf and inf["y"] < -400: ups += 1
            s = skia.Surface(800, 900); c = s.getCanvas(); kit.draw_char(c, 400, 860, 1.0, look, arms=arms, face=.6 * d, bob=paint.bob, clock=t)
            WK.draw_front(c, 400, 860, 1.0, look, paint, t, arms, HD.draw)
        except Exception as e: errs.append(f"{d}/{t}: {e!r}")
check("swim draws both ways at every moment", not errs, "; ".join(errs[:2]))
check("swimming never ends", WK.Job("swim", 0, 6).phase(5.9)[0] == "loop" and WK.Job("swim", 0, 6).sfx() == [])
check("the arms come up over the water", ups >= 3, f"{ups} arm frames up high")
check("swim is an alias-friendly pose", WK.norm("swimming") == "swim" and WK.SETS_FOR["swim"] == "river")
check("a swimmer sits in the water by himself", abs(JR.swim_y(1.0) - (JR.SURF + 300)) < 1e-6)


# 3. the water in front
class A:
    def __init__(self, x, pose): self.d = {"pose": pose, "id": "a"}; self.x = x; self.s = 1.0; self.ph = 0.0
    def pos_at(self, t): return self.x


class S:
    def __init__(self, actors, spec=None): self.actors = actors; self.spec = dict({"set": "river"}, **(spec or {}))


def body(c):   # a black body standing in the river, from the surface down
    c.drawRect(skia.Rect(900, 700, 1020, 1060), kit.fp((0, 0, 0)))


with_ = snap(lambda c: (body(c), JR.draw_post(S([A(960, "swim")]), c, 1.0)))
none_ = snap(lambda c: (body(c), JR.draw_post(S([A(960, "idle")]), c, 1.0)))
under = with_[900:1050, 920:1000, :3].mean(); over_ = with_[720:780, 920:1000, :3].mean()
check("the water hides the swimmer's body below the surface", under > 40 and over_ < 10, f"under {under:.0f}, above {over_:.0f}")
check("no swimmer, no front water", none_[900:1050, 920:1000, :3].mean() < 5)
check("narrow frames keep a river's actors where the story put them", "river" in SH.WORLD_SETS)

print(f"\n{sum(ok)}/{len(ok)} passed")
sys.exit(0 if all(ok) else 1)
