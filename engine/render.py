"""Frame rendering: per-shot MP4 segments in parallel (resumable), contact sheets, concat."""
import hashlib, json, math, os, random, subprocess, sys, time
import numpy as np, skia
from .kit import *
from .timeline import Timeline
from .timing import load_audio
from . import shots as SH
from . import fastpix as FP
from . import atmos, i18n

_G = {}


class Env:
    """Voice loudness on the output clock -> mouth shapes (open/mid/closed held 3 frames)."""
    def __init__(self, tl, voice_path, cache=None):
        self.vis = None
        if cache and os.path.exists(cache):
            self.track = json.load(open(cache))
            if os.path.exists(cache + ".vis"): self.vis = json.load(open(cache + ".vis"))
            return
        x = load_audio(voice_path, 16000); sr = 16000; N = tl.total_frames; hop = sr / FPS
        rms = np.zeros(N); vo = np.zeros(N); vw = np.zeros(N)
        from . import lipsync4 as LS
        for (a, b, o) in tl.voice_segments():
            _s = x[int(a * sr):int(b * sr)]; _n = int(len(_s) / hop); _f0 = int(round(o * FPS))
            if _n > 0:
                _o, _w = LS.analyze(_s, sr, hop, _n)
                for _i in range(_n):
                    if 0 <= _f0 + _i < N: vo[_f0 + _i] = _o[_i]; vw[_f0 + _i] = _w[_i]
            seg = x[int(a * sr):int(b * sr)]; f0 = int(round(o * FPS)); n = int(len(seg) / hop)
            for i in range(n):
                f = f0 + i
                if 0 <= f < N: rms[f] = np.sqrt(np.mean(seg[int(i * hop):int((i + 1) * hop)] ** 2) + 1e-12)
        m = np.percentile(rms[rms > 0], 97) if (rms > 0).any() else 1.0; out = []; cur = 'closed'; held = 3
        for v in rms:
            tgt = 'open' if v > .45 * m else 'mid' if v > .14 * m else 'closed'
            if tgt != cur and held >= 3: cur = tgt; held = 0
            held += 1; out.append(cur)
        self.track = out; self.vis = [[round(float(a), 3), round(float(b), 3)] for a, b in zip(vo, vw)]
        if cache:
            json.dump(self.vis, open(cache + ".vis.tmp", "w")); os.replace(cache + ".vis.tmp", cache + ".vis")
            json.dump(out, open(cache + ".tmp", "w")); os.replace(cache + ".tmp", cache)

    def mouth(self, t):
        f = int(round(t * FPS)); return self.track[f] if 0 <= f < len(self.track) else 'closed'

    def vis_at(self, t):
        f = int(round(t * FPS)); return tuple(self.vis[f]) if self.vis and 0 <= f < len(self.vis) else None


def build_captions(P, story, tl, timing):
    """Burned-in captions on the output clock. story["captions"]: true | {"on": true, "size": 54, "bottom": 96, "highlight": true, "second": "subs_en.srt"}.
    The main line is the SRT you gave (word highlight follows the voice); "second" adds a translated line under it (bilingual video)."""
    cfg = story.get("captions")
    if not cfg: return None
    if cfg is True: cfg = {}
    if cfg.get("on") is False: return None
    units = []
    for sn in timing["sentences"]:
        a, b = tl.sent_span(sn["i"]); words = [(tl.out(w["t"]), w["w"]) for w in sn["words"]]; units.append((a, b, sn["text"], words))
    if cfg.get("mode") == "keywords":   # 4.11: only the key words of each unit, popping in as they are spoken (shorts)
        from .draft import key_words, find_number, clean
        from .story_ai import norm
        ku = []
        for (a, b, text, words) in units:
            num = find_number(text); keys = key_words(text, 2 if num else 3)
            if num: keys = [num["at"]] + keys[:2]
            want = {norm(clean(k)) for k in keys}; picked = [(tw, clean(w)) for tw, w in words if norm(clean(w)) in want]
            seen = set(); picked = [p_ for p_ in picked if not (p_[1] in seen or seen.add(p_[1]))][:3]
            if picked: ku.append((a, b, " ".join(w for _, w in picked), picked))
        units = ku
    cap = dict(cfg, units=units); sec = cfg.get("second")
    if sec:
        from .timing import parse_srt
        pth = sec if os.path.isabs(sec) else os.path.join(P, sec)
        if os.path.exists(pth):
            off = timing.get("offset", 0.0); cap["second_units"] = [(tl.out(max(0, a + off)), tl.out(max(0, b + off)), t) for a, b, t in parse_srt(pth)]
        else: print(f"WARNING: second caption file not found: {pth}")
    return cap


