"""4.27: every test in one command.   python3 tests/run_all.py [--quick] [-j N] [-k WORD]

Runs each tests/test_*.py in its own process (the aspect / resolution are fixed at import time, so they cannot share one),
then the two QA suites (run_qa.py: every character / icon / set / angle / fx draws; run_qa31.py: typography, maps, layout,
panel - it also drives test_layout.py and test_manual.py with the projects they need), then test_res_invariance.py on a
small demo project.  Prints one line per test and a one-line summary; exit code 1 if anything failed.

  --quick   skip the two QA suites and the 360p-vs-1080p check (about a third of the time)
  -j N      run N tests at once (default: half the CPU cores; the renders inside already use the other cores)
  -k WORD   only the tests whose file name contains WORD
"""
import sys, os, subprocess, time, glob, argparse, shutil, tempfile
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NEEDS_ARGS = {"test_layout.py", "test_manual.py", "test_res_invariance.py"}   # driven below / by run_qa31 with a project


def run(cmd, timeout):
    t0 = time.time()
    try:
        p = subprocess.run([sys.executable] + cmd, cwd=ROOT, env=dict(os.environ, PYTHONPATH=ROOT), capture_output=True, text=True, timeout=timeout)
        rc, out = p.returncode, (p.stdout + p.stderr)
    except subprocess.TimeoutExpired as e:
        rc, out = -9, f"TIMEOUT after {timeout}s\n" + ((e.stdout or b"").decode("utf-8", "replace") if isinstance(e.stdout, bytes) else (e.stdout or ""))
    lines = [l for l in out.strip().splitlines() if l.strip() and "Fontconfig" not in l]
    return rc, time.time() - t0, lines


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--quick", action="store_true"); ap.add_argument("-j", type=int, default=max(1, (os.cpu_count() or 2) // 2)); ap.add_argument("-k", default="")
    a = ap.parse_args()
    jobs = [(os.path.basename(f), ["tests/" + os.path.basename(f)], 900) for f in sorted(glob.glob(os.path.join(ROOT, "tests", "test_*.py"))) if os.path.basename(f) not in NEEDS_ARGS]
    if not a.quick: jobs += [("run_qa.py", ["tests/run_qa.py"], 1800), ("run_qa31.py", ["tests/run_qa31.py"], 1800)]
    if a.k: jobs = [j for j in jobs if a.k in j[0]]
    t0 = time.time(); res = {}
    print(f"running {len(jobs)} test files, {a.j} at a time ...", flush=True)
    with ThreadPoolExecutor(a.j) as ex:
        futs = {ex.submit(run, cmd, to): nm for nm, cmd, to in jobs}
        for f in futs:
            nm = futs[f]; rc, dt, lines = f.result(); res[nm] = (rc, lines)
            print(f"{'PASS' if rc == 0 else 'FAIL'}  {nm:<28} {dt:6.1f}s  {(lines[-1] if lines else '')[:96]}", flush=True)
            if rc != 0:
                for l in [l for l in lines if l.startswith("FAIL") or "Error" in l or "Traceback" in l][:6] or lines[-6:]: print("        " + l[:160])
    if not a.quick and (not a.k or "res_inv" in a.k):   # 360p vs 1080p: the same picture (needs a built project)
        tmp = tempfile.mkdtemp(prefix="ts_resinv_")
        try:
            subprocess.run([sys.executable, "tests/build_demo31.py", tmp, "9:16"], cwd=ROOT, env=dict(os.environ, PYTHONPATH=ROOT), capture_output=True)
            rc, dt, lines = run(["tests/test_res_invariance.py", tmp, "9:16", "0,1,2"], 900); res["test_res_invariance.py"] = (rc, lines)
            print(f"{'PASS' if rc == 0 else 'FAIL'}  {'test_res_invariance.py':<28} {dt:6.1f}s  {(lines[-1] if lines else '')[:96]}", flush=True)
        finally: shutil.rmtree(tmp, ignore_errors=True)
    bad = [n for n, (rc, _) in res.items() if rc != 0]
    print(f"\n{len(res) - len(bad)}/{len(res)} passed in {time.time() - t0:.0f}s" + (f"  -  FAILED: {', '.join(bad)}" if bad else "  -  ALL GOOD"))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
