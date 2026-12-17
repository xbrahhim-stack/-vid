"""Epic kit part 2 (engine/epic2.py): embrace, duel, pursuit, pledge, veil (silhouette / blackout), sea crossing, new moods and grade.
Run: python3 -m tests.test_epic2"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, skia
from engine import audio  # noqa: F401
from engine import epic as EP, epic2 as E2, kit, atmos
from engine.sets import SETS

ok = []


def check(name, cond, info=""):
    ok.append(bool(cond)); print(("PASS " if cond else "FAIL ") + name + (f"  [{info}]" if info else ""))


def snap(fn, bg=skia.ColorWHITE):
    s = skia.Surface(1920, 1080); c = s.getCanvas(); c.clear(bg); fn(c); return s.makeImageSnapshot().toarray()


class TL: story = {}; shots = []


class A_:
    def __init__(self, i, x, role="abd_rahman"): self.d = {"id": i}; self.x = x; self.y = 1010; self.s = 1.0; self.ov = None; self.look = kit.make_look({"role": role})


class FS:
    def __init__(self, spec, actors=(), t0=0.0, t1=6.0):
        self.spec = spec; self.t0, self.t1 = t0, t1; self.events = []; self.tl = TL(); self.actors = list(actors); self.cast = {}; self.vz = 1.0; self.kind = "wide"; self.info = {"floor": 1010}; self.cam = {}
    def cue(self, at, default=0.0):
        if at is None: return self.t0 + default * (self.t1 - self.t0)
        return self.t0 + (self.t1 - self.t0) * at if isinstance(at, (int, float)) and at <= 1 else self.t0 + float(at)
    def vmap(self, x): return x


# 1. embrace
f, s = A_("emir", 400), A_("sul", 1500, "son_child"); sh = FS({"meet": {"a": "emir", "b": "sul", "at": 3.0}}, [s, f]); EP.setup(sh)
EP.meet_ov(sh, sh.meet, 4.0)
check("they end close together in an embrace", abs(f.ov["x"] - s.ov["x"]) < 160 and f.ov["pose"].startswith("embrace") and s.ov["pose"].startswith("embrace"), f"{f.ov['x']:.0f} {s.ov['x']:.0f}")
check("the child is lifted into the arms, the father drawn in front", s.ov.get("y", s.y) < s.y - 60 and sh.actors[-1] is f)
b1, b2 = A_("a", 700), A_("b", 1200); sh = FS({"meet": {"a": "a", "b": "b", "at": 2.0}}, [b1, b2]); EP.setup(sh); EP.meet_ov(sh, sh.meet, 3.0)
check("two grown men embrace without a lift", "y" not in b2.ov and b1.ov["pose"] == "embrace_l" and b2.ov["pose"] == "embrace_r")
im = snap(lambda c: kit.draw_char(c, 900, 1000, 1.0, f.look, face=.5, arms=kit.POSES["embrace_l"]))
check("the embrace arms draw", (im[:, :, :3] < 80).all(axis=2).sum() > 1000)

# 2. duel
a, b = A_("abd", 760, "abd_rahman_young"), A_("sol", 1160, "abbasid_soldier"); sh = FS({"duel": {"a": "abd", "b": "sol", "at": 0.1, "until": 0.75, "winner": "a"}}, [a, b]); EP.setup(sh)
check("a duel rings: clashes all through, a fall and a cheer at the end", sum(1 for e in sh.events if e[0] in ("clash", "sword")) >= 4 and any(e[0] == "fall_thud" for e in sh.events))
E2.duel_ov(sh, sh.duel, 1.2); arm_a1 = a.ov["arms"]; xa1 = a.ov["x"]; E2.duel_ov(sh, sh.duel, 2.3)
check("they trade blows: arms and footing change, swords in the hand toward the enemy", arm_a1 != a.ov["arms"] and a.ov["look"]["item"] == "sword" and b.ov["look"]["item_l"] == "sword")
E2.duel_ov(sh, sh.duel, 5.0)
check("the loser falls, the winner raises his arms", b.ov["pose"] == "fall" and a.ov["pose"] == "celebrate")
sp1 = snap(lambda c: E2.duel_sparks(c, sh, sh.duel, sh.duel["_t"] + .9 * .4), bg=skia.ColorBLACK)
check("sparks fly when the blades meet", (sp1[:, :, :3].max(axis=2) > 120).sum() > 50)

# 3. pursuit
h = A_("abd", 1100, "abd_rahman_young"); sh = FS({"pursuit": {"hero": "abd", "riders": 3}}, [h]); EP.setup(sh)
E2.pursuit_ov(sh, sh.pursuit, 1.0)
check("the hero gallops (walking, facing ahead), the camera pulls back", h.ov["walking"] and h.ov["face"] == 1.0 and sh.cam.get("zoom", [1])[0] < 1)
r1 = snap(lambda c: (E2.pursuit_pre(c, sh, sh.pursuit, 1.0), E2.pursuit_riders(c, sh, sh.pursuit, 1.0))); r2 = snap(lambda c: (E2.pursuit_pre(c, sh, sh.pursuit, 1.4), E2.pursuit_riders(c, sh, sh.pursuit, 1.4)))
xs = np.where((r1[:, :, :3] < 60).all(axis=2))[1]
check("riders chase behind him and the ground runs past", len(xs) and xs.mean() < h.ov["x"] and not np.array_equal(r1, r2))

# 4. pledge
sh = FS({"pledge": {"at": 2.0}}); EP.setup(sh)
p0 = snap(lambda c: E2.pledge_draw(c, sh, sh.pledge, 1.0)); p1 = snap(lambda c: E2.pledge_draw(c, sh, sh.pledge, 4.5))
def top(im): ys = np.where((im[:, :, :3] < 120).all(axis=2).any(axis=1))[0]; return ys.min()
check("the seated crowd raises its hands at the cue", top(p1) < top(p0) - 20 and ("cheer", 2.2) in sh.events, f"{top(p0)} -> {top(p1)}")

# 5. veil
sh = FS({"veil": {"type": "silhouette"}}); EP.setup(sh)
check("silhouette mode is on for the shot", EP.silhouette(sh))
lay = snap(lambda c: (c.saveLayer(None, E2.silhouette_paint()), kit.draw_char(c, 900, 1000, 1.0, f.look), c.restore()))
px = lay[(lay[:, :, :3] < 250).any(axis=2)][:, :3]
check("actors become one dark shape", len(px) > 1000 and np.median(px) < 40)
sh = FS({"veil": {"type": "blackout", "at": 2.0, "dur": 2.0, "text": "ولم يره بعد ذلك"}}); EP.setup(sh)
k0 = snap(lambda c: E2.blackout(sh, c, 1.0)); k1 = snap(lambda c: E2.blackout(sh, c, 3.0)); k2 = snap(lambda c: E2.blackout(sh, c, 4.5))
check("blackout: nothing, then black with the line, then gone", k0.mean() > 250 and k1[:, :, :3].mean() < 30 and k2.mean() > 250)

# 6. the sea crossing
errs = []
for tm in ("day", "dawn", "dusk", "night", "storm"):
    try: SETS["open_sea"](skia.Surface(1920, 1080).getCanvas(), {"time": tm})
    except Exception as e: errs.append(f"{tm}: {e!r}")
check("the open sea draws at every time, storm included", not errs, "; ".join(errs))
v = {"storm": True}; sh = FS({"voyage": v, "set": "open_sea"}, [A_("abd", 960)]); EP.setup(sh)
check("a storm brings thunder", any(e[0] == "thunder" for e in sh.events))
E2.voyage_ov(sh, sh.voyage, 1.0); y1 = sh.actors[0].ov["y"]; E2.voyage_ov(sh, sh.voyage, 2.4); y2 = sh.actors[0].ov["y"]
check("people on deck rock with the boat", abs(y1 - y2) > 2 and abs(y1 - (E2.voyage_y(v, 1.0)[0] - 40 * E2._vs(v))) < 1)
w1 = snap(lambda c: E2.voyage_post(c, sh, sh.voyage, 1.0)); w2 = snap(lambda c: E2.voyage_post(c, sh, sh.voyage, 1.5))
check("the waves move", not np.array_equal(w1, w2))

# 7 / 8. grade and moods
buf = np.full((kit.OH, kit.OW, 4), 128, np.uint8); atmos.grade(buf, "chronicle", 3)
check("the chronicle grade warms the picture", buf[..., 0].mean() > buf[..., 2].mean() + 10)
for m in ("lament", "war"):
    x = audio.music_bed(8, m, [])
    check(f"music mood '{m}' plays", x.shape[0] > 8 * 48000 * .9 and np.abs(x).max() > .05)

# 9. the approach: black banners on the horizon, coming closer
sh = FS({"approach": {"faction": "abbasid", "riders": 6}}, []); EP.setup(sh)
check("the approach sounds a horn and hooves", any(e[0] == "horn" for e in sh.events) and sum(1 for e in sh.events if e[0] == "hooves") >= 2)
dark = lambda im: int(((im[:, :, :3].astype(int).sum(axis=2)) < 150).sum())
a0 = snap(lambda c: E2.approach_draw(c, sh, sh.approach, 0.3)); a1 = snap(lambda c: E2.approach_draw(c, sh, sh.approach, 5.8))
check("small on the horizon first, big and close at the end (black banners)", dark(a1) > dark(a0) * 3 and dark(a0) > 20, f"{dark(a0)} -> {dark(a1)}")

# 10. a city falls on the map: its flag flips to the new side
from engine import shots_geo31 as G31
pl = {"flag": "fihri", "capture": "umayyad", "ct": 2.0}
col = lambda t: G31.Dyn._city_flag(None, skia.Surface(400, 400).getCanvas(), pl, 200, 300, 1.0, t)
check("the city flag is al-Fihri's red before, Umayyad white after", col(1.0) == EP.banner_color("fihri") and col(3.5) == EP.banner_color("umayyad"))
fl0 = snap(lambda c: G31.Dyn._city_flag(None, c, pl, 300, 400, 1.0, 1.0)); fl1 = snap(lambda c: G31.Dyn._city_flag(None, c, pl, 300, 400, 1.0, 3.5))
check("the flag cloth really changes colour", int((fl0[:, :, :3].max(axis=2) - fl0[:, :, :3].min(axis=2) > 60).sum()) > 400 and int((fl1[:, :, :3].max(axis=2) - fl1[:, :, :3].min(axis=2) > 60).sum()) < 200)

print(f"\n{sum(ok)}/{len(ok)} passed")
sys.exit(0 if all(ok) else 1)