_LIGHT_MAPS = ("realistic", "real", "political", "stickman", "historical_paper", "historical", "paper", "modern", "واقعي", "سياسي", "تاريخي", "ورقي", "ستيكمان")


def _light_map(shot): return shot.spec.get("kind") == "geomap" and str(shot.spec.get("style", "modern")) in _LIGHT_MAPS


def _bloom_of(shot):
    """4.28: the bloom glow lifts light map colours toward white (a washed-out continent map): light maps get a little."""
    b = shot.spec.get("bloom")
    if b is not None: return float(b)
    if shot.spec.get("kind") == "geomap" and str(shot.spec.get("style", "modern")) in _LIGHT_MAPS: return .1
    return .4


def _vig_of(shot):
    """4.28: a strong vignette greys a light map's edges (the 'white fog' look): light maps get a gentle one."""
    if "vignette" in shot.spec: return float(shot.spec["vignette"])
    if shot.spec.get("kind") == "geomap" and str(shot.spec.get("style", "modern")) in _LIGHT_MAPS: return min(shot.vig, .12)
    return shot.vig


def _auto_face(cid, v):
    """4.28: story "auto_faces": true - each character the story did not give a face gets its own fixed one (from its id:
    the same in every shot and every part): a face shape and a nose. Roles and anything written by hand are kept."""
    v = dict(v)
    if v.get("role") or v.get("ref"): return v
    h = int(hashlib.md5(str(cid).encode()).hexdigest(), 16)
    if not any(k in v for k in ("face_shape", "head_w", "head_h")): v["face_shape"] = ("round", "long", "square", "narrow", "oval", "wide")[h % 6]
    if "nose" not in v: v["nose"] = ("round", "button", "long", "pointed", "big")[(h // 7) % 5]
    return v


def load_project(P):
    story = json.load(open(os.path.join(P, "story.json"), encoding="utf-8"))
    timing = json.load(open(os.path.join(P, "timing.json"), encoding="utf-8"))
    if story.get("context") == "auto":   # PRO 3.2: opt-in - apply the context fixes in memory before rendering (the file on disk is untouched)
        from . import context as _CX; story, _log = _CX.fix_story(story, timing)
        for _l in _log: print("context:", _l)
    from . import packs as _PK; _PK.load_for_project(P, story)   # 4.27: country / topic data packs (roles, cities, flags, factions, provinces)
    i18n.set_lang(story)
    from . import typo; typo.apply_theme(story)   # PRO 3.1: story.json "fonts" theme
    tl = Timeline(story, timing); tl.P = P; tl.captions = build_captions(P, story, tl, timing)
    fam_ = typo.font_families(story)   # 4.28: a designed video keeps to two families
    if len(fam_) > 3 and hasattr(tl, "warn"): tl.warn.append(f"the texts use {len(fam_)} font families ({', '.join(sorted(fam_))}); story \"look\": {{\"font_ar\", \"font_en\", \"accent\", \"strict\": true}} keeps the whole video to one pair.")
    cast = {k: make_look(_auto_face(k, v) if story.get("auto_faces") else v) for k, v in story.get("cast", {}).items()}
    for sh in story["shots"]:  # validate cast ids early
        ids = [d.get("id") for d in sh.get("chars", [])] + [sh.get("who")] + [sh.get(s, {}).get("who") for s in ("left", "right")]
        for i in ids:
            if i and i not in cast: raise SystemExit(f"shot uses unknown cast id '{i}'. Cast: {', '.join(cast)}")
    return story, tl, cast


def voice_path(P):
    for f in sorted(os.listdir(P)):
        if f.lower().startswith("voice.") or f.lower().startswith("voiceover."): return os.path.join(P, f)
    raise SystemExit("no voice.* file in project folder")


def setup(P):
    if _G.get("P") == P: return
    story, tl, cast = load_project(P); os.makedirs(os.path.join(P, "work"), exist_ok=True)
    env = Env(tl, voice_path(P), os.path.join(P, "work", "mouth.json"))
    _G.update(P=P, story=story, tl=tl, cast=cast, env=env)


WORLD = ("wide", "dialogue", "walk", "closeup", "skyline", "crowd", "map", "caravan", "battle", "scene")
DEFAULT_SET = dict(wide="office", dialogue="office", walk="street", closeup="office", skyline="skyline", crowd="void", map="map", caravan="desert", battle="battlefield", scene="desert")


def whip_flags(tl):
    """Whip pans only on a change of place between two world shots (or into/out of a map or skyline).
    Graphics shots (icon, list, counter, chart, versus, table, title) hard-cut. "whip": true/false overrides."""
    out = []
    for i, s in enumerate(tl.shots):
        sp = s["spec"]; n = tl.shots[i + 1]["spec"] if i + 1 < len(tl.shots) else None; auto = False
        if n and sp.get("kind", "wide") in WORLD and n.get("kind", "wide") in WORLD:
            a = sp.get("set", DEFAULT_SET[sp.get("kind", "wide")]); b = n.get("set", DEFAULT_SET[n.get("kind", "wide")])
            auto = a != b or "map" in (sp.get("kind"), n.get("kind")) or "skyline" in (sp.get("kind"), n.get("kind"))
        out.append(bool(sp.get("whip", auto)) and not sp.get("polaroid") and not sp.get("transition"))
    if tl.story.get("parts"):   # 4.14: a clean hard cut where each part starts, so the long video cuts cleanly into parts
        from . import series
        starts = {round(q[0] * FPS) for q in series.spans(tl)}
        for i, s in enumerate(tl.shots):
            if i + 1 < len(tl.shots) and tl.shots[i + 1]["f0"] in starts: out[i] = False
    return out


class Frame:
    """Per-shot frame buffers: the main frame plus scratch buffers for the light and glow maps."""
    def __init__(self):
        self.buf, self.surf = np_surface(); self.mbuf, self.msurf = np_surface(); self.gbuf, self.gsurf = np_surface()
        self.frozen = None; self.hero = None

    def image(self): return np_image(self.buf.copy())


def _cam(c, z, fx, fy, rot, dx=0.0, dy=0.0, persp=0.0):
    c.save(); c.scale(OS, OS); c.translate(VW / 2 + dx, H / 2 + dy)
    if persp: c.concat(skia.Matrix.MakeAll(1, 0, 0, 0, 1, 0, 0, persp, 1))  # PRO 3.0: low / high angle keystone
    c.scale(z, z); c.rotate(rot); c.translate(-fx, -fy)


def _keep_in_set(shot, z, fx, fy, rot):
    """4.28: the camera never looks past the painted set (a pulled-back 9:16 medium shot showed a black band under the floor).
    Only for shots with a painted background and no keystone; zooms in just enough, then slides the view back inside."""
    bg = getattr(shot, "bg", None)
    if bg is None or getattr(shot, "persp", 0) or os.environ.get("TS_KEEP_IN_SET") == "0": return z, fx, fy
    bw, bh = bg.width() / SH.BGS, bg.height() / SH.BGS; x0, y0 = -SH.PADX, -SH.PADY; x1, y1 = x0 + bw, y0 + bh
    ca, sa = abs(math.cos(math.radians(rot))), abs(math.sin(math.radians(rot)))
    hw = (VW / 2 * ca + H / 2 * sa) / z; hh = (VW / 2 * sa + H / 2 * ca) / z     # half size of the view in world units (rotation-safe box)
    k = max(1.0, (2 * hw) / (x1 - x0), (2 * hh) / (y1 - y0))
    if k > 1.0: z *= k * 1.0005; hw /= k * 1.0005; hh /= k * 1.0005
    fx = min(max(fx, x0 + hw), x1 - hw); fy = min(max(fy, y0 + hh), y1 - hh)
    return z, fx, fy


def draw_frame(shot, fr_, f, whip_in, whip_out):
    """Draw frame f of a shot into fr_.buf (HxWx4 uint8, native skia order)."""
    c = fr_.surf.getCanvas(); t = f / FPS; u = (f - shot.f0) / max(shot.f1 - shot.f0 - 1, 1)
    z, fx, fy, rot = shot.camera(u); wx = sig = 0
    z, fx, fy = _keep_in_set(shot, z, fx, fy, rot)
    if whip_out and shot.f1 - f <= 5: wx = -((6 - (shot.f1 - f)) ** 2) * 34; sig = (6 - (shot.f1 - f)) * 16
    if whip_in and f - shot.f0 < 4: wx = (4 - (f - shot.f0)) ** 2 * 52; sig = (4 - (f - shot.f0)) * 18
    shx = shy = 0
    for st in shot.shakes:
        if st <= t < st + .35: d = 1 - (t - st) / .35; shx += 16 * d * math.sin(t * 90); shy += 12 * d * math.cos(t * 77)
    pol = shot.pol
    if pol and t >= pol["t"] and fr_.frozen is not None:
        img = fr_.frozen
    else:
        dx, dy = wx + shx, shy
        c.clear(C((0, 0, 0))); _cam(c, z, fx, fy, rot, dx, dy, shot.persp)
        FP.TARGET = (c, fr_.buf)   # 4.27: lets Shot.draw_bg resample the background straight into the frame
        for a_ in shot.actors: a_.face_light = None
        try: shot.world(c, t)
        finally: FP.TARGET = None
        cm_ = c.getTotalMatrix(); shot.marks_layer(c, t); c.restore()
        if shot.mask is not None:
            mc = fr_.msurf.getCanvas(); _cam(mc, z, fx, fy, rot, dx, dy, shot.persp); mc.translate(-SH.PADX, -SH.PADY); m_ = mc.getTotalMatrix(); mc.restore()
            if not (FP.CV and FP.warp_into(fr_.mbuf, shot.mask, m_, (255, 255, 255, 255))):
                mc.clear(C((255, 255, 255))); _cam(mc, z, fx, fy, rot, dx, dy, shot.persp); mc.drawImage(shot.mask, -SH.PADX, -SH.PADY, LINEAR); mc.restore()
            if shot.night and FACE_LIGHT and shot.spec.get("face_light", shot.story.get("face_light", True)) is not False:
                sc_ = math.sqrt(abs(cm_.getScaleX() * cm_.getScaleY() - cm_.getSkewX() * cm_.getSkewY())); discs = []
                for a_ in shot.actors:
                    fl_ = getattr(a_, "face_light", None)
                    if fl_:
                        pt = cm_.mapXY(fl_[0], fl_[1]); discs.append((pt.x(), pt.y(), fl_[2] * 1.7 * sc_, .6 * fl_[3]))
                FP.lift(fr_.mbuf, discs, (212, 236, 255) if BGR else (255, 236, 212))
            multiply_into(fr_.buf, fr_.mbuf)
        if shot.glow is not None:
            gc = fr_.gsurf.getCanvas(); _cam(gc, z, fx, fy, rot, dx, dy, shot.persp); gc.translate(-SH.PADX, -SH.PADY); m_ = gc.getTotalMatrix(); gc.restore()
            if not (FP.CV and FP.warp_into(fr_.gbuf, shot.glow, m_, (0, 0, 0, 255))):
                gc.clear(C((0, 0, 0))); _cam(gc, z, fx, fy, rot, dx, dy, shot.persp); gc.drawImage(shot.glow, -SH.PADX, -SH.PADY, LINEAR); gc.restore()
            add_into(fr_.buf, fr_.gbuf)
        _cam(c, z, fx, fy, rot, dx, dy, shot.persp); shot.over(c, t); c.restore()
        if not shot.card: finish(fr_.buf, bloom=_bloom_of(shot), vig=_vig_of(shot) + (.18 if shot.spec.get("flashback") else 0))
        if not shot.card and not getattr(shot, "grade_bg", False) and not (_light_map(shot) and not shot.spec.get("grade")): atmos.grade(fr_.buf, shot.grade_name, f)   # 4.28: the story's mood grade greys a light map
        gr_ = shot.spec.get("grain", shot.story.get("grain", .45 if shot.spec.get("flashback") else 0))
        if gr_ and not shot.card: atmos.grain(fr_.buf, float(gr_), f)
        c.save(); c.scale(OS, OS); shot.screen(c, t); c.restore(); img = None
        if pol and t >= pol["t"]:
            fr_.frozen = fr_.image(); a = shot.actor(pol.get("who"))
            fr_.hero = ((a.head[0] - fx) * z + VW / 2, (a.head[1] + 60 - fy) * z + H / 2) if a else (VW / 2, H / 2)
            img = fr_.frozen
    if img is not None:
        c.clear(C((12, 12, 22))); k = ease_out((t - pol["t"]) / .32)
        c.save(); c.scale(OS, OS); c.translate(VW / 2, H / 2 - 56 * k); c.rotate(-4.0 * k); sc = 1 - .33 * k; c.scale(sc, sc)
        for i, a_ in enumerate((40, 30, 22)):  # soft drop shadow without a full-frame blur
            o = 14 + i * 10; c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-VW / 2 - 44 + o, -H / 2 - 44 + o, VW / 2 + 44 + o, H / 2 + 170 + o), 12, 12), fp((0, 0, 0), a_))
        c.drawRect(skia.Rect(-VW / 2 - 44, -H / 2 - 44, VW / 2 + 44, H / 2 + 170), fp('#F7F2E6'))
        c.drawImageRect(img, skia.Rect(-VW / 2, -H / 2, VW / 2, H / 2), LINEAR)
        c.drawRect(skia.Rect(-VW / 2, -H / 2, VW / 2, H / 2), ink(4, INK, 160))
        hx_, hy_ = fr_.hero; hx_ -= VW / 2; hy_ -= H / 2
        if t > pol["t"] + .3:
            cu = min((t - pol["t"] - .3) / .4, 1); r_ = skia.Path(); r_.addArc(skia.Rect(hx_ - 190, hy_ - 200, hx_ + 200, hy_ + 260), -110, 352.0 * ease(cu)); c.drawPath(r_, ink(18, RED))
        if t > pol["t"] + .68 and pol.get("caption"):
            cap = pol["caption"]; rtl_ = is_rtl(cap); label(c, cap, VW / 2 - 40 if rtl_ else -VW / 2 + 40, H / 2 + 128, fit_size(cap, 118, VW - 80, FONT_HAND), RED, font=FONT_HAND, align='right' if rtl_ else 'left', skew=0, alpha=min((t - pol["t"] - .68) / .12, 1))
        c.restore(); fl = max(0, 1 - (t - pol["t"]) / .22)
        if fl > 0: c.drawRect(skia.Rect(0, 0, VW, H), fp('#FFFFFF', 255 * fl))
    for ft in shot.flashes:
        if ft <= t < ft + .3: atmos.transition(fr_.buf, "flash", .5 + (t - ft) / .6, f)
    n_ = int(shot.spec.get("transition_frames", 12))
    if shot.transition and shot.f1 - f <= n_: atmos.transition(fr_.buf, shot.transition, 1 - (shot.f1 - f - 1) / n_, f)
    if shot.transition_in and f - shot.f0 < n_: atmos.transition(fr_.buf, shot.transition_in, 1 - (f - shot.f0 + 1) / n_, f)
    if sig > 0: hblur(fr_.buf, sig)
    fr_.buf[..., 3] = 255


