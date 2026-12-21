"""「もう一つの名前」 — 60 s trailer (picture + synthesized sound)."""
import sys, math, random, subprocess, wave
import numpy as np, skia
import paths as PA
import anime_draw as A
import places as PL
from engine import kit, artext

W, H, FPS = 1920, 1080, 30
DUR = 60.0
OUT = sys.argv[1] if __name__ == "__main__" and len(sys.argv) > 1 else PA.out("trailer.mp4")
ONLY = [float(x) for x in sys.argv[2].split(",")] if __name__ == "__main__" and len(sys.argv) > 2 else None   # preview: render stills at these times

AR = kit._face("pro31/Almarai-Bold.ttf", "pro31/Almarai-Bold.ttf")
EN = kit._face("pro31/Poppins-SemiBold.ttf", "pro31/Poppins-SemiBold.ttf")
FD = PA.FONTS
MIN = artext.Face(FD + "ShipporiMincho-ExtraBold.ttf", FD + "ShipporiMincho-ExtraBold.ttf")
JPG = PL.JP
CH = A.CHARS

def M(*v): return skia.ColorFilters.Matrix(list(v))
G_NIGHT = M(.70, .04, 0, 0, 0, 0, .68, 0, 0, 0, 0, 0, .84, 0, .02, 0, 0, 0, 1, 0)
G_LAMP = M(1.0, 0, 0, 0, .02, 0, .88, 0, 0, 0, 0, 0, .72, 0, 0, 0, 0, 0, 1, 0)
G_DAY = M(1.0, 0, 0, 0, 0, 0, 1.0, 0, 0, 0, 0, 0, 1.02, 0, .01, 0, 0, 0, 1, 0)
G_COLD = M(.84, 0, 0, 0, 0, 0, .94, 0, 0, 0, 0, 0, .92, 0, .01, 0, 0, 0, 1, 0)
G_SCREEN = M(.58, 0, 0, 0, 0, 0, .70, 0, 0, 0, 0, 0, 1.0, 0, .04, 0, 0, 0, 1, 0)
G_OFFICE = M(1.0, .05, 0, 0, 0, 0, .80, 0, 0, 0, 0, 0, .52, 0, 0, 0, 0, 0, 1, 0)
G_RED = M(.92, 0, 0, 0, .04, 0, .52, 0, 0, 0, 0, 0, .62, 0, .02, 0, 0, 0, 1, 0)
def G_FIRE(t): f = 1 + .08 * math.sin(t * 31) + .05 * math.sin(t * 17); return M(1.12 * f, .1, 0, 0, .05, 0, .70 * f, 0, 0, 0, 0, 0, .42, 0, 0, 0, 0, 0, 1, 0)
GRAY = M(.33, .59, .11, 0, 0, .33, .59, .11, 0, 0, .33, .59, .11, 0, 0, 0, 0, 0, 1, 0)

def ease(u): u = max(0, min(1, u)); return u * u * (3 - 2 * u)

def char(c, key, t, x, y, s, grade, rim=None, extra=None, **kw):
    ch = dict(CH[key], **(extra or {}))
    c.saveLayer(None, skia.Paint(ColorFilter=grade))
    A.draw_bust(c, ch, t, x, y, s, **kw)
    if rim:   # (left colour, right colour) light only on the character
        (lc, la), (rc, ra) = rim
        c.drawRect(skia.Rect(0, 0, W, H), skia.Paint(Shader=skia.GradientShader.MakeLinear([(x - 260 * s, 0), (x + 260 * s, 0)], [A.C(lc, la), A.C(lc, 0), A.C(rc, ra)], [0, .45, 1]), BlendMode=skia.BlendMode.kSrcATop))
    c.restore()

def talk(t, t0, t1):
    if not (t0 <= t <= t1): return 0.0
    return max(0.0, .5 + .5 * math.sin(t * 19) * math.sin(t * 7.3 + 1))

