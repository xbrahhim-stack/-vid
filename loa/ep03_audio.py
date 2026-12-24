"""Episode 03 soundtrack: the narration exactly as recorded, with effects and score kept underneath it.
python3 -m loa.ep03_audio <voice.wav> <out.wav>     (LOA_BG=<path> also writes the background alone)
Every effect sits on the frame where the picture shows it. No crackle beds: rain and water are smooth filtered noise."""
import sys
import numpy as np
from . import sound as S, ep02_audio as A
from .ep01_audio import seg, tone, static, footsteps, crowd
from .ep03_plan import load

SHOTS = load()[1]; A.D = D = SHOTS[-1]['f1'] / 30; SR = S.SR; T = S.T
from .ep02_audio import voice, curve, bp, nz, wind_bed, howl, whoosh, bangs, cracks, creak, steps, thud, click, breath, engine, ticks, pulse, swell, piano, finish
at = lambda n: SHOTS[n - 1]['f0'] / 30


def bed(seed, lo, hi, rate=.3, depth=.12):
    x = bp(nz(D, seed), lo, hi); t = np.arange(len(x)) / SR; return x / x.std() * .12 * (1 + depth * np.sin(t * rate + seed) + depth * np.sin(t * rate * 2.3))


def steps_curve(pts, ramp=.12):
    """Level per scene: pts = [(time, level), ...]; each level holds until the next time, with a short ramp."""
    q = [(0, pts[0][1])]
    for (a, x), (b, y) in zip(pts, pts[1:]): q += [(b - ramp / 2, x), (b + ramp / 2, y)]
    return curve(q + [(D + 1, pts[-1][1])])


def splash(d=.7, seed=1, lo=300, hi=5000): t = T(d); return bp(nz(d, seed), lo, hi) * (1 - np.exp(-t * 90)) * np.exp(-t * 6.5 / d * .7) * 1.6 + S.lowpass(nz(d, seed + 1), 300) * np.exp(-t * 9) * 1.2
def wade(a, b, rate, seed=0):
    out = np.zeros(int((b - a) * SR) + SR); t = .04; i = seed
    while t < b - a: S.place(out, splash(.42, i * 7 + 3, 350, 3200), t, .8 + .2 * (i % 2)); t += 1 / rate; i += 1
    return out
def clang(f=210, d=1.4, seed=3): t = T(d); return sum(np.sin(2 * np.pi * f * h * t + i) * np.exp(-t * (3 + 2.2 * i)) / (1 + i * .5) for i, h in enumerate((1, 2.76, 5.4, 8.9))) * .7 + S.lowpass(nz(d, seed), 1800) * np.exp(-t * 45) * 1.4
def iron(d=1.0, f=70, seed=2): return creak(d, f, seed) + clang(150, d, seed) * .12
def cloth(d=.4, seed=5): t = T(d); return bp(nz(d, seed), 500, 3800) * np.sin(np.pi * t / d) ** 1.4
def zipp(d=.5, seed=8): t = T(d); return bp(nz(d, seed), 1500, 7000) * (.55 + .45 * np.sin(2 * np.pi * (60 + 50 * t / d) * t)) * np.sin(np.pi * t / d) ** .6
def drop(f=900): t = T(.7); return np.sin(2 * np.pi * (f + 700 * np.exp(-t * 60)) * t) * np.exp(-t * 14) + .35 * np.concatenate([np.zeros(int(.16 * SR)), (np.sin(2 * np.pi * f * t) * np.exp(-t * 11))[:len(t) - int(.16 * SR)]])
def crash(d=3.0, seed=11):
    """Masonry and water: one deep body, a filtered roar and a few heavy falls; no crackle."""
    t = T(d); x = S.lowpass(nz(d, seed), 420) * np.exp(-t * 1.6) * 3 + bp(nz(d, seed + 1), 500, 3500) * np.exp(-t * 2.2) * .7 * (1 - np.exp(-t * 40)); S.place(x, bangs(1.0), 0, 1.3); [S.place(x, thud(70 + 9 * i, .4), .25 + .27 * i, .7) for i in range(int(min(7, (d - .8) / .27)))]; return x
