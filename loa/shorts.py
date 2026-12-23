"""LAST ONE ALIVE - three vertical Shorts (1080x1920) cut from Episode 01.

Each Short re-renders the episode's own shots (same character, same timing, same soundtrack) into a square
scene block that is reframed per shot for vertical viewing, with a blurred extension of the scene above and
below, a title band, word-timed English captions and one channel end card in the final seconds.

  python3 -m loa.shorts stills <short 1|2|3> <dir> t,t,...     (t = seconds inside the Short)
  python3 -m loa.shorts video  <short 1|2|3> out.mp4 [f0 f1]    (video only, frame range)
  python3 -m loa.shorts audio  <short 1|2|3> out.wav <mix.wav> <bg.wav>
"""
import json, math, os, subprocess, sys, wave
import numpy as np, skia
from . import ep01 as E
from . import ep01_open as OPEN
from . import sets as S
from .world import W, H, grain, K, ease, lerp
from .char import fill, stroke, col

VW, VH, FPS = 1080, 1920, 30
SC = 1.125                                   # source render scale: 960 source units -> 1080 px
BLOCK_Y = 270                                # square scene block 1080x1080 at y 270..1350
SRC_Y0 = 60                                  # visible source area (inside the letterbox): y 60..1020
LIME = '#C9DB5C'
PIC = '/root/.claude/uploads/ebf8105e-1571-5596-b67e-ce21b277b982/97ed42ce-image.png'
TRANSCRIPT = '/tmp/claude-0/s/417563996474/scratchpad/loa/transcript.json'


def tf(name, style=skia.FontStyle.Bold()):
    return skia.Typeface(name, style)


BLACK = tf('Inter Display', skia.FontStyle(900, 5, skia.FontStyle.kUpright_Slant))
SEMI = tf('Inter', skia.FontStyle(600, 5, skia.FontStyle.kUpright_Slant))
MONO = tf('DejaVu Sans Mono')

# ---------------------------------------------------------------- the three Shorts
# segments: (t0, t1) in episode output time, played back to back; 'hold' = last shot index allowed (the tail
# keeps playing that shot instead of cutting to the next one); 'mix_end' = where narration audio stops and the
# background-only stem takes over; 'card' = local time the end card fades in.


def shot_index(fn_name):
    for i, (_, f) in enumerate(E.SHOTS):
        if getattr(f, '__name__', '') == fn_name: return i
    raise KeyError(fn_name)


def shot_at(vt):
    for i, (a, _) in enumerate(E.SHOTS):
        b = E.SHOTS[i + 1][0] if i + 1 < len(E.SHOTS) else 1e9
        if a + E.Q <= vt < b + E.Q: return i
    return 0


SHORTS = {
    1: dict(name='Short_01_Blackout', title='THE ENTIRE CITY LOST POWER…', opening=True,
            segs=[(0.9, 36.6)], mix_end=33.9, countdown=False),
    2: dict(name='Short_02_No_Water', title='YOU HAVE NO WATER. NOW WHAT?',
            segs=[(108.6, 138.7)], mix_end=135.2, hold=shot_at(131.7 + .4 + .01), day=('DAY 2', 48.0, 2.3)),
    3: dict(name='Short_03_Last_Chance', title='WOULD YOU LEAVE YOUR HOME?',
            segs=[(213.1, 226.65), (234.2, 241.05), (254.8, 269.75)], mix_end=266.15, hold=shot_at(259.3 + .4 + .01)),
}

# per-shot reframing: fx = source x at the centre of the vertical frame (a pair pans across the shot), z = zoom
FRAME = {}


def reframe(key, fx, z=1.0): FRAME[key] = (fx, z)


# opening cuts
for k, v in dict(wide=(960, 1.0), phone_med=(1010, 1.0), phone_insert=(960, 1.0), face1=(960, 1.0), ots=(960, 1.0),
                 traffic=(960, 1.0), street=(980, 1.0), window_side=(960, 1.0), face2=(960, 1.0), skyline=(960, 1.0), final=(960, 1.0)).items():
    reframe(k, *v)


