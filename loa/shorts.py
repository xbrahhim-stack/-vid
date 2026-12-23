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
from .world import W, H, grain, K, ease, lerp, lgrad, blur
from .char import fill, stroke, col

VW, VH, FPS = 1080, 1920, 30
SC = 2.0                                     # source render scale: a 607x1080-unit 9:16 window -> 1080x1920 at zoom 1.125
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
            segs=[(0.9, 33.9), (33.9, 37.4, ('skyline', 1.2))], mix_end=33.9, countdown=False),
    2: dict(name='Short_02_No_Water', title='YOU HAVE NO WATER. NOW WHAT?',
            segs=[(108.6, 135.3), (135.3, 138.7, (shot_index('sh_knock'), 1.6))], mix_end=135.2, day=('DAY 2', 48.0, 2.3)),
    3: dict(name='Short_03_Last_Chance', title='WOULD YOU LEAVE YOUR HOME?',
            segs=[(213.1, 226.65), (234.2, 241.05), (254.8, 266.15), (266.15, 269.75, (shot_index('sh_fallen'), 1.5))], mix_end=266.15),
}

# per-shot reframing: fx = source x at the centre of the vertical frame (a pair pans across the shot), z = zoom
FRAME = {}


def reframe(key, fx, fy=540, z=1.0): FRAME[key] = (fx, fy, z)


# opening cuts (vertical 9:16 window = 607 x 1080 source units at zoom 1)
reframe('wide', (900, 1060)); reframe('phone_med', 1010); reframe('phone_insert', 960); reframe('face1', 960); reframe('ots', 620)
reframe('traffic', 930); reframe('street', (620, 1420)); reframe('window_side', 1330); reframe('face2', 960); reframe('skyline', (820, 1100))
reframe('final', 960)
# episode shots (by function name) whose subject sits off-centre
reframe('sh_lock', 1350); reframe('sh_abandoned', 1060); reframe('sh_fallen', 840); reframe('sh_decide', 1100); reframe('sh_sofa', 1180); reframe('sh_sign', (800, 1330))


def local_frames(n):
    """Map Short-local frame index -> (episode time, segment index)."""
    out = []
    for si, sg in enumerate(SHORTS[n]['segs']):
        a, b = sg[0], sg[1]
        k = int(round((b - a) * FPS))
        out += [(a + i / FPS, si) for i in range(k)]
    return out


def seg_starts(n):
    s, acc = [], 0.0
    for sg in SHORTS[n]['segs']: a, b = sg[0], sg[1]; s.append((a, b, acc)); acc += b - a
    return s, acc


def to_local(n, t):
    for a, b, acc in seg_starts(n)[0]:
        if a <= t < b: return acc + (t - a)
    return None


# ---------------------------------------------------------------- scene (episode shot without its overlays)
def open_scene(c, t):
    """The opening cuts exactly as in the episode, without the letterbox and fade (the vertical frame uses the full height)."""
    t = min(t, 35.99)
    for a, b, name in OPEN.CUTS:
        if a <= t < b: break
    if name == 'wide': OPEN.s_wide(c, t, a, b)
    elif name == 'phone_med': OPEN.s_phone_med(c, t, a, b)
    elif name == 'phone_insert': OPEN.big_phone(c, t, a, b)
    elif name == 'face1': OPEN.s_face(c, t, a, b, 'worried', 'worried', 0)
    elif name == 'ots': OPEN.s_ots(c, t, a, b)
    elif name == 'traffic': OPEN.s_traffic(c, t, a, b)
    elif name == 'street': OPEN.s_street(c, t, a, b)
    elif name == 'window_side': OPEN.s_window_side(c, t, a, b)
    elif name == 'face2': OPEN.s_face(c, t, a, b, 'neutral', 'scared', .6)
    elif name == 'skyline': OPEN.s_skyline(c, t, a, b)
    else: OPEN.s_final(c, t, a, b)
    grain(c, t, .8)
    return name, min(1.0, (t - a) / (b - a))


