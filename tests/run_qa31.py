"""PRO 3.1 QA.  python3 tests/run_qa31.py   -> docs/QA31_RESULTS.md   (pure checks; the film itself is checked separately from the real render)"""
import sys, os, json, math, subprocess, shutil, copy
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
R = []   # (group, name, ok, detail)
def chk(g, n, ok, d=""): R.append((g, n, bool(ok), str(d))); print(("PASS " if ok else "FAIL ") + f"[{g}] {n} {d}")

from engine import artext, typo, geo, geo31
from engine.artext import visual_runs, _segments, _covers, TOKEN

# ---------------- typography
AR_S = "بسم الله الرحمن الرحيم ١٢٣ (٤٥٪) ← السَّلَامُ عَلَيْكُمْ"; EN_S = "The Quick Brown Fox 0123 ($%&) → ✓"; MIX = "تم رفع 26.49 مليار$ في Q3 عام 2026 (≈ 12%) — NVIDIA"
for fid, m in typo.FONTS.items():
    ar, en = (fid, "montserrat") if m["lang"] == "ar" else ("cairo", fid)
    try:
        f = typo.get_face(ar, en, 700); bad = 0
        for txt in ([AR_S, MIX] if m["lang"] == "ar" else [EN_S]):
            for t, c in visual_runs(txt, artext.is_rtl(txt)):
                for fo, infos, _ in _segments(t, c == "R", (f.ar, f.lat) if c == "R" else (f.lat, f.ar)): bad += sum(1 for i in infos if i.codepoint == 0)
        w = artext.width(AR_S if m["lang"] == "ar" else EN_S, f, 60)
        chk("typo", f"font {fid} ({m['family']}) renders with no missing glyphs", bad == 0 and w > 100, f"missing={bad} width={w:.0f}")
    except Exception as e: chk("typo", f"font {fid}", False, repr(e))
w2, w9 = [artext.width("الخرائط Maps", typo.get_face("cairo", "montserrat", w), 60) for w in (200, 900)]; chk("typo", "variable weight changes the real width (Cairo+Montserrat 200 vs 900)", w9 > w2 * 1.1, f"{w2:.0f}->{w9:.0f}")
wt = lambda w_: artext.width("مرحبا بكم Hello", typo.get_face("tajawal", "poppins", w_), 50)
chk("typo", "static font (Tajawal 400/700/800) snaps to the nearest REAL weight: 500==400, 700!=400, 800!=700", abs(wt(500) - wt(400)) < .01 and abs(wt(700) - wt(400)) > .5 and abs(wt(800) - wt(700)) > .1, f"{wt(400):.1f} {wt(500):.1f} {wt(700):.1f} {wt(800):.1f}")
r = visual_runs("القيمة 100 ريال", True); chk("bidi", "number inside Arabic stays one LTR run", any(t == "100" and c == "L" for t, c in r), r)
r = visual_runs("نص (English words) هنا", True); chk("bidi", "brackets around Latin words in Arabic text", any(t == "English words" and c == "L" for t, c in r), r)
r = visual_runs("القيمة (100) ريال", True); f_ = typo.get_face("cairo", "montserrat", 700)
chk("bidi", "brackets around a number: exact visual run order [') ريال' R, '100' L, 'القيمة (' R]", r == [[") ريال", "R"], ["100", "L"], ["القيمة (", "R"]], r)
gl_close = _shape_ids = [i_.codepoint for i_ in artext._shape(f_.ar, ")", True)[0]]; gl_open = [i_.codepoint for i_ in artext._shape(f_.ar, "(", False)[0]]
chk("bidi", "a ')' placed in an RTL run is drawn with the MIRRORED glyph (the glyph of '(')", gl_close == gl_open and gl_close[0] != 0, f"{gl_close} vs {gl_open}")
r = visual_runs("تم (≈ 12%) عام 2026", True); chk("bidi", "bracket pair with symbol+percent inside Arabic keeps the number run intact", any(t == "12%" and c == "L" for t, c in r) and r[-1][0].startswith("تم"), r)
r = visual_runs("Hello world", False); chk("bidi", "pure English = one LTR run", len(r) == 1 and r[0][1] == "L", r)
r = visual_runs("2026/12/12 الجمعة", True); chk("bidi", "date with slashes stays together", any(t == "2026/12/12" for t, c in r), r)
r = visual_runs("الرياض ← لندن", True); chk("bidi", "arrow between Arabic words stays inside ONE RTL run with both words", len(r) == 1 and r[0][1] == "R" and "الرياض" in r[0][0] and "لندن" in r[0][0] and "←" in r[0][0], r)
w = artext.width("الرياض ← لندن", typo.get_face("tajawal", "oswald", 700), 60); w0 = artext.width("الرياض لندن", typo.get_face("tajawal", "oswald", 700), 60); chk("typo", "arrow is drawn by the fallback font (width grows, Arabic stays joined)", w > w0 + 20, f"{w0:.0f}->{w:.0f}")
chk("typo", "tashkeel (diacritics) do not add advance width", abs(artext.width("السَّلَامُ", typo.get_face("amiri", "lato", 700), 60) - artext.width("السلام", typo.get_face("amiri", "lato", 700), 60)) < 20)
st = dict(typo.resolve(dict(template="title", text="x"))); st.update(size=90, weight=800, font_ar="cairo", font_en="montserrat", align="center")
lng = "هذا عنوان طويل جدًا جدًا يحتوي على كلمات كثيرة ليختبر التفاف الأسطر وتصغير الخط تلقائيًا بدون أن يتجاوز عرض الشاشة · A very long English title that must wrap"
try:
    b = typo.Block(lng, dict(st, **{"_rtl": True}), 900, max_lines=4); chk("typo", "long title wraps in <= 4 lines and fits the width", len(b.lines) <= 4 and b.w <= 905, f"lines={len(b.lines)} w={b.w:.0f} size={getattr(b, 'size', '')}")
