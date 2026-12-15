"""PRO 3.1 showcase: Arabic / English / mixed typography + the new map engine + PRO 3.0 characters.   python3 tests/build_demo31.py OUTDIR 9:16|16:9
Silent voice-over (the film is previewed with on-screen text); the real thing uses your recording + SRT."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tests.mkproj import make_project
out, asp = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else "9:16")
T = lambda **k: k
CAST = {"ceo": dict(skin="fair", outfit="gown", color="#6A2A5A", hair="bob", hair_col="#2A1A14", build="slim", lashes=True, nose="button", necklace=True),
        "doctor": dict(role="doctor", skin="light", build="tall", glasses=True, nose="long", hair="side_part", hair_col="#6A4A2A"),
        "lawyer": dict(role="lawyer", skin="olive", nose="long", hair="slick", build="tall", glasses=True),
        "elder": dict(skin="olive", outfit="cardigan", color="#8A6A4A", hair="receding", hair_col="#BBBBBB", build="elder", moustache="walrus", item="cane", wrinkles=True)}
G = lambda i, **k: dict(kind="geomap", s=[i], **k)
shots = [
 dict(kind="stage", set="city_modern", s=[0], angle="wide", actors=[{"id": "ceo", "x": 500}, {"id": "lawyer", "x": 1400, "face": -.7}], events=[{"at": "+0.5", "do": "walk_to", "who": "ceo", "x": 800}],
      texts=[T(template="title", text="رحلة حول العالم", text2="AROUND THE WORLD · 2026", font_ar="alexandria", font_en="bebas", at="+0.2"), T(template="subheading", text="وثائقي بالخرائط الحية", pos="lower", at="+1.0", font_ar="tajawal")]),
 dict(kind="stage", set="office", s=[1], angle="medium", actors=[{"id": "doctor", "x": 600}, {"id": "ceo", "x": 1300, "face": -.7}],
      texts=[T(template="heading", text="Typography Engine", font_en="playfair", at="+0.2"), T(template="person", text="د. سارة المنصور", text2="خبيرة خرائط · Cartography Lead", at="+1.0", font_ar="almarai", font_en="inter"),
             T(template="plain", text="تم رفع 26.49 مليار$ في Q3 عام 2026 (≈ 12%)", pos="upper", at="+1.6", font_ar="cairo", font_en="montserrat", size=48, weight=700, anim={"in": "typewriter", "dur": 1.8})]),
 dict(kind="stage", set="street", s=[2], angle="wide", actors=[{"id": "elder", "x": 700}],
      texts=[T(template="quote", text="الخريطة هي أول لغة عالمية", text2="Anonymous · مجهول", at="+0.3", anim={"in": "words", "dur": 2.0}, font_ar="amiri", font_en="merriweather"), T(template="date", text="12 ديسمبر 2026", text2="December 12, 2026", pos="bottom", at="+2.6")]),
 G(3, style="realistic", camera=[{"view": "world"}, {"view": {"country": "Saudi Arabia"}, "at": "+1.0", "dur": 2.0}, {"view": {"city": "Riyadh", "span": 2.2}, "at": "+3.3", "dur": 1.6}], highlight=[{"country": "Saudi Arabia", "at": "+0.6"}], places=[{"city": "Riyadh", "at": "+4.8"}],
   texts=[T(template="place", text="المملكة العربية السعودية", text2="Saudi Arabia", at="+0.4"), T(template="place", text="الرياض", text2="Riyadh · 24.71°N 46.68°E", at="+4.9", pos="bottom_right")]),
 G(4, style="documentary_dark", camera=[{"view": {"places": ["Riyadh", "London"], "pad": .3}}], routes=[{"places": ["Riyadh", "London"], "mode": "great_circle", "vehicle": "plane", "at": "+0.5", "dur": 3.2, "style": "glow", "color": "#FF5A47"}],
   texts=[T(template="lower_third", text="الرياض ← لندن", text2="خط جوي مباشر · Direct flight", at="+0.6")]),
 G(5, style="political", fill={"Asia": "#FFD54A", "Africa": "#4EC27A", "Europe": "#9DC3E6", "North America": "#F4B183", "South America": "#C9A7E0", "Oceania": "#8FD9C7"}, camera=[{"view": "world"}], layers={"cities": False, "country_names": False}, lang="en",
   texts=[T(template="heading", text="Six continents · ست قارات", at="+0.2", pos="top", font_en="poppins", font_ar="changa")]),
 G(6, style="historical_paper", camera=[{"view": {"places": ["Mecca", "Damascus", "Baghdad"], "pad": .35}}], routes=[{"places": ["Mecca", "Damascus", "Baghdad"], "mode": "spline", "vehicle": "camel", "color": "#8E2B1E", "style": "dash", "at": "+0.5", "dur": 3.4}], scalebar=True, lang="both",
   texts=[T(template="info_card", text="مسار توضيحي تقريبي", text2="Schematic route between real cities (not surveyed geometry)", at="+0.5", pos="bottom")]),
 dict(kind="stage", set="bank", s=[7], angle="medium", actors=[{"id": "lawyer", "x": 500}, {"id": "doctor", "x": 1400, "face": -.7}],
      texts=[T(template="stat", text="26.49 مليار$", text2="Revenue Q3 · إيرادات الربع الثالث", at="+0.3", pos="upper", size=84), T(template="alert", text="تنبيه", text2="هذه أرقام توضيحية للعرض فقط", at="+2.0", pos="bottom")]),
 G(8, style="stickman", camera=[{"view": "europe"}, {"view": {"city": "Paris", "span": 4.5}, "at": "+0.8", "dur": 2.6}], places=[{"city": "Paris", "at": "+3.4"}], lang="en", texts=[T(template="place", text="Paris", text2="France · فرنسا", at="+3.4", font_en="lato")]),
 dict(kind="stage", set="home", s=[9], angle="wide", actors=[{"id": "ceo", "x": 600}, {"id": "elder", "x": 1300, "face": -.7}],
      texts=[T(template="subtitle", text="هذا النص يُظلَّل كلمة بكلمة مع صوت المعلّق في الفيلم الحقيقي", text2="This line is highlighted word by word with the narration", at="+0.2", highlight={"color": "#FFD54A"})]),
 G(10, style="night", camera=[{"view": "east_asia"}, {"view": "north_america", "at": "+1.4", "dur": 3.0, "fly": True}], routes=[{"places": ["Tokyo", "New York"], "vehicle": "ship", "at": "+0.4", "dur": 4.0, "color": "#FFD54A"}], lang="ar",
   texts=[T(template="subheading", text="تحوّل سينمائي بين الخرائط: آسيا ← أمريكا", at="+0.3", pos="top")]),
 dict(kind="stage", set="city_modern", s=[11], angle="wide", actors=[{"id": "ceo", "x": 800}],
      texts=[T(template="title", text="Trickat StickMan", text2="PRO 3.1 · خطوط وخرائط", font_en="oswald", at="+0.2", size=110)]),
]
narr = ["رحلتنا تبدأ من الرياض", "خبيرة الخرائط تشرح", "الخريطة لغة عالمية", "من العالم إلى المملكة إلى الرياض", "رحلة جوية من الرياض إلى لندن", "ست قارات بألوان مختلفة", "طريق القوافل القديم", "ارتفاع الإيرادات بشكل لافت", "نصل إلى باريس", "هذا النص يظلل كلمة بكلمة", "من طوكيو إلى نيويورك", "نهاية العرض"]
make_project(out, dict(lang="ar", aspect=asp, cast=CAST, music=True, mood="adventure", captions=False, shots=shots), [5.5] * len(shots), narr)
