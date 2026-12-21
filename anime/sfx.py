"""Procedural sound for the anime: ambiences (loopable beds per place) and one-shot effects, all synthesized (no samples, no licences).

    import sfx
    bed = sfx.ambience("port", seconds)          # (2, n) float32 stereo
    hit = sfx.shot("explosion")                  # (n,) mono, place it with sfx.place_into()
    python3 anime/sfx.py                         # writes a demo of every sound to anime/out/sfx_demo.wav

Ambience names: rain, port, warehouse, fire, hospital, corridor, street, office, room.
One-shots: step_hard, step_wet, step_soft, run_hard, run_wet, explosion, impact, beam_crash, body_fall, rustle, rustle_soft,
           ecg_beep, phone_buzz, phone_ding, heartbeat, whoosh, door_open, door_close, glass, gasp_air.
"""
import paths as PA
import math, sys, wave, functools, zlib
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve

SR = 48000

# ------------------------------------------------------------------------------------------------ helpers
def _sos(kind, f): return butter(2, f, btype=kind, fs=SR, output="sos")
def lp(x, f): return sosfilt(_sos("lowpass", f), x)
def hp(x, f): return sosfilt(_sos("highpass", f), x)
def bp(x, lo, hi): return sosfilt(butter(2, (lo, hi), btype="bandpass", fs=SR, output="sos"), x)
def tvec(sec): return np.arange(int(sec * SR)) / SR
def noise(sec, rng): return rng.standard_normal(int(sec * SR))
def pink(n, rng):
    w = rng.standard_normal(n); f = np.fft.rfft(w); k = np.arange(len(f)); k[0] = 1
    return np.fft.irfft(f / np.sqrt(k), n) * 20
def norm(x, peak=1.0):
    m = np.max(np.abs(x)) if len(x) else 0
    return x * (peak / m) if m > 0 else x
def env_ad(n, a, d):
    t = np.arange(n) / SR; return np.clip(t / max(a, 1e-4), 0, 1) * np.exp(-t / max(d, 1e-4))
def reverb(x, sec=1.2, wet=.3, seed=0, bright=4000):
    """Cheap convolution reverb with a decaying-noise impulse response."""
    r = np.random.default_rng(seed); n = int(sec * SR); t = np.arange(n) / SR
    ir = lp(r.standard_normal(n), bright) * np.exp(-t / (sec / 5)); ir /= np.sqrt(np.sum(ir ** 2)) + 1e-9
    y = fftconvolve(np.concatenate([x, np.zeros(n)]), ir)[:len(x) + n]
    out = np.concatenate([x, np.zeros(n)]) * (1 - wet) + y * wet * 1.2
    return out
def place_into(bus, sig, at, gain=1.0, pan=0.0):
    """Add a mono signal into a stereo bus (2, n) at a time in seconds, with constant-power pan (-1 left .. 1 right)."""
    i = int(at * SR)
    if i >= bus.shape[1] or len(sig) == 0: return
    if i < 0: sig = sig[-i:]; i = 0
    n = min(len(sig), bus.shape[1] - i); a = (max(-1, min(1, pan)) + 1) * math.pi / 4
    bus[0, i:i + n] += sig[:n] * gain * math.cos(a); bus[1, i:i + n] += sig[:n] * gain * math.sin(a)

# ------------------------------------------------------------------------------------------------ one-shots
def _step(rng, kind):
    n = int(.35 * SR); t = np.arange(n) / SR
    heel = lp(rng.standard_normal(n), 900 if kind != "soft" else 500) * np.exp(-t * 70)
    thump = np.sin(2 * np.pi * (70 + 30 * rng.random()) * t) * np.exp(-t * 45) * .8
    toe = np.zeros(n); d = int((.05 + .02 * rng.random()) * SR)
    toe[d:] = lp(rng.standard_normal(n - d), 2500) * np.exp(-t[:n - d] * 90) * .45
    s = heel + thump + toe
    if kind == "wet":
        sp = bp(rng.standard_normal(n), 1200, 6000) * np.exp(-t * 22) * (1 + .5 * np.sin(t * 900)) * .7
        s = s * .7 + sp
    if kind == "hard":
        s = s + bp(rng.standard_normal(n), 2500, 7000) * np.exp(-t * 160) * .35
    return norm(s, .9 if kind != "soft" else .5)

