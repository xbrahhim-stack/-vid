import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tests.mkproj import make_project
asp = sys.argv[1] if len(sys.argv) > 1 else "9:16"
G = lambda i, **k: dict(kind="geomap", s=[i], **k)
shots = [
 G(0, style="realistic", camera=[{"view": "world"}, {"view": {"country": "Saudi Arabia"}, "at": "+0.8", "dur": 2.0}, {"view": {"city": "Riyadh", "span": 2.5}, "at": "+3.2", "dur": 2.0}], highlight=[{"country": "Saudi Arabia", "at": "+0.5"}], places=[{"city": "Riyadh", "at": "+4.8"}], map_title="من العالم إلى الرياض"),
 G(1, style="documentary_dark", routes=[{"places": ["Riyadh", "London"], "mode": "great_circle", "vehicle": "plane", "at": "+0.4", "dur": 3.0, "style": "glow"}], camera=[{"view": {"places": ["Riyadh", "London"]}}]),
 G(2, style="political", fill={"Asia": "#FFD54A", "Africa": "#4EC27A", "gcc": {"color": "#E8503A"}}, camera=[{"view": "world"}], layers={"cities": False}),
 G(3, style="historical_paper", routes=[{"places": ["Mecca", "Damascus", "Baghdad"], "mode": "spline", "vehicle": "camel", "color": "#8E2B1E", "style": "dash"}], camera=[{"view": {"places": ["Mecca", "Damascus", "Baghdad"], "pad": .35}}], scalebar=True, lang="both"),
 G(4, style="stickman", camera=[{"view": "europe"}, {"view": {"city": "Paris", "span": 5}, "at": "+0.5", "dur": 2.5}], places=["Paris", "Berlin", "Rome"], lang="en"),
 G(5, style="night", routes=[{"places": ["Tokyo", "New York"], "vehicle": "ship", "dur": 3}], camera=[{"view": {"follow": 0, "span": 60}}], lang="ar"),
]
make_project("/tmp/pmap_" + asp.replace(":", "x"), dict(lang="ar", aspect=asp, cast={}, music=False, captions=False, shots=shots), [5.0] * len(shots), ["جملة خريطة %d من الوثائقي" % i for i in range(len(shots))])
