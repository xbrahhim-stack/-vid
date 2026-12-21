import sys, skia
import paths as PA
import anime_draw as A
from engine import kit
AR = kit._face("pro31/Almarai-Bold.ttf", "pro31/Almarai-Bold.ttf")
W, H = 1920, 1080
s = skia.Surface(W, H); c = s.getCanvas()
c.drawPaint(skia.Paint(Color=A.C('#D6DEE8')))
rows = [("minato", ["neutral", "shock", "angry", "shout", "pain", "sad"]), ("akari", ["smile", "happy", "worried", "cry", "sob", "shock"])]
names = dict(neutral="عادي", shock="صدمة", angry="غضب", shout="صراخ", pain="ألم", sad="حزن", smile="ابتسامة", happy="فرح", worried="قلق", cry="بكاء", sob="انهيار")
for r, (k, exs) in enumerate(rows):
    for i, e in enumerate(exs):
        x, y = 160 + i * 320, 260 + r * 520
        c.save(); c.clipRect(skia.Rect(x - 155, y - 250, x + 155, y + 250))
        A.draw_bust(c, A.CHARS[k], 0.4, x, y - 20, .95, emotion=e)
        c.restore()
        kit.label(c, names[e], x, y + 250, 36, (30, 30, 40), font=AR, align='center')
s.makeImageSnapshot().save("expr.png", skia.kPNG)
# new characters
s = skia.Surface(W, H); c = s.getCanvas(); c.drawPaint(skia.Paint(Color=A.C('#D6DEE8')))
for i, (k, e) in enumerate([("soma", "tired"), ("inukai", "grin"), ("himuro", "cold"), ("minato", "cry")]):
    A.draw_bust(c, dict(A.CHARS[k], bandage=(k == "minato")), .3, 240 + i * 480, 420, 1.3, emotion=e)
s.makeImageSnapshot().save("new_chars.png", skia.kPNG)
