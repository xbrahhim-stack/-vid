import subprocess, sys
import numpy as np
from . import sound as S
from .ep01_open import V, DUR


def load_voice(p):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 's16le', '-ac', '1', '-ar', str(S.SR), '-'], capture_output=True).stdout
    return np.frombuffer(r, np.int16).astype(float) / 32768


def build(voice_path, out, t_end=31.0):
    v = load_voice(voice_path)[:int(t_end * S.SR)]; d = DUR
    amb = S.city_ambience(d); cut = int(3.0 * S.SR)
    amb_before = amb.copy(); amb_before[cut:] *= np.linspace(1, .25, len(amb) - cut) ** 2
    tracks = [(amb_before, 0, .18, 0), (S.wind(d), 0, .07, .2)]
    for t0, f, pan in ((.6, 420, -.5), (1.9, 380, .6)): tracks.append((S.horn(.5, f), t0, .05, pan))
    tracks.append((S.power_down(), 2.95, .5, 0))
    tracks += [(S.error_beep(), V + 5.0, .18, .1), (S.error_beep(), V + 6.6, .18, .1)]
    # music: a dark drone from the blackout, dropping out for the realisation, a sub hit on "72 hours"
    dr = S.drone(d - 3.4, 55); fade = np.ones(len(dr)); a, b = int((26.0 - 3.4) * S.SR), int((28.2 - 3.4) * S.SR)
    fade[a:b] = np.linspace(1, .05, b - a); fade[b:] = .05; fade[:int(2 * S.SR)] *= np.linspace(0, 1, int(2 * S.SR))
    tracks.append((dr * fade, 3.4, .11, 0))
    tracks.append((S.heartbeat(4.0), 26.0, .25, 0))
    tracks.append((S.sub_hit(), V + 25.4, .5, 0))
    tail = S.drone(6.0, 41.2, rise=1.0, seed=5) * np.linspace(0, 1, int(6 * S.SR)) ** 1.5; tail[-int(1.2 * S.SR):] *= np.linspace(1, 0, int(1.2 * S.SR))
    tracks.append((tail, 30.0, .13, 0))
    tracks.append((v, V, 1.0, 0))
    S.mix_to_wav(out, tracks, d)


if __name__ == '__main__':
    build(sys.argv[1], sys.argv[2])