def glass(d=.8, seed=9): t = T(d); return bp(nz(d, seed), 3000, 9500) * np.exp(-t * 9) * 1.2 + sum(np.sin(2 * np.pi * f * t) * np.exp(-t * (10 + i * 2)) for i, f in enumerate((3120, 4270, 5230))) * .16
def under(d): return S.lowpass(nz(d, 77), 210) * S.env(int(d * SR), .06, .2) * 2.6
def bubbles(d, n=9, seed=4):
    out = np.zeros(int(d * SR)); r = np.random.default_rng(seed)
    for i in range(n): m = r.uniform(.07, .14); t = T(m); f = r.uniform(260, 520); S.place(out, np.sin(2 * np.pi * np.cumsum(f * (1 + 2.2 * t / m)) / SR) * np.sin(np.pi * t / m), r.uniform(0, d - .2), .5)
    return out
def thunder(d=4.5, seed=6): t = T(d); return S.lowpass(S.lowpass(nz(d, seed), 160), 260) * 7 * (1 - np.exp(-t * 7)) * np.exp(-t * .9) * (.7 + .3 * np.sin(t * 7 + seed))
def alert(): return np.concatenate([np.concatenate([tone(.19, f, .005, .05), np.zeros(int(.05 * SR))]) for f in (880, 1100, 880)])
def rotors(seed=5):
    """One rotor for the whole episode at one constant speed: 12.5 blade beats a second with a turbine far behind."""
    t = np.arange(int(D * SR)) / SR; ph = (t * 12.5) % 1; b = np.exp(-ph * 7) * (1 - np.exp(-ph * 60)); x = S.lowpass(nz(D, seed), 420) * b * 5 + np.sin(2 * np.pi * 50 * t) * b * .8 + bp(nz(D, seed + 1), 300, 1500) * (.25 + b) * .5; return x / x.std() * .12


