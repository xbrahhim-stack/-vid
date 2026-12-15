import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import skia
from engine import typo, artext
out = sys.argv[1] if len(sys.argv) > 1 else "/tmp/bidi.png"
S = ["(≈ 100 ميغاواط)", "طاقة تعادل مدينة صغيرة (≈ 100 ميغاواط).", "المترجم: أنا لا أعرف", "تنبيه: Breaking News", "في 12/12/2026 أعلنت NVIDIA عن 26.49$ مليار", "«الذكاء الاصطناعي» [AI] {2026}", "سعر الفائدة 5.25% والتضخم 3.1%", "iPhone 17 Pro Max هو أفضل جوال؟", "He said: \"مرحبا بالعالم\" and left.", "الرقم ٣٫١٤ والعدد 1,234,567", "(Hello) مرحبا (World)", "أ.د. محمد - Dr. Smith / مدير"]
face = typo.get_face("cairo", "montserrat", 600); sz = 50
s = skia.Surface(1500, 90 * len(S)); c = s.getCanvas(); c.clear(skia.Color(24, 30, 44)); p = skia.Paint(Color=skia.Color(255, 255, 255), AntiAlias=True)
for i, t in enumerate(S):
    w = artext.width(t, face, sz); x = 1460 - w if artext.is_rtl(t) else 40; artext.draw(c, t, x, 62 + 90 * i, face, sz, p)
s.makeImageSnapshot().save(out, skia.kPNG, 100)