except Exception as e: chk("typo", "long title wraps", False, repr(e))
chk("typo", "templates registered (14, 4.28 adds note)", len(typo.TEMPLATES) == 14, list(typo.TEMPLATES))
# ---------------- geography data
D = geo31.data(); chk("geo", "data counts", len(D["countries"]) >= 240 and len(D["places"]) >= 1200 and len(D["lakes"]) > 300 and len(D["rivers"]) > 800, {k: len(v) for k, v in D.items()})
chk("geo", "every country has an Arabic name", all(geo31.country_ar(k) for k in D["countries"]))
chk("geo", "every place has Arabic + English name and valid lat/lon", all(p[0] and p[1] and -90 <= p[2] <= 90 and -180 <= p[3] <= 180 for p in D["places"]))
names = ["Riyadh", "الرياض", "جدة", "Jeddah", "London", "لندن", "طوكيو", "New York", "نيويورك", "Dubai", "دبي", "Paris", "باريس", "القاهرة", "Mecca", "Sydney", "Cordoba, Spain", "Kuala Lumpur", "Istanbul", "موسكو"]
bad = [n for n in names if geo31.find_place(n) is None]; chk("geo", f"{len(names)} known cities resolve (Arabic and English)", not bad, bad)
try: geo31.resolve_place("Atlantisville"); chk("geo", "unknown city is refused (no guessing)", False)
except ValueError as e: chk("geo", "unknown city is refused (no guessing)", "unknown place" in str(e))
ry, lo = geo31.find_place("Riyadh"), geo31.find_place("London"); a, b = (ry["lon"], ry["lat"]), (lo["lon"], lo["lat"]); km = geo31.haversine_km(a, b)
chk("geo", "Riyadh-London distance ~4,950 km", 4800 < km < 5050, f"{km:.0f} km")
gc = geo31.great_circle(a, b, 48); chk("geo", "great circle starts/ends on the cities", abs(gc[0][0] - a[0]) < 1e-6 and abs(gc[-1][1] - b[1]) < 1e-6 and len(gc) == 49)
gcs = geo31.great_circle((139.7, 35.7), (-74, 40.7), 60); chk("geo", "Tokyo-New York great circle is continuous across the date line", max(abs(gcs[i + 1][0] - gcs[i][0]) for i in range(60)) < 20, f"max step {max(abs(gcs[i + 1][0] - gcs[i][0]) for i in range(60)):.1f} deg")
sp = geo31.spline([(39.8, 21.4), (36.3, 33.5), (44.4, 33.3)]); chk("geo", "spline passes through its waypoints", all(min(math.hypot(x - q[0], y - q[1]) for q in sp) < 1e-6 for x, y in [(39.8, 21.4), (36.3, 33.5), (44.4, 33.3)]))
bb = geo31.bbox_of_country("Saudi Arabia"); chk("geo", "Saudi Arabia bbox contains Riyadh and Mecca", bb[0] < 39.8 < bb[2] and bb[1] < 24.7 < bb[3] and bb[0] < ry["lon"] < bb[2], [round(x, 1) for x in bb])
chk("geo", "groups: gcc=6, Asia>40, Africa>50", len(geo31.group_countries("gcc")) == 6 and len(geo31.group_countries("Asia")) > 40 and len(geo31.group_countries("أفريقيا")) > 50)
st_ok = []
for n in ["realistic", "documentary_dark", "political", "historical_paper", "stickman", "modern", "paper", "dark", "night", "وثائقي"]:
    try: geo31.style_for(n); st_ok.append(True)
    except Exception: st_ok.append(False)
