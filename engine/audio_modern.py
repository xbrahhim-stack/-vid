"""PRO 4.21 modern-war sounds (original synthesis, no samples):
gunfire (a rifle burst), gunshot, aa (anti-aircraft guns), jet (a flyby), helicopter (rotor), air_raid (rising and falling siren),
missile (a falling whistle and a blast), gavel, news (a TV news sting), card (a card flick).
Ambience: warzone (distant bursts and rumbles), city_night (a far air-raid siren under a low hum).
4.23: artillery, shell (incoming), radar (a ping), steel_door, cargo (a transport plane).
Registered into audio.SFX / audio_extra.AMB at import (see audio.py)."""
import numpy as np
from .audio import SR, rng, lp, hp, bp


def _t(d): return np.arange(int(d * SR)) / SR


def _env(n, a=.01, r=.05):
    e = np.ones(n); na = min(n, max(1, int(a * SR))); nr = min(n, max(1, int(r * SR))); e[:na] = np.linspace(0, 1, na); e[-nr:] = np.minimum(e[-nr:], np.linspace(1, 0, nr)); return e


def gunshot(amp=1.0, far=False):
    t = _t(.32); crack = hp(rng.standard_normal(len(t)), 1800) * np.exp(-t * 70)
    body = lp(rng.standard_normal(len(t)), 900) * np.exp(-t * 18) * .8 + np.sin(2 * np.pi * (90 + 120 * np.exp(-t * 40)) * t) * np.exp(-t * 22) * .7
    x = crack * (.35 if far else 1.0) + body
    return amp * (lp(x, 1600) if far else x) * .55


def gunfire(n=None, gap=.085):
    """A rifle burst: 5-9 rounds, slightly uneven."""
    n = n or int(rng.integers(5, 10)); out = np.zeros(int((n * gap + .4) * SR)); t = 0.0
    for k in range(n):
        a = gunshot(rng.uniform(.7, 1.0)); i = int(t * SR); out[i:i + len(a)] += a[:len(out) - i]; t += gap * rng.uniform(.85, 1.2)
    return out / max(1.0, np.abs(out).max() / 1.1)


def aa(dur=2.4):
    """Anti-aircraft guns over a city: heavy, regular thumps, a little far away, with an echo."""
    out = np.zeros(int((dur + .6) * SR)); t = 0.0
    while t < dur:
        a = gunshot(rng.uniform(.6, 1.0), far=True) * 1.4; i = int(t * SR); out[i:i + len(a)] += a[:len(out) - i]; t += rng.uniform(.13, .19)
    d = int(.21 * SR); out[d:] += out[:-d] * .35
    return out


def jet(dur=3.2):
    """A fast jet passing overhead: a rising then falling roar with a whine (Doppler)."""
    t = _t(dur); m = t / dur; env = np.exp(-((m - .45) / .2) ** 2)
    nz = rng.standard_normal(len(t)); roar = (lp(nz, 700) * (1 - env) + lp(nz, 3000) * env) * (.3 + 1.2 * env)
    f = 900 * (1 + .35 * np.tanh((.45 - m) * 8)); whine = np.sin(2 * np.pi * np.cumsum(f) / SR) * env * .12
    return (roar * .55 + whine) * _env(len(t), .2, .4)


def helicopter(dur=3.0, rate=17.0):
    """Rotor blades chopping the air over a turbine hum."""
    t = _t(dur); ph = (t * rate) % 1; chop = np.exp(-ph * 14)
    x = lp(rng.standard_normal(len(t)), 420) * chop * 1.6 + np.sin(2 * np.pi * 52 * t) * chop * .35
    hum = np.sin(2 * np.pi * 1180 * t + np.sin(2 * np.pi * 3 * t)) * .025 + hp(rng.standard_normal(len(t)), 3000) * .02
    return (x + hum) * _env(len(t), .5, .6) * .8


def air_raid(dur=5.0):
    """The air-raid siren: rises, holds, falls (two cycles)."""
    t = _t(dur); u = (t / dur * 2) % 1; f = 260 + 440 * np.where(u < .5, np.minimum(1, u / .3), np.maximum(0, 1 - (u - .5) / .5))
    ph = 2 * np.pi * np.cumsum(f) / SR; x = np.sin(ph) + .35 * np.sin(2 * ph) + .15 * np.sin(3 * ph)
    x = lp(x, 2200) * _env(len(t), .4, .8); d = int(.12 * SR); x[d:] += x[:-d] * .3
    return x * .22


def missile():
    """A falling whistle, then the blast."""
    from .audio_extra import explosion
    t = _t(1.3); f = 1500 * np.exp(-t * 1.1) + 300; w = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t / .3) * .16
    b = explosion(); out = np.zeros(len(t) + len(b)); out[:len(t)] += w; out[len(t) - int(.05 * SR):len(t) - int(.05 * SR) + len(b)] += b
    return out


