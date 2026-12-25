"""Three vertical Shorts (1080x1920) re-composed from the scenes of Episode 03: every shot is drawn again at 2x and framed for 9:16.
  python3 -m loa.ep03_shorts stills <n> <dir> t,t,..  |  video <n> out.mp4 [f0 f1]  |  audio <n> out.wav mix.wav bg.wav  |  info"""
import math, sys
from types import SimpleNamespace
import skia
from . import brand
from . import ep03 as E
from . import ep03b as M
from . import ep03c as Q
from . import shorts as B
from .world import W, H, K, ease, lerp, grain
from .char import fill, stroke

E.VERTICAL = True


def tail2(c, t, u, lt):
    """Behind the end card: he still hangs from the broken bridge, low in the frame, the empty sky above him."""
    q = 180.9 + lt * .9; m = M; br = m.BRM(shake=.7, sag=.35, tilt=m.tilt71(q)); x = 18.2; dy = m.bridge_y(x, .35, m.tilt71(q)); sw = 9 * m.S1(q, 2.4)
    hang = lambda c, k: m.man(c, k, x - .05, dy - .98, m.BZ - .62, q, view='back', dir=1, rot=sw, expr='pain', blink=0, shadow=0, hands=((-140, -250), (150, -245)), legs=((0, -30 + 30 * m.S1(q, 4), 40), (0, 30 + 30 * m.S1(q, 4, 1), 10)))
    m.OUT(c, q, u, ((17.7, 25.9, -2.2, 18.1, 25.3, 5, 1250), (17.6, 26.1, -2.9, 18.1, 25.4, 5, 1250)), ('storm', 'dark', .5), bridge=br, act=[((x, m.BZ - .8), hang)], rn=.85, wind=.8, shake=5, roll=2)


B.SHORTS = {
    1: dict(file='Short_01_Flood_Coming', title=None, segs=[(0.0, 4.03), (10.1, 35.6), (127.3, 130.8, None)], mix_end=35.6, countdown=False),
    2: dict(file='Short_02_Breaking_Bridge', title='THE ONLY WAY OUT IS A NARROW BRIDGE. AND IT IS ABOUT TO BREAK.', segs=[(160.7, 183.1), (183.1, 186.6, tail2)], mix_end=183.1),
    3: dict(file='Short_03_Rooftop_Wave', title='THE RESCUE BOAT IS ALMOST HERE. THEN THE WAVE HITS.', segs=[(234.4, 249.6), (262.75, 264.25), (267.15, 281.6), (281.98, 285.15, None)], mix_end=281.6),
}
# where the subject is in each shot: (share of the shot, source x at the centre of the tall frame), then source y and zoom
FR = {1: ([930], 540, 1.0), 5: ([(0, 880), (1, 480)], 540, 1.0), 6: ([(0, 430), (.35, 910), (.65, 950), (1, 850)], 540, 1.0), 7: ([(0, 430), (1, 590)], 540, 1.0), 8: ([900], 540, 1.0), 9: ([960], 540, 1.0),
      10: ([(0, 960), (.5, 960), (.6, 920), (1, 900)], 540, 1.0), 11: ([950], 540, 1.0), 51: ([960], 540, 1.0), 52: ([(0, 500), (1, 700)], 540, 1.0),
      62: ([(0, 1010), (1, 960)], 540, 1.0), 63: ([960], 540, 1.0), 64: ([(0, 560), (.45, 860), (.4501, 860), (1, 880)], 540, 1.0), 65: ([(0, 960), (1, 920)], 480, 1.3), 66: ([(0, 420), (.35, 900), (1, 1080)], 540, 1.0), 67: ([960], 500, 1.12),
      68: ([(0, 960), (.4, 1000), (.55, 965), (1, 965)], 540, 1.0), 69: ([935], 500, 1.3), 70: ([(0, 880), (1, 980)], 540, 1.0), 71: ([(0, 910), (.3, 1080), (.65, 1110), (1, 985)], 540, 1.1), 72: ([960], 540, 1.0),
      93: ([(0, 500), (.12, 520), (.38, 1080), (.5, 1150), (.65, 1230), (1, 1240)], 540, 1.0), 94: ([(0, 1420), (.3, 1020), (1, 1000)], 540, 1.0), 95: ([(0, 1080), (1, 1230)], 540, 1.0), 96: ([(0, 960), (.35, 960), (.6, 1070), (.8, 1280), (1, 1390)], 540, 1.0),
      97: ([(0, 900), (.35, 1140), (.55, 1210), (.68, 985), (1, 950)], 560, 1.15), 98: ([870], 560, 1.1), 104: ([(0, 1400), (.04, 1370), (.15, 900), (1, 900)], 540, 1.0), 105: ([1010], 540, 1.0), 106: ([(0, 880), (1, 1090)], 540, 1.0), 107: ([1000], 540, 1.0), 108: ([(0, 1450), (.35, 1400), (.65, 1300), (1, 1230)], 540, 1.0), 109: ([(0, 1040), (1, 960)], 540, 1.0)}


def at(ks, u):
    if len(ks) == 1: return ks[0]
    for (a, x), (b, y) in zip(ks, ks[1:]):
        if u <= b: return lerp(x, y, ease(max(0, min(1, (u - a) / (b - a)))))
    return ks[-1][1]


