"""PRO 4.0 production test: 3 characters, 6 places, dialogue (one narrator voice stands in for every speaker), camera moves, weather, fx, transitions. python3 tests/build_demo40.py <project_with_voice_and_timing>"""
import json, sys
P = sys.argv[1]
cast = {"an": {"skin": "tan", "outfit": "suit", "color": "#2F4A6D", "shirt": "#EDEDED", "tie": "#B03A2E", "hair": "side_part", "hair_col": "#2A211C", "glasses": True, "build": "tall"},
        "dk": {"role": "dockworker", "skin": "brown"}, "off": {"role": "field_officer", "skin": "fair"}}
S = lambda *a: list(a)
shots = [
 dict(kind="stage", gaze="auto", ambient=True, set="city_modern", time="dusk", angle="wide", weather="clouds", cam=dict(move="push", zoom=[1.0, 1.12]), actors=[dict(id="an", x=900, enter="left", pose="walk", talk=[0], face=.6)],
      events=[dict(at="+3.2", do="pose", who="an", pose="point", emotion="worried")], transition="fade", s=S(0)),
 dict(kind="stage", gaze="auto", ambient=True, set="office", time="night", angle="medium", cam=dict(move="drift"), actors=[dict(id="an", x=640, face=.6, pose="idle", talk=[1]), dict(id="off", x=1280, face=-.6, pose="arms_crossed", talk=[2], emotion="neutral")],
      events=[dict(at="+1.0", do="emotion", who="off", emotion="worried"), dict(at="+2.4", do="pose", who="an", pose="think")], transition="wipe", s=[1, 2]),
 dict(kind="stage", gaze="auto", ambient=True, set="street", time="day", angle="wide", cam=dict(move="tracking", who="off"), fx=[dict(name="dust_puff", at="+1.0", x=1100, y=1000, k=1.0, dur=1.0)],
      actors=[dict(id="off", x=620, face=.6, pose="idle", talk=[3], emotion="confident"), dict(id="dk", x=1500, face=-.6, pose="idle", talk=[4], enter="right", emotion="neutral")],
      events=[dict(at="+4.0", do="walk_to", who="dk", x=1080), dict(at="+5.0", do="pose", who="dk", pose="point")], transition="fade_white", s=[3, 4]),
 dict(kind="stage", gaze="auto", ambient=True, set="port", time="day", angle="medium", cam=dict(move="follow", who="dk"), actors=[dict(id="dk", x=700, face=.6, pose="idle", talk=[5, 6, 7], emotion="worried")],
      props=[dict(id="box", icon="container", x=1250, y=830, s=.8, at="+0.3")], moving=[dict(icon="truck_hd", **{"from": -400, "to": 2300}, y=830, s=.8, at="+3.0", dur=5.0)],
      events=[dict(at="+2.0", do="walk_to", who="dk", x=1050), dict(at="+4.0", do="pose", who="dk", pose="point")], s=[5, 7]),
 dict(kind="stage", gaze="auto", ambient=True, set="sea", time="dusk", angle="low_angle", weather="rain", shake=[dict(at="+1.5", power=1.0)], ship="legacy" if False else True, actors=[dict(id="dk", x=700, face=.5, pose="stressed", talk=[8], emotion="worried")], transition="fade", s=S(8)),
 dict(kind="closeup", who="an", side="left", set="office", emotion="worried", pose="think", talk=[9], s=S(9)),
 dict(kind="stage", gaze="auto", ambient=True, set="warehouse", time="night", angle="wide", cam=dict(move="pull", zoom=[1.1, 1.0]), actors=[dict(id="an", x=620, face=.6, pose="idle", emotion="thinking"), dict(id="dk", x=1300, face=-.6, pose="idle", talk=[10], emotion="worried")],
      events=[dict(at="+3.0", do="walk_to", who="an", x=900), dict(at="+3.4", do="pose", who="an", pose="point")], fx=[dict(name="smoke", at="+0.5", x=1500, y=950, k=.8, dur=3.5)], s=S(10)),
]
story = dict(title="demo40", lang="ar", aspect="16:9", mood="tense", music=True, captions=False, grade="cold", grain=.04, cast=cast, shots=shots)
json.dump(story, open(f"{P}/story.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1); print(len(shots), "shots")