def scene(c, n, t, si=0):
    """Draw the episode shot at time t (source coordinates); return its vertical framing (fx, fy, zoom)."""
    sh = SHORTS[n]
    if sh.get('opening'):
        seg = sh['segs'][si]
        if len(seg) > 2:   # forced cut for the end card tail
            a0 = next(a for a, b, nm in OPEN.CUTS if nm == seg[2][0]); t = a0 + seg[2][1] + (t - seg[0])
        name, u = open_scene(c, t); key = name
    else:
        seg = sh['segs'][si]; vt = t - E.V
        if len(seg) > 2:   # forced shot: keep playing one chosen shot (for the end card tail)
            i, lt0 = seg[2]; a = E.SHOTS[i][0] + E.Q; lt = lt0 + (t - seg[0]); b = a + 1e3
        else:
            i = shot_at(vt)
            if sh.get('hold') is not None and i > sh['hold']: i = sh['hold']
            a = E.SHOTS[i][0] + E.Q; b = (E.SHOTS[i + 1][0] + E.Q) if i + 1 < len(E.SHOTS) else E.VOICE_END + 3.0
            lt = vt - a
        u = min(1.0, lt / max(.1, b - a)); f = E.SHOTS[i][1]
        c.save(); f(c, E.V + a + lt, u, lt); c.restore(); grain(c, E.V + a + lt, .8)
        key = i if i in FRAME else getattr(f, '__name__', '')
    fx, fy, z = FRAME.get(key, (960, 540, 1.0))
    if isinstance(fx, tuple): fx = lerp(fx[0], fx[1], ease(u))
    if isinstance(z, tuple): z = lerp(z[0], z[1], ease(u))
    return fx, fy, z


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


def draw_caption(c, lt, chs, y=1400):
    for t0, t1, ch in chs:
        if not (t0 <= lt < t1): continue
        f = skia.Font(BLACK, 78)
        parts = [w[0].upper() for w in ch]
        def widths(): return [f.measureText(p) for p in parts], f.measureText(' ')
        ws_, space = widths(); tw = sum(ws_) + space * (len(parts) - 1)
        while tw > 960: f.setSize(f.getSize() - 4); ws_, space = widths(); tw = sum(ws_) + space * (len(parts) - 1)
        pop = .86 + .14 * ease(min(1, (lt - t0) / .09))
        c.save(); c.translate(VW / 2, y); c.scale(pop, pop)
        x = -tw / 2; cur = max([k for k, w in enumerate(ch) if w[1] <= lt] or [-1])   # only the word being spoken is lit
        for k, (p, wdt) in enumerate(zip(parts, ws_)):
            c.drawString(p, x, 6, f, blur(fill('#000000', 170), 10))
            c.drawString(p, x, 0, f, stroke(15, '#000000', 255))
            c.drawString(p, x, 0, f, fill(LIME if k == cur else '#FFFFFF'))
            x += wdt + space
        c.restore()


def wrap(text, font, maxw):
    lines, cur = [], ''
    for w in text.split():
        t = (cur + ' ' + w).strip()
        if font.measureText(t) <= maxw or not cur: cur = t
        else: lines.append(cur); cur = w
    return lines + [cur]


def S_fmt(hours):
    left = max(0, hours * 3600); return f'{int(left // 3600):02d}:{int(left % 3600 // 60):02d}:{int(left % 60):02d}'


def top_shade(c, a, h=470):
    if a > 0: c.drawRect(skia.Rect(0, 0, VW, h), lgrad(0, 0, 0, h, [('#000000', int(170 * a)), ('#000000', 0)]))