# episode shots (by function name) whose subject sits off-centre
reframe('sh_lock', 1300); reframe('sh_abandoned', 1060); reframe('sh_fallen', 860)


def local_frames(n):
    """Map Short-local frame index -> (episode time, segment index)."""
    out = []
    for si, (a, b) in enumerate(SHORTS[n]['segs']):
        k = int(round((b - a) * FPS))
        out += [(a + i / FPS, si) for i in range(k)]
    return out


def seg_starts(n):
    s, acc = [], 0.0
    for a, b in SHORTS[n]['segs']: s.append((a, b, acc)); acc += b - a
    return s, acc


def to_local(n, t):
    for a, b, acc in seg_starts(n)[0]:
        if a <= t < b: return acc + (t - a)
    return None


# ---------------------------------------------------------------- scene (episode shot without its overlays)
def scene(c, n, t):
    sh = SHORTS[n]
    if sh.get('opening'):
        OPEN.frame(c, min(t, 35.99))
        name = next(nm for a, b, nm in OPEN.CUTS if a <= min(t, 35.99) < b)
        return FRAME.get(name, (960, 1.0))
    vt = t - E.V; i = shot_at(vt)
    if sh.get('hold') is not None and i > sh['hold']: i = sh['hold']
    a = E.SHOTS[i][0] + E.Q; b = (E.SHOTS[i + 1][0] + E.Q) if i + 1 < len(E.SHOTS) else E.VOICE_END + 3.0
    lt = vt - a; u = min(1.0, lt / max(.1, b - a)); f = E.SHOTS[i][1]
    c.save(); f(c, t, u, lt); c.restore(); grain(c, t, .8)
    fx, z = FRAME.get(i, FRAME.get(getattr(f, '__name__', ''), (960, 1.0)))
    if isinstance(fx, tuple): fx = lerp(fx[0], fx[1], ease(u))
    return fx, z


# ---------------------------------------------------------------- captions
def words():
    d = json.load(open(TRANSCRIPT)); ws = []
    for s in d:
        for w in s['words']:
            txt = w['w'].strip()
            if not txt: continue
            if abs(w['s'] - 23.78) < .01 and txt == 'nothing.': continue           # not in the recording (checked)
            if ws and txt.strip('.,!?').lower() == ws[-1][0].strip('.,!?').lower() and w['s'] - ws[-1][2] < .05: continue   # doubled word
            ws.append([txt, w['s'], w['e']])
    ws[0][0] = 'The'
    for i in range(len(ws) - 1):   # parts of the transcript came without punctuation: end a sentence before a capital
        nxt = ws[i + 1][0]
        if ws[i][0][-1] not in '.,!?' and nxt[0].isupper() and nxt not in ('I',) and not nxt[0].isdigit(): ws[i][0] += '.'
    for w in ws:   # display when the word is actually heard (whisper starts include the preceding pause)
        w[1] = E.V + max(w[1], w[2] - .42); w[2] = E.V + w[2]
    return ws


def chunks(n):
    """Caption chunks in Short-local time: [(t0, t1, [(word, ws, we), ...])]."""
    sh = SHORTS[n]; out, cur = [], []
    mix_end = sh['mix_end']
    keep = [w for w in words() if to_local(n, w[1]) is not None and to_local(n, w[2] - .01) is not None and w[2] <= mix_end + .05]
    for w in keep:
        lw = (w[0], to_local(n, w[1]), to_local(n, w[2] - .01) + .01)
        txt = ' '.join(x[0] for x in cur + [lw])
        if cur and (len(cur) >= 4 or len(txt) > 20 or lw[1] - cur[-1][2] > .5): out.append(cur); cur = []
        cur.append(lw)
        if w[0][-1] in '.,!?': out.append(cur); cur = []
    if cur: out.append(cur)
    res = []
    for i, ch in enumerate(out):
        t0 = ch[0][1]; t1 = ch[-1][2] + .35
        if i + 1 < len(out): t1 = min(t1, out[i + 1][0][1])
        res.append((t0, t1, ch))
    return res


