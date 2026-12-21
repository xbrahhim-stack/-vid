"""Scene renderer: a JSON scene file -> video (characters, camera, dialogue, subtitles, voices, music).

    python3 anime/scene.py anime/scenes/ep01_hospital.json                 # -> anime/out/<name>.mp4
    python3 anime/scene.py scene.json --at 2.5,9.0                         # preview stills -> anime/out/<name>_<t>.jpg
    python3 anime/scene.py scene.json --shots 2-4                          # render only some shots

Scene format (all times in seconds; positions in 1920x1080 stage pixels; y = floor line):
{
  "title": "...", "music": "default" | "path.wav" | null, "music_volume": 0.55, "music_start": 0,
  "cast": {"minato": {"outfit": "gown", "extra": {"bandage": true}}},          # defaults for every shot
  "shots": [{
     "dur": 4.0, "place": "hospital", "grade": "day", "fx": ["ecg", "rain"], "in": "fade", "out": "cut",
     "camera": {"shot": "medium", "on": "minato", "to": {"shot": "close", "on": "minato"}, "ots": "akari", "shake": 0},
     "cast": {"minato": {"view": "front", "x": 900, "y": 1040, "size": 0.42, "bed": true,
                         "keys": [{"t": 0, "emotion": "tired"}, {"t": 1.5, "turn": 0.4, "dur": 0.8}, {"t": 2, "pose": "chest"}]}},
     "lines": [{"who": "akari", "t": 0.4, "dur": 2.2, "en": "...", "ar": "...", "jp": "...", "voice": "voices/030.wav", "emotion": "cry"}],
     "insert": {"kind": "phone|write|letter", ...}, "card": {"jp": "...", "en": "...", "ar": "..."},
     "cue": "sad",                      # music cue from here on (score.py: night sad tension warm mystery climax hospital | "none"), crossfaded
     "amb": "rain" | ["fire", "rain"] | null, "amb_gain": 1.0,     # override the ambience bed (default: from the place and fx)
     "sfx": [{"t": 0.5, "s": "explosion", "gain": 0.9, "pan": 0}]     # extra effects (sfx.py)
  }]
}
Sound: the top level takes "cue" (the opening music cue), "music_volume", "amb_volume", "sfx_volume". Automatic: an ambience bed per place,
rain/fire beds from fx, footsteps from walking/running (surface from the place), cloth rustle on outfit/item/sit/hug changes,
phone buzz/ding on phone inserts, heart-monitor beeps with "ecg", an impact on flash cuts. Music ducks under voices; stereo mix.
Keys (per character): any of x, y, size, turn, sit, lean, head_tilt, facing (numbers: eased over "dur", default 0.6 s),
pose (arm angles blend over "dur"), emotion (switches with a blink), walk/run (true: legs animate while x moves),
hold (name: hold hands, front view), touch (name: hand on that character's shoulder), hug (name: side view), look_at (name).
"""
import zlib, paths as PA
import lighting as LT
import json, math, os, sys, subprocess, wave
import numpy as np, skia
import places_fantasy as PF
import anime_draw as A, anime_body as B, places as PL, inserts as I, sfx as S, score as SC
import trailer as T

W, H, FPS, SR = 1920, 1080, 30, 48000
GRADES = {"night": T.G_NIGHT, "lamp": T.G_LAMP, "day": T.G_DAY, "cold": T.G_COLD, "screen": T.G_SCREEN, "office": T.G_OFFICE,
          "red": T.G_RED, "gray": T.GRAY, "none": None,
          "dusk": T.M(1.06, .04, 0, 0, .03, 0, .86, 0, 0, 0, 0, 0, .74, 0, .02, 0, 0, 0, 1, 0),                                  # sunset
          "flashback": T.M(.55, .3, .1, 0, .08, .22, .55, .1, 0, .07, .2, .3, .4, 0, .05, 0, 0, 0, 1, 0)}                       # faded sepia memories
PLACES = {"port": PL.port_night, "warehouse": PL.warehouse, "hospital": PL.hospital, "corridor": PL.corridor, "street": PL.street_night,
          "office": PL.office, "mirror": PL.mirror_room, "dining": PL.dining, "cafe": PL.cafe, "tower": PL.tower, "cemetery": PL.cemetery,
          "station": PL.station, "apartment": PL.apartment, "washitsu": PL.washitsu,
          "snow_peaks": PF.snow_peaks, "gothic_town": PF.gothic_town, "burning_village": PF.burning_village, "cliff_dusk": PF.cliff_dusk}
_BG = {}
RAIN = PL.Rain()
ROUTE = {("front", "side"): ["front", "side"], ("side", "front"): ["side", "front"], ("front", "back"): ["front", "side", "back"],
         ("back", "front"): ["back", "side", "front"], ("side", "back"): ["side", "back"], ("back", "side"): ["back", "side"]}
NUMERIC = ("x", "y", "size", "turn", "sit", "lean", "head_tilt", "facing", "tremble")

def ease(u): u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)
def bg_image(name, blur=0):
    """Location image, optionally pre-blurred (cached per 2-px blur step: no per-frame filtering)."""
    b = int(round(blur / 2)) * 2
    if (name, b) not in _BG:
        if b == 0: _BG[(name, 0)] = PLACES[name]()
        else:
            src = bg_image(name, 0); s2 = skia.Surface(src.width(), src.height())
            s2.getCanvas().drawImage(src, 0, 0, skia.SamplingOptions(), skia.Paint(ImageFilter=skia.ImageFilters.Blur(b, b, skia.TileMode.kClamp)))
            _BG[(name, b)] = s2.makeImageSnapshot()
    return _BG[(name, b)]

def soft(c, draw_fn, sigma, color_filter=None, k=4):
    """Draw something out of focus cheaply: render at 1/k resolution, blur there, scale back up."""
    m = c.getTotalMatrix(); sw, sh_ = W // k, H // k
    surf = skia.Surface(sw, sh_); cc = surf.getCanvas(); cc.clear(skia.Color(0, 0, 0, 0)); cc.scale(1 / k, 1 / k); cc.concat(m)
    draw_fn(cc)
    img = surf.makeImageSnapshot()
    if sigma > 0:      # blur at low resolution (cheap), then upscale
        s2 = skia.Surface(sw, sh_); s2.getCanvas().clear(skia.Color(0, 0, 0, 0))
        s2.getCanvas().drawImage(img, 0, 0, skia.SamplingOptions(), skia.Paint(ImageFilter=skia.ImageFilters.Blur(sigma / k, sigma / k)))
        img = s2.makeImageSnapshot()
    c.save(); c.resetMatrix(); c.drawImageRect(img, skia.Rect(0, 0, W, H), skia.SamplingOptions(skia.FilterMode.kLinear), skia.Paint(ColorFilter=color_filter)); c.restore()

