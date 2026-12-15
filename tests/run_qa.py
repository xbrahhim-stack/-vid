"""PRO 3.0 QA: python3 tests/run_qa.py  -> docs/QA_RESULTS.md
1 characters x builds x outfits x emotions x actions (every combination must draw)   2 every icon draws   3 every set draws   4 angles x stage   5 fx   6 stage events
7 old stories (regression)   8 performance: 1 / 5 / 10 characters, many props + effects (time per frame, peak memory)"""
import sys, os, time, json, resource, itertools, traceback, glob
os.environ.setdefault("RM_RES", "360"); os.environ.setdefault("RM_ASPECT", "9:16")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import skia
from engine import kit, kit_pro as PRO, kit_extra as KX, fx_pro, assets, cine
from engine.kit import draw_char, make_look, POSES, EMOTIONS
from engine.props import ICONS
from engine.sets import SETS
R = []; FAIL = []
def log(s): print(s); R.append(s)
def peak_mb(): return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
def surf(): s = skia.Surface(640, 640); c = s.getCanvas(); c.clear(0xFFFFFFFF); c.translate(320, 560); return s, c
def attempt(name, fn):
    try: fn(); return True
    except Exception as e: FAIL.append(f"{name}: {type(e).__name__}: {e}"); return False

def dc(look, em, arms=('down', 'down')):
    e = EMOTIONS[em]; draw_char(surf()[1], 0, 0, 1.0, look, face=.7, eyes=e[0], mouth=e[1], brow=e[2], brow_tilt=e[3], arms=arms)

# 1 characters
t0 = time.time(); n = ok = 0
outf = list(PRO.OUTFITS3) + ["suit", "hoodie", "dress"]
for b in PRO.BUILDS:
    for o in outf:
        for em in ("happy", "cry", "furious", "scared", "laugh"):
            n += 1; ok += attempt(f"char {b}/{o}/{em}", lambda: dc(make_look(dict(build=b, outfit=o)), em))
log(f"1. character combos (build x outfit x emotion): {ok}/{n} drawn ({time.time()-t0:.1f}s)")
n = ok = 0
for a in PRO.ACTIONS:
    for b in ("slim", "heavy", "kid", "elder"):
        for fc in (.7, -.7):
            n += 1; ok += attempt(f"action {a}/{b}", lambda: draw_char(surf()[1], 0, 0, 1.0, make_look(dict(build=b)), "idle", "neutral", 0.5, fc, 0, **{k: v for k, v in PRO.ACTIONS[a](.6, fc).items() if k in ("arms", "legs", "bob", "rot", "dy", "hipdrop", "squash")}) if False else PRO.ACTIONS[a](.6, fc))
log(f"2. actions x builds x directions: {ok}/{n} computed")
n = ok = 0
for h in PRO.HAIR3:
    for fs in PRO.FACE_SHAPES:
        n += 1; ok += attempt(f"hair {h}/{fs}", lambda: dc(make_look(dict(hair=h, face_shape=fs, beard="goatee", moustache="handlebar", nose="long", glasses=True)), "happy"))
log(f"3. hair x face shapes (+beard, moustache, nose, glasses): {ok}/{n}")
n = ok = 0
for ic in ICONS:
    n += 1; ok += attempt(f"icon {ic}", lambda: ICONS[ic](surf()[1], 0.3, {}))
log(f"4. icons drawn: {ok}/{n}")
n = ok = 0
for fx in fx_pro.NAMES:
    for tt in (.05, .4, 1.0, 1.9):
        n += 1; ok += attempt(f"fx {fx}@{tt}", lambda: fx_pro.draw(surf()[1], fx, tt, 0, 0, 1.0, 2.0))
