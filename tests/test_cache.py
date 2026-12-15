"""Cache: only the shot that changed is re-rendered; nothing stale is reused after a story change, a caption change or an engine-code change.  python3 tests/test_cache.py"""
import sys, os, subprocess, shutil, glob, json, time, hashlib
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
from tests.mkproj import make_project
P = "/tmp/qa31_cache"; shutil.rmtree(P, ignore_errors=True); R = []
def chk(n, ok, d=""): R.append(bool(ok)); print(("PASS " if ok else "FAIL ") + n + (f"  [{d}]" if d else ""))
shots = [dict(kind="stage", set=s, s=[i], actors=[], texts=[{"template": "title", "text": f"مشهد {i}"}]) for i, s in enumerate(["office", "street", "home"])]
make_project(P, dict(lang="ar", aspect="9:16", cast={}, music=False, captions=True, shots=shots), [2.0] * 3, ["أ ب", "ج د", "هـ و"])
env = dict(os.environ, PYTHONPATH=ROOT); cmd = [sys.executable, "-m", "engine", "render", P, "--jobs", "2", "--res", "360"]
def render(): return subprocess.run(cmd, cwd=ROOT, env=env, capture_output=True, text=True)
def stamps(): return {os.path.basename(f): os.stat(f).st_mtime_ns for f in glob.glob(P + "/work/seg*/*.mp4")}
def vid(): return hashlib.md5(open(P + "/work/video.mp4", "rb").read()).hexdigest()
render(); a = stamps(); v0 = vid(); chk("first render makes 3 segments", len(a) == 3, len(a))
time.sleep(1.1); r = render(); b = stamps(); chk("second render reuses all 3 (cached)", a == b and "cached" in r.stdout)
st = json.load(open(P + "/story.json")); st["shots"][1]["texts"][0]["text"] = "تغيّر النص"; json.dump(st, open(P + "/story.json", "w"), ensure_ascii=False)
time.sleep(1.1); render(); c = stamps(); ch = [k for k in c if c[k] != b.get(k)]; chk("changing one shot's text re-renders exactly that shot", len(ch) == 1, ch)
tj = json.load(open(P + "/timing.json")); tj["sentences"][2]["text"] = "كلمة جديدة تمامًا"; json.dump(tj, open(P + "/timing.json", "w"), ensure_ascii=False)
time.sleep(1.1); render(); d = stamps(); ch2 = [k for k in d if d[k] != c.get(k)]; chk("changing a caption text re-renders that shot (no stale caption)", len(ch2) >= 1, ch2)
src = ROOT + "/engine/typo.py"; orig = open(src, "rb").read()
try:
    open(src, "ab").write(b"\n# cache test marker\n"); time.sleep(1.1); render(); e = stamps(); ch3 = [k for k in e if e[k] != d.get(k)]
    chk("an engine code change invalidates every cached segment", len(ch3) == 3, ch3)
finally: open(src, "wb").write(orig)
print(f"\n{sum(R)}/{len(R)} passed"); sys.exit(0 if all(R) else 1)
