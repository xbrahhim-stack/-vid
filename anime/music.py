"""Original trailer score (A minor, 80 bpm): piano + strings + bass, a taiko build, a title hit. Music only, no effects."""
import paths as PA
import sys, math, wave
import numpy as np
from scipy.signal import fftconvolve, lfilter

SR = 48000; DUR = 60.0; N = int(DUR * SR)
BEAT = .75; BAR = 4 * BEAT
L = np.zeros(N); R = np.zeros(N)
rng = np.random.default_rng(7)

def hz(m): return 440.0 * 2 ** ((m - 69) / 12)
def lp(x, f): a = math.exp(-2 * math.pi * f / SR); return lfilter([1 - a], [1, -a], x)
def add(sig, at, g=1.0, pan=0.0):
    i = int(at * SR); n = min(len(sig), N - i)
    if n <= 0 or i < 0: return
    L[i:i + n] += sig[:n] * g * (1 - pan) * .5 * 2 ** .5; R[i:i + n] += sig[:n] * g * (1 + pan) * .5 * 2 ** .5

def piano(m, dur=2.5, vel=1.0):
    f = hz(m); n = int((dur + 1.5) * SR); x = np.arange(n) / SR
    tone = np.zeros(n)
    for k in range(1, 8):
        fk = f * k * (1 + .0004 * k * k)          # slight inharmonicity
        tone += np.sin(2 * np.pi * fk * x) * (1 / k ** 1.3) * np.exp(-x * (1.1 + .55 * k) * (f / 440) ** .35)
    env = np.clip(x / .004, 0, 1) * np.where(x < dur, 1.0, np.exp(-(x - dur) * 6))
    hammer = lp(rng.standard_normal(n), 2500) * np.exp(-x * 60) * .15
    return (tone * env + hammer) * vel * .22

def strings(m, dur, vel=1.0):
    f = hz(m); n = int((dur + 1.2) * SR); x = np.arange(n) / SR
    vib = 1 + .004 * np.sin(2 * np.pi * 5.2 * x)
    s = np.zeros(n)
    for det in (-.006, 0, .007):
        ph = 2 * np.pi * np.cumsum(f * (1 + det) * vib) / SR
        s += 2 * ((ph / (2 * np.pi)) % 1.0) - 1          # saw
    s = lp(lp(s, 1800), 2400)
    env = np.clip(x / .9, 0, 1) * np.where(x < dur, 1.0, np.exp(-(x - dur) * 3))
    return s * env * vel * .045

def bass(m, dur, vel=1.0):
    f = hz(m); n = int((dur + .6) * SR); x = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * x) + .35 * np.sin(4 * np.pi * f * x)
    env = np.clip(x / .02, 0, 1) * np.where(x < dur, np.exp(-x * .4), np.exp(-dur * .4) * np.exp(-(x - dur) * 8))
    return s * env * vel * .16

def taiko(vel=1.0, low=True):
    n = int(1.2 * SR); x = np.arange(n) / SR
    f = (48 if low else 90) + (70 if low else 120) * np.exp(-x * 18)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * (4.5 if low else 9))
    skin = lp(rng.standard_normal(n), 1200) * np.exp(-x * 30) * .4
    return (body + skin) * vel * .5

CH = {"Am": (57, [57, 60, 64]), "F": (53, [53, 57, 60]), "C": (48, [48, 52, 55]), "G": (55, [55, 59, 62]), "E": (52, [52, 56, 59]), "Dm": (50, [50, 53, 57])}
PROG = ["Am", "F", "C", "G", "Am", "F", "E",          # 0 - 21 s  : piano alone
        "Am", "F", "C", "G", "Dm", "E",               # 21 - 39 s : + strings
        "Am", "F", "C", "G", "E"]                     # 39 - 54 s : the build (to 53.0)
MEL = [[(76, 0, 2), (74, 2, 1), (72, 3, 1)], [(72, 0, 2), (69, 2, 2)], [(67, 0, 1), (72, 1, 1), (76, 2, 2)], [(74, 0, 3), (71, 3, 1)],
       [(72, 0, 1), (71, 1, 1), (69, 2, 2)], [(69, 0, 1), (72, 1, 1), (77, 2, 2)], [(76, 0, 3), (68, 3, 1)]]

