"""Prison-break kit (engine/prison.py + the dig / fake_head / make_raft / paddle recipes + sneak / crawl / climb). Run: python3 -m tests.test_prison
1. the new places draw (every option) and tell where the searchlight is; the old prison set is unchanged
2. overlays: the searchlight sweeps, the dummy head falls on its word and lands on the floor, bars sit in front, the guard's beam
3. the new recipes and moves draw at every phase; the crawl puts hands and knees on the floor
4. sounds, the inmate role, the map places, and the draft"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, skia
from engine import prison as PB, work as WK, kit, kit_pro as PRO, hands as HD, draft as D
from engine.sets import SETS

ok = []


def check(name, cond, info=""):
    ok.append(bool(cond)); print(("PASS " if cond else "FAIL ") + name + (f"  [{info}]" if info else ""))


def canvas(w=1920, h=1080):
    s = skia.Surface(w, h); c = s.getCanvas(); c.clear(skia.ColorWHITE); return s, c


# 1. places
errs = []; infos = {}
for name, opts in (("cell", [{}, {"vent": "hole"}, {"vent": "cardboard"}, {"vent": "none"}]), ("catwalk", [{}]), ("alcatraz", [{}, {"view": "shore"}, {"time": "day"}])):
    for o in opts:
        try: s, c = canvas(); infos[(name, str(o))] = SETS[name](c, dict(o))
        except Exception as e: errs.append(f"{name}{o}: {e!r}")
check("the new places draw with every option", not errs, "; ".join(errs[:2]))
check("places are registered with a floor", all(n in SETS for n in ("cell", "catwalk", "alcatraz")) and all(i.get("floor") for i in infos.values()))
check("the island knows where its beacon is", "beacon" in infos[("alcatraz", "{}")] and "beacon" in infos[("alcatraz", str({"view": "shore"}))])


def snap(fn):
    s, c = canvas(); fn(c); return s.makeImageSnapshot().toarray()


v1 = snap(lambda c: SETS["cell"](c, {})); v2 = snap(lambda c: SETS["cell"](c, {"vent": "hole"}))
check("the vent option changes the wall", not np.array_equal(v1, v2))


# 2. overlays
class FakeShot:
    def __init__(self, spec, t0=0.0, t1=6.0):
        self.spec = spec; self.t0, self.t1 = t0, t1; self.info = {"beacon": (1600, 200)}; self.events = []
        self.cast = {"frank": kit.make_look(dict(role="inmate", hair_col="#8A5A2A"))}
    def cue(self, at, default=0.0):
        return float(at[1:]) if isinstance(at, str) and at.startswith("+") else default
    def vmap(self, x): return x


sh = FakeShot({"searchlight": True})
a = snap(lambda c: (c.clear(skia.ColorBLACK), PB.draw_pre(sh, c, .5))); b = snap(lambda c: (c.clear(skia.ColorBLACK), PB.draw_pre(sh, c, 3.0)))
check("the searchlight sweeps", not np.array_equal(a, b) and a[:, :, :3].max() > 100)
sh = FakeShot({"dummy": [{"x": 470, "y": 700, "who": "frank", "fall_at": "+3"}]}); PB.setup(sh)
before = snap(lambda c: PB.draw_pre(sh, c, 2.0)); mid = snap(lambda c: PB.draw_pre(sh, c, 3.3)); after = snap(lambda c: PB.draw_pre(sh, c, 5.5)); later = snap(lambda c: PB.draw_pre(sh, c, 5.9))
check("the dummy head falls on its word", not np.array_equal(before, mid) and not np.array_equal(mid, after))
check("the fall has its sounds", [n for n, _ in sh.events] == ["boing", "fall_thud"] and abs(sh.events[0][1] - 3.0) < 1e-6)
ys = np.where((after[:, :, :3] < 250).any(axis=2))[0]
check("the head comes to rest on the floor (it stops moving)", (np.abs(after.astype(int) - later.astype(int)) > 40).sum() < 300 and ys.max() > 880, f"lowest {ys.max()}")
bars = snap(lambda c: PB.draw_post(FakeShot({"bars": True}), c, 0))
check("bars draw in front", (bars[:, :, :3] < 80).all(axis=2).mean() > .1)
lk = kit.make_look(dict(role="guard"))
arms, lk2 = PB.beam_setup(('down', 'down'), -.6, lk)
check("the guard points the torch with the arm on the side he faces", arms[0] == 'point' and lk2.get('item_l') == 'flashlight')
arms, lk3 = PB.beam_setup(('down', 'down'), .6, lk)
check("... and the other arm when facing the other way", arms[1] == 'point' and lk3.get('item') == 'flashlight' and lk3.get('item_l') != 'flashlight')
bm = snap(lambda c: PB.draw_beam(c, 960, 1000, 1.0, lk2, -.6, 1.0, True))
check("the beam lights the side he faces", bm[:, :900].min() < bm[:, 1000:].min() or bm[:, :900].mean() < bm[:, 1000:].mean())

# 3. recipes and moves
look = kit.make_look(dict(role="inmate"))
errs = []
for name in ("dig", "fake_head", "make_raft", "paddle"):
    for kw in (dict(), dict(fail=True), dict(hide=True), dict(opts=dict(raft=False, phase=.7)), dict(opts=dict(raft_w=800, skin="#C08A60", hair="#AA3322"))):
        for t in (0, .3, .9, 1.7, 2.6, 3.4, 3.9, 5.0, 5.9):
            try:
                job = WK.Job(name, 0.0, 6.0, 3.6, **kw); arms, emo, paint = WK.frame(job, t, 1.0)
                s, c = canvas(800, 800); WK.draw_back(c, 400, 760, 1.0, look, paint, t)
                kit.draw_char(c, 400, 760, 1.0, look, arms=arms, face=.4, bob=getattr(paint, 'bob', 0.0), clock=t)
                WK.draw_front(c, 400, 760, 1.0, look, paint, t, arms, HD.draw)
            except Exception as e: errs.append(f"{name}/{kw}/{t}: {e!r}")
check("dig / fake_head / make_raft / paddle draw (ok, fail, hide, options)", not errs, "; ".join(errs[:2]))
check("paddle never ends (no result)", WK.Job("paddle", 0, 6).phase(5.9)[0] == 'loop' and WK.Job("paddle", 0, 6).sfx() == [])
check("hiding the hole is its own result", WK.Job("dig", 0, 6, 3, hide=True).sfx()[0][0] == "paper")
check("the fake head copies the maker's look by default, or 'work' skin/hair", WK.Job("fake_head", 0, 6, 3, opts={"hair": "#AA3322"}).opts["hair"] == "#AA3322")
errs = []
for pose in ("sneak", "crawl", "climb"):
    for f in (-.7, .7):
        for t in (0, .4, 1.3):
            try:
                r = dict(PRO.ACTIONS[pose](t, f)); arms = r.pop('arms'); legs = r.pop('legs', None); bob = r.pop('bob', 0); sq = r.pop('squash', 0)
                s, c = canvas(800, 800); kit.draw_char(c, 400, 700, 1.0, look, face=f, arms=arms, legs=legs, bob=bob, squash=sq, **r)
            except Exception as e: errs.append(f"{pose}/{f}/{t}: {e!r}")
check("sneak / crawl / climb draw", not errs, "; ".join(errs[:2]))
r = dict(PRO.A_crawl(1.0, -1)); arms = r.pop('arms'); legs = r.pop('legs'); r.pop('bob'); r.pop('squash')
im = snap(lambda c: kit.draw_char(c, 960, 900, 1.0, look, face=-1, arms=arms, legs=legs, **r))
ys = np.where((im[:, :, :3] < 200).any(axis=2))[0]
check("crawl: hands and knees on the floor", abs(ys.max() - 900) < 40, f"lowest {ys.max()}")
check("crawl is drawn side-on", "crawl" in PRO.PROFILE)

# 4. sounds, role, map, draft
from engine import audio
check("new sounds", all(n in audio.SFX for n in ("scrape", "pump", "hiss", "foghorn")) and all(len(audio.SFX[n]()) > 1000 for n in ("scrape", "pump", "hiss", "foghorn")))
from engine import audio_extra as AX
check("ambience for the new places", AX.ambience_for({"set": "alcatraz"}, "night", "wide") == ["waves", "wind"] and AX.ambience_for({"set": "cell"}, "night", "wide") == ["hall"])
check("inmate role", kit.make_look(dict(role="inmate")).get("color") == "#7F9CC6")
from engine import geo
names = [c["en"] for c in geo._CITY_LIST] if hasattr(geo, "_CITY_LIST") else []
check("Alcatraz and Angel Island on the map", "Alcatraz" in names and "Angel Island" in names)
F = D.find_work
check("draft: يحفرون -> dig", (F("فصاروا يحفرون ليالي طويلة") or {}).get("recipe") == "dig")
check("draft: سووا رؤوس -> fake_head, سووا طوف -> make_raft", (F("سووا رؤوس تشبه وجوههم") or {}).get("recipe") == "fake_head" and (F("سووا من المعاطف طوف") or {}).get("recipe") == "make_raft")
check("draft: dig shot is at night, in the cell, without the set's own vent", D.WORK_SHOT["dig"]["vent"] == "none" and WK.SETS_FOR["dig"] == "cell")

print(f"\n{sum(ok)}/{len(ok)} passed")
sys.exit(0 if all(ok) else 1)