def _engine_sig():
    """Hash of the engine's own source: a cached segment made by older code (layout, fonts, maps...) is never reused after the engine changed."""
    h = hashlib.md5(); d = os.path.dirname(os.path.abspath(__file__))
    for f in sorted(os.listdir(d)):
        if f.endswith(".py"): h.update(f.encode()); h.update(open(os.path.join(d, f), "rb").read())
    return h.hexdigest()[:10]


ENGINE_SIG = _engine_sig()


def seg_hash(tl, i, whips):
    s = tl.shots[i]; prev = whips[i - 1] if i else False
    st = tl.story; look = [st.get("grade"), st.get("grain"), st.get("letterbox"), st.get("letterbox_h"), st.get("lang"), st.get("captions"), st.get("bg_depth"), os.environ.get("TS_FLAT"), os.environ.get("TS_BG_DEPTH"), os.environ.get("TS_IDLE"), os.environ.get("TS_HANDS"), os.environ.get("TS_SETVAR"), os.environ.get("TS_WORK"), st.get("variant"), st.get("title"), st.get("parts"), st.get("part_card"), st.get("parts") and [round(q[0], 3) for q in __import__("engine.series", fromlist=["x"]).spans(tl)], st.get("idle"), st.get("journey"), st.get("years"), st.get("year_card"), tl.captions and [(round(u[0], 2), round(u[1], 2), u[2]) for u in tl.captions["units"]], ENGINE_SIG]
    h = json.dumps([s["spec"], s["f0"], s["f1"], whips[i], prev, VERSION, look, i18n.LANG] + ([__import__('engine.typo', fromlist=['x']).THEME_SIG] if __import__('engine.typo', fromlist=['x']).THEME_SIG else []), sort_keys=True, default=str)
    return hashlib.md5(h.encode()).hexdigest()[:12]