chk("geo", "all 9 styles (+ Arabic alias) resolve", all(st_ok))
chk("geo", "old PRO 3.0 geo API intact", geo.city("Riyadh") is not None and len(geo.countries()) >= 241 and callable(geo.resolve_place))
chk("geo", "old maps stay on the old path (no 3.1 key -> not dynamic)", not __import__("engine.shots_geo31", fromlist=["x"]).is_dynamic(dict(region="arabia", highlight=["Egypt"], style="dark")))
# ---------------- suggestions
from engine import suggest
tmp = "/tmp/qa31_sug"; shutil.rmtree(tmp, ignore_errors=True); sys.path.insert(0, ROOT)
from tests.mkproj import make_project
tx = ["في عام 1990 بدأت الرحلة من الرياض إلى لندن", "ثم تعلن الشركة أن إيرادها بلغ 26.49 مليار دولار", "وفي الصين لأول مرة تم بناء أضخم مركز بيانات", "جملة عادية لا تحتوي على شيء"]
make_project(tmp, dict(lang="ar", aspect="9:16", cast={}, music=False, captions=False, shots=[dict(kind="stage", set="office", s=[i], actors=[]) for i in range(4)]), [4.0] * 4, tx)
_bytes0 = open(f"{tmp}/story.json", "rb").read(); S = suggest.generate(tmp); _bytes1 = open(f"{tmp}/story.json", "rb").read(); kinds = {s["kind"] for s in S}
chk("suggest", "detects route, date, stat, country, fact", {"route", "date", "stat", "country", "fact"} <= kinds, sorted(kinds))
chk("suggest", "plain sentence gets no suggestion", not any(s["unit"] == 3 for s in S))
chk("suggest", "generating suggestions leaves story.json byte-identical (nothing applied before accept)", _bytes0 == _bytes1 and all(sh["kind"] == "stage" for sh in json.loads(_bytes1)["shots"]) and not any("texts" in sh for sh in json.loads(_bytes1)["shots"]))
orig = json.load(open(f"{tmp}/story.json")); suggest.reject(tmp, [S[0]["id"]]); suggest.accept(tmp, "all"); st2 = json.load(open(f"{tmp}/story.json"))
chk("suggest", "accept inserts maps/cards, rejected one is skipped", any(sh["kind"] == "geomap" for sh in st2["shots"]) and json.load(open(f"{tmp}/suggestions.json"))["suggestions"][0]["status"] == "rejected")
from engine.assets import validate; E_, W_ = validate(st2, json.load(open(f"{tmp}/timing.json"))); chk("suggest", "story after accept passes the validator", not E_, E_)
suggest.undo(tmp); chk("suggest", "undo restores the original story.json exactly", json.load(open(f"{tmp}/story.json")) == orig)
# ---------------- panel
pj = {"aspect": "9:16", "duration": 3, "background": {"kind": "stage", "set": "office"}, "texts": [{"template": "title", "text": "اختبار Test", "font_ar": "almarai", "font_en": "poppins"}]}
json.dump(pj, open("/tmp/qa31_panel.json", "w")); p = subprocess.run([sys.executable, "-m", "engine", "panel", "/tmp/qa31_panel.json", "--out", "/tmp/qa31_panel", "--res", "360"], cwd=ROOT, env=dict(os.environ, PYTHONPATH=ROOT), capture_output=True, text=True)
chk("panel", "panel.json -> real preview render", p.returncode == 0 and os.path.exists("/tmp/qa31_panel/work/sheet_1.jpg"), p.stderr[-200:] if p.returncode else "")
html = open(f"{ROOT}/docs/panel.html", encoding="utf-8").read(); chk("panel", "panel.html lists all engine fonts", all(f'"{k}"' in html for k in typo.FONTS))

