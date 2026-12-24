"""Three vertical Shorts (1080x1920) re-composed from the scenes of Episode 02: every shot is re-rendered at 2x and
framed for 9:16, so the scene itself fills the whole height. Same caption, title and end-card design as Episode 01.
  python3 -m loa.ep02_shorts stills <n> <dir> t,t,..  |  video <n> out.mp4 [f0 f1]  |  audio <n> out.wav mix.wav bg.wav  |  info"""
import json, os, sys
from types import SimpleNamespace
import skia
from . import ep02 as E
from . import frost as F
from . import shorts as B
from . import sets as S
from .ep02 import EXT, NIGHT, INS, deep, blanketed, rescuer, glow, hearth_view, kneel, stormwall, fade, S1
from .world import W, H, K, ease, lerp, grain
from .char import fill, stroke

E.VERTICAL = True


# ---- quiet scenes behind the end card (the sky or the wall is on top, where the card sits)
def tail1(c, t, u, lt): EXT(c, t, u, (960, 420, .92, 960, 400, .8), 'night', .9, cab=dict(s=.42, bury=.2, y=900), back=lambda c: stormwall(c, t, .55 + .3 * u, '#8FA0BC'), sk=1, wind=.85, gust=.6)
def tail2(c, t, u, lt): hearth_view(c, t, .13 + .02 * S1(t, 5) - .04 * u, lambda c: kneel(c, t, y=1110, expr='worried', look=(0, .7), shiver=.5), z=1.0 + .03 * u, logs=0)
def tail3(c, t, u, lt): EXT(c, t, u, (960, 480, 1.0, 960, 470, .92), bend=.3, act=lambda c: (F.rescue_truck(c, 1060, 960, .42, t, -1, moving=0, door=1), blanketed(c, 860, 1000, t, s=.36, expr='relief'), rescuer(c, 775, 1003, t, s=.36, view='q', dir=1, hands=((170, 60), (150, 30)), expr='worried')), lamps=[(960, 800, 700, '#FFD9A0', .9)], after=lambda c: glow(c, 826, 800, 330, '#FFE9BE', 130), sk=.6, wind=.35, **NIGHT)


B.SHORTS = {
    1: dict(file='Short_01_Blizzard_Coming', title=None, segs=[(0.0, 17.25), (26.76, 42.5), (42.5, 46.0, tail1)], mix_end=42.5, countdown=False),
    2: dict(file='Short_02_Trapped_In_Cabin', title='THE SNOW IS BURYING YOUR DOOR. AND THE ROOF IS ABOUT TO COLLAPSE.',
            segs=[(154.9, 160.65), (180.6, 184.95), (207.4, 215.98), (219.6, 221.16), (231.25, 239.45), (242.0, 245.5, tail2)], mix_end=239.45),
    3: dict(file='Short_03_Last_Rescue', title='YOU HEAR AN ENGINE OUTSIDE. BUT CAN YOU GET OUT IN TIME?',
            segs=[(270.5, 272.5), (282.55, 286.95), (290.9, 294.3), (298.35, 307.95), (314.75, 319.85), (320.5, 323.15), (329.5, 330.45), (347.1, 350.1), (352.2, 352.8), (350.2, 353.7, tail3)], mix_end=352.8),
}
# where the subject is in each shot: source x at the centre of the tall frame (a pair pans), source y, zoom
FR = dict(a05=960, a09=970, a10=((990, 1215), 540, 1.0), a11=960, f01=((735, 765), 540, 1.0), f02=960, g04=(850, 540, 1.0), g05=930, h01=((1010, 1000), 540, 1.0), h02=960, h03=(960, 540, 1.0), h06=((900, 980), 540, 1.0),
          k01=960, k02=960, k05=((960, 860), 540, 1.0), k07=((640, 690), 540, 1.0), k08=1010, k09=960, k10=((800, 780), 540, 1.0), k11=1030, k12=((980, 1190), 540, 1.0), l03=((960, 1090), 540, 1.0), l04=((760, 1080), 540, 1.0), l05=960, l08=960, l14=((960, 960), 540, 1.0), l15=(850, 540, 1.0))


def scene(c, n, t, si=0):
    sg = B.SHORTS[n]['segs'][si]
    if len(sg) > 2: lt = t - sg[0]; c.save(); sg[2](c, 40 + lt if n == 1 else t, lt / (sg[1] - sg[0]), lt); c.restore(); grain(c, t, .8); return 960, 540, 1.0
    i = E.picture(c, t); grain(c, t, .8); a, b, f = E.SHOTS[i]; q = FR.get(f.__name__, 960); fx, fy, z = q if isinstance(q, tuple) else (q, 540, 1.0)
    return (lerp(fx[0], fx[1], ease(K(t, a, b - a))) if isinstance(fx, tuple) else fx), fy, z