VERSION = "ts4"
FACE_LIGHT = os.environ.get("TS_FACE_LIGHT", "1") != "0"   # 4.27: soft key light on faces in night shots
SEGS = ("segs" if RES == 1080 else f"segs{RES}") + ASPECT_TAG


def _seg_ok(path, secs):
    """A cached segment is trusted only if ffprobe reads ALL its packets without error and their number matches the shot length
    (a killed ffmpeg can leave a stamped but truncated file whose header still looks fine)."""
    try:
        r = subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", path], capture_output=True, text=True, timeout=60)
        n = int(r.stdout.strip().splitlines()[-1]) if r.stdout.strip() else -1
        return r.returncode == 0 and not r.stderr.strip() and abs(n - round(secs * FPS)) <= 1
    except Exception: return False


def render_shot(args):
    P, i = args; setup(P); tl = _G["tl"]; whips = whip_flags(tl); out = os.path.join(P, "work", SEGS, f"{i:04d}.mp4")
    h = seg_hash(tl, i, whips); stamp_f = out + ".ok"
    t_start = time.time(); shot = SH.build(tl.shots[i], tl, _G["cast"], _G["env"]); fr_ = Frame()
    if os.path.exists(out) and os.path.exists(stamp_f) and open(stamp_f).read() == h:
        if _seg_ok(out, (shot.f1 - shot.f0) / FPS): return i, "cached", 0.0
        os.remove(out); os.remove(stamp_f)   # a cached segment that is truncated / unreadable (killed render) is rendered again
    import glob
    for old in glob.glob(out + ".*tmp.mp4"):   # leftovers of an interrupted render (a killed run must be resumable)
        try: os.remove(old)
        except OSError: pass
    tmp = out + f".{os.getpid()}.tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", PIX_FMT, "-s", f"{OW}x{OH}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-threads", "2", "-pix_fmt", "yuv420p", "-r", str(FPS), tmp], stdin=subprocess.PIPE)
    for f in range(shot.f0, shot.f1):
        draw_frame(shot, fr_, f, i > 0 and whips[i - 1], whips[i])
        p.stdin.write(fr_.buf.data)
    p.stdin.close()
    if p.wait() != 0: raise RuntimeError(f"ffmpeg failed on shot {i}")
    os.replace(tmp, out); open(stamp_f, "w").write(h)
    return i, "rendered", time.time() - t_start


