"""More sound: music moods, ambience beds and sound effects, all synthesized (no samples, no licences).
Drop your own files in <project>/assets/sfx/<name>.wav|mp3|ogg to replace any effect, and <project>/assets/music/*.mp3 (story "music_file") for your own music.

MUSIC moods:  arabian (Hijaz scale, oud, ney, darbuka)  ancient (drone + ney)  epic (taiko, big pads)  adventure  sad  action
              plus the originals: mystery upbeat dramatic calm tense
AMBIENCE (per shot "ambience": name | [names] | "none"; chosen automatically from the set, time of day and weather):
              wind desert_wind birds waves rain thunder crickets fire crowd market cave battle forest caravan space hall water
SFX names:    see SFX_EXTRA below + originals (pop thud whoosh tick shutter scribble boom ding paper step sting)
"""
import math, os, subprocess
import numpy as np
from .audio import SR, rng, lp, hp, bp, hz, place, pluck, bass, vibes, pad, brush, kick, snap, whoosh, thud, tick, boom, paper


def _t(dur): n = int(dur * SR); return np.arange(n) / SR


def _env(n, a=.01, r=.05):
    e = np.ones(n); na = min(n, max(1, int(a * SR))); nr = min(n, max(1, int(r * SR))); e[:na] = np.linspace(0, 1, na); e[-nr:] = np.minimum(e[-nr:], np.linspace(1, 0, nr)); return e


# ================================================================ instruments
def oud(f, dur=.9, amp=.4):
    t = _t(dur); out = np.zeros(len(t))
    for d, g in ((0, 1.0), (1.5, .7)):  # a doubled course gives the characteristic shimmer
        for k, a in enumerate((1.0, .62, .34, .22, .12, .07), 1): out += g * a * np.sin(2 * np.pi * (f + d) * k * t) * np.exp(-t * (5 + 2.2 * k))
    n = int(.02 * SR); out[:n] += hp(rng.standard_normal(n), 2500) * np.exp(-np.arange(n) / SR * 180) * .5
    return amp * out * (1 - np.exp(-t * 900)) / 2


def ney(f, dur=1.6, amp=.2):
    t = _t(dur); vib = 1 + .006 * np.sin(2 * np.pi * 5.2 * t) * np.minimum(1, t / .5); ph = 2 * np.pi * np.cumsum(f * vib) / SR
    tone = np.sin(ph) + .28 * np.sin(2 * ph) + .08 * np.sin(3 * ph); breath = bp(rng.standard_normal(len(t)), f * .9, f * 3.2) * .12
    return amp * (tone + breath) * _env(len(t), .14, .3)


def dum(amp=.5): t = _t(.28); return amp * (np.sin(2 * np.pi * (66 + 60 * np.exp(-t * 28)) * t) * np.exp(-t * 14) + lp(rng.standard_normal(len(t)), 500) * np.exp(-t * 30) * .3)
def tek(amp=.25): t = _t(.1); return amp * bp(rng.standard_normal(len(t)), 2200, 8000) * np.exp(-t * 46)
def ka(amp=.14): t = _t(.08); return amp * bp(rng.standard_normal(len(t)), 1800, 6500) * np.exp(-t * 55)
def taiko(amp=.7): t = _t(1.1); return amp * (np.sin(2 * np.pi * (46 + 70 * np.exp(-t * 18)) * t) * np.exp(-t * 4.2) + lp(rng.standard_normal(len(t)), 700) * np.exp(-t * 9) * .5)
def brass(f, dur=1.6, amp=.16):
    t = _t(dur); ph = (f * t) % 1; saw = 2 * ph - 1; saw = lp(saw + .5 * (2 * ((f * 1.003 * t) % 1) - 1), 1500) * (.5 + .5 * np.minimum(1, t / .5)); return amp * saw * _env(len(t), .25, .4)
# ================================================================ music
HIJAZ = [0, 1, 4, 5, 7, 8, 10, 12, 13, 16]   # D E♭ F♯ G A B♭ C D E♭ F♯  (root D)
PHRASES = [[0, 1, 2, 1, 0, None, 2, 3], [4, 3, 2, 1, 2, None, 1, 0], [0, 2, 4, 3, 2, 1, 0, None], [3, 4, 5, 4, 3, 2, 1, 0], [2, 1, 0, 1, 2, 3, 2, None], [4, 5, 4, 3, 2, None, 1, 0]]
MAQSUM = ['D', 't', None, 't', 'D', None, 't', None]   # dum tek . tek dum . tek .
BALADI = ['D', 'D', None, 't', 'D', None, 't', None]