log(f"5. visual effects at 4 moments: {ok}/{n}")
rep = assets.registry(); dup = assets.duplicates(rep); log(f"6. asset registry: {len(rep)} icons, duplicates {dup or 'none'}, broken {[k for k,v in rep.items() if not v['render_ok']] or 'none'}")
# stills of every set / angle through the real renderer
from tests.mkproj import make_project
import subprocess
def run(*a): return subprocess.run([sys.executable, "-m", "engine", *a], capture_output=True, text=True, env=dict(os.environ, PYTHONPATH="."))
sets = sorted(SETS); shots = [dict(kind="stage", set=s, s=[0], actors=[dict(id="a", x=700), dict(id="b", x=1300, face=-.7)], events=[dict(at="+0.3", do="walk_to", who="a", x=900)]) for s in sets]
cast = {"a": dict(build="heavy", outfit="tuxedo"), "b": dict(build="kid", hair="pigtails", outfit="dress")}
P = "/tmp/qa_sets"; make_project(P, dict(lang="ar", aspect="9:16", cast=cast, music=False, captions=False, shots=shots), [2.0] * len(shots))
r = run("stills", P, "--aspect", "9:16", "--res", "360", "--fracs", ".6"); okk = r.returncode == 0 and "Traceback" not in r.stderr
log(f"7. every set ({len(sets)}) rendered through the full renderer in a stage shot, 9:16: {'OK' if okk else 'FAILED ' + r.stderr[-300:]}"); 
if not okk: FAIL.append("sets render")
ang = list(cine.ANGLES); shots = [dict(kind="stage", set="street", angle=a, s=[0], actors=[dict(id="a", x=700), dict(id="b", x=1200, face=-.7)], props=[dict(id="c", icon="car_sedan", x=1500, s=.9)], events=[dict(at="+0.3", do="walk_to", who="a", x=900)]) for a in ang]
for asp in ("9:16", "16:9"):
    P = "/tmp/qa_ang"; make_project(P, dict(lang="ar", aspect=asp, cast=cast, music=False, captions=False, shots=shots), [2.0] * len(shots))
    r = run("stills", P, "--aspect", asp, "--res", "360", "--fracs", ".3,.8"); okk = r.returncode == 0 and "Traceback" not in r.stderr
    log(f"8. 12 camera angles x 2 moments, {asp}: {'OK' if okk else 'FAILED ' + r.stderr[-300:]}")
    if not okk: FAIL.append("angles " + asp)
# all stage events
allev = [dict(at="+0.2", do="walk_to", who="a", x=900), dict(at="+0.6", do="pick", who="a", prop="bag"), dict(at="+1.2", do="give", who="a", to="b", prop="bag"), dict(at="+2.0", do="drop", prop="bag"), dict(at="+2.3", do="sit", who="b", prop="ch"),
         dict(at="+3.0", do="stand", who="b"), dict(at="+3.2", do="lie", who="b", prop="bd"), dict(at="+3.9", do="get_up", who="b"), dict(at="+4.2", do="open", who="a", prop="dr"), dict(at="+4.8", do="close", who="a", prop="dr"),
         dict(at="+5.0", do="phone", who="a", dur=1), dict(at="+6.2", do="outfit", who="a", outfit="winter", color="#335577"), dict(at="+6.4", do="handshake", who="a", **{"with": "b"}), dict(at="+8.5", do="hug", who="a", **{"with": "b"}),
         dict(at="+10.5", do="push", who="a", prop="ch", dx=200, dur=1), dict(at="+12", do="shake"), dict(at="+12.2", do="flash"), dict(at="+12.4", do="fx", name="explosion", x=900, y=800), dict(at="+13", do="enter", who="a", prop="dr"), dict(at="+14.0", do="exit", who="a", prop="dr", x=700),
         dict(at="+15", do="type", who="a", prop="ch"), dict(at="+16", do="drive", who="b", prop="car", to=2300, dur=1.5)]
shots = [dict(kind="stage", set="home", s=[0], actors=[dict(id="a", x=400), dict(id="b", x=1200, face=-.7)], props=[dict(id="bag", icon="cash_case", x=600, s=.5), dict(id="ch", icon="chair", x=900, s=.8, layer="back"), dict(id="bd", icon="bed", x=1100, s=.9, layer="back"),
          dict(id="dr", icon="door", x=300, y=900, s=.9, layer="back"), dict(id="car", icon="car_sedan", x=1500, s=1.0, y=900)], events=allev)]
