"""Modern war kit II (engine/modern2.py + audio_modern.py): the date calendar, the Baghdad skyline, the night bombing, the firefight,
jets and a helicopter, real flags, the courtroom, the news / cards / tally / board inserts, the new sounds.
Run: python3 -m tests.test_modern2"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, skia
from engine import audio
from engine import epic as EP, modern as MW, modern2 as MW2, kit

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
        return self.t0 + (self.t1 - self.t0) * at if isinstance(at, (int, float)) and at <= 1 else self.t0 + float(at)
    def vmap(self, x): return x


def ev(sh, name): return [e for e in sh.events if e[0] == name]


# sounds
for k in ("gunfire", "gunshot", "aa", "jet", "helicopter", "air_raid", "missile", "gavel", "news", "card"):
    x = audio.SFX[k](); check(f"sound '{k}' synthesizes", len(x) > 1000 and np.isfinite(x).all() and np.abs(x).max() > .05)
check("ambience 'warzone' and 'city_night' exist", all(k in audio.AX.AMB for k in ("warzone", "city_night")))

# the calendar
check("dates parse (day, month only, year only)", MW2.parse_date("2003-03-20") == (2003, 3, 20) and MW2.parse_date("2003-12") == (2003, 12, None) and MW2.parse_date(2006) == (2006, None, None))
st = {"dates": [{"at": "0s", "date": "2003-03-20", "label": "بداية الحرب"}, {"at": "2s", "date": "2003-04-09"}]}
sh = FS({}, story=st); MW.setup(sh)
a = snap(lambda c: MW2.draw_dates(sh, c, 1.0)); b = snap(lambda c: MW2.draw_dates(sh, c, 3.5)); m = snap(lambda c: MW2.draw_dates(sh, c, 2.2))
check("the calendar draws and replaces the year chip", MW2.draw_dates(sh, skia.Surface(10, 10).getCanvas(), 1.0) and ink_px(a) > 500)
check("a new date shows a new page; the page flips in between", diff(a, b) > 200 and diff(m, b) > 100)
check("a page flip makes a paper sound", ev(sh, "paper"))
sh2 = FS({}, story={"years": [{"at": "0s", "year": 750}]})
check("no dates -> the year chip stays", not MW2.draw_dates(sh2, skia.Surface(10, 10).getCanvas(), 1.0))

# skyline, bombing
im = snap(lambda c: MW2.skyline(c, FS({}), {}, 0, night=False)); check("the Baghdad skyline draws (arch, domes, palms)", ink_px(im) > 20000)
im0 = snap(lambda c: MW2.victory_arch(c, 960, 900, 1.0)); check("the Victory Arch draws", ink_px(im0) > 5000)
sh = FS({"bombing": {"missiles": 3}}); MW.setup(sh)
check("bombing: an air-raid siren, AA fire, missiles and shakes", ev(sh, "air_raid") and ev(sh, "aa") and len(ev(sh, "missile")) == 3 and len(sh.shakes) >= 3)
t_hit = MW2.bombing_plan(sh, sh.bombing)[0][0]
f1 = snap(lambda c: MW2.bombing_draw(c, sh, sh.bombing, t_hit - .05)); f2 = snap(lambda c: MW2.bombing_draw(c, sh, sh.bombing, t_hit + .2))
check("a missile hits: the blast lights the city", diff(f1, f2) > 5000)

# firefight
sh = FS({"firefight": {}}); MW.setup(sh)
check("firefight: soldiers on both sides with gunfire", len(MW2.firefight_soldiers(sh, sh.firefight)) >= 4 and len(ev(sh, "gunfire")) >= 4)
g1 = snap(lambda c: MW2.firefight_draw(c, sh, sh.firefight, 1.0)); g2 = snap(lambda c: MW2.firefight_draw(c, sh, sh.firefight, 1.6))
check("firefight: soldiers pop up and fire (frames differ)", ink_px(g1) > 5000 and diff(g1, g2) > 1000)

# aircraft
sh = FS({"aircraft": [{"type": "jet", "at": .1, "dur": 2.0, "y": 300}, {"type": "heli", "x": 1100, "y": 360, "at": 0}]}); MW.setup(sh)
check("aircraft: a jet roar and rotor sounds", ev(sh, "jet") and ev(sh, "helicopter"))
j1 = snap(lambda c: MW2.aircraft_draw(c, sh, 1.2)); j2 = snap(lambda c: MW2.aircraft_draw(c, sh, 1.5))
check("the jets cross the sky", diff(j1, j2) > 2000)
x0 = MW2.heli_pos(sh, sh.aircraft_[1], 0.2)[0]; x1 = MW2.heli_pos(sh, sh.aircraft_[1], 4.0)[0]
check("the helicopter flies in and hovers at its x", abs(x1 - 1100) < 5 and abs(x0 - 1100) > 300)
lt = snap(lambda c: MW2.heli_light(c, sh, 4.0), skia.ColorBLACK); check("the searchlight reaches the ground", (lt[1000:1030, :, :3].sum(axis=2) > 150).sum() > 200)

# flags
for d in MW2.FLAG_DESIGNS:
    f = {"design": d, "x": 600}; im = snap(lambda c: EP.draw_flag(c, f, 1.0, FS({})))
    check(f"flag '{d}' paints its colours", (np.abs(im[:, :, :3].astype(int) - [255, 255, 255]).sum(axis=2) > 60).sum() > 30000)
im_us = snap(lambda c: EP.draw_flag(c, {"design": "usa", "x": 600}, 1.0, FS({})))
check("the US flag has red stripes and a blue canton", (im_us[:, :, 2] > 150).sum() > 1000 and ((im_us[:, :, 0] > 90) & (im_us[:, :, 2] < 90)).sum() > 1000)
a = snap(lambda c: MW.draw_vehicle(c, "humvee", 960, 900, .6, 1, 1.0)); b = snap(lambda c: MW.draw_vehicle(c, "humvee", 960, 900, .6, 1, 1.0, flag="usa"))
check("a vehicle flies a flag", diff(a, b) > 2000)

# court
acts = [A_("s", 600, "saddam_captured"), A_("j", 1300, "judge_iq")]
sh = FS({"court": {"cage": "s", "judge": "j", "gavel_at": 2.0}}, acts); MW.setup(sh)
check("court: the gavel sounds at the cue", ev(sh, "gavel") and abs(ev(sh, "gavel")[0][1] - 2.0) < .1)
c1 = snap(lambda c: MW2.court_front(c, sh, sh.court, 1.0)); c2 = snap(lambda c: MW2.court_front(c, sh, sh.court, 1.85))
check("court: bars, bench, and the gavel rises before it strikes", ink_px(c1) > 10000 and diff(c1, c2) > 300)
r = snap(lambda c: MW2.court_room(c, sh, sh.court, 1.0)); check("court: wood-panelled room", ink_px(r) > 100000)

# inserts
for typ, ins in (("news", {"headline": "بوش يمهل صدام 48 ساعة", "who": "bush"}), ("cards", {"cards": [{"who": "uday", "rank": "K", "suit": "heart"}, {"who": "saddam"}, {"who": "qusay", "suit": "club"}], "hero": 1}),
                 ("tally", {"n": 12}), ("board", {"items": [{"who": "iraqi_man", "label": "السائق"}, {"label": "الدور"}]})):
    sh = FS({"insert": dict(ins, type=typ, at=.1)}); EP.setup(sh)
    im = snap(lambda c: EP.draw_insert(c, sh.inserts[0], 5.0, sh)); check(f"insert '{typ}' draws, with its sounds", ink_px(im) > 8000 and len(sh.events) > 1)
sh = FS({"insert": {"type": "tally", "n": 12, "dur": 4, "at": .1}}); EP.setup(sh)
t1 = snap(lambda c: EP.draw_insert(c, sh.inserts[0], 1.6, sh)); t2 = snap(lambda c: EP.draw_insert(c, sh.inserts[0], 4.8, sh))
check("tally: more boxes crossed out over time", ((t2[:, :, 2] > 180) & (t2[:, :, 1] < 80)).sum() > ((t1[:, :, 2] > 180) & (t1[:, :, 1] < 80)).sum() + 500)
check("suit shapes draw", all(not MW2.suit_path(k, 0, 0, 20).isEmpty() for k in ("spade", "heart", "club", "diamond")))


# 4.22: podium, siege, statue drape, Dujail, medical
from engine import geo31
acts = [A_("b", 960, "bush")]
sh = FS({"podium": {"who": "b", "banner": "إعلان"}}, acts); MW.setup(sh)
check("podium: camera shutters during the speech", len(ev(sh, "shutter")) >= 3)
pb = snap(lambda c: MW2.podium_back(c, sh, sh.podium, 1.0)); pf = snap(lambda c: MW2.podium_front(c, sh, sh.podium, .3))
check("podium: backdrop with flags, a lectern with a seal and mics", ink_px(pb) > 100000 and ink_px(pf) > 3000)
sh = FS({"siege": {}}); MW.setup(sh)
check("siege: gunfire, two missile strikes with shakes", len(ev(sh, "gunfire")) >= 4 and len(ev(sh, "explosion")) == 2 and len(sh.shakes) >= 2)
s1 = snap(lambda c: MW2.siege_draw(c, sh, sh.siege, .2)); s2 = snap(lambda c: MW2.siege_draw(c, sh, sh.siege, 5.5))
check("siege: the house burns and breaks over time", diff(s1, s2) > 20000)
sh = FS({"statue": {"fall_at": .9, "drape": [{"design": "usa", "at": .1}, {"design": "iraq2003", "at": .4}]}}); MW.setup(sh)
check("statue drape: two flags, cloth sounds", len(sh.statue["_drape"]) == 2 and len(ev(sh, "cloth_rustle")) == 2)
d0 = snap(lambda c: MW.statue_draw(c, sh, sh.statue, .3)); d1 = snap(lambda c: MW.statue_draw(c, sh, sh.statue, 1.5)); d2 = snap(lambda c: MW.statue_draw(c, sh, sh.statue, 3.0))
check("statue drape: the face is covered by one flag, then the other", diff(d0, d1) > 3000 and diff(d1, d2) > 3000 and (d1[:, :, 2] > 150).sum() > (d0[:, :, 2] > 150).sum())
check("Dujail is on the map", geo31.find_place("Dujail") is not None)
sh = FS({"insert": {"type": "medical", "who": "saddam_captured", "at": .1}}); EP.setup(sh)
im = snap(lambda c: EP.draw_insert(c, sh.inserts[0], 2.0, sh)); check("insert 'medical' draws (footage frame, glove, light)", ink_px(im) > 20000)

print(f"\n{sum(ok)}/{len(ok)} passed"); sys.exit(0 if all(ok) else 1)
