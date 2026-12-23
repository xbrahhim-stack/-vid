"""Full-episode soundtrack: opening (reused) + per-scene effects + evolving score, voice on top."""
import sys
import numpy as np
from . import sound as S
from .ep01_open_audio import load_voice
from .ep01 import V, DUR, Q, SHOTS
from .ep01_open import DUR as OPEN_DUR

SR = S.SR


def seg(x, a, b, fi=1.0, fo=1.0):
    n = len(x); e = np.ones(n); i = int(fi * SR); o = int(fo * SR)
    e[:i] *= np.linspace(0, 1, min(i, n)) if i else 1; e[-o:] *= np.linspace(1, 0, min(o, n)) if o else 1; return x * e


def tone(d, f, a=.01, r=.3):
    t = S.T(d); return np.sin(2 * np.pi * f * t) * S.env(len(t), a, min(r, d * .6))


def knock():
    n = int(.12 * SR); t = np.arange(n) / SR; return (S.lowpass(S.noise(n, 3), 900) * 3 + np.sin(2 * np.pi * 110 * t)) * np.exp(-t * 45)


def drip():
    t = S.T(.15); return np.sin(2 * np.pi * (1400 - 4000 * t) * t) * np.exp(-t * 40)


def water(d):
    return S.lowpass(S.highpass(S.noise(int(d * SR), 11), 600), 5000) * .5


def static(d):
    x = S.highpass(S.noise(int(d * SR), 13), 1500); crack = (np.random.default_rng(4).random(len(x)) > .9995) * 6.0; return x * .4 + S.lowpass(crack, 3000)


def siren(d, f0=700):
    t = S.T(d); f = f0 + 250 * np.sin(2 * np.pi * .35 * t); return np.sin(2 * np.pi * np.cumsum(f) / SR) * .5


def rotor(d):
    t = S.T(d); return S.lowpass(S.noise(len(t), 17), 300) * (.6 + .4 * np.sign(np.sin(2 * np.pi * 14 * t))) * 1.5


def crowd(d, seed=21):
    x = S.lowpass(S.highpass(S.noise(int(d * SR), seed), 200), 1500); m = S.lowpass(np.abs(S.noise(len(x), seed + 1)), 3); return x * (.6 + m)


def footsteps(d, rate=1.8, seed=0):
    out = np.zeros(int(d * SR)); k = S.lowpass(S.noise(int(.08 * SR), seed), 700) * np.exp(-np.arange(int(.08 * SR)) / SR * 50)
    t = 0.1
    while t < d - .1: S.place(out, k, t, .8); t += 1 / rate
    return out


def pad(d, chord, seed=3, bright=.0):
    t = S.T(d); x = np.zeros(len(t))
    for i, f in enumerate(chord):
        for det in (-.6, .6): x += np.sin(2 * np.pi * (f + det) * t + i) * (1 / len(chord))
    x += bright * S.lowpass(S.noise(len(t), seed), 2000) * .1
    return S.lowpass(x, 1800)


