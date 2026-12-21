"""Original score cues for the series (synthesized: piano, strings, bass, bells, taiko). Each cue is a seamless loop.

    import score; path = score.cue("sad")         # -> anime/work/cues/sad.wav (built once, cached)
    python3 anime/score.py                         # build all cues

Cues: night (solo piano, rain at night), sad, tension, warm, mystery, climax, hospital (fragile, high piano + pad).
"""
import paths as PA
import os, sys, math, wave
import numpy as np
from scipy.signal import fftconvolve, lfilter

SR = 48000
CUES = ("night", "sad", "tension", "warm", "mystery", "climax", "hospital")
VERSION = 1

def hz(m): return 440.0 * 2 ** ((m - 69) / 12)
def lp(x, f): a = math.exp(-2 * math.pi * f / SR); return lfilter([1 - a], [1, -a], x)

class Track:
    def __init__(self, sec, seed=1):
        self.n = int(sec * SR); self.L = np.zeros(self.n + 8 * SR); self.R = np.zeros(self.n + 8 * SR); self.rng = np.random.default_rng(seed); self.sec = sec
    def add(self, sig, at, g=1.0, pan=0.0):
        i = int(at * SR); n = min(len(sig), len(self.L) - i)
        if n <= 0: return
        self.L[i:i + n] += sig[:n] * g * (1 - pan) * .7071; self.R[i:i + n] += sig[:n] * g * (1 + pan) * .7071
    # instruments
    def piano(self, m, dur=2.0, vel=1.0):
        f = hz(m); n = int((dur + 1.8) * SR); x = np.arange(n) / SR; tone = np.zeros(n)
        for k in range(1, 8):
            tone += np.sin(2 * np.pi * f * k * (1 + .0004 * k * k) * x) * (1 / k ** 1.3) * np.exp(-x * (1.0 + .5 * k) * (f / 440) ** .35)
        env = np.clip(x / .004, 0, 1) * np.where(x < dur, 1.0, np.exp(-(x - dur) * 5))
        return (tone * env + lp(self.rng.standard_normal(n), 2500) * np.exp(-x * 60) * .1) * vel * .2
    def strings(self, m, dur, vel=1.0, att=.9, trem=0.0):
        f = hz(m); n = int((dur + 1.4) * SR); x = np.arange(n) / SR; vib = 1 + .004 * np.sin(2 * np.pi * 5.1 * x); s = np.zeros(n)
        for det in (-.006, 0, .007):
            ph = np.cumsum(f * (1 + det) * vib) / SR; s += 2 * (ph % 1.0) - 1
        s = lp(lp(s, 1700), 2300)
        if trem: s *= .6 + .4 * np.sin(2 * np.pi * trem * x) ** 2
        env = np.clip(x / att, 0, 1) * np.where(x < dur, 1.0, np.exp(-(x - dur) * 2.5))
        return s * env * vel * .04
    def bass(self, m, dur, vel=1.0):
        f = hz(m); n = int((dur + .6) * SR); x = np.arange(n) / SR
        s = np.sin(2 * np.pi * f * x) + .3 * np.sin(4 * np.pi * f * x)
        return s * np.clip(x / .02, 0, 1) * np.where(x < dur, np.exp(-x * .5), np.exp(-dur * .5) * np.exp(-(x - dur) * 8)) * vel * .15
    def bell(self, m, vel=1.0):
        f = hz(m); n = int(3.5 * SR); x = np.arange(n) / SR
        s = sum(np.sin(2 * np.pi * f * r * x) * np.exp(-x * d) * g for r, d, g in ((1, 1.2, 1), (2.76, 2.5, .4), (5.4, 4, .2), (8.9, 7, .1)))
        return s * np.clip(x / .002, 0, 1) * vel * .09
    def taiko(self, vel=1.0, low=True):
        n = int(1.2 * SR); x = np.arange(n) / SR; f = (48 if low else 90) + (70 if low else 120) * np.exp(-x * 18)
        return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * (4.5 if low else 9)) + lp(self.rng.standard_normal(n), 1200) * np.exp(-x * 30) * .4) * vel * .45
    def pad(self, ms, dur, vel=1.0):
        out = 0
        for m in ms: out = out + self.strings(m, dur, vel * .7, att=2.5)
        return out
    def finish(self, path, rev=.55, revlen=3.0, level=.85):
        r = np.random.default_rng(5); n = int(revlen * SR); x = np.arange(n) / SR
        irL = lp(r.standard_normal(n), 5000) * np.exp(-x / (revlen / 5)) * .05; irR = lp(r.standard_normal(n), 5000) * np.exp(-x / (revlen / 5)) * .05
        L = self.L * .8 + fftconvolve(self.L, irL)[:len(self.L)] * rev * 2; R = self.R * .8 + fftconvolve(self.R, irR)[:len(self.R)] * rev * 2
        # seamless loop: fold everything after the loop point back onto the start
        tail = len(L) - self.n; Lw = L[:self.n].copy(); Rw = R[:self.n].copy(); Lw[:tail] += L[self.n:]; Rw[:tail] += R[self.n:]
        pk = max(np.abs(Lw).max(), np.abs(Rw).max()) or 1; g = level / pk
        st = np.stack([np.tanh(Lw * g * 1.05), np.tanh(Rw * g * 1.05)], 1) / np.tanh(1.05)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with wave.open(path, "wb") as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(st, -1, 1) * 32767).astype(np.int16).tobytes())

