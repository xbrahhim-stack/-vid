"""PRO 3.2 acceptance scenes: context-aware characters + detailed vehicles.  python3 tests/build_ctx_test.py /tmp/ctx  -> project (silent) + stills."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tests.mkproj import make_project
cast = dict(soldier=dict(role="soldier"), worker=dict(role="worker"), sailor=dict(role="sailor"), pilot=dict(role="pilot"))
T = ["قوات عسكرية تنتشر عند الحدود لحماية المنطقة", "عامل يعمل داخل المصنع على خط الإنتاج", "البحار يراقب الأفق من سطح السفينة", "سفينة حاويات تدخل الميناء محملة بالبضائع",
     "ناقلة نفط تعبر البحر نحو الأسواق", "سيارة وشاحنة تسيران على الطريق السريع", "طائرة ركاب تستعد للإقلاع في المطار", "طائرة شحن تحلق فوق الغيوم حاملة البضائع",
     "خريطة توضح الممرات البحرية", "النفط والسفن عنصران أساسيان في التجارة العالمية", "ارتفعت الأسعار بنسبة كبيرة"]
shots = [  # ship scenes: sets draw their own detailed ship (ship_kind / ship:false); a sailor "on a ship" stands on a big deck (actor y)
 dict(kind="stage", set="battlefield", time="dusk", angle="wide", actors=[dict(id="soldier", x=520, pose="point")], props=[dict(id="f", icon="flag", x=1500, s=.7)], s=[0]),
 dict(kind="stage", set="factory", angle="wide", actors=[dict(id="worker", x=520, pose="point")], props=[dict(id="g", icon="gear", x=1300, s=.8)], s=[1]),
 dict(kind="stage", set="sea", time="day", angle="wide", ship=True, ship_kind="tanker_hd", ship_x=960, ship_s=2.3, actors=[dict(id="sailor", x=520, y=700, pose="point", s=.9)], s=[2]),
 dict(kind="stage", set="port", time="day", angle="wide", s=[3]),
 dict(kind="stage", set="sea", time="dusk", angle="wide", ship=False, moving=[dict(icon="tanker", **{"from": -500, "to": 2400}, y=760, s=1.0, at="+0.2", dur=4)], s=[4]),
 dict(kind="stage", set="highway", time="day", angle="wide", moving=[dict(icon="car", **{"from": -300, "to": 2300}, y=860, s=.7, at="+0.2", dur=3.2), dict(icon="truck", **{"from": 2300, "to": -400}, y=700, s=.8, at="+0.4", dur=3.5)], s=[5]),
 dict(kind="stage", set="airport", time="day", angle="wide", plane=False, props=[dict(id="a", icon="airliner", x=980, y=740, s=1.0)], s=[6]),
 dict(kind="stage", set="sea", time="day", angle="wide", ship=False, moving=[dict(icon="cargo_plane", **{"from": -500, "to": 2400}, y=420, s=1.0, at="+0.2", dur=4)], s=[7]),
 dict(kind="geomap", style="documentary_dark", camera=[dict(view=dict(bbox=[30, 10, 60, 32]))], places=[dict(name="Hormuz")], s=[8]),
 dict(kind="icon", icons=[dict(name="oil", label="النفط", at="+0.2"), dict(name="container_ship", label="السفن", at="+1")], s=[9]),
 dict(kind="counter", value=dict(**{"from": 0, "to": 40, "suffix": "%", "at": "+0.3"}), caption="ارتفاع الأسعار", icon="dollar", s=[10]),
]
if __name__ == "__main__":
    P = sys.argv[1] if len(sys.argv) > 1 else "/tmp/ctx"
    make_project(P, dict(title="ctx", aspect="16:9", cast=cast, shots=shots, captions=False, grade="none"), [3.2] * len(T), T); print("project:", P)
    # negative project: things the context layer must flag (and --fix must repair)
    bad = dict(title="bad", aspect="16:9", cast=dict(soldier=dict(role="soldier"), worker=dict(role="worker")), captions=False, shots=[
        dict(kind="stage", set="factory", actors=[dict(id="soldier", x=500)], s=[0]),                       # soldier in a factory, no reason
        dict(kind="icon", icon="truck_legacy", actors=[dict(id="worker", x=500)], s=[1]),                  # actor in an icon scene + legacy drawing
        dict(kind="stage", set="home", moving=[dict(icon="tanker", **{"from": -300, "to": 2200}, y=800, s=.2, dur=3)], s=[2])])   # ship in a living room, tiny
    make_project(P + "_bad", bad, [3, 3, 3], ["عامل يعمل داخل المصنع على خط الإنتاج", "شاحنة تنقل البضائع", "ناقلة نفط تعبر البحر"]); print("negative project:", P + "_bad")