def render_all(P, jobs=None, only=None):
    setup(P); tl = _G["tl"]; os.makedirs(os.path.join(P, "work", SEGS), exist_ok=True)
    idx = list(range(len(tl.shots))) if only is None else only
    idx.sort(key=lambda i: -(tl.shots[i]["f1"] - tl.shots[i]["f0"]))  # longest first balances the pool
    jobs = jobs or max(1, (os.cpu_count() or 2) - (0 if (os.cpu_count() or 2) <= 2 else 1))
    t0 = time.time(); done = 0; frames = sum(tl.shots[i]["f1"] - tl.shots[i]["f0"] for i in idx); fdone = 0
    if jobs == 1:
        it = (render_shot((P, i)) for i in idx)
    else:
        import multiprocessing as mp
        pool = mp.get_context("spawn").Pool(jobs); it = pool.imap_unordered(render_shot, [(P, i) for i in idx])
    for i, st, dt in it:
        done += 1; fdone += tl.shots[i]["f1"] - tl.shots[i]["f0"]; el = time.time() - t0
        eta = el / max(fdone, 1) * (frames - fdone)
        print(f"[{done}/{len(idx)}] shot {i} {st} {dt:.0f}s | {fdone / FPS:.0f}/{frames / FPS:.0f}s of video | ETA {eta / 60:.1f} min", flush=True)
    if jobs != 1: pool.close(); pool.join()
    concat(P)


