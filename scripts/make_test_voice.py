#!/usr/bin/env python3
"""Dev tool: build a speech-LIKE test voiceover (buzzy syllables, not real words) from an SRT file, so the whole
pipeline (srt -> plan -> stills -> render -> audio -> final) can be tested without a real recording.
usage: python3 scripts/make_test_voice.py subs.srt out.wav"""
import re, sys
import numpy as np, soundfile as sf
from scipy.signal import butter, lfilter

SR = 24000


def parse(path):
    txt = open(path, encoding="utf-8-sig").read().replace("\r", "")
    out = []
    for blk in re.split(r"\n\s*\n", txt.strip()):
        ls = blk.strip().split("\n")
        m = next((re.match(r"(\d+):(\d+):(\d+)[,.](\d+)\s*-->\s*(\d+):(\d+):(\d+)[,.](\d+)", l) for l in ls if "-->" in l), None)
        if not m: continue
        g = [int(x) for x in m.groups()]
        a = g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000; b = g[4] * 3600 + g[5] * 60 + g[6] + g[7] / 1000
        t = " ".join(l for l in ls if "-->" not in l and not l.strip().isdigit()); out.append((a, b, t))
    return out


def main(srt, dst):
    cues = parse(srt); L = cues[-1][1] + 1.0; x = np.zeros(int(L * SR)); rng = np.random.default_rng(1)
    for a, b, t in cues:
        ws = t.split(); n = max(1, len(ws)); wd = (b - a - .05) / n
        for i, w in enumerate(ws):
            sy = max(1, round(len(w) / 2.2)); w0 = a + i * wd; d = wd * .86 / sy
            f0 = rng.uniform(105, 150)
            for k in range(sy):
                t0 = w0 + k * d; nn = int(d * .85 * SR)
                if nn < 20: continue
                tt = np.arange(nn) / SR; f = f0 * (1 + .1 * np.sin(2 * np.pi * 3 * (t0 + tt)))
                ph = np.cumsum(f) / SR; src = np.sign(np.sin(2 * np.pi * ph)) * .5 + np.sin(2 * np.pi * ph)
                form = rng.choice([(700, 1200), (400, 2000), (300, 800), (550, 1600)])
                y = np.zeros(nn)
                for fc in form:
                    bb, aa = butter(2, [max(60, fc - 150) / (SR / 2), min(fc + 200, SR / 2 - 100) / (SR / 2)], 'band'); y += lfilter(bb, aa, src)
                y *= np.sin(np.pi * np.arange(nn) / nn) ** .6; i0 = int(t0 * SR); x[i0:i0 + nn] += y[:max(0, len(x) - i0)][:nn] if i0 < len(x) else 0
    x = x / (np.abs(x).max() + 1e-9) * .6; sf.write(dst, x.astype(np.float32), SR); print("wrote", dst, f"{L:.1f}s")


if __name__ == "__main__":
    if len(sys.argv) < 3: raise SystemExit(__doc__)
    main(sys.argv[1], sys.argv[2])
