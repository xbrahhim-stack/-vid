"""4.27 data packs (engine/packs.py): a country as one JSON file - roles, cities, aliases, flags, factions, provinces - with no code.
Checks the built-in example (engine/data/packs/lebanon.json), a project pack (<project>/packs/*.json), the story "packs" list,
that a pack never replaces what the engine already has, and that it renders (a role on stage, the pack flag on a pole).
Run: python3 tests/test_packs.py"""
import os, sys, json, shutil, subprocess, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
import numpy as np
from engine import packs, geo, kit, kit_extra as KX, epic as EP, modern2 as MW2, syria2 as S2
ok = []


def check(name, cond, info=""):
    ok.append(bool(cond)); print(("PASS " if cond else "FAIL ") + name + (f"  [{info}]" if info else ""))


# ---------------------------------------------------------------- the built-in example pack
before_beirut = dict(geo.city("Beirut")); yemen_man = dict(KX.ROLES["yemeni_man"]); regime = dict(EP.FACTIONS["regime"])
packs.load_builtin()
check("lebanon pack loaded", any(v["name"] == "lebanon" for v in packs.LOADED.values()), packs.LOADED)
check("4 roles registered", all(r in KX.ROLES for r in ("lebanese_man", "lebanese_elder", "lebanese_woman", "lebanese_soldier")))
check("Arabic role name لبنانية -> lebanese_woman", KX.ROLE_AR.get("لبنانية") == "lebanese_woman")
check("a pack role makes a look", kit.make_look({"role": "lebanese_soldier"}) is not None)
check("cities by English and Arabic name", geo.city("Sidon") and geo.city("صيدا") and geo.city("بعلبك")["lat"] == 34.01)
check("alias Jbeil -> Byblos", (geo.city("Jbeil") or {}).get("en") == "Byblos")
check("geo31 search finds a pack city", any(r[1] == "Zahle" for r in __import__("engine.geo31", fromlist=["search"]).search("Zahle")))
check("flag design 'lebanon' known", "lebanon" in MW2.FLAG_DESIGNS and "lebanon" in packs.FLAGS)
check("faction lb_army flies the lebanon flag", EP.faction("الجيش اللبناني")["design"] == "lebanon" and S2.design_of("lb_army") == "lebanon")
check("faction colour on the province map", S2.PROV_COL.get("lb_army") == "#ED1C24")
check("engine data untouched (Beirut, yemeni_man, regime)", geo.city("Beirut") == before_beirut and KX.ROLES["yemeni_man"] == yemen_man and EP.FACTIONS["regime"] == regime)
n0 = len(packs.LOADED); packs.load_builtin(); check("loading twice does nothing", len(packs.LOADED) == n0)

# ---------------------------------------------------------------- a project pack: never replaces, provinces from the pack folder
P = tempfile.mkdtemp(prefix="packs_t_"); os.makedirs(os.path.join(P, "packs"))
gov = {"gov": [{"id": "north", "ar": "الشمال", "en": "North", "rings": [[[35.6, 34.2], [36.4, 34.2], [36.4, 34.7], [35.6, 34.7]]]},
               {"id": "south", "ar": "الجنوب", "en": "South", "rings": [[[35.1, 33.0], [35.7, 33.0], [35.7, 33.5], [35.1, 33.5]]]}]}
json.dump(gov, open(os.path.join(P, "packs", "testland_gov.json"), "w"), ensure_ascii=False)
json.dump({"name": "testland", "roles": {"yemeni_man": {"outfit": "suit"}, "tl_farmer": {"outfit": "tshirt", "color": "#6A8A4A", "skin": "olive"}},
           "cities": ["Beirut|بيروت|0|0", "Testville|مدينة الاختبار|33.9|35.9"],
           "flags": {"syria": {"stripes": ["#000000"]}, "testland": {"stripes": ["#1A5A9A", "#F2C84B"], "dir": "v", "stars": [[.75, .5, .12, "#FFFFFF"]]}},
           "factions": {"regime": {"banner": "#00FF00"}, "tl_party": {"banner": "#1A5A9A", "design": "testland", "ar": "الحزب"}},
           "provinces": {"country": "Testland", "file": "testland_gov.json"}},
          open(os.path.join(P, "packs", "testland.json"), "w"), ensure_ascii=False)
