"""Same frame at 360p and 1080p must be the same picture (positions of text / map items do not move with resolution).  python3 tests/test_res_invariance.py PROJECT ASPECT SHOTS"""
import sys, os, subprocess, glob, shutil
import numpy as np
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P, asp, shots = sys.argv[1], sys.argv[2], sys.argv[3]; env = dict(os.environ, PYTHONPATH=ROOT); res = {}
for r in (360, 1080):
    out = []
    subprocess.run([sys.executable, "-m", "engine", "stills", P, "--shots", shots, "--fracs", ".7", "--full", "--res", str(r), "--aspect", asp], cwd=ROOT, env=env, capture_output=True)
    fs = sorted(glob.glob(f"{P}/work/still_*.jpg")); res[r] = [Image.open(f).convert("RGB") for f in fs]
    for f in fs: os.remove(f)
fail = 0
for a, b in zip(res[360], res[1080]):
    b2 = b.resize(a.size, Image.LANCZOS); x = np.asarray(a, float); y = np.asarray(b2, float); mse = ((x - y) ** 2).mean(); psnr = 99 if mse == 0 else 10 * np.log10(255 ** 2 / mse)
    ok = psnr > 24 and abs(a.size[0] / a.size[1] - b.size[0] / b.size[1]) < .01; fail += not ok
    print(("PASS " if ok else "FAIL ") + f"[{asp}] 360p vs 1080p {a.size} vs {b.size}: PSNR {psnr:.1f} dB")
sys.exit(1 if fail or not res[360] else 0)
