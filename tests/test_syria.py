"""Modern war kit III (engine/syria.py, PRO 4.23): Syrian cities, the regime / revolution / Russian / Iranian flags and map sides,
the field gun and the pickup, shelling, the transport plane flying dark, the radar insert, the prison doors and gate, four skylines,
the day counter, the verdict in absentia, the cast, the new sounds.  Run: python3 -m tests.test_syria"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, skia
from engine import audio
from engine import epic as EP, modern as MW, modern2 as MW2, kit, geo, geo31, syria as SY

ok = []


def check(name, cond, info=""):
    ok.append(bool(cond)); print(("PASS " if cond else "FAIL ") + name + (f"  [{info}]" if info else ""))


def snap(fn, bg=skia.ColorWHITE):
    s = skia.Surface(1920, 1080); c = s.getCanvas(); c.clear(bg); fn(c); return s.makeImageSnapshot().toarray()


def ink_px(im): return int((im[:, :, :3].astype(int).sum(axis=2) < 600).sum())
def diff(a, b): return int((np.abs(a.astype(int) - b.astype(int)).sum(axis=2) > 30).sum())


class TL:
    def __init__(self, story=None): self.story = story or {}; self.shots = []; self.S = {}
    def out(self, x): return x


class A_:
    def __init__(self, i, x, role): self.d = {"id": i}; self.x = x; self.y = 1010; self.s = .9; self.ov = None; self.look = kit.make_look({"role": role})


class FS:
    def __init__(self, spec, actors=(), t0=0.0, t1=6.0, story=None):
        self.spec = spec; self.t0, self.t1 = t0, t1; self.events = []; self.shakes = []; self.tl = TL(story); self.actors = list(actors); self.cast = {}; self.vz = 1.0
        self.kind = "wide"; self.info = {"floor": 1010}; self.cam = {}; self.inserts = []; self.night = False
    def cue(self, at, default=0.0):
        if at is None: return self.t0 + default * (self.t1 - self.t0)
        if isinstance(at, str) and at.startswith("+"): return self.t0 + float(at[1:])
        return self.t0 + (self.t1 - self.t0) * at if isinstance(at, (int, float)) and at <= 1 else self.t0 + float(at)
    def vmap(self, x): return x


def ev(sh, name): return [e for e in sh.events if e[0] == name]


# sounds
for k in ("artillery", "shell", "radar", "steel_door", "cargo"):
    x = audio.SFX[k](); check(f"sound '{k}' synthesizes", len(x) > 1000 and np.isfinite(x).all() and .05 < np.abs(x).max() <= 1.2)

# places
for n in ("إدلب", "أريحا", "ريف حلب الغربي", "حماة", "حمص", "درعا", "اللاذقية", "حميميم", "صيدنايا", "طرطوس"):
    f = geo31.find_place(n); check(f"place '{n}' is on the map", f is not None and 32 < f["lat"] < 37 and 35 < f["lon"] < 37.5, f and f["en"])

# flags and map sides
for d in ("syria", "syria_rev", "russia", "iran"):
    pt = [(100 + i * 40, 100) for i in range(11)]; pb = [(100 + i * 40, 360) for i in range(11)]
    im = snap(lambda c: MW2.flag_cloth(c, d, pt, pb)); check(f"flag '{d}' paints", d in MW2.FLAG_DESIGNS and diff(im, snap(lambda c: None)) > 50000)
px = lambda im, x, y: tuple(int(v) for v in im[y, x, :3][::-1])
im = snap(lambda c: MW2.flag_cloth(c, "syria", [(100 + i * 40, 100) for i in range(11)], [(100 + i * 40, 400) for i in range(11)]))
check("the old flag is red on top, black below", px(im, 300, 140)[0] > 180 and px(im, 300, 140)[1] < 60 and sum(px(im, 300, 370)) < 60)
im = snap(lambda c: MW2.flag_cloth(c, "syria_rev", [(100 + i * 40, 100) for i in range(11)], [(100 + i * 40, 400) for i in range(11)]))
check("the revolution flag is green on top", px(im, 300, 140)[1] > 100 and px(im, 300, 140)[0] < 40)
check("map sides regime / opposition / russia / iran fly real flags", all(EP.faction(k).get("design") for k in ("regime", "opposition", "russia", "iran")) and EP.faction("المعارضة")["design"] == "syria_rev")

# the cast
for r in SY.SYRIA_ROLES: check(f"role '{r}' draws", ink_px(snap(lambda c: kit.draw_char(c, 960, 1000, .9, kit.make_look({"role": r})))) > 3000)
check("Arabic role names resolve", kit.make_look({"role": "بشار الأسد"}) is not None)

# vehicles
check("howitzer and pickup are vehicle types", "howitzer" in MW.VEH and "pickup" in MW.VEH and "howitzer" in MW.RECOILS)
sh = FS({"vehicles": [{"type": "howitzer", "x": 900, "fire_at": .3, "fire_every": 1.5}]}); MW.setup(sh)
check("a gun firing again and again makes artillery sounds", len(ev(sh, "artillery")) >= 3 and len(sh.vehicles_[0]["_fires"]) >= 3)
a = snap(lambda c: MW.vehicles_draw(c, sh, False, 1.0)); b = snap(lambda c: MW.vehicles_draw(c, sh, False, 1.85))
check("the field gun flashes and recoils when it fires", diff(a, b) > 3000)
sh = FS({"vehicles": [{"type": "pickup", "x": 900, "flag": "syria_rev"}]}); MW.setup(sh)
check("the pickup draws with its flag", ink_px(snap(lambda c: MW.vehicles_draw(c, sh, False, 1.0))) > 4000)

# shelling
sh = FS({"shelling": {"n": 3}}); MW.setup(sh)
check("shelling lands n shells (whistles + shakes)", len(sh.shelling["_plan"]) == 3 and len(ev(sh, "shell")) == 3 and len(sh.shakes) >= 3)
ti = sh.shelling["_plan"][0][0]
check("an impact flashes and throws smoke", diff(snap(lambda c: SY.shelling_draw(c, sh, sh.shelling, ti - .5)), snap(lambda c: SY.shelling_draw(c, sh, sh.shelling, ti + .4))) > 5000)

# the transport plane
sh = FS({"aircraft": [{"type": "cargo", "at": 0, "dur": 5, "lights_off_at": 2.0}]}); MW.setup(sh)
check("the transport plane has a drone and no rotor sound", ev(sh, "cargo") and not ev(sh, "helicopter"))
on = snap(lambda c: MW2.aircraft_draw(c, sh, 1.66), skia.Color(20, 26, 44)); off = snap(lambda c: MW2.aircraft_draw(c, sh, 3.33), skia.Color(20, 26, 44))
check("the plane crosses the sky", ink_px(on) > 2000 and diff(on, off) > 2000)
red = lambda im: int(((im[:, :, 2] > 200) & (im[:, :, 1] < 90) & (im[:, :, 0] < 90)).sum())
lit = max(red(snap(lambda c: MW2.aircraft_draw(c, sh, t_), skia.Color(20, 26, 44))) for t_ in (1.0, 1.1, 1.3, 1.5))
dark = max(red(snap(lambda c: MW2.aircraft_draw(c, sh, t_), skia.Color(20, 26, 44))) for t_ in (3.0, 3.1, 3.3, 3.5))
check("its lights blink, then go dark at the cue", lit > dark + 50, f"{lit} -> {dark}")

# the radar
ins = {"type": "radar", "_t": 0.0, "off": 2.0}
sh = FS({}); sh.inserts = [ins]; MW2.setup(sh)
check("radar pings and an error tone when the plane vanishes", ev(sh, "radar") and ev(sh, "error"))
a = snap(lambda c: (c.translate(960, 540), SY.ins_radar(c, ins, 1.0, 0.0, sh))); b = snap(lambda c: (c.translate(960, 540), SY.ins_radar(c, ins, 1.6, 0.0, sh)))
check("the sweep turns", diff(a, b) > 1500)
lost = snap(lambda c: (c.translate(960, 540), SY.ins_radar(c, ins, 3.6, 0.0, sh)))
check("after 'off' a red ring marks where it vanished", red(lost) > red(a) + 200)
check("the radar is a registered insert type", getattr(EP, "_ins_radar", None) is SY.ins_radar)

# the prison
sh = FS({"cellblock": {"open_at": .1, "doors": 4}}); MW.setup(sh)
check("cell doors open one after another (steel door sounds)", len(ev(sh, "steel_door")) == 4 and sh.cellblock["_opens"] == sorted(sh.cellblock["_opens"]))
a = snap(lambda c: SY.cellblock_draw(c, sh, sh.cellblock, .3)); b = snap(lambda c: SY.cellblock_draw(c, sh, sh.cellblock, 3.5))
check("open doors let light out and prisoners step out", diff(a, b) > 20000)
sh = FS({"prison_gate": {"open_at": .1}}); MW.setup(sh)
a = snap(lambda c: SY.gate_draw(c, sh, sh.prison_gate, .3)); b = snap(lambda c: SY.gate_draw(c, sh, sh.prison_gate, 3.0))
check("the great gate swings open on a blaze of light", diff(a, b) > 50000 and ev(sh, "cheer"))

# skylines
for city in SY.SKY_CITIES:
    sh = FS({"skyline": {"city": city}}); MW.setup(sh)
    im = snap(lambda c: MW2.draw_pre(sh, c, 1.0))
    check(f"skyline '{city}' draws (and the Baghdad one does not)", sh.city_sky is not None and sh.skyline is None and ink_px(im) > 3000)
sh = FS({"skyline": {"city": "hama"}}); MW.setup(sh)
check("Hama's water wheels turn", diff(snap(lambda c: MW2.draw_pre(sh, c, 1.0)), snap(lambda c: MW2.draw_pre(sh, c, 1.6))) > 500)
sh = FS({"skyline": {"city": "moscow"}}); MW.setup(sh)
check("Moscow brings snow by default", getattr(sh, "weather", None) == "snow")
sh = FS({"skyline": {"city": "baghdad"}}); MW.setup(sh)
check("the Baghdad skyline still draws from modern2", sh.skyline is not None and sh.city_sky is None)

# the day counter
st = {"day_count": {"from": "2024-11-27", "days": 12}, "dates": [{"at": "0s", "date": "2024-11-27"}, {"at": "2s", "date": "2024-12-08"}]}
sh = FS({}, story=st); MW.setup(sh)
a = snap(lambda c: MW2.draw_dates(sh, c, 1.0)); b = snap(lambda c: MW2.draw_dates(sh, c, 3.0))
sh0 = FS({}, story={"dates": st["dates"]}); MW.setup(sh0); n = snap(lambda c: MW2.draw_dates(sh0, c, 1.0))
check("day N of 12 is counted from the start date", SY._day_of((2024, 12, 8), "2024-11-27") == 12 and SY._day_of((2024, 11, 27), "2024-11-27") == 1)
check("the counter chip draws under the calendar", diff(a, n) > 500 and diff(a, b) > 300)

# the verdict
sh = FS({"verdict": {"portrait": "assad", "stamp": "حكم غيابي بالإعدام", "stamp_at": .4}}); MW.setup(sh)
a = snap(lambda c: MW2.draw_post(sh, c, 1.0)); b = snap(lambda c: MW2.draw_post(sh, c, 3.2))
check("the empty dock and his photo draw", ink_px(a) > 5000)
check("the stamp lands at the cue (gavel + thud)", diff(a, b) > 3000 and ev(sh, "gavel") and ev(sh, "thud"))

print(f"\n{sum(ok)}/{len(ok)} passed"); sys.exit(0 if all(ok) else 1)