def sub(c, en, ar, a=1.0):
    if a <= 0: return
    kit.label(c, en, W / 2, H - 150, 42, (255, 255, 255), font=EN, align='center', stroke=8, stroke_col=(0, 0, 0), alpha=a, skew=0)
    kit.label(c, ar, W / 2, H - 92, 42, (255, 226, 120), font=AR, align='center', stroke=8, stroke_col=(0, 0, 0), alpha=a)

def sub_at(c, lt, t0, t1, en, ar):
    a = min(ease((lt - t0) / .2), ease((t1 - lt) / .2)) if t0 <= lt <= t1 else 0
    sub(c, en, ar, a)

def card(c, lt, d, jp, en, ar):
    c.drawPaint(skia.Paint(Color=skia.ColorBLACK))
    a = min(ease((lt - .2) / .6), ease((d - lt) / .5))
    sz = 92; w = artext.width(jp, MIN, sz)
    c.save(); c.translate(W / 2, 470); s_ = 1 + .03 * lt / d; c.scale(s_, s_)
    artext.draw(c, jp, -w / 2, 0, MIN, sz, skia.Paint(Color=skia.Color(255, 255, 255, int(255 * a)), AntiAlias=True)); c.restore()
    kit.label(c, en, W / 2, 600, 40, (220, 220, 230), font=EN, align='center', alpha=a * .95, skew=0)
    kit.label(c, ar, W / 2, 668, 44, (255, 214, 120), font=AR, align='center', alpha=a)

def flash(c, k):
    if k > 0: c.drawPaint(skia.Paint(Color=skia.Color(255, 255, 255, int(255 * min(1, k)))))

def cam(c, lt, d, z0=1.0, z1=1.06, cx=W / 2, cy=H / 2, dx=0, dy=0):
    u = ease(lt / d); z = z0 + (z1 - z0) * u
    c.translate(cx + dx * u, cy + dy * u); c.scale(z, z); c.translate(-cx, -cy)

BG = {}
def bg(name, fn):
    if name not in BG: BG[name] = fn()
    return BG[name]
RAIN = PL.Rain()

# ================================================================== shots: (start, end, function(c, t, lt, d))
def s_card1(c, t, lt, d): card(c, lt, d, "ある夜、兄は死んだ。", "One night, my brother died.", "في ليلة… مات أخوي.")

def s_port(c, t, lt, d):
    c.drawImage(bg("port", PL.port_night), -80 - 30 * ease(lt / d), -40); RAIN.back(c, t)
    c.save(); cam(c, lt, d, 1.0, 1.08, 1200, 430)
    char(c, "minato", t, 1200, 470, 1.8, G_NIGHT, (('#7FE6FF', 90), ('#000814', 165)), extra=dict(hair="#141826", hair_hi="#2E3650"),
         blink=max(.0, A.blink_at(t, 2.6, 1.1)), emotion="tired", look=(-6, 2))
    c.restore(); RAIN.front(c, t)
    sub_at(c, lt, .4, d - .2, "This city... it always smells like rain.", "هالمدينة… دايم ريحتها مطر.")

def s_ware(c, t, lt, d):
    c.drawImage(bg("ware", PL.warehouse), -80, -40); PL.lamp_cone(c, t, 760)
    c.save(); cam(c, lt, d, 1.0, 1.05, 760, 420)
    char(c, "hayate", t, 760, 500, 1.7, G_LAMP, (('#FFE2B0', 110), ('#000000', 170)), blink=A.blink_at(t, 3.0, .4), emotion="soft",
         talk=talk(lt, .6, 1.8), look=(4, 0))
    c.restore()
    sub_at(c, lt, .5, d - .1, "...You came, Minato.", "…جيت، ميناتو.")

def s_gas(c, t, lt, d):
    c.drawImage(bg("ware", PL.warehouse), -80, -40); PL.lamp_cone(c, t, 760)
    c.save(); cam(c, lt, d, 1.25, 1.55, 760, 380)
    char(c, "hayate", t, 760, 500, 1.7, G_LAMP, (('#FFE2B0', 110), ('#000000', 170)), emotion="shock", talk=0)
    c.restore()
    sub_at(c, lt, .2, d, "...Gasoline?", "…بنزين؟")