def draw_title(c, text, a):
    if a <= 0: return
    f = skia.Font(BLACK, 70); lines = wrap(text, f, 900)
    for i, ln in enumerate(lines):
        tw = f.measureText(ln); yy = 190 + i * 82
        c.drawString(ln, VW / 2 - tw / 2, yy + 5, f, blur(fill('#000000', int(160 * a)), 10))
        c.drawString(ln, VW / 2 - tw / 2, yy, f, stroke(11, '#000000', int(230 * a)))
        c.drawString(ln, VW / 2 - tw / 2, yy, f, fill('#F2EEDF', int(255 * a)))
    yl = 190 + (len(lines) - 1) * 82 + 34
    c.drawRect(skia.Rect(VW / 2 - 60, yl, VW / 2 + 60, yl + 7), fill(LIME, int(255 * a)))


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
    """End card at the top of the frame: channel picture, channel name, one call to action."""
    if a <= 0: return
    R = 100; name_f = skia.Font(BLACK, 66); cta_f = skia.Font(SEMI, 33)
    cta = 'WATCH THE FULL STORY — LINKED VIDEO'
    tw = max(name_f.measureText('LAST ONE ALIVE'), cta_f.measureText(cta))
    gw = 2 * R + 36 + tw; x0 = VW / 2 - gw / 2; cy = 250
    top_shade(c, a, 560)
    c.save(); c.translate(0, 16 * (1 - ease(min(1.0, a))))
    c.drawCircle(x0 + R, cy + 8, R + 6, blur(fill('#000000', int(150 * a)), 14))
    c.save(); p = skia.Path(); p.addCircle(x0 + R, cy, R); c.clipPath(p, doAntiAlias=True)
    pt = skia.Paint(AntiAlias=True); pt.setAlphaf(a)
    c.drawImageRect(pic(), skia.Rect(x0, cy - R, x0 + 2 * R, cy + R), skia.SamplingOptions(skia.FilterMode.kLinear), pt); c.restore()
    c.drawCircle(x0 + R, cy, R + 3, stroke(6, LIME, int(255 * a)))
    tx = x0 + 2 * R + 36
    for txt, f_, yy, colr in (('LAST ONE ALIVE', name_f, cy - 8, '#F2EEDF'), (cta, cta_f, cy + 62, LIME)):
        c.drawString(txt, tx, yy + 4, f_, blur(fill('#000000', int(170 * a)), 8)); c.drawString(txt, tx, yy, f_, fill(colr, int(255 * a)))
    c.drawRect(skia.Rect(tx, cy + 14, tx + 96, cy + 20), fill(LIME, int(255 * a)))
    c.restore()


def day_card(c, name, hrs, a, t):
    if a <= 0: return
    c.drawRect(skia.Rect(0, 0, VW, VH), fill('#000000', int(215 * a)))
    f = skia.Font(BLACK, 130); tw = f.measureText(name)
    c.drawString(name, VW / 2 - tw / 2, 860, f, fill('#E8E2D0', int(255 * a)))
    c.save(); c.translate(VW / 2 - W / 2, 1060 - 640); S.countdown(c, t, hrs, y=640, size=130, a=int(255 * a), big=True); c.restore()