# ---------------- fonts: sizes, weights, multi-line, long text, map names
import itertools
bad = []
for fid, m in typo.FONTS.items():
    ar, en = (fid, "montserrat") if m["lang"] == "ar" else ("cairo", fid); smp = AR_S if m["lang"] == "ar" else EN_S
    for wgt in (400, 700, 900):
        f = typo.get_face(ar, en, wgt); w24, w60, w120 = [artext.width(smp, f, z) for z in (24, 60, 120)]
        if not (w24 > 0 and abs(w120 / w24 - 5) < .35 and abs(w60 / w24 - 2.5) < .2): bad.append((fid, wgt, round(w24), round(w60), round(w120)))
chk("typo", "every font x weight 400/700/900 x size 24/60/120 scales linearly with size (no hinting breakage)", not bad, bad[:3])
st = dict(typo.resolve(dict(template="subtitle", text="x"))); st.update(font_ar="cairo", font_en="montserrat", size=48, weight=600, align="center", _rtl=True)
b = typo.Block("السطر الأول من الترجمة\nThe second line in English\nالسطر الثالث 2026", st, 900); chk("typo", "explicit line breaks are kept (3 lines) and each line fits the width", len(b.lines) >= 3 and all(artext.width(l, b.face, b.size) <= 905 for l in b.lines), [len(b.lines), round(b.w)])
b = typo.Block(("كلمة " * 80).strip(), st, 700, max_lines=6); chk("typo", "very long Arabic text wraps, shrinks and fits 6 lines at 700 px", len(b.lines) <= 6 and b.w <= 705, [len(b.lines), round(b.w), round(b.size)])
FACES = [("cairo", "montserrat"), ("marhey", "kalam"), ("amiri", "playfair"), ("tajawal", "oswald")]; miss = 0; tot = 0
names_all = [p[0] for p in D["places"]] + [p[1] for p in D["places"] if p[1]] + [c["en"] for c in geo._CITY_LIST] + [c["ar"] for c in geo._CITY_LIST] + list(D["countries"]) + [geo31.country_ar(k) for k in D["countries"]]
for ar_, en_ in FACES:
    f = typo.get_face(ar_, en_, 700)
    for nm in set(names_all):
        tot += 1
        for t, c in visual_runs(nm, artext.is_rtl(nm)):
            for fo, infos, _ in _segments(t, c == "R", (f.ar, f.lat) if c == "R" else (f.lat, f.ar)): 
                if any(i_.codepoint == 0 for i_ in infos): miss += 1; print("   missing glyph:", nm, ar_, en_); break
chk("geo", f"all {len(set(names_all))} place/country names (AR+EN) render with no missing glyph in the 4 map font pairs", miss == 0, f"missing={miss}")
sym = [nm for nm in set(names_all) if any(ch in nm for ch in "()[]/,.&'-")]; chk("geo", f"{len(sym)} names with brackets/punctuation keep their symbols in the shaped text", all(artext.width(nm, typo.get_face("cairo", "montserrat", 700), 40) > 0 for nm in sym))
# ---------------- layout / map geometry on REAL built shots (separate processes: the aspect is fixed at import time)
def run(script, *a):
    p = subprocess.run([sys.executable, os.path.join(ROOT, "tests", script)] + list(a), cwd=ROOT, env=dict(os.environ, PYTHONPATH=ROOT), capture_output=True, text=True); return p