def draw_caption(c, lt, chs, y=1440):
    for t0, t1, ch in chs:
        if not (t0 <= lt < t1): continue
        f = skia.Font(BLACK, 76); f.setEdging(skia.Font.Edging.kAntiAlias)
        parts = [w[0].upper() for w in ch]; space = f.measureText(' ')
        ws_ = [f.measureText(p) for p in parts]; tw = sum(ws_) + space * (len(parts) - 1)
        while tw > 980: f.setSize(f.getSize() - 4); ws_ = [f.measureText(p) for p in parts]; space = f.measureText(' '); tw = sum(ws_) + space * (len(parts) - 1)
        pop = .86 + .14 * ease(min(1, (lt - t0) / .09))
        c.save(); c.translate(VW / 2, y); c.scale(pop, pop)
        x = -tw / 2
        cur = max([k for k, w in enumerate(ch) if w[1] <= lt] or [-1])   # only the word being spoken is lit
        for k, ((p, wdt), w) in enumerate(zip(zip(parts, ws_), ch)):
            on = k == cur
            c.drawString(p, x, 0, f, stroke(14, '#000000', 255))
            c.drawString(p, x, 0, f, fill(LIME if on else '#FFFFFF'))
            x += wdt + space
        c.restore()


# ---------------------------------------------------------------- bands, card
def wrap(text, font, maxw):
    lines, cur = [], ''
    for w in text.split():
        t = (cur + ' ' + w).strip()
        if font.measureText(t) <= maxw or not cur: cur = t
        else: lines.append(cur); cur = w
    return lines + [cur]


def draw_title(c, text, a):
    if a <= 0: return
    f = skia.Font(BLACK, 66); lines = wrap(text, f, 900)
    y = 128 if len(lines) == 1 else 104
    for i, ln in enumerate(lines):
        tw = f.measureText(ln); yy = y + i * 78
        c.drawString(ln, VW / 2 - tw / 2, yy, f, stroke(10, '#000000', int(200 * a)))
        c.drawString(ln, VW / 2 - tw / 2, yy, f, fill('#F2EEDF', int(255 * a)))
    c.drawRect(skia.Rect(VW / 2 - 60, 226, VW / 2 + 60, 232), fill(LIME, int(255 * a)))


_pic = None


def pic():
    global _pic
    if _pic is None:
        from PIL import Image
        im = Image.open(PIC).convert('RGB').resize((400, 400), Image.LANCZOS)
        a = np.dstack([np.asarray(im), np.full((400, 400), 255, np.uint8)])
        _pic = skia.Image.fromarray(np.ascontiguousarray(a), colorType=skia.kRGBA_8888_ColorType)
    return _pic


def draw_card(c, a):
    """End card in the title band: channel picture, channel name, one call to action."""
    if a <= 0: return
    R = 92; name_f = skia.Font(BLACK, 62); cta_f = skia.Font(SEMI, 31)
    cta = 'WATCH THE FULL STORY — LINKED VIDEO'
    tw = max(name_f.measureText('LAST ONE ALIVE'), cta_f.measureText(cta))
    gw = 2 * R + 34 + tw; x0 = VW / 2 - gw / 2; cy = 140
    rise = 14 * (1 - ease(min(1.0, a)))
    c.save(); c.translate(0, rise)
    c.drawRect(skia.Rect(0, 0, VW, BLOCK_Y), fill('#07080A', int(150 * a)))
    # picture, clipped to a circle, with a lime ring
    c.save(); p = skia.Path(); p.addCircle(x0 + R, cy, R); c.clipPath(p, doAntiAlias=True)
    pt = skia.Paint(AntiAlias=True); pt.setAlphaf(a)
    c.drawImageRect(pic(), skia.Rect(x0, cy - R, x0 + 2 * R, cy + R), skia.SamplingOptions(skia.FilterMode.kLinear), pt); c.restore()
    c.drawCircle(x0 + R, cy, R + 3, stroke(5, LIME, int(255 * a)))
    tx = x0 + 2 * R + 34
    c.drawString('LAST ONE ALIVE', tx, cy - 6, name_f, fill('#F2EEDF', int(255 * a)))
    c.drawRect(skia.Rect(tx, cy + 14, tx + 90, cy + 19), fill(LIME, int(255 * a)))
    c.drawString(cta, tx, cy + 62, cta_f, fill(LIME, int(255 * a)))
    c.restore()


