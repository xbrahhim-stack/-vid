"""Modern war kit (engine/modern.py): vehicles, the column, the statue, the hideout, the countdown, the night raid, night vision, the cast, the new cities.
Run: python3 -m tests.test_modern"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, skia
from engine import audio  # noqa: F401
from engine import epic as EP, modern as MW, kit, atmos, geo31
from engine import kit_extra as KX

ok = []


def check(name, cond, info=""):
    ok.append(bool(cond)); print(("PASS " if cond else "FAIL ") + name + (f"  [{info}]" if info else ""))


def snap(fn, bg=skia.ColorWHITE):
    s = skia.Surface(1920, 1080); c = s.getCanvas(); c.clear(bg); fn(c); return s.makeImageSnapshot().toarray()


def ink_px(im): return int((im[:, :, :3].astype(int).sum(axis=2) < 600).sum())


class TL: story = {}; shots = []


class A_:
    def __init__(self, i, x, role="us_soldier"): self.d = {"id": i}; self.x = x; self.y = 1010; self.s = 1.0; self.ov = None; self.look = kit.make_look({"role": role})


class FS:
    def __init__(self, spec, actors=(), t0=0.0, t1=6.0):
        self.spec = spec; self.t0, self.t1 = t0, t1; self.events = []; self.shakes = []; self.tl = TL(); self.actors = list(actors); self.cast = {}; self.vz = 1.0
        self.kind = "wide"; self.info = {"floor": 1010}; self.cam = {}; self.inserts = []
    def cue(self, at, default=0.0):
        if at is None: return self.t0 + default * (self.t1 - self.t0)
        return self.t0 + (self.t1 - self.t0) * at if isinstance(at, (int, float)) and at <= 1 else self.t0 + float(at)
    def vmap(self, x): return x


# cast, hat, cities
check("the cast is registered (English and Arabic names)", all(r in KX.ROLES for r in ("saddam", "bush", "us_soldier", "iraqi_soldier", "uday", "qusay", "iraqi_man")) and KX.ROLE_AR.get("صدام") == "saddam")
im = snap(lambda c: kit.draw_char(c, 960, 1000, 1.0, kit.make_look({"role": "us_soldier"})))
check("a soldier in a combat helmet draws", "combat_helmet" in KX.HATS and ink_px(im) > 3000)
check("the new cities are on the map", all(geo31.find_place(q) for q in ("Nasiriyah", "Al Kifl", "Tikrit", "Ad Dawr", "Karbala", "Umm Qasr")))

# vehicles
for k in ("tank", "humvee", "recovery"):
    im = snap(lambda c: MW.draw_vehicle(c, k, 960, 900, .8, 1, 1.0))
    check(f"a {k} draws", ink_px(im) > 4000)
im1 = snap(lambda c: MW.draw_vehicle(c, "tank", 960, 900, .8, 1, 1.0)); im2 = snap(lambda c: MW.draw_vehicle(c, "tank", 960, 900, .8, -1, 1.0))
check("a vehicle faces the other way when dir is -1", not np.array_equal(im1, im2) and abs(ink_px(im1) - ink_px(im2)) < ink_px(im1) * .05)

# the column
sh = FS({"convoy": {"vehicles": ["tank", "humvee", "tank"]}}); MW.setup(sh)
p1 = MW.convoy_pos(sh, sh.convoy, 1.0)[0][0][1]; p2 = MW.convoy_pos(sh, sh.convoy, 4.0)[0][0][1]
check("the column drives across, with engine rumble", p2 > p1 + 300 and any(e[0] == "rumble" for e in sh.events), f"{p1:.0f} -> {p2:.0f}")
sh = FS({"vehicles": [{"type": "tank", "x": 700, "fire_at": 2.0}]}); MW.setup(sh)
check("a tank fires: boom, explosion and a shake", any(e[0] == "boom" for e in sh.events) and sh.shakes)
f1 = snap(lambda c: MW.vehicles_draw(c, sh, False, 1.9)); f2 = snap(lambda c: MW.vehicles_draw(c, sh, False, 2.05))
check("the muzzle flash shows", (np.abs(f1.astype(int) - f2.astype(int)).sum(axis=2) > 60).sum() > 2000)

# the statue
sh = FS({"statue": {"fall_at": 4.0, "crowd": 5}}); MW.setup(sh)
check("the statue stands, leans as the chain tightens, then falls", MW.statue_angle(sh.statue, 1.0) == 0 and 0 < MW.statue_angle(sh.statue, 3.5) < 20 and MW.statue_angle(sh.statue, 5.5) > 80)
check("its fall is heard and cheered", any(e[0] == "fall_thud" for e in sh.events) and any(e[0] == "cheer" for e in sh.events))
s1 = snap(lambda c: MW.statue_draw(c, sh, sh.statue, 1.0)); s2 = snap(lambda c: MW.statue_draw(c, sh, sh.statue, 5.8))
check("standing and fallen look different", (np.abs(s1.astype(int) - s2.astype(int)).sum(axis=2) > 60).sum() > 20000)
br = s1[200:700, 500:1100, :3].reshape(-1, 3); br = br[(br.max(axis=1) - br.min(axis=1)) > 30]
check("the statue is bronze, not white", len(br) > 1000 and np.median(br.max(axis=1)) < 220)

# the hideout
a = A_("sol", 700); sh = FS({"hole": {"found_at": 3.0, "marks": [{"text": "ولفرين 1", "x": 700, "at": 0.5}]}}, [a]); MW.setup(sh)
h0 = snap(lambda c: MW.draw_pre(sh, c, 1.0))
check("actors stand on the ground line of the cut", abs(a.y - (640 - 12)) < 1)
h1 = snap(lambda c: MW.draw_pre(sh, c, 4.5))
check("the lid slides off and light goes down the shaft", (np.abs(h0.astype(int) - h1.astype(int)).sum(axis=2) > 60).sum() > 5000)
check("a searched place gets its sign and a miss", any(e[0] == "error" for e in sh.events))

# countdown
ins = {"type": "countdown", "from": 48, "to": 0, "dur": 3.0, "_t": 0.0}; sh = FS({}); sh.inserts = [ins]; MW.setup(sh)
c1 = snap(lambda c: EP.draw_insert(c, ins, sh_t := 1.0, sh)); c2 = snap(lambda c: EP.draw_insert(c, ins, 2.5, sh))
check("the countdown runs (the digits change) and ticks", not np.array_equal(c1, c2) and sum(1 for e in sh.events if e[0] == "tick") >= 4)

# night raid
sh = FS({"search": {"torches": 2, "light": "flashlight"}}); EP.setup(sh)
check("a flashlight raid replaces the torches", sh.raid is not None and not any(e[0] == "fire_whoosh" for e in sh.events))
r = snap(lambda c: MW.draw_post(sh, c, 3.0))
check("the dark falls with beams cut in it", r[:, :, :3].mean() < 200 and (r[:, :, :3].max(axis=2) > 200).sum() > 2000)

# night vision
buf = np.full((kit.OH, kit.OW, 4), 128, np.uint8); atmos.grade(buf, "nightvision", 3)
check("night vision turns the picture green", buf[..., 1].mean() > buf[..., 0].mean() * 2 and buf[..., 1].mean() > buf[..., 2].mean() * 2)

print(f"\n{sum(ok)}/{len(ok)} passed")
sys.exit(0 if all(ok) else 1)