# ------------------------------------------------------------------------------------------------ keyframes
class Track:
    def __init__(self, spec):
        self.spec = spec; self.keys = sorted(spec.get("keys", []), key=lambda k: k.get("t", 0))
    def num(self, name, t, default):
        cur = self.spec.get(name, default)
        for k in self.keys:
            if name not in k: continue
            if t < k.get("t", 0): break
            d = k.get("dur", .6); u = (t - k.get("t", 0)) / d if d > 0 else 1
            tgt = k[name] if k[name] is not None else default
            if u < 1: return cur + (tgt - cur) * ease(u)
            cur = tgt
        return cur
    def step(self, name, t, default):
        """(previous value, current value, blend 0..1, time of the switch) for non-numeric params."""
        prev = cur = self.spec.get(name, default); u = 1.0; ts = -99
        for k in self.keys:
            if name not in k: continue
            if t < k.get("t", 0): break
            prev, cur, ts = cur, k[name], k.get("t", 0)
            d = k.get("dur", .6); u = min(1.0, (t - ts) / d) if d > 0 else 1.0
        return prev, cur, ease(u), ts
    def amount(self, name, t):
        """0..1 engagement of an interaction key (hold/touch/hug) + the latest target name."""
        cur, tgt = 0.0, None
        for k in self.keys:
            if name not in k: continue
            if t < k.get("t", 0): break
            d = k.get("dur", .8); u = (t - k.get("t", 0)) / d
            on = 1.0 if k[name] else 0.0; tgt = k[name] or tgt
            if u < 1: return cur + (on - cur) * ease(u), tgt
            cur = on
        return cur, tgt

def blend_pose(p0, p1, u):
    P0 = B.POSES[p0] if isinstance(p0, str) else p0; P1 = B.POSES[p1] if isinstance(p1, str) else p1
    out = dict(P1 if u >= .5 else P0)
    for side in ("L", "R"):
        a0, a1 = P0[side], P1[side]
        out[side] = (a0[0] + (a1[0] - a0[0]) * u, a0[1] + (a1[1] - a0[1]) * u)
        l0, l1 = P0.get(side + "_len", 1.0), P1.get(side + "_len", 1.0)
        if l0 != l1: out[side + "_len"] = l0 + (l1 - l0) * u
    if u < 1 and (P0.get("pockets") or P1.get("pockets")): out["pockets"] = (P1 if u >= .5 else P0).get("pockets", False)
    return out

def _shoulder(q, toward):
    k = .86 if A.CHARS[q.get("key")]["sex"] == "f" else 1.0; sk = 1.0 if q.get("bed") else float(q["sit"] or 0)
    tk = 1 - .13 * abs(q["turn"]); side = 1 if toward > q["x"] else -1
    return q["x"] + (185 * k - 18) * side * q["size"] * tk, q["y"] + (B.SH_Y + 40 + 470 * sk) * q["size"]

def meet_point(a, b):
    """Where two hands meet when holding hands: reachable by both arms, as low (relaxed) as possible."""
    sa, sb = _shoulder(a, b["x"]), _shoulder(b, a["x"]); ra, rb = 600 * a["size"], 600 * b["size"]
    best = None
    for i in range(21):
        px = sa[0] + (sb[0] - sa[0]) * i / 20
        for j in range(30):
            py = min(sa[1], sb[1]) + j * 22
            da, db = math.hypot(px - sa[0], py - sa[1]), math.hypot(px - sb[0], py - sb[1])
            cost = max(0, da - ra) * 5 + max(0, db - rb) * 5 - py * .2 + abs(da / ra - db / rb) * 30 + abs(px - (a["x"] + b["x"]) / 2) * .4
            if best is None or cost < best[0]: best = (cost, px, py)
    return best[1], best[2]

# ------------------------------------------------------------------------------------------------ subtitles (EN above AR, wrapped)
def _wrap(s, n):
    if len(s) <= n: return [s]
    mid = len(s) // 2; cut = min((i for i, ch in enumerate(s) if ch == " "), key=lambda i: abs(i - mid), default=mid)
    return [s[:cut].strip(), s[cut:].strip()]

def sub_at(c, lt, t0, t1, en, ar):
    if not (t0 <= lt <= t1): return
    a = min(ease((lt - t0) / .2), ease((t1 - lt) / .2))
    E = _wrap(en, 62) if en else []; R = _wrap(ar, 58) if ar else []
    y = H - 92 - 50 * (len(R) - 1)
    for i, l in enumerate(R): T.kit.label(c, l, W / 2, y + 50 * i, 42, (255, 226, 120), font=T.AR, align='center', stroke=8, stroke_col=(0, 0, 0), alpha=a)
    y -= 58 + 50 * (len(E) - 1)
    for i, l in enumerate(E): T.kit.label(c, l, W / 2, y + 50 * i, 42, (255, 255, 255), font=T.EN, align='center', stroke=8, stroke_col=(0, 0, 0), alpha=a, skew=0)

# ------------------------------------------------------------------------------------------------ audio
def load_audio(path):
    """Any audio file -> float32 mono at SR (via ffmpeg)."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()

def _box(x, k):
    """Moving average (centred) in O(n)."""
    c = np.concatenate([[0.0], np.cumsum(x, dtype=np.float64)]); h = k // 2
    i0 = np.clip(np.arange(len(x)) - h, 0, len(x)); i1 = np.clip(np.arange(len(x)) + k - h, 0, len(x))
    return ((c[i1] - c[i0]) / k).astype(np.float32)

def load_audio_st(path):
    """Any audio file -> float32 stereo (2, n) at SR."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).T.copy()

SC_GAIN = {"night": 1.0, "sad": .9, "tension": .85, "warm": .9, "mystery": 1.0, "climax": .9, "hospital": 1.0}