def day_card(c, name, hrs, a, t):
    if a <= 0: return
    c.drawRect(skia.Rect(0, BLOCK_Y, VW, BLOCK_Y + 1080), fill('#000000', int(205 * a)))
    f = skia.Font(BLACK, 110); tw = f.measureText(name)
    c.drawString(name, VW / 2 - tw / 2, BLOCK_Y + 470, f, fill('#E8E2D0', int(255 * a)))
    c.save(); c.translate(VW / 2 - W / 2 * 1.0, BLOCK_Y + 650 - 640); S.countdown(c, t, hrs, y=640, size=120, a=int(255 * a), big=True); c.restore()


# ---------------------------------------------------------------- compose one vertical frame
class Composer:
    def __init__(self, n):
        self.n = n; self.sh = SHORTS[n]
        self.src = skia.Surface(int(W * SC), int(H * SC)); self.small = skia.Surface(108, 192)
        self.out = skia.Surface(VW, VH); self.chs = chunks(n); _, self.total = seg_starts(n)
        self.card_at = self.total - (self.total - to_local(n, self.sh['mix_end'])) - .3

    def frame(self, lt, t):
        sc = self.src.getCanvas(); sc.clear(skia.Color(0, 0, 0)); sc.save(); sc.scale(SC, SC)
        fx, z = scene(sc, self.n, t); sc.restore()
        img = self.src.makeImageSnapshot()
        cw = 960.0 / z; fx = max(cw / 2, min(W - cw / 2, fx))
        y0 = SRC_Y0 + (960 - cw) / 2
        srect = skia.Rect((fx - cw / 2) * SC, y0 * SC, (fx + cw / 2) * SC, (y0 + cw) * SC)
        c = self.out.getCanvas(); c.clear(skia.Color(0, 0, 0))
        # blurred extension of the same scene behind the bands
        s = self.small.getCanvas(); s.clear(skia.Color(0, 0, 0))
        bw = 192 * W / 960.0; s.drawImageRect(img, skia.Rect(54 - bw * fx / W, 0, 54 - bw * fx / W + bw, 192 * H / 960.0), skia.SamplingOptions(skia.FilterMode.kLinear))
        p = skia.Paint(); p.setImageFilter(skia.ImageFilters.Blur(30, 30))
        c.drawImageRect(self.small.makeImageSnapshot(), skia.Rect(-40, -40, VW + 40, VH + 40), skia.SamplingOptions(skia.FilterMode.kLinear), p)
        c.drawRect(skia.Rect(0, 0, VW, VH), fill('#000000', 150))
        # the reframed scene
        c.drawRect(skia.Rect(0, BLOCK_Y - 6, VW, BLOCK_Y + 1086), fill('#000000', 120))
        c.drawImageRect(img, srect, skia.Rect(0, BLOCK_Y, VW, BLOCK_Y + 1080), skia.SamplingOptions(skia.CubicResampler.Mitchell()))
        # countdown in the scene corner (as in the episode)
        vt = t - E.V
        day = self.sh.get('day'); dk = 0.0
        if day: dk = 1.0 if lt < day[2] - .4 else max(0.0, (day[2] - lt) / .4)
        if self.sh.get('countdown', True) and dk < 1:
            c.save(); c.translate(VW - 40 - (W - 70) * .75, BLOCK_Y + 30); c.scale(.75, .75)
            S.countdown(c, t, E.hours_left(vt), y=60, a=int(200 * (1 - dk))); c.restore()
        if day: day_card(c, day[0], day[1], dk, t)
        # title, captions, end card
        ca = ease(K(lt, self.card_at, .6)) * (1 - K(lt, self.total - .5, .5))
        draw_title(c, self.sh['title'], (1 - ease(K(lt, self.card_at - .1, .4))))
        draw_caption(c, lt, self.chs)
        draw_card(c, ca)
        fi = 1 - K(lt, 0, .25); fo = K(lt, self.total - .45, .45)
        if fi > 0 or fo > 0: c.drawRect(skia.Rect(0, 0, VW, VH), fill('#000000', int(255 * max(fi * .0, fo * .85))))
        return self.out