def scene(c, n, t, si=0):
    sg = B.SHORTS[n]['segs'][si]
    if len(sg) > 2 and sg[2]: lt = t - sg[0]; c.save(); sg[2](c, t, lt / (sg[1] - sg[0]), lt); c.restore(); grain(c, t, .8); return 960, 540, 1.0
    i = E.picture(c, t); grain(c, t, .8); s = E.SH[i]; ks, fy, z = FR[i + 1]; return at(ks, (t - s['f0'] / 30) / ((s['f1'] - s['f0']) / 30)), fy, z


def words(): return [[w, max(a[1], a[2] - .42), a[2]] for q in E.SH for w, a in zip(q['nar'].split(), q['w'])]


def title(c, text, a):     # one sentence per line, small enough to stay above every face
    if not text or a <= 0: return
    ls = [x.strip() + '.' for x in text.rstrip('.').split('.')]; f = skia.Font(B.BLACK, 70); f.setSize(70 * min(1, 960 / max(f.measureText(x) for x in ls)))
    for i, x in enumerate(ls):
        X = 540 - f.measureText(x) / 2; Y = 188 + i * 66; c.drawString(x, X, Y + 5, f, B.blur(fill('#000000', int(160 * a)), 10)); c.drawString(x, X, Y, f, stroke(11, '#000000', int(230 * a))); c.drawString(x, X, Y, f, fill('#F2EEDF', int(255 * a)))
    c.drawRect(skia.Rect(480, 278, 600, 284), fill('#C9DB5C', int(255 * a)))


B.E = SimpleNamespace(V=0.0, hours_left=E.hours_left); B.scene = scene; B.words = words; B.draw_title = title


class Composer(B.Composer):
    def frame(self, lt, t, si=0):
        B.SHORTS[1]['on'] = self.n == 1; out = super().frame(lt, t, si); c = out.getCanvas()
        if self.n == 1 and si == 1:       # the tall 12-hour countdown
            a = ease(K(t, 31.3, .35)) * (1 - K(t, 33.6, .4))
            if a > 0:
                f = skia.Font(B.MONO, 190); left = B.S_fmt(12.0 - max(0, t - 31.3) / 3600); tw = f.measureText(left); pop = 1 + .22 * (1 - ease(K(t, 31.3, .3)))
                c.drawRect(skia.Rect(-60, 1040, 1140, 1200), B.blur(fill('#000000', int(150 * a)), 30)); c.save(); c.translate(540, 1110); c.scale(pop, pop); c.drawString(left, -tw / 2, 60, f, B.blur(fill('#FF4A3A', int(170 * a)), 18)); c.drawString(left, -tw / 2, 60, f, stroke(10, '#000000', int(170 * a))); c.drawString(left, -tw / 2, 60, f, fill('#F2EEDF', int(255 * a))); c.restore()
        brand.mark(c, 40, 40, 100, .5 * (1 - ease(K(lt, self.card_at - .1, .4))))     # the end card carries the same picture, large
        return out


B.Composer = Composer
_cap = B.draw_caption
def caption(c, lt, chs, y=1400):     # lower while the phone shows its warning
    _cap(c, lt, chs, 1510 if chs is not None and B.SHORTS[1].get('on') and 13.6 < lt < 16.05 else y)


B.draw_caption = caption


def audio(n, out, mix_p, bg_p, xf=.05):
    """Every piece starts exactly on the first frame of its picture; the previous one rings on for 50 ms under it."""
    import numpy as np, soundfile as sf
    (mix, sr), (bg, _) = sf.read(mix_p, always_2d=True), sf.read(bg_p, always_2d=True); fr = B.local_frames(n); N = len(fr); o = np.zeros((N * sr // 30, 2)); m = int(xf * sr); r = np.linspace(0, 1, m)[:, None]
    for k, sg in enumerate(B.SHORTS[n]['segs']):
        ix = [i for i, f in enumerate(fr) if f[1] == k]; a, b = ix[0] * sr // 30, (ix[-1] + 1) * sr // 30; src = bg if len(sg) > 2 else mix; s0 = int(round(fr[ix[0]][0] * sr)); L = b - a + (m if b < len(o) else 0)
        x = src[s0:s0 + L].copy(); x[:m] *= r
        if b < len(o): x[-m:] *= 1 - r
        o[a:a + L] += x
    fo = int(1.2 * sr); o[-fo:] *= np.linspace(1, 0, fo)[:, None] ** 1.5; g = .89 / np.abs(o).max(); sf.write(out, o * g, sr, subtype='PCM_16'); print('length %.3f gain %.2f' % (len(o) / sr, g))


def info():
    for n, sh in B.SHORTS.items():
        acc = 0.0; print(sh['file'])
        for sg in sh['segs']: d = sg[1] - sg[0]; sc = [i + 1 for i, s in enumerate(E.SH) if s['f1'] / 30 > sg[0] + .05 and s['f0'] / 30 < sg[1] - .05]; print(f'  {acc:5.2f}-{acc + d:5.2f}  episode {sg[0]:.2f}-{sg[1]:.2f}  #{sc[0]}-#{sc[-1]}', 'END CARD' if len(sg) > 2 else ' '.join(w[0] for w in words() if sg[0] <= w[1] and w[2] <= sg[1] + .05)); acc += d
        print('  total', round(acc, 2))


if __name__ == '__main__':
    a = sys.argv
    if a[1] == 'info': info()
    elif a[1] == 'stills': B.render_stills(int(a[2]), a[3], [float(x) for x in a[4].split(',')])
    elif a[1] == 'video': B.render_video(int(a[2]), a[3], *(int(x) for x in a[4:6]))
    else: audio(int(a[2]), a[3], a[4], a[5])