def envelope(sig):
    """Mouth opening per video frame from a voice recording (RMS, normalised, slightly smoothed)."""
    hop = SR // FPS; n = len(sig) // hop
    if n == 0: return np.zeros(1)
    rms = np.sqrt(np.mean(sig[:n * hop].reshape(n, hop) ** 2, axis=1))
    ref = np.percentile(rms[rms > 1e-4], 90) if np.any(rms > 1e-4) else 1.0
    e = np.clip((rms / (ref + 1e-9) - .12) * 1.25, 0, 1)
    return np.convolve(e, [.25, .5, .25], mode="same")

# ------------------------------------------------------------------------------------------------ the scene
class Scene:
    def __init__(self, path):
        self.path = path; self.dir = os.path.dirname(os.path.abspath(path))
        if path.endswith((".scr", ".txt")):
            import screenplay; self.d = screenplay.parse(path)
        else: self.d = json.load(open(path, encoding="utf-8"))
        self.name = os.path.splitext(os.path.basename(path))[0]
        self.shots = []; t = 0.0
        for i, sh in enumerate(self.d["shots"]):
            sh = dict(sh); sh["_i"] = i; sh["lines"] = [dict(x) for x in sh.get("lines", [])]
            for ln in sh["lines"]:
                if ln.get("voice"):
                    vp = ln["voice"] if os.path.isabs(ln["voice"]) else os.path.join(self.dir, ln["voice"])
                    if os.path.exists(vp):
                        ln["_sig"] = load_audio(vp); ln["_env"] = envelope(ln["_sig"]); ln.setdefault("dur", len(ln["_sig"]) / SR)
                    else: print("missing voice:", vp)
                ln.setdefault("dur", max(1.2, .07 * len(ln.get("en", "")) + .6))
            if sh.get("dur") == "voice": sh["dur"] = round(max([ln["t"] + ln["dur"] for ln in sh["lines"]] or [1.5]) + .5, 2)
            sh["dur"] = max(1, round(sh["dur"] * FPS)) / FPS          # whole frames: editing one shot never shifts the others' frames
            sh["_t0"] = t; t += sh["dur"]; sh["_t1"] = t
            cast = {}
            for who, spec in (sh.get("cast") or {}).items():
                base = dict(self.d.get("cast", {}).get(who, {}))
                ex = dict(base.get("extra", {}), **spec.get("extra", {}))
                base.update(spec); base["extra"] = ex; base.setdefault("key", spec.get("key", who)); cast[who] = Track(base)
            sh["_cast"] = cast
            self.shots.append(sh)
        self.dur = t

    # ---- character state at time lt of a shot
    def state(self, sh, who, lt):
        tr = sh["_cast"][who]; sp = tr.spec
        st = {k: tr.num(k, lt, d) for k, d in (("x", W / 2), ("y", 1040), ("size", .42), ("turn", 0.0), ("sit", 0.0), ("lean", 0.0), ("head_tilt", 0.0), ("facing", 1), ("tremble", 0.0))}
        if not any("sit" in k for k in tr.keys) and "sit" not in sp: st["sit"] = None
        p0, p1, u, _ = tr.step("pose", lt, "idle"); st["pose"] = blend_pose(p0, p1, u) if p0 != p1 else p1
        e0, e1, _, ts = tr.step("emotion", lt, sp.get("emotion", "neutral")); st["emotion"] = e1; st["_emo_t"] = ts
        v0, v1, _, vts = tr.step("view", lt, sp.get("view", "front")); st["view"] = v1
        tt = lt - vts; TT = sp.get("turn_time", .34)
        if v0 != v1 and 0 <= tt < TT:          # turning around: pass through 3/4 and profile drawings, like hand-drawn turns
            seq = ROUTE.get((v0, v1), [v0, v1]); n_ = len(seq); u = tt / TT; i = min(int(u * n_), n_ - 1); v = u * n_ - i
            d = st["facing"] if st["facing"] else 1
            if v1 == "side" or v0 == "side": d = tr.num("facing", vts + (TT if v1 == "side" else -.01), 1) or 1
            d = 1 if d >= 0 else -1
            st["view"] = seq[i]; st["facing"] = d
            if seq[i] == "front": st["turn"] = st["turn"] + (d * min(1, v * 1.4) if i == 0 else d * (1 - v))
            elif seq[i] == "back": st["turn"] = -d * (min(1, v * 1.4) if i == 0 else (1 - v))
        st["walk"] = tr.step("walk", lt, False)[1]; st["run"] = tr.step("run", lt, False)[1]
        st["look_at"] = tr.step("look_at", lt, sp.get("look_at"))[1]
        x_prev = tr.num("x", lt - 1 / FPS, st["x"]); st["vx"] = (st["x"] - x_prev) * FPS
        x0 = sp.get("x", W / 2); st["dist"] = abs(st["x"] - x0)
        for k in ("hold", "touch", "hug"): st[k] = tr.amount(k, lt)
        for k in ("bed", "chair", "extra", "key"): st[k] = sp.get(k)
        st["outfit"] = tr.step("outfit", lt, sp.get("outfit"))[1]; st["items"] = tr.step("items", lt, sp.get("items"))[1]
        st["rot"] = tr.num("rot", lt, 0.0)
        st["talk"] = 0.0; st["vowel"] = None
        for ln in sh.get("lines", []):
            if ln.get("who") != who or ln.get("vo"): continue
            t0 = ln["t"]; t1 = t0 + ln["dur"]
            if t0 <= lt <= t1:
                if "_env" in ln:
                    i = int((lt - t0) * FPS); st["talk"] = float(ln["_env"][i]) if i < len(ln["_env"]) else 0.0
                else: st["talk"] = T.talk(lt, t0 + .05, t1 - .15)
                if "_vow" not in ln: ln["_vow"] = A.vowels(ln.get("jp") or ln.get("en", ""))
                vw = ln["_vow"]; st["vowel"] = vw[min(len(vw) - 1, int((lt - t0) / max(.1, t1 - t0 - .1) * len(vw)))]
                if ln.get("emotion") and ln["emotion"] != st["emotion"]: st["emotion"] = ln["emotion"]; st["_emo_t"] = t0
        return st

    def head_pos(self, st):
        s = st["size"]; sk = 1.0 if st.get("bed") else float(st["sit"] or 0)
        return st["x"], st["y"] + (B.HEAD_Y + 470 * sk) * s

    # ---- camera: (zoom, cx, cy)
    def cam_preset(self, sh, spec, lt):
        if not spec: return 1.0, W / 2, H / 2
        shot = spec.get("shot", "wide")
        if "zoom" in spec: return spec["zoom"], spec.get("cx", W / 2), spec.get("cy", H / 2)
        on = spec.get("on"); names = list(sh["_cast"])
        if shot == "two" or (on is None and shot != "wide" and names):
            who = spec.get("on2") or names[:2]
            sts = [self.state(sh, w, lt) for w in who]
            xs = [s_["x"] for s_ in sts]; hs = [self.head_pos(s_) for s_ in sts]; s = sum(s_["size"] for s_ in sts) / len(sts)
            z = max(1.0, min(W * .55 / (abs(xs[-1] - xs[0]) + 1e-6), H * .78 / (1500 * s)))
            top = min(h[1] for h in hs) - 210 * s                     # keep both heads in frame (below the letterbox)
            return z, sum(xs) / len(xs), top + (H / 2 - 95) / z
        if shot == "wide" or not on: return 1.0, W / 2, H / 2
        st = self.state(sh, on, lt); s = st["size"]; hx, hy = self.head_pos(st)
        if shot == "full": z = max(1.0, H * .86 / (2400 * s)); return z, hx, st["y"] - 1150 * s
        if shot == "medium": return max(1.0, H * .82 / (1300 * s)), hx, hy + 420 * s
        if shot == "close": return max(1.0, H * .8 / (700 * s)), hx + spec.get("dx", 0) * s, hy + 150 * s
        if shot == "extreme": return max(1.0, H * .9 / (330 * s)), hx, hy + 40 * s
        return 1.0, W / 2, H / 2

    def camera(self, sh, lt):
        spec = sh.get("camera") or {}
        z0, x0, y0 = self.cam_preset(sh, spec, 0.0 if spec.get("lock", True) else lt)
        if spec.get("to"):
            z1, x1, y1 = self.cam_preset(sh, spec["to"], 0.0 if spec.get("lock", True) else lt)
            a, b = spec.get("t0", 0.0), spec.get("t1", sh["dur"])
            u = ease((lt - a) / max(1e-6, b - a)); z0, x0, y0 = z0 + (z1 - z0) * u, x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
        side = self.ots_side(sh, lt)
        if side: x0 += side * W * .13 / max(z0, 1.0)                                  # over the shoulder: the speaker sits off-centre, away from the shoulder
        if spec.get("drift", True): z0 *= 1 + .02 * lt / max(1, sh["dur"])          # slow push-in keeps shots alive
        z0 *= spec.get("zoom_mul", 1.0)
        hw, hh = W / (2 * z0), H / (2 * z0)                                          # keep the frame inside the stage
        x0 = min(max(x0, hw - 60), W - hw + 60); y0 = min(max(y0, hh - 30), H - hh + 30)
        sk = spec.get("shake", 0)
        if sk: x0 += math.sin(lt * 37) * sk; y0 += math.cos(lt * 29) * sk * .7
        return z0, x0, y0

    def ots_side(self, sh, lt):
        """-1: the over-the-shoulder listener is on the left of frame, +1: on the right, 0: no OTS. Follows where they really stand."""
        spec = sh.get("camera") or {}; ots = spec.get("ots"); on = spec.get("on")
        if not ots or ots not in sh["_cast"] or on not in sh["_cast"]: return 0
        return -1 if self.state(sh, ots, lt)["x"] < self.state(sh, on, lt)["x"] else 1

    # ---- one character (layer = "all" | "base" | "over")
    def draw_char(self, c, sh, who, st, lt, t, layer, others):
        key = st.get("key") or who; s = st["size"]; x, y = st["x"], st["y"]
        hw = zlib.crc32(who.encode())
        blink = A.blink_at(t, 2.4 + (hw % 7) * .23, (hw % 11) * .3)
        if 0 <= lt - st["_emo_t"] < .12: blink = 1.0                                  # blink on an emotion change
        ex = dict(st.get("extra") or {}, _emo_age=lt - st["_emo_t"], _vowel=st.get("vowel"))
        kw = dict(emotion=st["emotion"], blink=blink, talk=st["talk"], extra=ex, outfit=st.get("outfit"), items=st.get("items"))
        if st.get("rot"):      # lying down / falling: rotate the whole character around its feet
            c.save(); c.translate(x, y); c.rotate(st["rot"]); c.translate(-x, -y)
            try: return self._draw_char2(c, sh, who, st, lt, t, layer, others, key, s, x, y, blink, kw)
            finally: c.restore()
        return self._draw_char2(c, sh, who, st, lt, t, layer, others, key, s, x, y, blink, kw)

    def _draw_char2(self, c, sh, who, st, lt, t, layer, others, key, s, x, y, blink, kw):
        look = (0, 0)
        if st.get("look_at") in others:
            dx = others[st["look_at"]]["x"] - x; look = (max(-10, min(10, dx / 60)), 1)
        if st["emotion"] not in ("sob",) and not st.get("bed"):        # small gaze jumps keep the eyes alive
            sx_, sy_ = A.saccade(t, who, .55 if st.get("look_at") or st["talk"] else 1.0); look = (look[0] + sx_, look[1] + sy_)
        moving = abs(st["vx"]) > 20
        if st["view"] == "side":
            facing = st["facing"] if not moving else (1 if st["vx"] > 0 else -1)
            facing = 1 if facing >= 0 else -1
            walk = run = None
            if moving and st["run"]: run = st["dist"] / (1300 * s)
            elif moving and st["walk"]: walk = st["dist"] / (780 * s)
            near = far = None; parts = ("far", "body", "near")
            hu, tgt = st["hug"]
            if hu > 0 and tgt in others:
                d = abs(others[tgt]["x"] - x) / s; uu = min(1, hu * 1.6)
                L2 = lambda a, b: (a[0] + (b[0] - a[0]) * uu, a[1] + (b[1] - a[1]) * uu)
                n_ = L2((120, -900), (d + 40, -1300)); f_ = L2((90, -900), (d + 10, -1350))
                near, far = ("ik", n_[0], n_[1]), ("ik", f_[0], f_[1])
                parts = {"base": ("far", "body"), "over": ("near",), "all": parts}[layer]
            elif layer == "over": return
            B.draw_side(c, key, t, x, y, s, facing=facing, walk=walk, run=run, sit=st["sit"], lean=st["lean"] or None, arm_pose=sh["_cast"][who].spec.get("arm_pose"),
                        near_arm=near, far_arm=far, parts=parts, chair=st.get("chair") and layer != "over", **kw)
            return
        # front view
        reach = {}; over_arms = ()
        ho, htgt = st["hold"]
        if ho > 0 and htgt in others:
            o = others[htgt]; side = "R" if o["x"] > x else "L"
            mx, my = meet_point(st, o)
            rest = (x + (1 if side == "R" else -1) * 175 * s, y - 1020 * s)
            tx, ty = rest[0] + (mx - rest[0]) * ho, rest[1] + (my - rest[1]) * ho
            reach[side] = ((tx - x) / s, (ty - y) / s); over_arms += (side,)
        to, ttgt = st["touch"]
        if to > 0 and ttgt in others:
            o = others[ttgt]; side = "R" if o["x"] > x else "L"
            sx, sy = B.shoulder_at(o["x"], o["y"], o["size"], -1 if o["x"] > x else 1, A.CHARS[o.get("key") or ttgt]["sex"] == "f", 1 if o.get("bed") else (o["sit"] or 0))
            rest = (x + (1 if side == "R" else -1) * 175 * s, y - 1020 * s)
            tx, ty = rest[0] + (sx - rest[0]) * to, rest[1] + (sy - rest[1]) * to
            reach[side] = ((tx - x) / s, (ty - y) / s, True); over_arms += (side,)
        if layer == "over" and not over_arms: return
        walk = (t / 1.0) if (abs(st["vx"]) > 20 or st.get("walk") is True and abs(self._dsize(sh, who, lt)) > 1e-4) else None
        args = dict(pose=st["pose"], walk=walk, look=look, head_tilt=st["head_tilt"], sit=st["sit"] or 0, turn=st["turn"], reach=reach or None,
                    chair=st.get("chair"), bed=st.get("bed"), back=st["view"] == "back",
                    tremble=st["tremble"] or (.35 if st.get("emotion") in ("sob", "cry", "pain", "shock") else 0.0), **kw)
        if layer == "base": args.update(arms=tuple(a for a in ("L", "R") if a not in over_arms))
        if layer == "over": args.update(arms=over_arms, body=False, chair=False)
        B.draw_full(c, key, t, x, y, s, **args)

    def _dsize(self, sh, who, lt):
        tr = sh["_cast"][who]; return tr.num("size", lt, .42) - tr.num("size", lt - 1 / FPS, .42)

    # ---- full frame
    def frame(self, t):
        surf = skia.Surface(W, H); c = surf.getCanvas(); c.clear(skia.ColorBLACK)
        for sh in self.shots:
            if sh["_t0"] <= t < sh["_t1"] or (sh is self.shots[-1] and t >= sh["_t0"]):
                self.draw_shot(c, sh, t, t - sh["_t0"]); break
        c.drawRect(skia.Rect(0, 0, W, 70), skia.Paint(Color=skia.ColorBLACK)); c.drawRect(skia.Rect(0, H - 70, W, H), skia.Paint(Color=skia.ColorBLACK))
        return surf.makeImageSnapshot()

    def draw_shot(self, c, sh, t, lt):
        d = sh["dur"]
        if sh.get("card"):
            cd = sh["card"]; T.card(c, lt, d, cd.get("jp", ""), cd.get("en", ""), cd.get("ar", ""))
        elif sh.get("insert"):
            ins = dict(sh["insert"]); kind = ins.pop("kind")
            {"phone": I.phone_insert, "write": I.writing_insert, "letter": I.letter_insert}[kind](c, lt, **ins)
        else:
            self.draw_stage(c, sh, t, lt)
        for ln in sh.get("lines", []):
            if ln.get("en") or ln.get("ar"): sub_at(c, lt, ln["t"], ln["t"] + ln["dur"], ln.get("en", ""), ln.get("ar", ""))
        tin, tout = sh.get("in", "fade"), sh.get("out", "fade")
        k = 0.0
        if tin == "fade": k = max(k, 1 - lt / .25)
        if tout == "fade": k = max(k, 1 - (d - lt) / .25)
        if k > 0: c.drawPaint(skia.Paint(Color=skia.Color(0, 0, 0, int(255 * min(1, k)))))
        if tin == "flash" and lt < .3: c.drawPaint(skia.Paint(Color=skia.Color(255, 255, 255, int(255 * (1 - lt / .3)))))

    def draw_stage(self, c, sh, t, lt):
        z, cx, cy = self.camera(sh, lt)
        fx = sh.get("fx", []); place = sh.get("place")
        # background with parallax + depth-of-field blur on tight shots
        zb = 1 + (z - 1) * .6; bx = W / 2 + (cx - W / 2) * .6; by = H / 2 + (cy - H / 2) * .6
        c.save(); c.translate(W / 2, H / 2); c.scale(zb, zb); c.translate(-bx, -by)
        if place in PLACES:
            blur = min(14.0, max(0.0, (z - 1.3) * 5))
            c.drawImage(bg_image(place, blur), -80, -40, skia.SamplingOptions(skia.FilterMode.kLinear))
        if "ecg" in fx: PL.ecg(c, t, -80, -40)
        if "lamp" in fx: PL.lamp_cone(c, t, sh.get("lamp_x", 1000))
        if "rain" in fx: RAIN.back(c, t)
        if "snow" in fx: PF.SNOW.back(c, t, sh.get("wind", .4))
        if "fire_back" in fx: c.save(); c.translate(0, -230); PL.fire(c, t, 1.15); c.restore()     # a wall of fire behind the characters
        if "news" in fx: PL.news_screen(c, t, 1150, 90, 720, 405)                                    # big outdoor screen across the street
        if "news_full" in fx: PL.news_screen(c, t, -80, -40, PL.BW, PL.BH, full=True)
        c.restore()
        # characters
        c.save(); c.translate(W / 2, H / 2); c.scale(z, z); c.translate(-cx, -cy)
        names = list(sh["_cast"]); states = {w: self.state(sh, w, lt) for w in names}
        order = sorted(names, key=lambda w: (sh["_cast"][w].spec.get("z", 0), states[w]["y"]))
        focus = (sh.get("camera") or {}).get("focus") or (sh.get("camera") or {}).get("on")
        g = sh.get("grade", "none"); gcf = GRADES.get(g) if g != "fire" else T.G_FIRE(t)
        c.saveLayer(None, skia.Paint(ColorFilter=gcf) if gcf else None)
        LIGHT = LT.auto_light(sh)
        for layer in ("base", "over"):
            for w in order:
                if w == (sh.get("camera") or {}).get("ots"): continue          # drawn as the big foreground shoulder instead
                st_ = states[w]; lit = LIGHT is not None
                if lit:     # each character in its own layer: cel shadow, rim light, bold outer line on restore
                    s_ = st_["size"]; side = 1 if LIGHT["x"] >= st_["x"] else -1
                    bounds = None if st_.get("rot") else skia.Rect(st_["x"] - 900 * s_, st_["y"] - 2600 * s_, st_["x"] + 900 * s_, st_["y"] + 200 * s_)
                    c.saveLayer(bounds, skia.Paint(ImageFilter=LT.make_filter(LIGHT, side, 2000 * s_ * z, t)))
                blur = (z - 1.2) * 2.5 if (focus and w != focus and z > 1.4) else 0
                if blur > .5: soft(c, lambda cc, w=w: self.draw_char(cc, sh, w, states[w], lt, t, layer, states), blur * z)
                else: self.draw_char(c, sh, w, states[w], lt, t, layer, states)
                if lit: LT.up_light(c, LIGHT, st_["x"], st_["y"], st_["size"], t); c.restore()
        for bm in sh.get("beams", []):         # fallen steel shelving: [x1, y1, x2, y2]
            x1, y1, x2, y2 = bm; L = math.hypot(x2 - x1, y2 - y1); a = math.degrees(math.atan2(y2 - y1, x2 - x1))
            c.save(); c.translate(x1, y1); c.rotate(a)
            c.drawRect(skia.Rect(0, -26, L, 26), skia.Paint(Color=A.C('#3A3C42'), AntiAlias=True))
            c.drawRect(skia.Rect(0, -26, L, -14), skia.Paint(Color=A.C('#6A6E78'), AntiAlias=True))
            for k in range(int(L // 60)): c.drawCircle(30 + k * 60, 4, 5, skia.Paint(Color=A.C('#20222A'), AntiAlias=True))
            c.drawRect(skia.Rect(0, -26, L, 26), skia.Paint(Color=A.C(A.LINE), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=4))
            c.restore()
        rim = sh.get("rim")
        if rim:
            c.drawRect(skia.Rect(-2000, -2000, 4000, 4000), skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, 0), (W, 0)], [A.C(rim[0], 110), A.C(rim[0], 0), A.C(rim[1], 0), A.C(rim[1], 110)], [0, .4, .6, 1]), BlendMode=skia.BlendMode.kSrcATop))
        c.restore()
        if "fire" in fx: PL.fire(c, t, sh.get("fire", 1.0))
        if "fire_low" in fx: PL.fire(c, t + 3.1, .32)                                              # low flames in the foreground
        if "smoke" in fx: PL.smoke(c, t)
        c.restore()
        if "rain" in fx: RAIN.front(c, t)
        if "snow" in fx: PF.SNOW.front(c, t, sh.get("wind", .4))
        if "embers" in fx: PF.EMBERS.draw(c, t, sh.get("embers", 1.0))
        if "ash" in fx: PF.EMBERS.draw(c, t + 7, .8, ash=True)
        if "blinds" in fx: PL.blinds_shadow(c)
        # over-the-shoulder foreground: the listener, huge, dark and soft at the edge of frame
        ots = (sh.get("camera") or {}).get("ots")
        if ots and ots in states:
            st = states[ots]; fst = states.get(focus) if focus else None
            left = self.ots_side(sh, lt) < 0; sb = st["size"] * 2.6 * max(1, z / 2)
            ox = W * .1 if left else W * .9; oy = H * .5 - (B.HEAD_Y + 470 * (1.0 if st.get("bed") else float(st["sit"] or 0))) * sb
            soft(c, lambda cc: B.draw_side(cc, st.get("key") or ots, t, ox, oy, sb, facing=1 if left else -1, sit=1 if st.get("bed") else st["sit"], emotion=st["emotion"], blink=0,
                                          talk=st["talk"], extra=st.get("extra"), outfit=st.get("outfit")),
                 9, skia.ColorFilters.Matrix([.45, 0, 0, 0, 0, 0, .45, 0, 0, 0, 0, 0, .5, 0, 0, 0, 0, 0, 1, 0]))
        if sh.get("vignette", True):
            c.drawRect(skia.Rect(0, 0, W, H), skia.Paint(Shader=skia.GradientShader.MakeRadial((W / 2, H / 2), W * .7, [skia.Color(0, 0, 0, 0), skia.Color(0, 0, 0, 120)], [0.6, 1.0])))

    # ---- audio mix
    # ---- sound: voices, music cues, ambience beds and effects (stereo)
    def _pan(self, sh, who):
        if who not in sh.get("_cast", {}): return 0.0
        return max(-1, min(1, (self.state(sh, who, 0)["x"] - W / 2) / (W / 2))) * .45

    def _auto_fx(self, sh):
        """Effects implied by what happens on screen: footsteps, clothes, phone, heart monitor, flash cuts."""
        ev = []; t0 = sh["_t0"]; place = sh.get("place"); fx = sh.get("fx") or []
        surf = S.STEP_FOR_PLACE.get(place, "hard")
        for who, tr in sh.get("_cast", {}).items():
            last = None; side = tr.spec.get("view", "front") == "side"
            for i in range(int(sh["dur"] * 100)):
                lt = i / 100; st = self.state(sh, who, lt); s = st["size"]
                moving = abs(st["vx"]) > 20; ph = None; run = False
                if moving and (st["view"] == "side" or side):
                    if st["run"]: ph = st["dist"] / (1300 * s); run = True
                    elif st["walk"]: ph = st["dist"] / (780 * s)
                elif moving: ph = lt
                k = None if ph is None else math.floor(ph * 2)
                if k is not None and last is not None and k != last:
                    g = min(1.3, s / .42) * (.55 if run else .38)
                    ev.append((t0 + lt, ("run_" if run else "step_") + ("wet" if surf == "wet" else "hard" if run else surf), g, self._pan_x(st["x"]), k))
                last = k
            for key in tr.keys:                                   # clothes: outfit/items/sit/hug/hold/touch changes
                if any(x in key for x in ("outfit", "items")): ev.append((t0 + key.get("t", 0), "rustle", .5, 0, 0))
                elif any(x in key for x in ("sit", "hug", "hold", "touch", "pose")): ev.append((t0 + key.get("t", 0), "rustle_soft", .3, 0, 0))
        ins = sh.get("insert")
        if ins and ins.get("kind") == "phone":
            ev.append((t0 + ins.get("arrive", .5), "phone_buzz" if ins.get("missed") else "phone_ding", .5, 0, 0))
        if "ecg" in fx:
            k0 = math.ceil(t0 * .9); k1 = math.floor((t0 + sh["dur"]) * .9)
            for k in range(k0, k1 + 1): ev.append((k / .9, "ecg_beep", .16, .5, 0))
        explicit = sh.get("sfx", [])
        if sh.get("in") == "flash" and not any(e.get("t", 0) < .3 for e in explicit): ev.append((t0, "impact", .7, 0, 0))
        for e in explicit: ev.append((t0 + e.get("t", 0), e["s"], e.get("gain", .8), e.get("pan", 0), e.get("var", 0)))
        return ev

    def _pan_x(self, x): return max(-1, min(1, (x - W / 2) / (W / 2))) * .5

    def audio(self, out_wav, shots=None):
        n = int(self.dur * SR) + SR
        voice = np.zeros((2, n), np.float32); music = np.zeros((2, n), np.float32); amb = np.zeros((2, n), np.float32); fxb = np.zeros((2, n), np.float32)
        for sh in self.shots:
            for ln in sh.get("lines", []):
                if "_sig" in ln: S.place_into(voice, ln["_sig"] * ln.get("gain", 1.0), sh["_t0"] + ln["t"], 1.0, 0 if ln.get("vo") else self._pan(sh, ln.get("who")) * .5)
        vact = _box((np.abs(voice[0]) + np.abs(voice[1]) > .01).astype(np.float32), SR // 4)
        vact = np.clip(vact * 3, 0, 1)
        # music: cues that change per shot ("cue": name | "none"), crossfaded; or the legacy single track
        cues = [(0.0, self.d.get("cue"))] + [(sh["_t0"] + sh.get("cue_at", 0), sh["cue"]) for sh in self.shots if "cue" in sh]
        if any(c for _, c in cues):
            segs = []
            for i, (ta, c) in enumerate(cues):
                if i and c == segs[-1][1]: continue
                segs.append([ta, c])
            for i, (ta, c) in enumerate(segs):
                tb = segs[i + 1][0] if i + 1 < len(segs) else n / SR
                if not c or c == "none": continue
                m = load_audio_st(SC.cue(c)); a, b = int(ta * SR), int(min(n / SR, tb + 2.0) * SR)
                reps = int(np.ceil((b - a) / m.shape[1])) + 1; seg = np.tile(m, (1, reps))[:, : b - a] * SC_GAIN.get(c, 1.0)
                env = np.ones(b - a, np.float32); fi = int(1.0 * SR if i else .05 * SR); env[:fi] = np.linspace(0, 1, fi)
                fo0 = int((tb - ta) * SR)
                if fo0 < b - a: fl = (b - a) - fo0; env[fo0:] = np.linspace(1, 0, fl)
                music[:, a:b] += seg * env
            music *= self.d.get("music_volume", .5)
        elif self.d.get("music", "default"):
            mus = self.d.get("music", "default")
            mp = PA.MUSIC if mus == "default" else (mus if os.path.isabs(mus) else os.path.join(self.dir, mus))
            if mus == "default" and not os.path.exists(mp): subprocess.run([sys.executable, os.path.join(PA.HERE, "music.py")], check=True)
            m = load_audio_st(mp)[:, int(self.d.get("music_start", 0) * SR):]
            reps = int(np.ceil(n / max(1, m.shape[1]))); music += np.tile(m, (1, reps))[:, :n] * self.d.get("music_volume", .55)
        fade = np.ones(n, np.float32); f = int(1.5 * SR); fade[-f - SR:-SR] = np.linspace(1, 0, f); fade[-SR:] = 0
        music *= (1 - .6 * vact) * fade
        # ambience: one continuous bed per name, gated per shot and smoothed at the joins
        gains = {}; last = []
        for sh in self.shots:
            place = sh.get("place"); fx = sh.get("fx") or []
            if "amb" in sh: names = [sh["amb"]] if isinstance(sh["amb"], str) else list(sh["amb"] or [])
            elif "card" in sh: names = []
            elif place: names = [S.AMB_FOR_PLACE[place]] if place in S.AMB_FOR_PLACE else []
            else: names = [x for x in last] if sh.get("insert") else []
            if "rain" in fx and "port" not in names and "street" not in names and "rain" not in names: names.append("rain")
            if any(x in fx for x in ("fire", "fire_back", "fire_low")): names.append("fire")
            g = sh.get("amb_gain", .7 if (sh.get("insert") and not place) else 1.0)
            a, b = int(sh["_t0"] * SR), int(sh["_t1"] * SR)
            for nm in names: gains.setdefault(nm, np.zeros(n, np.float32))[a:b] = g
            last = names
        k = int(.3 * SR)
        for nm, g in gains.items():
            g = _box(g, k)
            amb += S.ambience(nm, n / SR)[:, :n] * g
        amb *= (1 - .3 * vact) * self.d.get("amb_volume", 1.0)
        # effects
        for sh in self.shots:
            for (ta, name, g, pan, var) in self._auto_fx(sh):
                try: S.place_into(fxb, S.shot(name, var), ta, g * self.d.get("sfx_volume", 1.0), pan)
                except KeyError: print("unknown sfx:", name)
        mix = voice + music + amb + fxb
        mix = np.tanh(mix * 1.2) / np.tanh(1.2)                    # gentle limiter
        pk = np.max(np.abs(mix)) if mix.size else 1
        if pk > .97: mix *= .97 / pk
        if shots:
            a, b = int(shots[0] * SR), int(shots[1] * SR); mix = mix[:, a:b]
        with wave.open(out_wav, "wb") as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix.T, -1, 1) * 32767).astype(np.int16).tobytes())

    # ---- rendering: every shot is cached as its own video segment (keyed by its content + the code), then joined
    def _code_hash(self):
        import hashlib; h = hashlib.sha1()
        for f in sorted(os.listdir(PA.HERE)):
            if f.endswith(".py"): h.update(open(os.path.join(PA.HERE, f), "rb").read())
        return h.hexdigest()[:12]

    def _shot_key(self, sh, nframes, code):
        import hashlib
        clean = {k: v for k, v in sh.items() if not k.startswith("_")}
        if "lines" in clean: clean["lines"] = [{k: v for k, v in ln.items() if not k.startswith("_")} for ln in clean["lines"]]   # drop loaded audio/envelopes
        voices = [(ln.get("voice"), os.path.getsize(os.path.join(self.dir, ln["voice"])) if ln.get("voice") and os.path.exists(os.path.join(self.dir, ln["voice"])) else 0) for ln in sh.get("lines", [])]
        blob = json.dumps([clean, self.d.get("cast", {}), nframes, voices, code, FPS, W, H], sort_keys=True, ensure_ascii=False)
        return hashlib.sha1(blob.encode()).hexdigest()[:20]

    def render(self, out, shot_range=None, cache=True):
        a, b = shot_range or (0, len(self.shots) - 1)
        t0, t1 = self.shots[a]["_t0"], self.shots[b]["_t1"]
        jobs = max(1, int(os.environ.get("ANIME_JOBS", os.cpu_count() or 1))); pool = None
        if jobs > 1:          # fork the workers first, while this process has no extra threads (audio libraries start some)
            import multiprocessing as mp
            pool = mp.get_context("fork").Pool(jobs, initializer=_init_worker, initargs=(self.path,))
        wav = PA.work(self.name + "_mix.wav"); self.audio(wav, (t0, t1))
        cdir = PA.work("shot_cache"); os.makedirs(cdir, exist_ok=True); code = self._code_hash()
        segs = []; done = fresh = 0
        try:
            for sh in self.shots[a:b + 1]:
                f0, f1 = int(round(sh["_t0"] * FPS)), int(round(sh["_t1"] * FPS)); nf = f1 - f0
                if nf <= 0: continue
                seg = os.path.join(cdir, self._shot_key(sh, nf, code) + ".mp4"); segs.append(seg)
                if cache and os.path.exists(seg): done += 1; continue
                ff = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                                       "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19", "-r", str(FPS), seg + ".tmp.mp4"], stdin=subprocess.PIPE)
                times = [min(max((f0 + k) / FPS, sh["_t0"] + 1e-6), sh["_t1"] - 1e-6) for k in range(nf)]
                if pool is not None:
                    for buf in pool.imap(_render_frame, times, chunksize=4): ff.stdin.write(buf)
                else:
                    for tt in times: ff.stdin.write(self.frame(tt).toarray(colorType=skia.kRGBA_8888_ColorType).tobytes())
                ff.stdin.close(); ff.wait(); os.replace(seg + ".tmp.mp4", seg); fresh += 1
                print(f"  shot {sh['_i'] + 1}/{len(self.shots)} rendered ({nf} frames)", flush=True)
        finally:
            if pool: pool.close(); pool.join()
        lst = PA.work(self.name + "_concat.txt")
        with open(lst, "w") as f:
            for sg in segs: f.write(f"file '{sg}'\n")
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-i", wav, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                        "-shortest", out], check=True)
        print(f"  {fresh} shots rendered, {done} from cache")
        self.write_srt(os.path.splitext(out)[0], t0, t1)
        return out

    def write_srt(self, base, t0=0.0, t1=None):
        """Subtitles as files for YouTube: <base>.en.srt, <base>.ar.srt and <base>.srt (English line above Arabic)."""
        def ts(x):
            x = max(0.0, x); h = int(x // 3600); m = int(x % 3600 // 60); s_ = x % 60
            return f"{h:02d}:{m:02d}:{int(s_):02d},{int(round((s_ % 1) * 1000)) % 1000:03d}"
        cues = []
        for sh in self.shots:
            for ln in sh.get("lines", []):
                a = sh["_t0"] + ln["t"]; b = min(a + ln["dur"], sh["_t1"])
                if t1 is not None and (b <= t0 or a >= t1): continue
                cues.append((a - t0, b - t0, ln.get("en", ""), ln.get("ar", "")))
        for suffix, pick in ((".en.srt", lambda c: c[2]), (".ar.srt", lambda c: c[3]), (".srt", lambda c: "\n".join(x for x in (c[2], c[3]) if x))):
            with open(base + suffix, "w", encoding="utf-8") as f:
                k = 0
                for c in cues:
                    txt = pick(c)
                    if not txt: continue
                    k += 1; f.write(f"{k}\n{ts(c[0])} --> {ts(c[1])}\n{txt}\n\n")

_W = None
def _init_worker(path):
    global _W
    _W = Scene(path)
def _render_frame(t):
    return _W.frame(t).toarray(colorType=skia.kRGBA_8888_ColorType).tobytes()

def main(argv):
    import argparse
    ap = argparse.ArgumentParser(); ap.add_argument("scene"); ap.add_argument("-o", "--out"); ap.add_argument("--at"); ap.add_argument("--shots")
    ap.add_argument("--no-cache", action="store_true"); ap.add_argument("--json", help="screenplay only: write the generated scene JSON here")
    a = ap.parse_args(argv)
    sc = Scene(a.scene)
    if a.json:
        json.dump({k: v for k, v in sc.d.items()}, open(a.json, "w", encoding="utf-8"), ensure_ascii=False, indent=1); print(a.json); return
    if a.at:
        for x in a.at.split(","):
            p = PA.out(f"{sc.name}_{float(x):05.1f}.jpg"); sc.frame(float(x)).save(p, skia.kJPEG); print(p)
        return
    rng = None
    if a.shots:
        p = a.shots.split("-"); rng = (int(p[0]) - 1, int(p[-1]) - 1)
    out = a.out or PA.out(sc.name + ".mp4")
    print(sc.render(out, rng, cache=not a.no_cache), f"{sc.dur:.1f}s")

if __name__ == "__main__":
    main(sys.argv[1:])
