"""Modern war kit IV (engine/syria2.py + publish.py, PRO 4.24): the flag swap on a pole, the area a side holds spreading on the map,
the spotlight and the sneaky arrow, 9:16 map framing, the night boarding, the dawn celebration, the office, the subscribe band,
cut / thumbs, the new looks.  Run: python3 -m tests.test_syria2"""
import os, sys, json, subprocess, tempfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, skia
from engine import epic as EP, kit, syria as SY, syria2 as SY2, typo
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


blank = snap(lambda c: None)

# looks
a = kit.make_look({"role": "assad"}); s_ = kit.make_look({"role": "sharaa_suit"})
check("assad: tall, long neck, high forehead", a.get("neck", 0) >= 40 and a.get("forehead", 0) > 0 and a.get("h", 1) > 1.1)
check("sharaa has a fighter look and a suit look", kit.make_look({"role": "sharaa"})["outfit"] == "camo" and s_["outfit"] == "suit")
for r in ("asma", "asma_coat", "assad_son", "assad_daughter", "assad_coat"): check(f"role '{r}' exists", r in SY.SYRIA_ROLES)
n0 = snap(lambda c: kit.draw_char(c, 400, 900, 1, kit.make_look({"role": "assad", "neck": 0})))
n1 = snap(lambda c: kit.draw_char(c, 400, 900, 1, a))
check("the long neck lifts the head", diff(n0, n1) > 3000)

# flag swap
f = {"design": "regime", "swap_to": "opposition", "_swap": 2.0, "_raise": None}
d0, u0 = SY2.flag_state(f, 1.0); dm, um = SY2.flag_state(f, 2.6); d1, u1 = SY2.flag_state(f, 5.0)
check("flag swap: the old flag first", d0 == "syria" and u0 == 1.0)
check("flag swap: comes down at the cue", dm == "syria" and um < .6, f"up {um:.2f}")
check("flag swap: the new one is up after", d1 == "syria_rev" and u1 > .97)
sh = FS({"flags": [{"design": "syria", "swap_to": "syria_rev", "swap_at": .4}]}); sh.flags_ = [dict(sh.spec["flags"][0], _raise=None)]
sh.city_sky = {"city": "aleppo"}; sh.flags_[0]["on"] = "citadel"; SY2.flags_setup(sh)
check("flag swap: sounds", len(ev(sh, "whoosh")) == 2 and ev(sh, "cheer"))
check("on: citadel stands the pole on the citadel", sh.flags_[0]["y"] < 1010 - 230 - 300, sh.flags_[0].get("y"))
im_a = snap(lambda c: EP.draw_flag(c, sh.flags_[0], 0.5, sh)); im_b = snap(lambda c: EP.draw_flag(c, sh.flags_[0], 5.5, sh))
check("the pole flag changes design", diff(im_a, im_b) > 2000)

# map: control area, spotlight, sneak
from engine import geo31


class DV:
    def __init__(self): self.box = (0, 0, 1920, 1080); self.k = 3000; self.ox = 960 - 3000 * geo31.merc(38.5, 35)[0]; self.oy = 540 + 3000 * geo31.merc(38.5, 35)[1]
    def xy(self, lo, la): x, y = geo31.merc(lo, la); return self.ox + self.k * x, self.oy - self.k * y


class DY:
    def __init__(self, sp): self.sp = sp; self.countries = geo31.country_paths(); self.s = FS({}); self.places = []


def map_im(dy, t):
    v = DV()
    def fn(c):
        c.save(); c.translate(v.ox, v.oy); c.scale(v.k, -v.k); SY2.map_control(dy, c, t, lambda w: w / v.k); c.restore()
    return snap(fn)


dy = DY({"control": {"side": "opposition", "base": "regime"}})
dy.places = [dict(geo31.resolve_place({"city": "Idlib"}), flag="opposition", t=0.0), dict(geo31.resolve_place({"city": "Aleppo"}), flag="regime", capture="opposition", t=0.0, ct=2.0)]
m0, m1 = map_im(dy, 1.0), map_im(dy, 4.0)
check("control: the base side fills the country", diff(m0, blank) > 20000)
check("control: the area grows when a city falls", diff(m0, m1) > 1500)
sh = FS({"spotlight": {"country": "Lebanon", "at": .1, "label": "وقف إطلاق النار"}, "sneak": {"from": "Idlib", "to": "Aleppo", "at": .2}})
d2 = DY(sh.spec); SY2.map_setup(d2, sh)
check("spotlight + sneak are set up", d2.spot and d2.sneak and ev(sh, "whoosh"))
im = snap(lambda c: SY2.map_extras(d2, c, DV(), 5.0)); check("spotlight darkens the map, sneak draws", diff(im, blank) > 300000)

# 9:16 helpers
tl = TL({"dates": [{"at": 0, "date": "2024-11-27", "label": "إدلب"}], "day_count": {"from": "2024-11-27", "days": 12}})
check("calendar block height counted", SY2.date_card_bottom(tl) > 200, SY2.date_card_bottom(tl))
check("no dates -> no calendar block", SY2.date_card_bottom(TL({})) == 0)

