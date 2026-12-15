import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tests.mkproj import make_project
asp = sys.argv[1] if len(sys.argv) > 1 else "9:16"
T = lambda **k: k
shots = [
 dict(kind="stage", set="city_modern", s=[0], actors=[], texts=[T(template="title", text="حرب الذكاء الاصطناعي", text2="AI WAR · 2026", at="+0.2"), T(template="subheading", text="وثائقي من Trickat StickMan", at="+1.0")]),
 dict(kind="stage", set="office", s=[1], actors=[], texts=[T(template="heading", text="Chips, Energy & The Gap", at="+0.2"), T(template="person", text="د. أحمد الخالدي", text2="باحث في الذكاء الاصطناعي", at="+0.8"), T(template="place", text="الرياض، السعودية", at="+1.4", pos="bottom_right")]),
 dict(kind="stage", set="street", s=[2], actors=[], texts=[T(template="date", text="12 ديسمبر 2026", text2="December 12, 2026", at="+0.2"), T(template="stat", text="26.49 مليار$", text2="NVIDIA revenue Q3 · إيرادات الربع الثالث", at="+1.0", anim={"in": "zoom", "count": 1.6})]),
 dict(kind="stage", set="home", s=[3], actors=[], texts=[T(template="quote", text="الذكاء الاصطناعي هو الكهرباء الجديدة", text2="Andrew Ng", at="+0.2", anim={"in": "words", "dur": 1.4}), T(template="lower_third", text="مها العتيبي", text2="مديرة المشروع · Project Lead", at="+1.2")]),
 dict(kind="stage", set="alley", s=[4], actors=[], texts=[T(template="info_card", text="هل تعلم؟", text2="تحتاج مراكز البيانات الحديثة إلى طاقة تعادل مدينة صغيرة (≈ 100 ميغاواط).", at="+0.2"), T(template="alert", text="تنبيه: Breaking News", text2="تم رصد 3 حوادث · 2026/12/12", at="+1.2", pos="bottom")]),
 dict(kind="stage", set="park", s=[5], actors=[], texts=[T(template="subtitle", text="المترجم: أنا لا أعرف ماذا سيحدث غداً، لكنني أثق بأن العلم سينتصر.\nTranslator: I do not know what tomorrow brings, but I trust science will win.", at="+0.2", highlight=True, size=40)]),
 dict(kind="stage", set="bank", s=[6], actors=[], texts=[T(template="plain", text="Typewriter · آلة كاتبة", at="+0.2", anim={"in": "typewriter", "dur": 1.4}, font_ar="amiri", font_en="playfair", size=70, stroke={"w": 6, "color": "#000000"}, tracking=3), T(template="plain", text="خط Almarai + Bebas", font_ar="almarai", font_en="bebas", weight=800, size=70, fy=.75, at="+1.4", anim={"in": "slide", "dir": "left", "dist": 200}, color="gold")]),
]
unit_texts = ["هذه الجملة الأولى من الوثائقي", "الجملة الثانية عن الرقائق والطاقة", "وهنا الأرقام والتواريخ المهمة", "ثم اقتباس عن الذكاء الاصطناعي", "وتنبيه عن مراكز البيانات", "المترجم: أنا لا أعرف ماذا سيحدث غداً، لكنني أثق بأن العلم سينتصر", "ونختم بخطوط مختلفة"]
make_project("/tmp/ptypo_" + asp.replace(":", "x"), dict(lang="ar", aspect=asp, cast={}, music=False, captions=False, shots=shots), [4.0] * len(shots), unit_texts)
