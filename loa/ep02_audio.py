"""Episode 02 soundtrack: the narration exactly as recorded, with effects and score kept underneath it.
python3 -m loa.ep02_audio <voice.wav> <out.wav>     (LOA_BG=<path> also writes the background alone)"""
import sys, wave
import numpy as np
from scipy.signal import resample_poly, butter, sosfilt
from . import sound as S
from .ep01_audio import seg, tone, static, water, footsteps, pad, crowd
from .ep02_plan import END_AUDIO
from .ep02 import SHOTS

SR = S.SR; D = END_AUDIO; T = S.T
bp = lambda x, a, b: sosfilt(butter(2, [a, b], 'band', fs=SR, output='sos'), x)
nz = lambda d, s: S.noise(int(d * SR), s)


def voice(path):
    w = wave.open(path); r = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768
    return resample_poly(x, SR // r, 1)        # sample-rate conversion only


def curve(pts):   # piecewise-linear automation over the episode
    t = np.arange(int(D * SR)) / SR; return np.interp(t, [p[0] for p in pts], [p[1] for p in pts])


def wind_bed(seed, lo, hi, rate):
    x = bp(nz(D, seed), lo, hi); t = np.arange(len(x)) / SR; m = .62 + .25 * np.sin(t * rate) + .2 * np.sin(t * rate * 2.7 + seed); return x / np.abs(x).max() * np.clip(m, .1, 1.2)


def howl(d, f0=420, seed=5):
    t = T(d); f = f0 * (1 + .22 * np.sin(t * 1.1 + seed) + .1 * np.sin(t * 2.9)); x = np.sin(2 * np.pi * np.cumsum(f) / SR) * .5 + bp(nz(d, seed), f0 * .7, f0 * 1.6) * 1.5
    return x * S.env(len(t), .8, min(1.2, d * .4)) * (.7 + .3 * np.sin(t * 1.7))


def whoosh(d=1.6, seed=1): t = T(d); x = bp(nz(d, seed), 200, 2600); return x * np.sin(np.pi * t / d) ** 2 * 2


def bangs(g=1.0): t = T(1.1); return g * (np.sin(2 * np.pi * (58 * np.exp(-t * 2) + 30) * t) * np.exp(-t * 6) * 1.6 + S.lowpass(nz(1.1, 8), 700) * np.exp(-t * 16) * 2.4 + S.lowpass(nz(1.1, 9), 2600) * np.exp(-t * 45))


def cracks(seed=3, d=.9):
    r = np.random.default_rng(seed); x = np.zeros(int(d * SR))
    for i in range(9): n = int(.03 * SR); S.place(x, S.noise(n, seed + i) * np.exp(-np.arange(n) / SR * 160), (i ** 1.5) * .018 + r.uniform(0, .02), r.uniform(.5, 1.3))
    t = T(d); return x + np.sin(2 * np.pi * 85 * t) * np.exp(-t * 9) * .8


def creak(d=1.2, f=130, seed=2):
    t = T(d); ph = np.cumsum(f * (1 + .5 * np.sin(t * 4 + seed)) / SR); x = ((ph % 1) < .12).astype(float) - .12; return bp(x, 250, 1800) * S.env(len(t), .15, .3) * 3


def fire_bed(d, seed=4):   # a low soft flame; about one muffled pop every two seconds
    r = np.random.default_rng(seed); n = int(d * SR); x = S.lowpass(S.noise(n, seed), 240) * .5; pops = np.zeros(n); q = r.integers(0, n, int(d * .5)); pops[q] = r.uniform(.5, 1.1, len(q)); m = int(.05 * SR); k = S.lowpass(S.noise(m, 6), 900) * np.exp(-np.arange(m) / SR * 110)
    return x + np.convolve(pops, k)[:n]


def snowstep(seed=0): n = int(.26 * SR); t = np.arange(n) / SR; return bp(S.noise(n, seed), 500, 4200) * np.exp(-((t - .08) / .07) ** 2) * 1.5


def steps(a, b, rate, snow=True, seed=0):
    out = np.zeros(int((b - a) * SR) + SR); t = 0.05; i = seed
    while t < b - a: S.place(out, snowstep(i) if snow else S.lowpass(nz(.09, i), 600) * np.exp(-T(.09) * 45) * 1.6, t, 1.0); t += 1 / rate; i += 1
    return out


def thud(f=90, d=.25): t = T(d); return np.sin(2 * np.pi * f * t) * np.exp(-t * 22) + S.lowpass(S.noise(len(t), 12), 1500) * np.exp(-t * 60)


def click(): return tone(.03, 2200, .001, .02) + nz(.03, 3) * .3 * np.exp(-T(.03) * 200)


def door(d=.9): return creak(d, 95, 7) * 1.2 + np.concatenate([np.zeros(int((d - .2) * SR)), np.zeros(int(.2 * SR))])[:len(T(d))]


def breath(d=.9, seed=30): t = T(d); return bp(nz(d, seed), 700, 3500) * np.sin(np.pi * t / d) ** 1.5


def engine(d, f=46, seed=33):
    t = T(d); x = sum(((f * h * t + .02 * np.sin(t * 9)) % 1 * 2 - 1) / h for h in (1, 2, 3)); x = S.lowpass(x, 260) + S.lowpass(S.noise(len(t), seed), 180) * 1.3; return x * (.8 + .2 * np.sin(2 * np.pi * 11 * t))


def alarm(n=5): return np.concatenate([np.concatenate([tone(.16, 950), tone(.16, 760), np.zeros(int(.1 * SR))]) for _ in range(n)])


def ticks(d, per=1.0): out = np.zeros(int(d * SR)); [S.place(out, tone(.05, 1500, .001, .04) * .8 + thud(400, .05), k) for k in np.arange(0, d - .06, per)]; return out


def pulse(d, bpm=104, f=55):   # low ticking ostinato for the busy scenes
    out = np.zeros(int(d * SR)); b = 60 / bpm / 2
    for i, k in enumerate(np.arange(0, d - .3, b)): t = T(.28); S.place(out, np.sin(2 * np.pi * f * (1 if i % 8 < 6 else 1.189) * t) * np.exp(-t * 15), k, 1.0 if i % 4 == 0 else .6)
    return out


def swell(d, chord, bright=.4):   # string-like pad that grows
    t = T(d); x = np.zeros(len(t))
    for i, f in enumerate(chord):
        for det in (-.7, 0, .8): x += ((f + det) * t * (1 + .0006 * np.sin(t * 5 + i)) % 1 * 2 - 1) / len(chord) / 3
    return S.lowpass(S.lowpass(x, 700 + 900 * bright), 2600) * 1.6


def piano(f, d=3.0): t = T(d); return sum(np.sin(2 * np.pi * f * h * t) * np.exp(-t * (1.1 + h * .7)) / h ** 1.5 for h in (1, 2, 3, 4)) * S.env(len(t), .004, .3)


def build(vp, out):
    v = voice(vp); tr = []; add = lambda x, t, g, pan=0: tr.append((x, t, g, pan))
    # ---- wind: always there, its strength follows the picture (outside loud, inside muffled)
    out_k = curve([(0, .55), (3.4, .5), (3.5, .25), (6.2, .25), (6.3, .6), (17, .75), (17.4, .18), (36, .3), (36.4, .8), (41.4, .9), (41.7, .12), (65.3, .15), (65.7, .8), (84, 1), (92.4, 1), (92.6, .15), (113, .12), (113.3, .7), (118.3, .7), (118.5, .1), (127.3, .1), (129.4, 1), (130.6, 1), (130.8, .4), (140.4, .45), (140.7, 1), (145, 1), (145.2, .4), (160.4, .45), (160.7, 1), (168.9, 1), (169.1, .32),
                   (190, .3), (190.1, .6), (192.9, .6), (193.1, .3), (203.2, .3), (203.5, .7), (205.2, .7), (205.6, .3), (245, .25), (245.4, .12), (277.9, .15), (278.2, .5), (282, .4), (282.3, .15), (290.6, .2), (302.9, .3), (303.2, .9), (322, 1), (330, .8), (338, .5), (343, .5), (345.6, .15), (347, .3), (354, .25), (358, .12), (385, .08)])
    add(wind_bed(7, 90, 700, .37) * out_k, 0, .55, 0); add(wind_bed(17, 350, 1800, .53) * out_k ** 1.6, 0, .28, .25); add(wind_bed(27, 60, 260, .21) * curve([(0, .5), (127, .4), (130, 1), (245, .9), (300, .8), (345, .5), (356, .15), (385, .1)]), 0, .4, -.2)
    for t0, d, f in ((9.4, 4, 420), (68, 4, 380), (80.6, 4, 520), (129.4, 5, 460), (137.1, 4, 620), (163.6, 4, 480), (203.4, 3, 360), (295, 4, 560), (309, 4, 430), (326, 3, 390)): add(howl(d, f, int(t0)), t0, .1, .3 if int(t0) % 2 else -.3)
    for t0 in (81.4, 84.2, 129.3, 142.2, 165.5, 303.0): add(whoosh(1.8, int(t0)), t0, .35)
    # ---- fire, while it burns
    fk = np.zeros(int(D * SR))      # heard only while the fire itself is in the picture
    for a, b, g in ((42.6, 45.4, .4), (95.4, 99.7, .8), (174.4, 182.0, .7), (217.2, 221.1, .35), (230.7, 233.2, .6), (239.3, 244.8, .9)): e = np.arange(len(fk)) / SR; fk += g * np.clip((e - a + .3) / .6, 0, 1) * np.clip((b + .3 - e) / .6, 0, 1)
    add(fire_bed(D) * fk, 0, .22, -.35)
    # ---- score
    for a, b, root, g, rise in ((0, 42, 55, .13, .6), (43, 95, 49, .09, .3), (95, 128, 46.25, .08, .2), (128, 171, 43.65, .13, .8), (171, 205, 41.2, .1, .3), (205, 245, 38.9, .12, .7), (245, 270, 36.7, .06, 0), (270, 303, 41.2, .11, .9), (303, 346, 43.65, .1, .8)):
        add(seg(S.drone(b - a, root, rise=rise, seed=int(root)), 0, 0, 1.5, 1.5), a, g)
    for a, b, bpm, f in ((42.6, 61, 112, 55), (63.6, 92.4, 120, 55), (145.8, 169.5, 116, 52), (217.2, 227.4, 112, 49), (287.3, 303, 132, 55), (308, 329, 120, 58)): add(seg(pulse(b - a, bpm, f), 0, 0, .6, .6), a, .16)
    for a, b, bpm in ((33.4, 41, 74), (148.8, 153.5, 92), (235, 239.4, 66), (265.8, 278, 70), (323.4, 329, 104), (338, 344.8, 58)): add(seg(S.heartbeat(b - a, bpm), 0, 0, .3, .4), a, .3)
    add(seg(swell(4.5, [220, 277, 330], .2), 0, 0, 1.4, 1.6), 189.6, .06)                                   # a moment of hope on the radio
    add(seg(swell(14, [146.8, 220, 293.7, 349.2], .5), 0, 0, 5, 2), 314.6, .07); add(seg(swell(7, [174.6, 261.6, 349.2, 440], .8), 0, 0, 2, 3), 327.2, .09)
    add(seg(swell(10.5, [130.8, 196, 261.6, 329.6, 392], .9), 0, 0, 2.5, 2.5), 346.4, .12); add(seg(swell(18, [174.6, 220, 261.6, 349.2], .2), 0, 0, 3, 3), 357, .055)
    for i, f in enumerate((440, 392, 349.2, 329.6, 293.7, 329.6)): add(piano(f), 361.2 + i * 1.75, .09, .15)
    add(seg(S.drone(11, 43.65, rise=.6, seed=9), 0, 0, 2, 2), 373.8, .08); add(S.sub_hit(), 381.9, .5)
    for t0, g in ((.05, .4), (3.3, .2), (37.35, .6), (41.65, .5), (127.45, .5), (171.4, .5), (205.4, .5), (245.2, .45), (290.8, .45), (354.9, .45)): add(S.sub_hit(), t0, g)
    # ---- effects, on the frame of the action
    fx = [(cracks(5), 11.9, .3), (creak(1.4), 4.2, .1), (steps(20.2, 21.7, 1.9, False), 20.2, .25), (tone(.4, 440) * .5, 20.4, .12), (tone(.4, 440) * .5, 21.2, .12), (tone(.5, 330) * .5, 22.1, .12), (tone(.12, 700), 19.05, .12), (alarm(5), 26.75, .13), (whoosh(1.4, 3), 29.2, .15), (ticks(4), 37.6, .22),
          (thud(120), 41.87, .6), (steps(42.6, 44.8, 4.2, False, 3), 42.6, .3), (thud(300), 47.55, .35), (thud(300), 48.25, .35), (bp(nz(.35, 4), 1500, 7000) * np.exp(-T(.35) * 9), 49.7, .16), (thud(200), 52.5, .35), (creak(.7, 170), 55.35, .22),
          (creak(1.0, 85, 7), 65.35, .3), (breath(), 68.0, .16), (steps(67, 69.3, 1.9, True, 1), 67, .32), (steps(71.5, 73.6, 2.1, True, 9), 71.5, .34), (whoosh(1.2, 8), 82.0, .6), (thud(70, .4), 85.95, .5), (thud(80, .3), 88.7, .3), (steps(90.1, 92.2, 4.0, True, 20), 90.1, .34), (bangs(.8), 92.5, .45), (breath(1.0, 31), 93.75, .16)]
    for i in range(3): fx += [(creak(.3, 260, i), 58.0 + i * .95, .14), (thud(160), 58.86 + i * .95, .3), (thud(230, .3), (74.4, 75.6, 76.45)[i], .4), (thud(200, .3), 85.75 + i * .08, .25)]
    for i in range(6): fx.append((thud(210 + 20 * (i % 3), .22), 95.9 + i * .625, .25))
    for i in range(3): fx.append((water(.95) * S.env(int(.95 * SR), .05, .1), 99.8 + i * 1.05, .16))
    fx += [(water(1.0) * (np.sin(T(1.0) * 40) > -.2), 102.9, .1), (cracks(11, .5), 104.0, .12), (click(), 105.5, .3), (static(3.0), 105.6, .055), (static(3.2), 108.4, .06), (tone(.5, 900) * .3, 111.0, .06), (static(8.0), 113.0, .016), (static(.7), 120.7, .07), (creak(1.6, 70), 114.9, .1), (thud(100, .4), 116.5, .3),
           (bangs(1.0), 129.6, .7), (creak(2.0, 80, 4), 130.8, .25), (thud(420), 131.95, .3), (bangs(.3), 133.5, .3), (cracks(21, .4), 134.9, .25), (bangs(.3), 136.1, .3), (bangs(1.3), 145.85, 1.0), (steps(149.8, 152, 1.1, False, 5), 149.8, .25), (creak(1.0, 90, 5), 150.8, .14), (bangs(.6), 152.45, .5), (bangs(1.4), 153.75, 1.0),
           (bangs(.7), 169.05, .45), (breath(1.1, 32), 169.7, .16), (cracks(13, .6), 172.6, .1), (thud(160, .4), 177.95, .45), (whoosh(.8, 6), 178.0, .18), (thud(330), 182.2, .3), (tone(.1, 1300, .002, .08), 184.45, .16), (click(), 186.6, .3), (static(2.0), 186.7, .06), (static(6), 189.6, .014), (static(1.6), 195.4, .06), (thud(140), 198.55, .6), (thud(140), 199.1, .6), (tone(.12, 500), 201.0, .1),
           (cracks(41, 1.2), 208.6, .5), (cracks(43, 1.2), 210.85, .9), (creak(2.4, 60, 9), 213.0, .35), (cracks(47, 1.2), 216.45, .8), (steps(217.8, 219, 4, False, 9), 217.8, .3), (thud(60, .5), 218.7, .7), (creak(.9, 150), 223.0, .2), (creak(1.8, 65, 3), 220.0, .22), (whoosh(1.0, 14), 228.8, .08), (steps(230.8, 232.4, 4, False, 15), 230.8, .28), (thud(150, .4), 240.7, .4), (whoosh(1.0, 6), 241.8, .16),
           (breath(.7, 33), 246.9, .25), (breath(1.3, 34), 252.6, .16), (bp(nz(.5, 21), 800, 5000) * np.sin(np.pi * T(.5) / .5), 255.2, .12), (bp(nz(.5, 22), 800, 5000) * np.sin(np.pi * T(.5) / .5), 256.4, .12), (bp(nz(.5, 23), 800, 5000) * np.sin(np.pi * T(.5) / .5), 257.4, .12), (click(), 260.6, .3), (click(), 261.2, .3), (S.power_down() * .4, 264.3, .12),
           (steps(273.5, 275.2, 1.3, False, 8), 273.5, .2), (bp(nz(1.6, 24), 900, 5000) * np.abs(np.sin(T(1.6) * 8)), 275.6, .13), (thud(200), 287.7, .3), (steps(288.4, 290.6, 4, False, 17), 288.4, .3), (creak(.5, 100, 2), 290.7, .25), (thud(55, .5), 290.95, .8), (steps(292.5, 294.5, 4.6, False, 19), 292.5, .32), (breath(1.0, 35), 301.5, .18), (creak(.8, 70, 6), 302.9, .35), (thud(50, .6), 303.2, .7), (bp(nz(1.0, 26), 700, 4000) * np.sin(np.pi * T(1.0)), 306.8, .12),
           (steps(308.1, 310.1, 1.35, True, 40), 308.1, .4), (click(), 310.9, .35), (breath(.5, 36), 313.9, .14), (creak(.6, 120, 8), 331.5, .2), (thud(90, .4), 332.0, .35), (steps(334.6, 338, 3.2, True, 50), 334.6, .16), (snowstep(60), 339.1, .5), (snowstep(61), 340.85, .5), (thud(55, .6), 345.35, .8), (breath(.5, 37), 344.1, .18), (bp(nz(.8, 28), 600, 3500) * np.sin(np.pi * T(.8) / .8), 348.7, .14), (ticks(2.4, .62), 370.8, .25)]
    for a in (298.55, 299.9, 301.0): fx += [(bangs(.6), a, .5), (creak(.6, 75, int(a)), a + .05, .28)]
    for a in np.arange(160.9, 168, .87): fx.append((bp(nz(.4, int(a * 10)), 700, 4500) * np.exp(-T(.4) * 7), a, .2))
    for x, t0, g in fx: add(x, t0, g)
    # the rescue vehicle: far, gone, closer, there
    ek = curve([(0, 0), (266.5, 0), (269, .16), (271, .22), (272.3, 0), (282.4, 0), (284, .25), (287, .45), (290.5, .3), (302, .25), (314, .35), (318, .9), (320, .9), (323.4, .6), (324.5, .3), (343, .28), (346, .05), (347, .25), (354, .22), (356, 0), (361, 0), (361.5, .14), (369, .12), (370, 0), (385, 0)])
    e = engine(D - 260); add(e * ek[int(260 * SR):int(260 * SR) + len(e)], 260, .3, .3)
    sh = bp(crowd(1.6, 71), 350, 1400); add(sh * np.abs(np.sin(T(1.6) * 4)), 332.9, .12, .3); add(sh * np.abs(np.sin(T(1.6) * 5)), 335.0, .09, .3)
    for i, x in enumerate(tr): assert np.isfinite(x[0]).all(), i
    fo = curve([(0, 1), (383.6, 1), (384.95, 0), (385.04, 0)])
    tr = [(x * fo[int(t0 * SR):int(t0 * SR) + len(x)] if int(t0 * SR) + len(x) <= len(fo) else x[:len(fo) - int(t0 * SR)] * fo[int(t0 * SR):], t0, g, p) for x, t0, g, p in tr]
    return S.mix_ducked(out, tr, v, 0.0, D, under_db=-20.0, idle_db=-10.0)


def rd(p): w = wave.open(p); return np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2).astype(float) / 32768


def wr(p, x):
    with wave.open(p, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())


def finish(vp, mix_p, bg_p, out, bg_out, ceil=.30, gain=1.0):
    """Rebuild the mix from the untouched narration plus a peak-limited background, with one constant gain for everything."""
    from scipy.ndimage import maximum_filter1d, uniform_filter1d
    v = voice(vp); m, b = rd(mix_p), rd(bg_p); d = (m - b).mean(1)[:len(v)]; k = (d @ v) / (v @ v); b = b / k      # undo the common scale
    pk = maximum_filter1d(np.abs(b).max(1), int(.02 * SR)); g = uniform_filter1d(np.minimum(1, ceil / np.maximum(pk, 1e-6)), int(.01 * SR)); b = b * g[:, None]
    x = b.copy(); x[:len(v)] += v[:, None]; q = min(gain, .89 / np.abs(x).max()); print('constant gain %.3f, voice peak %.3f' % (q, np.abs(v).max())); wr(out, x * q); wr(bg_out, b * q)


if __name__ == '__main__':
    if sys.argv[1] == 'finish': finish(*sys.argv[2:7])
    else: build(sys.argv[1], sys.argv[2])
