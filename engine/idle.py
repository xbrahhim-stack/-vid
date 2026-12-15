"""Living idle motion (4.8): what a standing character does between the actions the story asks for.

  blinks   at uneven gaps (1.8-5.5 s), sometimes a double blink, with a half-closed frame on the way down and up,
           and one blink right after a pose / emotion change (people blink when they shift).
  breath   a slow chest rise (about 3.6 s a breath): the body stretches a little and lifts, faster while talking.
  weight   a slow shift from foot to foot: two slow waves mixed, so it never ticks like a metronome.
  glances  now and then the eyes look aside for half a second to a second, then come back (not while talking or gazing).
Every character has its own rhythm (seeded by its id), so a group never breathes in step.
TS_IDLE=0 (or "idle": false on the story, a shot or an actor) gives back the old motion exactly."""
import math, os, random
from functools import lru_cache

LIVE = os.environ.get("TS_IDLE", "1") != "0"
TAU = 2 * math.pi


@lru_cache(maxsize=512)
def _blinks(seed, upto):
    """Blink start times for one character, from 0 to `upto` s (deterministic: the same frame always looks the same)."""
    r = random.Random(seed * 7919 + 13); t = r.uniform(.3, 2.2); out = []
    while t < upto:
        out.append(t)
        if r.random() < .16: out.append(t + .26)          # double blink
        t += r.uniform(1.8, 5.5)
    return tuple(out)


def _seed(ph): return int(round(ph * 1000)) % 100003


def eyes_at(t, ph, base, t_change=None):
    """-> eyes state for this frame: base, 'half' or 'closed'."""
    if base == 'closed': return base
    marks = list(_blinks(_seed(ph), int(t) + 8))
    if t_change is not None and t_change > 0 and all(abs(b - (t_change + .12)) > .9 for b in marks):
        marks.append(t_change + .12)          # a blink on the change, unless one is already close (never a flurry of blinks)
    for b in marks:
        d = t - b
        if 0 <= d < .2:
            if .04 <= d < .14: return 'closed'
            return 'half' if base in ('dot', 'half') else base
    return base


def breath(t, ph, talking=False):
    """-> (lift px, stretch): chest rise as bob and a small vertical stretch (negative squash)."""
    per = 2.6 if talking else 3.6
    w = math.sin(TAU * t / per + ph * 2.1)
    return 1.6 + 1.6 * w, -.011 * (w + 1) / 2


def weight(t, ph):
    """-> (dx px, tilt deg): a slow foot-to-foot shift."""
    a = math.sin(TAU * t / 7.3 + ph) ; b = math.sin(TAU * t / 3.1 + ph * 1.7)
    return 2.6 * a + .9 * b, .9 * a + .45 * math.sin(TAU * t / 2.3 + ph * 2.9)


@lru_cache(maxsize=512)
def _glances(seed, upto):
    r = random.Random(seed * 104729 + 7); t = r.uniform(1.5, 4.0); out = []
    while t < upto:
        d = r.uniform(.5, 1.1); out.append((t, d, r.choice((-1, 1)) * r.uniform(.5, .9))); t += d + r.uniform(2.5, 6.5)
    return tuple(out)


def glance(t, ph):
    """-> pupil offset -1..1 (0 most of the time): quick move aside, hold, quick move back."""
    for a, d, v in _glances(_seed(ph), int(t) + 10):
        if a <= t <= a + d:
            u = min((t - a) / .08, 1.0, (a + d - t) / .08)
            return v * max(0.0, u)
    return 0.0
