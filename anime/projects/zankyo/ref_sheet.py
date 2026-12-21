"""ZANKYO character turnaround from the engine rigs: front / side / back + face close-ups (python3 projects/zankyo/ref_sheet.py)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
import skia, anime_draw as A, anime_body as B
W, H = 1920, 1080
OUT = os.path.join(HERE, "refs")
for key, emo in (("ren", "cold"), ("elena", "soft")):
    s = skia.Surface(W, H); c = s.getCanvas()
    c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, 0), (0, H)], [A.C('#2A3244'), A.C('#141822')])))
    B.draw_full(c, key, .4, 260, 1040, .43, emotion=emo)
    B.draw_side(c, key, .4, 640, 1040, .43, emotion=emo)
    B.draw_full(c, key, .4, 1000, 1040, .43, back=True)
    B.draw_side(c, key, .9, 1330, 1040, .43, walk=.3, emotion=emo)
    c.save(); c.translate(1700, 300); c.scale(1.05, 1.05); A.draw_face(c, A.CHARS[key], .4, 0, None, (0, 0), emo, 0); A.draw_hair_front(c, A.CHARS[key], .4); c.restore()
    c.save(); c.translate(1700, 780); c.scale(1.05, 1.05); A.draw_face(c, A.CHARS[key], .4, 0, None, (0, 0), "shock" if key == "ren" else "sad", 0); A.draw_hair_front(c, A.CHARS[key], .4); c.restore()
    s.makeImageSnapshot().save(os.path.join(OUT, f"{key}_turnaround.png"), skia.kPNG)
print("ok")