def s_boom(c, t, lt, d):
    c.drawPaint(skia.Paint(Color=A.C('#FFF4E0')))
    sz = 150; jp = "湊、伏せろ！！"; w = artext.width(jp, MIN, sz)
    sh = 18 * (1 - lt / d) * math.sin(t * 90)
    artext.draw(c, jp, W / 2 - w / 2 + sh, 560, MIN, sz, skia.Paint(Color=A.C('#B3200A'), AntiAlias=True))
    kit.label(c, "Minato, get down!!", W / 2, 700, 46, (60, 20, 10), font=EN, align='center', skew=0)
    kit.label(c, "ميناتو، انبطح!!", W / 2, 770, 50, (120, 30, 10), font=AR, align='center')

def s_fire_h(c, t, lt, d):
    c.drawImage(bg("ware", PL.warehouse), -80, -40)
    sh = 6 * math.sin(t * 40) * max(0, 1 - lt)
    c.save(); c.translate(sh, 0); cam(c, lt, d, 1.1, 1.2, 900, 420)
    char(c, "hayate", t, 900, 520, 1.75, G_FIRE(t), (('#FFB43A', 150), ('#200000', 200)), emotion="pain" if lt < 1.2 else "sad",
         talk=talk(lt, 1.4, 3.2), head_tilt=-6, extra=dict(coat="#20283A"))
    c.restore(); PL.fire(c, t, 1.0)
    sub_at(c, lt, 1.3, d - .1, "Minato... take care of Mom...", "ميناتو… أمي… أمانة عندك…")

def s_fire_m(c, t, lt, d):
    c.drawImage(bg("ware", PL.warehouse), -80, -40)
    c.save(); cam(c, lt, d, 1.15, 1.35, 1000, 400)
    char(c, "minato", t, 1000, 520, 1.75, G_FIRE(t), (('#FFB43A', 160), ('#200000', 200)), emotion="shout", talk=0)
    c.restore(); PL.fire(c, t, 1.15)
    sub_at(c, lt, .1, d, "Brother!!", "أخوي!!")

def s_card2(c, t, lt, d): card(c, lt, d, "そして、世界は間違えた。", "And the world got it wrong.", "والعالم… غلط.")

def s_hosp_m(c, t, lt, d):
    c.drawImage(bg("hosp", PL.hospital), -80, -40); PL.ecg(c, t, -80, -40)
    c.save(); cam(c, lt, d, 1.0, 1.07, 960, 420)
    char(c, "minato", t, 960, 520, 1.7, G_DAY, (('#FFFFFF', 90), ('#203040', 90)), extra=dict(bandage=True, coat="#A8C4D0", coat_sh="#88A6B4", shirt="#BCD4DE"),
         emotion="shock" if lt > 1.6 else "tired", blink=A.blink_at(t, 2.2, .2) if lt < 1.6 else 0)
    c.restore()
    sub_at(c, lt, .3, d - .1, "Kurose Hayate-san... can you hear me?", "سيد كوروسي هاياتي… تسمعني؟")

def s_hosp_a(c, t, lt, d):
    c.drawImage(bg("hosp", PL.hospital), -40, -40)
    c.save(); cam(c, lt, d, 1.05, 1.12, 900, 420)
    char(c, "akari", t, 900, 500, 1.7, G_DAY, (('#FFFFFF', 110), ('#203040', 80)), emotion="cry", talk=talk(lt, .4, 2.6), head_tilt=4)
    c.restore()
    sub_at(c, lt, .3, d - .1, "Hayate...! Thank God...", "هاياتي…! الحمد لله…")

def s_hosp_s(c, t, lt, d):
    c.drawImage(bg("hosp", PL.hospital), -120, -40)
    c.save(); cam(c, lt, d, 1.0, 1.06, 1000, 420)
    char(c, "shizue", t, 1000, 520, 1.7, G_DAY, (('#FFFFFF', 100), ('#203040', 90)), emotion="sad", talk=talk(lt, 1.0, 1.9), blink=A.blink_at(t, 2.4, .9))
    c.restore()
    sub_at(c, lt, .8, d - .1, "...Welcome home.", "…الحمد لله على سلامتك.")

