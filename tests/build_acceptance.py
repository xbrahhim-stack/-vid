"""Acceptance story for Test.wav + Test.srt (the real voice and subtitles, untouched).  python3 tests/build_acceptance.py PROJECT_DIR ASPECT
PROJECT_DIR must already hold voice.wav + timing.json (python3 -m engine srt PROJECT_DIR)."""
import sys, json, os
P, asp = sys.argv[1], sys.argv[2]
T = lambda **k: k
CAST = {"man": dict(skin="tan", outfit="striped", color="#5A6A9A", hair="short", hair_col="#2A1A14", build="average", nose="round", stubble=True),
        "wife": dict(skin="fair", outfit="robe", color="#8A4A6A", hair="ponytail", hair_col="#3A2216", build="slim", lashes=True, nose="button")}
W = asp != '9:16'   # wide frame shows more of the room: close-up props are drawn larger so the shot keeps the same weight
DOOR = lambda x, s=1.2: {"id": "door", "icon": "door", "x": x, "s": s, "layer": "back"}
shots = [
 dict(kind="stage", set="neighborhood", time="night", s=[0], angle="wide", actors=[], decor=[{"icon": "house_pro", "x": 1000, "y": 800, "s": 1.7, "layer": "back"}, {"icon": "streetlamp", "x": 450, "y": 930, "s": 1.3, "layer": "back"}],
      cam={"move": "push"}, ambience="crickets",
      texts=[T(template="date", text="02:00", text2="بعد منتصف الليل", pos="upper", at="الثانية", font_en="oswald", size=110)]),
 dict(kind="stage", set="home", time="night", s=[1], angle="medium", actors=[{"id": "man", "x": 600, "emotion": "calm"}], props=[DOOR(1500)],
      events=[{"at": "+0.3", "do": "walk_to", "who": "man", "x": 1100}, {"at": "اختفى", "do": "enter", "who": "man", "prop": "door"}, {"at": "+3.0", "do": "fx", "name": "smoke", "x": 1500, "y": 900, "k": 1.0, "dur": 1.6}]),
 dict(kind="stage", set="street", time="night", s=[2], angle="wide", actors=[], grade="cold", props=[{"id": "cam", "icon": "cctv", "x": 1250, "y": 300, "s": 1.6, "layer": "front"}, DOOR(560, 1.3)], cam={"move": "pan_left"}),
 dict(kind="stage", set="home", time="night", s=[3], angle="close_up", actors=[], props=[DOOR(960, 2.4 if W else 1.5), {"id": "lk", "icon": "lock", "x": 1080 if not W else 1130, "y": 640 if not W else 470, "s": 1.3 if W else .8, "layer": "front"}], cam={"move": "push"}, events=[{"at": "+0.6", "do": "sfx", "name": "door_slam"}]),
 dict(kind="stage", set="home", time="night", s=[4], angle="medium", actors=[{"id": "wife", "x": 700, "emotion": "worried", "pose": "explain"}], events=[{"at": "يمشي", "do": "sfx", "name": "step"}, {"at": "+3.2", "do": "emotion", "who": "wife", "emotion": "doubt"}]),
 dict(kind="stage", set="home", time="night", s=[5], angle="medium", actors=[{"id": "wife", "x": 500, "emotion": "nervous"}], props=[DOOR(1450)],
      events=[{"at": "+0.4", "do": "walk_to", "who": "wife", "x": 1100}, {"at": "+2.2", "do": "open", "who": "wife", "prop": "door"}, {"at": "وجدت", "do": "emotion", "who": "wife", "emotion": "shock"}]),
 dict(kind="stage", set="home", time="night", s=[6], angle="medium", actors=[{"id": "wife", "x": 520, "emotion": "shock", "pose": "point"}], props=[{"id": "bed", "icon": "bed", "x": 1250, "s": 1.0, "layer": "back"}, {"id": "ltr", "icon": "contract", "x": 1250, "y": 760, "s": .9 if W else .5}], cam={"move": "push"}),
 dict(kind="stage", set="home", time="night", s=[7], angle="extreme_close_up", actors=[], props=[], cam={"move": "push"},
      texts=[T(template="plain", text="لا تبحثوا عني", pos="center", at="لا", font_ar="aref", color="#2A1A14", size=150 if W else 84, shadow=False, bg={"color": "#F4EBD3", "alpha": 1.0, "pad": 56, "radius": 10}, anim={"in": "typewriter", "dur": 1.0})]),
]
story = dict(title="Test acceptance", lang="ar", aspect=asp, cast=CAST, music=True, mood="mystery", captions=True, grade="cold", grain=.12, shots=shots)
json.dump(story, open(os.path.join(P, "story.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
