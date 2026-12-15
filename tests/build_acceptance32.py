"""PRO 3.2 wave-3 acceptance project: 16 correct scenes + a deliberately wrong project.  python3 tests/build_acceptance32.py /tmp/acc [--aspect 9:16]
-> /tmp/acc (16 scenes, silent test voice) and /tmp/acc_bad (wrong on purpose: every way a character can be defined: actors / chars / who / left / right)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tests.mkproj import make_project
R = lambda r, **k: dict(role=r, **k)
cast = dict(inf=R("infantry_soldier"), inf2=R("infantry_soldier", skin="brown"), bn=R("battalion_commander"), fp=R("fighter_pilot"), ns=R("naval_sailor"), dock=R("dockworker"), ref=R("refinery_worker"),
            crane=R("crane_operator"), wh=R("warehouse_worker"), eco=R("economist"), cust=R("customs_officer"), rig=R("oil_rig_worker"), farm=R("agricultural_worker"), medic=R("combat_medic"), mp=R("military_police"))
T = ["جندي مشاة يحرس الموقع العسكري عند الحدود", "ضابط ميداني يعطي أوامره للجنود في ساحة العمليات", "طيار المقاتلة يستعد للإقلاع في بيئة الطيران", "البحار العسكري يراقب الأفق من سطح السفينة الحربية",
     "عامل الميناء يرتب الحاويات بجوار السفينة", "عامل المصفاة يراقب خطوط الإنتاج في المنشأة النفطية", "مشغل الرافعة ينقل الحاويات في الميناء", "عامل المستودع يجهز الشحنات للتوزيع",
     "المحلل الاقتصادي يراجع بيانات الأسعار والتكاليف", "موظف الجمارك يفحص الشحنات عند المنفذ", "عامل منصة النفط يتفقد المعدات في عرض البحر", "المزارع يعمل في المزرعة ويجهز المحاصيل",
     "ناقلة نفط تعبر البحر محملة بالخام", "الخريطة توضح مسارات الشحن عبر المضيق", "طائرة شحن تحلق حاملة البضائع", "سيارة وشاحنة تسيران على الطريق السريع"]
shots = [
 dict(kind="stage", set="battlefield", time="dusk", angle="wide", actors=[dict(id="inf", x=560, pose="point")], s=[0]),
 dict(kind="stage", set="battlefield", time="day", angle="wide", actors=[dict(id="bn", x=520, pose="point"), dict(id="inf", x=1100, face=-.5), dict(id="inf2", x=1400, face=-.5)], s=[1]),
 dict(kind="stage", set="airport", time="day", angle="wide", plane=False, actors=[dict(id="fp", x=520, pose="point")], moving=[dict(icon="fighter_hd", **{"from": -500, "to": 2400}, y=420, s=.9, at="+0.3", dur=4)], s=[2]),
 dict(kind="stage", set="sea", time="day", angle="wide", ship=True, ship_kind="warship_hd", ship_x=960, ship_s=2.3, actors=[dict(id="ns", x=560, y=690, pose="point", s=.9)], s=[3]),
 dict(kind="stage", set="port", time="day", angle="wide", actors=[dict(id="dock", x=520, pose="point")], props=[dict(id="c", icon="container", x=1300, s=1.1)], s=[4]),
 dict(kind="stage", set="factory", angle="wide", actors=[dict(id="ref", x=520, pose="point")], props=[dict(id="o", icon="oil", x=1300, s=.9), dict(id="f", icon="fire", x=1600, s=.7)], s=[5]),
 dict(kind="stage", set="port", time="day", angle="wide", actors=[dict(id="crane", x=520, pose="point")], props=[dict(id="k", icon="crane", x=1400, y=700, s=1.1)], s=[6]),
 dict(kind="stage", set="warehouse", angle="wide", actors=[dict(id="wh", x=520, pose="point")], props=[dict(id="b", icon="box", x=1300, s=.9)] if False else [dict(id="t", icon="truck", x=1350, y=800, s=.6)], s=[7]),
 dict(kind="stage", set="office", angle="wide", actors=[dict(id="eco", x=520, pose="point")], props=[dict(id="c", icon="chart_up", x=1300, y=600, s=1.0)], s=[8]),
 dict(kind="stage", set="highway", time="day", angle="wide", actors=[dict(id="cust", x=520, pose="point")], props=[dict(id="t", icon="truck", x=1350, y=800, s=.6), dict(id="cn", icon="traffic_cone", x=900, s=.7)], s=[9]),
 dict(kind="stage", set="sea", time="day", angle="wide", ship=False, actors=[dict(id="rig", x=520, pose="point")], props=[dict(id="o", icon="oil", x=1300, s=.9)], s=[10]),
 dict(kind="stage", set="village", time="day", angle="wide", actors=[dict(id="farm", x=520, pose="point")], props=[dict(id="tr", icon="tractor", x=1250, y=800, s=.7), dict(id="w", icon="wheat", x=1650, s=.8)], s=[11]),
 dict(kind="stage", set="sea", time="dusk", angle="wide", ship=False, moving=[dict(icon="tanker_hd", **{"from": -500, "to": 2400}, y=760, s=1.0, at="+0.2", dur=4)], s=[12]),
 dict(kind="geomap", style="documentary_dark", camera=[dict(view=dict(bbox=[30, 10, 60, 32]))], places=[dict(name="Hormuz")], s=[13]),
 dict(kind="stage", set="sea", time="day", angle="wide", ship=False, moving=[dict(icon="cargo_plane_hd", **{"from": -500, "to": 2400}, y=420, s=1.0, at="+0.2", dur=4)], s=[14]),
 dict(kind="stage", set="highway", time="day", angle="wide", moving=[dict(icon="car_hd", **{"from": -300, "to": 2300}, y=860, s=.7, at="+0.2", dur=3.2), dict(icon="truck_hd", **{"from": 2300, "to": -400}, y=700, s=.8, at="+0.4", dur=3.5)], s=[15]),
]
bad_cast = dict(sol=R("infantry_soldier"), wk=R("worker"), sail=R("naval_sailor"), cust=R("customs_officer"), mpol=R("military_police"), eco=R("economist"))
bad_shots = [
 dict(kind="stage", set="factory", actors=[dict(id="sol", x=520)], s=[0]),                                               # soldier in a factory (actors)
 dict(kind="scene", set="mall", chars=[dict(id="sail", x=500)], s=[1]),                                                  # naval sailor in a mall (chars)
 dict(kind="closeup", set="port", who="sol", s=[2]),                                                                    # soldier closeup in a civilian port (who)
 dict(kind="versus", left=dict(who="mpol"), right=dict(who="eco"), s=[3]),                                              # versus = a character kind: must NOT be flagged as "no people"
 dict(kind="stage", set="home", moving=[dict(icon="tanker", **{"from": -300, "to": 2200}, y=800, s=.2, dur=3)], s=[4]),   # tanker in a living room, tiny
 dict(kind="icon", icon="truck_legacy", actors=[dict(id="wk", x=500)], s=[5]),                                          # legacy drawing + actor in an icon scene
 dict(kind="stage", set="battlefield", actors=[dict(id="sol", x=500)], events=[dict(do="walk_to", who="sol", x=900, at="+0.2")], s=[6]),   # correct scene: must stay untouched
]
bad_T = ["عامل يعمل داخل المصنع على خط الإنتاج", "المتسوق يتجول في المتجر", "حركة الملاحة في الميناء المدني", "المحلل الاقتصادي يقابل الشرطي العسكري", "ناقلة نفط تعبر البحر", "شاحنة تنقل البضائع", "الجنود يتقدمون في ساحة المعركة"]
if __name__ == "__main__":
    P = sys.argv[1] if len(sys.argv) > 1 else "/tmp/acc"; asp = sys.argv[sys.argv.index("--aspect") + 1] if "--aspect" in sys.argv else "16:9"
    make_project(P, dict(title="acceptance32", aspect=asp, cast=cast, shots=shots, captions=False), [3.4] * len(T), T); print("acceptance project:", P, asp)
    make_project(P + "_bad", dict(title="bad32", aspect="16:9", cast=bad_cast, shots=bad_shots, captions=False), [3] * len(bad_T), bad_T); print("negative project:", P + "_bad")
