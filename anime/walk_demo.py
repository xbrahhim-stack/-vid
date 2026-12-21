import sys, math, subprocess, skia
import paths as PA
import anime_draw as A, anime_body as B, places as PL
import trailer as T
W, H, FPS, DUR = 1920, 1080, 30, 13.0
ONLY = [float(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else None
PORT = PL.port_night(); CORR = PL.corridor(); HOSP = PL.hospital(); RAIN = PL.Rain()
def grade(c, g, fn):
    c.saveLayer(None, skia.Paint(ColorFilter=g)); fn(); c.restore()
def shot1(c, t, lt):
    pan = lt * 220
    TW = 2000; src = skia.Rect(40, 0, 40 + TW, 1160); base = -(pan % (2 * TW))
    for k in range(0, 3):
        x0 = base + k * 2 * TW
        c.drawImageRect(PORT, src, skia.Rect(x0, -40, x0 + TW, 1120))
        c.save(); c.translate(x0 + 2 * TW, -40); c.scale(-1, 1); c.drawImageRect(PORT, src, skia.Rect(0, 0, TW, 1160)); c.restore()
    RAIN.back(c, t)
    x = 420 + lt * 230
    def f():
        B.draw_side(c, "minato", t, x, 1000, .34, walk=lt / 1.15, emotion="tired", blink=A.blink_at(t, 2.8), extra=dict(hair="#141826"))
        c.drawRect(skia.Rect(0, 0, W, H), skia.Paint(Shader=skia.GradientShader.MakeLinear([(x - 120, 0), (x + 160, 0)], [A.C('#000814', 120), A.C('#7FE6FF', 0), A.C('#FFD9A0', 120)], [0, .5, 1]), BlendMode=skia.BlendMode.kSrcATop))
    grade(c, skia.ColorFilters.Matrix([.85, .04, 0, 0, .02, 0, .82, 0, 0, .02, 0, 0, .95, 0, .05, 0, 0, 0, 1, 0]), f)
    RAIN.front(c, t)
def shot2(c, t, lt):
    c.drawImage(CORR, -80, -40)
    u = lt / 4.5; s = .2 + .2 * u; y = 700 + 360 * u
    grade(c, T.G_COLD, lambda: B.draw_full(c, "akari", t, 880, y, s, walk=lt / 1.0, emotion="worried", blink=A.blink_at(t, 2.6, .5)))
def shot3(c, t, lt):
    c.drawImage(HOSP, -80, -40); PL.ecg(c, t, -80, -40)
    talk = T.talk(lt, .6, 2.4)
    grade(c, T.G_DAY, lambda: (B.draw_full(c, "shizue", t, 640, 1030, .42, pose="chest", emotion="sad", talk=talk, blink=A.blink_at(t, 2.4)),
                               B.draw_full(c, "minato", t, 1260, 1040, .42, pose="idle", emotion="tired", look=(-10, 2), blink=A.blink_at(t, 3.1, 1.2),
                                           extra=dict(bandage=True), head_tilt=-3)))
    T.sub_at(c, lt, .5, 3.3, "Let's go home... Hayate.", "يلا نرجع البيت… هاياتي.")
SH = [(0, 5.0, shot1), (5.0, 9.5, shot2), (9.5, 13.0, shot3)]
def frame(t):
    s = skia.Surface(W, H); c = s.getCanvas(); c.clear(skia.ColorBLACK)
    for t0, t1, fn in SH:
        if t0 <= t < t1:
            fn(c, t, t - t0)
            k = max(1 - (t - t0) / .3, 1 - (t1 - t) / .3)
            if k > 0: c.drawPaint(skia.Paint(Color=skia.Color(0, 0, 0, int(255 * min(1, k)))))
    c.drawRect(skia.Rect(0, 0, W, 70), skia.Paint(Color=skia.ColorBLACK)); c.drawRect(skia.Rect(0, H - 70, W, H), skia.Paint(Color=skia.ColorBLACK))
    return s.makeImageSnapshot()
if ONLY:
    for tt in ONLY: frame(tt).save(f"wd_{tt:04.1f}.png", skia.kPNG)
    sys.exit()
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", PA.MUSIC, "-t", str(DUR), "-af", f"afade=t=out:st={DUR-1.5}:d=1.5", PA.work("wd_music.wav")])
ff = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", PA.work("wd_music.wav"),
                       "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-c:a", "aac", "-shortest", sys.argv[1]], stdin=subprocess.PIPE)
for i in range(int(DUR * FPS)): ff.stdin.write(frame(i / FPS).toarray(colorType=skia.kRGBA_8888_ColorType).tobytes())
ff.stdin.close(); ff.wait(); print(sys.argv[1])
