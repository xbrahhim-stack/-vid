import sys, math, subprocess, skia
import paths as PA
import anime_draw as A, anime_body as B, places as PL, inserts as I
import trailer as T
W, H, FPS = 1920, 1080, 30
ONLY = [float(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else None
PORT = PL.port_night(); CORR = PL.corridor(); HOSP = PL.hospital(); OFF = PL.office(); RAIN = PL.Rain()

def dining():
    s = skia.Surface(PL.BW, PL.BH); c = s.getCanvas()
    c.drawPaint(skia.Paint(Shader=PL.lin(0, 0, 0, PL.BH, ['#6B5442', '#4A3A2E'])))
    for i in range(9): c.drawRect(skia.Rect(i * 260, 0, i * 260 + 6, 760), PL.P('#3A2C22', 120))                 # wall panels
    win = skia.Rect(1250, 150, 1750, 560); c.drawRect(win, skia.Paint(Shader=PL.lin(0, 150, 0, 560, ['#1A2440', '#2C3A60'])))
    for k in range(1, 3): c.drawRect(skia.Rect(1250 + k * 166, 150, 1256 + k * 166, 560), PL.P('#2A2018'))
    c.drawRect(skia.Rect(1236, 140, 1764, 572), skia.Paint(Color=A.C('#2A2018'), Style=skia.Paint.kStroke_Style, StrokeWidth=16))
    c.drawRect(skia.Rect(0, 760, PL.BW, PL.BH), skia.Paint(Shader=PL.lin(0, 760, 0, PL.BH, ['#3A2E26', '#241C16'])))
    c.drawRect(skia.Rect(300, 240, 560, 520), PL.P('#8A7A62')); c.drawRect(skia.Rect(318, 258, 542, 502), PL.P('#C8B48E'))     # a framed photo
    PL.glow(c, 1000, 60, 420, '#FFD7A0', 110)
    return PL._finish(s, 7)
DIN = dining()

def grade(c, g, fn):
    c.saveLayer(None, skia.Paint(ColorFilter=g)); fn(); c.restore()

def table_front(c, y=760):
    c.drawRect(skia.Rect(-40, y, W + 40, H), skia.Paint(Shader=PL.lin(0, y, 0, H, ['#7A5A3E', '#4A3424'])))
    c.drawRect(skia.Rect(-40, y, W + 40, y + 14), PL.P('#A27C58'))
    for bx, col in ((980, '#F4F0E8'), (1240, '#E8E2D4')):       # rice bowl + soup bowl
        c.drawOval(skia.Rect(bx - 110, y - 40, bx + 110, y + 30), PL.P(col)); c.drawOval(skia.Rect(bx - 96, y - 52, bx + 96, y - 18), PL.P('#FFFFFF' if bx < 1200 else '#B07A40'))
        A.stroke(c, A.path([('M', bx - 110, y - 8), ('Q', bx, y + 64, bx + 110, y - 8)]), A.LINE, 3)
    A.stroke(c, A.path([('M', 1440, y - 10), ('L', 1620, y - 40)]), '#5A3A22', 9); A.stroke(c, A.path([('M', 1446, y + 6), ('L', 1626, y - 22)]), '#5A3A22', 9)   # chopsticks on the LEFT-hand side
    for k in range(3):   # steam
        A.stroke(c, A.path([('M', 960 + k * 22, y - 70), ('Q', 940 + k * 22 + math.sin(k) * 20, y - 140, 970 + k * 22, y - 200)]), A.C('#FFFFFF', 50), 6)

def s_run(c, t, lt):
    pan = lt * 880
    TW = 2000; src = skia.Rect(40, 0, 40 + TW, 1160); base = -(pan % (2 * TW))
    for k in range(3):
        x0 = base + k * 2 * TW
        c.drawImageRect(PORT, src, skia.Rect(x0, -40, x0 + TW, 1120))
        c.save(); c.translate(x0 + 2 * TW, -40); c.scale(-1, 1); c.drawImageRect(PORT, src, skia.Rect(0, 0, TW, 1160)); c.restore()
    RAIN.back(c, t)
    for i in range(14):   # speed lines
        yy = 140 + (i * 137) % 800; xx = W - ((lt * 2600 + i * 377) % (W + 600))
        c.drawRect(skia.Rect(xx, yy, xx + 380, yy + 3), skia.Paint(Color=A.C('#FFFFFF', 40)))
    x = 760 + lt * 60
    def f():
        B.draw_side(c, "minato", t, x, 1010, .36, run=lt / .62, emotion="shout" if lt > 1.6 else "angry", blink=0, extra=dict(hair="#141826"))
        c.drawRect(skia.Rect(0, 0, W, H), skia.Paint(Shader=skia.GradientShader.MakeLinear([(x - 140, 0), (x + 180, 0)], [A.C('#000814', 120), A.C('#7FE6FF', 0), A.C('#FFB070', 80)], [0, .5, 1]), BlendMode=skia.BlendMode.kSrcATop))
    grade(c, T.G_NIGHT, f)
    RAIN.front(c, t)
    T.sub_at(c, lt, 1.6, 3.1, "Hayate!!", "هاياتي!!")

def s_dinner(c, t, lt):
    c.drawImage(DIN, -80 - lt * 10, -40)
    talk = T.talk(lt, .5, 2.2)
    def f():
        B.draw_side(c, "shizue", t, 330, 1060, .40, sit=True, chair=True, emotion="soft", talk=talk, blink=A.blink_at(t, 2.6), near_arm=(30, 60), far_arm=(20, 70))
        B.draw_full(c, "minato", t, 1110, 1160, .44, sit=True, chair=True, emotion="tired", look=(-8, 3), blink=A.blink_at(t, 3.0, .7), turn=-.35)
        table_front(c)
    grade(c, T.G_LAMP, f)
    T.sub_at(c, lt, .5, 3.2, "Eat it while it's warm.", "كُل وهو حار.")

def s_write(c, t, lt):
    I.writing_insert(c, lt, start=.4, per=.62)
    T.sub_at(c, lt, 3.3, 4.6, "I'm... Minato.", "أنا… ميناتو.")

def s_hands(c, t, lt):
    c.drawImage(CORR, -80 + lt * 8, -40)
    s = .44; xa, xb, gy = 840, 1080, 1080
    mid = ((xa + xb) / 2, gy - .30 / .44 * s * 1000 * .44 / .30 * .30)
    mid = ((xa + xb) / 2, gy - s * 1035)
    def f():
        B.draw_full(c, "minato", t, xa, gy, s, reach={"R": ((mid[0] - xa) / s, (mid[1] - gy) / s)}, emotion="sad", look=(8, 0), turn=.4, blink=A.blink_at(t, 3.2))
        B.draw_full(c, "akari", t, xb, gy, s, reach={"L": ((mid[0] - xb) / s, (mid[1] - gy) / s)}, emotion="worried" if lt < 1.4 else "soft", look=(-8, 0), turn=-.4, blink=A.blink_at(t, 2.7, .4))
    grade(c, T.G_COLD, f)
    T.sub_at(c, lt, .4, 2.7, "You're not alone.", "ما أنت لحالك.")

def s_shoulder(c, t, lt):
    c.drawImage(OFF, -80, -40); s = .46; xm, xs, gy = 820, 1160, 1100
    sx, sy = B.shoulder_at(xm, gy, s, 1)
    u = T.ease(lt / .9)                       # the hand travels onto the shoulder
    tx, ty = (sx - xs) / s, (sy - gy) / s
    rest = (-150, -1100)
    reach = {"L": (rest[0] + (tx - rest[0]) * u, rest[1] + (ty - rest[1]) * u, True)}
    def f():
        B.draw_full(c, "soma", t, xs, gy, s, arms=("R",), turn=-.45, emotion="sad", talk=T.talk(lt, 1.0, 2.4), blink=A.blink_at(t, 2.9))
        B.draw_full(c, "minato", t, xm, gy, s, emotion="tired", turn=.25, look=(6, 2), blink=A.blink_at(t, 3.3, .2))
        B.draw_full(c, "soma", t, xs, gy, s, arms=("L",), body=False, turn=-.45, reach=reach)
    grade(c, T.G_OFFICE, f)
    T.sub_at(c, lt, 1.0, 2.8, "Don't carry it alone.", "لا تشيلها لحالك.")

def s_hug(c, t, lt):
    c.drawImage(HOSP, -80, -40); PL.ecg(c, t, -80, -40)
    s = .42; hx = 860; gy = 1060
    u = T.ease(lt / 1.0); d = 300 - 152 * u
    def f():
        B.draw_side(c, "minato", t, hx + d, gy, s, facing=-1, parts=("far", "body"), far_arm=("ik", d / s + 10, -1350) if u > .5 else None, emotion="sad", lean=6 * u, extra=dict(bandage=True))
        B.draw_side(c, "shizue", t, hx, gy, s * .9, parts=("far", "body"), far_arm=("ik", d / s / .9 + 30, -1450), emotion="cry", lean=8 * u)
        if u > .5: B.draw_side(c, "minato", t, hx + d, gy, s, facing=-1, parts=("near",), near_arm=("ik", d / s + 40, -1300), lean=6 * u)
        B.draw_side(c, "shizue", t, hx, gy, s * .9, parts=("near",), near_arm=("ik", d / s / .9 + 50, -1350), lean=8 * u)
    grade(c, T.G_DAY, f)
    T.sub_at(c, lt, 1.0, 3.2, "I knew you... from the very first day.", "عرفتك… من أول يوم.")

def s_turn(c, t, lt):
    c.drawImage(CORR, -80, -40)
    tv = -.7 + .7 * T.ease((lt - .4) / 1.2)
    grade(c, T.G_COLD, lambda: B.draw_full(c, "akari", t, 960, 2350, 1.0, turn=tv, emotion="shock" if lt < 1.4 else "sad", look=(-12 * (1 - min(1, lt / 1.6)), 0), blink=A.blink_at(t, 2.5, .3)))
    T.sub_at(c, lt, 1.2, 2.4, "...Who are you?", "…مين أنت؟")

def s_phone(c, t, lt):
    I.phone_insert(c, lt, arrive=1.0)
    T.sub_at(c, lt, 1.5, 3.0, "Did you hide it?", "خبّيته؟")

def s_letter(c, t, lt):
    I.letter_insert(c, lt, read=min(.99, lt / 3.4))
    T.sub_at(c, lt, .4, 3.4, "Minato... I'm sorry. I always wanted to give your name back.", "ميناتو… آسف. كنت دايم أبي أرجّع لك اسمك.")

SH = []; tt = 0
for d, fn in ((3.2, s_run), (3.5, s_dinner), (4.8, s_write), (2.9, s_hands), (3.0, s_shoulder), (3.4, s_hug), (2.6, s_turn), (3.2, s_phone), (3.8, s_letter)):
    SH.append((tt, tt + d, fn)); tt += d
DUR = tt

def frame(t):
    s = skia.Surface(W, H); c = s.getCanvas(); c.clear(skia.ColorBLACK)
    for t0, t1, fn in SH:
        if t0 <= t < t1:
            fn(c, t, t - t0)
            k = max(1 - (t - t0) / .25, 1 - (t1 - t) / .25)
            if k > 0: c.drawPaint(skia.Paint(Color=skia.Color(0, 0, 0, int(255 * min(1, k)))))
    c.drawRect(skia.Rect(0, 0, W, 70), skia.Paint(Color=skia.ColorBLACK)); c.drawRect(skia.Rect(0, H - 70, W, H), skia.Paint(Color=skia.ColorBLACK))
    return s.makeImageSnapshot()

if ONLY:
    for x in ONLY: frame(x).save(PA.out(f"_md_{x:04.1f}.jpg"), skia.kJPEG)
    sys.exit()
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", PA.MUSIC, "-t", str(DUR), "-af", f"afade=t=in:d=0.5,afade=t=out:st={DUR-2}:d=2", PA.work("md_music.wav")])
ff = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", PA.work("md_music.wav"),
                       "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-c:a", "aac", "-shortest", sys.argv[1]], stdin=subprocess.PIPE)
for i in range(int(DUR * FPS)): ff.stdin.write(frame(i / FPS).toarray(colorType=skia.kRGBA_8888_ColorType).tobytes())
ff.stdin.close(); ff.wait(); print(sys.argv[1], DUR)
