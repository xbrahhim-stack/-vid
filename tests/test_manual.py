"""Manual text position: never moved because of a face, but reported; text pushed off the frame is pulled back + reported.  python3 tests/test_manual.py ASPECT"""
import sys, os, io, contextlib
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
asp = sys.argv[1]; os.environ["RM_ASPECT"] = asp; os.environ.setdefault("RM_RES", "360")
from tests.mkproj import make_project
CAST = {"ceo": dict(skin="fair", outfit="gown", color="#6A2A5A", hair="bob", hair_col="#2A1A14", build="slim")}
P = "/tmp/qa31_manual_" + asp.replace(":", "x")
sh = dict(kind="stage", set="office", s=[0], actors=[{"id": "ceo", "x": 960}], texts=[
    {"template": "title", "text": "فوق الوجه تمامًا", "fx": .5, "fy": .30, "at": "+0.2"},        # manual, on the face
    {"template": "plain", "text": "Cut at the right edge of the frame", "x": 99999, "y": 500, "at": "+0.2", "size": 50}])   # manual, far outside the frame
make_project(P, dict(lang="ar", aspect=asp, cast=CAST, music=False, captions=False, shots=[sh]), [4.0], ["نص"])
from engine import render, typo
from engine import shots as SH
render.setup(P); tl = render._G["tl"]; s_ = SH.build(tl.shots[0], tl, render._G["cast"], render._G["env"]); err = io.StringIO()
with contextlib.redirect_stderr(err): items = typo.prepare(s_); typo._resolve_all(s_)
a, b = items; ok = []
ok.append(("manual text on a face is NOT moved", abs(a.final[0] - a.box()[0]) < 1 and abs(a.final[1] - a.box()[1]) < 1))
ok.append(("...and a clear warning is printed", "overlaps a face" in err.getvalue() and "manual position" in err.getvalue()))
sx0, sy0, sx1, sy1 = typo._safe_rect(); bb = b.screen_box()
ok.append(("text placed outside the frame is pulled back inside", bb[0] >= sx0 - 1 and bb[2] <= sx1 + 1))
ok.append(("...with a warning", "outside the frame" in err.getvalue()))
for n, o in ok: print(("PASS " if o else "FAIL ") + f"[{asp}] {n}")
sys.exit(0 if all(o for _, o in ok) else 1)
