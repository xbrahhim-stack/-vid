"""Joints and real sitting. Run: python3 -m tests.test_joints
1. two-bone IK keeps the bone lengths and bends the knee to the facing side
2. a seated body puts its hips at the seat height it is given; side view: thighs forward past the body, front view: knees under it
3. in a stage, `sit` on a chair / sofa uses that furniture's real seat height, and the furniture is person-sized
4. `stand` from a seat steps off it
5. every action draws in both facings, in a suit and in a long robe, without errors"""
import math, os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tests.mkproj import make_project

ok = []


def check(name, cond, info=""):
    ok.append(bool(cond)); print(("PASS " if cond else "FAIL ") + name + (f"  [{info}]" if info else ""))


import skia
from engine import kit, kit_pro as PRO
from engine.kit import ik2, THIGH, SHIN, BODY_BOT

# 1
hip, foot = (0, -136), (30, -10)
kx, ky = ik2(*hip, *foot, THIGH, SHIN, 1)
l1, l2 = math.hypot(kx - hip[0], ky - hip[1]), math.hypot(foot[0] - kx, foot[1] - ky)
check("IK keeps thigh and shin lengths", abs(l1 - THIGH) < .5 and abs(l2 - SHIN) < .5, f"{l1:.1f} / {l2:.1f}")
check("standing knee bends to the facing side", ik2(0, -136, 0, 0, THIGH, SHIN, 1)[0] > 3 and ik2(0, -136, 0, 0, THIGH, SHIN, -1)[0] < -3)
check("a leg too short to reach stays straight", abs(ik2(0, 0, 0, 300, THIGH, SHIN, 1)[0]) < 1e-6)
# 2
for f, view in ((.7, "side"), (0.0, "front")):
    r = PRO.A_sit(1.0, f, seat=110)
    check(f"seated hips at the seat height ({view})", abs((BODY_BOT - 8 + r["hipdrop"]) - (-110)) < 1e-6)
    if view == "side":
        check("side view: knees forward past the round body", all(lg[3] > 84 for lg in r["legs"]) and r["legs_front"])
    else:
        check("front view: knees under the body, slightly apart", all(abs(lg[3]) < 40 for lg in r["legs"]) and not r["legs_front"])
check("default seat when none is given", BODY_BOT - 8 + PRO.A_sit(1.0, .7)["hipdrop"] == -PRO.SEAT)
r0, r1 = PRO.A_sit(0.0, .7, seat=110), PRO.A_sit(PRO.SIT_T / 2, .7, seat=110)
check("sitting down is animated: standing at the start, half-way at the middle", r0["hipdrop"] == 0 and 0 < r1["hipdrop"] < 136 - 110)
check("stand_up runs the same motion backwards", PRO.A_stand_up(0.0, .7, seat=110)["hipdrop"] == 136 - 110 and PRO.A_stand_up(1.0, .7, seat=110)["hipdrop"] == 0)

# 3, 4
cast = {"man": {"outfit": "suit"}, "wife": {"outfit": "robe", "hair": "ponytail"}}
shots = [{"kind": "stage", "set": "office", "s": [0], "actors": [{"id": "man", "x": 300}, {"id": "wife", "x": 1650}],
          "props": [{"id": "ch", "icon": "chair", "x": 700, "s": .8, "layer": "back"}, {"id": "so", "icon": "sofa", "x": 1300, "layer": "back"}],
          "events": [{"at": "+0.2", "do": "sit", "who": "man", "prop": "ch"}, {"at": "+0.2", "do": "sit", "who": "wife", "prop": "so", "face": .7},
                     {"at": "+4.0", "do": "stand", "who": "man"}]}]
P = make_project(os.path.join(tempfile.gettempdir(), "pjoints"), dict(lang="en", aspect="16:9", music=False, captions=False, cast=cast, shots=shots), [7.0])
os.environ.setdefault("RM_RES", "360")
from engine import render as R, shots as SH
from engine.shots_pro import SEAT_TOP
R.setup(P); tl = R._G["tl"]; B = SH.build(tl.shots[0], tl, R._G["cast"], R._G["env"])
ch, so = B.props["ch"], B.props["so"]
check("chair is person-sized and wide enough to show around the body", ch["s"] >= 1.1 and ch["s"] * ch.get("sx", 1) * 140 > 168, f"s={ch['s']} sx={ch.get('sx')}")
st = B.actor_state("man", B.t0 + 3.0); want = B.floor - (ch["y"] + SEAT_TOP["chair"] * ch["s"])
check("sit on a chair: hips at the chair's seat", st["pose"] == "sit" and abs(st["seat"] - want) < 1e-6, f"seat {st['seat']:.0f}")
sw = B.actor_state("wife", B.t0 + 3.0); want = B.floor - (so["y"] + SEAT_TOP["sofa"] * so["s"])
check("sit on a sofa: hips at the sofa's seat", sw["pose"] == "sit" and abs(sw["seat"] - want) < 1e-6, f"seat {sw['seat']:.0f}")
st2 = B.actor_state("man", B.t1 - .05)
check("stand steps off the chair", st2["pose"] == "idle" and abs(st2["x"] - ch["x"]) >= 150 and not st2["seat"], f"x {st2['x']:.0f} vs chair {ch['x']}")

# 5
errs = []; surf = skia.Surface(400, 400); c = surf.getCanvas()
for look in (kit.make_look({"outfit": "suit"}), kit.make_look({"outfit": "robe"}), kit.make_look({"outfit": "gown"})):
    for name, fn in PRO.ACTIONS.items():
        for f in (-.7, 0.0, .7):
            try:
                r = dict(fn(.5, f, seat=100)); arms = r.pop("arms", ("down", "down")); legs = r.pop("legs", None); bob = r.pop("bob", 0); r.pop("squash", None)
                kit.draw_char(c, 200, 380, .5, look, face=f, arms=arms, legs=legs, bob=bob, clock=1.0, **r)
            except Exception as e:
                errs.append(f"{look['outfit']}/{name}/{f}: {e}")
check("every action draws in every facing and outfit", not errs, "; ".join(errs[:3]))

print(f"\n{sum(ok)}/{len(ok)} passed"); sys.exit(0 if all(ok) else 1)