def build(voice_path, out):
    d = DUR; v = load_voice(voice_path)[:int(317.05 * SR)]
    tracks = []
    # opening: reuse the approved test mix's ingredients for 0..34
    amb = S.city_ambience(OPEN_DUR); cut = int(3.0 * SR); amb[cut:] *= np.linspace(1, .25, len(amb) - cut) ** 2
    tracks += [(amb, 0, .18, 0), (S.wind(d), 0, .05, .2), (S.horn(.5, 420), .6, .05, -.5), (S.horn(.5, 380), 1.9, .05, .6), (S.power_down(), 2.95, .5, 0),
               (S.error_beep(), V + 5.0, .18, .1), (S.error_beep(), V + 6.6, .18, .1), (S.heartbeat(4.0), 26.0, .25, 0), (S.sub_hit(), V + 25.4, .5, 0)]
    dr = S.drone(31, 55); dr[:int(2 * SR)] *= np.linspace(0, 1, int(2 * SR)); f = np.ones(len(dr)); a, b = int(22.6 * SR), int(24.8 * SR); f[a:b] = np.linspace(1, .05, b - a); f[b:] = .05
    tracks.append((dr * f, 3.4, .11, 0))
    at = lambda vt: V + vt + Q
    # ---- score, section by section (root, gain)
    score = [(28.0, 105.3, 55.0, .09, 0), (105.3, 188.8, 49.0, .10, .3), (188.8, 270.6, 46.25, .11, .6)]
    for a_, b_, root, g, rise in score:
        x = seg(S.drone(b_ - a_ + 1, root, rise=rise, seed=int(root)), 0, 0, 2.0, 1.5); tracks.append((x, at(a_), g, 0))
    # tension pulse during the knock / decision / fallen man
    for a_, b_ in ((127.7, 135.7), (210.6, 219.8), (252.4, 265.5)): tracks.append((seg(S.heartbeat(b_ - a_, 70), 0, 0, .5, .8), at(a_), .2, 0))
    # warm resolve: shelter, then the open ending
    tracks.append((seg(pad(301.3 - 270.6, [196.0, 246.9, 293.7, 392.0]), 0, 0, 3.0, 2.0), at(270.6), .07, 0))
    tracks.append((seg(pad(d - at(301.3), [174.6, 220.0, 261.6, 349.2], bright=.5), 0, 0, 2.0, 2.5), at(301.3), .08, 0))
    tracks.append((seg(S.drone(d - at(301.3), 43.65, rise=.4, seed=9), 0, 0, 3.0, 2.5), at(301.3), .09, 0))
    tracks += [(S.sub_hit(), at(105.3), .45, 0), (S.sub_hit(), at(188.8), .5, 0), (S.sub_hit(), at(298.2) + .9, .45, 0), (S.sub_hit(), at(314.2), .4, 0)]
    # ---- effects
    fx = [(tone(.25, 440) * .5, at(31.6)), (tone(.25, 440) * .5, at(32.4)), (tone(.6, 330) * .5, at(33.3)),
          (static(3.6), at(38.8)), (static(2.2), at(42.3)),
          (water(2.4), at(51.2)), (water(4.5), at(54.6)), (footsteps(2.5, 2.0), at(59.3)), (crowd(10.0), at(61.8)), (crowd(4.5, 30), at(70.9)), (crowd(1.4, 31) * 2, at(75.0)),
          (footsteps(2.7, 1.8, 2), at(76.4)), (S.wind(9.0), at(91.4)), (siren(4.8), at(98.0)), (S.horn(.8, 360), at(96.5)), (S.horn(.6, 400), at(99.0)),
          ]
    for i in range(5): fx.append((drip(), at(108.4) + .3 + i * .8))
    for i in range(2): fx.append((drip(), at(110.7) + .5 + i * 1.6))
    for i in range(3): fx.append((water(.25) * .4, at(118.4) + .3 + i * .9))
    for k in range(3):
        for i in range(3): fx.append((knock(), at(127.7) + k * 1.0 + i * .16))
    fx += [(footsteps(1.3, 1.4, 4), at(132.6)), (rotor(4.0), at(170.6)), (siren(6.4, 650), at(174.5)), (siren(6.4, 820) * .7, at(175.2)),
           (S.power_down() * .4, at(161.6)), (static(5.8) * .2, at(161.6)),
           (crowd(5.0, 40) * .6, at(196.4)), (footsteps(5.0, 2.2, 5), at(196.4)), (footsteps(1.8, 2.0, 6), at(233.3)), (knock() * .6, at(232.4)),
           (S.wind(16.0), at(235.1)), (footsteps(2.0, 2.0, 7), at(246.3)), (footsteps(1.8, 2.4, 8), at(263.8)), (footsteps(5.0, 1.6, 9), at(267.6)),
           (crowd(8.0, 50) * .5, at(272.5)), (crowd(10.0, 51) * .3, at(281.4))]
    # loudspeaker announcement (tone pattern) and generator hum
    for i, f_ in enumerate((660, 880, 660)): fx.append((tone(.35, f_), at(191.6) + .3 + i * .45))
    t_ = S.T(8.0); fx.append((np.sin(2 * np.pi * 60 * t_) * .3 + S.lowpass(S.noise(len(t_), 60), 200), at(272.5)))
    for x, t0 in fx: tracks.append((x, t0, .14, 0))
    tracks.append((v, V, 1.0, 0))
    S.mix_to_wav(out, tracks, d)


if __name__ == '__main__':
    build(sys.argv[1], sys.argv[2])