# ---------------------------------------------------------------- compose one vertical frame
class Composer:
    def __init__(self, n):
        self.n = n; self.sh = SHORTS[n]
        self.src = skia.Surface(int(W * SC), int(H * SC)); self.out = skia.Surface(VW, VH)
        self.chs = chunks(n); _, self.total = seg_starts(n)
        self.card_at = to_local(n, self.sh['mix_end'] - 1e-3) - .3

    def frame(self, lt, t, si=0):
        sc = self.src.getCanvas(); sc.clear(skia.Color(0, 0, 0)); sc.save(); sc.scale(SC, SC)
        fx, fy, z = scene(sc, self.n, t, si); sc.restore()
        img = self.src.makeImageSnapshot()
        ch = H / z; cw = ch * VW / VH
        fx = max(cw / 2, min(W - cw / 2, fx)); fy = max(ch / 2, min(H - ch / 2, fy))
        srect = skia.Rect((fx - cw / 2) * SC, (fy - ch / 2) * SC, (fx + cw / 2) * SC, (fy + ch / 2) * SC)
        c = self.out.getCanvas(); c.clear(skia.Color(0, 0, 0))
        c.drawImageRect(img, srect, skia.Rect(0, 0, VW, VH), skia.SamplingOptions(skia.CubicResampler.Mitchell()))
        # readability shading for the captions (lower third) - the picture itself stays full frame
        c.drawRect(skia.Rect(0, 1180, VW, VH), lgrad(0, 1180, 0, 1560, [('#000000', 0), ('#000000', 110)]))
        vt = t - E.V
        day = self.sh.get('day'); dk = 0.0
        if day: dk = 1.0 if lt < day[2] - .4 else max(0.0, (day[2] - lt) / .4)
        ca = ease(K(lt, self.card_at, .6)) * (1 - K(lt, self.total - .5, .5))
        ta = 1 - ease(K(lt, 3.6, .5))                   # the title is the opening hook only
        top_shade(c, ta)
        ka = (1 - dk) * (1 - ease(K(lt, self.card_at - .1, .4))) * (1 - ta)
        if self.sh.get('countdown', True) and ka > 0:   # the running 72-hour countdown, as a small tag in the corner
            f = skia.Font(MONO, 40); txt = S_fmt(E.hours_left(vt)); tw = f.measureText(txt)
            x1, y0 = VW - 48, 150; r = skia.RRect.MakeRectXY(skia.Rect(x1 - tw - 32, y0, x1, y0 + 62), 14, 14)
            c.drawRRect(r, fill('#000000', int(150 * ka))); c.drawRRect(r, stroke(2, '#FF4A3A', int(160 * ka)))
            c.drawString(txt, x1 - tw - 16, y0 + 45, f, blur(fill('#FF4A3A', int(140 * ka)), 8)); c.drawString(txt, x1 - tw - 16, y0 + 45, f, fill('#E8E2D0', int(240 * ka)))
        if day: day_card(c, day[0], day[1], dk, t)
        draw_title(c, self.sh['title'], ta)
        draw_caption(c, lt, self.chs)
        draw_card(c, ca)
        fo = K(lt, self.total - .45, .45)
        if fo > 0: c.drawRect(skia.Rect(0, 0, VW, VH), fill('#000000', int(220 * fo)))
        return self.out


def render_video(n, out, f0=0, f1=None):
    fr = local_frames(n); f1 = len(fr) if f1 is None else min(f1, len(fr))
    comp = Composer(n)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{VW}x{VH}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in range(f0, f1):
        t, si = fr[i]; s = comp.frame(i / FPS, t, si); p.stdin.write(s.makeImageSnapshot().toarray().tobytes())
        if (i - f0) % 150 == 0: print(f'{i - f0}/{f1 - f0}', flush=True)
    p.stdin.close(); p.wait()


def render_stills(n, d, ts):
    from PIL import Image
    fr = local_frames(n); comp = Composer(n)
    for lt in ts:
        i = min(len(fr) - 1, int(round(lt * FPS))); s = comp.frame(lt, fr[i][0], fr[i][1])
        Image.fromarray(s.makeImageSnapshot().toarray()[..., [2, 1, 0]]).save(f'{d}/s{n}_{lt:05.2f}.jpg', quality=88)


# ---------------------------------------------------------------- audio
def rd(p):
    w = wave.open(p); sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float).reshape(-1, 2) / 32768
    return x, sr


def render_audio(n, out, mix_p, bg_p):
    mix, sr = rd(mix_p); bg, _ = rd(bg_p); sh = SHORTS[n]; me = sh['mix_end']
    pieces = []
    for sg in sh['segs']:
        a, b = sg[0], sg[1]
        if len(sg) > 2: pieces.append(bg[int(a * sr):int(b * sr)]); continue   # forced tail shot: its own times, music only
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
