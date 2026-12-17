"""Epic kit (engine/epic.py): riders, armies, flags, inserts, the night search, the reunion, the year counter, the series' cast.
Run: python3 -m tests.test_epic"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, skia
from engine import epic as EP, kit
from engine import audio  # noqa: F401

ok = []


def check(name, cond, info=""):
    ok.append(bool(cond)); print(("PASS " if cond else "FAIL ") + name + (f"  [{info}]" if info else ""))


def snap(fn, bg=skia.ColorWHITE):
    s = skia.Surface(1920, 1080); c = s.getCanvas(); c.clear(bg); fn(c); return s.makeImageSnapshot().toarray()


class TL:
    def __init__(self, story=None, shots=()): self.story = story or {}; self.shots = list(shots)


class FS:
    """A stand-in shot: enough for epic's hooks."""
    def __init__(self, spec, t0=0.0, t1=6.0, story=None, actors=(), cast=None):
        self.spec = spec; self.t0, self.t1 = t0, t1; self.events = []; self.tl = TL(story); self.actors = list(actors); self.cast = cast or {}; self.vz = 1.0; self.kind = "wide"
    def cue(self, at, default=0.0):
        if at is None: return self.t0 + default * (self.t1 - self.t0)
        return self.t0 + (self.t1 - self.t0) * at if isinstance(at, (int, float)) and at <= 1 else self.t0 + float(at)
    def vmap(self, x): return x


# factions and banners (point 5)
check("factions: abbasid black, umayyad white", EP.banner_color("abbasid") == "#141416" and EP.banner_color("الأمويون") == "#F7F4EA" and EP.banner_color("#123456") == "#123456")
try: EP.faction("martians"); bad = False
except ValueError as e: bad = "Factions:" in str(e)
check("an unknown faction is a clear error", bad)
from engine import journey as JR
a = snap(lambda c: JR.set_walled_city(c, {"banner": "abbasid"})); b = snap(lambda c: JR.set_walled_city(c, {"banner": "umayyad"}))
check("a walled city flies a faction's banner", not np.array_equal(a, b))
f0 = snap(lambda c: EP.draw_flag(c, {"faction": "abbasid", "_raise": 1.0}, .5, FS({}))); f1 = snap(lambda c: EP.draw_flag(c, {"faction": "abbasid", "_raise": 1.0}, 4.0, FS({})))
def top_dark(im): ys = np.where((im[:, :, :3] < 60).all(axis=2).sum(axis=1) > 150)[0]; return ys.min() if len(ys) else 9999   # the black cloth
check("a big flag is raised up its pole (raise_at)", top_dark(f1) < top_dark(f0) - 100, f"{top_dark(f0)} -> {top_dark(f1)}")

# riders (point 2)
rf = EP.rider_frame({}, 1.0, 0.0, True, .3, 1.0); rs = EP.rider_frame({}, 1.0, 0.0, False, -.3, 1.0)
check("moving -> gallop, still -> stand; a rider is seen from the side", rf["gait"] == "gallop" and rs["gait"] == "stand" and rf["face"] == 1.0 and rs["face"] == -1.0)
check("the rider sits on the saddle (his hips at the horse's back)", abs((rs["dy"] - EP.RIDER_SEAT) - (-(154 + 50) * rs["hs"] - rs["hb"])) < 1e-6)
look = kit.make_look({"role": "abd_rahman_young"})
def ride_img(t, moving):
    def fn(c):
        r = EP.rider_frame({}, t, 0.0, moving, 1, 1.0); EP.draw_ride_back(c, {}, r, 900, 1000, t, 0.0)
        kit.draw_char(c, 900, 1000 + r["dy"], 1.0, look, face=r["face"], arms=('hold', 'hold'), legs=r["legs"], hipdrop=r["hipdrop"], bob=r["bob"]); EP.draw_reins(c, r, 900, 1000, 1.0)
    return snap(fn)
g1, g2 = ride_img(.10, True), ride_img(.22, True)
check("a galloping horse moves (legs, dust)", not np.array_equal(g1, g2))
ys = np.where((g1[:, :, :3] < 100).all(axis=2).any(axis=1))[0]
check("horse and rider stand on the ground and fit the frame", ys.max() > 960 and ys.min() > 0, f"{ys.min()}..{ys.max()}")
sh = FS({"chars": [{"id": "a", "ride": True, "walk": [200, 1700]}]})
EP.setup(sh); check("a galloping rider brings hooves", sum(1 for e in sh.events if e[0] == "hooves") >= 3)

# armies (point 3)
sh = FS({"battle": {"left": {"faction": "umayyad"}, "right": "fihri", "charge_at": .2, "clash_at": .6}}); EP.setup(sh); B = sh.battle
names = {e[0] for e in sh.events}
check("a battle has drums, a horn, hooves, clashes and a cheer", {"drum", "horn", "hooves", "clash", "sword", "cheer"} <= names)
x0 = B._x(B.sides[0], 0, 8, 1, 0.5)[0]; x1 = B._x(B.sides[0], 0, 8, 1, 3.5)[0]; xr = B._x(B.sides[1], 0, 8, 1, 3.5)[0]
check("the armies charge to the middle and meet", x0 < x1 < 960 < xr and xr - x1 < 140, f"{x0:.0f} -> {x1:.0f} | {xr:.0f}")
im0 = snap(lambda c: (B.draw(c, .5), B.draw(c, .5, True))); im1 = snap(lambda c: (B.draw(c, 4.0), B.draw(c, 4.0, True)))
check("both armies draw, with banners, and change through the battle", (im0[:, :, :3] < 60).all(axis=2).sum() > 2000 and not np.array_equal(im0, im1))

