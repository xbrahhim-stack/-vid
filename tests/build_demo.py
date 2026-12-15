"""PRO 3.0 showcase film: 9:16, ~70 s, silent voice-over track + SFX, on-screen Arabic text.  python3 tests/build_demo.py /home/claude/ai/pro3_demo"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tests.mkproj import make_project

CAST = {
    "ceo": dict(skin="fair", outfit="gown", color="#6A2A5A", hair="bob", hair_col="#2A1A14", build="slim", lashes=True, nose="button", necklace=True),
    "kid": dict(skin="tan", outfit="tshirt", color="#E8761E", hair="spiky", hair_col="#2A1A14", build="kid", freckles=True, nose="button", backpack="#2F6ACB"),
    "elder": dict(skin="olive", outfit="cardigan", color="#8A6A4A", hair="receding", hair_col="#BBBBBB", build="elder", moustache="walrus", item="cane", wrinkles=True),
    "thief": dict(skin="olive", outfit="hoodie2", color="#3A3A44", hair="mohawk", hair_col="#C8242C", build="slim", nose="pointed", stubble=True, beard="stubble"),
    "cop": dict(role="police", build="heavy", moustache="pencil", hair_col="#3A2A1E", skin="tan"),
    "doctor": dict(role="doctor", skin="light", build="tall", glasses=True, nose="long", hair="side_part", hair_col="#6A4A2A"),
    "nurse": dict(role="nurse", skin="fair", lashes=True, hair="ponytail", hair_col="#8A3A1A"),
    "patient": dict(skin="tan", outfit="polo", color="#7AA0C8", hair="afro", hair_col="#1A1414", build="stocky", beard="goatee"),
    "judge": dict(role="judge", build="elder", moustache="walrus", hair_col="#DDDDDD", skin="light"),
    "lawyer": dict(role="lawyer", skin="olive", nose="long", hair="slick", build="tall", glasses=True),
    "driver": dict(skin="tan", outfit="polo", color="#3B8A5A", hair="buzz", build="muscular", nose="round", beard="stubble"),
    "kidnap": dict(skin="tan", outfit="suit", color="#4A5A7A", hair="short", build="average"),
}
S = []
def shot(**k): S.append(k); return k
shot(set="neighborhood", time="day", angle="wide", s=[0], labels=[{"text": "PRO 3.0", "at": "+0.3", "color": "gold", "y": 250, "size": 90}, {"text": "استوديو رسوم وثائقية", "at": "+1.2", "color": "white", "y": 360, "size": 52}],
     decor=[{"icon": "house_pro", "x": 1500, "y": 800, "s": 1.5, "layer": "back"}, {"icon": "streetlamp", "x": 420, "y": 930, "s": 1.3, "layer": "back"}],
     moving=[{"icon": "cloud", "from": -200, "to": 2100, "y": 200, "s": .8}, {"icon": "car_sedan", "from": -400, "to": 2300, "y": 905, "s": .8, "at": "+0.5", "dur": 5}],
     kind="stage", actors=[{"id": "ceo", "x": 300}, {"id": "kid", "x": 1500, "face": -.7}, {"id": "elder", "x": 900}],
     events=[{"at": "+0.5", "do": "walk_to", "who": "ceo", "x": 640}, {"at": "+0.8", "do": "run_to", "who": "kid", "x": 1150}, {"at": "+3.6", "do": "emotion", "who": "kid", "emotion": "laugh"}, {"at": "+3.8", "do": "fx", "name": "confetti", "x": 960, "y": 500, "dur": 2}])
shot(set="bank", angle="wide", s=[1], labels=[{"text": "تفاعل حقيقي مع العالم", "at": "+0.3", "color": "gold", "y": 240, "size": 60}, {"text": "يلتقط ويحمل ويُسقط", "at": "+1.4", "color": "white", "y": 330, "size": 46}],
     kind="stage", actors=[{"id": "thief", "x": 300}], props=[{"id": "bag", "icon": "cash_case", "x": 1000, "s": .5}],
     events=[{"at": "+0.3", "do": "walk_to", "who": "thief", "x": 880}, {"at": "+1.9", "do": "pick", "who": "thief", "prop": "bag"}, {"at": "+2.7", "do": "emotion", "who": "thief", "emotion": "suspicious"}, {"at": "+3.6", "do": "walk_to", "who": "thief", "x": 1500}, {"at": "+5.0", "do": "drop", "who": "thief", "prop": "bag"}])
shot(set="bank", angle="extreme_close_up", s=[2], dof={"blur": 10}, cam={"zoom": [1.0, 1.15], "focus": [[960, 540], [960, 540]]}, labels=[{"text": "عمق الميدان", "at": "+0.3", "color": "gold", "y": 250, "size": 66}], kind="stage", actors=[],
     props=[{"id": "o", "icon": "cash_case", "x": 960, "y": 560, "s": 1.35, "shadow": False}, {"id": "m1", "icon": "banknote", "x": 760, "y": 880, "s": .5, "rot": -12, "shadow": False}, {"id": "m2", "icon": "cash_stack", "x": 1180, "y": 880, "s": .5, "shadow": False}],
     events=[{"at": "+0.3", "do": "fx", "name": "glow", "x": 960, "y": 620, "k": 1.2, "dur": 4}, {"at": "+1.0", "do": "fx", "name": "sparks", "x": 960, "y": 540, "k": 1, "dur": 2}])
shot(set="alley", time="night", angle="low_angle", s=[3], lighting="dramatic", labels=[{"text": "استمرارية الشخصية", "at": "+0.3", "color": "gold", "y": 240, "size": 62}, {"text": "نفس الوجه · ملابس مختلفة", "at": "+1.5", "color": "white", "y": 330, "size": 44}],
     kind="stage", actors=[{"id": "thief", "x": 1500, "face": -.7}, {"id": "cop", "x": 300}], props=[{"id": "pc", "icon": "car_police", "x": 1000, "s": 1.0, "layer": "back"}],
     events=[{"at": "+0.4", "do": "run_to", "who": "cop", "x": 1000}, {"at": "+1.5", "do": "emotion", "who": "thief", "emotion": "scared"}, {"at": "+2.6", "do": "outfit", "who": "thief", "outfit": "tracksuit", "color": "#E8761E"}, {"at": "+2.6", "do": "fx", "name": "impact", "x": 1300, "y": 600}, {"at": "+4.0", "do": "emotion", "who": "cop", "emotion": "proud"}, {"at": "+4.0", "do": "sfx", "name": "siren"}])
shot(set="office", angle="top_down", s=[4], labels=[{"text": "كاميرا: من الأعلى", "at": "+0.3", "color": "gold", "y": 240, "size": 60}], kind="stage",
     actors=[{"id": "ceo", "x": 500}, {"id": "lawyer", "x": 1300, "face": -.7}, {"id": "driver", "x": 900}], props=[{"id": "t", "icon": "table", "x": 960, "s": .8, "layer": "back"}],
     events=[{"at": "+0.4", "do": "walk_to", "who": "ceo", "x": 800}, {"at": "+0.8", "do": "walk_to", "who": "lawyer", "x": 1100}, {"at": "+3.0", "do": "handshake", "who": "ceo", "with": "lawyer"}])
shot(set="hospital", angle="medium", s=[5], labels=[{"text": "مهن وأعمار وأجسام", "at": "+0.3", "color": "gold", "y": 240, "size": 62}, {"text": "طبيب · ممرضة · مريض", "at": "+1.4", "color": "white", "y": 330, "size": 44}], kind="stage",
     actors=[{"id": "doctor", "x": 300}, {"id": "nurse", "x": 1650, "face": -.7}, {"id": "patient", "x": 800}], props=[{"id": "bed", "icon": "hospital_bed", "x": 1000, "s": 1.0, "layer": "back"}],
     events=[{"at": "+0.3", "do": "walk_to", "who": "doctor", "x": 650}, {"at": "+0.6", "do": "lie", "who": "patient", "prop": "bed", "emotion": "sleepy"}, {"at": "+2.5", "do": "pose", "who": "nurse", "pose": "explain", "emotion": "worried"}, {"at": "+3.5", "do": "get_up", "who": "patient"}, {"at": "+4.2", "do": "emotion", "who": "patient", "emotion": "happy"}])
shot(set="park", angle="wide", s=[6], labels=[{"text": "مصافحة · عناق · هدية", "at": "+0.3", "color": "gold", "y": 240, "size": 58}], kind="stage",
     actors=[{"id": "kid", "x": 300}, {"id": "elder", "x": 1500, "face": -.7}], props=[{"id": "g", "icon": "gift_box", "x": 300, "s": .45}],
     events=[{"at": "+0.2", "do": "carry", "who": "kid", "prop": "g"}, {"at": "+0.4", "do": "walk_to", "who": "kid", "x": 800}, {"at": "+2.2", "do": "give", "who": "kid", "to": "elder", "prop": "g"}, {"at": "+4.5", "do": "hug", "who": "kid", "with": "elder"}, {"at": "+4.6", "do": "emotion", "who": "elder", "emotion": "love"}, {"at": "+4.8", "do": "fx", "name": "confetti", "x": 960, "y": 400, "dur": 2}])
shot(set="warehouse", time="dusk", angle="high_angle", s=[7], cam={"move": "shake"}, labels=[{"text": "مؤثرات سينمائية", "at": "+0.3", "color": "gold", "y": 240, "size": 62}, {"text": "انفجار · دخان · اهتزاز", "at": "+1.4", "color": "white", "y": 330, "size": 44}], kind="stage",
     actors=[{"id": "thief", "x": 300}], props=[{"id": "c", "icon": "car_old", "x": 1200, "s": 1.1, "y": 900}],
     events=[{"at": "+0.4", "do": "walk_to", "who": "thief", "x": 700}, {"at": "+2.0", "do": "fx", "name": "explosion", "x": 1200, "y": 880, "k": 1.4, "dur": 1.6}, {"at": "+2.0", "do": "emotion", "who": "thief", "emotion": "shocked"}, {"at": "+2.2", "do": "fx", "name": "smoke", "x": 1200, "y": 820, "k": 1.2, "dur": 3.5}, {"at": "+2.4", "do": "run_to", "who": "thief", "x": 120}, {"at": "+3.0", "do": "flash"}])
shot(set="highway", time="day", angle=None, s=[8], cam={"move": "tracking"}, labels=[{"text": "قيادة ومطاردة", "at": "+0.3", "color": "gold", "y": 240, "size": 62}], kind="stage",
     actors=[{"id": "driver", "x": 260}], props=[{"id": "car", "icon": "car_sedan", "x": 1100, "s": 1.35, "y": 905}], moving=[{"icon": "cloud", "from": 2100, "to": -300, "y": 220, "s": .9}],
     events=[{"at": "+0.2", "do": "run_to", "who": "driver", "x": 1080}, {"at": "+1.4", "do": "drive", "who": "driver", "prop": "car", "to": 2400, "dur": 3.4}])
shot(set="court", angle="medium", s=[9], labels=[{"text": "تعابير الوجه — 40", "at": "+0.3", "color": "gold", "y": 240, "size": 60}], kind="stage",
     actors=[{"id": "judge", "x": 700, "emotion": "doubt"}, {"id": "lawyer", "x": 1300, "face": -.7}], props=[{"id": "gv", "icon": "gavel", "x": 1000, "y": 880, "s": .5}],
     events=[{"at": "+0.5", "do": "emotion", "who": "lawyer", "emotion": "confident"}, {"at": "+1.6", "do": "emotion", "who": "judge", "emotion": "furious"}, {"at": "+2.6", "do": "emotion", "who": "lawyer", "emotion": "scared"}, {"at": "+3.4", "do": "emotion", "who": "judge", "emotion": "laugh"}, {"at": "+4.6", "do": "sfx", "name": "thud"}])
shot(set="park", time="day", angle="wide", s=[10], labels=[{"text": "Trickat StickMan PRO 3.0", "at": "+0.3", "color": "gold", "y": 250, "size": 66}, {"text": "كل شيء مرسوم ومختبَر", "at": "+1.6", "color": "white", "y": 340, "size": 46}], kind="stage",
     actors=[{"id": "ceo", "x": 400}, {"id": "doctor", "x": 700}, {"id": "cop", "x": 1000}, {"id": "kid", "x": 1250}, {"id": "elder", "x": 1500}],
     events=[{"at": "+0.5", "do": "emotion", "who": "kid", "emotion": "happy"}, {"at": "+1.0", "do": "pose", "who": "ceo", "pose": "cheer"}, {"at": "+1.2", "do": "fx", "name": "confetti", "x": 960, "y": 300, "dur": 3}, {"at": "+1.5", "do": "sfx", "name": "applause"}])
for s in S: s.setdefault("kind", "stage")
TEXTS = ["مقدمة", "التقاط وحمل", "عمق الميدان", "استمرارية", "من الأعلى", "مهن", "عناق", "انفجار", "قيادة", "تعابير", "ختام"]
DUR = [6.4, 6.4, 4.6, 6.0, 6.0, 6.2, 6.6, 5.6, 5.6, 6.0, 6.4]
STORY = dict(title="TRICKAT STICKMAN PRO 3.0 Demo", lang="ar", aspect="9:16", mood="upbeat", music=True, captions=False, grade="warm", grain=.08, letterbox=False, cast=CAST, shots=S)
if __name__ == "__main__":
    P = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/ai/pro3_demo"; make_project(P, STORY, DUR, TEXTS); print(P, sum(DUR), "s")
