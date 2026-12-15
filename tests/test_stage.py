import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tests.mkproj import make_project
cast = {"thief": {"outfit": "hoodie2", "color": "#3A3A44", "hair": "mohawk", "hair_col": "#C8242C", "build": "slim", "nose": "pointed"},
        "cop": {"role": "police", "build": "heavy", "moustache": "walrus", "hair_col": "#3A2A1E"}}
shot = {"kind": "stage", "set": "bank", "s": [0], "angle": None,
        "actors": [{"id": "thief", "x": 260}, {"id": "cop", "x": 1650, "face": -.7}],
        "props": [{"id": "bag", "icon": "cash_case", "x": 900, "s": .5}, {"id": "chair", "icon": "chair", "x": 1350, "s": .8, "layer": "back"}, {"id": "car", "icon": "car_sedan", "x": 1650, "s": 1.2, "y": 900, "shadow": True}],
        "events": [{"at": "+0.1", "do": "walk_to", "who": "thief", "x": 820}, {"at": "+1.4", "do": "pick", "who": "thief", "prop": "bag"}, {"at": "+3.2", "do": "give", "who": "thief", "to": "cop", "prop": "bag"},
                   {"at": "+5.0", "do": "drop", "prop": "bag"}, {"at": "+6.0", "do": "sit", "who": "thief", "prop": "chair"}, {"at": "+7.2", "do": "fx", "name": "impact", "x": 900, "y": 800}]}
cp = [dict(shot, s=[0], angle=None)]
make_project('/tmp/pstage', dict(lang="ar", aspect="16:9", music=False, captions=False, cast=cast, shots=[shot]), [9.0])
