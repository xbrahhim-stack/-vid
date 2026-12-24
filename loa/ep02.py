"""LAST ONE ALIVE - Episode 02 'The Blizzard Is Coming. You Have 24 Hours to Survive.'

Picture time = narration time (the voice starts at 0.0 and is never touched). Shot starts come from ep02_plan.
  python3 -m loa.ep02 stills <dir> t,t,...  |  python3 -m loa.ep02 video out.mp4 f0 f1
"""
import math, random, subprocess, sys
import numpy as np, skia
from . import char as C
from . import frost as F
from . import sets as S
from . import subscribe as SUB
from .ep02_plan import flat, END_AUDIO
from .char import col, fill, stroke, shape, log, _poly, LINE
from .frost import S1, light, glow, snow, gusts, whiteout, breath, room, light_room, table, thing, bighand, beam, plus
from .world import W, H, Camera, K, ease, lerp, lgrad, rgrad, blur, vignette, grain

C.V2 = True
FPS = 30; DUR = END_AUDIO; NF = int(round(DUR * FPS)); HS = .62; GY = 965
E = lambda t, a, d: ease(K(t, a, d))
PULSE = lambda t, a, d: math.exp(-(t - a) / d) if t >= a else 0.0        # impact that decays

# ------------------------------------------------------------------ outfits and room states
IN = dict(); COLD = dict(hood=1); JACK = dict(hood=1, jacket=1); FULL = dict(hood=1, jacket=1, scarf=1, gloves=1)
DAY = dict(out='dusk', amb='#8790A6', fire=.95, storm=.35, winglow=.5)
EVE = dict(out='night', amb='#5F6784', fire=1.0, storm=.5, winglow=.25)
STORM = dict(out='night', amb='#59627F', fire=.9, storm=1.0, bend=.9, swing=.8, winglow=.35, pile=.35)
ICE = dict(out='white', amb='#56648C', fire=.65, storm=1.0, frost=.55, pile=.7, swing=.35, winglow=.32, lamp=.7, temp=.35)
ROOF = dict(out='dark', amb='#4C5A84', fire=.5, storm=1.0, frost=.75, pile=.95, swing=.4, winglow=.25, lamp=.55, temp=.2, sag=.45)
DEAD = dict(out='dark', amb='#4A5D92', fire=0.0, storm=1.0, frost=1.0, pile=.9, swing=.15, winglow=.5, lamp=0.0, temp=.05, sag=.8, crk=1, crk2=1, floor_snow=.8, logs_in=0)


def blinkf(t, ph=0.0): return 1.0 if (t + ph) % 3.7 < .12 else 0.0


def hero(c, x, y=GY, t=0.0, feat=IN, shiver=0.0, s=HS, **kw):
    d = dict(view='front', dir=1, blink=blinkf(t), bob=2 + 4 * S1(t, 2.1), feat=feat, pack=False, t=t); d.update(kw)
    if feat.get('nlogs'): pass
    x += shiver * (2.4 * S1(t, 61) + 1.6 * S1(t, 83, 1)); C.draw(c, x, y, s, d)


def reach(deg): return 470 * HS * math.sin(math.radians(deg))      # how far a lean used to carry the upper body; for things that must meet it


def walk(ph, stride=1.0): l, b, s = C.walk_frame(ph, stride); return dict(legs=l, bob=b, swing=s)


def face_y(y=GY, s=HS, crouch=0): return y - (872 - crouch) * s


def cam(c, t, u, k, shake=0.0, rot=0.0):
    x, y, z, x1, y1, z1 = (tuple(k) + tuple(k[len(k) - 3:]))[:6] if len(k) == 3 else k
    Camera(lerp(x, x1, u), lerp(y, y1, u), z * (z1 / z) ** u, rot, shake).apply(c, t)


DOORL = [(1500, 330, 820, '#FFC98A', .55)]


def INS(c, t, u, k, st, act=None, front=None, after=None, shake=0.0, rot=0.0, vig=1.0, lamps=(), amb=None):
    s = dict(st)
    if amb: s['amb'] = amb
    c.save(); cam(c, t, ease(u), k, shake, rot); m = room(c, t, **s)
    if act: act(c)
    if front: front(c)
    light_room(c, t, m, lamps)
    if after: after(c)
    c.restore(); vignette(c, vig)


AMB = dict(dusk='#A3AEC4', night='#7785AE', storm='#8390AC', dawn='#E9DCD6')


def EXT(c, t, u, k, mood='dusk', bend=.2, cx=0.0, cab=None, act=None, after=None, sk=.6, wind=.4, gust=0.0, amb=None, lamps=(), shake=0.0, rot=0.0, vig=.9, near=True, skip=None, d=-1, back=None, clear=1.0):
    c.save(); cam(c, t, ease(u), k, shake, rot); F.forest(c, t, mood, bend, cx, near, skip)
    if back: back(c)
    if cab: q = dict(x=960, y=930, s=1.0, mood=mood); q.update(cab); F.cabin(c, t, **q)
    if act: act(c)
    light(c, amb or AMB[mood], lamps)
    if cab and q.get('window', 1) > 0 and not q.get('back') and q.get('bury', 0) < .9: F.cabin_light(c, q['x'], q['y'], q['s'], q.get('window', 1.0) * .8, q.get('lamp', 1.0))
    if after: after(c)
    c.restore()
    if gust: gusts(c, t, gust, d)
    if sk: snow(c, t, sk, wind, d)
    vignette(c, vig)


def bang(c, t, at, a=.55):   # impact flash
    k = PULSE(t, at, .09) if t < at + .5 else 0
    if k > .02: whiteout(c, a * k)


def fade(c, a, cl='#000000'):
    if a > 0: c.drawRect(skia.Rect(-10, -10, W + 10, H + 10), fill(cl, int(255 * min(1, a))))


def card(c, t, at, name, hrs, hold=1.9):
    k = t - at
    if 0 <= k < hold:
        a = min(1, (hold - k) / .35); fade(c, .86 * a); sp = 1 + .04 * k
        c.save(); c.translate(W / 2, 540); c.scale(sp, sp); c.translate(-W / 2, -540); S.text(c, name, W / 2, 470, 96, '#EDE8DA', int(255 * a * K(k, 0, .15))); S.countdown(c, t, hrs, y=640, size=124, a=int(255 * a), big=True); c.restore()


def bokeh(c, t, warm=1.0, base='#1E1712', cold=0.0):
    """Soft out-of-focus cabin behind the close-ups."""
    c.drawRect(skia.Rect(-900, -400, W + 900, H + 400), lgrad(0, 0, 0, H, [base, '#0E0B09'])); fl = 1 + .08 * S1(t, 9)
    if warm: c.drawCircle(260, 520, 760 * fl, rgrad(260, 520, 760 * fl, [('#E8762A', int(150 * warm)), ('#A8481A', int(60 * warm)), ('#A8481A', 0)], [0, .5, 1]))
    c.drawCircle(1500, 200, 520, rgrad(1500, 200, 520, [('#6F93C8', int(70 + 90 * cold)), ('#6F93C8', 0)]))
    for i in range(6): c.drawLine(-900, 90 + i * 110, W + 900, 84 + i * 110, stroke(3, '#000000', 60))


def tabletop(c, t, warm=1.0, y=760, cold=0.0):
    bokeh(c, t, warm, cold=cold); c.drawRect(skia.Rect(-900, y, W + 900, H + 300), lgrad(0, y, 0, H, ['#8A633F', '#573B24'])); c.drawLine(-900, y, W + 900, y, stroke(9)); c.drawLine(-900, y + 14, W + 900, y + 14, stroke(5, '#B58A5E'))
    for i in range(5): c.drawLine(-900, y + 60 + i * 60, W + 900, y + 66 + i * 58, stroke(3, '#4A3220'))


def close_light(c, t, warm=1.0, amb='#8E93A6', x=300, y=560, extra=()):
    light(c, amb, [(x, y, 1500 * (1 + .04 * S1(t, 9)), '#FFB070', .75 * warm)] + list(extra), (-1200, -600, 3600, 2000))


def phone(c, t, x, y, s, screen, ang=4, glowc='#9FC3FF', buzz=0.0):
    c.save(); c.translate(x + buzz * 9 * S1(t, 90), y); c.rotate(ang + buzz * 1.2 * S1(t, 77)); c.scale(s, s); glow(c, 0, 0, 760, glowc, 95)
    r = skia.RRect.MakeRectXY(skia.Rect(-226, -430, 226, 430), 54, 54); c.drawRRect(r, fill('#17181D')); c.drawRRect(r, stroke(12)); q = skia.RRect.MakeRectXY(skia.Rect(-204, -404, 204, 404), 36, 36)
    c.save(); c.clipRRect(q, doAntiAlias=True); screen(c); c.restore(); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-60, -396, 60, -372), 12, 12), fill('#17181D')); c.restore()


def bars(c, x, y, n=0, x_=True, bat=.3):
    for i in range(4): c.drawRect(skia.Rect(x + i * 14, y - 8 - i * 7, x + 9 + i * 14, y), fill('#FFFFFF' if i < n else '#5A6070'))
    if x_: c.drawLine(x + 60, y - 22, x + 78, y - 4, stroke(5, '#FF5A4A')); c.drawLine(x + 78, y - 22, x + 60, y - 4, stroke(5, '#FF5A4A'))
    c.drawRect(skia.Rect(140, y - 24, 184, y - 2), stroke(4, '#FFFFFF')); c.drawRect(skia.Rect(143, y - 21, 143 + 38 * bat, y - 5), fill('#FF5A4A' if bat < .1 else '#7ED08A'))


def scr_signal(c, t, big='No Signal', bat=.4, sub='Emergency calls unavailable', a=1.0):
    c.drawRect(skia.Rect(-210, -410, 210, 410), lgrad(0, -400, 0, 400, ['#1D2A44', '#0E1524'])); bars(c, -180, -340, 0, True, bat)
    S.text(c, '17:42' if bat > .1 else '--:--', 0, -180, 92, '#E6ECF6'); k = .75 + .25 * S1(t, 5)
    for i in range(4): c.drawRect(skia.Rect(-70 + i * 38, 60 - 20 - i * 24, -44 + i * 38, 60), stroke(6, '#8FA0BC', int(255 * k)))
    c.drawLine(-86, -60, 92, 84, stroke(13, '#FF5A4A')); S.text(c, big, 0, 170, 54, '#FFFFFF', int(255 * a)); S.text(c, sub, 0, 218, 22, '#9FB0CC', int(255 * a))


def scr_alert(c, t):
    f = .5 + .5 * math.copysign(1, S1(t, 9)); c.drawRect(skia.Rect(-210, -410, 210, 410), fill('#3A0E10')); c.drawRect(skia.Rect(-210, -410, 210, 410), fill('#C4242A', int(90 + 120 * f))); bars(c, -180, -340, 0, True, .38)
    p = _poly([(0, -270), (130, -50), (-130, -50)]); c.drawPath(p, fill('#FFD23F')); c.drawPath(p, stroke(12)); c.drawRect(skia.Rect(-10, -200, 10, -115), fill(LINE)); c.drawCircle(0, -84, 13, fill(LINE))
    r = skia.RRect.MakeRectXY(skia.Rect(-186, -10, 186, 250), 24, 24); c.drawRRect(r, fill('#16171C', 235)); S.text(c, 'WEATHER WARNING', 0, 48, 33, '#FF6A5A'); S.text(c, 'EXTREME', 0, 118, 58, '#FFFFFF'); S.text(c, 'BLIZZARD', 0, 180, 58, '#FFFFFF'); S.text(c, 'Take shelter now', 0, 226, 26, '#C9D2E0')