def words(): return [[w, max(s, e - .42), e] for w, s, e in json.load(open(os.path.join(os.path.dirname(__file__), 'ep02_words.json')))]


def title(c, text, a):     # one sentence per line, small enough to stay above every face
    if not text or a <= 0: return
    ls = [x.strip() + e for x, e in zip(text.replace('?', '.').rstrip('.').split('.'), ('.', text[-1]))]; f = skia.Font(B.BLACK, 70); f.setSize(70 * min(1, 960 / max(f.measureText(x) for x in ls)))
    for i, x in enumerate(ls):
        X = 540 - f.measureText(x) / 2; Y = 180 + i * 74; c.drawString(x, X, Y + 5, f, B.blur(fill('#000000', int(160 * a)), 10)); c.drawString(x, X, Y, f, stroke(11, '#000000', int(230 * a))); c.drawString(x, X, Y, f, fill('#F2EEDF', int(255 * a)))
    c.drawRect(skia.Rect(480, 284, 600, 291), fill('#C9DB5C', int(255 * a)))


B.E = SimpleNamespace(V=0.0, hours_left=E.hours_left); B.scene = scene; B.words = words; B.draw_title = title


class Composer(B.Composer):
    def frame(self, lt, t, si=0):
        out = super().frame(lt, t, si); c = out.getCanvas()
        if self.n == 1 and si == 1:       # the tall 24-hour countdown
            a = ease(K(t, 37.3, .35)) * (1 - K(t, 41.1, .4))
            if a > 0:
                f = skia.Font(B.MONO, 190); left = B.S_fmt(24.0 - max(0, t - 39.0) / 3600); tw = f.measureText(left); pop = 1 + .22 * (1 - ease(K(t, 37.3, .3)))
                c.save(); c.translate(540, 760); c.scale(pop, pop); c.drawString(left, -tw / 2, 60, f, B.blur(fill('#FF4A3A', int(170 * a)), 18)); c.drawString(left, -tw / 2, 60, f, fill('#F2EEDF', int(255 * a)))
                f2 = skia.Font(B.BLACK, 70); s = 'THE BLIZZARD IS COMING'; f2.setSize(70 * min(1, 920 / f2.measureText(s))); c.drawString(s, -f2.measureText(s) / 2, -140, f2, stroke(10, '#000000', int(200 * a))); c.drawString(s, -f2.measureText(s) / 2, -140, f2, fill('#C9DB5C', int(255 * a))); c.restore()
        return out


B.Composer = Composer


def audio(n, out, mix_p, bg_p, xf=.05):
    """Every piece starts exactly on the first frame of its picture; the previous one rings on for 50 ms under it."""
    import numpy as np
    from .ep02_audio import rd, wr
    mix, bg = rd(mix_p), rd(bg_p); sr = 48000; fr = B.local_frames(n); N = len(fr); o = np.zeros((N * sr // 30, 2)); m = int(xf * sr); r = np.linspace(0, 1, m)[:, None]
    for k, sg in enumerate(B.SHORTS[n]['segs']):
        ix = [i for i, f in enumerate(fr) if f[1] == k]; a, b = ix[0] * sr // 30, (ix[-1] + 1) * sr // 30; src = bg if len(sg) > 2 else mix; s0 = int(round(fr[ix[0]][0] * sr)); L = b - a + (m if b < len(o) else 0)
        x = src[s0:s0 + L].copy(); x[:m] *= r
        if b < len(o): x[-m:] *= 1 - r
        o[a:a + L] += x
    fo = int(1.2 * sr); o[-fo:] *= np.linspace(1, 0, fo)[:, None] ** 1.5; g = .89 / np.abs(o).max(); wr(out, o * g); print('length %.3f gain %.2f' % (len(o) / sr, g))


def info():
    for n, sh in B.SHORTS.items():
        acc = 0.0; print(sh['file'])
        for sg in sh['segs']: d = sg[1] - sg[0]; sc = [f'#{i + 1}' for i, x in enumerate(E.SHOTS) if x[1] > sg[0] + .05 and x[0] < sg[1] - .05] if len(sg) == 2 else ['end card']; print(f'  {acc:5.2f}-{acc + d:5.2f}  episode {sg[0]:.2f}-{sg[1]:.2f}  {" ".join(sc)}'); acc += d


if __name__ == '__main__':
    a = sys.argv
    if a[1] == 'info': info()
    elif a[1] == 'stills': B.render_stills(int(a[2]), a[3], [float(x) for x in a[4].split(',')])
    elif a[1] == 'video': B.render_video(int(a[2]), a[3], *(int(x) for x in a[4:6]))
    else: audio(int(a[2]), a[3], a[4], a[5])