def s_news(c, t, lt, d):
    c.drawPaint(skia.Paint(Color=A.C('#05060C')))
    c.save(); cam(c, lt, d, 1.0, 1.08)
    PL.news_screen(c, t, 260, 110, 1400, 700, full=True); c.restore()
    sub_at(c, lt, .3, d, "Warehouse fire victim: Kurose Minato (27)", "ضحية حريق المستودع: كوروسي ميناتو (27)")

def s_street(c, t, lt, d):
    c.drawImage(bg("street", PL.street_night), -80, -40)
    PL.news_screen(c, t, 180, 140, 760, 400)
    c.save(); cam(c, lt, d, 1.0, 1.06, 1250, 450)
    flick = 1 + .06 * math.sin(t * 13)
    char(c, "minato", t, 1250, 520, 1.7, G_SCREEN, (('#9AC8FF', int(150 * flick)), ('#000000', 180)), extra=dict(coat="#3A4250"), emotion="shock", look=(-10, -4))
    c.restore()
    sub_at(c, lt, .3, d - .1, "That day... I heard the news of my own death.", "ذاك اليوم… سمعت خبر موتي.")

def s_card3(c, t, lt, d): card(c, lt, d, "兄の名前で、生きる。", "He lives on... under his brother's name.", "يعيش… باسم أخوه.")

def s_inukai(c, t, lt, d):
    c.drawImage(bg("office", PL.office), -80, -40); PL.smoke(c, t, 500, 980)
    c.save(); cam(c, lt, d, 1.1, 1.2, 1100, 420)
    char(c, "inukai", t, 1100, 520, 1.7, G_OFFICE, (('#FFB050', 120), ('#000000', 190)), emotion="grin", talk=talk(lt, .2, .9))
    c.restore(); PL.smoke(c, t * 1.3, 1500, 1100)
    sub_at(c, lt, .1, d, "Hello... Minato.", "هلا… ميناتو.")

def s_soma(c, t, lt, d):
    c.drawImage(bg("corr", PL.corridor), -80, -40)
    c.save(); cam(c, lt, d, 1.1, 1.18, 800, 420)
    char(c, "soma", t, 800, 520, 1.7, G_COLD, (('#FFFFFF', 80), ('#102018', 140)), emotion="cold", talk=talk(lt, .2, 1.2))
    c.restore()
    sub_at(c, lt, .1, d, "I know you're not Kurose Hayate.", "أعرف إنك مب كوروسي هاياتي.")

def s_himuro(c, t, lt, d):
    c.drawImage(bg("port_red", lambda: PL.port_night(seed=11, tint=('#3A0008', 90))), -80, -40); RAIN.back(c, t, (255, 190, 190))
    c.save(); cam(c, lt, d, 1.1, 1.18, 1150, 420)
    char(c, "himuro", t, 1150, 520, 1.7, G_RED, (('#FF4A4A', 130), ('#000000', 200)), emotion="cold", talk=talk(lt, .2, 1.0))
    c.restore(); RAIN.front(c, t, (255, 190, 190))
    sub_at(c, lt, .1, d, "Don't be late... Hayate.", "لا تتأخر… هاياتي.")

def s_akari2(c, t, lt, d):
    c.drawPaint(skia.Paint(Shader=PL.lin(0, 0, 0, H, ['#1A1424', '#2A1A2A'])))
    c.save(); cam(c, lt, d, 1.12, 1.22, 960, 420)
    char(c, "akari", t, 960, 520, 1.7, G_NIGHT, (('#C8A0FF', 120), ('#000000', 180)), emotion="sob", talk=talk(lt, .2, 1.3))
    c.restore(); RAIN.back(c, t)
    sub_at(c, lt, .1, d, "Then... who have I been loving?", "طيب… مين كنت أحب؟")

def s_mother2(c, t, lt, d):
    c.drawPaint(skia.Paint(Shader=PL.lin(0, 0, 0, H, ['#20180E', '#0E0A06'])))
    c.save(); cam(c, lt, d, 1.12, 1.2, 960, 420)
    char(c, "shizue", t, 960, 520, 1.7, G_LAMP, (('#FFC070', 120), ('#000000', 190)), emotion="cry", talk=talk(lt, .2, 1.2))
    c.restore()
    sub_at(c, lt, .1, d, "I knew... from the very first day.", "عرفتك… من أول يوم.")