@functools.lru_cache(maxsize=None)
def _shot_cached(name, var):
    rng = np.random.default_rng(zlib.crc32(f'{name}/{var}'.encode()))
    if name in ("step_hard", "step_wet", "step_soft"): return _step(rng, name[5:])
    if name in ("run_hard", "run_wet"): s = _step(rng, name[4:]); return norm(s[: int(.25 * SR)] * 1.0, 1.0)
    if name == "explosion":
        t = tvec(5.0)
        boom = np.sin(2 * np.pi * np.cumsum(28 + 70 * np.exp(-t * 3)) / SR) * np.exp(-t * 1.1)
        body = lp(pink(len(t), rng), 900) * np.exp(-t * 1.6) * (1 - np.exp(-t * 300))
        crack = lp(hp(rng.standard_normal(len(t)), 1500), 6000) * np.exp(-t * 22) * .3
        debris = np.zeros(len(t))
        for _ in range(70):
            at = int(rng.uniform(.15, 3.2) * SR); m = int(.08 * SR)
            if at + m < len(t): debris[at:at + m] += bp(rng.standard_normal(m), 800, 5000) * np.exp(-np.arange(m) / SR * 60) * rng.uniform(.1, .5) * math.exp(-at / SR * .7)
        s = norm(boom) * 1.6 + norm(body) * 1.2 + crack + debris * .6
        return norm(lp(np.tanh(norm(reverb(s, 2.5, .35, 3)) * 1.8), 5500), 1.0)
    if name == "impact":           # cinematic hit for a flash cut
        t = tvec(3.0)
        s = np.sin(2 * np.pi * np.cumsum(38 + 60 * np.exp(-t * 8)) / SR) * np.exp(-t * 1.4) + lp(rng.standard_normal(len(t)), 3000) * np.exp(-t * 25) * .6
        return norm(reverb(s, 2.0, .4, 5), .95)
    if name == "beam_crash":
        t = tvec(2.5); s = np.zeros(len(t))
        for k in range(9):
            at = int((k * .07 + rng.uniform(0, .25)) * SR); m = int(.4 * SR)
            if at + m < len(t):
                tt = np.arange(m) / SR
                s[at:at + m] += (bp(rng.standard_normal(m), 250, 2500) * np.exp(-tt * 14) + np.sin(2 * np.pi * rng.uniform(90, 160) * tt) * np.exp(-tt * 20)) * rng.uniform(.4, 1)
        s += lp(rng.standard_normal(len(t)), 300) * np.exp(-t * 3) * .5
        return norm(reverb(s, 1.6, .3, 7), .9)
    if name == "body_fall":
        t = tvec(1.2)
        s = np.sin(2 * np.pi * np.cumsum(60 + 40 * np.exp(-t * 20)) / SR) * np.exp(-t * 9) + lp(rng.standard_normal(len(t)), 700) * np.exp(-t * 14) * .8
        s[int(.12 * SR):] += lp(rng.standard_normal(len(t) - int(.12 * SR)), 900) * np.exp(-t[:len(t) - int(.12 * SR)] * 18) * .4
        return norm(s, .85)
    if name in ("rustle", "rustle_soft"):
        d = .9 if name == "rustle" else .5; t = tvec(d)
        e = np.sin(np.pi * t / d) ** 1.5 * (1 + .6 * np.sin(2 * np.pi * 9 * t + rng.random() * 6))
        s = bp(rng.standard_normal(len(t)), 900, 7000) * e
        return norm(s, .5 if name == "rustle" else .3)
    if name == "ecg_beep":
        t = tvec(.16); s = np.sin(2 * np.pi * 1046 * t) * np.clip(t / .006, 0, 1) * np.clip((.16 - t) / .03, 0, 1)
        return s * .35
    if name == "phone_buzz":
        t = tvec(1.3); am = ((t % .55) < .38).astype(float); am = lp(am, 40)
        s = (np.sign(np.sin(2 * np.pi * 170 * t)) * .6 + np.sin(2 * np.pi * 340 * t) * .3) * am
        return norm(lp(s, 1800), .45)
    if name == "phone_ding":
        t = tvec(1.2); s = np.zeros(len(t))
        for f, at in ((1318.5, 0), (1760, .12)):
            i = int(at * SR); tt = t[: len(t) - i]
            s[i:] += (np.sin(2 * np.pi * f * tt) + .3 * np.sin(4 * np.pi * f * tt)) * np.exp(-tt * 5) * np.clip(tt / .004, 0, 1)
        return norm(reverb(s, .6, .2, 9), .35)
    if name == "heartbeat":
        t = tvec(1.0); s = np.zeros(len(t))
        for at, g in ((0, 1), (.28, .7)):
            i = int(at * SR); tt = t[: len(t) - i]
            s[i:] += np.sin(2 * np.pi * np.cumsum(45 + 25 * np.exp(-tt * 30)) / SR) * np.exp(-tt * 14) * g
        return norm(lp(s, 200), .9)
    if name == "whoosh":
        t = tvec(1.0); e = np.sin(np.pi * t) ** 2; f = 400 + 3000 * np.sin(np.pi * t)
        s = np.zeros(len(t)); w = rng.standard_normal(len(t))
        for k in range(0, len(t), 2400):
            seg = w[k:k + 2400]; s[k:k + 2400] = bp(seg, max(100, f[k] * .5), min(20000, f[k] * 1.5))
        return norm(s * e, .5)
    if name == "door_open":
        t = tvec(1.3); cr = np.sin(2 * np.pi * np.cumsum(300 + 120 * np.sin(t * 7)) / SR) * (np.sin(t * 90) > .3) * np.exp(-t * 2) * .25
        clk = bp(rng.standard_normal(len(t)), 1500, 5000) * np.exp(-t * 80)
        return norm(reverb(cr + clk, .5, .25, 11), .5)
    if name == "door_close":
        t = tvec(1.0); s = lp(rng.standard_normal(len(t)), 500) * np.exp(-t * 25) + np.sin(2 * np.pi * 90 * t) * np.exp(-t * 18) + bp(rng.standard_normal(len(t)), 2000, 6000) * np.exp(-t * 120) * .5
        return norm(reverb(s, .7, .3, 12), .7)
    if name == "glass":
        t = tvec(1.5); s = np.zeros(len(t))
        for _ in range(25):
            f = rng.uniform(2500, 7000); i = int(rng.uniform(0, .4) * SR); tt = t[: len(t) - i]
            s[i:] += np.sin(2 * np.pi * f * tt) * np.exp(-tt * rng.uniform(8, 25)) * rng.uniform(.2, 1)
        s += hp(rng.standard_normal(len(t)), 3000) * np.exp(-t * 30)
        return norm(s, .6)
    if name == "gasp_air":        # a breath of air (not a voice), for tense beats
        t = tvec(.7); s = bp(rng.standard_normal(len(t)), 500, 3500) * np.sin(np.pi * t / .7) ** 2
        return norm(s, .2)
    raise KeyError(name)