def music_modal(L, mood, mutes):
    """Arabian / ancient: drone + oud phrases in Hijaz + ney + darbuka (arabian only). lament / war: see music_lament / music_war."""
    if mood == "lament": return music_lament(L, mutes)
    if mood == "war": return music_war(L, mutes)
    arab = mood == "arabian"; bpm = 98 if arab else 62; beat = 60 / bpm; e8 = beat / 2; bar = 4 * beat; root = 50 if arab else 45  # D3 or A2
    out = np.zeros((int((L + 3) * SR), 2)); t = 0.0; bi = 0; r = np.random.default_rng(7)
    while t < L:
        sec = (bi // (4 if arab else 8)) % 4; muted = any(a - bar * .5 < t < b - .1 for a, b in mutes)
        if not muted:
            place(out, pad([hz(root - 12), hz(root - 5)], bar * .99, .06 if arab else .075, 70, 1500, .2), t, 1.0, -.1)
            if sec in (1, 2, 3) or not arab or bi >= 2:
                if bi % 2 == 0:
                    ph = PHRASES[int(r.integers(len(PHRASES)))] if (bi // 2) % 3 else PHRASES[(bi // 8) % len(PHRASES)]
                    for i, deg in enumerate(ph):
                        if deg is None: continue
                        if not arab and i % 2: continue
                        n = root + 12 + HIJAZ[deg]; place(out, oud(hz(n), 1.0 if arab else 1.6, .30 if arab else .22), t + i * e8 * (1 if arab else 2), 1.0, -.25 + .06 * i)
                        if arab and i == 4 and deg > 1: place(out, oud(hz(n + 1), .22, .12), t + i * e8 - .06, 1.0, -.2)  # grace note
            if sec in (2, 3) or (not arab and bi % 4 == 0): place(out, ney(hz(root + 24 + HIJAZ[[3, 4, 2, 0][bi % 4]]), bar * 1.9 if arab else bar * 2.2, .2 if arab else .24), t + (.1 if bi % 2 else 0), 1.0, .3)
            if arab and sec != 0:
                patt = MAQSUM if (bi // 4) % 2 == 0 else BALADI
                for i, x in enumerate(patt):
                    if x == 'D': place(out, dum(.5), t + i * e8, 1.0, 0.0)
                    elif x == 't': place(out, tek(.22 if i % 2 else .3), t + i * e8, 1.0, .25)
                    if i % 2 == 1 and x is None: place(out, ka(.12), t + i * e8, 1.0, -.2)
        t += bar; bi += 1
    return out


# chord-based moods, same format as audio.MOODS (D minor / A minor etc.)
EXTRA_MOODS = {
    "epic": dict(bpm=88, prog=[(38, [50, 53, 57]), (34, [46, 50, 53]), (31, [43, 46, 50]), (33, [45, 49, 52])], walk=[[0, 0, 12, 0]] * 4,
                 motifs=[[74, None, None, 77, None, 76, None, None], [None, 72, None, None, 74, None, 69, None], [77, None, 79, None, 81, None, None, 79], [None, 76, None, 74, None, 72, None, None]], pad=(150, 2600, .35), drums="epic"),
    "adventure": dict(bpm=122, prog=[(48, [60, 64, 67]), (43, [55, 59, 62]), (50, [62, 66, 69]), (45, [57, 60, 64])], walk=[[0, 7, 12, 7]] * 4,
                      motifs=[[76, 79, None, 83, 81, None, 79, None], [74, 77, None, 81, 79, None, 77, None], [72, 76, None, 79, 83, None, 84, None], [79, None, 76, 74, 72, None, None, None]], pad=(350, 4200, .25), drums="pop"),
    "sad": dict(bpm=62, prog=[(45, [57, 60, 64]), (41, [53, 57, 60]), (36, [48, 52, 55]), (43, [55, 59, 62])], walk=[[0, 7, 12, 7]] * 4,
                motifs=[[69, None, None, 72, None, None, 71, None], [None, None, 67, None, 69, None, None, None], [72, None, None, 71, None, None, 69, None], [None, 65, None, None, 64, None, None, None]], pad=(220, 2200, .1), drums="none"),
    "action": dict(bpm=134, prog=[(40, [52, 55, 59]), (36, [48, 52, 55]), (38, [50, 53, 57]), (43, [55, 59, 62])], walk=[[0, 0, 7, 0]] * 4,
                   motifs=[[76, None, 76, 79, None, 76, 74, None], [None, 79, 79, None, 83, 79, None, 76], [74, None, 74, 77, None, 74, 72, None], [None, 72, 74, None, 76, None, 79, None]], pad=(200, 2400, .5), drums="pulse"),
}
MODAL = ("arabian", "ancient", "lament", "war")


def extra_drums(d, out, t, beat, e8, bi):
    """Extra drum styles used by the new moods (called from audio.music_bed)."""
    if d == "epic":
        place(out, taiko(.55 if bi % 2 else .7), t, 1.0, 0.0)
        if bi % 2: place(out, taiko(.4), t + 2 * beat, 1.0, .1); place(out, taiko(.3), t + 3.5 * beat, 1.0, -.1)
        for i in range(8): place(out, brush(.05), t + i * e8, 1.0, .3)
        if bi % 4 == 3: [place(out, taiko(.3 + .05 * k), t + 3 * beat + k * beat / 4, 1.0, 0) for k in range(4)]
        return True
    return False


# ================================================================ sound effects
def sword_clash():
    t = _t(.7); out = np.zeros(len(t))
    for f, g in ((1840, 1), (2960, .7), (4210, .55), (6120, .35), (7480, .2)): out += g * np.sin(2 * np.pi * f * t * (1 + .0008 * rng.standard_normal())) * np.exp(-t * (7 + f / 900))
    n = int(.012 * SR); out[:n] += hp(rng.standard_normal(n), 3000) * 1.6; return out * .32


def clash():  # a melee: several overlapping clashes + a low thud
    out = np.zeros(int(1.6 * SR))
    for k in range(7): a = sword_clash(); i = int(rng.uniform(0, 1.0) * SR); out[i:i + len(a)] += a[:len(out) - i] * rng.uniform(.5, 1.0)
    out[:int(.7 * SR)] += thud(True)[:int(.7 * SR)] * .6; out += hp(rng.standard_normal(len(out)), 900) * lp(np.abs(rng.standard_normal(len(out))), 20) * .03; return out * .8


def horn(dur=1.9):
    t = _t(dur); f = 98 * (1 + .02 * np.minimum(1, t / .4)); ph = 2 * np.pi * np.cumsum(f * (1 + .004 * np.sin(2 * np.pi * 5 * t))) / SR
    x = lp(np.sign(np.sin(ph)) * .6 + np.sin(ph) + .4 * np.sin(2 * ph), 650) * _env(len(t), .22, .6); return x * .35


def hooves(dur=1.8):
    out = np.zeros(int(dur * SR)); pat = [0, .12, .28, .4]; t = 0.0
    while t < dur - .2:
        for o in pat:
            a = lp(rng.standard_normal(int(.07 * SR)), 900) * np.exp(-_t(.07) * 60) * 1.0; i = int((t + o) * SR); out[i:i + len(a)] += a[:max(0, len(out) - i)][:len(a)] if i < len(out) else 0
        t += .52
    return out * .6


def arrow():
    t = _t(.6); sw = bp(rng.standard_normal(len(t)), 2500, 9000) * np.sin(np.pi * np.minimum(1, t / .4)) ** 2 * .3; out = np.zeros(len(t)); out += sw * (t < .4)
    n = int(.12 * SR); i = int(.4 * SR); out[i:i + n] += (lp(rng.standard_normal(n), 500) * np.exp(-_t(.12) * 40) + np.sin(2 * np.pi * 210 * _t(.12)) * np.exp(-_t(.12) * 50)) * .7; return out


def explosion():
    t = _t(2.4); body = lp(rng.standard_normal(len(t)), 600 - 380 * np.minimum(1, t / 1.5).mean()) * np.exp(-t * 2.2); sub = np.sin(2 * np.pi * (40 + 80 * np.exp(-t * 7)) * t) * np.exp(-t * 2.6); crack = hp(rng.standard_normal(len(t)), 2500) * np.exp(-t * 30) * .8
    return (body * 1.2 + sub * .9 + crack) * .8


def gong(): t = _t(3.2); return sum(g * np.sin(2 * np.pi * f * t * (1 + .002 * np.sin(t * 3))) * np.exp(-t * d) for f, g, d in ((118, 1, 1.2), (176, .6, 1.6), (259, .5, 2.0), (330, .35, 2.4), (471, .25, 3.0))) * .35
def drum_hit(): return taiko(.9)
def bell(): t = _t(2.2); return sum(g * np.sin(2 * np.pi * 880 * k * t) * np.exp(-t * d) for k, g, d in ((1, 1, 2.5), (2.76, .5, 3.2), (5.4, .3, 4.5), (8.9, .15, 6))) * .25
def bells():  # camel/caravan bells: a few quick pings
    out = np.zeros(int(1.4 * SR))
    for k in range(5):
        a = bell()[:int(.5 * SR)] * rng.uniform(.4, .9); i = int(rng.uniform(0, 1.0) * SR); out[i:i + len(a)] += a[:len(out) - i]
    return out * .5
def coins():
    out = np.zeros(int(1.0 * SR))
    for k in range(9): f = rng.uniform(2800, 5200); t = _t(.12); a = np.sin(2 * np.pi * f * t) * np.exp(-t * 38) * .3; i = int(rng.uniform(0, .6) * SR); out[i:i + len(a)] += a[:len(out) - i]
    return out
def splash(): t = _t(.9); return bp(rng.standard_normal(len(t)), 300 + 3000 * np.exp(-t * 5).mean(), 4200) * np.exp(-t * 4.5) * .8
def door(): t = _t(1.3); f = 90 + 40 * np.sin(2 * np.pi * .8 * t) + 30 * t; x = lp(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)), 900) * (.5 + .5 * np.sin(2 * np.pi * 11 * t)) * .22 * np.minimum(1, t * 6) * np.minimum(1, (1.3 - t) * 4); return x
def cheer():
    n = int(2.2 * SR); x = np.zeros(n); r = rng.standard_normal(n)
    for lo, hi in ((300, 900), (900, 2200), (2200, 4200)): x += bp(r, lo, hi) * (.6 + .4 * lp(np.abs(rng.standard_normal(n)), 8))
    return x * np.sin(np.pi * np.arange(n) / n) ** .6 * .5
def applause():
    n = int(2.6 * SR); x = np.zeros(n)
    for k in range(260): i = int(rng.uniform(0, n - 600)); x[i:i + 500] += hp(rng.standard_normal(500), 1500) * np.exp(-np.arange(500) / SR * 220) * rng.uniform(.3, 1)
    return lp(x, 8000) * np.sin(np.pi * np.arange(n) / n) ** .5 * .6
def heartbeat():
    t = _t(.9); out = np.zeros(len(t))
    for o, g in ((0, 1), (.28, .75)): a = np.sin(2 * np.pi * 52 * _t(.2)) * np.exp(-_t(.2) * 22); i = int(o * SR); out[i:i + len(a)] += a * g
    return out * .9
def typewriter():
    out = np.zeros(int(1.4 * SR)); t = 0.0
    while t < 1.3: a = hp(rng.standard_normal(int(.02 * SR)), 1800) * np.exp(-_t(.02) * 150) * rng.uniform(.5, 1); i = int(t * SR); out[i:i + len(a)] += a; t += rng.uniform(.05, .13)
    return out * .5
def wind_gust(): t = _t(2.0); return bp(rng.standard_normal(len(t)), 250, 2200) * np.sin(np.pi * t / 2.0) ** 2 * 1.3
def thunder_sfx(): t = _t(3.4); return lp(rng.standard_normal(len(t)), 220) * (np.exp(-t * 1.1) * (.6 + .4 * np.sin(t * 9))) * 1.6
def fire_whoosh(): t = _t(1.0); return lp(rng.standard_normal(len(t)), 1800) * np.sin(np.pi * np.minimum(1, t / 1.0)) ** 1.5 * .8 + hp(rng.standard_normal(len(t)), 4000) * np.exp(-t * 6) * .1
def _arp(notes, step, dur_note, amp, decay=5):
    out = np.zeros(int((len(notes) * step + dur_note + .3) * SR))
    for k, n in enumerate(notes): a = np.sin(2 * np.pi * hz(n) * _t(dur_note)) * np.exp(-_t(dur_note) * decay) * amp; i = int(k * step * SR); out[i:i + len(a)] += a
    return out
def magic(): return _arp((84, 88, 91, 96, 100), .07, .7, .16)
def fanfare():
    out = np.zeros(int(2.4 * SR))
    for o, n, d in ((0, 62, .35), (.3, 66, .35), (.6, 69, 1.4)):
        a = brass(hz(n), d, .22); i = int(o * SR); out[i:i + len(a)] += a[:len(out) - i]
    return out
def success(): return _arp((72, 76, 79, 84), .09, .5, .25, 7)
def error_buzz(): t = _t(.5); return lp(np.sign(np.sin(2 * np.pi * 120 * t)) + np.sign(np.sin(2 * np.pi * 127 * t)), 1500) * .25 * _env(len(t), .01, .12)
def sand_step(): n = int(.16 * SR); return lp(rng.standard_normal(n), 2500) * np.exp(-_t(.16) * 22) * .5
def rumble(): t = _t(1.6); return lp(rng.standard_normal(len(t)), 120) * np.sin(np.pi * t / 1.6) ** .8 * 2.4
def swoosh_hit(): return whoosh(.3) * .8
def flash_sfx(): t = _t(.8); return hp(rng.standard_normal(len(t)), 5000) * np.exp(-t * 12) * .25 + np.sin(2 * np.pi * (60 + 90 * np.exp(-t * 16)) * t) * np.exp(-t * 6) * .6
def _glitch():
    n = int(.5 * SR); x = np.zeros(n)
    for k in range(9): i = int(rng.uniform(0, .45) * SR); L_ = int(rng.uniform(.01, .06) * SR); x[i:i + L_] += np.sign(np.sin(2 * np.pi * rng.uniform(200, 3000) * np.arange(L_) / SR)) * rng.uniform(.1, .3)
    return x
def iris_sfx(): t = _t(.55); return np.sin(2 * np.pi * (300 + 1500 * (t / .55) ** 2) * t) * np.exp(-t * 3) * .18
def boing(): t = _t(.5); return np.sin(2 * np.pi * (220 + 160 * np.sin(2 * np.pi * 7 * t)) * t) * np.exp(-t * 7) * .35
def slide_whistle(): t = _t(.7); return np.sin(2 * np.pi * np.cumsum(400 + 1400 * t / .7) / SR) * .22 * _env(len(t), .03, .12)
def wood_knock(): t = _t(.25); return (np.sin(2 * np.pi * 380 * t) * np.exp(-t * 40) + np.sin(2 * np.pi * 760 * t) * np.exp(-t * 55) * .5) * .5
def chop(): t = _t(.25); return (hp(rng.standard_normal(len(t)), 1500) * np.exp(-t * 60) * .5 + np.sin(2 * np.pi * 140 * t) * np.exp(-t * 35) * .6)
def tick_clock(): t = _t(.1); return np.sin(2 * np.pi * 1900 * t) * np.exp(-t * 90) * .35
def camel_walk(dur=2.0):
    out = np.zeros(int(dur * SR)); t = 0.0
    while t < dur - .2: a = sand_step(); i = int(t * SR); out[i:i + len(a)] += a[:len(out) - i] * rng.uniform(.6, 1); t += .62 + rng.uniform(-.04, .04)
    return out


SFX_EXTRA = dict(sword=sword_clash, clash=clash, horn=horn, hooves=hooves, arrow=arrow, explosion=explosion, gong=gong, drum=drum_hit, bell=bell, bells=bells, coins=coins,
                 splash=splash, door=door, cheer=cheer, applause=applause, heartbeat=heartbeat, typewriter=typewriter, wind_gust=wind_gust, thunder=thunder_sfx,
                 fire_whoosh=fire_whoosh, magic=magic, fanfare=fanfare, success=success, error=error_buzz, sand_step=sand_step, rumble=rumble, flash=flash_sfx, glitch=_glitch,
                 iris=iris_sfx, boing=boing, slide=slide_whistle, knock=wood_knock, chop=chop, clock=tick_clock, caravan_steps=camel_walk, swoosh=swoosh_hit)


# ---- user overrides: <project>/assets/sfx/<name>.(wav|mp3|ogg|m4a)
_USER = {}


def user_sfx(P, name):
    key = (P, name)
    if key in _USER: return _USER[key]
    arr = None
    for ext in ("wav", "mp3", "ogg", "m4a", "flac"):
        pth = os.path.join(P, "assets", "sfx", f"{name}.{ext}")
        if os.path.isfile(pth):
            raw = subprocess.run(["ffmpeg", "-v", "error", "-i", pth, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
            if raw: arr = np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).astype(np.float64); arr = arr / (np.abs(arr).max() + 1e-9) * .8
            break
    _USER[key] = arr; return arr


# ================================================================ ambience beds (mono, loopless: generated for the exact length)
def _lfo(n, f, ph=0.0): return .5 + .5 * np.sin(2 * np.pi * f * np.arange(n) / SR + ph)


def amb_wind(n, strength=1.0):
    x = rng.standard_normal(n); g = _lfo(n, .13) * .6 + _lfo(n, .31, 1.3) * .4; return (bp(x, 180, 900) * (.35 + .65 * g) * .9 + hp(lp(x, 2600), 900) * .25 * g) * strength


def amb_desert_wind(n):
    x = rng.standard_normal(n); g = _lfo(n, .09) * .7 + _lfo(n, .23, 2.0) * .3; w = bp(x, 400, 1700) * g ** 1.5
    t = np.arange(n) / SR; whistle = np.sin(2 * np.pi * np.cumsum(1100 + 260 * np.sin(2 * np.pi * .21 * t)) / SR) * (_lfo(n, .07, .5) ** 6) * .05
    return w * 1.0 + lp(x, 300) * .35 * g + whistle


def amb_birds(n):
    out = amb_wind(n, .3) * .5
    for _ in range(int(n / SR * .9) + 1):
        i = int(rng.uniform(0, max(1, n - SR))); f0 = rng.uniform(2400, 5200); reps = int(rng.integers(2, 5)); t0 = i
        for k in range(reps):
            L_ = int(rng.uniform(.06, .13) * SR); tt = np.arange(L_) / SR; ph = 2 * np.pi * np.cumsum(f0 * (1 + rng.uniform(.1, .35) * np.sin(np.pi * tt / (L_ / SR)))) / SR
            c = np.sin(ph) * np.sin(np.pi * tt / (L_ / SR)) ** 2 * .22; j = t0 + k * int(.11 * SR)
            if j + L_ < n: out[j:j + L_] += c
    return out


def amb_waves(n):
    x = rng.standard_normal(n); sw = _lfo(n, .11) ** 1.4 * .7 + _lfo(n, .17, 1.0) ** 1.6 * .3
    return lp(x, 900) * sw * 1.1 + hp(lp(x, 5000), 1500) * sw ** 2 * .35


def amb_rain(n): x = rng.standard_normal(n); return hp(lp(x, 9000), 1200) * .5 + lp(x, 600) * .25 * _lfo(n, .2)
def amb_thunder(n):
    out = np.zeros(n)
    for _ in range(max(1, int(n / SR / 14))): a = thunder_sfx(); i = int(rng.uniform(.05, .9) * max(1, n - len(a))); out[i:i + len(a)] += a[:n - i] * .8
    return out


def amb_crickets(n):
    t = np.arange(n) / SR; out = np.zeros(n)
    for f, rate, ph in ((4300, 17, 0), (4700, 21, 1.1), (3900, 14, 2.3)):
        g = (np.sin(2 * np.pi * rate * t + ph) > .4) * _lfo(n, .09, ph) ; out += np.sin(2 * np.pi * f * t) * lp(g.astype(float), 60) * .13
    return out + amb_wind(n, .25) * .4


def amb_fire(n):
    out = lp(rng.standard_normal(n), 400) * .35
    for _ in range(int(n / SR * 14)):
        i = int(rng.uniform(0, max(1, n - 400))); L_ = int(rng.uniform(.002, .012) * SR); out[i:i + L_] += hp(rng.standard_normal(L_), 1800) * rng.uniform(.3, 1.2) * np.exp(-np.arange(L_) / SR * 400)
    return out


def amb_crowd(n):
    x = rng.standard_normal(n); g = lp(np.abs(rng.standard_normal(n)), 4); out = bp(x, 250, 700) * g * 1.6 + bp(x, 700, 2200) * g * .9
    return out * (.7 + .3 * _lfo(n, .15))


def amb_market(n):
    out = amb_crowd(n) * .8
    for _ in range(int(n / SR / 6)): a = bell()[:int(.6 * SR)] * .5; i = int(rng.uniform(0, max(1, n - len(a)))); out[i:i + len(a)] += a[:n - i]
    return out


def amb_cave(n):
    out = lp(rng.standard_normal(n), 140) * .45 * _lfo(n, .08) + amb_wind(n, .12)
    for _ in range(int(n / SR / 1.7) + 1):
        f = rng.uniform(900, 2200); a = np.sin(2 * np.pi * f * _t(.5)) * np.exp(-_t(.5) * 14) * .3; i = int(rng.uniform(0, max(1, n - len(a)))); out[i:i + len(a)] += a[:n - i]
        out[i + int(.18 * SR):i + int(.18 * SR) + len(a)] += (a * .35)[:max(0, n - i - int(.18 * SR))] if i + int(.18 * SR) < n else 0
    return out


def amb_battle(n):
    out = amb_crowd(n) * 1.1
    for _ in range(int(n / SR * 2.4) + 1): a = sword_clash() * rng.uniform(.3, .8); i = int(rng.uniform(0, max(1, n - len(a)))); out[i:i + len(a)] += a[:n - i]
    return out


def amb_forest(n): return amb_birds(n) * .8 + amb_wind(n, .35) * .6
def amb_caravan(n): return amb_desert_wind(n) * .55 + _tile(camel_walk(2.0), n) * .7 + _bells(n)
def amb_space(n): t = np.arange(n) / SR; return (np.sin(2 * np.pi * 55 * t) * .3 + np.sin(2 * np.pi * 82.4 * t + 1) * .22 + np.sin(2 * np.pi * 110.3 * t) * .12) * (.6 + .4 * _lfo(n, .06)) + lp(rng.standard_normal(n), 300) * .08
def amb_hall(n): return amb_fire(n) * .6 + lp(rng.standard_normal(n), 120) * .25 * _lfo(n, .07)
def amb_water(n): x = rng.standard_normal(n); return bp(x, 400, 2400) * (.4 + .6 * lp(np.abs(rng.standard_normal(n)), 10)) * .55


def _tile(a, n): k = int(np.ceil(n / len(a))); return np.tile(a, k)[:n]
def _bells(n):
    out = np.zeros(n)
    for _ in range(int(n / SR / 2.2) + 1): a = bell()[:int(.45 * SR)] * .18; i = int(rng.uniform(0, max(1, n - len(a)))); out[i:i + len(a)] += a[:n - i]
    return out


AMB = dict(wind=amb_wind, desert_wind=amb_desert_wind, birds=amb_birds, waves=amb_waves, rain=amb_rain, thunder=amb_thunder, crickets=amb_crickets, fire=amb_fire, crowd=amb_crowd,
           market=amb_market, cave=amb_cave, battle=amb_battle, forest=amb_forest, caravan=amb_caravan, space=amb_space, hall=amb_hall, water=amb_water)
AMB_LEVEL = dict(thunder=1.0, battle=1.0, rain=.9, crickets=.8, fire=.8)   # relative level (1 = default)

SET_AMB = dict(river=['water', 'birds'], landing=['waves', 'wind'], walled_city=['wind', 'birds'], mosque=['hall'], berber_camp=['desert_wind'], alcatraz=['waves', 'wind'], cell=['hall'], catwalk=['hall'], prison=['hall'], desert=['desert_wind'], mountains=['wind'], oasis=['birds', 'water'], sea=['waves', 'wind'], forest=['forest'], ancient=['desert_wind'], castle=['wind'], hall=['hall'],
               village=['market'], souq=['market'], cave=['cave'], space=['space'], battlefield=['battle', 'wind'], street=[], table=[], map=[])
WEATHER_AMB = dict(rain=['rain'], storm=['rain', 'thunder'], snow=['wind'], sandstorm=['desert_wind', 'wind'], fog=['wind'], fireflies=['crickets'], embers=['fire'], birds=['birds'], smoke=['fire'])


def ambience_for(spec, time_of_day, kind):
    """Which ambience beds a shot gets. Explicit "ambience" in the shot wins ("none" = silence)."""
    a = spec.get("ambience")
    if a == "none" or a is False: return []
    if a: return [a] if isinstance(a, str) else list(a)
    if kind in ("title", "quote", "outro", "counter", "icon", "list", "versus", "chart", "table", "timeline", "portrait", "image"): return []
    s = spec.get("set") or {"caravan": "desert", "battle": "battlefield"}.get(kind, "")
    out = list(SET_AMB.get(s, []))
    if kind == "caravan": out = ['caravan']
    if kind == "battle": out = ['battle']
    w = spec.get("weather"); w = w.get("type") if isinstance(w, dict) else w
    out += WEATHER_AMB.get(w, [])
    if time_of_day == "night" and s in ('river', 'berber_camp', 'walled_city', 'desert', 'mountains', 'oasis', 'forest', 'village', 'ancient', 'castle', 'caravan') and 'crickets' not in out and kind != 'battle': out.append('crickets')
    seen = []; [seen.append(x) for x in out if x not in seen]; return seen



def music_lament(L, mutes):
    """4.18 lament: a slow oud alone over a low drone, long ney sighs, no drums (loss, exile, the river)."""
    bpm = 52; beat = 60 / bpm; bar = 4 * beat; root = 50; out = np.zeros((int((L + 3) * SR), 2)); t = 0.0; bi = 0; r = np.random.default_rng(11)
    SAD = [[4, None, 3, 2, None, 1, None, 0], [0, None, 1, None, 2, 1, 0, None], [2, 3, None, 2, 1, None, 0, None], [5, None, 4, 3, None, 2, 1, None]]
    while t < L:
        muted = any(a - bar * .5 < t < b - .1 for a, b in mutes)
        if not muted:
            place(out, pad([hz(root - 12), hz(root - 5)], bar * .99, .055, 60, 1100, .25), t, 1.0, -.1)
            if bi % 2 == 0:
                ph = SAD[int(r.integers(len(SAD)))]
                for i, deg in enumerate(ph):
                    if deg is not None: place(out, oud(hz(root + 12 + HIJAZ[deg]), 1.8, .24), t + i * beat / 2, 1.0, -.2 + .05 * i)
            if bi % 4 == 3: place(out, ney(hz(root + 24 + HIJAZ[[2, 1, 3, 0][(bi // 4) % 4]]), bar * 1.8, .2), t + .2, 1.0, .3)
        t += bar; bi += 1
    return out


def music_war(L, mutes):
    """4.18 war: a low drone, frame drums and big dums on every beat, oud tremolo phrases (armies, the charge, the battle)."""
    bpm = 92; beat = 60 / bpm; e8 = beat / 2; bar = 4 * beat; root = 45; out = np.zeros((int((L + 3) * SR), 2)); t = 0.0; bi = 0; r = np.random.default_rng(5)
    while t < L:
        muted = any(a - bar * .5 < t < b - .1 for a, b in mutes)
        if not muted:
            place(out, pad([hz(root - 12), hz(root - 5), hz(root)], bar * .99, .07, 50, 900, .3), t, 1.0, 0.0)
            for i in range(4): place(out, dum(.62 if i % 2 == 0 else .45), t + i * beat, 1.0, 0.0)
            for i in range(8):
                if i % 2: place(out, tek(.2), t + i * e8, 1.0, .25)
            if bi % 4 == 3:
                for i in range(4): place(out, dum(.5), t + 3 * beat + i * e8 / 2, 1.0, -.1)   # a roll into the next phrase
            if bi % 2 == 1:
                ph = PHRASES[int(r.integers(len(PHRASES)))]
                for i, deg in enumerate(ph):
                    if deg is not None:
                        for k in range(3): place(out, oud(hz(root + 12 + HIJAZ[deg]), .3, .16), t + i * e8 + k * e8 / 3, 1.0, -.2)   # tremolo
        t += bar; bi += 1
    return out