def gavel():
    t = _t(.6); hit = (np.sin(2 * np.pi * 220 * t) * np.exp(-t * 30) + np.sin(2 * np.pi * 470 * t) * np.exp(-t * 45) * .6 + lp(rng.standard_normal(len(t)), 2500) * np.exp(-t * 80) * .8)
    out = np.zeros(int(1.0 * SR)); out[:len(t)] += hit * .8; i = int(.28 * SR); out[i:i + len(t)] += hit[:len(out) - i] * .55; return out


def news():
    """A TV news sting: a short rising brass-like stab and a whoosh."""
    t = _t(1.4); out = np.zeros(len(t))
    for k, (f, st) in enumerate(((220, 0), (277, .08), (330, .16), (440, .24))):
        tt = np.maximum(0, t - st); on = (t >= st).astype(float); ph = (f * tt) % 1
        out += on * lp(2 * ph - 1, 1800) * np.exp(-tt * 2.6) * .18
    out += bp(rng.standard_normal(len(t)), 600, 5000) * np.exp(-((t - .1) / .12) ** 2) * .25
    return out


def card():
    t = _t(.12); return bp(rng.standard_normal(len(t)), 1500, 7000) * np.exp(-t * 40) * .5


def _tile(a, n): k = int(np.ceil(n / len(a))); return np.tile(a, k)[:n]


def amb_warzone(n):
    out = lp(rng.standard_normal(n), 90) * .5; i = int(rng.uniform(0, 1.5) * SR)
    while i < n:
        a = lp(gunfire(), 1200) * rng.uniform(.25, .6); out[i:i + len(a)] += a[:n - i]; i += int(rng.uniform(1.2, 3.5) * SR)
    return out


def amb_city_night(n):
    s = _tile(air_raid(10.0), n) * .35; return lp(s, 1200) + lp(rng.standard_normal(n), 140) * .25


SFX_MODERN = dict(gunfire=gunfire, gunshot=gunshot, aa=aa, jet=jet, helicopter=helicopter, air_raid=air_raid, missile=missile, gavel=gavel, news=news, card=card)
AMB_MODERN = dict(warzone=amb_warzone, city_night=amb_city_night)

# ------------------------------------------------------------------ PRO 4.23 (the Syria kit)
def artillery():
    """A field gun: a deep thump, a sharp crack and a long rolling tail."""
    t = _t(2.2); crack = hp(rng.standard_normal(len(t)), 1200) * np.exp(-t * 55) * .7
    thump = np.sin(2 * np.pi * (48 + 70 * np.exp(-t * 18)) * t) * np.exp(-t * 6) * 1.1
    tail = lp(rng.standard_normal(len(t)), 260) * np.exp(-t * 1.8) * .6
    x = crack + thump + tail; return x / max(1.0, np.abs(x).max() / 1.05)


def shell():
    """An incoming shell: a short falling whistle, then the impact."""
    t = _t(1.0); f = 1900 - 1300 * t; w = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.linspace(.15, .55, len(t))
    out = np.zeros(int(2.4 * SR)); out[:len(t)] += w; b = artillery(); i = len(t); out[i:i + len(b)] += b[:len(out) - i] * .9; return out


def radar():
    """One radar return: a soft sonar-like ping."""
    t = _t(.9); x = (np.sin(2 * np.pi * 1180 * t) + .35 * np.sin(2 * np.pi * 2360 * t)) * np.exp(-t * 7) * _env(len(t), .004, .2)
    return x * .45


def steel_door():
    """A heavy steel door: a bolt snaps back, the hinge groans, a clang."""
    t = _t(1.6); bolt = hp(rng.standard_normal(len(t)), 2000) * np.exp(-t * 60) * .8
    groan = bp(rng.standard_normal(len(t)), 300, 700) * np.clip(np.sin(np.pi * t / 1.1), 0, None) * .5 * (t < 1.1)
    clang = np.zeros(len(t)); i = int(1.05 * SR); tt = t[:len(t) - i]
    clang[i:] = (np.sin(2 * np.pi * 180 * tt) + .7 * np.sin(2 * np.pi * 437 * tt) + .4 * np.sin(2 * np.pi * 911 * tt)) * np.exp(-tt * 6) * .55
    x = bolt + groan + clang; return x / max(1.0, np.abs(x).max() / 1.0)


def cargo(dur=4.0):
    """A four-engine transport passing high overhead: a low drone that swells and fades."""
    t = _t(dur); e = np.sin(np.pi * t / dur) ** 1.5
    drone = lp(rng.standard_normal(len(t)), 220) * 1.4 + np.sin(2 * np.pi * 72 * t) * .25 + np.sin(2 * np.pi * 108 * t) * .15
    return drone * e * .6


SFX_MODERN.update(artillery=artillery, shell=shell, radar=radar, steel_door=steel_door, cargo=cargo)