# inserts (point 6)
cast = {"abd": look}
for typ, extra in (("poster", {"who": "abd", "name": "عبد الرحمن"}), ("letter", {}), ("ring", {}), ("counter", {"rows": [{"n": 2000, "label": "فارس", "icon": "rider"}, {"n": 3000, "label": "راجل"}]})):
    sh = FS({"insert": dict(type=typ, **extra)}, cast=cast); EP.setup(sh); i = sh.inserts[0]
    a1 = snap(lambda c: EP.draw_insert(c, i, .8, sh)); a2 = snap(lambda c: EP.draw_insert(c, i, 2.0, sh)); a3 = snap(lambda c: EP.draw_insert(c, i, 4.5, sh))
    check(f"insert {typ}: appears and animates, with a sound", np.array_equal(a1, snap(lambda c: None)) is False and not np.array_equal(a1, a3) and len(sh.events) >= 1)
sh = FS({"insert": {"type": "letter", "seal_at": 3.0}}); EP.setup(sh)
check("the letter's seal lands at seal_at (thud)", ("thud", 3.0) in sh.events)

# night search (point 7)
sh = FS({"search": {"torches": 3}}); EP.setup(sh)
p1 = EP.search_torches(sh, sh.search, 1.0); p2 = EP.search_torches(sh, sh.search, 4.0)
check("the torch-bearers cross the frame", len(p1) == 3 and p2[0][0] > p1[0][0] + 300)
d0 = snap(lambda c: EP.search_dark(c, sh, sh.search, 3.0))
tx, ty = map(int, EP.torch_xy(p2[0][0], p2[0][1], 1, .78)); fx, fy = map(int, EP.torch_xy(*EP.search_torches(sh, sh.search, 3.0)[0][:2], 1, .78))
check("it is dark, except round the torches", d0[60, 960, :3].mean() < 140 and (0 <= fx < 1920 and d0[max(0, fy), fx, :3].mean() > d0[60, 960, :3].mean() + 40), f"{d0[60, 960, :3].mean():.0f} vs {d0[max(0, fy), min(1919, max(0, fx)), :3].mean():.0f}")

# the reunion
class A_:
    def __init__(self, i, x): self.d = {"id": i}; self.x = x; self.s = 1.0; self.ov = None
pa, pb = A_("emir", 400), A_("son", 1500); sh = FS({"meet": {"a": "emir", "b": "son", "at": 3.0}}, actors=[pa, pb]); EP.setup(sh)
EP.meet_ov(sh, sh.meet, 1.5); mid = (pa.ov["x"], pb.ov["x"], pa.ov["walking"])
EP.meet_ov(sh, sh.meet, 3.5)
check("meet: they walk to each other, then hug", mid[2] and 400 < mid[0] < mid[1] < 1500 and str(pa.ov.get("pose")).startswith("embrace") and str(pb.ov.get("pose")).startswith("embrace") and pb.ov["x"] - pa.ov["x"] < 260)

# year counter (point 9)
class TL2(TL):
    def __init__(self):
        super().__init__({"years": [{"at": "0s", "year": 750, "label": "سقوط دمشق"}, {"at": "5s", "year": 756}]}, [dict(f0=0, f1=300, sents=[0], spec={}), dict(f0=300, f1=600, sents=[1], spec={"year": 788})])
tl = TL2(); ys = EP.year_spans(tl)
check("years: story list + a shot's year, in time order", [y[1] for y in ys] == [750, 756, 788])
sh = FS({}); sh.tl = tl
y1 = snap(lambda c: EP.draw_years(sh, c, 1.0)); y2 = snap(lambda c: EP.draw_years(sh, c, 5.3)); y3 = snap(lambda c: EP.draw_years(sh, c, 7.0))
check("the counter shows and rolls to the new year", not np.array_equal(y1, y2) and not np.array_equal(y2, y3) and (y1[30:120, 20:300, :3] < 40).all(axis=2).sum() > 500)
sh2 = FS({}, t0=4.0, t1=6.0); sh2.tl = tl; EP.year_events(tl, sh2)
check("a tick when the year changes inside a shot", ("tick", 5.0) in sh2.events)

# the series' cast (point 4)
errs = []
for r in list(EP.EPIC_ROLES) + list(EP.EPIC_ROLES_AR):
    try: kit.make_look({"role": r})
    except Exception as e: errs.append(f"{r}: {e!r}")
check("every series role (English and Arabic) makes a look", not errs, "; ".join(errs[:2]))
young, old = kit.make_look({"role": "abd_rahman_young"}), kit.make_look({"role": "abd_rahman_old"})
check("Abd al-Rahman young vs old: both in white, the old one grey and lined", all(int(x["color"][1:3], 16) > 0xE0 for x in (young, old)) and old.get("wrinkles") and old.get("hair_col") != young.get("hair_col"))
check("the son as a child is small", kit.make_look({"role": "son_child"}).get("h", 1) < .7)

print(f"\n{sum(ok)}/{len(ok)} passed")
sys.exit(0 if all(ok) else 1)
