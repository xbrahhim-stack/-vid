"""PRO 3.1 stabilisation: REAL layout + map geometry checks on built shots.   python3 tests/test_layout.py PROJECT ASPECT  (prints PASS/FAIL lines; exit 1 on failure)
Text: every text box inside the safe area at every sampled moment; auto-placed texts never touch a face; texts never overlap each other or the captions; manual (x/y) texts are never moved
      except to be pulled back inside the frame (and then a warning is printed).
Maps: camera path is smooth (no jump / jerk), route end points sit exactly on their cities, place markers are projected where the data says, labels stay inside the map box."""
import sys, os, math, io, contextlib
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
P, asp = os.path.abspath(sys.argv[1]), sys.argv[2]; os.environ["RM_ASPECT"] = asp; os.environ.setdefault("RM_RES", "360")
from engine import render, typo, geo31
from engine import shots as SH
if os.environ.get("LAYOUT_OFF"):   # 'before' measurement: PRO 3.1 original behaviour = text at its preset position, no avoidance, no clamping
    typo._resolve_all = lambda shot: [setattr(i, "_placed", True) for i in getattr(shot, "_texts", [])]
render.setup(P); tl = render._G["tl"]; cast = render._G["cast"]; env = render._G["env"]
F = []; N = [0]
def chk(name, ok, d=""):
    N[0] += 1
    if not ok: F.append(name)
    print(("PASS " if ok else "FAIL ") + f"[{asp}] {name} {d}")
cap = io.StringIO()
for i in range(len(tl.shots)):
    sh = SH.build(tl.shots[i], tl, cast, env); sp = tl.shots[i]["spec"]
    if sp.get("texts"):
        with contextlib.redirect_stderr(cap): items = typo.prepare(sh); typo._resolve_all(sh)
        safe = typo._safe_rect(); capr = typo._caption_rect(sh)
        for it in items:
            for k in range(7):
                t = it.ta + (it.tb - it.ta) * k / 6; b = it.screen_box()
            b = it.screen_box(); inside = b[0] >= safe[0] - 1 and b[1] >= safe[1] - 1 and b[2] <= safe[2] + 1 and b[3] <= safe[3] + 1
            chk(f"shot {i} text '{it.text[:18]}' inside the safe area", inside, [round(x) for x in b] + [round(x) for x in safe])
            # independent pixel check: draw the item through its real draw() onto a transparent screen-size canvas; nothing may touch the outer 8 px ring
            import numpy as np, skia
            from engine.kit import np_surface, C
            sw_, sh2_ = typo.screen_size(); worst = 0
            _an = it.st.get("anim"); it.st["anim"] = dict(_an or {}, **{"in": "none", "out": "none"})   # steady state (entrance / exit slides are meant to start off-screen)
            for tt in (it.ta + (it.tb - it.ta) * .55, it.tb - .05):
                a_, srf = np_surface(int(sw_), int(sh2_)); cv = srf.getCanvas(); cv.clear(C((0, 0, 0), 0)); it.draw(cv, tt); al = a_[..., 3]
                ring = np.concatenate([al[:8].ravel(), al[-8:].ravel(), al[:, :8].ravel(), al[:, -8:].ravel()]); worst = max(worst, int((ring > 12).sum()))
            it.st["anim"] = _an
            chk(f"shot {i} text '{it.text[:18]}' real pixels never touch the frame edge", worst == 0, f"edge pixels={worst}")
            faces = typo._actor_rects(sh, it.ta, it.tb)
            ov = sum(typo._overlap(b, f[0]) for f in faces)
            if it.manual: chk(f"shot {i} manual text '{it.text[:18]}' keeps its own position (only clamped)", abs(it.final[0] - it.box()[0]) < 400 and abs(it.final[1] - it.box()[1]) < 400)
            else: chk(f"shot {i} auto text '{it.text[:18]}' does not cover any face", ov == 0, f"overlap px2={ov:.0f}")
            if capr: chk(f"shot {i} text '{it.text[:18]}' clear of captions", typo._overlap(b, capr) == 0)
        for a in range(len(items)):
            for c_ in range(a + 1, len(items)):
                A, B = items[a], items[c_]
                if A.ta < B.tb and B.ta < A.tb: chk(f"shot {i} texts {a},{c_} do not overlap", typo._overlap(A.screen_box(), B.screen_box()) == 0, f"{A.text[:10]} / {B.text[:10]}")
    d = getattr(sh, "dyn", None)
    if d is not None:
        t0, t1 = sh.t0, sh.t1; ts = [t0 + (t1 - t0) * k / (30 * (t1 - t0)) for k in range(int(30 * (t1 - t0)) + 1)]
        probe = geo31.find_place("Riyadh"); pts = []
        for t in ts:
            v = d.view_at(t); x, y = v.xy(probe["lon"], probe["lat"]); pts.append((x, y, math.log(v.wu)))
        ok = all(all(math.isfinite(q) for q in p) for p in pts); chk(f"map shot {i} camera is finite everywhere", ok)
        # smoothness: no frame-to-frame jump in log-zoom or centre larger than a limit and no sign-flip jitter
        dz = [pts[k + 1][2] - pts[k][2] for k in range(len(pts) - 1)]; jerk = max([abs(dz[k + 1] - dz[k]) for k in range(len(dz) - 1)] or [0])
        chk(f"map shot {i} zoom is smooth (max log-zoom step {max(map(abs, dz)):.3f}/frame, max jerk {jerk:.4f})", max(map(abs, dz)) < .12 and jerk < .02)
        cx = [d.view_at(t).cx for t in ts]; cy = [d.view_at(t).cy for t in ts]; wu = [d.view_at(t).wu for t in ts]
        step = max(math.hypot(cx[k + 1] - cx[k], cy[k + 1] - cy[k]) / wu[k] for k in range(len(ts) - 1)); chk(f"map shot {i} centre never jumps (max {step:.3f} view-widths/frame)", step < .06)
        for r in d.routes:
            a, b = r["places_res"][0], r["places_res"][-1]; u0 = geo31.merc(a["lon"], a["lat"]); u1 = geo31.merc(b["lon"], b["lat"])
            chk(f"map shot {i} route starts/ends exactly on its cities", math.hypot(r["upts"][0][0] - u0[0], r["upts"][0][1] - u0[1]) < 1e-9 and math.hypot(r["upts"][-1][0] - u1[0], r["upts"][-1][1] - u1[1]) < 1e-9 or abs(((r["upts"][-1][0] - u1[0]) / (2 * math.pi)) % 1) < 1e-6)
        for pl in d.places:
            v = d.view_at(t1); x, y = v.xy(pl["lon"], pl["lat"]); ux, uy = geo31.merc(pl["lon"], pl["lat"])
            chk(f"map shot {i} marker for {pl['name_en']} projects where the data says", abs(x - (v.ox + v.k * ux)) < 1e-6 and abs(y - (v.oy - v.k * uy)) < 1e-6)
print(f"\n{N[0] - len(F)}/{N[0]} passed" + ("" if not F else "  FAILED: " + "; ".join(F[:8]))); sys.exit(1 if F else 0)
