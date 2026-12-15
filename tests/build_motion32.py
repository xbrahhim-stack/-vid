"""Motion test project: each vehicle appears 0.5 s after the shot starts (so the first frames are a clean background for differencing)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tests.mkproj import make_project
def mv(icon, a, b, y, s, dur=3.0): return dict(icon=icon, **{"from": a, "to": b}, y=y, s=s, at="+0.5", dur=dur)
shots = [
 dict(kind="stage", set="highway", time="day", angle="wide", props=[dict(id="t", icon="truck_hd", x=900, y=800, s=.9, at="+0.5")], s=[0]),
 dict(kind="stage", set="sea", time="day", angle="wide", ship=False, props=[dict(id="t", icon="tanker_hd", x=960, y=700, s=1.2, at="+0.5")], s=[1]),
 dict(kind="stage", set="sea", time="day", angle="wide", ship=False, moving=[mv("container_ship_hd", -500, 2400, 740, 1.0)], s=[2]),
 dict(kind="stage", set="highway", time="day", angle="wide", moving=[mv("car_hd", -300, 2300, 860, .7), mv("truck_hd", 2300, -400, 700, .8)], s=[3]),
 dict(kind="stage", set="sea", time="day", angle="wide", ship=False, moving=[mv("cargo_plane_hd", -500, 2400, 420, 1.0)], s=[4]),
 dict(kind="stage", set="airport", time="day", angle="wide", plane=False, props=[dict(id="a", icon="airliner_hd", x=980, y=740, s=1.0, at="+0.5")], s=[5]),
 dict(kind="stage", set="sea", time="day", angle="wide", ship=False, moving=[mv("warship_hd", 2400, -500, 740, 1.0)], s=[6]),
]
if __name__ == "__main__":
    P = sys.argv[1] if len(sys.argv) > 1 else "/tmp/motion"
    make_project(P, dict(title="motion32", aspect="16:9", shots=shots, captions=False, grade="none"), [3.6] * len(shots), [f"مقطع حركة {i + 1}" for i in range(len(shots))]); print("motion project:", P)