packs.load_for_project(P, {"packs": ["lebanon"]})
check("project pack loaded", any(v["name"] == "testland" for v in packs.LOADED.values()))
check("existing role / city / flag / faction kept and reported", KX.ROLES["yemeni_man"] == yemen_man and geo.city("Beirut") == before_beirut
      and "syria" not in packs.FLAGS and EP.FACTIONS["regime"] == regime and sum("already exists" in n for n in packs.NOTES) == 4, packs.NOTES)
check("new role, city, faction added", "tl_farmer" in KX.ROLES and geo.city("Testville") and EP.faction("tl_party")["design"] == "testland")
check("provinces from the pack folder", [g["id"] for g in S2.gov_data("Testland")] == ["north", "south"])
try: packs.load_for_project(P, {"packs": ["no_such_pack"]}); bad = False
except SystemExit as e: bad = "no_such_pack" in str(e)
check("unknown pack in story is a clear error", bad)

# ---------------------------------------------------------------- it renders: pack roles on stage + the pack flag + a pack city on a map
n, d = 3, 3.0; ss = []
for i in range(n):
    t0 = i * d; ws = [{"w": f"كلمة{i}_{k}", "t": t0 + k * d / 4, "e": t0 + (k + 1) * d / 4} for k in range(4)]
    ss.append({"i": i, "text": " ".join(w["w"] for w in ws), "start": t0, "end": t0 + d, "words": ws})
json.dump({"sentences": ss, "duration": n * d}, open(os.path.join(P, "timing.json"), "w"), ensure_ascii=False)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono", "-t", str(n * d), os.path.join(P, "voice.wav")], check=True)
story = {"title": "t", "aspect": "16:9", "lang": "ar", "captions": False, "music": False,
         "cast": {"m": {"role": "lebanese_man"}, "s": {"role": "lebanese_soldier"}, "f": {"role": "tl_farmer"}},
         "shots": [{"kind": "stage", "set": "street", "s": [0], "actors": [{"id": "m", "x": 620}, {"id": "s", "x": 1300}]},
                   {"kind": "wide", "set": "desert", "flags": [{"design": "lebanon", "x": 700}, {"design": "testland", "x": 1250}], "chars": [{"id": "f", "x": 960}], "s": [1]},
                   {"kind": "wide", "set": "desert", "s": [2]}]}
json.dump(story, open(os.path.join(P, "story.json"), "w"), ensure_ascii=False)
r = subprocess.run([sys.executable, "-m", "engine", "stills", P, "--fracs", ".6", "--full", "--res", "540"], cwd=ROOT, env=dict(os.environ, PYTHONPATH=ROOT), capture_output=True, text=True)
paths = [l for l in r.stdout.split("\n") if l.endswith(".jpg")]
check("stills of the pack story render", r.returncode == 0 and len(paths) == 3, (r.stderr or r.stdout)[-400:])
if len(paths) == 3:
    import skia
    im = [np.asarray(skia.Image.open(p).toarray())[:, :, :3].astype(int) for p in paths]
    dif = lambda a, b: int((np.abs(a - b).sum(axis=2) > 40).sum())
    h, w = im[2].shape[:2]
    check("pack roles drawn on stage", dif(im[0], im[2]) > w * h * .03, dif(im[0], im[2]))
    check("pack flags drawn", dif(im[1], im[2]) > w * h * .02, dif(im[1], im[2]))
    R_ = lambda a: max(((a[..., 0] > 190) & (a[..., 1] < 90) & (a[..., 2] < 90)).sum(), ((a[..., 2] > 190) & (a[..., 1] < 90) & (a[..., 0] < 90)).sum())   # RGB or BGR
    red, red0 = R_(im[1]), R_(im[2])
    check("the lebanon flag's red is on screen", red > red0 + 150, f"{red} vs {red0}")
    if os.environ.get("KEEP"): shutil.copy(paths[1], os.environ["KEEP"])
shutil.rmtree(P, ignore_errors=True)
print(f"\n{sum(ok)}/{len(ok)} passed"); sys.exit(0 if all(ok) else 1)