def shot(name, var=0):
    return _shot_cached(name, int(var) % 6).astype(np.float32)

# ------------------------------------------------------------------------------------------------ ambiences (stereo beds)
def _rain(n, rng, heavy=1.0, roof=False):
    out = np.zeros((2, n))
    for ch in range(2):
        b = hp(pink(n, rng), 350); b = lp(b, 1800 if roof else 7500)
        mod = 1 + .18 * lp(rng.standard_normal(n), 1.5) * 40
        out[ch] = b * mod * .06 * heavy
        k = int(n / SR * 60 * heavy)                     # individual drops
        for _ in range(k):
            i = rng.integers(0, n - 2000); m = 1200
            out[ch, i:i + m] += bp(rng.standard_normal(m), 2000, 9000) * np.exp(-np.arange(m) / SR * 260) * rng.uniform(.02, .09)
    return out

@functools.lru_cache(maxsize=None)
def _amb(name, sec):
    rng = np.random.default_rng(zlib.crc32(name.encode())); n = int(sec * SR); t = np.arange(n) / SR
    out = np.zeros((2, n))
    def mono(x, g=1.0, w=.0):
        out[0] += x * g; out[1] += (np.roll(x, int(w * SR)) if w else x) * g
    if name == "rain": out += _rain(n, rng, 1.0)
    elif name == "port":
        out += _rain(n, rng, 1.1)
        for ch in range(2):                                   # water lapping on the quay
            lap = lp(rng.standard_normal(n), 260) * (.6 + .4 * np.sin(2 * np.pi * (.21 + ch * .03) * t + ch)) ** 2
            out[ch] += lap * .9
        for at in (sec * .3, sec * .78):                        # distant ship horn
            i = int(at * SR); m = int(3.5 * SR); tt = np.arange(m) / SR
            h = sum(np.sin(2 * np.pi * 98 * k * tt) / k for k in range(1, 5)) * np.sin(np.pi * tt / 3.5) ** 1.5
            h = reverb(lp(h, 600), 2.5, .7, 21)[:m] * .03
            if i + m < n: out[0, i:i + m] += h; out[1, i:i + m] += h * .8
    elif name == "warehouse":
        mono(lp(pink(n, rng), 120) * .35)
        out += _rain(n, rng, .7, roof=True) * .8
        for _ in range(int(sec / 2.2)):                         # drips in a big room
            i = rng.integers(0, n - SR); m = int(.9 * SR); tt = np.arange(m) / SR
            d = np.sin(2 * np.pi * np.cumsum(900 + 700 * np.exp(-tt * 40)) / SR) * np.exp(-tt * 30)
            d = reverb(d, 1.8, .6, int(i) % 97)[:m] * .05; p = rng.uniform(-.8, .8)
            out[0, i:i + m] += d * (1 - p) / 2; out[1, i:i + m] += d * (1 + p) / 2
        for _ in range(2):                                      # metal creak
            i = rng.integers(0, n - 2 * SR); m = int(1.6 * SR); tt = np.arange(m) / SR
            cr = np.sin(2 * np.pi * np.cumsum(140 + 60 * np.sin(tt * 2.3)) / SR) * (np.sin(tt * 37) > 0) * np.sin(np.pi * tt / 1.6) * .012
            cr = reverb(lp(cr, 1500), 1.5, .6, 33)[:m]; out[0, i:i + m] += cr; out[1, i:i + m] += cr * .7
    elif name == "fire":
        for ch in range(2):
            roar = lp(pink(n, rng), 420) * (1 + .5 * lp(rng.standard_normal(n), 3) * 30)
            out[ch] += roar * 1.3
            for _ in range(int(sec * 22)):                      # crackles and pops
                i = rng.integers(0, n - 3000); m = int(rng.uniform(.004, .03) * SR)
                out[ch, i:i + m] += bp(rng.standard_normal(m), 1500, 9000) * np.exp(-np.arange(m) / SR * 200) * rng.uniform(.05, .35)
            for _ in range(int(sec * 1.5)):
                i = rng.integers(0, n - 6000); m = 5000
                out[ch, i:i + m] += lp(rng.standard_normal(m), 1200) * np.exp(-np.arange(m) / SR * 60) * rng.uniform(.2, .6)
    elif name in ("hospital", "corridor"):
        hum = lp(pink(n, rng), 200) * .25 + sum(np.sin(2 * np.pi * 50 * k * t) / k ** 2 for k in (1, 2, 3)) * .006
        mono(hum)
        out[0] += hp(lp(pink(n, rng), 3000), 800) * .012; out[1] += hp(lp(pink(n, rng), 3000), 800) * .012   # air conditioning hiss
        for _ in range(int(sec / 7)):                           # distant chime / trolley
            i = rng.integers(0, n - 2 * SR); m = int(1.5 * SR); tt = np.arange(m) / SR
            ch_ = (np.sin(2 * np.pi * 784 * tt) + np.sin(2 * np.pi * 988 * np.maximum(0, tt - .3)) * (tt > .3)) * np.exp(-tt * 3)
            ch_ = reverb(ch_, 1.4, .8, 41)[:m] * (.006 if name == "hospital" else .01); out[0, i:i + m] += ch_; out[1, i:i + m] += ch_
    elif name == "street":
        mono(lp(pink(n, rng), 300) * .4)
        for _ in range(int(sec / 5)):                           # passing cars
            i = rng.integers(0, n - 4 * SR); m = int(3.5 * SR); tt = np.arange(m) / SR; e = np.exp(-((tt - 1.75) / .7) ** 2)
            car = lp(pink(m, rng), 900) * e * .5; p = np.linspace(-1, 1, m) * (1 if rng.random() < .5 else -1)
            out[0, i:i + m] += car * (1 - p) / 2; out[1, i:i + m] += car * (1 + p) / 2
    elif name in ("office", "room"):
        mono(lp(pink(n, rng), 160) * .18)
        if name == "office":
            for _ in range(int(sec * 1.2)):                     # keyboard
                i = rng.integers(0, n - 2000); m = 900
                out[1, i:i + m] += bp(rng.standard_normal(m), 2000, 6000) * np.exp(-np.arange(m) / SR * 400) * .02
        else:
            for k in range(int(sec)):                           # wall clock
                i = int(k * SR); m = 1500
                if i + m < n: out[0, i:i + m] += bp(rng.standard_normal(m), 2500, 6000) * np.exp(-np.arange(m) / SR * 300) * .015
    elif name == "cafe":            # low murmur, cups and spoons, the espresso machine now and then
        for ch in range(2): out[ch] += bp(pink(n, rng), 180, 900) * .22 * (1 + .3 * lp(rng.standard_normal(n), 1.5) * 20)
        for _ in range(int(sec * .9)):
            i = rng.integers(0, n - 4000); m = 3000; tt = np.arange(m) / SR; f0 = rng.uniform(2400, 4200)
            clink = np.sin(2 * np.pi * f0 * tt) * np.exp(-tt * 60) * rng.uniform(.01, .03); p = rng.uniform(-.7, .7)
            out[0, i:i + m] += clink * (1 - p) / 2; out[1, i:i + m] += clink * (1 + p) / 2
        for at in (sec * .4,):
            i = int(at * SR); m = int(3 * SR); st_ = hp(lp(rng.standard_normal(m), 5000), 1500) * np.sin(np.pi * np.arange(m) / m) ** .5 * .04
            out[0, i:i + m] += st_; out[1, i:i + m] += st_ * .7
    elif name == "tower":           # sealed glass: air handling, a faint city far below
        mono(lp(pink(n, rng), 90) * .3)
        out[0] += hp(lp(pink(n, rng), 2500), 600) * .008; out[1] += hp(lp(pink(n, rng), 2500), 600) * .008
    elif name == "cemetery":        # evening wind in the trees, crows far off
        for ch in range(2): out[ch] += bp(pink(n, rng), 300, 2500) * .25 * (.5 + .5 * np.sin(2 * np.pi * .07 * t + ch)) ** 2
        for _ in range(int(sec / 8)):
            i = rng.integers(0, n - 2 * SR); m = int(.35 * SR); tt = np.arange(m) / SR
            caw = bp(np.sin(2 * np.pi * np.cumsum(650 - 200 * tt) / SR) * (1 + rng.standard_normal(m) * .3), 500, 2500) * np.sin(np.pi * tt / .35) * .02
            caw = reverb(caw, 2.0, .6, 5)[:m]; p = rng.uniform(-.8, .8); out[0, i:i + m] += caw * (1 - p); out[1, i:i + m] += caw * (1 + p)
    elif name == "station":         # big hall: crowd wash, footsteps, the departure chime
        mono(lp(pink(n, rng), 400) * .3)
        for ch in range(2): out[ch] += bp(pink(n, rng), 300, 1500) * .12
        for _ in range(int(sec * 2)):
            i = rng.integers(0, n - 3000); m = 2000; p = rng.uniform(-1, 1)
            st_ = bp(rng.standard_normal(m), 300, 3000) * np.exp(-np.arange(m) / SR * 120) * .02; out[0, i:i + m] += st_ * (1 - p) / 2; out[1, i:i + m] += st_ * (1 + p) / 2
        i = int(sec * .55 * SR); m = int(2.4 * SR); tt = np.arange(m) / SR
        ch_ = sum((tt > d) * np.sin(2 * np.pi * f * (tt - d)) * np.exp(-np.maximum(0, tt - d) * 2.5) for f, d in ((659, 0), (523, .4), (587, .8), (392, 1.2)))
        ch_ = reverb(ch_, 2.6, .8, 13)[:m] * .012; out[0, i:i + m] += ch_; out[1, i:i + m] += ch_
    elif name == "wind":            # cold mountain wind: a low roar that swells into howling gusts
        for ch in range(2):
            g = (.45 + .55 * np.sin(2 * np.pi * (.05 + ch * .013) * t + ch * 1.7) ** 2)
            out[ch] += lp(pink(n, rng), 500) * .5 * g
            how = bp(pink(n, rng), 600 + 300 * ch, 1400 + 300 * ch) * .12 * g ** 3
            out[ch] += how
    elif name == "town_night":      # a sleeping old town: soft wind between the houses, a far bell now and then
        for ch in range(2): out[ch] += bp(pink(n, rng), 200, 1800) * .16 * (.5 + .5 * np.sin(2 * np.pi * .06 * t + ch)) ** 2
        for at in (sec * .2, sec * .7):
            i = int(at * SR); m = int(4 * SR); tt = np.arange(m) / SR
            bell = sum(np.sin(2 * np.pi * f * tt) * a_ for f, a_ in ((220, 1), (440 * 1.19, .5), (660 * 1.33, .3))) * np.exp(-tt * 1.1)
            bell = reverb(bell, 3.0, .7, 17)[:m] * .012; out[0, i:i + m] += bell; out[1, i:i + m] += bell * .8
    else: raise KeyError(name)
    # make it loop seamlessly: crossfade the last second into the first
    f = SR; w = np.linspace(0, 1, f)
    out[:, :f] = out[:, :f] * w + out[:, -f:] * (1 - w)
    return out[:, :-f].astype(np.float32)