def s_mirror(c, t, lt, d):
    c.drawImage(bg("mirror", PL.mirror_room), -80, -40)
    u = ease(lt / d)
    # left: Minato (colour)   right: Hayate (grey) -- the same face, the line between them cracks
    c.save(); c.clipRect(skia.Rect(0, 0, W / 2, H))
    char(c, "minato", t, W / 2 - 330, 560, 1.75, G_COLD, None, emotion="worried", look=(8, 0)); c.restore()
    c.save(); c.clipRect(skia.Rect(W / 2, 0, W, H))
    c.saveLayer(None, skia.Paint(ColorFilter=GRAY)); A.draw_bust(c, CH["hayate"], t, W / 2 + 330, 560, 1.75, emotion="soft", look=(-8, 0)); c.restore()
    c.drawPaint(skia.Paint(Color=A.C('#9EC4FF', 40))); c.restore()
    crack = A.path([('M', W / 2, 0), ('L', W / 2 + 18, 200), ('L', W / 2 - 14, 380), ('L', W / 2 + 22, 560), ('L', W / 2 - 10, 760), ('L', W / 2 + 12, H)])
    c.drawPath(crack, skia.Paint(Color=A.C('#FFFFFF', int(230 * u)), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=5))
    c.drawPath(crack, skia.Paint(Color=A.C('#FFFFFF', int(120 * u)), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=18, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 10)))

EMB = [(random.Random(i).uniform(0, W), random.Random(i + 99).uniform(60, 220), random.Random(i + 7).uniform(0, 10)) for i in range(90)]
def s_title(c, t, lt, d):
    c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial((W / 2, H * .55), W * .7, [A.C('#2A0A04'), A.C('#000000')])))
    for i, (x0, sp, ph) in enumerate(EMB):
        y = H - ((t + ph) * sp) % (H + 60); x = x0 + math.sin(t + i) * 25
        c.drawCircle(x, y, 2 + (i % 3), skia.Paint(Color=A.C(['#FFB040', '#FF7020', '#FFE0A0'][i % 3], 200), AntiAlias=True))
    a = ease((lt - .3) / 1.2); s_ = 1.08 - .08 * ease(lt / d)
    jp = "もう一つの名前"; sz = 150; w = artext.width(jp, MIN, sz)
    c.save(); c.translate(W / 2, 520); c.scale(s_, s_)
    artext.draw(c, jp, -w / 2, 0, MIN, sz, skia.Paint(Color=A.C('#FF3A1A', int(160 * a)), AntiAlias=True, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 22)))
    artext.draw(c, jp, -w / 2, 0, MIN, sz, skia.Paint(Color=A.C('#FFFFFF', int(255 * a)), AntiAlias=True)); c.restore()
    b = ease((lt - 1.4) / .8)
    kit.label(c, "T H E   S E C O N D   N A M E", W / 2, 640, 40, (235, 220, 210), font=EN, align='center', alpha=b, skew=0)
    kit.label(c, "الاسم الثاني", W / 2, 730, 64, (255, 200, 90), font=AR, align='center', alpha=b)
    flash(c, 1 - lt / .25 if lt < .25 else 0)

def s_soon(c, t, lt, d):
    c.drawPaint(skia.Paint(Color=skia.ColorBLACK)); a = min(ease(lt / .4), ease((d - lt) / .6))
    jp = "近日公開"; w = artext.width(jp, MIN, 70)
    artext.draw(c, jp, W / 2 - w / 2, 480, MIN, 70, skia.Paint(Color=skia.Color(255, 255, 255, int(255 * a)), AntiAlias=True))
    kit.label(c, "COMING SOON", W / 2, 570, 40, (220, 220, 230), font=EN, align='center', alpha=a, skew=0)
    kit.label(c, "قريباً", W / 2, 650, 50, (255, 200, 90), font=AR, align='center', alpha=a)

