"""Character shading and background depth. Run: python3 -m tests.test_shading
1. the head casts a shadow on the chest; the hair gets a shine on the lit side; kit.SHADING=False draws the old flat look
2. depth haze: the set behind the floor line loses contrast, the floor in front keeps more of it
3. night sets keep their darks (no lift); bg_depth 0 and graphic sets (void, board, map...) are left untouched"""
import os, sys, types
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import skia
from engine import kit, shots
from engine.kit import HEAD_CY, HEAD_R

ok = []


def check(name, cond, info=""):
    ok.append(bool(cond)); print(("PASS " if cond else "FAIL ") + name + (f"  [{info}]" if info else ""))


X, Y = 300, 600
def img(flag, look=None):
    kit.SHADING = flag; s = skia.Surface(600, 640); c = s.getCanvas(); c.clear(skia.ColorWHITE)
    kit.draw_char(c, X, Y, 1.0, kit.make_look(look or dict(color='#3B6A9A', hair='short', hair_col='#3A2214')), face=0.0, clock=1.0, light=-1)
    kit.SHADING = True; return s.makeImageSnapshot().toarray()[..., :3].astype(int)

flat, shaded = img(False), img(True)
chin = Y + HEAD_CY + HEAD_R
band = lambda a: a[chin + 4:chin + 14, X - 40:X + 50]
check("head shadow darkens the chest under the chin", band(shaded).mean() < band(flat).mean() - 8, f"{band(flat).mean():.0f} -> {band(shaded).mean():.0f}")
low = lambda a: a[Y - 200:Y - 160, X - 40:X + 40]
check("lower body unchanged", np.abs(low(shaded) - low(flat)).max() == 0)
hair = lambda a: a[Y + HEAD_CY - 95:Y + HEAD_CY - 60, X - 90:X]
check("hair shine on the lit side", hair(shaded).mean() > hair(flat).mean() + 2, f"{hair(flat).mean():.1f} -> {hair(shaded).mean():.1f}")


def haze(setname, night=False, k=None, floor=900):
    h, w = 1080 + 2 * shots.PADY, 400
    a = np.zeros((h, w, 4), np.uint8); a[..., 3] = 255
    a[:, :200, :3] = 30; a[:, 200:, :3] = 220                     # strong contrast everywhere
    sh = types.SimpleNamespace(spec={} if k is None else {"bg_depth": k}, story={}, setname=setname, info={"floor": floor}, night=night, NO_HAZE=shots.Shot.NO_HAZE)
    b = a.copy(); shots.Shot.depth_haze(sh, b); return a, b

a, b = haze("street")
con = lambda m, y: int(m[y, 300, 0]) - int(m[y, 100, 0])
top, bot = shots.PADY + 200, shots.PADY + 1070
check("haze lowers contrast behind the floor line", con(b, top) < con(a, top) * .85, f"{con(a, top)} -> {con(b, top)}")
check("floor in front keeps more contrast", con(b, bot) > con(b, top), f"front {con(b, bot)} vs back {con(b, top)}")
a, bn = haze("street", night=True)
check("night: darks are not lifted toward white", bn[top, 100, 0] <= b[top, 100, 0], f"day {b[top, 100, 0]} night {bn[top, 100, 0]}")
for nm, kk in (("void", None), ("board", None), ("map", None), ("street", 0)):
    a, b = haze(nm, k=kk); check(f"untouched: {nm} bg_depth={kk}", np.array_equal(a, b))
print(f"{sum(ok)}/{len(ok)} passed"); sys.exit(0 if all(ok) else 1)