AMB_GAIN = {"wind": .55, "town_night": .6, "cafe": .6, "tower": .55, "cemetery": .6, "station": .55, "rain": .5, "port": .55, "warehouse": .55, "fire": .5, "hospital": .45, "corridor": .45, "street": .5, "office": .6, "room": .7}
def ambience(name, seconds):
    """A stereo bed of the given length, looped from a 24-second cached loop."""
    loop = _amb(name, 25.0); reps = int(math.ceil(seconds * SR / loop.shape[1])) + 1
    return np.tile(loop, (1, reps))[:, : int(seconds * SR)] * AMB_GAIN.get(name, .5)

STEP_FOR_PLACE = {"port": "wet", "street": "wet", "warehouse": "hard", "hospital": "hard", "corridor": "hard", "office": "soft", "dining": "soft", "mirror": "soft",
                  "cafe": "soft", "tower": "hard", "cemetery": "soft", "station": "hard", "apartment": "soft", "washitsu": "soft",
                  "snow_peaks": "soft", "gothic_town": "hard", "burning_village": "soft", "cliff_dusk": "soft"}
AMB_FOR_PLACE = {"port": "port", "warehouse": "warehouse", "hospital": "hospital", "corridor": "corridor", "street": "street", "office": "office",
                 "dining": "room", "mirror": "room", "cafe": "cafe", "tower": "tower", "cemetery": "cemetery", "station": "station", "apartment": "room", "washitsu": "room",
                 "snow_peaks": "wind", "gothic_town": "town_night", "burning_village": "fire", "cliff_dusk": "wind"}

if __name__ == "__main__":
    names = ["step_hard", "step_wet", "run_hard", "explosion", "impact", "beam_crash", "body_fall", "rustle", "ecg_beep", "phone_buzz", "phone_ding",
             "heartbeat", "whoosh", "door_open", "door_close", "glass"]
    parts = []
    for a in ["port", "warehouse", "fire", "hospital", "street", "office", "room"]: parts.append(ambience(a, 4.0))
    for nme in names:
        s = shot(nme); x = np.zeros((2, len(s) + SR // 2)); place_into(x, s, .1); parts.append(x)
    allx = np.concatenate(parts, axis=1)
    out = sys.argv[1] if len(sys.argv) > 1 else PA.out("sfx_demo.wav")
    with wave.open(out, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(allx.T, -1, 1) * 32767).astype(np.int16).tobytes())
    print(out, allx.shape[1] / SR)