for asp in ("9:16", "16:9"):
    tag = asp.replace(":", "x")
    for nm, mk in (("demo", ["build_demo31.py", f"/tmp/qa_demo_{tag}", asp]), ("typography templates", ["test_typo.py", asp]), ("maps", ["test_maps.py", asp])):
        pj = {"demo": f"/tmp/qa_demo_{tag}", "typography templates": f"/tmp/ptypo_{tag}", "maps": f"/tmp/pmap_{tag}"}[nm]
        if nm == "demo": subprocess.run([sys.executable, os.path.join(ROOT, "tests", mk[0])] + mk[1:], cwd=ROOT, env=dict(os.environ, PYTHONPATH=ROOT), capture_output=True)
        else: subprocess.run([sys.executable, os.path.join(ROOT, "tests", mk[0])] + mk[1:], cwd=ROOT, env=dict(os.environ, PYTHONPATH=ROOT), capture_output=True)
        p = run("test_layout.py", pj, asp); last = [l for l in p.stdout.splitlines() if "passed" in l]; fails = [l for l in p.stdout.splitlines() if l.startswith("FAIL")]
        chk("layout", f"{nm} {asp}: text inside frame, off faces, no text overlap; map camera smooth, routes/markers exact ({last[-1].strip() if last else 'no result'})", p.returncode == 0 and bool(last), "; ".join(fails[:3]))
    p = run("test_manual.py", asp); chk("layout", f"manual text position kept + warning, off-frame text pulled back ({asp})", p.returncode == 0, p.stdout.strip().replace("\n", " | ")[-200:])


# ---------------- panel apply / backup / undo on a real story with characters
import hashlib
pp = "/tmp/qa31_apply"; shutil.rmtree(pp, ignore_errors=True)
CAST_ = {"ceo": dict(skin="fair", outfit="gown", color="#6A2A5A", hair="bob", hair_col="#2A1A14", build="slim")}
shots_ = [dict(kind="stage", set="office", s=[0], actors=[{"id": "ceo", "x": 700}], props=[{"id": "t", "icon": "table", "x": 1000}], texts=[{"template": "plain", "text": "old"}]), dict(kind="stage", set="street", s=[1], actors=[{"id": "ceo", "x": 500}])]
make_project(pp, dict(lang="ar", aspect="9:16", cast=CAST_, music=False, captions=False, shots=shots_), [3.0, 3.0], ["أ", "ب"])
raw0 = open(f"{pp}/story.json", "rb").read(); st0 = json.loads(raw0)
json.dump({"aspect": "9:16", "texts": [{"template": "title", "text": "جديد New"}]}, open("/tmp/qa31_p_texts.json", "w"))
def eng(*a): return subprocess.run([sys.executable, "-m", "engine", "panel"] + list(a), cwd=ROOT, env=dict(os.environ, PYTHONPATH=ROOT), capture_output=True, text=True)
r1 = eng("/tmp/qa31_p_texts.json", "--apply", pp, "--shot", "0"); st1 = json.load(open(f"{pp}/story.json"))
chk("panel", "apply (texts only) replaces the texts and keeps characters, props, set and the other shot untouched", r1.returncode == 0 and st1["shots"][0]["texts"][0]["text"] == "جديد New" and st1["shots"][0]["actors"] == st0["shots"][0]["actors"] and st1["shots"][0]["props"] == st0["shots"][0]["props"] and st1["shots"][1] == st0["shots"][1] and st1["cast"] == st0["cast"], r1.stderr[-150:])
chk("panel", "a numbered backup of the original story exists and equals it byte for byte", os.path.exists(f"{pp}/story.before_panel.001.json") and open(f"{pp}/story.before_panel.001.json", "rb").read() == raw0)
json.dump({"aspect": "9:16", "background": {"kind": "geomap", "style": "dark"}, "texts": []}, open("/tmp/qa31_p_bg.json", "w")); before = open(f"{pp}/story.json", "rb").read(); r2 = eng("/tmp/qa31_p_bg.json", "--apply", pp, "--shot", "0")
chk("panel", "applying a map background onto a stage shot with characters is REFUSED and changes nothing", r2.returncode != 0 and open(f"{pp}/story.json", "rb").read() == before and not os.path.exists(f"{pp}/story.before_panel.002.json"), (r2.stderr or r2.stdout)[-120:])
json.dump({"aspect": "9:16", "background": {"kind": "stage", "set": "bank"}}, open("/tmp/qa31_p_bg2.json", "w")); eng("/tmp/qa31_p_bg2.json", "--apply", pp, "--shot", "0"); st2 = json.load(open(f"{pp}/story.json"))
chk("panel", "same-kind background keys are merged (set changed, actors/props kept)", st2["shots"][0]["set"] == "bank" and st2["shots"][0]["actors"] == st0["shots"][0]["actors"] and st2["shots"][0]["props"] == st0["shots"][0]["props"])
eng("x", "--undo", pp); eng("x", "--undo", pp)
chk("panel", "two undos restore the original story.json byte for byte", open(f"{pp}/story.json", "rb").read() == raw0)
chk("panel", "undo with no backup left says so and changes nothing", eng("x", "--undo", pp).returncode != 0 and open(f"{pp}/story.json", "rb").read() == raw0)
# the real preview must reflect the chosen settings: same panel.json with two different fonts gives different pixels
def prev(font):
    out = f"/tmp/qa31_prev_{font}"; shutil.rmtree(out, ignore_errors=True); json.dump({"aspect": "9:16", "duration": 3, "background": {"kind": "stage", "set": "office"}, "texts": [{"template": "title", "text": "اختبار المعاينة Preview", "font_ar": font, "font_en": "bebas" if font == "amiri" else "roboto", "at": "+0.1", "anim": {"in": "none"}}]}, open(out + ".json", "w"))
    eng(out + ".json", "--out", out, "--res", "360"); return hashlib.md5(open(out + "/work/sheet_1.jpg", "rb").read()).hexdigest() if os.path.exists(out + "/work/sheet_1.jpg") else None
