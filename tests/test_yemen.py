"""Yemen documentary kit (engine/yemen.py, yemen2.py, kit_yemen.py, PRO 4.26): the Yemeni roles and dress, the governorates,
the factions and flags, the chapters (cards, strip, YouTube list), the timeline, the fact stamps, the said/then screen,
the alliance that cracks, the fuel/chart/wallet infographics, the 1962 flashback and the 16:9 thumbnail.
Run: python3 -m tests.test_yemen"""
import os, sys, json, shutil, subprocess, tempfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from engine import epic as EP, kit, kit_extra as KX, modern2 as M2, syria2 as SY2, yemen as YE, yemen2 as YE2
ok = []


def check(name, cond, info=""):
    ok.append(bool(cond)); print(("PASS " if cond else "FAIL ") + name + (f"  [{info}]" if info else ""))


# ---------------------------------------------------------------- data
for r in ("abdulmalik", "hussein_houthi", "saleh", "hadi", "houthi_fighter", "yemeni_man", "yemeni_elder", "imam_1962", "republican_officer", "yemeni_woman"):
    check(f"role {r} registered", r in KX.ROLES)
lk = kit.make_look({"role": "yemeni_man"}); check("yemeni_man makes a look", lk is not None)
check("Arabic alias الحوثي -> abdulmalik", YE.YEMEN_ROLES_AR.get("الحوثي") == "abdulmalik")
g = SY2.gov_data("yemen"); ids = {x["id"] for x in g}
check("yemen_gov has 21 governorates", len(g) == 21, len(g))
check("yemen_gov has saada/sanaa/aden/marib", {"saada", "sanaa", "aden", "marib"} <= ids)
check("syria_gov still default", len(SY2.gov_data()) == 14)
check("houthi is red, government green", SY2.PROV_COL["houthi"].upper().startswith("#C8") and SY2.PROV_COL["government"].upper().startswith("#2E"))
for f in ("houthi", "government", "stc", "saleh"): check(f"faction {f}", f in EP.FACTIONS)
for d in ("yemen", "south_yemen", "houthi"): check(f"flag design {d}", d in M2.FLAG_DESIGNS)
check("scenes sanaa/saada/aden", set(YE.SKY_YEMEN) == {"sanaa", "saada", "aden"})
check("chapter names", YE2.chapter_name(0) == "المقدمة" and YE2.chapter_name(3) == "الفصل الثالث" and YE2.chapter_name("end") == "الخاتمة")

# ---------------------------------------------------------------- project (16:9)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = tempfile.mkdtemp(prefix="yemen_t_"); n = 14; d = 3.0
ss = []
for i in range(n):
    t0 = i * d; ws = [{"w": f"كلمة{i}_{k}", "t": t0 + k * d / 6, "e": t0 + (k + 1) * d / 6} for k in range(6)]
    ss.append({"i": i, "text": " ".join(w["w"] for w in ws), "start": t0, "end": t0 + d, "words": ws})
json.dump({"sentences": ss, "duration": n * d}, open(os.path.join(P, "timing.json"), "w"), ensure_ascii=False)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono", "-t", str(n * d), os.path.join(P, "voice.wav")], check=True)
story = {"title": "t", "aspect": "16:9", "lang": "ar", "captions": False,
         "chapters": [{"from": 0, "n": 0, "title": "المقدمة"}, {"from": 1, "n": 1, "title": "البدايات"}, {"from": 5, "n": 3, "title": "صنعاء"}],
         "timeline": {"marks": [{"year": "2004", "at": 2}, {"year": "2014", "label": "دخول صنعاء", "at": 6}, {"year": "2024", "at": 12}]},
         "cast": {"abd": {"role": "abdulmalik"}, "sal": {"role": "saleh"}},
         "shots": [{"kind": "wide", "set": "desert", "skyline": {"city": "sanaa"}, "chars": [{"id": "abd", "x": 960}], "s": [0]},
                   {"kind": "title", "text": " ", "chapter_card": {"n": 1, "title": "البدايات"}, "s": [1]},
                   {"kind": "wide", "set": "desert", "timeline": True, "fact": {"kind": "documented", "at": 0.1, "source": "تقرير"}, "s": [2]},
                   {"kind": "wide", "set": "desert", "contrast": {"first": {"year": "2009", "title": "قال", "text": "نص"}, "then": {"year": "2024", "title": "ثم", "text": "نص"}, "then_at": 0.3}, "s": [3]},
                   {"kind": "wide", "set": "desert", "protest": {"banner": "ساحة التغيير"}, "s": [4]},
                   {"kind": "wide", "set": "desert", "skyline": {"city": "aden"}, "s": [5]},
                   {"kind": "wide", "set": "desert", "dialogue_hall": True, "s": [6]},
                   {"kind": "wide", "set": "desert", "alliance": {"a": "abd", "b": "sal", "at": 0.05, "break_at": 0.5, "label": "تحالف"}, "s": [7]},
                   {"kind": "wide", "set": "desert", "fuel": {"from": 3500, "to": 5000, "at": 0.05}, "s": [8]},
                   {"kind": "wide", "set": "desert", "chart": {"title": "رواتب", "values": [0, 3, 8, 14], "labels": ["a", "b", "c", "d"]}, "s": [9]},
                   {"kind": "wide", "set": "desert", "wallet": {"label": "راتب"}, "s": [10]},
                   {"kind": "wide", "set": "desert", "flashback": {"year": "1962"}, "s": [11]},
                   {"kind": "wide", "set": "desert", "skyline": {"city": "saada"}, "s": [12]},
                   {"kind": "wide", "set": "desert", "s": [13]}],
         "thumbs": {"title": "عبدالملك الحوثي", "sub": "سؤال", "hero": "abd", "city": "sanaa", "flag": "yemen", "badge": "القصة"}}
