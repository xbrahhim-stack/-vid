"""Historical maps (engine/geo_hist.py): a geomap with "era". Run: python3 -m tests.test_geo_hist
1. era turns the modern layers off (borders, country names, cities) and is a dynamic map
2. realms colour the land (clipped to it), fade in at their cue, unknown realms are a clear error
3. old region names and the realm key are drawn and never on top of each other"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, skia
from engine import geo_hist as GH, shots_geo31 as G31

ok = []


def check(name, cond, info=""):
    ok.append(bool(cond)); print(("PASS " if cond else "FAIL ") + name + (f"  [{info}]" if info else ""))


class TL:
    story = {}; shots = []; P = "."


class GS:
    def __init__(self, sp): self.tl = TL(); self.sh = {"k": 0, "spec": sp}; self.spec = sp; self.events = []; self.t0, self.t1 = 0.0, 6.0; self.box = (100, 150, 1820, 1000); self.rt = .6
    def cue(self, at, default=0.0): return 6.0 * at if isinstance(at, (int, float)) and at <= 1 else 6.0 * default


def img(sp, t=3.0):
    d = G31.Dyn(GS(dict(style="historical_paper", camera=[{"view": "mediterranean"}], **sp))); s = skia.Surface(1920, 1080); d.draw(s.getCanvas(), t); return d, s.makeImageSnapshot().toarray()


# 1
check("era makes a dynamic map", G31.is_dynamic({"era": 755}))
d0, a0 = img({}); d1, a1 = img({"era": 755})
check("era hides today's borders, country names and cities", all(d1.L[k] is False for k in ("borders", "country_names", "cities", "admin1")) and d0.L["borders"] is True)
check("... and the picture changes", not np.array_equal(a0, a1))
d2, a2 = img({"era": 755, "layers": {"borders": True}})
check("a layer you ask for stays on", d2.L["borders"] is True)

# 2
d3, a3 = img({"era": 755, "realms": ["abbasid", {"realm": "الأندلس", "color": "#2E7D4A"}]})
check("realms colour the map", not np.array_equal(a1, a3) and [r["key"] for r in d3.realms] == ["abbasid", "andalus"] and d3.realms[1]["col"] == "#2E7D4A")
d4, _ = img({"era": 755, "realms": [{"realm": "andalus", "at": .5}]})
b0 = img({"era": 755, "realms": [{"realm": "andalus", "at": .5}]}, t=1.0)[1]; b1 = img({"era": 755, "realms": [{"realm": "andalus", "at": .5}]}, t=5.0)[1]
check("a realm with 'at' fades in (with a pop)", not np.array_equal(b0, b1) and any(e[0] == "pop" for e in d4.s.events))
try: img({"era": 755, "realms": ["atlantis"]}); bad = False
except ValueError as e: bad = "Realms:" in str(e)
check("an unknown realm is a clear error that lists the realms", bad)
check("every realm has rings, colour and both names", all(len(v[0]) and v[1].startswith("#") and v[3] and v[4] for v in GH.REALMS.values()))
# realms stay on land: a sea pixel (mid Mediterranean) is the same with and without realms
v = d3.view_at(3.0); sx, sy = map(int, v.xy(18.0, 34.0))
check("realms are clipped to the land (the sea stays clear)", np.array_equal(a1[sy, sx], a3[sy, sx]), f"{a1[sy, sx]} vs {a3[sy, sx]}")

# 3
put = []; orig = G31.Dyn._put
def spy(self, c, txt, *a, **k):
    r = orig(self, c, txt, *a, **k); put.append((txt, r)); return r
G31.Dyn._put = spy
d5, _ = img({"era": 755, "realms": ["abbasid", "andalus", "byzantium"]})
G31.Dyn._put = orig
shown = {t for t, r in put if r}
check("old region names are drawn", {"الأندلس", "الشام", "بلاد الروم"} <= shown, ", ".join(sorted(shown)))
lr = GH.legend_rect(d5, 3.0)
check("the realm key lists the realms", lr is not None and len(lr[4]) == 3)
check("no legend without realms, none when turned off", GH.legend_rect(d1, 3.0) is None and GH.legend_rect(img({"era": 755, "realms": ["abbasid"], "legend": False})[0], 3.0) is None)
check("regions: a list keeps only those names", [x[0] for x in img({"era": 755, "regions": ["الأندلس", "Egypt"]})[0].regions] == ["مصر", "الأندلس"])

print(f"\n{sum(ok)}/{len(ok)} passed")
sys.exit(0 if all(ok) else 1)