def radar(c, t, u, cx=0, cy=0, R=620):
    c.drawRect(skia.Rect(-1200, -900, 1200, 900), fill('#16304A')); r = random.Random(3)
    for (x, y, rr) in ((-500, -260, 420), (430, 300, 480), (-300, 420, 360), (640, -340, 340)): c.drawPath(_poly([(x - rr, y), (x - rr * .7, y - rr * .8, x, y - rr * .7), (x + rr * .9, y - rr * .6, x + rr, y + rr * .1), (x + rr * .5, y + rr * .8, x - rr * .2, y + rr * .6), (x - rr * .9, y + rr * .5, x - rr, y)]), fill('#24503F')); 
    for i in range(-10, 11): c.drawLine(i * 120, -900, i * 120, 900, stroke(2, '#FFFFFF', 26)); c.drawLine(-1200, i * 120, 1200, i * 120, stroke(2, '#FFFFFF', 26))
    X, Y = lerp(-620, -130, u), lerp(-330, -60, u); sz = lerp(.6, 1.25, u)
    c.save(); c.translate(X, Y); c.scale(sz, sz); c.rotate(-t * 38)
    for L, (rad, a) in enumerate(((430, 70), (330, 110), (210, 160), (110, 230))): c.drawCircle(0, 0, rad, rgrad(0, 0, rad, [('#FFFFFF', a), ('#DCEBFF', a // 2), ('#9CC4FF', 0)], [0, .6, 1]))
    for arm in range(4):
        p = skia.Path()
        for i in range(40): a = arm * 1.571 + i * .1; q = 26 + i * 11; (p.moveTo if i == 0 else p.lineTo)(q * math.cos(a), q * math.sin(a))
        c.drawPath(p, blur(stroke(46, '#FFFFFF', 130), 14))
    c.drawCircle(0, 0, 26, fill('#16304A')); c.restore()
    q = (t * 1.2) % 1; c.drawCircle(150, 90, 24 + 90 * q, stroke(7, '#FF4A3A', int(230 * (1 - q)))); c.drawCircle(150, 90, 20, fill('#FF4A3A')); c.drawCircle(150, 90, 20, stroke(6, '#FFFFFF')); S.text(c, 'YOU ARE HERE', 150, 46 if VERTICAL else 156, 34, '#FFFFFF')


def stormwall(c, t, k, cl='#DDE5EF'):
    """The front of the blizzard rolling over the mountains and swallowing the forest."""
    for L in range(3):
        for i in range(13):
            x = -1300 + i * 380 + 60 * S1(t, .7, i + L); top = lerp(860, 60, k) - 190 * S1(i * 1.7, 1, L) * k + L * 120; r = 420 + 70 * S1(t, .9, i * 2 + L)
            c.drawCircle(x, top + r * .7, r, rgrad(x, top + r * .7, r, [(('#F3F6FB', cl, '#C5D0DF')[L], 235), (cl, 170), (cl, 0)], [0, .55, 1]))


def puff(c, x, y, k, n=9, s=1.0, seed=1):
    """A burst of thrown snow, k 0..1."""
    if not 0 < k < 1: return
    r = random.Random(seed)
    for i in range(n):
        a = r.uniform(-2.9, -.25); v = r.uniform(80, 300) * s; xx = x + math.cos(a) * v * k; yy = y + math.sin(a) * v * k + 230 * s * k * k; c.drawCircle(xx, yy, r.uniform(8, 26) * s * (1 - .5 * k), fill('#F3F7FC', int(235 * (1 - k))))


def hp(x, d, h, view='side', y=GY, s=HS, crouch=0):   # world position of the near hand
    sx = {'side': -6 * d if True else 0, 'q': -62 * d, 'front': 94}[view]; return x + (sx + h[0]) * s, y + (-688 + crouch + h[1]) * s


# ================================================================== A. opening
def a01(c, t, u, lt):
    EXT(c, t, u, (960, 330, .74, 960, 610, 1.3), 'dusk', .25 + .25 * u, cab=dict(s=.5, bury=.04), back=lambda c: stormwall(c, t, .15 + .75 * ease(u)), sk=.7, wind=.55, gust=.25)


def a02(c, t, u, lt):
    def inner(c):
        c.drawRect(skia.Rect(-60, -560, 320, -250), lgrad(0, -560, 0, -250, ['#E8A050', '#B8682A'])); r = 26 * S1(t, 9)
        C.draw(c, 130, 92, .6, dict(view='front', expr='worried', look=(.3 * S1(t, 1.1), 0), blink=blinkf(t), pack=False, hands=((40 + r, 110), (-40 + r, 116)), bob=4 * S1(t, 2)))
        breath(c, 130, -408, 1, t, .6, 2.6, .7)
    EXT(c, t, u, (1090, 620, 1.5, 1090, 545, 2.35), 'dusk', .3, cab=dict(bury=.05, inner=inner), sk=.7, wind=.45, near=False)


def a03(c, t, u, lt): EXT(c, t, u, (960, 560, .9, 960, 330, .46), 'dusk', .3, cab=dict(s=.42, bury=.05), sk=.75, wind=.4, gust=.3)


def a04(c, t, u, lt):
    k = K(lt, 2.6, 1.1)
    def br(c):
        if k > 0: c.save(); c.translate(1190 - 330 * k, 420 + 560 * k * k); c.rotate(-190 * k); c.drawLine(-90, 0, 90, 0, stroke(18, '#3A2F28')); shape(c, _poly([(-20, 0), (60, -70), (150, -10), (70, 40)]), '#2E423E', 5); c.restore(); puff(c, 1190, 420, k, 12, 1.0)
    EXT(c, t, u, (700, 560, 1.12, 1060, 560, 1.2), 'dusk', .45 + .3 * S1(lt, 1.3) * .5 + .35 * u, cx=-120 * u, act=br, sk=.8, wind=.8, gust=.5, rot=-2.5 * u, skip=(9e8, 9e9))


def a05(c, t, u, lt):
    INS(c, t, u, (960, 450, 2.1, 960, 440, 2.7), dict(DAY, out='dusk'), lambda c: hero(c, 960, t=t, expr='worried', look=(.8 * S1(t, 2.2), .5 * S1(t, 1.3)), blink=0 if u < .9 else 1), vig=.8)
    c.drawRect(skia.Rect(0, 0, W, H), lgrad(0, 0, W, H, [('#BFD2EA', 70), ('#BFD2EA', 10), ('#BFD2EA', 60)]))
    snow(c, t, .95, .5, seed=2); snow(c, t * .8, .4, .3, d=1, seed=5, a=.35)
    for r in (skia.Rect(-20, -20, 150, H + 20), skia.Rect(W - 150, -20, W + 20, H + 20)): c.drawRect(r, fill('#4A3220')); c.drawRect(r, stroke(12))
    r = skia.Rect(-20, 960, W + 20, H + 20); c.drawRect(r, fill('#5A3F28')); c.drawRect(r, stroke(12)); c.drawPath(_poly([(120, 964), (300, 880, 700, 940), (1200, 970, 1500, 900), (1700, 880, 1800, 964)]), fill('#EEF3F8'))


def a06(c, t, u, lt):
    if t < 19.0:
        k = E(t, 17.6, .6); r = E(t, 18.4, .5); h = (lerp(20, 150, k) + 10 * r, lerp(240, 40, k) - 130 * r)
        def act(c): hero(c, 1330, t=t, view='q', dir=-1, hands=(h and (-h[0], h[1]), None), prop=('phone_back', 0), expr='focused', look=(-.6, .4 - .8 * r), head_tilt=6 * r); x, y = hp(1330, -1, (-h[0], h[1]), 'q'); glow(c, x, y - 40, 170, '#9FC3FF', 90)
        INS(c, t, u, (1290, 560, 1.35, 1290, 520, 1.6), DAY, act)
    else:
        bokeh(c, t, .7); phone(c, t, 960 + 26 * S1(t, 1.7), 560, 1.02 + .05 * K(t, 19, 1.2), lambda c: scr_signal(c, t)); bighand(c, 1190, 930, 38, 4.0); vignette(c)


def a07(c, t, u, lt):
    dn = E(t, 22.0, .7); x = 1240 - 210 * E(t, 20.2, 1.7); mv = 1 - K(t, 21.7, .3)
    def act(c):
        kw = dict(view='q', dir=-1, expr='worried' if t < 22 else 'sad', look=(-.4, .6 * dn), **(walk(t * 6.2, .8) if mv > 0 else {}))
        if dn < .05: hero(c, x, t=t, phone_ear=True, **kw)
        else: hero(c, x, t=t, hands=((lerp(-8, -60, dn), lerp(-62, 240, dn)), None), prop=('phone_back', 0), **kw)
    INS(c, t, u, (1180, 560, 1.45, 1040, 540, 1.6), DAY, act)


def a08(c, t, u, lt): INS(c, t, u, (900, 560, .84, 900, 560, .78), dict(DAY, amb='#747D95'), lambda c: hero(c, 960, 990, t=t, view='back', head_tilt=-4), vig=1.4)


def a09(c, t, u, lt):
    if t < 26.75:
        tr = t > 26.2; INS(c, t, u, (1150, 520, 1.5, 1130, 500, 1.65), DAY, lambda c: hero(c, 1210, t=t, view='q', dir=-1, expr='worried' if not tr else 'surprised', look=(-.8, -.2 if not tr else .8), hands=((-90, 150), None), prop=('phone_back', 0)), after=lambda c: glow(c, 1120, 620, 260, '#FF3A30', 150 * (tr and S1(t, 20) > 0)))
    else:
        bokeh(c, t, .5); f = S1(t, 9) > 0; phone(c, t, 960, 550, .98 + .12 * K(t, 26.75, 2.6), lambda c: scr_alert(c, t), -3, '#FF4A3A' if f else '#8A2A2A', buzz=max(0, 1 - K(t, 27.6, .3))); bighand(c, 1190, 930, 38, 4.0); vignette(c, 1.2)


def a10(c, t, u, lt):
    c.save(); z = 1.0 + .75 * ease(u); c.translate(960, 540); c.scale(z, z); c.rotate(-2 + 3 * u); radar(c, t, ease(u)); c.restore()
    for y in range(0, H, 6): c.drawLine(0, y, W, y, stroke(1.4, '#000000', 34))
    c.drawRect(skia.Rect(0, 0, W, H), fill('#FF2A20', int(26 + 26 * S1(t, 7)))); vignette(c, 1.4)


def a11(c, t, u, lt):
    look = (.9, 0) if lt < .9 else (-.9, .1) if lt < 1.8 else (0, 0)
    INS(c, t, u, (960, 436, 3.4, 960, 430, 4.2), DAY, lambda c: hero(c, 960, t=t, expr='scared' if lt > 1.6 else 'worried', look=look, blink=0), after=lambda c: glow(c, 960, 640, 230, '#FF4A3A', 70 + 40 * S1(t, 8)), vig=1.2)


VERTICAL = False      # the Shorts draw their own tall version of the big countdown


def a12(c, t, u, lt):
    EXT(c, t, u, (960, 470, .85, 960, 520, 1.0), 'dusk', .7, cab=dict(s=.5, bury=.08), back=lambda c: stormwall(c, t, .8 + .2 * u), after=lambda c: stormwall(c, t, .55 * E(lt, 2.4, 2.6)), sk=.95, wind=.8, gust=.5 + .4 * u)
    a = E(t, 37.3, .35) * (1 - K(t, 41.1, .4)); fade(c, .5 * a); pop = 1 + .25 * (1 - E(t, 37.3, .3)) + .012 * (t - 37.3)
    if a > 0 and not VERTICAL:
        c.save(); c.translate(960, 560); c.scale(pop, pop); c.translate(-960, -560); S.countdown(c, t, 24.0 - max(0, t - 39.0) / 3600, y=590, size=210, a=int(255 * a), big=True)
        S.text(c, 'THE BLIZZARD IS COMING', 960, 380, 64, '#EDE8DA', int(255 * a)); S.text(c, 'SURVIVE', 960, 690, 44, '#FF6A5A', int(255 * a * K(t, 38.4, .3))); c.restore()
    fade(c, K(t, 41.2, .35))


# ================================================================== B. inside, preparing
def b01(c, t, u, lt):
    k = E(t, 41.65, .22); tabletop(c, t, 1.0, 700); y = lerp(100, 690, k); sh = 14 * PULSE(t, 41.87, .12) * S1(t, 80) if t > 41.87 else 0; c.save(); c.translate(0, sh); thing(c, 'phone', 900, 800 if k >= 1 else y + 110, 3.6); r = E(t, 42.05, .3)
    bighand(c, 960 + 1300 * r, y - 70 - 800 * r, -32, 3.6); c.restore(); close_light(c, t); vignette(c)


def b02(c, t, u, lt):
    x = lerp(700, 1400, E(t, 42.6, 2.2)); mv = 1 - K(t, 44.6, .3)
    def act(c): table(c); thing(c, 'phone', 960, 776, .6); hero(c, x, 990, t=t, view='side', dir=1, expr='determined', lean=9 * mv, **walk(t * 13, 1.35 * max(.05, mv)))
    INS(c, t, 0, (x - 60, 560, 1.18, x, 560, 1.18), dict(DAY, cab=0), act, shake=3)


def put(t, at, y0, y1): k = E(t, at - .45, .45); return lerp(y0, y1, k), k, E(t, at + .12, .4)


def b03(c, t, u, lt):
    c.save(); z = 1.0 + .08 * u; c.translate(960, 600); c.scale(z, z); c.translate(-960, -600); tabletop(c, t, 1.0, 730)
    for x, at in ((760, 47.55), (1060, 48.25)):
        if t > at - .45: y, k, o = put(t, at, 200, 850); thing(c, 'can', x, y, 2.5); bighand(c, x + 130 + 1500 * o, y - 150 - 700 * o, -24, 3.2)
    if t < 47.0: bighand(c, 1150 + 40 * S1(t, 7), 640 + 30 * S1(t, 5), -20, 3.2); 
    c.restore(); close_light(c, t); vignette(c)


def b04(c, t, u, lt):
    px = -520 * E(t, 51.2, .9); c.save(); c.translate(px, 0); tabletop(c, t, 1.0, 730); thing(c, 'can', 380, 850, 2.5); thing(c, 'can', 660, 850, 2.5); c.restore(); c.save(); c.translate(px, 0)
    for kind, x, at, v in (('crackers', 1040, 49.75, 0), ('bottle', 1500, 52.5, .5)):
        if t > at - .45: y, k, o = put(t, at, 160, 850); thing(c, kind, x, y, 2.4, v, t if t < at + 1.2 else 0); bighand(c, x + 120 + 1500 * o, y - 200 - 700 * o, -24, 3.2)
    c.restore(); close_light(c, t); vignette(c)


def supplies(c, y=776, v=.5, t=0.0): thing(c, 'can', 915, y, .62); thing(c, 'can', 975, y, .62); thing(c, 'crackers', 1060, y, .62); thing(c, 'bottle', 1150, y, .62, v, 0)


def b05(c, t, u, lt): INS(c, t, u, (1045, 560, 1.75, 1045, 590, 2.0), DAY, lambda c: (hero(c, 1045, 930, t=t, expr='sad', look=(0, 1), hands=((-10, 210), (10, 210))), table(c), supplies(c)))


def b06(c, t, u, lt):
    k = E(t, 55.35, .5); c.drawRect(skia.Rect(0, 0, W, H), fill('#6A4A30'))
    INS(c, t, u, (960, 470, 2.2, 960, 460, 2.4), DAY, lambda c: hero(c, 960, t=t, expr='worried' if t < 56.4 else 'sad', look=(.9 * S1(t, 4) if t < 56.6 else 0, .3)), vig=.6)
    for sx in (-1, 1):   # doors swinging away from us, seen from inside the cupboard
        w = 960 * (1 - .8 * k); a, b = (0, w) if sx < 0 else (W - w, W); r = skia.Rect(a, -20, b, H + 20); c.drawRect(r, fill('#5E4029')); c.drawRect(r, stroke(12)); c.drawRect(skia.Rect(a + 40 * (1 - k), 80, b - 40 * (1 - k), H - 80), stroke(7, '#3E2919'))
    for y in (120, 900): r = skia.Rect(-20, y, W + 20, y + 46); c.drawRect(r, fill('#3E2A1B')); c.drawRect(r, stroke(9))
    c.drawRect(skia.Rect(0, 946, W, H), fill('#1E130C')); rr = random.Random(4)
    for i in range(26): c.drawCircle(rr.uniform(0, W) + 14 * S1(t, 1, i), (rr.uniform(0, 900) + t * 14) % 900, rr.uniform(2, 5), fill('#E8D8B8', int(120 * k)))
    c.drawPath(_poly([(0, 166), (170, 180, 210, 330), (150, 210, 0, 300)]), stroke(3, '#D8D8D8', 140)); vignette(c, 1.2)


def b07(c, t, u, lt):
    i = min(2, int(lt / .95)); q = lt - i * .95; k = E(q, 0, .28) * (1 - E(q, .68, .2)); sh = 10 * S1(t, 90) * (q > .86)
    c.save(); c.translate(960, 560 + sh); c.scale(1.06, 1.06); c.translate(-960, -560); c.drawRect(skia.Rect(-100, -100, W + 100, H + 100), fill('#6E4C31'))
    for j in range(3): r = skia.Rect(260, -190 + j * 400, 1660, 180 + j * 400); c.drawRect(r, fill('#80593A')); c.drawRect(r, stroke(10))
    y = 420; r = skia.Rect(240 - 40 * k, y - 170 * k, 1680 + 40 * k, y + 330 + 60 * k); c.drawRect(skia.Rect(240, y - 170 * k, 1680, y + 40), fill('#21160E'))
    c.save(); c.clipRect(skia.Rect(240, y - 170 * k, 1680, y + 10))
    if i == 0: [(c.drawLine(600 + j * 130, y + 10, 660 + j * 130, y - 120, stroke(16, '#AEB4BC')), c.drawOval(skia.Rect(630 + j * 130, y - 150, 690 + j * 130, y - 80), fill('#C4CAD2'))) for j in range(3)]
    elif i == 1: [c.drawOval(skia.Rect(780 - j * 14, y - 110 + j * 12, 1100 + j * 14, y + 30 + j * 6), stroke(16, '#B8935E')) for j in range(3)]
    else: c.drawLine(500, y - 30, 640, y - 60, stroke(5, '#D8D8D8', 120)); c.drawCircle(1200, y - 20, 16, fill('#8D949C'))
    c.restore(); f = skia.Rect(240 - 30 * k, y, 1680 + 30 * k, y + 330 + 40 * k); c.drawRect(f, fill('#8E6442')); c.drawRect(f, stroke(12)); c.drawRect(skia.Rect(300, y + 50, 1620, y + 280 + 30 * k), stroke(6, '#5A3F28')); c.drawLine(860, y + 170 + 20 * k, 1060, y + 170 + 20 * k, stroke(40)); c.drawLine(860, y + 170 + 20 * k, 1060, y + 170 + 20 * k, stroke(24, '#C9A24A'))
    bighand(c, 1010, y + 180 + 26 * k, 70, 3.2); c.restore(); close_light(c, t); vignette(c)


def b08(c, t, u, lt):
    k = E(t, 61.6, .7); INS(c, t, 0, (lerp(1330, 985, k), lerp(470, 462, k), lerp(1.7, 3.0, k) + .1 * u), dict(DAY, wood_out=1, storm=.6, bend=.5), lambda c: hero(c, 1370, t=t, view='q', dir=1 if t < 61.35 else -1, expr='focused' if t < 61.35 else 'surprised', look=(.4 if t < 61.35 else -1, 0)))


# ================================================================== C. the woodpile
def storm_out(c, mood='dusk'):
    c.drawRect(skia.Rect(1500, 100, 2000, 1000), lgrad(0, 200, 0, 900, ['#8FA0B8', '#E3E9F1']))


def b09(c, t, u, lt):
    j = t > 64.75; op = E(t, 65.35, .7); pull = PULSE(t, 65.7, .7) if t > 65.7 else 0
    def act(c):
        if t < 64.75: k = E(t, 63.6, .5); hero(c, 1500, t=t, view='side', dir=1, hands=(None, (lerp(20, 150, k), lerp(270, -20, k))), expr='determined')
        elif t < 65.35: hero(c, 1530, t=t, view='q', dir=1, feat=JACK, wind=.2, expr='determined', hands=((-10, 150), (20, 150)))
        else: hero(c, 1520 - 40 * pull, t=t, view='side', dir=1, feat=JACK, wind=.9 * op, lean=8 - 22 * pull, expr='determined' if pull < .3 else 'pain', hands=(None, (lerp(170, 120, op), 60)), **(walk(t * 9, .7) if t > 66.2 else {}))
    INS(c, t, u, (1590, 560, 1.25, 1650, 540, 1.4), dict(DAY, coat=not j, shovel=True, door=op, door_out=storm_out, swing=.1 + .8 * op, fire=.9 - .25 * op), act, after=lambda c: glow(c, 1770, 560, 520, '#C9DAF0', 120 * op), shake=5 * op)
    if op > 0: snow(c, t, .7 * op, .8, d=-1, seed=7, a=op)


def shield(t): return (150, -70 + 8 * S1(t, 8))


def b10(c, t, u, lt):
    x = lerp(620, 760, E(t, 67.0, 2.2)); go = t < 69.3; gu = PULSE(t, 68.5, .9) if t > 68.5 else 0
    def act(c): hero(c, x, 985, t=t, view='side', dir=1, feat=JACK, wind=.8 + .2 * gu, lean=7 + 7 * u, expr='pain', shiver=.4 * (t > 69.2), hands=(None, shield(t)), **walk(t * 6 if go else 1.0, .8 if go else .3)); breath(c, x + 90 - reach(10 + 7 * u), 465, -1, t, .9)
    EXT(c, t, u, (820, 520, 1.0, 860, 520, 1.22), 'dusk', .7, cab=dict(bury=.05, door=.0 if t > 68.6 else .8, x=960), act=act, sk=.9, wind=.85, gust=.6, shake=5, rot=1.5, near=False)


def footprints(c, x0, x1, y=990):
    x = x0; i = 0
    while x < x1: c.drawOval(skia.Rect(x - 30, y - 8 + (i % 2) * 16, x + 30, y + 8 + (i % 2) * 16), fill('#7F90AA', 190)); x += 95; i += 1


def b11(c, t, u, lt):
    x = 760 + 230 * u; EXT(c, t, 0, (x + 160, 600, 1.15), 'dusk', .8, cx=-300 * u, back=lambda c: footprints(c, 0, x - 20), act=lambda c: (hero(c, x, 1000, t=t, view='side', dir=1, feat=JACK, wind=1, lean=17, expr='pain', hands=(None, shield(t)), crouch=34, **walk(t * 6.6, 1.1)), F.woodpile(c, 1500 - 60 * u, 985, 0, .8), breath(c, x + 120 - reach(20), 520, -1, t, .8), c.drawPath(_poly([(x - 230, 1010), (x - 60, 960, x + 60, 978), (x + 180, 960, x + 330, 1012)]), fill('#E7ECF4'))), sk=.95, wind=.9, gust=.7, shake=4, near=False)


def b12(c, t, u, lt):
    n = 0 if t < 74.4 else 1 if t < 75.6 else 2; at = (74.4, 75.6, 76.45)[n]; q = E(t, at - .1, .35) if n else E(t, 74.15, .4); zz = (1.35, 1.7, 2.05)[n]; off = q * 210
    def act(c):
        F.woodpile(c, 1180, 960, n, 1.25, 1); lx, ly = 965 - off + n * 60, 860 - n * 60 - 40 * q; log(c, lx, ly, 210, -8 + 4 * n, 34); puff(c, 1010, 780, K(t, at, .6), 10, .8, n)
        c.save(); c.translate(lx - 60, ly); c.scale(1, 1); c.restore()
    c.save(); EXT(c, t, 0, ((1120, 1060, 1010)[n], (760, 790, 780)[n], zz), 'dusk', .7, act=act, after=None, sk=.8, wind=.8, gust=.3, near=False, shake=3); c.restore()
    # the hand follows the log in screen space
    z = zz; X = 960 + ((965 - off + n * 60 - 70) - (1120, 1060, 1010)[n]) * z; Y = 540 + ((860 - n * 60 - 40 * q) - (760, 790, 780)[n]) * z; bighand(c, X, Y, 168, 1.35 * z, jacket=True); S.text(c, ('1', '2', '3')[n], 1700, 260, 150, '#F2EEDF', int(230 * K(t, at, .12)))


def b13(c, t, u, lt):
    n = min(6, 3 + int(lt * 1.3)); EXT(c, t, u, (900, 600, 1.45, 860, 560, 1.75), 'dusk', .8, cx=120 * u, act=lambda c: (F.woodpile(c, 1250, 985, 7, 1.0, 0), hero(c, 850, 1000, t=t, view='q', dir=1, feat=JACK, wind=.8, carry=n, expr='determined', look=(.6, .6 - u * .6), bob=6 * abs(S1(t, 4))), breath(c, 905, 530, -1, t, .8)), sk=.8, wind=.8, gust=.4, near=False, rot=-2 + 4 * u)


def b14(c, t, u, lt):
    hit = E(t, 82.0, .3); k = E(t, 80.6, 1.5)
    EXT(c, t, 0, (900, 560, 1.7 + .2 * u), 'dusk', .8 + .8 * hit, act=lambda c: hero(c, 880 - 50 * hit, 1000, t=t, view='side', dir=1, feat=JACK, wind=1, carry=5, expr='scared' if t > 80.4 else 'determined', lean=6 - 24 * hit, head_tilt=-16 * hit, look=(1, -.3), blink=1.0 if t > 82.2 else 0.0, **(walk(t * 5, .6) if t < 80.4 else {})), sk=1, wind=.8 + .2 * hit, gust=.5 + .5 * k, shake=3 + 16 * hit, near=False)
    x = lerp(W + 1100, 500, E(t, 81.2, 1.1)); c.drawCircle(x, 520, 1100, rgrad(x, 520, 1100, [('#FFFFFF', 245), ('#F3F7FC', 200), ('#F3F7FC', 0)], [0, .5, 1])); whiteout(c, .92 * E(t, 84.3, .85))


def b15(c, t, u, lt):
    if t < 87.3:
        k = E(t, 85.6, .5); EXT(c, t, u, (900, 700, 1.3, 940, 760, 1.6), 'dusk', 1.0, act=lambda c: (hero(c, 860 + 60 * k, 1000, t=t, view='side', dir=1, feat=JACK, wind=1, lean=8 + 22 * k, crouch=210 * k, legs=((0, -40 - 120 * k, 0), (0, 40 + 60 * k, 0)), expr='pain', hands=((150, 200), (190, 190 + 30 * k))), [log(c, 1090 + i * 90, 1000 - 200 * max(0, 1 - K(t, 85.7 + i * .06, .35)), 200, i * 40 - 30, 24) for i in range(3)], puff(c, 980, 1000, K(t, 85.9, .8), 14, 1.2)), sk=1, wind=.95, gust=.8, shake=8 * (1 - k), near=False)
        whiteout(c, .9 * (1 - K(t, 85.2, .5)))
    else:   # slow motion: the flashlight turns and sinks into the snow
        q = K(t, 87.3, 1.5); c.save(); F.sky(c, 'dusk'); c.drawRect(skia.Rect(0, 740, W, H), lgrad(0, 740, 0, H, ['#EDF2F8', '#AEBBCD'])); y = lerp(120, 800, q * q); a = 40 + 250 * q
        light(c, '#8694B0'); c.save(); c.translate(960, y); c.rotate(a); c.scale(3, 3); thing(c, 'flashlight', 0, 18, 1.0); c.restore(); r = math.radians(a); beam(c, 960 + 280 * math.cos(r), y + 280 * math.sin(r) - 20, a, 900, 220, .9 * (1 - .6 * K(t, 88.6, .3)))
        c.drawPath(_poly([(500, 1100), (640, 820, 860, 850), (960, 880, 1080, 846), (1300, 820, 1440, 1100)]), fill('#DDE5EF')); puff(c, 960, 840, K(t, 88.7, .5) * .7, 16, 1.6); c.restore(); snow(c, t * .35, .9, .6); vignette(c, 1.1)


def b16(c, t, u, lt):
    if t < 90.1:
        q = E(t, 88.9, .4); o = E(t, 89.5, .4); F.sky(c, 'dusk'); c.drawRect(skia.Rect(0, 640, W, H), lgrad(0, 640, 0, H, ['#EDF2F8', '#AEBBCD'])); y = lerp(300, 790, q) - 420 * o; light(c, '#8E9BB6')
        if o > 0: c.save(); c.translate(900, y + 50); c.rotate(-14); thing(c, 'flashlight', 0, 18, 3.2); c.restore(); beam(c, 1180, y - 30, -14, 1200, 260, o)
        bighand(c, 960, y, -36, 3.8, jacket=True); c.drawPath(_poly([(460, 1100), (600, 830, 860, 850), (1000, 880, 1120, 840), (1350, 830, 1480, 1100)]), fill('#CBD6E4')); puff(c, 960, 830, K(t, 89.45, .55), 16, 1.8); snow(c, t, 1, .95); vignette(c)
    else:
        x = lerp(1250, 760, K(t, 90.1, 2.1)); EXT(c, t, u, (900, 560, 1.0, 760, 540, 1.3), 'dusk', 1.0, cab=dict(bury=.12, door=.85, x=960), act=lambda c: hero(c, x, 1000, t=t, view='side', dir=-1, feat=JACK, wind=.3, carry=5, lean=12, expr='scared', **walk(t * 13, 1.3)), after=lambda c: glow(c, 595, 640, 420, '#FFB45E', 140), sk=1, wind=.95, gust=.8, shake=7, near=False)


def b17(c, t, u, lt):
    sl = E(t, 92.35, .16); ln = E(t, 92.9, .5); rl = E(t, 94.1, .7)
    def act(c):
        if t < 92.9: hero(c, 1500 + reach(16) + 60 * sl, t=t, view='side', dir=1, feat=JACK, wind=.6 * (1 - sl), lean=16, expr='determined', hands=(None, (180, 40)))
        else: hero(c, 1690 - 20 * ln, t=t, view='q', dir=-1, feat=JACK, expr='scared' if t < 94.1 else 'relief', head_tilt=-6 * ln, blink=1 if 94.3 < t < 95.0 else 0, bob=16 * S1(t, 6.4), hands=((-10, 262), (30, 270))); breath(c, 1650, 455, -1, t, 1, 1.0)
    INS(c, t, 0, (lerp(1620, 1650, ln), lerp(560, 520, ln), lerp(1.3, 1.9, ln) - .15 * rl), dict(DAY, coat=False, door=.9 * (1 - sl), door_out=storm_out, swing=.7, door_snow=.35), act, shake=16 * PULSE(t, 92.5, .2) if t > 92.5 else 2)
    if t < 92.5: snow(c, t, .8, .9, seed=7)
    bang(c, t, 92.5, .3)


# ================================================================== D. water and radio
def d01(c, t, u, lt):
    n = 2 + min(5, int(lt * 1.6)); q = (lt * 1.6) % 1; h = (-lerp(120, 200, q), lerp(150, 215, q))
    INS(c, t, u, (740, 760, 1.55, 700, 740, 1.75), dict(EVE, wood=n, coat=True), lambda c: hero(c, 915, 985, t=t, view='side', dir=-1, crouch=205, legs=((0, 60, 0), (0, -120, 0)), hands=(h, (h[0] + 20, h[1] + 8)), prop=('log', 0), expr='focused', look=(-.6, .6), lean=6 + 8 * q))


def d02(c, t, u, lt):
    i = min(2, int(lt / 1.05)); q = K(lt - i * 1.05, .1, .85); px = -i * 560 + (0 if i == 0 else 560 * (1 - E(lt - i * 1.05, 0, .25))); tabletop(c, t, .8, 800); c.save(); c.translate(px, 0)
    for j, kd in enumerate(('pot', 'jar', 'bucket')):
        x = 960 + j * 560; v = 1 if j < i else q * .95 if j == i else 0
        if j == i: w = 26 + 5 * S1(t, 40); c.drawRect(skia.Rect(x - w / 2, -20, x + w / 2, 640), fill('#A8D8F0', 220)); c.drawRect(skia.Rect(x - 5, -20, x + 2, 640), fill('#FFFFFF', 160)); 
        thing(c, kd, x, 930, 2.9, v, t)
        if j == i: [c.drawCircle(x + 40 * S1(t, 20, k), 640 - 40 * abs(S1(t, 14, k * 2)), 6, fill('#D8F0FF', 220)) for k in range(6)]
    c.restore(); close_light(c, t, .8, '#8A93AC'); vignette(c)


def d03(c, t, u, lt):
    c.save(); c.translate(960, 540); c.scale(1 + .1 * u, 1 + .1 * u); c.translate(-960 + 5 * S1(t, 60), -540); bokeh(c, t, .5, cold=.6); p = _poly([(960, 1200), (960, 380), (960, 220, 800, 220), (640, 220, 640, 380)], False); c.drawPath(p, stroke(150)); c.drawPath(p, stroke(122, '#8A939E')); c.drawPath(p, stroke(24, '#C4CCD6')); 
    r = skia.Rect(570, 370, 710, 430); c.drawRect(r, fill('#6E7782')); c.drawRect(r, stroke(12)); on = S1(t, 13) + S1(t, 31) > -.4 and t < 104.0
    if on: c.drawLine(640, 430, 640 + 6 * S1(t, 50), 1100, stroke(34 * (1 - .5 * u), '#A8D8F0', 230))
    for i in range(5): c.drawLine(585 + i * 28, 430, 585 + i * 28, 430 + (26 + (i * 31) % 60) * u, stroke(16, '#DDF0FF', 235))
    if t > 104.0: c.drawPath(_poly([(622, 430), (658, 430), (640, 430 + 120 * K(t, 104, .3))]), fill('#CDE8FB'))
    c.restore(); close_light(c, t, .5, '#7C8AAC'); vignette(c)


def radio_close(c, t, u, v, on=True, hand=None, shake=0.0, warm=.8, z=1.0, cold=.2, glove=False, trem=0.0):
    c.save(); c.translate(960 + shake * S1(t, 70), 560); c.scale(z, z); c.translate(-960, -560); tabletop(c, t, warm, 800, cold); thing(c, 'radio', 900, 900, 3.9, v if on else -v)
    if hand: bighand(c, hand[0], hand[1], 34, 3.4, glove=glove, tremble=trem, t=t)
    c.restore(); close_light(c, t, warm, '#8A90A8' if cold < .5 else '#6E7EA8', extra=[(1130, 480, 500, '#FFD08A', .6 if on else 0)])
    if on: glow(c, 1130, 480, 330, '#FFC870', 90)
    vignette(c)


def static_arcs(c, t, x, y, a=1.0, cl='#D8E4FF', clean=False):
    for k in range(3):
        q = (t * 1.5 + k / 3) % 1; p = skia.Path()
        for i in range(26): an = -2.4 + i * .064; r = 60 + q * 330 + (0 if clean else 16 * random.Random(int(t * 30) * 31 + i + k * 77).uniform(-1, 1)); (p.moveTo if i == 0 else p.lineTo)(x + r * math.cos(an) - 0, y + r * math.sin(an))
        c.drawPath(p, stroke(7, cl, int(190 * (1 - q) * a)))


def d04(c, t, u, lt):
    if t < 106.4: radio_close(c, t, u, .12, t > 105.5, (1070, 720), z=1.05 + .08 * u)
    else: d_radio(c, t, u, 'focused', .12, arcs=1)


def d_radio(c, t, u, expr, v, arcs=1, feat=IN, st=EVE, shiver=0, k=(1090, 560, 1.75, 1100, 550, 1.95), clean=False, lean=0, look=(-.7, .7), on=True):
    INS(c, t, u, k, st, lambda c: (table(c), thing(c, 'radio', 985, 776, .8, v if on else -v), hero(c, 1230 - reach(lean), t=t, view='q', dir=-1, feat=feat, shiver=shiver, hands=((-120 - lean * 3, 96), None), expr=expr, look=look, lean=lean, head_tilt=-lean * .6)), after=lambda c: arcs and static_arcs(c, t, 960, 700, .8, clean=clean))


def d05(c, t, u, lt):
    v = .12 + .75 * E(t, 108.3, 1.8)
    if t < 110.1: radio_close(c, t, u, v, True, (1065, 712 + 8 * S1(t, 6)), z=1.2)
    else: d_radio(c, t, u, 'focused', v, lean=9)


def d06(c, t, u, lt): INS(c, t, E(t, 111.75, .5), (1190, 480, 1.9, 1200, 440, 3.2), EVE, lambda c: (table(c), thing(c, 'radio', 985, 776, .8, .87), hero(c, 1230 - reach(8 - 6 * E(t, 111.7, .3)), t=t, view='q', dir=-1, hands=((-140, 96), None), expr='surprised' if t > 111.8 else 'focused', look=(-.8, .3), lean=8 - 6 * E(t, 111.7, .3), blink=0)))


def d07(c, t, u, lt):
    dn = E(t, 115.4, 1.1)
    def road(c):
        c.drawPath(_poly([(700, 900), (900, 890, 1010, 900), (1500, 1200, 1900, 1700), (-200, 1700), (300, 1200, 700, 900)]), fill('#5C6470')); [c.drawLine(lerp(855, 850, q), 900 + 760 * q, lerp(855, 850, q), 900 + 760 * (q + .07), stroke(6 + 18 * q, '#D8C46A')) for q in (.02, .14, .3, .5)]
        c.drawPath(_poly([(560, 900), (760, 940, 700, 1010), (640, 1120, 900, 1180), (300, 1300), (-300, 1300), (-300, 900)]), fill('#E3E9F1', int(120 + 110 * u))); c.drawPath(_poly([(1010, 900), (1010, 990, 1120, 1030), (1240, 1120, 1300, 1300), (2300, 1300), (2300, 900)]), fill('#E3E9F1', int(120 + 110 * u)))
        for x in (420, 1420): c.drawRect(skia.Rect(x - 22, 760, x + 22, 1010), fill('#3A3D44')); c.drawRect(skia.Rect(x - 22, 760, x + 22, 1010), stroke(7)); c.drawCircle(x, 735, 26, fill('#FFB02E' if (S1(t, 8) > 0) == (x < 900) else '#5A4420')); c.drawCircle(x, 735, 26, stroke(6))
        c.save(); c.translate(420, 850); c.rotate(-78 * (1 - dn)); [c.drawRect(skia.Rect(i * 100, -24, i * 100 + 100, 24), fill('#D8342A' if i % 2 == 0 else '#F3EFE4')) for i in range(10)]; c.drawRect(skia.Rect(0, -24, 1000, 24), stroke(7)); c.restore()
        r = skia.Rect(760, 600, 1080, 700); c.drawLine(800, 700, 800, 840, stroke(12)) if dn >= 1 else None; 
        if dn > .95: c.drawRect(r, fill('#D8342A')); c.drawRect(r, stroke(8)); c.drawLine(1040, 700, 1040, 840, stroke(12)); S.sign_text(c, ['ROAD CLOSED'], r)
    EXT(c, t, u, (930, 640, .95, 930, 720, 1.15), 'night', .7, act=road, amb='#95A2C4', after=lambda c: [glow(c, x, 735, 260, '#FFB02E', 170 if (S1(t, 8) > 0) == (x < 900) else 20) for x in (420, 1420)], sk=.95, wind=.8, gust=.5, near=False)


def d08(c, t, u, lt):
    on = t < 121.35 and not (120.7 < t and S1(t, 40) > .2); radio_close(c, t, u, .87, on, z=1.0 + .28 * u, warm=.7)
    if on: static_arcs(c, t, 660, 640, .7, clean=True)


def d09(c, t, u, lt):
    def sh(c):   # his shadow grows on the wall
        k = 1 + .55 * u; c.save(); c.translate(1330 + 120 * u, 940); c.scale(k, k); p = blur(fill('#000000', 95), 14); c.drawCircle(0, -470, 80, p); c.drawPath(_poly([(-80, -390), (80, -390), (90, 0), (-90, 0)]), p); c.restore()
    INS(c, t, u, (1100, 560, 1.7, 1020, 560, 1.15), dict(EVE, amb='#525A76', lamp=.6), lambda c: (sh(c), table(c), thing(c, 'radio', 985, 776, .8, -.87), hero(c, 1230, t=t, view='q', dir=-1, expr='worried', look=(-.7, .7), blink=1 if 125.2 < t < 125.35 else 0)), vig=1.4); fade(c, K(t, 127.0, .4))


# ================================================================== E. the blizzard hits
def e01(c, t, u, lt):
    h = E(t, 129.35, .5); EXT(c, t, u, (960, 480, .8, 960, 560, 1.05), 'night', .4 + .9 * h, cab=dict(s=.55, bury=.15), back=lambda c: stormwall(c, t, .3 + .7 * E(t, 128.6, 1.2), '#8FA0BC'), after=lambda c: stormwall(c, t, .75 * h, '#A9B8CE'), sk=1, wind=.4 + .6 * h, gust=.3 + .7 * h, shake=16 * PULSE(t, 129.6, .8) if t > 129.6 else 0); bang(c, t, 129.6, .8); card(c, t, 127.4, '4 HOURS LATER', 20.0, 1.75)


def e02(c, t, u, lt):
    f = K(t, 131.4, .55); INS(c, t, u, (1040, 560, 1.15, 1040, 560, 1.3), dict(STORM, swing=1.2), lambda c: (table(c), thing(c, 'can', 940, 776, .62), thing(c, 'radio', 1040, 776, .62, -.87), (c.save(), c.translate(lerp(1180, 1290, f), 776 + 200 * f * f), c.rotate(110 * f), thing(c, 'can', 0, 0, .62), c.restore()), hero(c, 1330 if t > 131 else 1300, t=t, view='q', dir=-1, expr='scared', lean=-7 + 5 * S1(t, 8), look=(-.4 + .8 * S1(t, 3), -.8), hands=((-130, 130), None))), shake=15, rot=1.8 * S1(t, 6.5))


def e03(c, t, u, lt): INS(c, t, u, (980, 465, 2.1, 980, 465, 2.55), dict(STORM, pile=.3 + .55 * u, wcrk=E(t, 134.9, .7), frost=.2), shake=7); [bang(c, t, a, .25) for a in (133.5, 134.9, 136.1)]


def e04(c, t, u, lt):
    px = 700 * E(t, 137.2, 2.0); c.save(); c.translate(-px, 0); F.logs_wall(c, -100, -60, 2800, 1140, 150, lw=10); r = random.Random(3)
    gaps = ((420, 390), (980, 690), (1560, 540)); k = E(t, 139.3, .4)
    light(c, '#59658C', [(200 + px, 900, 1300, '#FFB070', .6)], (-600, -600, 3600, 1800))
    for j, (x, y) in enumerate(gaps):
        crack = _poly([(x - 150, y), (x - 40, y - 16), (x + 60, y - 6), (x + 170, y - 12), (x + 60, y + 10), (x - 30, y + 6)]); c.drawPath(crack, fill('#DCE8F8')); a = 1 - (k if j == 2 else 0)
        if a > 0:
            for i in range(60): q = (t * r.uniform(1.6, 2.6) + r.random()) % 1; c.drawLine(x + r.uniform(-120, 120) - 420 * q, y + 320 * q * r.uniform(.2, 1), x + r.uniform(-10, 10) - 450 * q, y + 330 * q, stroke(4, '#F3F8FF', int(200 * (1 - q) * a))) if i % 2 else c.drawCircle(x + r.uniform(-140, 140) - 520 * q, y + 420 * q * r.uniform(.1, 1), r.uniform(3, 9), fill('#F3F8FF', int(220 * (1 - q) * a)))
    if k > 0: x, y = lerp(2100, 1580, k), 540; shape(c, _poly([(x - 210, y - 40), (x - 100, y - 100, x + 20, y - 60), (x + 140, y - 90, x + 200, y - 10), (x + 160, y + 80, x + 20, y + 60), (x - 120, y + 100, x - 210, y - 40)]), '#7A3B34', 10); bighand(c, x + 190, y + 40, 18, 3.4)
    c.restore(); vignette(c, 1.2)


def e05(c, t, u, lt):
    c.drawRect(skia.Rect(0, 0, W, H), lgrad(0, 0, 0, H, ['#8E9CB6', '#BCC7D8'])); r = E(t, 141.0, .7); go = K(t, 142.0, 1.3); bighand(c, lerp(1500, 1060, r) + 8 * S1(t, 12), lerp(1300, 620, r) + 6 * S1(t, 9), 48, 4.2)
    a = .82 * go + .06 * S1(t, 5); c.drawRect(skia.Rect(0, 0, W, H), lgrad(0, 0, W, H, [('#C9D3E2', int(255 * min(1, a + .14))), ('#C9D3E2', int(235 * max(0, a)))]))
    for i, (x0, x1) in enumerate(((-20, 130), (W - 120, W + 20))): q = skia.Rect(x0, -20, x1, H + 20); c.drawRect(q, fill('#4A3524')); c.drawRect(q, stroke(12))
    gusts(c, t, 1); snow(c, t, 1, 1); snow(c, t * 1.2, 1, .95, seed=4); vignette(c)


def e06(c, t, u, lt):
    j = E(t, 145.9, .18); k = PULSE(t, 145.85, .35) if t > 145.85 else 0
    INS(c, t, 0, (1560, 560, 1.15 + (.55 * j)), dict(STORM, bulge=k * 1.6, shovel=True), lambda c: (hero(c, 1470 - 90 * j, GY - 70 * math.sin(math.pi * K(t, 145.9, .35)), t=t, view='q', dir=1, expr='worried' if t < 145.85 else 'scared', look=(.9, 0), blink=0, lean=-12 * j * (1 - K(t, 146.4, .5)), hands=None if t < 145.85 else ((60, 40), (-40, 30))), k > .05 and puff(c, 1700, 900, 1 - k, 12, .8)), lamps=DOORL, shake=2 + 26 * k); bang(c, t, 145.85, .6)


def e07(c, t, u, lt):
    x = lerp(1290, 1480, K(t, 149.8, 2.2)); INS(c, t, u, (1530, 640, 1.2, 1600, 600, 1.55), dict(STORM, amb='#4C5674', bulge=.1 * S1(t, 5)), lambda c: hero(c, x, t=t, view='side', dir=1, expr='scared', lean=-5, hands=(None, (lerp(60, 190, u), 40)), **walk((x - 1290) * .055, .7)), lamps=DOORL, rot=-3 * u, vig=1.4)


def e08(c, t, u, lt):
    a = max(PULSE(t, 152.45, .22) if t > 152.45 else 0, 1.7 * PULSE(t, 153.75, .4) if t > 153.75 else 0); INS(c, t, u, (1770, 580, 1.75, 1770, 580, 2.0), dict(STORM, bulge=a * 1.5, door_snow=.25 * E(t, 153.75, .4)), after=lambda c: [puff(c, x, y, K(t, 153.75, .7), 9, .9, i) for i, (x, y) in enumerate(((1650, 400), (1890, 520), (1700, 880), (1850, 880), (1770, 255)))], lamps=DOORL, shake=2 + 30 * a); bang(c, t, 152.45, .25); bang(c, t, 153.75, .6)


# ================================================================== F. the door is buried
def f01(c, t, u, lt):   # cut-away: inside left, storm outside right
    k = ease(u); c.save(); cam(c, t, k, (960, 700, 1.0, 1010, 560, 1.12)); F.sky(c, 'night'); F.trees(c, t, 'night', 1, .8); F.ground(c, 'night'); 
    c.drawRect(skia.Rect(-400, -100, 960, 930), fill('#6B4C32')); F.logs_wall(c, -400, 60, 930, 930, 72, ('#7E5B3C', '#725135'), 5); c.drawRect(skia.Rect(-400, 930, 1000, 1400), fill('#4E3623')); c.drawLine(-400, 930, 1000, 930, stroke(8)); r = skia.Rect(-400, -160, 1160, 70); c.drawRect(r, fill('#4A3422')); c.drawRect(r, stroke(8)); shape(c, _poly([(-420, -160), (300, -300, 900, -260), (1200, -240, 1200, -140), (1160, -160)]), '#C9D5E6', 7)
    hero(c, 640, 945, t=t, view='side', dir=1, expr='scared', look=(1, -.4 * k), hands=(None, (175, 10)))
    h = lerp(180, 520, k); d = skia.Rect(930, 250, 972, 930); c.drawRect(d, fill('#5E3F27')); c.drawRect(d, stroke(9)); c.drawRect(skia.Rect(925, 60, 978, 250), fill('#8A6442')); c.drawRect(skia.Rect(925, 60, 978, 250), stroke(8))
    shape(c, _poly([(976, 940), (976, 930 - h), (1060, 925 - h * .98, 1200, 930 - h * .72), (1500, 930 - h * .5, 2300, 880), (2300, 1000), (976, 1000)]), '#DCE5F0', 8)
    for i in range(3): yy = 860 - i * 130; yy > 930 - h and (c.drawLine(1075, yy, 1000, yy, stroke(12, '#E2574A')), c.drawPath(_poly([(1006, yy - 16), (982, yy), (1006, yy + 16)]), fill('#E2574A')))
    light(c, '#7583AC', [(380, 800, 900, '#FFB070', .75)]); c.restore(); c.save(); c.clipRect(skia.Rect(1040, 0, W, H)); snow(c, t, 1, .9); c.restore(); vignette(c)


def f02(c, t, u, lt): INS(c, t, u, (1500, 440, 2.6, 1500, 435, 3.0), STORM, lambda c: hero(c, 1500, t=t, view='q', dir=1 if t < 159.3 else -1, expr='scared', look=(.8, .4) if t < 159.3 else (-.8, 0), blink=0), lamps=DOORL, shake=2, vig=1.2)


def dig(c, t, x, rate=1.15, deep=0.0):
    q = (t * rate) % 1; k = ease(q / .55) if q < .55 else 1 - ease((q - .55) / .45); C.FEAT['shovel_ang'] = 0
    x -= 80; hero(c, x, 1000, t=t, view='side', dir=-1, feat=dict(JACK, shovel_ang=lerp(38, -14, k)), wind=.6, lean=lerp(24, 4, k), crouch=lerp(70, 20, k), legs=((0, -70, 0), (0, 80, 0)), hands=((-lerp(120, 190, k), lerp(230, 110, k)), (-lerp(30, 110, k), lerp(180, 120, k))), prop=('shovel', 0), expr='determined')
    puff(c, x - 180, 830, (q - .5) / .5 if q > .5 else 0, 14, 1.4, int(t * rate)); breath(c, x - 90 - 248 * math.sin(math.radians(lerp(24, 4, k))), 540, -1, t, .9, 1.2)


def fsnow(c, h, x=600): shape(c, _poly([(x - 560, 1040), (x - 360, 990 - h * .5, x - 210, 960 - h), (x - 40, 940 - h * 1.05, x + 110, 965 - h * .8), (x + 260, 990 - h * .3, x + 420, 1040)]), '#E9EFF7', 7)


def f03(c, t, u, lt): EXT(c, t, u, (720, 600, 1.15, 700, 610, 1.3), 'night', .9, cab=dict(bury=.18, door=.85), act=lambda c: (fsnow(c, 190 - 40 * u, 470), dig(c, t, 880)), amb='#8A97BC', after=lambda c: glow(c, 560, 640, 520, '#FFB45E', 90), sk=1, wind=.9, gust=.6, shake=4, near=False)


def f04(c, t, u, lt):
    n = K((t - 163.6) % 1.5, .7, .5); h = 130 + 170 * u + 60 * n; EXT(c, t, u, (740, 610, 1.3, 740, 640, 1.4), 'night', 1, cab=dict(bury=.3 + .15 * u, door=.85), act=lambda c: (fsnow(c, h, 460), dig(c, t, 880, 1.4 - .6 * u), fsnow(c, 60 + 90 * u, 900)), amb='#8A97BC', after=lambda c: glow(c, 560, 640, 520, '#FFB45E', 70), sk=1, wind=1, gust=.95, shake=7, near=False)


def f05(c, t, u, lt):
    sh = E(t, 168.75, .35); sl = E(t, 169.5, .8)
    def act(c):
        if t < 169.3: hero(c, 1560 + reach(25) + 40 * sh, t=t, view='side', dir=1, feat=JACK, lean=22, expr='pain', hands=((170, 20), (185, 60)), legs=((0, -120, 0), (0, 10, 0)))
        else: hero(c, 1690, t=t, view='q', dir=-1, feat=JACK, crouch=250 * sl, legs=((0, 130 * sl, 0), (0, 170 * sl, 0)), expr='exhausted', bob=12 * S1(t, 6.5), hands=((-70, 200), (20, 230)))
        t > 169.6 and breath(c, 1640, 460 + 150 * sl, -1, t, .9, 1.5)
    INS(c, t, 0, (1640, 560 + 130 * sl, 1.45), dict(STORM, coat=False, shovel=False, door=.7 * (1 - sh), door_out=storm_out, door_snow=.9), act, lamps=DOORL, shake=3 + (18 * PULSE(t, 169.05, .2) if t > 169.05 else 0)); fade(c, K(t, 171.0, .4))


# ================================================================== G. eight hours
def g01(c, t, u, lt): INS(c, t, u, (980, 465, 2.4, 1010, 490, 3.2), dict(ICE, frost=.25 + .45 * K(t, 172.3, 2)), vig=1.2); card(c, t, 171.4, '8 HOURS LATER', 16.0, 1.5)


def g02(c, t, u, lt):
    if t < 175.7: INS(c, t, u, (560, 640, 1.5, 700, 500, 2.6), dict(ICE, temp=lerp(.4, .16, K(t, 174.4, 1.5))))
    else: INS(c, t, u, (560, 700, 1.7, 540, 690, 1.85), dict(ICE, wood=3), lambda c: (hero(c, 700 - reach(11), 985, t=t, view='side', dir=-1, feat=COLD, shiver=1.4, crouch=255, legs=((0, 150, 0), (0, 110, 0)), hands=((-130, 100), (-110, 90)), expr='tired', lean=8), breath(c, 610, 640, -1, t, 1)))


def hearth_view(c, t, k, act, z=1.0, log_k=None, amb='#4C567C', logs=1):
    """Camera inside the fireplace looking out at him through the flames."""
    c.save(); c.translate(960, 560); c.scale(z, z); c.translate(-960, -560); INS(c, t, 0, (960, 520, 1.5), dict(ICE, fire=0, amb='#6A749A', lamp=.35), act, lamps=[(960, 900, 900, '#FF9A4A', .95 * k)], vig=.5)
    c.drawRect(skia.Rect(-200, 960, W + 200, H + 200), fill('#1C1512')); [log(c, 640 + i * 420, 975 + (i % 2) * 14, 560, (-4, 5)[i % 2], 58) for i in range(logs)]
    if log_k is not None: q = log_k; log(c, 960, lerp(832, 905, q) - 40 * math.sin(math.pi * q), lerp(250, 560, q), lerp(-3, 3, q), lerp(27, 58, q)); [(c.drawCircle(x, 818, 28, fill('#C6C2DA')), c.drawCircle(x, 818, 28, stroke(8))) for x in (908, 1014) if q < .12]
    for x in (520, 960, 1400): F.fire(c, x, 1010, k * (1 if x == 960 else .75), t + x, 2.6)
    if log_k is not None and log_k > .95: [c.drawCircle(960 + 420 * S1(i * 2.3, 1), 900 - 700 * ((t * 1.3 + i * .13) % 1), 5, fill('#FFD06A', 220)) for i in range(26)]
    for x0, x1 in ((-60, 90), (W - 90, W + 60)): r = skia.Rect(x0, -60, x1, H + 60); c.drawRect(r, fill('#3A3434')); c.drawRect(r, stroke(14))
    c.restore(); c.drawRect(skia.Rect(0, 0, W, H), plus(lgrad(0, H, 0, 200, [('#FF7A24', int(60 * k)), ('#FF7A24', 0)]))); vignette(c, .9)


def kneel(c, t, x=960, y=1060, expr='tired', feat=COLD, **kw): hero(c, x, y, t=t, view='front', feat=feat, expr=expr, **kw)


def g03(c, t, u, lt): k = E(t, 177.55, .4); hearth_view(c, t, .55 + .35 * E(t, 177.95, .4), lambda c: kneel(c, t, hands=((20, 120), (-10, 120))), log_k=k, z=1 + .05 * u)


def g04(c, t, u, lt): INS(c, t, u, (900, 548, 1.04, 850, 548, 1.14), dict(ICE, wood=3), lambda c: hero(c, 930, 985, t=t, view='q', dir=-1, feat=COLD, shiver=1, expr='worried', look=(-.7, 1)))


def g05(c, t, u, lt):
    b = t > 183.0; tabletop(c, t, .55, 800, .7)
    if not b: k = E(t, 182.1, .5); bighand(c, 1010 + 130 * k, 730 - 10 * k, -20, 3.0, tremble=4, t=t); c.save(); c.translate(960, 900); c.rotate(-70 * k); thing(c, 'can', 0, 0, 3.6, 1); c.restore()
    else: k = E(t, 183.0, .5); bighand(c, 1010, 400, -28, 3.0, tremble=5, t=t); c.save(); c.translate(900, 420); c.rotate(158 * k); thing(c, 'bottle', 0, 300, 3.1, .06, 0); c.restore(); q = K(t, 184.0, .5); q > 0 and c.drawCircle(1050, lerp(770, 1010, q * q), 15 * (1 if q < 1 else 0), fill('#8CCBEE'))
    close_light(c, t, .55, '#7383AC'); vignette(c)


def g06(c, t, u, lt):
    ok = t > 188.6
    if t < 187.6: radio_close(c, t, u, .3 + .57 * E(t, 186.5, 1.0), t > 186.6, (1070, 720), warm=.5, cold=.8, trem=6)
    else: d_radio(c, t, u, 'surprised' if ok else 'focused', .87, feat=COLD, st=ICE, shiver=.6, clean=ok, lean=4)


def g07(c, t, u, lt):
    def lights(c):
        for i, (x, y) in enumerate(((620, 520), (760, 560), (1180, 470), (1310, 530))): xx = x + 60 * u + 14 * S1(t, 2, i); beam(c, xx, y, 200 + 40 * S1(t, 1.1, i) if i % 2 else -20 + 40 * S1(t, 1.3, i), 330, 60, .8); F.headlights(c, xx, y, .8, 14, 40)
    EXT(c, t, u, (960, 520, 1.0, 960, 480, 1.2), 'night', .8, after=lights, sk=1, wind=.8, gust=.6, near=False)


def g08(c, t, u, lt):
    dead = E(t, 196.1, .7); fl = 1 if t < 195.6 or S1(t, 37) > 0 else 0
    if t < 194.9: d_radio(c, t, u, 'hopeful', .87, feat=COLD, st=ICE, shiver=.5, clean=True, lean=16, k=(1110, 560, 1.85, 1080, 540, 2.2), look=(-.8, .9))
    else: radio_close(c, t, u, .87, fl and dead < 1, (1070, 720), warm=.45, cold=.9, z=1.1, trem=4); static_arcs(c, t, 660, 640, .8 * (1 - dead))


def g09(c, t, u, lt):
    a = 198.55; b = 199.1; k = max(PULSE(t, a, .15) if t > a else 0, PULSE(t, b, .15) if t > b else 0)
    if t < 198.35: INS(c, t, u, (1200, 440, 2.6, 1200, 440, 2.9), ICE, lambda c: (table(c), hero(c, 1230, t=t, view='q', dir=-1, feat=COLD, expr='scared', look=(-.8, .8), blink=0, shiver=1)), shake=5)
    else: hy = 440 - 60 * (1 - min(1, abs(S1(t - a, 5.7)))); radio_close(c, t, u, .87, t < 199.4 and S1(t, 50) > .3, (1010, 370 if k > .3 else 250), 24 * k, .45, 1.05, .9); fade(c, .25 * E(t, 199.8, .4))


def g10(c, t, u, lt):
    bokeh(c, t, .35, cold=1); phone(c, t, 960, 520, .95 + .05 * u, lambda c: scr_signal(c, t, 'No Signal', .03, 'Battery 3%'), 3); bighand(c, 1190, 900, 38, 4.0, tremble=5, t=t); breath(c, 700, 900, 1, t, .7, 2.6, 3); vignette(c, 1.2)


def g11(c, t, u, lt): EXT(c, t, u, (960, 560, 1.0, 960, 300, .42), 'night', .8, cab=dict(s=.4, bury=.45, roof=.8, smoke=.5), amb='#5E6B94', sk=1, wind=.7, gust=.7, vig=1.6); fade(c, .9 * K(t, 204.8, .55))


# ================================================================== H. the roof
def sleep_pose(t): return dict(view='q', dir=1, crouch=262, legs=((0, 150, 0), (0, 190, 0)), feat=COLD, hands=((60, 120), (20, 130)))


def h01(c, t, u, lt):
    wake = t > 208.9; cr = PULSE(t, 210.85, .3) if t > 210.85 else 0; crk = .35 * E(t, 208.6, .3) + .65 * E(t, 210.85, .15)
    INS(c, t, u, (980, 330, 1.0, 1000, 660, 1.75), dict(ROOF, crk=crk, sag=.3 + .1 * E(t, 210.85, .2)), lambda c: (hero(c, 1010, 985, t=t, expr='tired' if not wake else 'scared', blink=0 if wake else 1, look=(0, -1), shiver=.6, head_tilt=0 if wake else 10, **sleep_pose(t)), t > 210.85 and F.snowfall_in(c, t, 980, 90, 700, .6, 120)), shake=26 * cr); bang(c, t, 210.85, .4); card(c, t, 205.4, '12 HOURS LATER', 12.0, 1.9)


def h02(c, t, u, lt): INS(c, t, u, (960, 440, 2.6, 960, 400, 3.0), ROOF, lambda c: (hero(c, 960, t=t, feat=COLD, expr='scared', look=(0, -1), head_tilt=-4, blink=0), F.snowfall_in(c, t, 960, 200, 640, 1, 130)))


def h03(c, t, u, lt): INS(c, t, u, (800, 190, 1.7, 1060, 230, 1.5), dict(ROOF, crk=1, sag=.42 + .3 * u), lambda c: F.snowfall_in(c, t, 960, 130, 900, .7, 90), shake=3, rot=-1.5 + 2 * u)


def h04(c, t, u, lt): k = PULSE(t, 216.45, .3) if t > 216.45 else 0; INS(c, t, u, (980, 250, 1.7, 980, 250, 2.1), dict(ROOF, crk=1, crk2=E(t, 216.4, .25), sag=.72 + .12 * E(t, 216.4, .3), floor_snow=.2), lambda c: F.snowfall_in(c, t, 960, 150, 900, 1, 150), shake=4 + 26 * k); bang(c, t, 216.45, .4)


R2 = dict(ROOF, crk=1, crk2=1, sag=.82, floor_snow=.7)


def bagprop(c, x, y=960): c.save(); c.translate(x, y); r = skia.RRect.MakeRectXY(skia.Rect(-64, -170, 64, 0), 34, 34); c.drawRRect(r, fill(C.PACK)); c.drawRRect(r, stroke(6)); r = skia.RRect.MakeRectXY(skia.Rect(-44, -90, 44, -14), 16, 16); c.drawRRect(r, fill(C.PACK_D)); c.drawRRect(r, stroke(5)); c.restore()


def h05(c, t, u, lt):
    got = t > 217.75; x = 1120 if not got else lerp(1120, 760, E(t, 217.8, 1.0)); f = E(t, 218.5, .4)
    INS(c, t, 0, (lerp(1080, 880, u), 580, 1.2), dict(R2, floor_snow=.25 + .5 * f), lambda c: (None if got else bagprop(c, 1010), hero(c, x, t=t, view='side', dir=-1, feat=COLD, pack=got, expr='scared', lean=0 if got else 20, hands=None if got else ((-150, 210), None), **(walk(t * 12, 1.1) if got and t < 218.8 else {})), t > 218.2 and F.snowfall_in(c, t * 1.6, 960, 160, 940, 1.6, 110), puff(c, 960, 930, K(t, 218.75, .7), 16, 1.2)), shake=3 + (14 * PULSE(t, 218.7, .3) if t > 218.7 else 0))


def h06(c, t, u, lt):
    a = lerp(-50, 170, E(t, 219.9, 2.2)) if t < 221.2 else 178; d = 1 if a < 65 else -1; x = 760; b = (x + 90 * d, 600)
    INS(c, t, u, (800, 540, 1.25, 760, 540, 1.45), dict(R2, amb='#414E78'), lambda c: (hero(c, x, t=t, view='q', dir=d, feat=COLD, pack=True, expr='worried', look=(.8 * 1, -.7 if t < 221 else 0), hands=(None, (130 * d, 90)) if d > 0 else ((130 * d, 90), None), prop=('flashlight', 1 if d > 0 else 0)), F.snowfall_in(c, t, 960, 160, 940, .6, 110)), after=lambda c: beam(c, b[0] + 60 * d, b[1] - 10, -40 + 28 * S1(t, 1.6) if d > 0 else 200 - 14 * S1(t, 2), 900, 190, .9))


def store_set(c, t, items=3, open_=1.0, wake=False):
    """The storage room: low, narrow, heavy beams."""
    F.logs_wall(c, -500, -60, 2400, 900, 72, ('#6E4F35', '#64472F'), 5); c.drawRect(skia.Rect(-500, 900, 2400, 1500), fill('#4E3825')); c.drawLine(-500, 900, 2400, 900, stroke(7))
    for x in (260, 960, 1660): r = skia.Rect(x - 46, -100, x + 46, 900); c.drawRect(r, fill('#7D5A3C')); c.drawRect(r, stroke(7)); c.drawLine(x - 24, -100, x - 24, 900, stroke(5, '#9A7450'))
    for y in (40, 130): r = skia.Rect(-500, y, 2400, y + 64); c.drawRect(r, fill('#85603F')); c.drawRect(r, stroke(7))
    for x in (260, 960, 1660): [c.drawLine(x, 300, x + s * 150, 194, stroke(34)) or c.drawLine(x, 300, x + s * 150, 194, stroke(22, '#7D5A3C')) for s in (-1, 1)]
    r = skia.Rect(1130, 520, 1580, 548); c.drawRect(r, fill('#8F6A46')); c.drawRect(r, stroke(6)); [(c.drawLine(x, 548, x, 610, stroke(12))) for x in (1170, 1540)]
    its = [('can', 1190), ('crackers', 1280), ('bottle', 1380), ('jar', 1490)][:items]
    for kd, x in its: thing(c, kd, x, 520, .72, .3 if kd == 'bottle' else .9 if kd == 'jar' else 0)
    if items > 4: thing(c, 'blanket', 700, 930, 1.3)
    if items > 5: thing(c, 'radio', 1180, 930, .8, -.87)


def h07(c, t, u, lt):
    op = E(t, 223.0, .7); c.save(); cam(c, t, ease(u), (960, 560, 1.0, 960, 540, 1.12)); store_set(c, t, 0); r = skia.Rect(700, 260, 1220, 900); c.drawRect(r, fill('#2A3047')); hero(c, 960, 902, t=t, feat=COLD, pack=True, expr='worried' if t < 225 else 'hopeful', look=(.6 * S1(t, 2), -.5), hands=(None, (-20, 120)), prop=None)
    w = 520 * (1 - .9 * op); d = skia.Rect(700, 260, 700 + w, 900); c.drawRect(d, fill('#5E4029')); c.drawRect(d, stroke(9)); c.drawRect(r, stroke(20, '#7D5A3C')); c.drawRect(r, stroke(7)); a = 26 * S1(t, 1.4)
    light(c, '#4A578A', [(960, 540, 900, '#FFE2B0', .9 * op), (960 + a * 14, 160, 460, '#FFF0D0', .7 * op)]); op > .3 and beam(c, 990, 600, -90 + a, 620, 200, .55 * op); c.restore(); vignette(c, 1.3)


def h08(c, t, u, lt):
    i = min(2, int(lt / .57)); n = (2, 4, 6)[i]; kd = ('can', 'bottle', 'blanket')[i]; q = E(lt - i * .57, 0, .25); c.save(); cam(c, t, 0, ((1290, 560, 1.7), (1420, 560, 1.8), (820, 700, 1.4))[i]); store_set(c, t, n); light(c, '#5A668E', [(1000, 500, 1000, '#FFE2B0', .8)]); c.restore(); bighand(c, 1050 + 260 * q, 560 + 200 * q, 40, 3.2); vignette(c, 1.2)


# ================================================================== I. the last log
def i01(c, t, u, lt):
    k = E(t, 228.3, .4); f = lerp(.5, .22, u); INS(c, t, u, (-20, 560, 1.7, 40, 480, 2.4), dict(R2, fire=f, store=1, amb='#46527C'), lambda c: hero(c, 40, t=t, view='q', dir=-1 if k < .5 else 1, feat=COLD, expr='focused' if k < .5 else 'scared', look=(.8, .2), blink=0 if k > .4 else 1))


def i02(c, t, u, lt):
    r = t > 231.9; f = .3 + .05 * S1(t, 4) - .1 * u; hearth_view(c, t, max(.12, f), lambda c: hero(c, 960, 1060, t=t, view='front', feat=COLD, s=lerp(.3, .62, E(t, 231.5, .9)), expr='scared', look=(0, .6), **walk(t * 12, 1.0 if t < 232.4 else 0.02)), z=1 + .06 * u)


def i03(c, t, u, lt):
    c.save(); z = 1 + .1 * u; c.translate(960, 760); c.scale(z, z); c.translate(-960, -760); bokeh(c, t, .35, cold=.6); c.drawRect(skia.Rect(-200, 700, W + 200, H + 200), lgrad(0, 700, 0, H, ['#6A4A2F', '#3E2A1A'])); c.drawLine(-200, 700, W + 200, 700, stroke(8)); [c.drawLine(960 + (i - 6) * 170, 700, 960 + (i - 6) * 420, H + 200, stroke(5, '#33221A')) for i in range(13)]
    p = blur(fill('#000000', 150), 16); c.drawPath(_poly([(760, 900), (1180, 900), (1900, 1000), (1560, 1040)]), p); log(c, 960, 915 if VERTICAL else 850, 440 if VERTICAL else 620, -3, 60 if VERTICAL else 78); c.restore(); close_light(c, t, .95, '#8C99C0', extra=[(960, 820, 700, '#FFB070', .5)]); vignette(c, 1.3)


def i04(c, t, u, lt):
    look = (-.9, .7) if t < 236.2 else (.9, .3) if t < 237.4 else (-.6, .8)
    if t < 237.9: INS(c, t, u, (960, 436, 3.3, 960, 432, 3.9), dict(R2, fire=.25), lambda c: hero(c, 960, t=t, feat=COLD, expr='worried', look=look, blink=0, shiver=.5), lamps=[(1300, 520, 500, '#FF9A4A', .7)], vig=1.3)
    else:   # the hand reaches, closes, and pulls back
        k = E(t, 237.9, .4) - E(t, 238.5, .5); bokeh(c, t, .35, cold=.6); c.drawRect(skia.Rect(0, 700, W, H), lgrad(0, 700, 0, H, ['#6A4A2F', '#3E2A1A'])); log(c, 920 if VERTICAL else 820, 915 if VERTICAL else 860, 420 if VERTICAL else 520, -3, 60 if VERTICAL else 64); bighand(c, lerp(1500, 1060 if VERTICAL else 1130, k), lerp(600, 830, k) if VERTICAL else lerp(560, 760, k), -26, 3.6, tremble=5, t=t); close_light(c, t, .5, '#6A78A2'); vignette(c, 1.3)


def i05(c, t, u, lt): k = E(t, 239.9, .8); hearth_view(c, t, lerp(.16, .3, K(t, 240.8, .6)), lambda c: kneel(c, t, expr='sad', look=(0, 1), shiver=.5, hands=((20, 120), (-10, 120))), log_k=k * .999, z=1.03, logs=0)


def i06(c, t, u, lt): f = .3 + .6 * E(t, 241.8, .7) - .25 * E(t, 243.2, 1.4); hearth_view(c, t, f, lambda c: kneel(c, t, expr='hopeful' if t < 242.8 else 'worried', look=(.3 * S1(t, 1.4), .4)), z=1.12 - .1 * u, logs=2); fade(c, K(t, 244.4, .75))


# ================================================================== J. sixteen hours: the fire is out
def j01(c, t, u, lt):
    w = t > 246.9; k = PULSE(t, 246.9, .4) if w else 0; c.save(); cam(c, t, ease(u), (840, 640, 1.7, 820, 600, 1.9), 6 * k); store_set(c, t, 6); hero(c, 760, 985 - 30 * k, t=t, expr='surprised' if w else 'tired', blink=0 if w else 1, shiver=.8, look=(.6, 0), lean=-10 * (1 - E(t, 246.9, .2)), **{q: v for q, v in sleep_pose(t).items() if q != 'lean'}); breath(c, 850, 700, 1, t, .8); light(c, '#5E70A4', [(1300, 300, 900, '#6F93D8', .5)]); c.restore(); vignette(c, 1.4); card(c, t, 245.2, '16 HOURS LATER', 8.0, 1.6)


def smoke_wisp(c, t, x, y, k=1.0):
    p = skia.Path()
    for i in range(30): q = i / 29; (p.moveTo if i == 0 else p.lineTo)(x + 46 * q * S1(t, 1.3, q * 7), y - 330 * q)
    c.drawPath(p, blur(stroke(12, '#C9D4E6', int(120 * k)), 7))


def j02(c, t, u, lt): INS(c, t, u, (900, 540, 1.0, 420, 730, 2.0), DEAD, after=lambda c: (smoke_wisp(c, t, 380, 850), F.snowfall_in(c, t * .6, 960, 160, 940, .4, 90)), vig=1.4)


def j03(c, t, u, lt): INS(c, t, u, (960, 440, 2.6, 960, 436, 3.0), DEAD, lambda c: hero(c, 960, t=t, feat=COLD, expr='exhausted', shiver=.8), after=lambda c: breath(c, 966, 472, 1, t - .2, 1.0, 1.6, .85), vig=1.2)


def j04(c, t, u, lt):
    i = 0 if t < 256.3 else 1 if t < 257.3 else 2; f = (dict(hood=1, jacket=1), dict(hood=1, jacket=1, scarf=1), FULL)[i]; q = lt * 5; hd = (((-20, 60 + 30 * S1(q, 1)), (20, 60 - 30 * S1(q, 1))), ((40, -6 + 14 * S1(q, 1)), (-40, -6)), ((60, 160), (-60 + 16 * S1(q, 1), 150)))[i]
    if t < 255.0: INS(c, t, u, (1600, 520, 1.6, 1600, 520, 1.8), dict(DEAD, shovel=False), lambda c: hero(c, 1490, t=t, view='side', dir=1, feat=COLD, shiver=.7, hands=(None, (lerp(40, 150, K(t, 254.6, .35)), -10)), expr='determined'))
    else: INS(c, t, K(t, 255, 3.3), (1500, 560, 1.7, 1500, 520, 2.0), dict(DEAD, coat=False, shovel=False), lambda c: (hero(c, 1500, t=t, feat=f, wind=.15, shiver=.8, hands=hd, expr='determined', look=(0, .8)), breath(c, 1500, 460, 1, t, 1)))


def j05(c, t, u, lt):
    bokeh(c, t, 0, '#1E2742', 1); c.save(); s = 1.05 + .05 * u
    for sx, a in ((-1, 128), (1, 52)): bighand(c, 960 + sx * 250, 520 + 10 * S1(t, 3, sx), a, 5.2 * s, True, True, 9, t + sx)
    c.restore(); light(c, '#97A6CE'); breath(c, 960, 980, 1, t, 1.2, 2.0, 3.5); vignette(c, 1.3)


def j06(c, t, u, lt):
    if t < 262.4: radio_close(c, t, u, .87, False, (1070, 720 - 14 * (S1(t, 14) > 0)), warm=0, cold=1, z=1.08, glove=True, trem=3)
    else:
        on = t < 264.4 and (t < 263.9 or S1(t, 60) > 0); bokeh(c, t, 0, '#141B30', 1)
        def scr(c):
            if on: scr_signal(c, t, 'No Signal', .01, 'Battery 1%')
            else: c.drawRect(skia.Rect(-210, -410, 210, 410), fill('#07090E')); a = K(t, 264.6, .2) * (1 - K(t, 265.3, .3)); c.drawRect(skia.Rect(-60, -30, 60, 30), stroke(8, '#D23A2E', int(255 * a))); c.drawRect(skia.Rect(-50, -20, -34, 20), fill('#D23A2E', int(255 * a)))
        phone(c, t, 960, 540, 1.0, scr, 3, '#9FC3FF' if on else '#101828'); bighand(c, 1190, 920, 38, 4.0, True, True, 5, t); breath(c, 640, 920, 1, t, .8, 2.4, 3); vignette(c, 1.4)


# ================================================================== K. the engine
DARK = dict(DEAD, amb='#566AA6', winglow=.55, coat=False, shovel=False)


def k01(c, t, u, lt): INS(c, t, u, (900, 520, 1.5, 900, 450, 2.5), DARK, lambda c: (hero(c, 900, t=t, view='q', dir=1, feat=FULL, shiver=.5 * (t < 270), expr='tired' if t < 268 else 'surprised' if t > 270.1 else 'focused', look=(.7, -.1), head_tilt=lerp(8, -2, E(t, 268, 1))), breath(c, 950, 460, 1, t, .9)), after=lambda c: t > 270 and glow(c, 980, 470, 260, '#FFD9A0', 26))


def k02(c, t, u, lt): INS(c, t, u, (900, 436, 3.3, 900, 436, 3.45), DARK, lambda c: hero(c, 900, t=0, view='front', feat=FULL, expr='surprised', look=(1 if S1(lt, 4.5) > 0 else -1, 0), blink=0, bob=0), vig=1.4)


def k03(c, t, u, lt):
    if t < 275.2: x = lerp(700, 900, K(t, 273.5, 1.7)); INS(c, t, u, (820, 540, 1.4, 900, 500, 1.7), DARK, lambda c: (hero(c, x, t=t, view='side', dir=1, feat=FULL, lean=7, expr='focused', hands=(None, (150, 40)), **walk(t * 6, .7)), breath(c, x + 80 - reach(10), 450, 1, t, .8)))
    else:   # from outside: a circle opens in the frost and his face appears
        w = E(t, 275.5, 1.6); c.drawRect(skia.Rect(0, 0, W, H), fill('#101A30')); cx, cy = 960 + 70 * S1(t, 8) * (t < 277.2), 520 + 40 * S1(t, 11) * (t < 277.2); c.save(); INS(c, t, 0, (960, 450, 2.1), dict(DARK, winglow=.9), lambda c: hero(c, 960, t=t, feat=FULL, expr='focused' if t < 277.2 else 'hopeful', look=(.5 * S1(t, 1.6), 0))); c.restore()
        c.saveLayer(None, None); c.drawRect(skia.Rect(0, 0, W, H), lgrad(0, 0, W, H, ['#8FA6CC', '#6C83AE'])); r = random.Random(5)
        for i in range(260): x, y, a = r.uniform(0, W), r.uniform(0, H), r.uniform(0, 6.28); c.drawLine(x, y, x + 60 * math.cos(a), y + 60 * math.sin(a), stroke(4, '#D6E4F8', 150))
        q = fill('#000000'); q.setBlendMode(skia.BlendMode.kDstOut); blur(q, 14); c.drawCircle(960, 480, 330 * w, q); c.restore()
        if t < 277.2: c.drawCircle(cx, cy, 150, fill('#3C3F47')); c.drawCircle(cx, cy, 150, stroke(14))
        for r_ in (skia.Rect(-20, -20, 110, H + 20), skia.Rect(W - 110, -20, W + 20, H + 20), skia.Rect(-20, H - 90, W + 20, H + 20), skia.Rect(-20, -20, W + 20, 70)): c.drawRect(r_, fill('#4A3524')); c.drawRect(r_, stroke(12))
        snow(c, t, .9, .8); vignette(c, 1.2)


def k04(c, t, u, lt):
    F.sky(c, 'night'); c.save(); Camera(960, 640, 1.0 + .06 * u).apply(c, t); F.trees(c, t, 'night', 0, .7); F.trees(c, t, 'night', 1, .7); F.ground(c, 'night'); c.restore(); light(c, '#46537C'); gusts(c, t, .5); snow(c, t, 1, .8)
    c.saveLayer(None, None); c.drawRect(skia.Rect(0, 0, W, H), fill('#7F95BE')); r = random.Random(9)
    for i in range(300): x, y, a = r.uniform(0, W), r.uniform(0, H), r.uniform(0, 6.28); c.drawLine(x, y, x + 54 * math.cos(a), y + 54 * math.sin(a), stroke(4, '#C9DAF2', 150))
    q = fill('#000000'); q.setBlendMode(skia.BlendMode.kDstOut); blur(q, 22); c.drawCircle(960, 520, 400, q); c.restore(); breath(c, 960, 1000, 1, t, 1, 2.2, 4); vignette(c, 1.5)


def k05(c, t, u, lt): g = .5 + .5 * S1(lt, 1.1, -1.2); near = E(t, 284.9, 1.2); INS(c, t, u, (940, 480, 1.9, 1000, 440, 2.5), dict(DARK, light_out=.25 * near + .5 * near * g), lambda c: (hero(c, 940, t=t, view='q', dir=1, feat=FULL, expr='surprised' if t < 284.2 else 'hopeful', look=(.9, -.4), blink=0), breath(c, 990, 460, 1, t, .8)), after=lambda c: near > 0 and glow(c, 700 + 560 * g, 120, 420, '#FFD9A0', 110 * near), rot=-1.5 + 3 * u)


def run_in(c, t, x, d, st, k, lt, y=985, sh=6, prop=True, extra=None, spd=14, beam_a=0.0):
    h = (150 * d, 70); hands = (None, h) if d > 0 else (h, None)
    INS(c, t, 0, k, st, lambda c: (extra and extra(c), hero(c, x, y, t=t, view='side', dir=d, feat=FULL, pack=True, wind=.4, lean=11, expr='determined', hands=hands, prop=('flashlight', 1 if d > 0 else 0) if prop else None, **walk(t * spd, 1.35))), after=lambda c: beam(c, x + 160 * d, y - 385, (0 if d > 0 else 180) + 4 * S1(t, 9) + beam_a, 900, 170, .8), shake=sh)


def k06(c, t, u, lt):
    if t < 288.3: k = E(t, 287.4, .3); o = E(t, 287.85, .35); tabletop(c, t, 0, 780, 1); y = 860 - 460 * o; thing(c, 'flashlight', 900, y, 4.0); bighand(c, lerp(1500, 960, k), y - 70, -24, 3.6, True, True); close_light(c, t, 0, '#8A9AC6'); o > .2 and beam(c, 1260, y - 80, -4, 1200, 260, o); vignette(c)
    else: x = lerp(980, 1560, K(t, 288.3, 2.3)); run_in(c, t, x, 1, DARK, (x + 80, 560, 1.35), lt, extra=lambda c: None)


def snowwall(c):
    c.drawRect(skia.Rect(1600, 200, 1950, 950), fill('#DCE6F2')); r = random.Random(6)
    for i in range(26): x, y = r.uniform(1620, 1900), r.uniform(240, 900); c.drawOval(skia.Rect(x - 50, y - 14, x + 50, y + 14), fill('#B9C8DE', 130))


def k07(c, t, u, lt):
    op = E(t, 290.75, .25); INS(c, t, u, (1720, 560, 1.5, 1770, 560, 2.0), dict(DARK, door=op, door_out=snowwall, door_snow=.8 * E(t, 291.0, .4)), lambda c: (hero(c, 1530 - 30 * E(t, 291.1, .3), t=t, view='side', dir=1, feat=FULL, pack=True, expr='scared', lean=-8 * E(t, 291.1, .2), hands=(None, (150, 50)), prop=('flashlight', 1)), puff(c, 1700, 880, K(t, 290.95, .8), 16, 1.1)), after=lambda c: beam(c, 1650, 535, 4, 500, 150, .8), shake=16 * PULSE(t, 290.95, .25) if t > 290.95 else 2)


def k08(c, t, u, lt): x = lerp(1350, -60, K(t, 292.5, 2.0)); run_in(c, t, x, -1, DARK, (x - 100, 580, 1.2), lt, sh=9, spd=15)


def gap_out(k):
    def f(c): c.drawRect(skia.Rect(-520, 240, -280, 910), lgrad(0, 250, 0, 900, ['#5E7AB4', '#3A4C78'])); shape(c, _poly([(-520, 910), (-520, 430), (-440, 400, -400, 440), (-340, 420, -280, 460), (-280, 910)]), '#C6D4E8', 6)
    return f


def k09(c, t, u, lt): INS(c, t, u, (-340, 600, 1.5, -400, 520, 2.6), dict(DARK, back=.16, back_out=gap_out(0)), lambda c: hero(c, -110, t=t, view='side', dir=-1, feat=FULL, pack=True, expr='hopeful' if t > 296.7 else 'worried', hands=((-120, 90), None), prop=('flashlight', 0)), lamps=[(-330, 560, 620, '#9DB8F0', .6)], after=lambda c: glow(c, -320, 420, 230, '#8FB4FF', 120 * E(t, 296.6, .5)))


PUSH = (298.55, 299.9, 301.0)


def k10(c, t, u, lt):
    k = max([PULSE(t, a, .35) if t > a else 0 for a in PUSH]); n = sum(t > a for a in PUSH); x = -215 - 34 * k
    INS(c, t, u, (-300, 600, 1.7, -320, 560, 2.2), dict(DARK, back=.16 + .02 * n + .03 * k, back_out=gap_out(0), door_snow=0), lambda c: (hero(c, x, 985, t=t, view='side', dir=-1, feat=FULL, pack=True, expr='pain', lean=20 + 8 * k, crouch=30, legs=((0, -150 - 20 * (1 - k), 0), (0, -30, 0)), hands=((-150, 30), (-165, 80)), shiver=.6), breath(c, x - 90, 510, -1, t, 1, .8), k > .3 and puff(c, -330, 900, 1 - k, 9, .8, n)), lamps=[(-330, 560, 620, '#9DB8F0', .6)], shake=2 + 20 * k); [bang(c, t, a, .12) for a in PUSH]


def k11(c, t, u, lt):   # from outside, looking at him as the door gives way
    op = E(t, 303.0, .5); EXT(c, t, u, (950, 580, 1.2, 950, 540, 1.6), 'night', .8, cab=dict(back=True, bury=.0, door=.15 + .85 * op, roof=1, window=0, smoke=0), act=lambda c: (c.save(), c.clipRect(skia.Rect(1010 - 100 * op, 290, 1090, 930)), hero(c, 1010, 960, t=t, view='front', feat=FULL, pack=True, expr='pain' if t < 303.2 else 'scared' if t < 304.6 else 'pain', lean=0, shiver=.6, hands=((20, 60), (0, 60))), c.restore(), fsnow(c, 330 * (1 - .55 * op), 960), puff(c, 960, 700, K(t, 303.1, 1.0), 26, 1.8)), amb='#7C8BB6', after=lambda c: breath(c, 1010, 500, -1, t, 1, 1.4), sk=1, wind=.6 + .4 * op, gust=.4 + .5 * op, shake=12 * PULSE(t, 303.1, .4) if t > 303.1 else 2, near=False)


def k12(c, t, u, lt):
    x = lerp(900, 1130, u); EXT(c, t, u, (1000, 620, 1.6, 1060, 640, 1.7), 'night', .8, cab=dict(back=True, bury=.0, door=.9, roof=1, window=0, smoke=0), act=lambda c: (hero(c, x, 1000, t=t, view='side', dir=1, feat=FULL, pack=True, wind=.7, lean=26 - 14 * u, crouch=90 - 50 * u, expr='pain', legs=((0, -110 + 40 * u, 0), (0, 70, 20 * abs(S1(t, 5)))), hands=((170, 90), (190, 150)), shiver=.4), fsnow(c, 120, 960), puff(c, x + 60, 930, (t * 1.6) % 1, 9, .8, int(t * 1.6))), amb='#7C8BB6', after=lambda c: breath(c, x + 145 - 45 * u, 540 - 20 * u, 1, t, 1, 1.2), sk=1, wind=.8, gust=.5, shake=3, near=False)


# ================================================================== L. the rescue
NIGHT = dict(mood='night', amb='#7685B2', near=False)


def deep(c, x, y=1000, h=80): c.drawPath(_poly([(x - 900, y + 60), (x - 300, y - h, x - 70, y - h * .7), (x, y - h * .4, x + 90, y - h * .8), (x + 400, y - h * 1.1, x + 1100, y + 60), (x + 1100, y + 500), (x - 900, y + 500)]), lgrad(0, y - h, 0, y + 260, ['#8E9EC4', '#5E6E94'])); c.drawPath(_poly([(x - 900, y + 60), (x - 300, y - h, x - 70, y - h * .7), (x, y - h * .4, x + 90, y - h * .8), (x + 400, y - h * 1.1, x + 1100, y + 60)], False), stroke(5, '#B9C7E4'))


def l01(c, t, u, lt): x = 820 + 120 * u; EXT(c, t, u, (880, 722, 1.5, 950, 716, 1.42), bend=.8, act=lambda c: (hero(c, x, 1050, t=t, view='side', dir=1, feat=FULL, pack=True, wind=1, lean=16, crouch=30, expr='pain', **walk(t * 4.2, 1.0)), deep(c, x, 905, 80), puff(c, x + 60, 850, (t * 1.35) % 1, 10, .9, int(t * 1.35))), sk=1, wind=.9, gust=.8, shake=3, **NIGHT)


def wave_pose(t, k=1.0, f=6.5): s = S1(t, f); return ((-150 + 60 * s * k, -225 + 20 * abs(s)), (150 + 60 * s * k, -225 + 20 * abs(s)))


def l02(c, t, u, lt):
    on = t > 310.9; a = -4 + 26 * S1(t - 312, 2.4) * K(t, 311.9, .4)
    EXT(c, t, u, (960, 600, 1.05, 960, 560, 1.2), bend=.7, act=lambda c: (hero(c, 960, 1060, t=t, view='back', feat=FULL, pack=True, wind=.9, hands=(None, (90 + a * 2, -120)), prop=('flashlight', 1)), deep(c, 960, 1020, 90)), after=lambda c: on and beam(c, 1080 + a, 545, -90 + a * 1.9, 900, 170, 1), sk=1, wind=.8, gust=.7, **NIGHT)


def tlights(c, x, y, s, t, k=1.0):
    F.headlights(c, x, y, k, 120 * s, 84 * s); glow(c, x, y, 330 * s, '#FFE2B0', 70 * k); c.save(); c.translate(x, y + 120 * s); c.scale(1, .2); glow(c, 0, 0, 300 * s, '#FFE9BE', 120 * k); c.restore()


def l03(c, t, u, lt):
    a = E(t, 314.9, .4); x = 1180 - 130 * u + 10 * S1(t, 2); y = 775 + 5 * S1(t, 5)
    EXT(c, t, u, (960, 600, 1.05, 1060, 660, 1.75), bend=.7, act=lambda c: (hero(c, 760, 1080, t=t, view='back', feat=FULL, pack=True, wind=.9, s=.72), deep(c, 760, 1050, 80)), after=lambda c: tlights(c, x, y, .5 + .35 * u, t, a * (.7 + .3 * S1(t, 3))), sk=.95, wind=.8, gust=.6, **NIGHT)


def l04(c, t, u, lt): x = lerp(1350, 900, u); EXT(c, t, 0, (x - 120, 660, 1.15), bend=.8, cx=200 * u, act=lambda c: (F.rescue_truck(c, x, 1000, .72, t, -1), [puff(c, x + 350 - i * 200, 1000, (t * 2 + i * .3) % 1, 9, 1, i) for i in range(3)]), after=lambda c: (glow(c, x - 402, 726, 260, '#FFE9BE', 230), beam(c, x - 402, 726, 176, 1000, 260, 1)), sk=1, wind=.9, gust=.8, shake=6, **NIGHT)


def l05(c, t, u, lt):
    close = t < 321.5; h = wave_pose(t); 
    def aft(c): hx, hy = 960 + (94 + h[1][0]) * .62, 1040 + (-694 + h[1][1]) * .62; beam(c, hx, hy, -90 + 50 * S1(t, 6.5), 900, 170, 1); breath(c, 960, 530, -1, t, 1, 1.0)
    EXT(c, t, u, (960, 520, 1.6, 960, 500, 1.75) if close else (960, 520, 1.0, 960, 480, .6), bend=.9, act=lambda c: (hero(c, 960, 1040, t=t, feat=FULL, pack=True, wind=1, hands=h, prop=('flashlight', 1), expr='scared' if close else 'pain', bob=16 * abs(S1(t, 6.5)), blink=0), deep(c, 960, 1010, 70)), after=aft, sk=1, wind=.95, gust=.85, shake=4, **NIGHT)


def l06(c, t, u, lt):
    h = wave_pose(t, 1, 5.5); EXT(c, t, u, (960, 600, 1.0, 1000, 620, 1.12), bend=.7, act=lambda c: (hero(c, 700, 1050, t=t, view='back', feat=FULL, pack=True, wind=.9, hands=h, prop=('flashlight', 1), bob=12 * abs(S1(t, 5.5))), deep(c, 700, 1020, 80)), after=lambda c: (tlights(c, 1300 - 40 * (1 - E(t, 323.7, .5)), 772, .95, t, 1), beam(c, 790, 480, -90 + 46 * S1(t, 5.5), 700, 140, .9)), sk=.9, wind=.7, gust=.5, **NIGHT)


def l07(c, t, u, lt):
    k = E(t, 327.2, 1.4); EXT(c, t, u, (1100, 700, 1.3, 1160, 720, 1.7), bend=.6, after=lambda c: (F.headlights(c, 1180, 740, .8, 160, 200), beam(c, 1100, 740, lerp(20, 96, k), 900, 330, 1)), sk=.9, wind=.7, gust=.4, **NIGHT); r = 300 + 2200 * k ** 3; x, y = lerp(1000, 960, k), lerp(610, 540, k); c.drawCircle(x, y, r, plus(rgrad(x, y, r, [('#FFF3D6', int(255 * k)), ('#FFE2B0', int(150 * k)), ('#FFE2B0', 0)], [0, .35, 1])))


def l08(c, t, u, lt):
    EXT(c, t, u, (960, 470, 2.3, 960, 460, 2.7), bend=.5, act=lambda c: hero(c, 960, 1010, t=t, feat=FULL, pack=True, wind=.6, expr='scared' if t < 329.6 else 'hopeful', blink=0), after=lambda c: breath(c, 960, 500, 1, t, 1, 1.4), sk=.7, wind=.6, mood='night', near=False, amb='#8290B8', lamps=[(960, 500, 760, '#FFF0D0', 1)]); c.drawRect(skia.Rect(0, 0, W, H), plus(fill('#FFE2B0', int(120 * (1 - K(t, 329.2, .6)))))); 


def rescuer(c, x, y, t, s=.62, **kw): d = dict(view='front', pal=F.RESCUE, pack=False, feat=dict(hood=1, gloves=1), expr='determined', blink=blinkf(t, 1)); d.update(kw); C.draw(c, x, y, s, d)


def l09(c, t, u, lt):
    k = E(t, 331.6, .5); m = K(t, 332.2, 3); run = ease(K(t, 334.5, 3.6)); sc = .36 + .05 * m + .2 * run; dark = lerp(1, 0, run)
    def act(c): F.rescue_truck(c, 1480, 960, .55, t, -1, moving=0, door=k)
    def men(c):
        glow(c, 1175, 750, 470, '#FFE9BE', 200); beam(c, 1175, 750, 172, 1100, 300, .8)
        for i, (x0, x1) in enumerate(((1330, 1010), (1250, 780))):
            if k < .5: continue
            pal = dict(F.RESCUE, OLIVE='#8A4A22', OLIVE_D='#5E3218', OLIVE_L='#9A5428', TROUSER='#22262F', TROUSER_D='#1A1D25') if run < .4 else F.RESCUE
            rescuer(c, lerp(x0, x1, max(m * .55, run)), 965 + 60 * run, t, sc, view='q', dir=-1, pal=pal, expr='worried', hands=((-215, -70 + 34 * S1(t, 8)), None) if (i == 0 and t < 335) else None, **walk(t * 10 + i * 2, 1.1))
    EXT(c, t, u, (1080, 680, 1.35, 1000, 690, 1.45), bend=.5, act=act, after=men, sk=.9, wind=.7, gust=.4, **NIGHT)


def l10(c, t, u, lt):
    c.save(); r = 3.0 * S1(t, .9); c.translate(960, 540); c.rotate(r); c.scale(1.06, 1.06); c.translate(-960, -540 + 14 * S1(t, 1.3)); l09(c, t, u, lt); c.restore(); q = .5 + .5 * S1(t, 1.9); c.drawRect(skia.Rect(0, 0, W, H), rgrad(960, 540, 1050, [('#EAF0FA', 0), ('#EAF0FA', int(60 + 60 * q)), ('#DCE6F4', 230)], [0, .55, 1]))


def l11(c, t, u, lt):
    a, b = E(t, 338.5, .8), E(t, 340.3, .7); x = 800 + 105 * a + 105 * b; f1, f2 = 750 + 235 * a, 850 + 235 * b; st = lambda k: 46 * math.sin(math.pi * k)
    EXT(c, t, u, (900, 680, 1.28, 985, 680, 1.32), bend=.5, back=lambda c: footprints(c, 100, 720, 1046), act=lambda c: (hero(c, x, 1050, t=t, view='side', dir=1, feat=FULL, pack=True, wind=.6, lean=10, crouch=40, expr='exhausted', legs=((0, (f1 - x) / HS, st(a)), (0, (f2 - x) / HS, st(b)))), puff(c, f1 + 20, 1050, K(t, 339.25, .5), 10, .6), puff(c, f2 + 20, 1050, K(t, 340.95, .5), 10, .6)), lamps=[(1500, 800, 1200, '#FFE9BE', .8)], sk=.8, wind=.6, **NIGHT)


def l12(c, t, u, lt): EXT(c, t, u, (960, 670, 1.32, 960, 540, 2.0), bend=.5, act=lambda c: (hero(c, 960, 1050, t=t, view='q', dir=1, feat=FULL, pack=True, wind=.6, shiver=1.6, crouch=30 + 46 * abs(S1(t, 3)), legs=((0, -40, 0), (0, 40, 0)), expr='exhausted', blink=.6 + .4 * S1(t, 3)), deep(c, 960, 1030, 50)), lamps=[(1500, 700, 1100, '#FFE9BE', .75)], after=lambda c: breath(c, 1010, 520, 1, t, 1, 2.0), sk=.8, wind=.6, **NIGHT)


def l13(c, t, u, lt):
    k = K(t, 344.3, 1.1); f = k * k * (3 - 2 * k); y = 1040; r = 84 * f
    def act(c):
        if f < .98: hero(c, 860, y - 10 * f, t=t, view='side', dir=1, feat=FULL, pack=True, wind=.6, rot=r, expr='exhausted', blink=1 if k > .2 else .5, crouch=60 * (1 - f), legs=((0, -30, 0), (0, 30, 0)), hands=((90, 160), (120, 170)))
        else: hero(c, 860, y - 10, t=t, view='side', dir=1, feat=FULL, pack=True, wind=.3, rot=84, expr='exhausted', blink=1, hands=((90, 160), (120, 170)), bob=0)
        deep(c, 1100, 1090, 60); puff(c, 1240, 1000, K(t, 345.35, .8), 20, 1.6)
    EXT(c, t, 0, (1040, lerp(700, 860, f), 1.35 + .35 * f), bend=.4, act=act, after=lambda c: (glow(c, 1700, 760, 700, '#FFE9BE', 130), c.save(), c.translate(lerp(985, 1330, k), lerp(764, 1066, f)), c.rotate(200 * k), thing(c, 'flashlight', 0, 0, .8), c.restore()), rot=-7 * f, sk=.8, wind=.4, **NIGHT); whiteout(c, E(t, 345.8, .75))


def blanketed(c, x, y, t, s=.62, k=1.0, **kw):
    """The hero wrapped in the warm red blanket."""
    hero(c, x, y, t=t, s=s, feat=dict(hood=1, scarf=1), **dict(dict(hands=((60, 120), (-60, 120))), **kw)); c.save(); c.translate(x, y - kw.get('bob', 0) * s + kw.get('crouch', 0) * s); c.scale(s, s); w = lerp(330, 178, k)
    shape(c, _poly([(-70, -760), (-w, -740, -w - 14, -560), (-w - 6, -300), (0, -262, w + 6, -300), (w + 14, -560), (w, -740, 70, -760), (0, -640)]), '#A8433A', 8); c.drawPath(_poly([(-70, -760), (0, -640), (70, -760)], False), stroke(30, '#C4604F')); c.drawPath(_poly([(-70, -760), (0, -640), (70, -760)], False), stroke(5))
    for q in (-.6, -.25, .25, .6): c.drawLine(q * w, -600, q * w * 1.08, -310, stroke(5, '#7E2F28'))
    c.drawLine(-w - 4, -400, w + 4, -400, stroke(12, '#E8C38A')); c.restore()


def l14(c, t, u, lt):
    if t < 348.0:   # his eyes open: two rescuers above him, reaching down
        c.save(); F.sky(c, 'night'); light(c, '#8E9CC8', [(960, 200, 1200, '#FFE9BE', .8)]); a = E(t, 347.0, .8)
        for sx in (-1, 1): rescuer(c, 960 + sx * 400, 1640, t, 1.35, rot=-sx * 10, look=(-sx * .6, .8), expr='worried'); 
        for sx in (-1, 1): bh(c, 960 + sx * lerp(620, 250, a), lerp(1300, 800, a), (205 if sx < 0 else -25), 4.2)
        c.restore(); snow(c, t, .6, .2); o = E(t, 346.7, .7); [c.drawRect(r, blur(fill('#F2F6FC', 255), 40)) for r in (skia.Rect(-200, -400, W + 200, 540 * (1 - o) - 60), skia.Rect(-200, H - 540 * (1 - o) + 60, W + 200, H + 400))]; vignette(c, .8)
    else:
        k = E(t, 348.6, .9); up = E(t, 348.0, .6); EXT(c, t, u, (960, 620, 1.3, 960, 540, 1.65), bend=.3, act=lambda c: (F.rescue_truck(c, 1560, 960, .6, t, -1, moving=0, door=1), blanketed(c, 960, 1040, t, k=k, crouch=70 * (1 - up), expr='exhausted' if t < 349.3 else 'relief') if t > 348.5 else hero(c, 960, 1040, t=t, feat=FULL, crouch=90 * (1 - up), expr='exhausted'), rescuer(c, 780, 1045, t, expr='worried', view='q', dir=1, hands=((190, 90), (150, 40))), rescuer(c, 1140, 1045, t, expr='worried', view='q', dir=-1, hands=((-150, 40), (-190, 90))), deep(c, 960, 1070, 50)), lamps=[(1180, 720, 1000, '#FFDFA8', .9)], after=lambda c: glow(c, 1230, 730, 420, '#FFE9BE', 150), sk=.6, wind=.35, **NIGHT)


def bh(c, x, y, a, s):
    sv = C.OLIVE; C.OLIVE = F.RESCUE['OLIVE']; bighand(c, x, y, a, s, glove=True); C.OLIVE = sv


def l15(c, t, u, lt):
    EXT(c, t, u, (1010, 560, 1.5, 1030, 500, 1.9), bend=.2, act=lambda c: (F.rescue_truck(c, 1330, 975, .8, t, -1, moving=0, door=1), blanketed(c, 960, 1040, t, expr='relief', bob=8 * S1(t, 2), head_tilt=7), rescuer(c, 800, 1045, t, view='q', dir=1, hands=((170, 60), (150, 30)), expr='smile')), lamps=[(1250, 640, 1100, '#FFD9A0', 1)], after=lambda c: glow(c, 1240, 640, 560, '#FFC878', 120), sk=.45, wind=.15, rot=-1.5 + 3 * u, **NIGHT); fade(c, .5 * K(t, 354.4, .4), '#FFF1DC')


# ================================================================== M. after the storm
def m01(c, t, u, lt):
    EXT(c, t, u, (960, 480, .85, 960, 460, .8), 'dawn', .05, cab=dict(s=.45, bury=.85, roof=1, window=0, lamp=0, smoke=0), sk=.25, wind=.05, after=lambda c: glow(c, 1600, 520, 760, '#FFD9A0', 60)); a = 1 - K(t, 357.9, .3); fade(c, .45 * a); S.countdown(c, t, hours_left(t), y=600, size=210, a=int(255 * a), big=True); t > 355.9 and S.text(c, 'YOU SURVIVED', 960, 720, 60, '#C9DB5C', int(255 * a * K(t, 356.9, .3)))


def m02(c, t, u, lt): EXT(c, t, u, (900, 560, .8, 1000, 380, .52), 'dawn', .05, cab=dict(s=.42, bury=.85, roof=1, window=0, lamp=0, smoke=0), back=lambda c: (c.save(), c.translate(1500 + 300 * u, 60), c.scale(.6, .55), stormwall(c, t, .55, '#B9BFD2'), c.restore()), sk=.2, wind=.05, after=lambda c: glow(c, 1700, 520, 760, '#FFD9A0', 60))


def m03(c, t, u, lt):
    EXT(c, t, u, (960, 640, 1.25, 960, 620, 1.0), 'dawn', .05, cab=dict(s=.55, bury=1.02, roof=1, window=0, lamp=0, smoke=0), sk=.3, wind=.1, near=False)
    c.saveLayer(None, None); c.drawRect(skia.Rect(0, 0, W, H), fill('#2A2D35')); q = fill('#000000'); q.setBlendMode(skia.BlendMode.kDstOut); r = skia.RRect.MakeRectXY(skia.Rect(150, 110, W - 150, H - 170), 90, 90); c.drawRRect(r, q); c.restore(); c.drawRRect(r, stroke(26, '#14161B')); c.drawRRect(r, stroke(8, '#4A4E5A'))
    C.draw(c, 420, 1560, 1.15, dict(view='back', feat=dict(hood=1), pack=False, bob=5 * S1(t, 2), pal=dict(OLIVE='#3E4722', OLIVE_D='#333A1C', OLIVE_L='#4A5429'))); shape(c, _poly([(60, 1100), (140, 780, 420, 740), (700, 780, 780, 1100)]), '#8E3B33', 10); breath(c, 700, 560, 1, t, .5, 3, 2); vignette(c)


def truck_in(c, t, hands=None, expr='sad', look=(0, 0), z=(960, 470, 2.0, 960, 460, 2.4), u=0.0, **kw):
    c.save(); cam(c, t, ease(u), z); c.drawRect(skia.Rect(-400, -400, 2400, 1500), lgrad(0, 0, 0, 1000, ['#4A4D58', '#2B2D36'])); r = skia.RRect.MakeRectXY(skia.Rect(1130, 180, 1560, 560), 40, 40); c.save(); c.clipRRect(r, doAntiAlias=True); c.save(); c.translate(1345 - 60 * u, 560); c.scale(.42, .42); c.translate(-960, -930); F.forest(c, t, 'dawn', .05, near=False); c.restore(); snow(c, t, .2, .05); c.restore(); c.drawRRect(r, stroke(22, '#1C1E25')); [c.drawLine(400 + i * 170, -400, 400 + i * 170, 1200, stroke(5, '#23252D')) for i in range(4)]
    blanketed(c, 960, GY + 3 * S1(t, 9), t, expr=expr, look=look, **kw); light(c, '#8C93AE', [(1400, 380, 900, '#FFDDB0', .95)]); breath(c, 960, 480, -1, t, .4, 3.2); c.restore(); vignette(c, 1.1)


def m04(c, t, u, lt): truck_in(c, t, expr='sad' if t < 366.6 else 'calm', look=(.7, .1) if t < 366.4 else (0, .3), u=u)


def m05(c, t, u, lt):
    c.drawRect(skia.Rect(0, 0, W, H), lgrad(0, 0, W, H, ['#4A4D58', '#7A7680'])); shape(c, _poly([(200, 1100), (400, 700, 960, 740), (1500, 700, 1720, 1100)]), '#8E3B33', 12); q = 6 * (1 - K(t, 368.8, .9))
    for sx, a in ((-1, 122), (1, 58)): bighand(c, 960 + sx * 200, 600, a, 4.6, True, True, q, t + sx)
    light(c, '#D8DAE8', [(1500, 200, 1300, '#FFDDB0', .8)]); vignette(c, 1.2)


def m06(c, t, u, lt):
    i = min(3, int((t - 370.8) / .62)); [lambda: a10(c, 32.5 + lt, .8, 3), lambda: b13(c, 78.5 + lt, .5, 1.6), lambda: i03(c, 234 + lt, .6, .8), lambda: a12(c, 39.6 + (t - 372.66) * .5, .8, 3)][i](); q = (t - 370.8) - i * .62; whiteout(c, .7 * (1 - K(q, 0, .16))); p = fill('#8A7F70'); p.setBlendMode(skia.BlendMode.kColor); c.drawRect(skia.Rect(0, 0, W, H), p)


def m07(c, t, u, lt): c.save(); EXT(c, t, u, (960, 470, 2.0, 960, 450, 3.1), 'dawn', .05, act=lambda c: hero(c, 960, 1000, t=t, feat=COLD, pack=True, expr='determined', wind=.2), sk=.3, wind=.08, near=False); c.restore()


def m08(c, t, u, lt): EXT(c, t, u, (960, 560, 1.15, 960, 550, 1.25), 'dawn', .05, act=lambda c: hero(c, 1240, 1010, t=t, view='q', dir=-1, feat=COLD, pack=True, expr='smile', look=(-.5, 0)), sk=.3, wind=.08, near=False, skip=(600, 1700))


def m09(c, t, u, lt):
    c.save(); cam(c, t, ease(u), (960, 540, 1.0, 960, 530, 1.05)); F.sky(c, 'dawn'); F.mountains(c, 'dawn'); shape(c, _poly([(-200, 1200), (300, 1000), (700, 720, 960, 700), (1220, 720, 1620, 1000), (2120, 1200)]), '#FFF1E0', 0) if False else c.drawPath(_poly([(-300, 1200), (300, 960, 700, 706), (960, 670, 1220, 706), (1620, 960, 2220, 1200)]), lgrad(0, 670, 0, 1100, ['#FFF3E4', '#A9B4CE'])); hero(c, 960, 700, t=t, s=.36, feat=COLD, pack=True, view='front', expr='determined', wind=.2); light(c, '#CFC6CC', [(1400, 300, 1200, '#FFE2B8', .8)]); c.restore(); snow(c, t, .25, .08); vignette(c, 1.2); c.drawRect(skia.Rect(0, 700, W, H), lgrad(0, 700, 0, H, [('#0A0C12', 0), ('#0A0C12', 200)]))
    S.text(c, 'EVERY DISASTER HAS ONE SURVIVOR.', W / 2, 850, 64, '#F2EEDF', int(255 * K(t, 381.95, .5))); S.text(c, 'LAST ONE ALIVE', W / 2, 930, 42, '#C9DB5C', int(255 * K(t, 383.0, .5)))


ORDER = [a01, a02, a03, a04, a05, a06, a07, a08, a09, a10, a11, a12, b01, b02, b03, b04, b05, b06, b07, b08, b09, b10, b11, b12, b13, b14, b15, b16, b17,
         d01, d02, d03, d04, d05, d06, d07, d08, d09, e01, e02, e03, e04, e05, e06, e07, e08, f01, f02, f03, f04, f05, g01, g02, g03, g04, g05, g06, g07, g08, g09, g10, g11,
         h01, h02, h03, h04, h05, h06, h07, h08, i01, i02, i03, i04, i05, i06, j01, j02, j03, j04, j05, j06, k01, k02, k03, k04, k05, k06, k07, k08, k09, k10, k11, k12,
         l01, l02, l03, l04, l05, l06, l07, l08, l09, l10, l11, l12, l13, l14, l15, m01, m02, m03, m04, m05, m06, m07, m08, m09]
SHOTS = [(s[0], s[1], f) for s, f in zip(flat(), ORDER)]
SUB_AT = 378.0


def hours_left(t):
    pts = [(41.6, 24.0), (127.4, 20.0), (171.4, 16.0), (205.4, 12.0), (245.2, 8.0), (259.9, 7.6), (265.6, 1.0), (355.6, 0.0)]
    if t <= pts[0][0]: return 24.0
    for (a, ha), (b, hb) in zip(pts, pts[1:]):
        if t <= b: return lerp(ha, hb, (t - a) / (b - a))
    return 0.0


def shot_at(t):
    for i, (a, b, f) in enumerate(SHOTS):
        if t < b: return i
    return len(SHOTS) - 1


def picture(c, t, i=None, lt=None):
    """The scene alone (no countdown, no overlays, no bars): used by the episode and by the Shorts."""
    i = shot_at(t) if i is None else i; a, b, f = SHOTS[i]; lt = t - a if lt is None else lt; c.save(); f(c, a + lt, min(1.0, lt / (b - a)), lt); c.restore(); return i


CARDS = [(127.4, 1.75), (171.4, 1.5), (205.4, 1.9), (245.2, 1.6)]


def frame(c, t):
    i = picture(c, t)
    if 41.6 <= t < 354.8 and not any(0 <= t - a < h for a, h in CARDS): S.countdown(c, t, hours_left(t), y=124, a=215)
    SUB.draw(c, t, (SUB_AT,), 60, 330); fade(c, E(t, 384.15, .8))
    grain(c, t, .8); c.drawRect(skia.Rect(0, 0, W, 60), fill('#000000')); c.drawRect(skia.Rect(0, H - 60, W, H), fill('#000000'))


def render(out, f0=0, f1=NF, stills=None):
    surf = skia.Surface(W, H); c = surf.getCanvas()
    if stills:
        from PIL import Image
        for t in stills:
            c.clear(skia.Color(0, 0, 0)); frame(c, t); Image.fromarray(surf.makeImageSnapshot().toarray()[..., [2, 1, 0]]).resize((960, 540)).save(f'{out}/{t:07.2f}.jpg', quality=88)
        return
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in range(f0, f1):
        c.clear(skia.Color(0, 0, 0)); frame(c, i / FPS); p.stdin.write(surf.makeImageSnapshot().toarray().tobytes())
        if (i - f0) % 300 == 0: print(f'{i - f0}/{f1 - f0}', flush=True)
    p.stdin.close(); assert p.wait() == 0


assert len(SHOTS) == len(ORDER) == len(flat()), (len(ORDER), len(flat()))
if __name__ == '__main__':
    if sys.argv[1] == 'stills': render(sys.argv[2], stills=[float(x) for x in sys.argv[3].split(',')])
    else: render(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]))
