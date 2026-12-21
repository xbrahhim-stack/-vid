import sys, skia
import paths as PA
import anime_draw as A, anime_body as B
from engine import kit
AR = kit._face("pro31/Almarai-Bold.ttf", "pro31/Almarai-Bold.ttf")
W, H = 1920, 1080
s = skia.Surface(W, H); c = s.getCanvas(); c.drawPaint(skia.Paint(Color=A.C('#D6DEE8')))
items = [("minato", "pockets", "tired", "إيدينه بجيوبه"), ("hayate", "idle", "soft", "واقف"), ("akari", "wave", "happy", "تأشّر"), ("soma", "point", "cold", "يأشّر"),
         ("shizue", "chest", "sad", "يدها على صدرها"), ("inukai", "arms_out", "grin", "يفتح إيديه"), ("himuro", "idle", "cold", "واقف")]
for i, (k, p, e, lab) in enumerate(items):
    x = 140 + i * 274
    B.draw_full(c, k, .3, x, 1000, .4, pose=p, emotion=e)
    kit.label(c, lab, x, 1060, 30, (30, 30, 40), font=AR, align='center')
s.makeImageSnapshot().save("body_front.png", skia.kPNG)
s = skia.Surface(W, H); c = s.getCanvas(); c.drawPaint(skia.Paint(Color=A.C('#D6DEE8')))
for i in range(8):
    B.draw_side(c, "minato", .3, 130 + i * 235, 1000, .4, walk=i / 8, emotion="neutral")
s.makeImageSnapshot().save("body_side.png", skia.kPNG)
