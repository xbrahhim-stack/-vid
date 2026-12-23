"""Synthesised sound design for LAST ONE ALIVE (no external samples)."""
import numpy as np

SR = 48000


def T(d): return np.arange(int(d * SR)) / SR


def noise(n, seed=0): return np.random.default_rng(seed).standard_normal(n)


def lowpass(x, fc):
    a = np.exp(-2 * np.pi * fc / SR); y = np.empty_like(x); acc = 0.0
    # one-pole, vectorised in blocks via cumulative filter
    from scipy.signal import lfilter
    return lfilter([1 - a], [1, -a], x)


def highpass(x, fc): return x - lowpass(x, fc)


def env(n, a=.01, r=.2):
    e = np.ones(n); na, nr = int(a * SR), int(r * SR)
    if na: e[:na] = np.linspace(0, 1, na)
    if nr: e[-nr:] *= np.linspace(1, 0, nr)
    return e


def place(buf, x, t, gain=1.0):
    i = int(t * SR); j = min(len(buf), i + len(x))
    if j > i: buf[i:j] += x[:j - i] * gain


def city_ambience(d, seed=1):
    n = int(d * SR); x = lowpass(noise(n, seed), 300) * .5 + lowpass(noise(n, seed + 1), 1200) * .12
    t = T(d); x *= .8 + .2 * np.sin(t * .3)
    return x / np.abs(x).max()


def wind(d, seed=7):
    n = int(d * SR); x = lowpass(highpass(noise(n, seed), 200), 900); t = T(d)
    x *= .5 + .5 * np.sin(t * .23 + 1) * np.sin(t * .11)
    return x / np.abs(x).max()


def horn(d=.6, f=420):
    t = T(d); x = np.sign(np.sin(2 * np.pi * f * t)) * .5 + np.sin(2 * np.pi * f * 1.26 * t) * .5
    return lowpass(x, 1800) * env(len(t), .02, .1)


def power_down():
    """Mains hum dying + relay clunk + a low boom."""
    d = 2.2; t = T(d); f = 120 * np.exp(-t * 1.6) + 18
    ph = 2 * np.pi * np.cumsum(f) / SR
    hum = (np.sin(ph) + .4 * np.sin(2 * ph) + .2 * np.sign(np.sin(3 * ph))) * np.exp(-t * 1.2)
    clunk = np.zeros_like(t); k = int(.02 * SR); clunk[:k] = noise(k, 3) * np.linspace(1, 0, k)
    boom = np.sin(2 * np.pi * 42 * t) * np.exp(-t * 3) * 1.4
    crackle = noise(len(t), 9) * (np.random.default_rng(4).random(len(t)) > .997) * np.exp(-t * 4) * 2
    return (hum * .6 + lowpass(clunk, 900) * 2 + boom + crackle) * .55


def error_beep():
    out = []
    for f in (880, 660):
        t = T(.14); out.append(np.sin(2 * np.pi * f * t) * env(len(t), .005, .04) * .5); out.append(np.zeros(int(.05 * SR)))
    return np.concatenate(out)


def sub_hit():
    t = T(3.0); f = 55 * np.exp(-t * .4)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.1) + lowpass(noise(len(t), 5), 200) * np.exp(-t * 6) * .6
    return x