CH = {"Am": (45, [57, 60, 64]), "F": (41, [53, 57, 60]), "C": (48, [55, 60, 64]), "G": (43, [55, 59, 62]), "E": (40, [56, 59, 64]), "Dm": (38, [53, 57, 62]),
      "Em": (40, [55, 59, 64]), "Bb": (46, [53, 58, 62]), "Fmaj7": (41, [57, 60, 64]), "Cmaj7": (48, [59, 64, 67])}

def build(name, path):
    if name == "night":                                     # sparse solo piano, 64 bpm
        b = 60 / 64; prog = ["Am", "Fmaj7", "C", "G", "Am", "Fmaj7", "Dm", "E"]; tr = Track(len(prog) * 4 * b, 11)
        mel = [(76, 0, 3), (74, 3, 1), (72, 4, 2), (71, 6, 2), (69, 8, 4), (72, 12, 2), (71, 14, 2), (67, 16, 3), (69, 19, 1), (71, 20, 4), (72, 24, 3), (74, 27, 1), (76, 28, 2), (68, 30, 2)]
        for i, ch in enumerate(prog):
            t0 = i * 4 * b; root, tri = CH[ch]
            tr.add(tr.piano(root, 4 * b, .5), t0, pan=-.2)
            for k, m in enumerate([tri[0] - 12, tri[1] - 12, tri[2] - 12, tri[1] - 12]): tr.add(tr.piano(m, 1.5 * b, .35), t0 + (k + .5) * b, pan=-.3)
        for m, bt, ln in mel: tr.add(tr.piano(m, ln * b, .75), bt * b, pan=.25)
        tr.finish(path, rev=.7, revlen=3.5, level=.7)
    elif name == "sad":                                     # piano + strings, 70 bpm
        b = 60 / 70; prog = ["Am", "F", "C", "G", "Dm", "Am", "Bb", "E"]; tr = Track(len(prog) * 4 * b, 12)
        mel = [(72, 0, 2), (71, 2, 1), (69, 3, 1), (69, 4, 4), (67, 8, 2), (64, 10, 2), (67, 12, 4), (65, 16, 2), (69, 18, 2), (72, 20, 4), (74, 24, 2), (72, 26, 2), (71, 28, 4)]
        for i, ch in enumerate(prog):
            t0 = i * 4 * b; root, tri = CH[ch]
            tr.add(tr.pad(tri, 4 * b, .9), t0); tr.add(tr.bass(root - 12, 4 * b, .7), t0)
            for k in range(8): tr.add(tr.piano(tri[k % 3] - 12 + (12 if k == 7 else 0), b, .32), t0 + k * b / 2, pan=-.3)
        for m, bt, ln in mel: tr.add(tr.piano(m, ln * b, .8), bt * b, pan=.2); tr.add(tr.strings(m - 12, ln * b, .5, att=.4), bt * b, pan=.4)
        tr.finish(path, rev=.6)
    elif name == "hospital":                                # fragile: high piano + bells over a soft pad
        b = 60 / 60; prog = ["Cmaj7", "Am", "Fmaj7", "G"] * 2; tr = Track(len(prog) * 4 * b, 13)
        for i, ch in enumerate(prog):
            t0 = i * 4 * b; root, tri = CH[ch]
            tr.add(tr.pad([m - 12 for m in tri], 4 * b, .6), t0)
            for k, m in enumerate([tri[0] + 12, tri[2] + 12, tri[1] + 12, tri[2]]): tr.add(tr.piano(m, 1.2, .35), t0 + k * b, pan=.3)
            if i % 2 == 1: tr.add(tr.bell(tri[2] + 24, .6), t0 + 2.5 * b, pan=-.3)
        tr.finish(path, rev=.7, level=.6)
    elif name == "tension":                                 # drone, pulsing bass, dissonant swells, low drums
        b = 60 / 92; bars = 12; tr = Track(bars * 4 * b, 14)
        for i in range(bars):
            t0 = i * 4 * b
            tr.add(tr.strings(33, 4 * b, 1.4, att=.3, trem=7), t0)
            for k in range(8): tr.add(tr.bass(33 if k % 4 else 33, b / 2.2, .8 + .2 * (k == 0)), t0 + k * b / 2)
            if i % 2 == 0: tr.add(tr.taiko(.45), t0); tr.add(tr.taiko(.3), t0 + 2.5 * b)
            if i % 4 == 2:
                for m in (70, 71, 76): tr.add(tr.strings(m, 8 * b, .55, att=4 * b), t0, pan=(m % 3 - 1) * .5)
            tr.add(tr.bell(81 if i % 3 else 82, .18), t0 + 3.5 * b, pan=.5)
        tr.finish(path, rev=.5)
    elif name == "warm":                                    # major, gentle
        b = 60 / 76; prog = ["C", "G", "Am", "F", "C", "G", "F", "G"]; tr = Track(len(prog) * 4 * b, 15)
        mel = [(76, 0, 2), (79, 2, 2), (79, 4, 3), (76, 7, 1), (77, 8, 2), (76, 10, 2), (74, 12, 4), (72, 16, 2), (74, 18, 2), (76, 20, 4), (77, 24, 2), (76, 26, 1), (74, 27, 1), (74, 28, 4)]
        for i, ch in enumerate(prog):
            t0 = i * 4 * b; root, tri = CH[ch]
            tr.add(tr.pad(tri, 4 * b, .7), t0); tr.add(tr.bass(root - 12, 4 * b, .6), t0)
            for k in range(8): tr.add(tr.piano([tri[0] - 12, tri[1] - 12, tri[2] - 12, tri[1]][k % 4], b, .3), t0 + k * b / 2, pan=-.3)
        for m, bt, ln in mel: tr.add(tr.piano(m, ln * b, .7), bt * b, pan=.2)
        tr.finish(path, rev=.55, level=.7)
    elif name == "mystery":                                 # bells in D minor over a dark pad
        b = 60 / 80; prog = ["Dm", "Bb", "Dm", "E"] * 2; tr = Track(len(prog) * 4 * b, 16)
        motif = [74, 77, 76, 73]
        for i, ch in enumerate(prog):
            t0 = i * 4 * b; root, tri = CH[ch]
            tr.add(tr.pad([m - 12 for m in tri], 4 * b, .8), t0); tr.add(tr.bass(root - 12, 4 * b, .5), t0)
            for k, m in enumerate(motif if ch != "E" else [76, 80, 76, 71]): tr.add(tr.bell(m + (12 if i >= 4 else 0), .7), t0 + k * b, pan=(k - 1.5) * .3)
        tr.finish(path, rev=.8, revlen=4.0, level=.6)
    elif name == "climax":                                  # full strings + drums
        b = 60 / 84; prog = ["Am", "F", "C", "G", "Am", "F", "E", "E"]; tr = Track(len(prog) * 4 * b, 17)
        for i, ch in enumerate(prog):
            t0 = i * 4 * b; root, tri = CH[ch]
            for m in tri + [tri[0] + 12, tri[0] - 12]: tr.add(tr.strings(m, 4 * b, 1.3, att=.25), t0, pan=(m % 3 - 1) * .4)
            tr.add(tr.bass(root - 12, 4 * b, 1.1), t0)
            for k in range(16): tr.add(tr.piano(tri[k % 3] + (12 if k % 4 == 3 else 0), b / 2, .45), t0 + k * b / 4, pan=-.3)
            for k in range(4): tr.add(tr.taiko(.8), t0 + k * b); tr.add(tr.taiko(.4, low=False), t0 + k * b + b / 2, pan=.3)
        tr.finish(path, rev=.45, level=.9)
    else: raise KeyError(name)

def cue(name):
    path = PA.work(os.path.join("cues", f"{name}_v{VERSION}.wav"))
    if not os.path.exists(path): build(name, path)
    return path

if __name__ == "__main__":
    for c in (sys.argv[1:] or CUES): print(cue(c))
