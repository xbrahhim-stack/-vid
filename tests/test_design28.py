"""4.28 design pass: checks each fix of docs/DESIGN_REVIEW_ar.md without rendering a whole video.
- the floor is extended under a pulled-back phone frame (no black band), the camera stays inside the painted set
- map labels avoid on-screen cards; a calm colour for the countries that are not the subject; light maps keep their colours
- small props: a lock lands on the door handle, props are kept inside the frame
- the "note" text template, the perspective rug, figure / ground separation, motivated night light
- one look for all texts ("look"), firmer caption plate, hand away from the ponytail, a step to the door, auto faces,
  a foreground element when a room repeats
Run: python3 tests/test_design28.py"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
import numpy as np
from engine import shots as SH, typo, render as R, cine, atmos, shots_pro as SP, shots_geo31 as G31
ok = []


def check(name, cond, info=""):
    ok.append(bool(cond)); print(("PASS " if cond else "FAIL ") + name + (f"  [{info}]" if info else ""))


# ---------------------------------------------------------------- floor extension (9:16 black band)
img = np.zeros((100, 40, 4), np.uint8); img[..., :3] = 120; img[..., 3] = 255
import skia
src = skia.Image.fromarray(img)
try:
    out = SH._extend_floor(src, 30); a = out.toarray()
    check("floor extended below the set", a.shape[0] == 130, a.shape)
    check("extension is not black", a[-1, :, :3].mean() > 60, a[-1, :, :3].mean())
    check("extension darkens gently", a[-1, :, :3].mean() <= a[99, :, :3].mean() + 1)
except Exception as e:
    check("floor extension runs", False, e)
check("keep-in-set camera guard exists", hasattr(R, "_keep_in_set"))

# ---------------------------------------------------------------- texts
check("note template", "note" in typo.TEMPLATES and typo.TEMPLATES["note"].get("kind") == "note")
typo.set_look({"look": {"font_ar": "cairo", "font_en": "montserrat", "accent": "#FFC94A", "strict": True}})
st = typo.resolve({"template": "info_card", "text": "x", "font_ar": "amiri"})
st = st[0] if isinstance(st, tuple) else st
check("look: one font pair on every template", st.get("font_ar") == "cairo", st.get("font_ar"))
check("look: one accent", st.get("accent_col") == "#FFC94A", st.get("accent_col"))
al = typo.resolve({"template": "alert", "text": "x"}); al = al[0] if isinstance(al, tuple) else al
check("look: an alert keeps its red", al.get("accent_col") == "#FF4D5E", al.get("accent_col"))
nt = typo.resolve({"template": "note", "text": "x"}); nt = nt[0] if isinstance(nt, tuple) else nt
check("look: a note keeps its hand writing", nt.get("font_ar") == "aref", nt.get("font_ar"))
typo.set_look({})
fam = typo.font_families({"shots": [{"texts": [{"template": "title"}, {"template": "quote"}, {"template": "plain", "font_ar": "tajawal"}]}]})
check("font families counted for the lint", len(fam) >= 3, fam)
check("caption plate firmer (same size)", atmos.CAP_BG >= 200)

# ---------------------------------------------------------------- maps
check("calm colour for other countries", G31._calm("#F4B183", ["#F4B183", "#A9D18E"], {"dark": False}, 1.0) != "#F4B183")
check("calm 0 keeps the colour", G31._calm("#F4B183", ["#F4B183"], {}, 0) == "#F4B183")
class _S: pass
s = _S(); s.spec = {"kind": "geomap", "style": "political"}; s.vig = .64
check("light map: gentle vignette", R._vig_of(s) <= .15, R._vig_of(s))
check("light map: little bloom", R._bloom_of(s) <= .15)
s.spec = {"kind": "geomap", "style": "documentary_dark"}
check("dark map keeps its vignette", R._vig_of(s) == .64)

# ---------------------------------------------------------------- props / characters
check("lock / padlock real sizes", "lock" in SP.SMALL_REAL and "padlock" in SP.SMALL_REAL)
check("lock goes on the door", "lock" in SP.ON_DOOR and SP.DOOR_HANDLE)
check("reach distance for doors", SP.REACH > 100)
check("hand swap for long hair", SH._back_hair({"hair": "ponytail"}) and SH._raised("gesture") and not SH._raised("down"))
check("hand swap while easing", SH._raised(("lerp", "down", "gesture", .5)))
f1 = R._auto_face("omar", {"skin": "tan"}); f2 = R._auto_face("omar", {"skin": "tan"})
check("auto face is stable per character", f1 == f2 and "face_shape" in f1 and "nose" in f1)
check("auto face keeps hand-written keys", R._auto_face("x", {"nose": "big"})["nose"] == "big")
check("auto face leaves roles alone", "face_shape" not in R._auto_face("x", {"role": "doctor"}))
faces = {R._auto_face(n, {})["face_shape"] + R._auto_face(n, {})["nose"] for n in ("a", "b", "c", "d", "e", "f", "g", "h")}
check("auto faces vary", len(faces) >= 4, len(faces))

# ---------------------------------------------------------------- foreground element on a repeated room
class _T: pass
tl = _T(); tl.shots = [{"spec": {"kind": "stage", "set": "home"}}, {"spec": {"kind": "stage", "set": "home"}}, {"spec": {"kind": "stage", "set": "street"}}]
sh = _T(); sh.tl = tl; sh.sh = {"k": 1}; sh.spec = tl.shots[1]["spec"]
check("repeat run counts the same room", cine.repeat_run(sh) == 1)
sh.sh = {"k": 0}; check("first shot in a room: no repeat", cine.repeat_run(sh) == 0)

print(f"\n{sum(ok)}/{len(ok)} passed"); sys.exit(0 if all(ok) else 1)
