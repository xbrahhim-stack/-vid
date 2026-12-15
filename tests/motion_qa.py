"""Automatic motion QA for a rendered test video.  python3 tests/motion_qa.py video.mp4 project_dir -> markdown table
Per shot: object mask = |frame - clean background frame| (the vehicle enters at +0.5 s).  Reports: wheel/animation energy, centroid travel + speed steadiness, mask-area jitter (detail stability), flicker count."""
import sys, os, json, subprocess
import numpy as np, cv2
vid, proj = sys.argv[1], sys.argv[2]
tl = json.load(open(f"{proj}/timing.json", encoding="utf-8"))["sentences"]; cap = cv2.VideoCapture(vid); fps = cap.get(cv2.CAP_PROP_FPS); n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
frames = []
while True:
    ok, f = cap.read()
    if not ok: break
    frames.append(cv2.resize(f, (640, 360)).astype(np.int16))
print(f"| shot | frames | object visible | x travel px (640 wide) | speed steadiness (cv) | mask area jitter | animation energy | flicker frames | verdict |\n|---|---|---|---|---|---|---|---|---|")
for k, u in enumerate(tl):
    a = int(u["start"] * fps) + 2; b = min(int(u["end"] * fps) - 2, len(frames) - 1)
    if b <= a + 20: continue
    bg = frames[a]; areas = []; cx = []; en = []; prev = None
    for i in range(a + int(.7 * fps), b):
        d = np.abs(frames[i] - bg).sum(2) > 60; ar = int(d.sum()); areas.append(ar)
        if ar > 200: ys, xs = np.nonzero(d); cx.append(xs.mean())
        if prev is not None: en.append(float(np.abs(frames[i] - prev).sum(2)[d].mean()) if ar > 200 else 0.0)
        prev = frames[i]
    areas = np.array(areas, float); vis = (areas > 200).mean()
    travel = (max(cx) - min(cx)) if len(cx) > 5 else 0.0; sp = np.diff(cx) if len(cx) > 5 else np.array([0.0]); cv = float(np.std(sp) / (abs(np.mean(sp)) + 1e-6)) if travel > 20 else 0.0
    jit = float(np.std(np.diff(areas)) / (areas.mean() + 1e-6)) if areas.mean() > 200 else 0.0; fl = int((np.abs(np.diff(areas)) > .25 * (areas.mean() + 1)).sum()) if travel < 20 else 0
    verdict = "OK" if vis > .5 and np.mean(en or [0]) > .2 and fl < 3 else "CHECK"
    print(f"| {k} | {b - a} | {vis:.0%} | {travel:.0f} | {cv:.2f} | {jit:.3f} | {np.mean(en or [0]):.2f} | {fl} | {verdict} |")
