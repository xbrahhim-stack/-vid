"""Framing regressions (composition fixes after PRO 4.0). Run: python3 -m tests.test_framing
1. an actor who goes through a door while still walking: the camera never jumps (motion segments replay in time order,
   the camera holds while the actor is hidden) and `plan` warns about the clash
2. medium shots keep headroom above the hair
3. angle + simple move (push): the angle still frames the subject instead of the whole set
4. a close-up with no actors frames its prop, and props drawn over it (a lock on the door) stay in the frame
5. a door / bed is drawn at least as big as a person (free_scale keeps the written size)
6. lying on a bed puts the head on the pillow end
7. a door in the home set clears the furniture behind it"""
import os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tests.mkproj import make_project

ok = []


def check(name, cond, info=""):
    ok.append(bool(cond)); print(("PASS " if cond else "FAIL ") + name + (f"  [{info}]" if info else ""))


cast = {"man": {"outfit": "striped", "hair": "short"}, "wife": {"outfit": "robe", "hair": "ponytail"}}
shots = [
    {"kind": "stage", "set": "home", "s": [0], "angle": "medium", "actors": [{"id": "man", "x": 600}],
     "props": [{"id": "door", "icon": "door", "x": 1500, "s": 1.2, "layer": "back"}],
     "events": [{"at": "+0.3", "do": "walk_to", "who": "man", "x": 1100}, {"at": "+0.05", "do": "enter", "who": "man", "prop": "door"}]},
    {"kind": "stage", "set": "home", "s": [1], "angle": "medium", "cam": {"move": "push"}, "actors": [{"id": "wife", "x": 520, "pose": "point"}],
     "props": [{"id": "ltr", "icon": "contract", "x": 1250, "y": 760, "s": .9}]},
    {"kind": "stage", "set": "home", "s": [2], "angle": "close_up", "cam": {"move": "push"}, "actors": [],
     "props": [{"id": "door", "icon": "door", "x": 960, "s": 2.4, "layer": "back"}, {"id": "lk", "icon": "lock", "x": 1130, "y": 470, "s": 1.3}]},
    {"kind": "stage", "set": "home", "s": [3], "actors": [{"id": "man", "x": 400}],
     "props": [{"id": "bed", "icon": "bed", "x": 1150, "layer": "back"}, {"id": "d2", "icon": "door", "x": 300, "s": 1.0, "layer": "back", "free_scale": True}],
     "events": [{"at": "+0.2", "do": "lie", "who": "man", "prop": "bed"}]},
]
P = make_project(os.path.join(tempfile.gettempdir(), "pframing"), dict(lang="ar", aspect="16:9", music=False, captions=False, cast=cast, shots=shots), [4.0, 4.0, 4.0, 5.0])
os.environ.setdefault("RM_RES", "360")
from engine import render as R, shots as SH, cine
from engine.kit import H, HEAD_CY, HEAD_R
R.setup(P); tl = R._G["tl"]
B = [SH.build(s, tl, R._G["cast"], R._G["env"]) for s in tl.shots]

# 1
fx = [B[0].camera(k / 60)[1] for k in range(61)]; jump = max(abs(a - b) for a, b in zip(fx, fx[1:]))
check("camera never jumps when the actor goes through a door mid-walk", jump < 60, f"max step {jump:.0f}px")
check("plan warns about two moves of one actor at once", any("while still walking" in w for w in tl.warn))
seg = B[0].aseg["man"]; check("motion segments are kept in time order", all(a["t0"] <= b["t0"] for a, b in zip(seg, seg[1:])))
# 2
for u in (0, .5, 1):
    z, _, fy, _ = B[0].camera(u)[:4]; a = B[0].actors[0]; top = fy - H / 2 / z
    room = (a.y + (HEAD_CY - HEAD_R - cine.HAIR) * a.s - top) / (H / z)
    check(f"medium shot keeps headroom (u={u})", room >= cine.HEADROOM - .005, f"{room:.1%} of the frame")
# 3
z, fx3, _, _ = B[1].camera(1.0)[:4]
check("medium + push still frames the subject", z > 1.3, f"zoom {z:.2f}")
vis = lambda x, z, fx: abs(x - fx) < 960 / z
check("medium keeps the prop the actor points at in the frame", vis(1250, z, fx3) and vis(520, z, fx3))
# 4
z, fx4, fy4, _ = B[2].camera(.5)[:4]; door = B[2].props["door"]; b = cine.icon_bounds("lock"); lk = B[2].props["lk"]
check("close-up without actors zooms on the prop", z > 1.25 and abs(fx4 - 1000) < 200, f"zoom {z:.2f} at x {fx4:.0f}")
top, bot = fy4 - H / 2 / z, fy4 + H / 2 / z; db = cine.icon_bounds("door")
check("the close-up shows the whole subject", door["y"] + db[1] * door["s"] >= top - 2 and door["y"] + db[3] * door["s"] <= bot + 2, "door top and bottom inside")
check("a prop drawn over the subject stays in the close-up", top <= lk["y"] <= bot, "lock centre inside the frame")
# 5
check("door is at least person-sized", B[0].props["door"]["s"] >= 2.7, f"s={B[0].props['door']['s']}")
check("bed is at least person-sized", B[3].props["bed"]["s"] >= 1.8, f"s={B[3].props['bed']['s']}")
check("free_scale keeps the written size", B[3].props["d2"]["s"] == 1.0)
# 6
st = B[3].actor_state("man", B[3].t1 - .1); bed = B[3].props["bed"]
check("lying actor ends on the pillow side of the bed", st["pose"] == "lie" and st["face"] < 0 and st["x"] > bed["x"], f"x={st['x']:.0f} bed={bed['x']}")
# 7
check("the set leaves out furniture behind a door", any(a < 1500 < b for a, b in B[0].spec.get("_clear", [])))

print(f"\n{sum(ok)}/{len(ok)} passed"); sys.exit(0 if all(ok) else 1)
