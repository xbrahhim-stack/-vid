"""PRO 3.0 sound effects tied to world events: car_start, car_pass, glass_break, door_slam, drawer, phone_ring, keyboard, siren, footstep_run, fall_thud, cloth_rustle, zip.
Registered into audio.SFX at import (see audio.py). Original synthesis only."""
import numpy as np
from .audio import SR, rng, lp, hp, bp, place


def _t(d): return np.arange(int(d * SR)) / SR


def car_start():
    t = _t(1.6); f = 38 + 55 * np.minimum(1, t / 1.0) ** 1.4; ph = 2 * np.pi * np.cumsum(f) / SR
    x = lp(np.sign(np.sin(ph)) + .5 * np.sign(np.sin(2 * ph)), 700) * (np.minimum(1, t / .08)) * np.exp(-np.maximum(0, t - 1.2) * 6)
    return (x + .25 * lp(rng.standard_normal(len(t)), 500)) * .45


def car_pass():
    t = _t(1.8); env = np.sin(np.pi * t / 1.8) ** 2; f = 120 + 60 * np.cos(np.pi * t / 1.8); ph = 2 * np.pi * np.cumsum(f) / SR
    return (lp(np.sign(np.sin(ph)), 900) * .4 + bp(rng.standard_normal(len(t)), 400, 3000) * .35) * env


def glass_break():
    t = _t(1.1); out = bp(rng.standard_normal(len(t)), 2500, 9000) * np.exp(-t * 14) * .9
    for k in range(14): i = int(rng.uniform(.03, .8) * SR); n = int(.03 * SR); out[i:i + n] += np.sin(2 * np.pi * rng.uniform(3000, 7500) * _t(.03)[:len(out[i:i + n])]) * np.exp(-_t(.03)[:len(out[i:i + n])] * 120) * .5
    return out


def door_slam():
    t = _t(.7); return (lp(rng.standard_normal(len(t)), 700) * np.exp(-t * 16) * 1.2 + np.sin(2 * np.pi * (70 + 40 * np.exp(-t * 30)) * t) * np.exp(-t * 10)) * .9


def drawer():
    t = _t(.55); return (bp(rng.standard_normal(len(t)), 300, 1800) * np.sin(np.pi * np.minimum(1, t / .4)) * .5 + lp(rng.standard_normal(len(t)), 600) * np.exp(-np.maximum(0, t - .4) * 50) * .6) * .7


def phone_ring():
    t = _t(1.2); on = ((t % .4) < .2).astype(float); return (np.sin(2 * np.pi * 1400 * t) + np.sin(2 * np.pi * 1700 * t)) * .22 * on * np.minimum(1, (1.2 - t) / .05)


def keyboard():
    out = np.zeros(int(1.2 * SR)); tt = 0.0
    while tt < 1.1: n = int(.02 * SR); out[int(tt * SR):int(tt * SR) + n] += hp(rng.standard_normal(n), 1500) * np.exp(-_t(.02)[:n] * 160) * .5; tt += rng.uniform(.06, .16)
    return out


def siren():
    t = _t(2.0); f = 800 + 350 * np.sin(2 * np.pi * 1.2 * t); return np.sin(2 * np.pi * np.cumsum(f) / SR) * .25 * np.minimum(1, t / .1) * np.minimum(1, (2 - t) / .2)


def fall_thud():
    t = _t(.6); return (np.sin(2 * np.pi * (60 + 50 * np.exp(-t * 25)) * t) * np.exp(-t * 9) + lp(rng.standard_normal(len(t)), 500) * np.exp(-t * 25) * .5) * 1.0


def cloth_rustle():
    t = _t(.5); return bp(rng.standard_normal(len(t)), 800, 5000) * np.sin(np.pi * t / .5) ** 2 * .35


def zip_():
    t = _t(.45); return bp(rng.standard_normal(len(t)), 2000, 7000) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 60 * t))) * np.minimum(1, t / .05) * .3


def scrape():
    """PRO 4.13: a spoon scraping concrete (three strokes)."""
    t = _t(1.1); env = np.abs(np.sin(np.pi * t / .36)) ** .6 * (t < 1.08)
    return bp(rng.standard_normal(len(t)), 1800, 5200) * env * .45 + bp(rng.standard_normal(len(t)), 400, 900) * env * .15


def pump():
    """PRO 4.13: a squeeze-box pumping air (four puffs)."""
    t = _t(1.6); ph = (t % .4) / .4; env = np.sin(np.pi * np.minimum(ph / .7, 1)) * (ph < .7)
    return bp(rng.standard_normal(len(t)), 300, 1400) * env * .5 + np.sin(2 * np.pi * 90 * t) * env * .08


def hiss():
    """PRO 4.13: air leaking out."""
    t = _t(1.4); return hp(rng.standard_normal(len(t)), 3000) * np.minimum(1, t / .05) * np.exp(-t * 1.4) * .35


def foghorn():
    """PRO 4.13: a deep foghorn across the bay."""
    t = _t(2.6); env = np.minimum(1, t / .25) * np.minimum(1, (2.6 - t) / .5)
    x = sum(np.sin(2 * np.pi * f * t) / (i + 1) for i, f in enumerate((92, 184, 276, 368)))
    return lp(x, 900) * env * .4


SFX_PRO = dict(scrape=scrape, pump=pump, hiss=hiss, foghorn=foghorn, car_start=car_start, car_pass=car_pass, glass_break=glass_break, door_slam=door_slam, drawer=drawer, phone_ring=phone_ring, keyboard=keyboard, siren=siren, fall_thud=fall_thud, cloth_rustle=cloth_rustle, zip=zip_)