def render_video(n, out, f0=0, f1=None):
    fr = local_frames(n); f1 = len(fr) if f1 is None else min(f1, len(fr))
    comp = Composer(n)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{VW}x{VH}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in range(f0, f1):
        t, _ = fr[i]; s = comp.frame(i / FPS, t); p.stdin.write(s.makeImageSnapshot().toarray().tobytes())
        if (i - f0) % 150 == 0: print(f'{i - f0}/{f1 - f0}', flush=True)
    p.stdin.close(); p.wait()


def render_stills(n, d, ts):
    from PIL import Image
    fr = local_frames(n); comp = Composer(n)
    for lt in ts:
        i = min(len(fr) - 1, int(round(lt * FPS))); s = comp.frame(lt, fr[i][0])
        Image.fromarray(s.makeImageSnapshot().toarray()[..., [2, 1, 0]]).save(f'{d}/s{n}_{lt:05.2f}.jpg', quality=88)


# ---------------------------------------------------------------- audio
def rd(p):
    w = wave.open(p); sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float).reshape(-1, 2) / 32768
    return x, sr


def render_audio(n, out, mix_p, bg_p):
    mix, sr = rd(mix_p); bg, _ = rd(bg_p); sh = SHORTS[n]; me = sh['mix_end']
    pieces = []
    for a, b in sh['segs']:
        if b <= me: pieces.append(mix[int(a * sr):int(b * sr)])
        elif a >= me: pieces.append(bg[int(a * sr):int(b * sr)])
        else:   # narration up to mix_end, then the background alone, joined with a short crossfade
            x = mix[int(a * sr):int(b * sr)].copy(); y = bg[int(a * sr):int(b * sr)]
            k = int((me - a) * sr); m = int(.25 * sr); r = np.clip((np.arange(len(x)) - k) / m, 0, 1)[:, None]
            pieces.append(x * (1 - r) + y * r)
    # join segments with a 60 ms crossfade so the cuts never click
    m = int(.06 * sr); outa = pieces[0]
    for p in pieces[1:]:
        r = np.linspace(0, 1, m)[:, None]
        outa = np.concatenate([outa[:-m], outa[-m:] * (1 - r) + p[:m] * r, p[m:]])
    n_ = len(outa); fi = int(.08 * sr); fo = int(1.2 * sr)
    outa[:fi] *= np.linspace(0, 1, fi)[:, None]; outa[-fo:] *= np.linspace(1, 0, fo)[:, None] ** 1.5
    with wave.open(out, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(outa, -1, 1) * 32767).astype(np.int16).tobytes())


if __name__ == '__main__':
    cmd, n = sys.argv[1], int(sys.argv[2])
    if cmd == 'stills': render_stills(n, sys.argv[3], [float(x) for x in sys.argv[4].split(',')])
    elif cmd == 'video': render_video(n, sys.argv[3], *(int(x) for x in sys.argv[4:6]))
    elif cmd == 'audio': render_audio(n, sys.argv[3], sys.argv[4], sys.argv[5])
    elif cmd == 'captions':
        for t0, t1, ch in chunks(n): print(f'{t0:6.2f}-{t1:6.2f}', ' '.join(w[0] for w in ch))