SHOTS = [(0.0, 4.5, s_card1), (4.5, 9.5, s_port), (9.5, 12.5, s_ware), (12.5, 14.0, s_gas), (14.0, 15.3, s_boom),
         (15.3, 19.2, s_fire_h), (19.2, 21.0, s_fire_m), (21.0, 24.0, s_card2), (24.0, 28.0, s_hosp_m), (28.0, 31.4, s_hosp_a),
         (31.4, 34.4, s_hosp_s), (34.4, 36.6, s_news), (36.6, 40.0, s_street), (40.0, 43.0, s_card3), (43.0, 44.6, s_inukai),
         (44.6, 46.3, s_soma), (46.3, 47.9, s_himuro), (47.9, 49.6, s_akari2), (49.6, 51.2, s_mother2), (51.2, 53.4, s_mirror),
         (53.4, 58.2, s_title), (58.2, 60.0, s_soon)]
FLASH_AT = [14.0, 15.3, 43.0, 44.6, 46.3, 47.9, 49.6, 51.2]

def frame(t):
    s = skia.Surface(W, H); c = s.getCanvas(); c.clear(skia.ColorBLACK)
    for t0, t1, fn in SHOTS:
        if t0 <= t < t1:
            c.save(); fn(c, t, t - t0, t1 - t0); c.restore()
            # dip in from black on scene starts (not after flashes / not cards)
            if fn not in (s_card1, s_card2, s_card3, s_boom, s_soon) and t0 not in FLASH_AT:
                k = 1 - (t - t0) / .25
                if k > 0: c.drawPaint(skia.Paint(Color=skia.Color(0, 0, 0, int(255 * k))))
            break
    for fa in FLASH_AT:
        if fa <= t < fa + .12: flash(c, 1 - (t - fa) / .12)
    c.drawRect(skia.Rect(0, 0, W, H), skia.Paint(Shader=skia.GradientShader.MakeRadial((W / 2, H / 2), W * .62, [skia.Color(0, 0, 0, 0), skia.Color(0, 0, 0, 140)], [.55, 1])))
    c.drawRect(skia.Rect(0, 0, W, 70), skia.Paint(Color=skia.ColorBLACK)); c.drawRect(skia.Rect(0, H - 70, W, H), skia.Paint(Color=skia.ColorBLACK))
    if t > DUR - .4: c.drawPaint(skia.Paint(Color=skia.Color(0, 0, 0, int(255 * (t - DUR + .4) / .4))))
    return s.makeImageSnapshot()