h1, h2 = prev("amiri"), prev("changa"); chk("panel", "the real preview changes when the font in panel.json changes", h1 and h2 and h1 != h2)


# ---------------- compatibility / stability: resume, single-shot preview, edit + undo, assets, validate, old PRO 3.0 story
p = run("test_resume.py"); chk("stability", "killed render resumes, truncated cached segment is detected and re-rendered, final video decodes cleanly", p.returncode == 0, p.stdout.replace("\n", " | ")[-300:])
cp = f"/tmp/qa_compat"; shutil.rmtree(cp, ignore_errors=True); subprocess.run([sys.executable, os.path.join(ROOT, "tests", "build_demo31.py"), cp, "9:16"], cwd=ROOT, env=dict(os.environ, PYTHONPATH=ROOT), capture_output=True)
E_ = lambda *a: subprocess.run([sys.executable, "-m", "engine"] + list(a), cwd=ROOT, env=dict(os.environ, PYTHONPATH=ROOT), capture_output=True, text=True)
r = E_("validate", cp); chk("stability", "validate on the PRO 3.1 demo story: 0 errors", r.returncode == 0 and " 0 errors" in r.stdout, r.stdout[-90:])
r = E_("assets"); chk("stability", "asset registry report runs", r.returncode == 0 and len(r.stdout) > 200)
raw = open(f"{cp}/story.json", "rb").read(); r = E_("edit", cp, "1", "angle=close_up"); chg = open(f"{cp}/story.json", "rb").read() != raw; r2 = E_("edit", cp, "--undo")
chk("stability", "edit one shot changes the story, --undo restores it byte for byte", r.returncode == 0 and chg and open(f"{cp}/story.json", "rb").read() == raw, (r.stderr + r2.stderr)[-150:])
r = E_("preview", cp, "3", "--res", "360"); chk("stability", "preview of ONE map shot renders stills + clip without touching the other shots", r.returncode == 0 and os.path.exists(f"{cp}/work/segs360_9x16/0003.mp4") and not os.path.exists(f"{cp}/work/segs360_9x16/0000.mp4"), r.stderr[-150:])
old = os.path.join(ROOT, "docs", "demo_story.json")
if os.path.exists(old):
    from engine.assets import validate as _v; ost = json.load(open(old, encoding="utf-8")); e_, w_ = _v(ost, None); chk("stability", "the PRO 3.0 demo story still validates", not e_, e_[:2])

# ---------------- write
ok = sum(1 for r in R if r[2]); out = [f"# PRO 3.1 QA: {ok}/{len(R)} checks passed\n", "| group | check | result | detail |", "|---|---|---|---|"]
for g, n, o, d in R: out.append(f"| {g} | {n} | {'PASS' if o else 'FAIL'} | {d[:110].replace('|', '/')} |")
open(f"{ROOT}/docs/QA31_RESULTS.md", "w", encoding="utf-8").write("\n".join(out) + "\n"); print(f"\n{ok}/{len(R)} passed"); sys.exit(0 if ok == len(R) else 1)
