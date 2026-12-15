import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tests.mkproj import make_project
cast = {"cop": {"role": "police", "build": "heavy", "moustache": "walrus", "hair_col": "#3A2A1E"}, "thief": {"outfit": "hoodie2", "color": "#3A3A44", "hair": "mohawk", "hair_col": "#C8242C", "build": "slim", "nose": "pointed", "item": "briefcase"}}
angles = ['wide', 'medium', 'close_up', 'extreme_close_up', 'over_the_shoulder', 'low_angle', 'high_angle', 'top_down', 'birds_eye', 'first_person', 'side_view', 'rear_view']
shots = []
for i, a in enumerate(angles):
    shots.append({"kind": "scene", "set": "bank", "s": [i], "angle": a, "who": "cop", "chars": [{"id": "cop", "x": 640, "pose": "present", "emotion": "angry"}, {"id": "thief", "x": 1240, "emotion": "nervous", "pose": "idle"}], "labels": [{"text": a, "at": "+0.2"}]})
make_project('/tmp/pcine', dict(lang="ar", aspect="16:9", music=False, captions=False, cast=cast, shots=shots), [2.0] * len(angles))