json.dump(story, open(os.path.join(P, "story.json"), "w"), ensure_ascii=False)

from engine.render import Timeline
tl = Timeline(story, json.load(open(os.path.join(P, "timing.json"))))
txt = YE2.chapters_txt(tl); lines = txt.strip().split("\n")
check("chapters.txt: 3 lines, first 0:00", len(lines) == 3 and lines[0].startswith("0:00"), txt.replace("\n", " | "))
check("chapters.txt: chapter 3 at 0:15", lines[2].startswith("0:15") and "الثالث" in lines[2], lines[2])
check("timeline marks", len(YE2.timeline_marks(tl)) == 3)

r = subprocess.run([sys.executable, "-m", "engine", "stills", P, "--fracs", ".8", "--full"], cwd=ROOT, capture_output=True, text=True)
paths = [l for l in r.stdout.split("\n") if l.endswith(".jpg")]
check("stills of all 14 shots render", r.returncode == 0 and len(paths) == 14, r.stderr[-300:])
if len(paths) == 14:
    import skia
    im = [np.asarray(skia.Image.open(p).toarray())[:, :, :3].astype(int) for p in paths]
    plain = im[13]
    def dif(a, b, box=None):
        if box: x0, y0, x1, y1 = box; a = a[y0:y1, x0:x1]; b = b[y0:y1, x0:x1]
        return int((np.abs(a - b).sum(axis=2) > 40).sum())
    check("16:9 frame", plain.shape[1] > plain.shape[0], plain.shape)
    h, w = plain.shape[:2]
    check("chapter strip on a plain shot (top right)", dif(plain, np.full_like(plain, plain[h // 2, 10]), (int(w * .75), 0, w, int(h * .15))) > 200)
    check("chapter card fills the screen", dif(im[1], plain) > w * h * .5)
    check("timeline + fact stamp drawn", dif(im[2], plain, (0, 0, w, int(h * .3))) > 2000)
    for i, nm in ((3, "contrast"), (4, "protest"), (6, "dialogue hall"), (7, "alliance"), (8, "fuel"), (9, "chart"), (10, "wallet"), (11, "flashback"), (0, "sanaa"), (5, "aden"), (12, "saada")):
        check(f"{nm} drawn", dif(im[i], plain) > 5000, dif(im[i], plain))
    fb = im[11][h // 2:, :]; sat = np.abs(fb[:, :, 0] - fb[:, :, 2]).mean(); sat0 = np.abs(plain[h // 2:, :, 0] - plain[h // 2:, :, 2]).mean()
    check("flashback is sepia (blue/red spread changes)", abs(sat - sat0) > 3, f"{sat:.1f} vs {sat0:.1f}")

r = subprocess.run([sys.executable, "-m", "engine", "chapters", P], cwd=ROOT, capture_output=True, text=True)
check("chapters command writes out/chapters.txt", os.path.exists(os.path.join(P, "out", "chapters.txt")), r.stderr[-200:])
r = subprocess.run([sys.executable, "-m", "engine", "thumbs", P], cwd=ROOT, capture_output=True, text=True)
tp = [f for f in os.listdir(os.path.join(P, "out", "thumbs"))] if os.path.isdir(os.path.join(P, "out", "thumbs")) else []
check("16:9 thumbnail", any(f.endswith("_16x9.png") for f in tp), (r.stdout + r.stderr)[-300:])
if tp:
    import skia
    ti = skia.Image.open(os.path.join(P, "out", "thumbs", [f for f in tp if f.endswith("_16x9.png")][0]))
    check("thumbnail is 1280x720", (ti.width(), ti.height()) == (1280, 720))

shutil.rmtree(P, ignore_errors=True)
print(f"\n{sum(ok)}/{len(ok)} passed"); sys.exit(0 if all(ok) else 1)
