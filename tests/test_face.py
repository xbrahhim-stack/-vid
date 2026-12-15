"""3/4 face turn. Run: python3 -m tests.test_face
1. front view (face=0): eyes at -30 / +30, as before
2. a turned head: the features move toward the turn, and the far eye moves in more than the near one
3. at a 3/4 turn the far ear and the hair on the back of the head appear on the back side; a slight turn (<.15) adds nothing
4. a hood or ghutra hides the ear; a nose set in the look replaces the automatic nose
5. every hat, hair style and mask draws in both turns without errors"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import skia
from engine import kit, kit_pro as PRO, kit_extra as KX
from engine.kit import eye_x, HEAD_CY

ok = []


def check(name, cond, info=""):
    ok.append(bool(cond)); print(("PASS " if cond else "FAIL ") + name + (f"  [{info}]" if info else ""))


S = 1.0; X, Y = 300, 600   # head centre at (300, 600 + HEAD_CY)


def img(look, face):
    s = skia.Surface(600, 640); c = s.getCanvas(); c.clear(skia.ColorWHITE)
    kit.draw_char(c, X, Y, S, kit.make_look(look), face=face, clock=1.0); return s.makeImageSnapshot().toarray()[..., :3].astype(int)


def region(a, x0, x1, y0, y1):   # head-relative box
    hy = Y + HEAD_CY; return a[int(hy + y0):int(hy + y1), int(X + x0):int(X + x1)]


check("front eyes unchanged", eye_x(-30, 0) == -30 and eye_x(30, 0) == 30)
for f in (.4, .75, 1.0):
    near, far = eye_x(-30, f), eye_x(30, f)
    check(f"turn {f}: features move toward the turn", (near + far) / 2 > 0, f"centre {(near + far) / 2:.1f}")
    check(f"turn {f}: far eye moves in more", (far - f * kit.FACE_SHIFT) < 30 * (1 - .2 * f) and (f * kit.FACE_SHIFT - near) > 30 * (1 - .1 * f), f"near {near:.1f} far {far:.1f}")
    check(f"turn {-f}: mirror", abs(eye_x(30, -f) + near) < 1e-9 and abs(eye_x(-30, -f) + far) < 1e-9)

base = dict(hair='short', hair_col='#2A1A14', outfit='suit')
a0, a1, a7, am = img(base, 0.0), img(base, .1), img(base, .75), img(base, -.75)
back = lambda a: region(a, -96, -50, -20, 40)       # back of the head when facing right
backm = lambda a: region(a, 50, 96, -20, 40)        # ... when facing left
check("slight turn adds no ear", np.abs(back(a0) - back(a1)).max() < 60)
d7 = np.abs(back(a0) - back(a7)).sum(axis=2); dm = np.abs(backm(a0) - backm(am)).sum(axis=2)
check("3/4 turn right: ear + hair on the left (back) side", (d7 > 120).mean() > .2, f"{(d7 > 120).mean():.2f}")
check("3/4 turn left: ear + hair on the right (back) side", (dm > 120).mean() > .2, f"{(dm > 120).mean():.2f}")
dark = lambda a: (a.sum(axis=2) < 200).mean()
check("back-of-head hair is drawn", dark(back(a7)) > dark(back(a0)) + .1, f"{dark(back(a0)):.2f} -> {dark(back(a7)):.2f}")

hood = dict(base, hat='hood'); h0, h7 = img(hood, 0.0), img(hood, .75)
check("hood: no ear drawn", not (np.abs(back(h7) - back(h0)).sum(axis=2) > 120).mean() > .25)
nose_box = lambda a: region(a, 25, 70, -5, 35)
n_auto, n_set = img(base, .75), img(dict(base, nose='button'), .75)
check("a nose in the look replaces the automatic one", np.abs(nose_box(n_auto) - nose_box(n_set)).max() > 60)

errs = []
looks = [dict(hat=h) for h in ('fedora', 'cap') + KX.HATS] + [dict(hair=h) for h in ('slick', 'bun', 'long', 'curly', 'bald') + PRO.HAIR3] + \
        [dict(mask=m) for m in ('bandit', 'balaclava', 'ninja', 'bandana', 'surgical', 'gas')] + [dict(eyepatch=True), dict(sunglasses=True), dict(glasses=True), dict(lashes=True, eyeshadow='#8A5AC0')]
for lk in looks:
    for f in (-.75, .75):
        try: img(lk, f)
        except Exception as e: errs.append(f"{lk} {f}: {e}")
check(f"{len(looks)} looks draw in both turns", not errs, "; ".join(errs[:3]))
print(f"{sum(ok)}/{len(ok)} passed"); sys.exit(0 if all(ok) else 1)
