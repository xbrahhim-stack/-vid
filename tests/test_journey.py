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


# 4. Andalusia and the Maghreb (4.15b)
errs = []
for n in ("landing", "walled_city", "mosque", "berber_camp"):
    for o in ({}, {"time": "day"}, {"time": "dawn"}, {"time": "dusk"}, {"time": "night"}, {"boat": True, "banner": "#FFFFFF", "gate": "closed", "mihrab": False}):
        try:
            inf = SETS[n](skia.Surface(1920, 1080).getCanvas(), dict(o))
            if inf.get("floor") != 1010: errs.append(f"{n}: floor {inf.get('floor')}")
        except Exception as e: errs.append(f"{n}{o}: {e!r}")
check("landing / walled_city / mosque / berber_camp draw at every time and option, floor 1010", not errs, "; ".join(errs[:2]))
g1 = snap(lambda c: SETS["walled_city"](c, {"gate": "open"})); g2 = snap(lambda c: SETS["walled_city"](c, {"gate": "closed"}))
check("the city gate opens and closes", not np.array_equal(g1, g2))
f1 = snap(lambda c: SETS["walled_city"](c, {})); f2 = snap(lambda c: SETS["walled_city"](c, {"banner": "#C8242C"}))
check("banners on the towers", not np.array_equal(f1, f2))


class S2:
    def __init__(self, spec, t0=0.0, t1=6.0): self.spec = spec; self.t0, self.t1 = t0, t1


s1 = snap(lambda c: JR.draw_pre(S2({"sail": {"from": 1800, "to": 900}}), c, .5)); s2 = snap(lambda c: JR.draw_pre(S2({"sail": {"from": 1800, "to": 900}}), c, 5.0))
def cx(im): xs = np.where((im[:, :, :3] < 200).any(axis=2))[1]; return xs.mean() if len(xs) else -1
check("the boat sails in (it moves toward 'to')", cx(s2) < cx(s1) - 300, f"{cx(s1):.0f} -> {cx(s2):.0f}")
ys = np.where((s2[:, :, :3] < 200).any(axis=2))[0]
check("... sail up, hull down (not upside down)", len(ys) and ys.min() < 760 - 150)
fa = snap(lambda c: JR.draw_pre(S2({"fire": True}), c, 1.0), bg=skia.ColorBLACK); fb = snap(lambda c: JR.draw_pre(S2({"fire": True}), c, 1.3), bg=skia.ColorBLACK)
check("the fire burns (it flickers)", (fa[:, :, :3] > 120).any(axis=2).sum() > 1500 and not np.array_equal(fa, fb))
check("ambience for the new places", AX.ambience_for({"set": "landing"}, "day", "wide") == ["waves", "wind"] and AX.ambience_for({"set": "mosque"}, "day", "wide") == ["hall"])

# 5. the journey map across parts
from engine import geo31, shots_geo31 as G31
check("the series' cities are known", all(geo31.find_place(n) for n in ("Almunecar", "Malaga", "Ceuta", "Tangier", "Raqqa", "Tlemcen", "Barqa")) and geo31.find_place("Almunecar")["ar"] == "المنكب")
STOPS = ["Damascus", "Raqqa", "Jerusalem", "Cairo", "Kairouan", "Ceuta", "Almunecar", "Cordoba"]


class TL:
    def __init__(self, shots, **kw): self.story = dict(journey={"stops": STOPS}, **kw); self.shots = shots; self.P = "."


class GS:
    def __init__(self, tl, sh): self.tl = tl; self.sh = sh; self.spec = sh["spec"]; self.events = []; self.t0, self.t1 = 0.0, 6.0; self.box = (100, 150, 1820, 1000); self.rt = .6
    def cue(self, at, default=0.0): return (6.0 * at if isinstance(at, (int, float)) and at <= 1 else float(at)) if at is not None else 6.0 * default


shs = [dict(k=i, spec={"kind": "geomap", "journey": j}) for i, j in enumerate(({"upto": "Raqqa"}, {"upto": "Cairo"}, "Kairouan", {"upto": "Cordoba", "future": "hidden"}))]
tl = TL(shs); R = [G31.journey_routes(GS(tl, sh), sh["spec"]) for sh in shs]
roles = [[r["role"] for r in rs] for rs, _ in R]
check("part 1: the first leg plus the faint rest of the trip", roles[0] == ["leg", "future"] and [str(p) for p in R[0][0][0]["places"]] == ["Damascus", "Raqqa"])
check("part 2 picks up where part 1 stopped", R[1][0][0]["places"] == STOPS[:2] and R[1][0][1]["places"] == STOPS[1:4], str(R[1][0][1]["places"]))
check("... and part 3 where part 2 stopped (short form \"journey\": \"Kairouan\")", R[2][0][1]["places"] == ["Cairo", "Kairouan"])
check("the travelled part is drawn at once and silent, the future dashed and faint", R[2][0][0]["dur"] < .1 and R[2][0][0]["sfx"] is False and R[2][0][2]["style"] == "dash" and R[2][0][2]["alpha"] < .6)
check("future: hidden leaves it out", roles[3] == ["past", "leg"])
bad = 0
for spec in ({"journey": "Baghdad"}, {"journey": {"upto": "Raqqa", "from": "Cairo"}}):
    try: G31.journey_routes(GS(tl, dict(k=9, spec=spec)), spec)
    except ValueError: bad += 1
check("an unknown stop or from-after-upto is a clear error", bad == 2)
check("a journey map is a dynamic map", G31.is_dynamic({"journey": "Cairo"}))
sp = {"kind": "geomap", "journey": {"upto": "Cairo"}, "style": "historical_paper"}; g = GS(tl, dict(k=1, spec=sp))
d = G31.Dyn(g); im = [snap(lambda c: d.draw(c, t)) for t in (.05, 3.0, 5.9)]
check("it draws: the new leg grows during the shot", not np.array_equal(im[0], im[1]) and not np.array_equal(im[1], im[2]))
check("the leg's horse gallops in with a whoosh, the old part does not", sum(1 for e in g.events if e[0] == "whoosh") == 1)
from engine import series as SER
check("the journey is in the render signature (changing it re-renders)", SER.sig(TL([])) [-1] == {"stops": STOPS})

print(f"\n{sum(ok)}/{len(ok)} passed")
sys.exit(0 if all(ok) else 1)