def concat(P):
    setup(P); tl = _G["tl"]; segs = os.path.join(P, "work", SEGS)
    missing = [i for i in range(len(tl.shots)) if not os.path.exists(os.path.join(segs, f"{i:04d}.mp4"))]
    if missing: print("not rendered yet:", missing); return False
    lst = os.path.join(P, "work", "list.txt")
    with open(lst, "w") as fh:
        for i in range(len(tl.shots)): fh.write(f"file '{SEGS}/{i:04d}.mp4'\n")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", os.path.join(P, "work", "video.mp4")], check=True)
    print("video ->", os.path.join(P, "work", "video.mp4")); return True


def stills(P, which=None, fracs=(.5,), per_sheet=24, out_name="sheet", full=False):
    """Contact sheet(s) of mid-frames. which: list of shot indices (default all)."""
    setup(P); tl = _G["tl"]; whips = whip_flags(tl); idx = which if which is not None else list(range(len(tl.shots)))
    tiles = []
    for i in idx:
        shot = SH.build(tl.shots[i], tl, _G["cast"], _G["env"])
        for q in fracs:
            f = shot.f0 + int((shot.f1 - shot.f0 - 1) * q); fr_ = Frame()
            if shot.pol and f / FPS >= shot.pol["t"]: draw_frame(shot, fr_, int(shot.pol["t"] * FPS + 1), False, False)
            draw_frame(shot, fr_, f, False, False); tiles.append((i, shot.kind, f, fr_.image()))
    if full:  # full-size frames, for checking Arabic text closely
        paths = []
        for (i, kind, f, img) in tiles:
            pth = os.path.join(P, "work", f"still_{i:03d}_{f}.jpg"); img.save(pth, skia.kJPEG); paths.append(pth)
        print("\n".join(paths)); return paths
    tw, th, cols = 480, 270, 4; paths = []
    if NARROW: th = 520; tw = int(th * OW / OH); cols = max(2, 1920 // tw)
    for s0 in range(0, len(tiles), per_sheet):
        chunk = tiles[s0:s0 + per_sheet]; rows = math.ceil(len(chunk) / cols)
        sheet = skia.Surface(cols * tw, rows * (th + 34)); c = sheet.getCanvas(); c.clear(C((20, 20, 26)))
        for j, (i, kind, f, img) in enumerate(chunk):
            x, y = (j % cols) * tw, (j // cols) * (th + 34)
            c.drawImageRect(img, skia.Rect(x + 2, y + 2, x + tw - 2, y + th - 2), skia.SamplingOptions(skia.FilterMode.kLinear))
            label(c, f"#{i} {kind}  {f / FPS:.1f}s", x + 8, y + th + 26, 22, '#FFFFFF', skew=0)
        pth = os.path.join(P, "work", f"{out_name}_{s0 // per_sheet + 1}.jpg"); sheet.makeImageSnapshot().save(pth, skia.kJPEG); paths.append(pth)
    print("\n".join(paths)); return paths
