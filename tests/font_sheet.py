"""Font specimen: python3 tests/font_sheet.py <outdir>  -> arabic.png / english.png / weights.png / mixed.png (every font, real shaping)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import skia
from engine import typo, artext
out = sys.argv[1] if len(sys.argv) > 1 else "/tmp/fs"; os.makedirs(out, exist_ok=True)
AR = "حرب الذكاء الاصطناعي ١٢٣ — ٢٠٢٦/١٢/١٢"; EN = "The quick brown fox 1,234.56 — 2026"; MIX = "شركة NVIDIA حققت 26.49$ مليار (٪٥٠) في Q3 2025"
def sheet(name, rows, w=1500, rh=150):
    s = skia.Surface(w, rh * len(rows)); c = s.getCanvas(); c.clear(skia.Color(24, 30, 44))
    for i, (lab, face, text, size) in enumerate(rows):
        y = rh * i + rh * .62; c.drawString(lab, 14, rh * i + 28, skia.Font(None, 20), skia.Paint(Color=skia.Color(150, 170, 200), AntiAlias=True))
        wd = artext.width(text, face, size); x = (w - 40 - wd) if artext.is_rtl(text) else 30
        artext.draw(c, text, x if artext.is_rtl(text) else 30, y, face, size, skia.Paint(Color=skia.Color(255, 255, 255), AntiAlias=True))
    s.makeImageSnapshot().save(f"{out}/{name}.png", skia.kPNG, 100)
sheet("arabic", [(f"{k}  ({typo.FONTS[k]['family']})", typo.get_face(k, "montserrat", 700), AR, 64) for k in typo.AR_FONTS])
sheet("english", [(f"{k}  ({typo.FONTS[k]['family']})", typo.get_face("cairo", k, 700), EN, 64) for k in typo.EN_FONTS])
sheet("mixed", [(f"{a} + {e}", typo.get_face(a, e, 700), MIX, 58) for a, e in (("cairo", "montserrat"), ("tajawal", "poppins"), ("almarai", "roboto"), ("amiri", "playfair"), ("noto_sans_arabic", "inter"), ("changa", "oswald"), ("alexandria", "open_sans"), ("plex_arabic", "lato"), ("noto_naskh", "merriweather"), ("marhey", "kalam"))])
sheet("weights", [(f"cairo / montserrat weight {w}", typo.get_face("cairo", "montserrat", w), "الوزن " + str(w) + " Weight " + str(w), 64) for w in (200, 300, 400, 500, 600, 700, 800, 900)])
print("ok", out)