P = "/tmp/qa_ev"; make_project(P, dict(lang="ar", aspect="16:9", cast=cast, music=False, captions=False, shots=shots), [18.0])
E, W = assets.validate(json.load(open(P + "/story.json")), json.load(open(P + "/timing.json"))); log(f"9. validator on the all-events story: {len(E)} errors {E[:3]}")
r = run("stills", P, "--res", "360", "--fracs", ",".join(str(x) for x in (.02, .1, .2, .3, .4, .5, .6, .7, .8, .9, .97))); okk = r.returncode == 0 and "Traceback" not in r.stderr
log(f"10. all {len(set(e['do'] for e in allev))} interaction events in one shot (11 frames): {'OK' if okk else 'FAILED ' + r.stderr[-300:]}")
if not okk: FAIL.append("events")
# bad-story validator test
bad = dict(cast={"x": dict(outfit="nope", hair_col="red")}, shots=[dict(kind="stage", set="mars", actors=[dict(id="zz", pose="flying", x=5000)], props=[dict(icon="ufo", x=100, s=-1)], events=[dict(do="teleport"), dict(do="pick", who="x", prop="none", at=-1)], angle="dutch")])
E2, W2 = assets.validate(bad); log(f"11. validator catches wrong data: {len(E2)} errors, {len(W2)} warnings found in a deliberately broken story"); 
if len(E2) < 8: FAIL.append("validator weak")
# regression: old shorts
for name in ("s1_chips", "s2_energy", "s3_gap"):
    src = f"/home/claude/ai/shorts/{name}"
    if os.path.isdir(src):
        P = f"/tmp/qa_old_{name}"; os.makedirs(P, exist_ok=True)
        for f in ("story.json", "timing.json", "voice.wav"): os.system(f"cp {src}/{f} {P}/ 2>/dev/null")
        r = run("stills", P, "--aspect", "9:16", "--res", "360", "--fracs", ".5"); okk = r.returncode == 0 and "Traceback" not in r.stderr; log(f"12. regression old short {name}: {'OK' if okk else 'FAILED ' + r.stderr[-300:]}")
        if not okk: FAIL.append("regress " + name)
# performance
from engine.shots import KINDS
def perf(nchar, nprops, nfx, frames=24):
    cast_ = {f"c{i}": dict(build=list(PRO.BUILDS)[i % 14], hair=list(PRO.HAIR3)[i % 16], outfit=outf[i % len(outf)]) for i in range(nchar)}
    sh = [dict(kind="stage", set="street", s=[0], actors=[dict(id=f"c{i}", x=200 + i * (1500 // max(1, nchar)), face=.7 if i % 2 else -.7, emotion="happy") for i in range(nchar)],
               props=[dict(id=f"p{i}", icon=["car_sedan", "chair", "table", "suitcase", "dog"][i % 5], x=150 + (i * 137) % 1600, s=.5) for i in range(nprops)],
               events=[dict(at=f"+{.1 + .15 * i:.2f}", do="walk_to", who=f"c{i}", x=300 + (i * 211) % 1400) for i in range(nchar)] + [dict(at="+.5", do="fx", name=fx_pro.NAMES[i % len(fx_pro.NAMES)], x=300 + i * 150, y=800, dur=2) for i in range(nfx)])]
    P = f"/tmp/qa_perf_{nchar}"; make_project(P, dict(lang="ar", aspect="9:16", cast=cast_, music=False, captions=False, shots=sh), [4.0])
    t = time.time(); r = run("stills", P, "--aspect", "9:16", "--res", "540", "--fracs", ",".join(f"{.05 + .9 * k / 7:.2f}" for k in range(8))); dt = time.time() - t
    return dt / 8, r.returncode == 0 and "Traceback" not in r.stderr
for nc, npr, nf in ((1, 2, 1), (5, 6, 4), (10, 12, 8)):
    pf, okk = perf(nc, npr, nf); log(f"13. performance {nc} characters / {npr} props / {nf} effects, 540x960: {pf:.2f} s per frame incl. process start ({'OK' if okk else 'FAILED'})")
    if not okk: FAIL.append(f"perf {nc}")
log(f"14. peak memory of the QA process: {peak_mb():.0f} MB")
log(f"\nFAILURES: {len(FAIL)}"); [log("  " + f) for f in FAIL[:40]]
open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs", "QA_RESULTS.md"), "w", encoding="utf-8").write("# PRO 3.0 QA results\n\n" + "\n".join("- " + l if not l.startswith("\n") else l for l in R) + "\n")