def drone(d, root=55.0, rise=0.0, seed=2):
    """Dark tension pad: detuned saws through a slowly opening low-pass, plus a pulsing low note."""
    t = T(d); x = np.zeros_like(t)
    for k, (m, det) in enumerate([(1, 0), (1, .3), (1.5, -.2), (2, .15), (2.38, 0)]):
        f = root * m + det; ph = (f * t) % 1.0; x += (2 * ph - 1) * (.5 if m < 2 else .25)
    cut = 200 + 900 * (t / d) ** 2 * (1 + rise)
    y = np.zeros_like(x); a_prev = 0.0
    from scipy.signal import lfilter
    for i in range(0, len(x), SR // 10):   # block-wise opening filter
        fc = cut[i]; a = np.exp(-2 * np.pi * fc / SR); seg = x[i:i + SR // 10]
        y[i:i + len(seg)], _ = lfilter([1 - a], [1, -a], seg, zi=[a_prev * a]) if False else (lfilter([1 - a], [1, -a], seg), None)
    pulse = np.sin(2 * np.pi * root / 2 * t) * (.5 + .5 * np.sign(np.sin(2 * np.pi * .9 * t))) * .4
    out = y * .5 + lowpass(pulse, 300)
    return out / np.abs(out).max()


def heartbeat(d, bpm=62):
    out = np.zeros(int(d * SR)); per = 60 / bpm
    for k in np.arange(0, d, per):
        for off, g in ((0, 1), (.18, .7)):
            t = T(.25); b = np.sin(2 * np.pi * 50 * t) * np.exp(-t * 18) * g; place(out, b, k + off)
    return out


def mix_to_wav(path, tracks, d):
    """tracks: list of (array, start, gain, pan)."""
    L = np.zeros(int(d * SR)); R = np.zeros(int(d * SR))
    for x, st, g, pan in tracks:
        place(L, x, st, g * (1 - max(0, pan))); place(R, x, st, g * (1 + min(0, pan)))
    m = max(np.abs(L).max(), np.abs(R).max(), 1e-6)
    if m > .98: L, R = L / m * .98, R / m * .98
    import wave
    data = (np.stack([L, R], 1) * 32767).astype(np.int16)
    with wave.open(path, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(data.tobytes())


def _rms_env(x, win=.08):
    n = max(1, int(win * SR)); k = np.ones(n) / n; return np.sqrt(np.convolve(x * x, k, 'same'))


def _smooth(g, att=.03, rel=.35):
    """One-pole smoothing, fast when the gain drops (voice starts), slow when it recovers."""
    a1, a2 = np.exp(-1 / (att * SR)), np.exp(-1 / (rel * SR)); out = np.empty_like(g); y = g[0]
    from scipy.signal import lfilter
    # approximate: smooth down quickly and up slowly via two passes
    dn = lfilter([1 - a1], [1, -a1], g); up = lfilter([1 - a2], [1, -a2], g)
    return np.minimum(dn, up)


def mix_ducked(path, tracks, voice, v_start, d, under_db=-16.0, idle_db=-9.0):
    """Mix music/effects, then keep them under the narration: wherever the voice speaks, the background's
    short-term level is held at least |under_db| below the voice; between sentences it may rise to idle_db
    relative to the voice's average speaking level."""
    N = int(d * SR); L = np.zeros(N); R = np.zeros(N)
    for x, st, g, pan in tracks:
        place(L, x, st, g * (1 - max(0, pan))); place(R, x, st, g * (1 + min(0, pan)))
    vb = np.zeros(N); place(vb, voice, v_start, 1.0)
    ve = _rms_env(vb, .12); speak = ve > ve.max() * .06; ref = np.median(ve[speak]) if speak.any() else .1
    be = _rms_env((L + R) * .5, .12) + 1e-9
    target = np.where(speak, np.maximum(ve, ref * .5) * 10 ** (under_db / 20), ref * 10 ** (idle_db / 20))
    target = _smooth(target, .03, .5)
    g = np.minimum(1.0, target / be); g = _smooth(g, .02, .4)
    import os, wave
    L, R = L * g + vb, R * g + vb
    m = max(np.abs(L).max(), np.abs(R).max(), 1e-6)
    sc = .98 / m if m > .98 else 1.0
    L, R = L * sc, R * sc
    if os.environ.get('LOA_BG'):   # optional stem: the same mix without the narration (same gains), for Shorts end cards
        bl, br = (L - vb * sc), (R - vb * sc)
        bd = (np.stack([bl, br], 1) * 32767).astype(np.int16)
        with wave.open(os.environ['LOA_BG'], 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(bd.tobytes())
    data = (np.stack([L, R], 1) * 32767).astype(np.int16)
    with wave.open(path, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(data.tobytes())
    return g