# scenes
sh = FS({"boarding": {"who": "assad", "at": .05, "takeoff_at": .7, "sign": "قاعدة حميميم", "flag": "russia"}}, t1=8.0); SY2.setup(sh)
tf, td, ts, to = SY2.boarding_times(sh, sh.boarding)
check("boarding: walk, climb, door, take-off in order", sh.t0 < tf < td < ts <= to, (tf, td, ts, to))
check("boarding: he is inside before the plane rolls", ts <= to - .3)
check("boarding: sounds", ev(sh, "steel_door") and ev(sh, "cargo") and ev(sh, "step"))
b1 = snap(lambda c: SY2.boarding_draw(c, sh, sh.boarding, 1.0)); b2 = snap(lambda c: SY2.boarding_draw(c, sh, sh.boarding, 7.9))
check("boarding draws and the plane moves", diff(b1, blank) > 500000 and diff(b1, b2) > 20000)
sh = FS({"celebration": {"time": "06:00 صباحاً"}}); SY2.setup(sh)
check("celebration draws a crowd", diff(snap(lambda c: SY2.celebration_draw(c, sh, sh.celebration, 2.0)), blank) > 100000 and ev(sh, "cheer"))
sh = FS({"exec_office": {"spin_at": .5}}); SY2.setup(sh)
o1 = snap(lambda c: SY2.office_draw(c, sh, sh.exec_office, 1.0)); o2 = snap(lambda c: SY2.office_draw(c, sh, sh.exec_office, 3.24))
check("office draws; the chair turns", diff(o1, blank) > 500000 and diff(o1, o2) > 2000)

# subscribe band and texts


class TLp(TL):
    duration = 40.0
    def __init__(self, st): super().__init__(st); self.shots = []


check("4.24.1: by default nothing is kept free (cut times the button into a gap)", SY2.subscribe_zones(TLp({"subscribe": {"after": 9}}), 607.5, 1080) == [])
cfg = SY2.subscribe_cfg(TLp({"subscribe": {"after": 9}}))
check("4.24.1: smaller, faster button", cfg["w"] == .6 and cfg["speed"] == 1.6 and abs(cfg["dur"] - 4.5) < .01)
from engine import publish as PB0
a, ov = PB0._pick(0, 30, 4.5, 9, [(7, 12), (14, 20)])
check("4.24.1: the button goes in a window with no text, nearest to 'after'", ov == 0 and (a + 4.5 <= 7 or 12 <= a <= 14 - 4.5 or a >= 20))
tlp = TLp({"subscribe": {"after": 9, "clear": True}})
z = SY2.subscribe_zones(tlp, 607.5, 1080)
check("one subscribe band for a film without parts", len(z) == 1 and abs(z[0][1] - 8.7) < 1e-6)
check("the band sits a little under the middle", .5 < (z[0][0][1] + z[0][0][3]) / 2 / 1080 < .7)
check("no subscribe key -> no band", SY2.subscribe_zones(TLp({}), 607.5, 1080) == [])

# 4.25 provinces
g = SY2.gov_data()
check("4.25: 14 governorates with Arabic names", len(g) == 14 and all(q["ar"] and q["rings"] for q in g))
class _D: pass
d_ = _D(); d_.prov = dict(side0={"aleppo": "regime"}, evs=[(10.0, "aleppo", "opposition")])
check("4.25: a province is red before its capture", SY2.prov_state(d_, "aleppo", 5)[1] == "regime")
s0_, s1_, k_, tc_ = SY2.prov_state(d_, "aleppo", 10.45)
check("4.25: it turns green during the capture", s0_ == "regime" and s1_ == "opposition" and 0 < k_ < 1)
check("4.25: and stays green", SY2.prov_state(d_, "aleppo", 30)[1:3] == ("opposition", 1.0))
check("4.25: colours regime red / opposition green", SY2.PROV_COL["regime"].lower() != SY2.PROV_COL["opposition"].lower())

# cut + thumbs (tiny project, synthetic film)
with tempfile.TemporaryDirectory() as P:
    st = {"title": "t", "parts": [{"from": 0, "title": "أ"}], "thumbs": {"title": "سقوط", "hero": "assad", "city": "damascus", "flag": "syria_rev", "parts": 2},
          "shots": [{"kind": "wide", "s": [0]}]}
    json.dump(st, open(os.path.join(P, "story.json"), "w"), ensure_ascii=False)
    json.dump({"sentences": [{"i": 0, "text": "x", "start": 0, "end": 3, "words": [{"w": "x", "t": 0, "e": 3}]}], "duration": 3.0}, open(os.path.join(P, "timing.json"), "w"))
    from engine import publish as PB
    try:
        tf = PB.thumbs(P); check("thumbs: one image per part", len(tf) == 2 and all(os.path.getsize(f) > 50000 for f in tf))
    except Exception as e: check("thumbs: one image per part", False, repr(e))
    os.makedirs(os.path.join(P, "out"), exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=gray:s=180x320:r=30", "-t", "3", "-pix_fmt", "yuv420p", os.path.join(P, "out", "t.mp4")], check=True)
    try:
        made = PB.cut(P); check("cut: one MP4 per part", len(made) == 1 and os.path.getsize(made[0]) > 1000)
    except Exception as e: check("cut: one MP4 per part", False, repr(e))

print(f"{sum(ok)}/{len(ok)} passed")
sys.exit(0 if all(ok) else 1)
