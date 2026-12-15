"""Interrupted render must be resumable and must never keep a truncated segment.   python3 tests/test_resume.py"""
import sys, os, subprocess, signal, time, shutil, glob, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
from tests.mkproj import make_project
P = "/tmp/qa31_resume"; shutil.rmtree(P, ignore_errors=True)
shots = [dict(kind="stage", set=s, s=[i], actors=[], texts=[{"template": "title", "text": f"مشهد {i}"}]) for i, s in enumerate(["office", "street", "home", "bank"])]
make_project(P, dict(lang="ar", aspect="9:16", cast={}, music=False, captions=False, shots=shots), [3.0] * 4, ["أ"] * 4)
env = dict(os.environ, PYTHONPATH=ROOT); cmd = [sys.executable, "-m", "engine", "render", P, "--jobs", "2", "--res", "360"]
p = subprocess.Popen(cmd, cwd=ROOT, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True); t0 = time.time()
while time.time() - t0 < 60 and len(glob.glob(P + "/work/seg*/*.ok")) < 1: time.sleep(.5)
os.killpg(p.pid, signal.SIGKILL); time.sleep(1.5)
segs = glob.glob(P + "/work/seg*/"); sd = segs[0]; done = sorted(glob.glob(sd + "*.ok"))
res = []
res.append(("killed render left at least one finished segment", len(done) >= 1))
if done:   # simulate a truncated but stamped segment
    seg = done[0][:-3]; open(seg, "r+b").truncate(os.path.getsize(seg) // 3)
r = subprocess.run(cmd, cwd=ROOT, env=env, capture_output=True, text=True)
res.append(("resumed render finishes", r.returncode == 0 and os.path.exists(P + "/work/video.mp4")))
d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", P + "/work/video.mp4"], capture_output=True, text=True).stdout.strip() or 0)
sumd = sum(float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout.strip()) for f in sorted(glob.glob(sd + "0*.mp4")))
res.append((f"final video length {d:.2f} s = sum of its 4 segments {sumd:.2f} s (timing 12 s + closing tail)", abs(d - sumd) < .2 and d >= 12.0))
dec = subprocess.run(["ffmpeg", "-v", "error", "-i", P + "/work/video.mp4", "-f", "null", "-"], capture_output=True, text=True); res.append(("the whole final video decodes without a single error", dec.stderr.strip() == ""))
res.append(("no leftover tmp files", not glob.glob(sd + "*tmp*")))
for n, o in res: print(("PASS " if o else "FAIL ") + n)
sys.exit(0 if all(o for _, o in res) else 1)