def arp(chord, start, step, vel, octave=-12, pattern=(0, 1, 2, 3, 2, 1, 0, 1)):
    root, tri = CH[chord]; notes = [tri[0] + octave, tri[1] + octave, tri[2] + octave, tri[0]]
    t = start; k = 0
    while t < start + BAR - 1e-6:
        add(piano(notes[pattern[k % len(pattern)]], step * 1.6, vel), t, pan=-.25); t += step; k += 1

END_BUILD = 53.0
for b, ch in enumerate(PROG):
    t0 = b * BAR
    if t0 >= END_BUILD: break
    sec = 0 if t0 < 21 else 1 if t0 < 39 else 2
    root, tri = CH[ch]
    if sec == 0:
        arp(ch, t0, BEAT / 2, .55)
        for m, bt, ln in MEL[b % 7]: add(piano(m, ln * BEAT, .9), t0 + bt * BEAT, pan=.2)
    elif sec == 1:
        arp(ch, t0, BEAT / 2, .6)
        for m in tri: add(strings(m, BAR, .9), t0, pan=(m % 3 - 1) * .3)
        add(bass(root - 24, BAR, .9), t0)
        for m, bt, ln in MEL[(b - 7) % 7]: add(piano(m + 12 if b % 2 else m, ln * BEAT, .85), t0 + bt * BEAT, pan=.2)
    else:
        k = (b - 13) / 4.0
        arp(ch, t0, BEAT / 4, .55 + .25 * k, pattern=(0, 1, 2, 3))
        for m in tri + [tri[0] + 12]: add(strings(m, BAR, 1.0 + .6 * k), t0, pan=(m % 3 - 1) * .4)
        add(bass(root - 24, BAR, 1.1), t0)
        for bt in range(4):
            add(taiko(.7 + .3 * k), t0 + bt * BEAT)
            if k > .4: add(taiko(.4 + .3 * k, low=False), t0 + bt * BEAT + BEAT / 2, pan=.3)
        for m, bt, ln in MEL[(b - 13) % 7]: add(piano(m + 12, ln * BEAT, 1.0), t0 + bt * BEAT, pan=.2)
# silence 53.0 - 53.4, then the title hit
L[int(END_BUILD * SR):int(53.4 * SR)] *= np.linspace(1, 0, int(.4 * SR)) ** 3
R[int(END_BUILD * SR):int(53.4 * SR)] *= np.linspace(1, 0, int(.4 * SR)) ** 3
L[int(53.4 * SR):] = 0; R[int(53.4 * SR):] = 0
T = 53.4
add(taiko(1.4), T); add(taiko(1.0, low=False), T + .02)
for m in (45, 57, 60, 64, 69): add(strings(m, 4.6, 1.5), T, pan=(m % 3 - 1) * .4)
add(bass(33, 4.6, 1.3), T)
for m in (57, 60, 64): add(piano(m, 3.0, .8), T)
for m, at, ln in [(76, 0.9, 1.0), (74, 1.7, .8), (72, 2.4, .8), (71, 3.1, .8), (69, 3.8, 2.6)]:
    add(piano(m, ln, .95), T + at, pan=.2)
add(piano(57, 2.5, .6), T + 3.8); add(piano(45, 2.5, .6), T + 3.8)

# reverb (two decorrelated tails) + master
def ir(seed):
    r = np.random.default_rng(seed); n = int(2.6 * SR); x = np.arange(n) / SR
    return lp(r.standard_normal(n), 5000) * np.exp(-x / .55) * .045
wetL = fftconvolve(L, ir(1))[:N]; wetR = fftconvolve(R, ir(2))[:N]
outL = L * .8 + wetL * 1.0; outR = R * .8 + wetR * 1.0
fade = np.ones(N); fi = int(.6 * SR); fade[:fi] = np.linspace(0, 1, fi); fo = int(1.6 * SR); fade[-fo:] = np.linspace(1, 0, fo)
tt = np.arange(N) / SR
gap = np.clip((53.05 - tt) / .2, 0, 1) + np.clip((tt - 53.38) / .02, 0, 1)
fade *= np.clip(gap, 0, 1)
outL *= fade; outR *= fade
peak = max(np.abs(outL).max(), np.abs(outR).max()); g = .89 / peak
st = np.stack([np.tanh(outL * g * 1.1) / np.tanh(1.1), np.tanh(outR * g * 1.1) / np.tanh(1.1)], axis=1)
pcm = (np.clip(st, -1, 1) * 32767).astype(np.int16)
with wave.open(sys.argv[1] if len(sys.argv) > 1 else PA.MUSIC, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("ok")