# ================================================================== sound (synthesized)
SR = 48000
def synth(path):
    n = int(DUR * SR); tt = np.arange(n) / SR; out = np.zeros(n)
    rng = np.random.default_rng(1)
    def env_box(a, b, fade=.4):
        e = np.clip((tt - a) / fade, 0, 1) * np.clip((b - tt) / fade, 0, 1); return e
    def lowpass(x, k):
        from scipy.signal import lfilter; a = math.exp(-2 * math.pi * k / SR); return lfilter([1 - a], [1, -a], x)
    def highpass(x, k): return x - lowpass(x, k)
    # drone pad through the whole trailer, swelling in the montage
    swell = .5 + .5 * np.clip((tt - 40) / 13, 0, 1) - .9 * np.clip((tt - 53.0) / .05, 0, 1) * (tt < 53.4)
    out += .05 * (np.sin(2 * np.pi * 55 * tt) + .6 * np.sin(2 * np.pi * 82.4 * tt) + .3 * np.sin(2 * np.pi * 110 * tt + np.sin(tt))) * (.6 + .4 * np.sin(tt * .7)) * swell * env_box(0, 59.6, 1.5)
    # rain
    noise = rng.standard_normal(n); rain = highpass(lowpass(noise, 7000), 500)
    rmask = env_box(3.8, 14.0, .6) + env_box(36.6, 40.0, .3) + env_box(46.3, 49.6, .1)
    out += .09 * rain * rmask
    # fire roar
    roar = lowpass(rng.standard_normal(n), 300) * (1 + .5 * np.sin(tt * 13))
    out += .55 * roar * env_box(14.0, 21.0, .2)
    crack_t = rng.uniform(14.5, 21, 40)
    for ct in crack_t:
        i = int(ct * SR); L = int(.03 * SR); out[i:i + L] += rng.standard_normal(L) * np.exp(-np.arange(L) / (L / 5)) * .25
    # hits (low boom)
    def boom(at, g=1.0, f0=90, f1=32, dur=1.6):
        i = int(at * SR); L = min(int(dur * SR), n - i); x = np.arange(L) / SR
        f = f1 + (f0 - f1) * np.exp(-x * 6); ph = 2 * np.pi * np.cumsum(f) / SR
        out[i:i + L] += g * .7 * np.sin(ph) * np.exp(-x * 2.6) + g * .15 * lowpass(rng.standard_normal(L), 900) * np.exp(-x * 9)
    for at, g in [(.15, .5), (4.5, .6), (14.0, 1.6), (21.0, .8), (24.0, .5), (34.4, .7), (40.0, .9), (43.0, .7), (44.6, .7), (46.3, .7), (47.9, .7), (49.6, .8), (51.2, .9), (53.4, 1.6), (58.2, .5)]:
        boom(at, g)
    # heartbeat in the montage
    hb = 40.2
    while hb < 52.8:
        for off, g in ((0, .9), (.22, .6)):
            i = int((hb + off) * SR); L = int(.18 * SR); x = np.arange(L) / SR
            out[i:i + L] += g * .5 * np.sin(2 * np.pi * 52 * x) * np.exp(-x * 22)
        hb += max(.48, .9 - (hb - 40) * .035)
    # hospital monitor beeps
    bt = 24.3
    while bt < 34.4:
        i = int(bt * SR); L = int(.12 * SR); x = np.arange(L) / SR
        out[i:i + L] += .08 * np.sin(2 * np.pi * 1000 * x) * np.clip(1 - x / .12, 0, 1); bt += .9
    # riser into the title (then silence for a beat)
    rs = env_box(50.4, 53.0, .2) * np.clip((tt - 50.4) / 2.6, 0, 1) ** 2
    out += .25 * highpass(rng.standard_normal(n), 2000) * rs
    out[int(53.0 * SR):int(53.4 * SR)] *= .05
    # soft piano motif (title + cards)
    def note(at, f, g=.18, dur=2.6):
        i = int(at * SR); L = min(int(dur * SR), n - i); x = np.arange(L) / SR
        tone = sum(np.sin(2 * np.pi * f * k * x) / k ** 1.6 for k in (1, 2, 3, 4)) * np.exp(-x * 2.2) * np.clip(x / .005, 0, 1)
        out[i:i + L] += g * tone
    for at, f in [(.4, 440), (1.4, 659.3), (2.4, 523.3), (21.2, 392), (22.2, 523.3), (40.2, 440), (41.1, 392), (54.0, 220), (54.0, 440), (55.0, 659.3), (56.0, 523.3), (57.0, 493.9), (58.4, 440)]:
        note(at, f)
    out = np.tanh(out * 1.2) * .8
    pcm = (np.clip(out, -1, 1) * 32767).astype(np.int16)
    with wave.open(path, "wb") as wv:
        wv.setnchannels(1); wv.setsampwidth(2); wv.setframerate(SR); wv.writeframes(pcm.tobytes())

if __name__ == "__main__":
    if ONLY:
        for tt_ in ONLY: frame(tt_).save(PA.out(f"prev_{tt_:05.1f}.png"), skia.kPNG)
        sys.exit()
    synth(PA.work("trailer.wav"))
    ff = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-i", PA.work("trailer.wav"), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-preset", "medium", "-c:a", "aac", "-b:a", "192k", "-shortest", OUT], stdin=subprocess.PIPE)
    N = int(DUR * FPS)
    for i in range(N):
        ff.stdin.write(frame(i / FPS).toarray(colorType=skia.kRGBA_8888_ColorType).tobytes())
        if i % 150 == 0: print(f"{i}/{N}", flush=True)
    ff.stdin.close(); ff.wait(); print(OUT)
