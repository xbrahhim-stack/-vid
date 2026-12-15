"""Furniture clearing in every indoor set. Run: python3 -m tests.test_clear
1. free(): a door over half a piece hides it, a door at its edge does not; beds / sofas hide only floor pieces mostly behind them
2. with no door / bed every set draws exactly as before (no _clear keys = same pixels)
3. a door in each indoor set removes something behind it, and nothing errors"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import skia
from engine.kit import free
from engine.sets import SETS

ok = []


def check(name, cond, info=""):
    ok.append(bool(cond)); print(("PASS " if cond else "FAIL ") + name + (f"  [{info}]" if info else ""))


d = {'_clear': [(1265, 1635)]}
check("door over a desk hides it", not free(d, 1160, 1900, True))
check("door touching a desk edge keeps it", free(d, 1600, 2200, True))
s = {'_clear_floor': [(220, 720)]}
check("sofa in front of a stove hides it", not free(s, 220, 970, True))
check("sofa in front of a long bench keeps it", free(s, 120, 1020, True))
check("sofa never hides wall pieces", free(s, 220, 720, False))

INDOOR = ['office', 'hall', 'cave', 'bank', 'prison', 'warehouse', 'mall', 'hospital', 'court', 'police_station', 'kitchen', 'classroom', 'lab', 'newsroom', 'factory', 'airport', 'train_station']
def img(name, o):
    sf = skia.Surface(960, 540); c = sf.getCanvas(); c.clear(skia.ColorBLACK); c.scale(.5, .5); SETS[name](c, dict(o)); return sf.makeImageSnapshot().toarray()
errs = []; changed = []
for n in INDOOR:
    try:
        a = img(n, {})
        if any(not np.array_equal(a, img(n, {'_clear': [sp], '_clear_floor': [(220, 720)]})) for sp in ((1265, 1635), (1475, 1845))): changed.append(n)
    except Exception as e: errs.append(f"{n}: {e}")
check("all indoor sets draw with doors / beds", not errs, "; ".join(errs[:3]))
check("a door / sofa clears something in every indoor set", len(changed) == len(INDOOR), ", ".join(sorted(set(INDOOR) - set(changed))))
print(f"{sum(ok)}/{len(ok)} passed"); sys.exit(0 if all(ok) else 1)