def build(vp, out):
    v = voice(vp); tr = []; add = lambda x, t, g, pan=0: tr.append((x, t, g, pan))
    # ---- beds. Rain: open air, behind glass, or gone; the picture decides
    rain = [(0, .8), (at(2), .16), (at(5), .75), (at(8), .2), (at(9), .5), (28.0, .15), (at(30), .8), (at(32), .16), (at(33), .12), (at(41), .05), (121.6, .5), (at(49), .75), (at(58), .9), (at(59), .55), (at(62), .95), (at(76), .8), (at(87), .7), (at(93), .85), (248.35, .05), (248.95, .8), (at(110), .45), (287.5, .16), (at(111), .06), (at(117), .02), (344.9, .1), (at(128), .16)]
    rk = steps_curve(rain); add(bed(3, 1400, 8000, .4) * rk, 0, .34, .1); add(bed(4, 500, 3000, .27) * np.sqrt(rk) * .8, 0, .24, -.15)
    water = [(0, .9), (at(2), .1), (at(5), .7), (at(8), .15), (at(9), .5), (at(11), .1), (at(23), .7), (at(27), .35), (at(28), .8), (at(29), .2), (at(30), .85), (at(32), .1), (at(35), .5), (at(36), .16), (at(41), .1), (at(43), .75), (at(45), .5), (at(49), .35), (at(51), .55), (at(53), .35), (at(56), .6), (at(57), .35), (at(66), .7), (at(67), .4), (at(77), .75), (at(78), .3), (at(88), .5), (at(95), .9), (248.35, .4), (248.95, .8), (at(109), .6), (at(111), .35), (at(121), .3), (at(125), .1), (at(126), .06), (344.9, .3), (at(128), .4)]
    add(bed(13, 90, 900, .6, .2) * steps_curve(water, .3), 0, .5); add(bed(14, 40, 180, .35, .2) * steps_curve(water, .6), 0, .4)
    wk = steps_curve([(0, .4), (at(2), .08), (at(5), .4), (at(8), .06), (at(9), .5), (28, .08), (121.6, .8), (at(50), .6), (at(59), .3), (at(60), .5), (at(65), 1), (at(74), .6), (at(75), .4), (at(83), .5), (at(85), .95), (at(87), .4), (at(96), .8), (248.35, .02), (248.95, .6), (at(109), .75), (at(110), .3), (at(111), .15), (at(119), .7), (316.35, .3), (at(121), .35), (330, .1), (at(125), 0), (at(126), .2), (at(128), .4)], .3)
    add(wind_bed(7, 90, 700, .37) * wk, 0, .5, 0); add(wind_bed(17, 350, 1800, .53) * wk ** 1.6, 0, .22, .25)
    for t0, d, f in ((122.2, 4, 460), (at(54), 1.6, 620), (at(65), 2.4, 520), (at(85), 3, 480), (283, 3, 430)): add(howl(d, f, int(t0)), t0, .09, .5 if int(t0) % 2 else -.5)
    add(seg(howl(1.6, 560, 9), 0, 0, .5, .5), at(54) + .3, .08, -.6)
    # ---- the rotor: far, near, gone, then steady to the last picture
    ro = curve([(0, 0), (131.1, 0), (131.6, .1), (136, .12), (136.6, 0), (199.2, 0), (200, .14), (203, .4), (206, .5), (210.8, .75), (213.5, .5), (216, .12), (217.5, 0), (289.7, 0), (292, .05), (294.8, .14), (298, .3), (304.6, .45), (309.1, .9), (309.3, .5), (310.6, .5), (310.8, .9), (314.8, .8), (318, .85), (320, .9), (323, .6), (329.9, .6), (330.1, .3), (334.4, .3), (334.6, .16), (336.5, .1), (337.6, 0), (340.4, 0), (340.75, .85), (344.85, .85), (345, .4), (348.2, .4), (348.3, .16), (355.3, .16), (357.4, 0), (360, 0)])
    add(rotors() * ro, 0, .75, .1); add(bp(rotors(8), 60, 200) * np.where((np.arange(int(D * SR)) / SR > 330) & (np.arange(int(D * SR)) / SR < 338), ro, 0), 0, .8)
    # ---- the boat: grows, arrives, dies far away
    bk = curve([(0, 0), (219.6, 0), (222, .12), (226, .4), (229, .6), (234.3, .9), (235.9, .8), (236.4, .2), (238, .1), (240, 0), (262.7, .25), (265.6, .04), (266.4, 0), (360, 0)]); e = engine(50, 62); add(e * bk[int(219 * SR):int(219 * SR) + len(e)], 219, .22, .35)
    # ---- score
    for a, b, root, g, rise in ((0, 4.2, 55, .15, .2), (4, 10, 55, .05, 0), (10, 30.4, 49, .12, .8), (33, 54.6, 46.25, .08, .4), (59.4, 88.8, 43.65, .11, .7), (90.4, 105.5, 41.2, .09, .5), (106.7, 115, 49, .13, .8), (121.5, 143, 43.65, .1, .3), (143, 160, 41.2, .06, 0), (160.6, 175, 46.25, .11, .7), (176.4, 191, 43.65, .1, .3), (193, 199, 38.9, .08, 0), (199.6, 210.8, 46.25, .09, .6), (210.8, 217, 38.9, .1, 0), (224, 234.3, 46.25, .09, .7), (237, 247.4, 41.2, .14, .9), (249.7, 265.5, 38.9, .1, .4), (270.2, 285, 43.65, .12, .7), (298, 309, 49, .09, .7), (310.7, 318.1, 49, .1, .8), (344.9, 348.2, 36.7, .16, .9)):
        add(seg(S.drone(b - a, root, rise=rise, seed=int(root)), 0, 0, min(1.2, (b - a) / 3), min(1.2, (b - a) / 3)), a, g)
    for a, b, bpm, f in ((14.5, 22, 112, 55), (35.6, 45.4, 116, 55), (63.8, 73.2, 126, 55), (77.5, 88.8, 128, 52), (94.6, 99, 92, 49), (111.3, 114.8, 132, 55), (153.7, 157.8, 96, 52), (162, 175, 108, 49), (201, 205.7, 116, 55), (224, 234.2, 108, 52), (251.9, 262.6, 116, 49), (273, 278, 104, 49), (294.8, 300.2, 104, 55), (310.7, 318.1, 116, 55)): add(seg(pulse(b - a, bpm, f), 0, 0, .5, .5), a, .16)
    for a, b, bpm in ((0.4, 4, 60), (30.8, 35.4, 76), (73.3, 74.6, 90), (150.6, 153.6, 60), (219.6, 223.8, 56), (267.2, 270, 66), (282, 286.8, 58), (300.3, 304.6, 92), (348.4, 355.2, 62)): add(seg(S.heartbeat(b - a, bpm), 0, 0, .2, .3), a, .3)
    for a, b, ch, br, g in ((71.2, 73.3, [87.3, 130.8, 174.6], .3, .07), (125.5, 131, [87.3, 130.8, 174.6, 207.7], .3, .08), (137.7, 143, [110, 130.8, 164.8], .2, .06), (207, 210.8, [146.8, 220, 293.7], .5, .08), (217.8, 219.4, [110, 130.8, 164.8], .1, .06), (226.3, 234.3, [146.8, 220, 293.7, 349.2], .6, .08), (262.8, 266.4, [98, 116.5, 146.8], .1, .06), (287.4, 298, [146.8, 220, 293.7], .4, .08), (309.2, 310.8, [174.6, 220, 261.6, 349.2], .5, .08), (318.2, 324, [130.8, 196, 261.6, 329.6, 392], 1.0, .16), (323, 333, [110, 164.8, 220, 261.6], .35, .09), (332.6, 335.2, [130.8, 164.8, 196, 261.6], .3, .08), (334.6, 341, [98, 146.8, 196, 220], .4, .08), (340.8, 344.7, [130.8, 196, 261.6, 329.6], .5, .09)): add(seg(swell(b - a, ch, br), 0, 0, min(1.5, (b - a) / 3), min(1.6, (b - a) / 3)), a, g)
    for i, f in enumerate((440, 392, 329.6, 349.2, 329.6, 261.6)): add(piano(f, 2.4), 323.6 + i * 1.45, .08, .15)
    for t0, g in ((.03, .5), (13.45, .4), (22.6, .5), (31.0, .3), (70.4, .3), (75.6, .4), (87.0, .4), (103.5, .5), (107.0, .6), (114.6, .3), (171.0, .4), (176.6, .5), (185.95, .4), (210.9, .4), (238.0, .8), (243.3, .5), (247.7, .6), (271.2, .4), (313.3, .3), (344.95, .7), (355.9, .5)): add(S.sub_hit(), t0, g)
    for t0 in (37.9, 38.8, 39.8, 41.2): add(thud(110, .3), t0, .3)
    # ---- effects on the frame of the action
    wn = lambda n, i=0: at(n) + i
    fx = [(thunder(), .5, .3), (cloth(.5), 4.9, .2), (drop(), 6.95, .35), (drop(820), 7.6, .22), (steps(8.2, 9.6, 2.1, False), 8.2, .22), (clang(170), 13.45, .5), (np.concatenate([tone(.2, 560)] * 3), 13.8, .06), (wade(14.6, 17.8, 5.0), 14.6, .3), (crowd(3.0, 41) * S.env(int(3.0 * SR), .5, .6), 14.7, .1), (alert(), 18.4, .14), (alert(), 19.6, .12), (bp(nz(.5, 3), 80, 260), 18.3, .3),
          (crash(3.0, 21), 22.55, .8), (thunder(3, 9), 22.2, .3), (whoosh(2.6, 6), 25.3, .4), (tone(.14, 1200), 28.3, .12), (ticks(4.4), 30.8, .2), (steps(35.7, 37.4, 4.4, False, 3), 35.7, .3), (cloth(.35, 6), 37.35, .2),
          (thud(300), 38.35, .3), (thud(420), 39.1, .3), (click(), 40.1, .35), (cloth(.4, 9), 41.2, .25), (zipp(.6), 41.8, .16), (click(), 43.0, .4), (click(), 43.5, .4), (np.sin(2 * np.pi * 100 * T(1.6)) * S.env(int(1.6 * SR), .1, .4), 43.6, .03), (static(.5), 45.7, .07), (tone(.8, 853) + tone(.8, 960), 46.6, .05), (tone(.8, 853) + tone(.8, 960), 47.6, .04), (thud(48, .5), 53.6, .5),
          (static(1.9), 56.8, .07), (S.power_down() * .4, 58.6, .15), (creak(1.0, 85, 7), 59.7, .28), (thud(400, .08), 62.1, .25), (thud(400, .08), 62.5, .25), (iron(1.4, 58, 4), 62.7, .18), (zipp(.4), 64.0, .12), (steps(64.2, 65.6, 4, False, 7), 64.2, .28), (thud(90, .4), 65.75, .5), (steps(66.5, 68.3, 4.6, False, 11), 66.5, .3),
          (glass(.6), 70.3, .25), (cracks(14, .4), 72.1, .15), (thud(150), 72.6, .3), (splash(.6, 31), 73.6, .4), (breath(), 73.95, .16), (clang(130), 75.35, .7), (glass(), 75.4, .5), (whoosh(1.4, 8), 75.5, .5), (wade(77.6, 79.1, 4.6, 5), 77.6, .3), (breath(.6, 31), 78.5, .16), (bubbles(2.2), 79.3, .2), (thud(110, .3), 81.9, .4), (breath(.9, 32), 82.4, .15), (creak(.7, 140), 83.0, .12),
          (cracks(17, .4), 84.6, .12), (cracks(18, .4), 86.0, .12), (clang(140), 87.0, .6), (S.power_down() * .6, 88.9, .22), (click(), 90.1, .35), (zipp(.5, 5), 93.0, .13), (click(), 93.9, .45), (breath(.6, 33), 94.0, .14), (steps(96.2, 98.2, 2.6, False, 20), 96.2, .28), (thud(85, .35), 98.6, .4), (thud(75, .4), 99.75, .5), (cracks(23, .4), 99.95, .1), (tone(1.0, 980, .2, .4) * .4, 101.0, .04), (breath(.7, 34), 101.3, .15),
          (crash(2.2, 31), 103.45, .45), (drop(760), 106.1, .3), (glass(1.0, 12), 106.95, .6), (whoosh(1.6, 13), 107.0, .7), (splash(1.4, 33), 107.05, .7), (whoosh(2.0, 14), 109.1, .4), (steps(111.35, 112.7, 5.2, False, 25), 111.35, .32), (iron(.5, 90, 5), 113.4, .3), (thud(260), 114.0, .35), (clang(320, .5), 115.0, .4), (clang(150, .8), 117.55, .6), (clang(140, .8), 119.0, .65), (clang(130, 1.0), 120.2, .8), (clang(110, 1.4), 121.6, .8), (whoosh(1.8, 15), 121.6, .7), (thud(90, .3), 124.0, .35), (thunder(4, 12), 128.0, .25),
          (splash(.9, 40), 130.2, .25), (bp(crowd(2.6, 71), 350, 1400) * S.env(int(2.6 * SR), .5, .8), 137.9, .12, .4), (tone(.12, 1040), 145.85, .16), (tone(.16, 1390), 145.98, .16), (iron(1.2, 62, 7), 158.4, .22), (breath(1.3, 35), 161.2, .2), (cloth(.4, 11), 163.6, .22), (click(), 164.5, .45), (iron(.8, 74, 8), 166.4, .24), (iron(1.4, 52, 9), 168.6, .4), (whoosh(1.6, 16), 168.2, .5), (splash(1.3, 45), 170.9, .7), (whoosh(1.4, 17), 170.0, .5),
          (clang(190, .5), 172.45, .3), (breath(.7, 36), 172.9, .15), (clang(170, .5), 173.85, .38), (creak(.7, 210, 3), 174.2, .2), (iron(1.6, 44, 10), 175.0, .45), (clang(260, .9), 176.65, .75), (splash(1.0, 47), 177.9, .5), (clang(120, .8), 178.75, .5), (thud(200, .3), 179.5, .4), (creak(.8, 150, 4), 181.4, .18), (splash(.4, 48), 182.9, .2), (breath(.8, 37), 183.4, .2), (iron(.8, 80, 12), 184.4, .3), (clang(100, 1.8), 185.95, .7), (crash(2.2, 41), 186.1, .4), (splash(1.4, 49), 187.2, .6),
          (cloth(.4, 13), 188.7, .2), (cloth(.4, 14), 189.4, .2), (breath(1.1, 38), 190.0, .16), (ticks(1.5, .25), 191.55, .2), (thud(330), 195.9, .22), (clang(520, .5), 196.7, .16), (bubbles(.6, 4, 9), 196.6, .12), (tone(.16, 700), 197.7, .12), (tone(.2, 520), 197.9, .12), (splash(.4, 50), 199.8, .25), (wade(201.1, 202.8, 4.4, 9), 201.1, .28), (thud(100, .3), 217.8, .45), (splash(.5, 51), 217.82, .3), (breath(.9, 39), 218.4, .2), (splash(.7, 52), 227.2, .3), (splash(.7, 53), 228.4, .3), (cloth(.5, 15), 231.6, .24), (cloth(.5, 16), 232.8, .24),
          (whoosh(1.4, 18), 235.7, .5, -.5), (crash(3.0, 51), 237.98, 1.1, -.2), (clang(90, 1.8), 238.0, .6), (glass(1.0, 15), 238.3, .4), (whoosh(3.0, 19), 240.6, .5), (howl(1.8, 700, 3), 243.0, .12), (thud(80, .4), 246.45, .5), (splash(.8, 55), 246.45, .5), (splash(2.0, 56), 247.6, 1.1), (crash(1.6, 61), 247.65, .6), (under(.95), 248.3, .7), (bubbles(.7, 6, 5), 248.35, .25), (splash(1.2, 57), 249.0, .5),
          (clang(480, .5), 249.85, .22), (clang(520, .4), 250.4, .16), (clang(460, .4), 250.85, .16), (splash(.5, 58), 251.75, .35), (cloth(.8, 17), 252.2, .22), (thud(170), 253.6, .3), (wade(254.5, 255.8, 2.2, 3), 254.5, .28), (breath(.7, 40), 255.0, .16), (wade(257.2, 259.4, 1.5, 6), 257.2, .32), (cloth(.4, 18), 259.8, .3), (wade(260.3, 261.1, 3, 8), 260.3, .32), (breath(.8, 41), 261.4, .2), (splash(.7, 59), 261.5, .35), (cloth(.4, 19), 264.6, .2), (click(), 265.9, .4), (thunder(4, 15), 271.15, .55), (clang(230, .5), 270.7, .16),
          (clang(260, .5), 273.4, .28), (creak(.3, 230, 5), 275.5, .3), (clang(270, .5), 275.6, .35), (clang(280, .5), 276.9, .35), (breath(.7, 42), 277.3, .16), (splash(1.0, 61), 277.2, .35), (bubbles(3.2, 16, 7), 278.4, .22), (thud(100, .4), 282.7, .4), (iron(1.6, 50, 13), 283.0, .22), (breath(1.0, 43), 283.9, .2), (breath(1.0, 44), 288.4, .15), (cloth(.3, 20), 298.2, .2), (splash(.3, 62), 298.7, .14), (click(), 299.55, .45), (cloth(.3, 21), 309.9, .18),
          (creak(1.8, 240, 6) + np.sin(2 * np.pi * 190 * T(1.8)) * .2, 310.8, .1), (clang(420, .5), 312.6, .2), (cloth(.3, 22), 313.1, .28), (cloth(.6, 23), 313.8, .28), (whoosh(1.5, 21), 314.9, .5), (click(), 316.6, .9), (clang(900, .2), 316.6, .16), (zipp(.35, 9), 317.0, .2), (creak(.35, 260, 9), 318.2, .3), (thud(130), 318.2, .35), (thud(140), 318.6, .4), (splash(1.2, 63), 319.0, .4), (creak(.4, 200, 8), 328.6, .1), (thud(130, .3), 329.0, .25),
          (breath(1.2, 45), 333.0, .2), (under(6.3), 334.5, .55), (bubbles(6, 22, 11), 334.7, .16), (iron(2.2, 40, 15), 337.6, .1), (thud(70, .4), 340.8, .5), (creak(.4, 120, 3), 340.85, .15), (steps(341.25, 342.6, 3.7, False, 30), 341.25, .3), (steps(342.62, 343.2, 3.7, False, 33), 342.62, .3), (cloth(.45, 24), 343.65, .3), (cloth(.35, 25), 344.1, .26), (whoosh(3.4, 23), 345.0, .45), (click(), 352.96, .3), (steps(355.4, 357.0, 2.4, False, 40), 355.4, .3)]
    for q in fx: add(*q)
    for i in range(9): fx and add(S.lowpass(thud(60, .3), 400), 90.75 + i * .24, .34)            # the floors go dark one after another
    for i, f in enumerate((1318, 1760)): add(tone(1.0, f, .003, .8), 353.95 + i * .1, .07)       # the bell
    for a, b in ((283.0, 286.5),): add(seg(wind_bed(41, 200, 900, .8)[:int((b - a) * SR)], 0, 0, .5, .5), a, .2)
    for i, x in enumerate(tr): assert np.isfinite(x[0]).all(), i
    # true silence where the plan asks for it, and the closing fade
    sil = curve([(0, 1), (58.65, 1), (58.75, .15), (59.3, .15), (59.45, 1), (356.7, 1), (D - .02, 0), (D + 1, 0)]); N = len(sil); R = []
    for x, t0, g, p in tr: i = int(t0 * SR); x = x[:max(0, N - i)]; R.append((x * sil[i:i + len(x)], t0, g, p))
    return S.mix_ducked(out, R, v, 0.0, D, under_db=-20.0, idle_db=-10.0)


if __name__ == '__main__':
    if sys.argv[1] == 'finish': finish(*sys.argv[2:7])
    else: build(sys.argv[1], sys.argv[2])
