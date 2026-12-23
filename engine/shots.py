"""Shot library. Each shot is built from its story.json spec + timeline, and drawn per frame:
world (cached background + actors + world props) -> lighting -> overlays -> grade -> screen overlays."""
import math, random
import skia
from .kit import *
from .sets import SETS, block
from .props import DOCS, draw_prop, sleeve, bills, arrow, ICONS as ICONS_
from .fx import poplabel, stamp, tag, lower_third, typed, ring, bubble, number_badge
from . import atmos
from . import fastpix as _FP
from . import cine
from . import fx_pro
from . import yemen2 as YE2
from . import typo
from . import idle as IDLE
from . import hands as HD
from . import setvar as SV
from . import work as WK
from . import series as SER
from . import journey as JR
from . import epic as EP
from . import prison as PB
from . import i18n as I18N
from .scenery import FLOORS
from .scenes_modern import FLOORS as _MF, DEFAULT_TIME as _MDT
FLOORS = {**FLOORS, **_MF}

PADX, PADY = 420, 260
EXT_FLOOR = 420
SEPARATE = os.environ.get("TS_SEPARATE", "1") != "0"   # 4.28: figure / ground separation behind characters   # 4.28: extra floor painted under the set for zoomed-out 9:16 shots (design px)


def _extend_floor(img, n):
    """The painted floor continued n px further down: the last rows repeated, sinking into shadow (no black band under the set)."""
    import numpy as np
    a = img.toarray() if hasattr(img, "toarray") else np.asarray(img)
    a = np.ascontiguousarray(a); h = a.shape[0]; base = a[h - 24:h].astype(np.float32).mean(axis=0)   # the floor's own colours, column by column
    k = (1.0 - .32 * (np.arange(n, dtype=np.float32) / max(n - 1, 1)) ** 1.3)[:, None, None]
    ext = (base[None] * k).clip(0, 255).astype(np.uint8); ext[..., 3] = 255
    out = np.ascontiguousarray(np.concatenate([a, ext], axis=0)); return np_image(out)
OUTDOOR = ('desert', 'mountains', 'oasis', 'sea', 'forest', 'ancient', 'castle', 'village', 'souq')  # these default to daylight
LABEL_SLOTS = [(330, -5), (560, 4), (780, -3), (200, 5)] if not NARROW else [(400, -4), (580, 4), (250, -3), (720, 4)]


def colr(v, d=LIME): return NAMED.get(v, v) if v else d


WORLD_SETS = ("river",)   # 4.15: sets whose x positions matter (banks): no narrow re-packing of the actors


HAIR_SWAP = os.environ.get("TS_HAIR_SWAP", "1") != "0"
_HIGH = ('gesture', 'talk_a', 'talk_b', 'palm', 'present', 'chin', 'shrug', 'wave', 'head', 'hat', 'up')


def _back_hair(look):
    h = (look or {}).get("hair") if isinstance(look, dict) else None
    return h in ("ponytail", "long", "braid", "bun", "pigtails", "wavy_long")


def _raised(a):
    """Is this arm spec up by the head? (a name, or ('lerp', a, b, k) while easing between two)."""
    if isinstance(a, tuple) and a and a[0] == 'lerp': return _raised(a[1]) or _raised(a[2])
    return a in _HIGH


class Actor:
    """A cast member in a shot, with pose/emotion beats, idle motion, blinks and voice lip-sync."""
    def __init__(self, shot, d, x, y, s, face):
        self.sh = shot; self.d = d; self.look = shot.cast[d["id"]]; self.x = d.get("x", x); self.y = y; self.s = d.get("s", s)
        self.face = d.get("face", face); self.ph = (sum(map(ord, d["id"])) % 17) / 3.0
        self.base = dict(pose=d.get("pose", "idle"), emotion=d.get("emotion", "neutral"), face=self.face)
        self.beats = sorted([dict(b, t=shot.cue(b.get("at"))) for b in shot.spec.get("beats", []) if b.get("who", d["id"]) == d["id"]]
                            + [dict(b, t=shot.cue(b.get("at"))) for b in d.get("beats", [])], key=lambda b: b["t"])
        self.talk = shot.tl.talk_spans(shot.sh, d.get("talk", shot.spec.get("talk") if shot.spec.get("who") == d["id"] else None))
        self.walk = d.get("walk"); self.enter = d.get("enter"); self.exit = d.get("exit")
        self.jobs = {}
        if WK.LIVE:   # PRO 4.12: work recipes - their sounds go into the shot's sound list
            for p_, tb_ in [(self.base["pose"], shot.t0)] + [(b["pose"], b["t"]) for b in self.beats if "pose" in b]:
                if WK.is_work(p_): shot.events.extend(self.job(p_, tb_).sfx())
        if WK.norm(self.base["pose"]) == "swim" and "y" not in d: self.y = JR.swim_y(self.s)   # 4.15: a swimmer sits in the river by himself
        self.head = (self.x, self.y - 420 * self.s); self.ov = None  # ov: per-frame overrides set by the Stage engine (x, y, s, pose, emotion, face, tb, walking, alpha, item, outfit ...)

    def pos_at(self, t):
        """x of the actor at time t (same motion rules as draw): used by the camera to follow / track."""
        if getattr(self, "pos_fn", None): return self.pos_fn(t)
        t0, t1 = self.sh.t0, self.sh.t1; x = self.x
        if self.walk: x = lerp(self.walk[0], self.walk[1], K(t, t0 + .1, max(.5, (t1 - t0) - .4)))
        elif self.enter: x = lerp(self.sh.edge(self.enter), self.x, ease_out(K(t, t0, 1.1)))
        if self.exit:
            u = K(t, t1 - 1.1, 1.0)
            if u > 0: x = lerp(x, self.sh.edge(self.exit), u * u)
        fl = self.flee(t)
        if fl: x = fl[0]
        return x

    def flee(self, t):
        """4.29: shells land near people: after the first hit they duck, then run away from it (x, direction, how long they have run)."""
        sh = getattr(self.sh, "shelling", None)
        if not sh or self.ov or self.d.get("flee", sh.get("flee", True)) is False or not sh.get("_plan"): return None
        ti, sx, _ = min(sh["_plan"]); react = ti + .15 + (self.ph % 1.0) * .3
        if t < ti: return None
        d = self.d.get("flee_dir") or (1 if self.x > sx or (self.x == sx and self.ph % 2 > 1) else -1)
        u = max(0.0, t - react); return self.x + d * (300 * u + 330 * u * u), d, u, t - ti

    def state(self, t):
        st = dict(self.base); prev = dict(self.base); tb = self.sh.t0
        for b in self.beats:
            if t >= b["t"]:
                prev = dict(st); tb = b["t"]
                for k in ("pose", "emotion", "face"):
                    if k in b: st[k] = b[k]
        return st, prev, tb

    def job(self, pose, tb):
        k = (WK.norm(pose), round(tb, 3))
        if k not in self.jobs:
            ra = self.d.get("result_at", self.sh.spec.get("result_at")); tr = self.sh.cue(ra) if ra is not None else None
            rs = self.d.get("result", self.sh.spec.get("result")); opts = self.d.get("work")
            if WK.norm(pose) == "swim":   # 4.15: he swims the way he moves (or faces)
                opts = dict(opts or {}); opts.setdefault("dir", 1 if ((self.walk and self.walk[1] > self.walk[0]) or (not self.walk and self.face >= 0)) else -1)
            self.jobs[k] = WK.Job(pose, tb, self.sh.t1, tr, rs == "fail", I18N.LANG == "ar", opts, rs == "hide")
        return self.jobs[k]

    def mouth_active(self, t): return any(a - .02 <= t <= b for a, b in self.talk)

    def mouth_at(self, t):
        for a, b in self.talk:
            if a - .02 <= t <= b: return self.sh.mouth(t)
        return None

    def draw(self, c, t):
        st, prev, tb = self.state(t); t0, t1 = self.sh.t0, self.sh.t1; ov = self.ov
        if ov:
            st = dict(st, **{k: ov[k] for k in ('pose', 'emotion') if k in ov}); prev = dict(prev, pose=ov.get('prev_pose', st['pose']), face=ov.get('face', st['face'])); tb = ov.get('tb', tb)
            if 'face' in ov: st['face'] = ov['face']
        wk = None
        if WK.is_work(st["pose"]):
            bk_ = 1 + (self.look.get('bw', 84) / 84 - 1) * .8; wk = WK.frame(self.job(st["pose"], tb if tb > t0 else t0), t, bk_)
            if wk[1] and "emotion" not in self.d and st["emotion"] == self.base["emotion"] and not (ov and 'emotion' in ov): st = dict(st, emotion=wk[1])
        fl = self.flee(t)
        if fl: st = dict(st, emotion="scared", pose="idle")
        eyes, mouth, brow, btilt, ex = EMOTIONS.get(st["emotion"], EMOTIONS["neutral"])
        k = K(t, tb, .3); pa = POSES.get(prev["pose"], POSES["idle"]); pb = POSES.get(st["pose"], POSES["idle"])
        arms = tuple((pa[i], pb[i], k) if pa[i] != pb[i] and k < 1 else pb[i] for i in range(2))
        face = lerp(prev["face"], st["face"], back(k, 1.2)) if prev["face"] != st["face"] else st["face"]
        x = ov['x'] if ov and 'x' in ov else self.x; legs = None; walking = bool(ov and ov.get('walking')); yy = ov['y'] if ov and 'y' in ov else self.y; ss = ov['s'] if ov and 's' in ov else self.s; look = dict(self.look, **ov['look']) if ov and 'look' in ov else self.look; bob = 2 + 2 * math.sin(t * 3 + self.ph); tilt = 1.4 * math.sin(t * 2.2 + self.ph)
        if ov: pass
        elif self.walk:
            u = K(t, t0 + .1, max(.5, (t1 - t0) - .4)); x = lerp(self.walk[0], self.walk[1], u); walking = 0 < u < 1
        elif self.enter:
            u = K(t, t0, 1.1); x0 = self.sh.edge(self.enter); x = lerp(x0, self.x, ease_out(u)); walking = u < .97
        if self.d.get("climb") and not ov:   # PRO 4.13: up a pipe / a ladder over the shot
            cy = self.d["climb"]; yy = lerp(cy[0], cy[1], ease(K(t, t0 + .2, max(.5, (t1 - t0) - .5))))
        if self.exit and not ov:
            u = K(t, t1 - 1.1, 1.0); x1 = self.sh.edge(self.exit)
            if u > 0: x = lerp(x, x1, u * u); walking = True
        if fl:
            x = fl[0]
            if fl[2] > 0: walking = True
        if fl and fl[2] > 0:   # running away: quicker strides, hands over the head, leaning forward
            ph = (t - t0) * 17; legs = walk_legs(ph); bob = 10 * abs(math.sin(ph)); tilt = 6 * fl[1]; face = .85 * fl[1]; arms = ('head', 'head')
        elif fl:   # the blast: a flinch on the spot, arms up
            legs = None; bob = -14 * math.sin(min(1.0, fl[3] / .15) * math.pi); tilt = 0; arms = ('head', 'head')
        elif walking:
            ph = (t - t0) * 11; legs = walk_legs(ph); bob = 7 * abs(math.sin(ph)); tilt = 3 * math.sin(ph)
            face = ov['face'] if ov and 'face' in ov else .7 if (self.walk and self.walk[1] > self.walk[0]) or self.enter == "left" or (self.exit == "right" and K(t, t1 - 1.1, 1) > 0) else -.7
        if walking and st["pose"] == "idle" and not fl: sw = .5 + .5 * math.sin((t - t0) * 11); arms = (('lerp', 'sw1', 'sw2', sw), ('lerp', 'sw2', 'sw1', sw))
        if HD.LIVE and st["pose"] in HD.TALK_SETS and not walking and k >= 1 and self.d.get("hands", True) is not False:   # hands move with the speech
            spans = self.talk or ([] if any(o.talk for o in self.sh.actors) else [(t0, t1 - .35)])   # narrated shot: the explaining host gestures with the voice
            sp = next(((a_, b_) for a_, b_ in spans if a_ - .02 <= t <= b_ + .3), None)
            if sp:
                ta = HD.talk_arms(min(t, sp[1]), self.ph, st["pose"], sp[0])
                if t > sp[1]:   # the sentence ended: the hands ease back to the pose
                    kk = (t - sp[1]) / .3; kk = .5 - .5 * math.cos(math.pi * min(kk, 1)); ta = tuple(('lerp', ta[i], arms[i], kk) for i in range(2))
                arms = ta
        gz = 0
        if self.sh.spec.get("gaze") == "auto" and len(self.sh.actors) > 1 and not walking and not self.mouth_active(t):
            for o in self.sh.actors:
                if o is self: continue
                sp = [(a, b) for a, b in o.talk if a - .02 <= t <= b]
                if sp:
                    ox = o.pos_fn(t) if getattr(o, 'pos_fn', None) else o.x; d = 1 if ox > x else -1; w = ease_out(K(t, sp[0][0], .4)); face = lerp(face, .6 * d, w); gz = .9 * d * w; break
        bn = self.d.get("banner")
        if bn: look = dict(look, item="flag", flag=EP.banner_color(bn))   # 4.17: he carries his side's flag
        kw = {}; sq_ov = None
        if st["pose"] in PRO.PROFILE: face = 1.0 if face >= 0 else -1.0
        if st["pose"] in PRO.ACTIONS:
            r = dict(PRO.ACTIONS[st["pose"]](t - (tb if tb > t0 else t0), face, **({"seat": ov["seat"]} if ov and ov.get("seat") else {})))
            arms = r.pop('arms', arms); legs = r.pop('legs', legs) if 'legs' in r else legs; bob = r.pop('bob', bob); sq_ov = r.pop('squash', None); kw = r
        if wk: arms = wk[0]; bob = getattr(wk[2], 'bob', 0.0); sq_ov = 0.0; tilt = 0.0   # the hands work on the table: the body holds still
        if ov and ov.get('arms'): arms = ov['arms']   # 4.18: duels / embraces drive the arms directly
        if self.sh.angle == 'side_view': face = 1.0 if face >= 0 else -1.0
        if self.sh.angle == 'rear_view': kw['rear'] = True
        m = self.mouth_at(t); vis = self.sh.env.vis_at(t) if (m and self.sh.spec.get("lipsync", "v4") != "v3") else None
        if m and vis: mouth = 'vis'; kw['vis'] = vis; bob += 2.5 * vis[0]
        elif m: mouth = {'open': 'open', 'mid': 'mid', 'closed': mouth if mouth in ('smile', 'smirk', 'flat') else 'flat'}[m]; bob += 3 if m == 'open' else 0
        if wk: bob = getattr(wk[2], 'bob', 0.0)
        live = IDLE.LIVE and self.d.get("idle", self.sh.spec.get("idle", getattr(self.sh.tl, "story", {}).get("idle", True))) is not False and not walking and not (ov and ov.get('noidle'))
        glance = 0.0
        if live:
            eyes = IDLE.eyes_at(t, self.ph, eyes, tb if tb > t0 else None)
            if st["pose"] not in PRO.ACTIONS and not wk:
                lift, stretch = IDLE.breath(t, self.ph, bool(m)); dx, tl = IDLE.weight(t, self.ph)
                bob = bob - (2 + 2 * math.sin(t * 3 + self.ph)) + lift; tilt = tl; kw['shift'] = dx if legs is None else 0.0; stretch_ = stretch
            if not gz and not m and not ex.get('pupil'): glance = IDLE.glance(t, self.ph)
        elif eyes != 'closed' and blink(t, 2.5, self.ph): eyes = 'closed'
        if st["pose"] in ("facepalm",): eyes = 'closed'
        ro = EP.ride_opts(self.d); rf = None; rdy = 0.0
        if ro is not None:   # 4.17: on horseback - side view, legs down the flank, hands on the reins
            rf = EP.rider_frame(ro, t, t0, walking, face, ss); face = rf["face"]; legs = rf["legs"]; bob = rf["bob"]; tilt = 0.0; rdy = rf["dy"]
            kw['hipdrop'] = rf["hipdrop"]; kw.pop('shift', None); kw.pop('legs_front', None)
            if walking or st["pose"] == "idle": arms = ('hold', 'hold')
        sq = .06 * math.sin(K(t, t0, .26) * math.pi) + (.06 * math.sin(K(t, tb, .26) * math.pi) if tb > t0 else 0)
        if sq_ov is not None: sq = sq_ov
        elif live and st["pose"] not in PRO.ACTIONS and not wk: sq += stretch_
        sweat = (t - t0) * 1.1 if ex.get('sweat') else -1
        sparkle = (t - tb) / .3 if ex.get('sparkle') and t - tb < 1.2 else 0
        al = ov.get('alpha', 1.0) if ov else 1.0
        if al <= 0.01: self.head = (x, yy + HEAD_CY * ss); self.face_light = None; return
        if al < .99: c.saveLayer(None, skia.Paint(Alpha=int(255 * al)))
        if rf: EP.draw_ride_back(c, ro, rf, x, yy, t, t0)
        if self.sh.dark_ok and not (ov and ov.get('noshadow')) and not rf:
            c.drawOval(skia.Rect(x - 110 * ss, yy - 22 * ss, x + 110 * ss, yy + 22 * ss), fp((0, 0, 0), 110, blur=8))
            if SHADING: c.drawOval(skia.Rect(x - 62 * ss, yy - 9 * ss, x + 62 * ss, yy + 9 * ss), fp((0, 0, 0), 80, blur=3))   # contact: where the feet meet the floor
        if wk: WK.draw_back(c, x, yy, ss, look, wk[2], t)
        bm = self.d.get("beam")
        if bm: arms, look = PB.beam_setup(arms, face, look)
        if HAIR_SWAP and _back_hair(look) and _raised(arms[0]) and not _raised(arms[1]): arms = (arms[1], arms[0])   # 4.28: gesture with the hand away from the ponytail
        draw_char(c, x, yy + rdy, ss, look, face=face, eyes=eyes, mouth=mouth, brow=brow, brow_tilt=btilt, arms=arms,
                  tilt=tilt + (-4 if st["emotion"] in ("smug", "sad", "tired") else 0), bob=bob, squash=sq, sweat=sweat,
                  light=1 if face < 0 else -1, rim='#FFE6B0' if self.sh.night else None, legs=legs, pupil=(gz if gz else ex.get('pupil', 0)), sparkle=sparkle, clock=t, extras=ex, **(dict(kw, glance=glance) if glance else kw))
        if wk: WK.draw_front(c, x, yy, ss, look, wk[2], t, arms, HD.draw)
        if bm: PB.draw_beam(c, x, yy, ss, look, face, t, bm, self.ph)
        if rf: EP.draw_reins(c, rf, x, yy, ss)
        if al < .99: c.restore()
        self.head = (x, yy + rdy + (HEAD_CY + rf["hipdrop"] if rf else HEAD_CY) * ss)
        self.face_light = (self.head[0], self.head[1], HEAD_R * ss, al)   # 4.27: render lifts the night darkness on the face, wherever the actor walks


BG_DEPTH = float(os.environ.get("TS_BG_DEPTH", ".2"))


class Shot:
    kind = "base"; card = False; vig = .64

    def __init__(self, sh, tl, cast, env):
        self.sh = sh; self.spec = sh["spec"]; self.tl = tl; self.cast = cast; self.env = env
        self.t0, self.t1 = sh["t0"], sh["t1"]; self.f0, self.f1 = sh["f0"], sh["f1"]
        self.time = self.spec.get("time", "day" if self.spec.get("set") in OUTDOOR else "dusk" if self.spec.get("set") == "battlefield" else _MDT.get(self.spec.get("set"), "day" if self.spec.get("set") in _MF else "night")); self.night = self.time == "night"; self.dark_ok = True
        self.setname = self.spec.get("set"); self.info = None; self.bg = None; self.mask = None
        self.actors = []; self.cam = self.spec.get("cam", {}); self.shakes = []; self.events = []
        self.angle = cine.norm_angle(self.spec.get("angle")); self.persp = 0.0; self.dof_on = bool(self.spec.get("dof"))
        if not self.dof_on and "dof" not in self.spec and not self.spec.get("actors") and not self.spec.get("chars") and any(x.get("template") == "note" for x in self.spec.get("texts", [])):
            self.spec = dict(self.spec, dof={"blur": 12}); self.dof_on = True   # 4.28: a note seen close: the room behind goes soft
        self.labels = []
        for i, L in enumerate(self.spec.get("labels", [])):
            y, rot = LABEL_SLOTS[i % len(LABEL_SLOTS)]
            self.labels.append(dict(L, t=self.cue(L.get("at"), .25 + .2 * i), y=L.get("y", y), rot=L.get("rot", rot)))
            self.events.append(("pop", self.labels[-1]["t"]))
        st = self.spec.get("stamp")
        if st:
            self.stamp = dict(st, t=self.cue(st.get("at"), .6)); self.shakes.append(self.stamp["t"]); self.events.append(("thud", self.stamp["t"]))
        else: self.stamp = None
        self.extra_sfx = [(e["name"], self.cue(e.get("at"))) for e in self.spec.get("sfx", [])]
        pol = self.spec.get("polaroid")
        self.pol = dict(pol, t=self.cue(pol.get("at"), .7)) if pol else None
        if self.pol: self.events.append(("shutter", self.pol["t"]))
        self.frozen = None
        self.weather = self.spec.get("weather"); self.story = getattr(tl, "story", {}) or {}
        self.grade_name = "sepia" if self.spec.get("flashback") else self.spec.get("grade", self.story.get("grade"))
        self.grade_bg = bool(self.spec.get("grade_bg", self.story.get("grade_bg", False)))   # 4.28: grade only the background, people and text keep their colours
        self.transition = self.spec.get("transition"); self.transition_in = self.spec.get("transition_in")
        for e in self.spec.get("shake", []):
            tt = self.cue(e.get("at"), .3); self.shakes.append(tt); self.events.append(("rumble", tt))
        self.flashes = [self.cue(e.get("at"), .3) for e in self.spec.get("flash", [])]
        self.events += [("flash", ft) for ft in self.flashes]
        if self.spec.get("bubble"): self.events.append(("pop", self.cue(self.spec["bubble"].get("at"), .1)))
        PB.setup(self); EP.setup(self)

    def cue(self, at, default=0.0):
        return self.tl.cue(self.sh, at, default * (self.t1 - self.t0) if default <= 1 else default)

    def mouth(self, t): return self.env.mouth(t)

    # --- background + light caching
    def build_bg(self, c):  # override for non-set shots
        o = dict(self.spec); o.setdefault("time", self.time)
        self.info = SETS[self.setname or "void"](c, o)
        self.draw_decor(c, "back")

    def draw_decor(self, c, layer):
        """PRO 3.0: "decor": [{"icon", "x", "y", "s", "flip", "layer": "back"|"front"}] - extra library icons painted into the cached background (props, parked cars, signs, trees ...)."""
        for d in self.spec.get("decor", []):
            if d.get("layer", "back") != layer: continue
            c.save(); c.translate(self.vmap(d.get("x", 960)) if (hasattr(self, "mx") and not d.get("abs")) else d.get("x", 960), d.get("y", 900)); c.rotate(d.get("rot", 0)); c.scale(d.get("s", .5) * d.get("flip", 1), d.get("s", .5)); ICONS_[d["icon"]](c, 0.0, d.get("opts", {})); c.restore()

    def prepare(self):
        """Cache the static background, the light map (multiply) and the glow map (add) for the whole shot."""
        PW, PH = W + 2 * PADX, H + 2 * PADY
        SV.install(SETS); SV.CURRENT = SV.variant_of(self)   # this shot's set variant (0 = the classic look)
        a, surf = np_surface(int(PW * BGS), int(PH * BGS)); c = surf.getCanvas(); c.clear(C((0, 0, 0))); c.save(); c.scale(BGS, BGS); c.translate(PADX, PADY)
        try: self.build_bg(c)
        finally: SV.CURRENT = 0
        c.restore()
        self.depth_haze(a)
        if self.grade_bg and self.grade_name and not self.card: from . import atmos as _AT; _AT.grade(a, self.grade_name, 0)
        self.bg = np_image(a); info = self.info or {}; self.glow = None
        if self.dof_on:
            d_ = self.spec["dof"]; sg = (d_.get("blur", 9) if isinstance(d_, dict) else 9) * BGS; self.bg = cine.blur_image(self.bg, sg, int(PW * BGS), int(PH * BGS))
        if NARROW and self.vz < .999: self.bg = _extend_floor(self.bg, int(EXT_FLOOR * BGS))   # 4.28: a pulled-back phone frame sees below the painted floor
        if self.spec.get("lighting"):
            amb_, lts_ = cine.lighting_info(self, info, self.spec["lighting"]); info = dict(info, ambient=amb_, lights=lts_)
            if self.spec["lighting"] in ("neon", "noir", "golden") and not self.grade_name: self.grade_name = dict(neon="neon", noir="noir", golden="warm")[self.spec["lighting"]]
        if info.get("ambient") and info.get("lights") is not None and (self.light_on() or self.spec.get("lighting")):
            m, ms = np_surface(PW, PH); mc = ms.getCanvas(); mc.clear(C((255, 255, 255))); mc.save(); mc.translate(PADX, PADY)
            night(mc, info["lights"] + self.extra_lights(), info["ambient"]); mc.restore(); self.mask = np_image(m)
        bulbs = list(info.get("bulbs", [])) + self.extra_glow()
        if bulbs:
            g, gs = np_surface(PW, PH); gc = gs.getCanvas(); gc.clear(C((0, 0, 0))); gc.save(); gc.translate(PADX, PADY)
            for b in bulbs: add_light(gc, *b)
            gc.restore(); self.glow = np_image(g)

    NO_HAZE = ("black", "void", "board", "table", "map", "geomap")

    def depth_haze(self, a):
        """Push the painted set back so the characters read in front of it: blend it a little toward its own
        average colour (less contrast and saturation), most at the horizon and less toward the floor in front.
        Strength: "bg_depth" on the shot or the story (0 = off, default .2)."""
        k = self.spec.get("bg_depth", self.story.get("bg_depth", BG_DEPTH))
        if not k or self.setname in self.NO_HAZE or not self.setname: return
        if self.night: k = float(k) * .7                                       # night keeps its darks: no lift, a lighter touch
        h = a.shape[0]; fl = ((self.info or {}).get("floor") or 1010) + PADY
        y = np.arange(h, dtype=np.float32) / BGS
        w = np.clip(1.0 - (y - (fl - 260)) / 520.0, .35, 1.0) * float(k)          # full above the floor line, ~1/3 at the bottom
        rgb = a[..., :3].astype(np.float32); mean = rgb.reshape(-1, 3).mean(axis=0)
        haze = mean + (255.0 - mean) * (0.0 if self.night else .18)             # a slightly lifted average: aerial perspective, not fog
        rgb += (haze - rgb) * w[:, None, None]
        if SEPARATE and self.spec.get("separate", self.story.get("separate", True)) is not False: getattr(self, "_separate", lambda *_: None)(rgb, fl)
        a[..., :3] = np.clip(rgb, 0, 255).astype(np.uint8)

    def _separate(self, rgb, fl):
        """4.28: figure / ground. When a character's clothes are about as light as the wall behind them (a purple robe on a
        maroon wall), the wall behind them goes a little darker (or lighter, for a dark outfit) in a soft halo, so the eye finds
        them first. Works on the cached set (rgb, float, native channel order: luminance weights are symmetric enough)."""
        h, w_ = rgb.shape[:2]; done = False
        Y = lambda c: .299 * c[0] + .587 * c[1] + .114 * c[2]
        for a in self.actors:
            col = (a.look or {}).get("color") if isinstance(a.look, dict) else getattr(a.look, "get", lambda k, d=None: None)("color")
            if not col or not isinstance(col, str) or not col.startswith("#"): continue
            cr = [int(col[i:i + 2], 16) for i in (1, 3, 5)]; ya = Y(cr)
            xs = [a.x] + list(a.walk or []); x0w, x1w = min(xs) - 230 * a.s, max(xs) + 230 * a.s; y0w, y1w = a.y - 640 * a.s, a.y - 40 * a.s
            X0, X1 = int(max(0, (x0w + PADX) * BGS)), int(min(w_, (x1w + PADX) * BGS)); Y0, Y1 = int(max(0, (y0w + PADY) * BGS)), int(min(h, (y1w + PADY) * BGS))
            if X1 - X0 < 8 or Y1 - Y0 < 8: continue
            reg = rgb[Y0:Y1, X0:X1]; yb = float(Y(reg.reshape(-1, 3).mean(axis=0)[::-1] if BGR else reg.reshape(-1, 3).mean(axis=0)))
            d = ya - yb
            if abs(d) >= 46: continue
            amt = (46 - abs(d)) / 46 * .36                                   # up to 36 % darker / lighter at the centre
            cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2; rx, ry = (X1 - X0) / 2 * 2.1, (Y1 - Y0) / 2 * 1.5
            gx0, gx1 = int(max(0, cx - rx)), int(min(w_, cx + rx)); gy0, gy1 = int(max(0, cy - ry)), int(min(h, cy + ry))
            yy, xx = np.mgrid[gy0:gy1, gx0:gx1].astype(np.float32); f = np.clip(1 - ((xx - cx) / rx) ** 2 - ((yy - cy) / ry) ** 2, 0, 1) ** .8 * amt
            sub = rgb[gy0:gy1, gx0:gx1]
            sub *= (1 - f)[..., None]                                          # the wall behind them sinks a little (negative fill)
            if os.environ.get("TS_DEBUG_SEP"): print(f"separate: {a.d['id']} clothes Y={ya:.0f} wall Y={yb:.0f} -> {amt:.2f}")
            done = True
        return done

    def light_on(self): return True
    def extra_lights(self): return [('pool', a.x, a.y - 300 * a.s, 330 * a.s, .55) for a in self.actors]
    def extra_glow(self): return []

    def draw_bg(self, c):
        if _FP.draw_image_fast(c, self.bg, -PADX, -PADY, 1.0 if BGS == 1 else 1 / BGS): return   # 4.27: OpenCV resample (same picture)
        if BGS == 1: c.drawImage(self.bg, -PADX, -PADY, LINEAR)
        else: c.save(); c.translate(-PADX, -PADY); c.scale(1 / BGS, 1 / BGS); c.drawImage(self.bg, 0, 0, LINEAR); c.restore()

    # --- per-frame layers
    def world(self, c, t):
        if self.angle == "top_down" and self.actors: cine.world_topdown(self, c, t); return
        self.draw_bg(c); self.moving(c, t); PB.draw_pre(self, c, t); JR.draw_pre(self, c, t); EP.draw_pre(self, c, t)
        hide = self.actors[0] if (self.angle in ("over_the_shoulder", "first_person") and len(self.actors) > 1) else None
        sil = EP.silhouette(self)
        if sil: from . import epic2 as EP2; c.saveLayer(None, EP2.silhouette_paint())   # 4.18: a hard moment told in silhouette
        for a in sorted(self.actors, key=lambda a: a.y):
            if a is not hide: a.draw(c, t)
        if sil: c.restore()
        self.world_props(c, t); self.draw_fx(c, t); PB.draw_post(self, c, t); JR.draw_post(self, c, t); EP.draw_post(self, c, t)

    def draw_fx(self, c, t):
        for e in self.spec.get("fx", []): fx_pro.draw(c, e["name"], t - self.cue(e.get("at"), 0), self.vmap(e.get("x", 960)), e.get("y", 900), e.get("k", 1), e.get("dur", 1))

    AMBIENT = {"city_modern": [("bird", 210, .38, 22, 2.2), ("bird", 150, .3, 30, 1.6)], "city_gulf": [("bird", 200, .36, 26, 2.0)], "street": [("bird", 200, .34, 24, 2.0)], "park": [("bird", 220, .36, 22, 2.2), ("bird", 160, .3, 30, 1.4)],
               "sea": [("bird", 260, .4, 20, 2.2), ("bird", 200, .32, 26, 1.7)], "port": [("bird", 200, .38, 22, 2.0)], "village": [("bird", 220, .34, 24, 2.0)]}

    def ambient_movers(self):
        """PRO 4.0: "ambient": true -> small things move through the background by themselves (birds crossing, ...). Off by default so old stories render exactly as before."""
        if not self.spec.get("ambient"): return []
        out = []; dur_all = max(1.0, self.t1 - self.t0)
        for i, (ic, y, sc, bob, spd) in enumerate(self.AMBIENT.get(self.setname, [])):
            d = dur_all * 1.6 / spd; out.append(dict(icon=ic, y=y, s=sc, bob=bob / 10, **{"from": -200 - 140 * i, "to": 2100}, at="+%.2f" % (.3 + .9 * i), dur=d))
        return out

    def moving(self, c, t):
        """PRO 3.0: "moving": [{"icon", "y", "s", "from", "to", "at", "dur", "bob"}] - things that travel through the background (cars, a bird, a plane ...)."""
        for m in self.spec.get("moving", []) + self.ambient_movers():
            t0_ = self.cue(m.get("at"), 0); u = K(t, t0_, m.get("dur", self.t1 - self.t0)) if t >= t0_ else -1
            if u < 0 or u >= 1.0 and not m.get("hold"): continue
            fe = lambda v: v if not NARROW else (self.edge("left") if v < 0 else self.edge("right") if v > W else self.vmap(v))
            x = lerp(fe(m.get("from", -200)), fe(m.get("to", 2100)), ease(u) if m.get("ease") else u)
            y = m.get("y", 900) + m.get("bob", 0) * math.sin(t * 9)
            c.save(); c.translate(x, y); c.scale(m.get("s", .5) * (1 if m.get("to", 2100) >= m.get("from", -200) else -1) * m.get("flip", 1), m.get("s", .5)); ICONS_[m["icon"]](c, t, m.get("opts", {})); c.restore()

    def world_props(self, c, t):
        for p in self.spec.get("props", []):
            tt = self.cue(p.get("at"), 0); u = K(t, tt, .35)
            if t >= tt: draw_prop(c, p["icon"], self.vmap(p.get("x", 1500)), p.get("y", 760), p.get("s", .6) * back(u, 1.5), t, rot=p.get("rot", 0), **{k: v for k, v in p.items() if k not in ("icon", "x", "y", "s", "at", "rot")})

    def _narrow_slots(self):
        """Phone frame: the label slots are fixed heights, so put labels that have no y of their own where no face is:
        above the highest head when there is room (inside the visible frame), else on the bodies, never on a face."""
        self._nslots = True
        if not (NARROW and self.actors and self.labels): return
        try: z, fx, fy = self.camera(.5)[:3]
        except Exception: return
        top_vis = fy - H / (2 * z) + (70 + (SER.bottom(self.tl) + (90 if self.spec.get("tag") else 0) if self.story.get("parts") else 0)) / z; bot_vis = fy + H / (2 * z) - (300 if getattr(self.tl, "captions", None) else 120) / z
        tops = [a.y + (HEAD_CY - HEAD_R - 10) * a.s for a in self.actors]; bots = [a.y + (HEAD_CY + HEAD_R + 20) * a.s for a in self.actors]
        step = 165 / max(z, .5) ** .5; free = [L for i, L in enumerate(self.labels) if "y" not in self.spec["labels"][i]]
        y = min(tops) - 20; rest = []                                            # baselines going up from just above the heads
        for L in free:
            if y - 100 >= top_vis: L["y"] = y; y -= step
            else: rest.append(L)
        y = max(bots) + 110                                                      # no room above: on the bodies, under the faces
        for L in rest: L["y"] = min(y, bot_vis); y += step

    def _sub_clear(self):
        from . import syria2 as SY2
        zs = [z_ for z_ in SY2.subscribe_zones(self.tl, VW, H) if z_[1] < self.t1 and self.t0 < z_[2]]
        if not zs: return
        try: z, fx, fy = self.camera(.5)[:3]
        except Exception: return
        top = min(r[1] for r, _, _ in zs); bot = max(r[3] for r, _, _ in zs)
        for L in self.labels:
            sz = L.get("size", 120) * .8; sy = (L["y"] - fy) * z + H / 2
            if sy + sz * .3 > top - 10 and sy - sz * .85 < bot + 10:   # it would touch the band: lift it above (or under, if no room above)
                ny = top - 24 - sz * .3
                if ny - sz < 230: ny = bot + 24 + sz * .85
                L["y"] = fy + (ny - H / 2) / z

    def over(self, c, t):
        if not getattr(self, "_nslots", False):
            self._narrow_slots()
            if NARROW and self.labels: self._sub_clear()   # 4.24: labels never sit where the subscribe button will appear
        for L in self.labels:
            font = MARKER if L.get("font") == "marker" else None; x = self.vmap(L["x"]) if "x" in L else self.label_x(); mw = max(400, min(1500, 2 * min(x, W - x) - 140)) if not NARROW else (VW / (self.vz * 1.12) - 70) / self._nzoom()
            poplabel(c, L["text"], x, L["y"], t - L["t"], L.get("size", 120), colr(L.get("color"), LIME if len(self.labels) < 2 or self.labels.index(L) % 2 else CREAM), L["rot"], font, max_w=mw)
        if self.stamp:
            s = self.stamp; x = self.vmap(s["x"]) if "x" in s else self.label_x(); mw = max(400, min(1100, 2 * min(x, W - x) - 260)) if not NARROW else (VW / (self.vz * 1.12) - 90) / self._nzoom()
            stamp(c, s["text"], x, s.get("y", 640 if self.labels else 420), (t - s["t"]) / .9, s.get("rot", -9), s.get("size", 130), colr(s.get("color"), RED), max_w=mw)
        b = self.spec.get("bubble")
        if b:
            a = self.actor(b.get("who")); tb = self.cue(b.get("at"), .1)
            hx_, hy_ = (a.head if a else (960, 600)); bx = b.get("x", hx_ + (380 if hx_ < 1000 else -380)); by = b.get("y", max(220, hy_ - 260)); bw = b.get("w", 560)
            if NARROW: bx = self.vmap(b["x"]) if "x" in b else 960; bw = min(bw, VW / (self.vz * 1.12) - 90); by = b.get("y", max(170, hy_ - 400)); 
            bubble(c, bx, by, bw, b.get("h", 360), t - tb, b.get("text"), b.get("icon"), (hx_ + (60 if bx > hx_ else -60), hy_ - 60), t, b.get("thought", True))

    mk = None; mk_in_world = False
    # ---- narrow frames (9:16, 1:1, 4:5): one affine map for actors, props, labels, marks and a zoom-out so a group still fits
    vz = 1.0; vk = 1.0; vc0 = 960.0; vdone = False; VPAD = 330

    def vlayout(self, kmin=.5, zmin=.74):
        """Fit the shot's actors into the narrow frame: zoom out a little, then pack them closer. No-op in 16:9."""
        if not NARROW or self.vdone: return
        if self.setname in WORLD_SETS: return self.vworld_layout()
        self.vdone = True; xs = []
        for a in self.actors: xs += [a.x] + [q for q in (a.walk or [])]
        if not xs: return
        lo, hi = min(xs), max(xs); spread = hi - lo; self.vc0 = (lo + hi) / 2
        need = spread + self.VPAD; self.vz = max(zmin, min(.9, VW / need)); win = VW / self.vz
        self.vk = 1.0 if need <= win else max(kmin, (win - self.VPAD) / max(spread, 1))
        for a in self.actors:
            a.x = self.vmap(a.x)
            if a.walk: a.walk = [self.vmap(q) for q in a.walk]
            a.head = (a.x, a.y - 420 * a.s)

    vworld = False

    def vworld_layout(self):
        """4.15: places where x means something (a river and its two banks): keep everyone where the story put them
        and let the narrow camera frame them instead (zoom out a little if they are spread)."""
        self.vdone = True; self.vworld = True; xs = []
        for a in self.actors: xs += list(a.walk) if a.walk else [a.x]   # a walker is wherever his walk goes, not his default x
        if not xs: return
        lo, hi = min(xs), max(xs); self.vz = max(.8, min(1.0, VW / (hi - lo + self.VPAD)))   # .8: the painted set still fills the frame
        if "focus" not in self.cam: self.cam = dict(self.cam, focus=[(lo + hi) / 2, 600], world=True)
        if "zoom" not in self.cam and not self.cam.get("move"): self.cam = dict(self.cam, zoom=[1.0, 1.05])   # frame the group (not the auto angle on one actor)

    def vhalf(self): return VW / self.vz / 2 - 90

    @property
    def cw(self):
        """Width of the visible window in world pixels (1920 in 16:9, about 540 in a 9:16 phone frame)."""
        return W if not NARROW else VW / (self.vz * 1.08)

    def vmap(self, x):
        """Design x (as written for 16:9) -> x in the narrow frame."""
        if not NARROW or self.vworld: return x
        h = self.vhalf(); return 960 + max(-h, min(h, (x - self.vc0) * self.vk))

    def edge(self, side):  # just off-screen on the left / right
        if not NARROW: return -260 if side == "left" else W + 260
        e = VW / self.vz / 2 + 260; return 960 - e if side == "left" else 960 + e

    def marks_layer(self, c, t):
        """Arrows / marks / signs from the shot's "arrows" list, drawn inside the camera on top of the world."""
        if self.mk_in_world or not self.spec.get("arrows"): return
        from . import marks as M
        if self.mk is None: self.mk = [M.prepare(self, m) for m in self.spec["arrows"]]
        for m in self.mk: M.draw(self, c, t, m)

    def screen(self, c, t):
        if self.angle: cine.foreground(self, c, t)
        cine.fg_element(self, c, t)   # 4.28: depth in front of the lens when the room repeats
        if self.weather and not self.card: atmos.weather(c, self.weather, t, self.t0)
        YE2.screen_pre(self, c, t)   # 4.26: flashback tint
        self.screen_text(c, t)
        cap = getattr(self.tl, "captions", None)
        if cap and not self.card and not self.pol and not self.spec.get("no_captions"): atmos.draw_captions(c, cap, t, (SER.active(self.tl, t) or (None,))[0] if self.story.get("parts") else None)
        if (self.story.get("letterbox") or self.spec.get("letterbox")) and not self.card: atmos.letterbox(c, self.story.get("letterbox_h", 84))
        if self.story.get("parts"): SER.draw(self, c, t)   # 4.14: the part card, top right, for the whole part
        EP.screen(self, c, t)   # 4.17: the year counter, top left
        YE2.screen(self, c, t)   # 4.26: chapter strip / timeline / fact stamps / chapter card

    def screen_text(self, c, t):
        cp_ = getattr(self.tl, "captions", None); off = (190 if cp_ and cp_.get("second_units") else 120) if (cp_ and not self.spec.get("no_captions")) else 0  # keep clear of burned-in captions
        ty_, ly_ = (H - 86 - off, 930 - off) if not NARROW else (110, 235)  # phone frame: titles go to the top, captions own the bottom
        if NARROW and self.story.get("parts"): pb = SER.bottom(self.tl); ty_, ly_ = pb + 84, H - 400   # 4.14: tag under the part card, name card low (faces sit high in the phone frame)
        if self.spec.get("tag"): tag(c, self.spec["tag"], (t - self.t0 - .2) / 1.0, y=ty_)
        if self.spec.get("texts"): typo.draw_texts(self, c, t)   # PRO 3.1: free text blocks / documentary templates
        lt = self.spec.get("lower_third")
        if lt: lower_third(c, lt["name"], lt.get("sub", ""), t - self.cue(lt.get("at"), .15), lt.get("x", 90), lt.get("y", ly_))

    def _nzoom(self):
        """4.14: how much the shot's camera magnifies past the plain narrow fit (labels must fit the zoomed window)."""
        try: return max(1.0, self.camera(.5)[0] / self.vz)
        except Exception: return 1.0

    def label_x(self):
        if NARROW:
            if "focus" in self.cam:
                try: return self.camera(.5)[1]
                except Exception: return 960
            return 960
        xs = [a.x for a in self.actors]
        if not xs: return 1420
        return 1440 if sum(xs) / len(xs) < 960 else 480

    def actor(self, id_):
        for a in self.actors:
            if a.d["id"] == id_: return a
        return self.actors[0] if self.actors else None

    def camera(self, u):
        mv = self.cam.get("move"); mv = cine.MOVES.get(mv, mv)
        if mv in cine.CINE_MOVES and self.actors: return cine.move(self, mv, u)
        if self.angle and not mv and "zoom" not in self.cam:
            z, fx, fy, rot, self.persp = cine.angle_camera(self, self.angle, u); return z, fx, fy, rot
        if self.angle and mv and "zoom" not in self.cam and "focus" not in self.cam and cine.norm_angle(self.angle) not in (None, "wide", "top_down", "birds_eye"):
            r = atmos.move_camera(mv, u, {})   # angle + simple move: the angle frames the subject, the move is layered on top
            if r:
                z, fx, fy, rot, self.persp = cine.angle_camera(self, self.angle, u, 1 + (r[0] - 1) * .5, (r[1] - 960) * .6, (r[2] - 545) * .6, r[3]); return z, fx, fy, rot
        if mv:
            r = atmos.move_camera(mv, u, self.cam)
            if r: return r[0] * self.vz, (r[1] if not NARROW else 960 + (r[1] - 960) * .4), r[2], r[3]
        z = self.cam.get("zoom", [1.0, self.default_zoom()]); f = self.cam.get("focus", [[960, 545], [960, 545]])
        if isinstance(f[0], (int, float)): f = [f, f]
        e = ease(u)
        if NARROW and "focus" in self.cam and not self.cam.get("world"): f = [[self.vmap(p[0]), p[1]] for p in f]   # "world": true = look at the set itself
        return lerp(z[0], z[1], e) * self.vz, lerp(f[0][0], f[1][0], e), lerp(f[0][1], f[1][1], e), self.cam.get("rot", 0) * (e - .5)

    def default_zoom(self): return 1.07

    def sfx_events(self): return self.events + [(n, t) for n, t in self.extra_sfx]


# ---------------------------------------------------------------- kinds
class Wide(Shot):
    kind = "wide"

    def __init__(self, *a):
        super().__init__(*a); self.setname = self.setname or "office"
        floor = {"office": 1024, "home": 1030, "street": 1000, "skyline": 1000, "board": 1060, "void": 1010}.get(self.setname) or FLOORS.get(self.setname, 1010)
        chars = self.spec.get("chars", [])
        default_x = {1: [1000], 2: [700, 1250], 3: [520, 960, 1400]}.get(len(chars), [300 + i * 300 for i in range(len(chars))])
        for i, d in enumerate(chars):
            x = default_x[i] if i < len(default_x) else 960; face = .7 if x < 960 else -.7
            if len(chars) == 1: face = d.get("face", -.3)
            self.actors.append(Actor(self, d, x, d.get("y", floor), d.get("s", 1.0), face))
            if (d.get("enter") or d.get("walk")) and WK.norm(d.get("pose", "")) != "swim": self.events.append(("steps", self.t0))
        self.vlayout()


class Walk(Wide):
    kind = "walk"

    def __init__(self, sh, tl, cast, env):
        sh["spec"].setdefault("set", "street")
        for d in sh["spec"].get("chars", []): d.setdefault("walk", [80, 1700])
        super().__init__(sh, tl, cast, env)


class Closeup(Shot):
    kind = "closeup"; vig = .6

    def __init__(self, *a):
        super().__init__(*a); self.setname = self.setname or "office"
        side = self.spec.get("side", "left"); x = 840 if side == "left" else 1080; face = .72 if side == "left" else -.72
        d = {k: v for k, v in self.spec.items() if k not in ("s", "x", "y", "labels", "props", "stamp", "beats")}
        d["id"] = self.spec["who"]; d["beats"] = []
        d.setdefault("talk", self.spec.get("talk")); d.setdefault("x", x)
        self.actors.append(Actor(self, d, x, 1390, 2.15, d.get("face", face))); self.dark_ok = False
        if NARROW: a = self.actors[0]; a.x = 960; a.head = (a.x, a.y - 420 * a.s); a.s = d.get("s", 2.0 if VW < 800 else 2.15)

    def build_bg(self, c):
        blur_begin(c, 13); c.save(); c.translate(-900 if self.spec.get("side", "left") == "right" else -1500, -200); c.scale(1.5, 1.5)
        o = dict(self.spec); o.setdefault("time", self.time); info = SETS[self.setname](c, o); c.restore(); c.restore()
        if info.get("ambient"): night(c, [('pool', 960, 520, 900, .55)], info["ambient"] if self.time != "day" else '#E8E2DA')
        self.info = dict(info, lights=None, bulbs=[])

    def extra_glow(self):
        a = self.actors[0]; return [(a.x - (600 if a.x > 960 else -420), 380, 700, '#FFD98A', 36 if self.night else 18)]

    def default_zoom(self): return 1.05


class Title(Shot):
    kind = "title"; card = True

    def build_bg(self, c): SETS["black"](c, {"color": self.spec.get("bg", "#000000")}); self.info = {}

    def world(self, c, t):
        self.draw_bg(c); txt = self.spec.get("text", ""); sub = self.spec.get("sub")
        if self.sh["sents"]:
            a, b = self.tl.sent_span(self.sh["sents"][0]); b = self.tl.sent_span(self.sh["sents"][-1])[1]; t0, d = a, max(.3, b - a - .15)
        else: t0, d = self.t0 + .15, .45
        size = self.spec.get("size", 140) if not NARROW else min(self.spec.get("size", 140), 104); mw_ = 1640 if not NARROW else self.cw - 50
        ty = H / 2 - (40 if sub else 0); ty, size = self._sub_title_y(txt, size, mw_, ty, sub)
        tf = None
        if self.spec.get("font") == "bold":   # 4.26: documentary titles in the bold title face, typed in "type" seconds
            from . import yemen2 as _Y2; tf = _Y2.numf(); size = min(size, self.spec.get("size", 104))
        if self.spec.get("type"): d = min(d, float(self.spec["type"]))
        typed(c, txt, t, t0, d, size, colr(self.spec.get("color"), '#FFFFFF'), y=ty, max_w=mw_, font=tf)
        if sub and t > t0 + d: label(c, sub, W / 2, H / 2 + (150 if not NARROW else 230), fit_size(sub, 64, 1500 if not NARROW else self.cw - 40), GOLD, align='center', skew=-0.1, alpha=K(t, t0 + d, .3))

    def _sub_title_y(self, txt, size, mw_, ty, sub):
        """4.24.1: in a phone frame, a title card that overlaps a subscribe-button window sits (and shrinks if needed)
        between the top cards (part card, calendar) and the button. Returns (y, size)."""
        if not NARROW or sub: return ty, size
        from . import syria2 as _SY2
        zs = [r for r, z0, z1 in _SY2.subscribe_zones(self.tl, VW, H) if z0 < self.t1 and z1 > self.t0]
        if not zs: return ty, size
        top = min(r[1] for r in zs) - 50; up = max(150, _SY2.date_card_bottom(self.tl) + 40)
        def blk(sz): n = len(wrap(txt, sz, mw_, FONT_HAND)); return sz * 1.25 * (n - 1) + sz * 1.15
        while blk(size) > top - up and size > 64: size *= .92
        return min(ty, (up + top) / 2), size

    def default_zoom(self): return 1.03


class Skyline(Shot):
    kind = "skyline"

    def __init__(self, *a):
        super().__init__(*a); self.setname = "skyline"

    def default_zoom(self): return 1.1


class Table(Shot):
    kind = "table"; vig = .46

    def __init__(self, *a):
        super().__init__(*a); self.setname = "table"; self.dark_ok = False
        self.items = [dict(it, t=self.cue(it.get("at"), .02 + .3 * i)) for i, it in enumerate(self.spec.get("items", [{"type": "newspaper"}]))]
        for it in self.items:
            self.events.append(("paper", it["t"]))
            if it.get("stamp"): it["st"] = self.cue(it["stamp"].get("at"), .65); self.shakes.append(it["st"]); self.events.append(("thud", it["st"]))
            if it.get("ring_at") is not None: it["rt"] = self.cue(it["ring_at"]); self.events.append(("scribble", it["rt"]))
        hid = self.spec.get("hand"); self.hand = make_look(self.cast[hid]) if hid in self.cast else make_look({})

    def light_on(self): return False

    def world(self, c, t):
        self.draw_bg(c); n = len(self.items)
        # slow drift-rotate only the paper layer (a rotated full-frame background is very slow to draw)
        r = self.cam.get("rot", 1.6) * (ease(K(t, self.t0, self.t1 - self.t0)) - .5)
        c.save(); c.translate(960, 540); c.rotate(r); c.translate(-960, -540); self._items(c, t, n); c.restore()

    def _items(self, c, t, n):
        slots = {1: [(760, 545, 4)], 2: [(560, 560, -5), (1300, 520, 6)], 3: [(480, 560, -6), (1000, 520, 4), (1480, 580, -3)]}.get(n, [(400 + i * 360, 540, (-1) ** i * 5) for i in range(n)])
        if NARROW:  # documents stack down the phone frame instead of lying side by side
            slots = {1: [(960, 520, 3)], 2: [(960, 330, -3), (960, 790, 3)], 3: [(900, 250, -3), (1010, 560, 3), (920, 880, -2)]}.get(n, [(960 + (-1) ** i * 40, 220 + i * (760 / max(1, n - 1)), (-1) ** i * 3) for i in range(n)])
        for i, it in enumerate(self.items):
            if t < it["t"]: continue
            x, y, rot = slots[i % len(slots)]; k = back(K(t, it["t"], .5), 1.3); fromx = -900 if x < 960 else W + 900; px = lerp(fromx if not NARROW else (-700 if i % 2 == 0 else 1660), x, k)
            c.save(); c.translate(px, y); c.rotate(rot); sc = it.get("scale", .82 if n > 1 else 1.0)
            if NARROW: sc = it.get("scale", {1: .62, 2: .46, 3: .4}.get(n, .36))
            c.scale(sc, sc)
            DOCS[it.get("type", "newspaper")](c, it, t, K(t, it.get("rt", 1e9), .45))
            if it.get("stamp"): stamp(c, it["stamp"]["text"], it["stamp"].get("x", -60), it["stamp"].get("y", 220), (t - it["st"]) / .9, -14, it["stamp"].get("size", 96), colr(it["stamp"].get("color"), RED))
            c.restore()
            if i == 0 and t - it["t"] < 2.2:
                hx_ = px - (480 if fromx < 0 else -480); sv = 1 if fromx < 0 else -1
                sleeve(c, hx_ - 560 * sv, 700, hx_, 640, 170, self.hand['suit'], skin=self.hand['skin'])

    def label_x(self): return 1440 if len(self.items) < 2 else 960

    def default_zoom(self): return 1.08

    def camera(self, u):
        z, fx, fy, r = super().camera(u); return z, fx, fy, 0.0


class Map(Shot):
    kind = "map"; vig = .55

    def __init__(self, *a):
        super().__init__(*a); self.setname = "map"; self.dark_ok = False
        pl = self.spec.get("places", [{"name": "A"}, {"name": "B"}]); n = len(pl)
        for i, p in enumerate(pl):
            p.setdefault("x", 420 + i * (1080 / max(1, n - 1)) if n > 1 else 960); p.setdefault("y", 640 - (i % 2) * 110)
            if NARROW:  # stack the stops down the frame, zig-zag a little
                if "vx" in p or "vy" in p: p["x"], p["y"] = p.get("vx", 960), p.get("vy", 500)
                else: p["x"] = 960 + (-1) ** i * 120 * (n > 1); p["y"] = 260 + i * (560 / max(1, n - 1)) if n > 1 else 500
        self.places = pl; self.rt = self.cue(self.spec.get("at"), .15); self.events.append(("whoosh", self.rt))

    def light_on(self): return False

    def world(self, c, t):
        self.draw_bg(c); pl = self.places; dur = max(1.2, min(2.6, (self.t1 - self.rt) * .7)); u = ease(K(t, self.rt, dur)) * (len(pl) - 1)
        for p in pl:
            for k_, a_ in ((46, 30), (28, 60)): c.drawCircle(p["x"], p["y"], k_, fp('#FFD98A', a_))
            circ(c, p["x"], p["y"], 13, '#FFE9A0', LW * .7); label(c, p["name"], p["x"], p["y"] + 90, fit_size(p["name"], 62, 440), CREAM, align='center', stroke=10)
        def arc(P0, P1, f):
            if NARROW: return lerp(P0["x"], P1["x"], f) + (80 if P0["x"] <= P1["x"] else -80) * math.sin(math.pi * f), lerp(P0["y"], P1["y"], f)
            return lerp(P0["x"], P1["x"], f), lerp(P0["y"], P1["y"], f) - 190 * math.sin(math.pi * f)
        for j in range(len(pl) - 1):
            seg = min(max(u - j, 0), 1)
            for i in range(0, 41, 2):
                if i / 40 <= seg: c.drawCircle(*arc(pl[j], pl[j + 1], i / 40), 7, fp(RED))
        if u > 0 and len(pl) > 1:
            j = min(int(u), len(pl) - 2); self.vehicle(c, arc(pl[j], pl[j + 1], min(u - j, 1)), t)

    def vehicle(self, c, pos, t):
        v = self.spec.get("vehicle", "train"); c.save(); c.translate(pos[0], pos[1] - 34)
        _HDV = {"plane": "airliner_hd", "ship": "container_ship_hd", "tanker": "tanker_hd", "cargo_ship": "cargo_ship_hd", "warship": "warship_hd", "cargo_plane": "cargo_plane_hd", "fighter": "fighter_hd", "truck": "truck_hd"}
        if v in _HDV:                       # PRO 3.2: the detailed drawings, scaled to a map marker (no sea band on a map)
            from .props import ICONS
            k = .2 if v in ("plane", "cargo_plane", "fighter") else .17
            c.translate(0, -8); c.scale(k, k); ICONS[_HDV[v]](c, t, {"water": False})
        elif v == "camel":
            from .props_extra import draw_camel; c.translate(0, -70); draw_camel(c, t, True, s=.42)
        elif v == "horse":
            from .props_extra import draw_horse; c.translate(0, -70); draw_horse(c, t, True, s=.42)
        elif v == "car":
            from .props import ICONS
            c.scale(.35, .35); ICONS['car'](c, t, {})
        else:
            rect(c, -60, -34, 40, 20, '#2B2D3C', LW * .8); rect(c, 40, -50, 76, 20, '#C8242C', LW * .8); rect(c, -44, -58, -20, -34, '#2B2D3C', LW * .7)
            for wx in (-36, 6, 54): circ(c, wx, 24, 13, '#D0A548', LW * .6)
            for i in range(3): c.drawCircle(-34 - i * 26 - (t * 40 % 26), -76 - i * 16, 14 + i * 5, fp('#C9D4FF', 90 - i * 25))
        c.restore()

    def default_zoom(self): return 1.06


class Chart(Shot):
    kind = "chart"; vig = .5

    def __init__(self, *a):
        super().__init__(*a); self.setname = "board"; self.time = self.spec.get("time", "day"); self.night = False
        self.ch = self.spec.get("chart", {}); self.ct = self.cue(self.ch.get("at"), .08)
        if self.spec.get("who"):
            d = dict(id=self.spec["who"], x=140, face=.7, pose=self.spec.get("pose", "point"), emotion=self.spec.get("emotion", "confident"))
            self.actors.append(Actor(self, d, 140, 1060, .95, .7))
        self.events.append(("tick", self.ct))

    def world(self, c, t):
        super().world(c, t); x0, y0, x1, y1 = self.info["board"]; chalk = self.info["chalk"]
        if NARROW: x0, x1 = 960 - self.cw / 2 + 6, 960 + self.cw / 2 - 6
        inkc = '#F4F2E8' if chalk else INK; ch = self.ch; vals = ch.get("values", [1, 2, 3]); labs = ch.get("labels", [""] * len(vals))
        title = ch.get("title", ""); unit = ch.get("unit", ""); suf = ch.get("suffix", "")
        if title: label(c, title, (x0 + x1) / 2, y0 + 86, fit_size(title, 70, x1 - x0 - 120), inkc, font=FONT_HAND, align='center', skew=0)
        gx0, gy0, gx1, gy1 = x0 + 120, y0 + 140, x1 - 80, y1 - 90
        c.drawLine(gx0, gy1, gx1, gy1, ink(5, inkc)); c.drawLine(gx0, gy0, gx0, gy1, ink(5, inkc))
        vmax = max(max(vals), 1e-9) * 1.12; n = len(vals); hi = colr(ch.get("color"), '#FF6F61' if ch.get("trend") == "down" else '#5FCB72')
        if ch.get("type", "bar") == "bar":
            bw = (gx1 - gx0) / n * .56
            for i, v in enumerate(vals):
                u = ease_out(K(t, self.ct + i * .18, .7)); cx = gx0 + (i + .5) * (gx1 - gx0) / n; hgt = (gy1 - gy0) * v / vmax * u
                rect(c, cx - bw / 2, gy1 - hgt, cx + bw / 2, gy1, hi if i == ch.get("highlight", n - 1) else ('#8FB8D8' if not chalk else '#A8C8B8'), LW * .8)
                if u > .05 and ch.get("show_values", True): label(c, f"{unit}{fmt(v * u)}{suf}", cx, gy1 - hgt - 18, fit_size(f"{unit}{fmt(v)}{suf}", 48, bw * 1.6), inkc, align='center', skew=0)
                label(c, str(labs[i]) if i < len(labs) else "", cx, gy1 + 56, fit_size(str(labs[i]) if i < len(labs) else "", 42, bw * 1.8), inkc, align='center', skew=0)
        else:
            u = ease(K(t, self.ct, min(2.4, (self.t1 - self.ct) * .7))); pts = [(gx0 + 30 + i * (gx1 - gx0 - 60) / max(1, n - 1), gy1 - (gy1 - gy0) * v / vmax) for i, v in enumerate(vals)]
            p = skia.Path(); p.moveTo(*pts[0]); last = pts[0]; prev = pts[0]
            for i in range(1, n):
                seg = min(max(u * (n - 1) - (i - 1), 0), 1)
                if seg <= 0: break
                q = (lerp(pts[i - 1][0], pts[i][0], seg), lerp(pts[i - 1][1], pts[i][1], seg)); p.lineTo(*q); prev, last = pts[i - 1], q
            c.drawPath(p, ink(12, hi))
            if u > 0 and n > 1: arrow(c, prev, last, hi, 40)
            for i, (px, py) in enumerate(pts):
                if i < len(labs): label(c, str(labs[i]), px, gy1 + 56, fit_size(str(labs[i]), 42, 200), inkc, align='center', skew=0)

    def default_zoom(self): return 1.05


def fmt(v):
    if abs(v) >= 1e9: return f"{v / 1e9:.1f}B".replace(".0B", "B")
    if abs(v) >= 1e6: return f"{v / 1e6:.1f}M".replace(".0M", "M")
    if abs(v) >= 1e4: return f"{v / 1e3:.0f}K"
    if abs(v - round(v)) < 1e-6 or abs(v) >= 100: return f"{round(v):,}"
    return f"{v:.1f}"


class Counter(Shot):
    kind = "counter"; vig = .5

    def __init__(self, *a):
        super().__init__(*a); self.setname = "void"; self.night = False
        self.v = self.spec.get("value", {"to": 100}); self.ct = self.cue(self.v.get("at"), .1)
        cmp_ = self.spec.get("compare"); self.cmp = dict(cmp_, t=self.cue(cmp_.get("at"), .6)) if cmp_ else None
        self.events += [("tick", self.ct)] + ([("pop", self.cmp["t"])] if self.cmp else [])

    def build_bg(self, c): self.info = SETS["void"](c, {"color": self.spec.get("color", "#F3E6C8"), "floor": False})

    def world(self, c, t):
        self.draw_bg(c); v = self.v; u = ease_out(K(t, self.ct, v.get("dur", 1.3)))
        if t < self.ct: return
        nf = fmt if v.get("short") else (lambda q: f"{round(q):,}" if abs(v["to"]) >= 100 else f"{q:.1f}".rstrip("0").rstrip("."))
        val = lerp(v.get("from", 0), v["to"], u); txt = f"{v.get('prefix', '')}{nf(val)}{v.get('suffix', '')}"
        full = f"{v.get('prefix', '')}{nf(v['to'])}{v.get('suffix', '')}"; size = fit_size(full, 240, 1500 if not NARROW else self.cw - 40, MARKER); pu = pop(K(t, self.ct, .3))
        y = 470 if self.cmp or self.spec.get("caption") else 600
        c.save(); c.translate(960, y); c.rotate(-3); c.scale(pu, pu); label(c, txt, 0, 0, size, colr(v.get("color"), LIME), font=MARKER, align='center', stroke=0, skew=0)
        c.restore()
        if self.spec.get("icon"): draw_prop(c, self.spec["icon"], 300 if not NARROW else 960, 560 if not NARROW else 190, (.9 if not NARROW else .6) * back(K(t, self.ct, .4), 1.5), t)
        cap = self.spec.get("caption")
        if cap: label(c, cap, 960, y + 130, fit_size(cap, 80, 1500 if not NARROW else self.cw - 40), INK, align='center', skew=-0.1, alpha=K(t, self.ct + .3, .3))
        if self.cmp and t >= self.cmp["t"]:
            k = back(K(t, self.cmp["t"], .35), 1.4); c.save(); c.translate(960, 860); c.scale(k, k); c.rotate(2)
            s_ = self.cmp["text"]; size = fit_size(s_, 70, 1400 if not NARROW else self.cw - 110); w = text_w(s_, size)
            rect(c, -w / 2 - 50, -size, w / 2 + 50, size * .55, '#FFFFFF', LW, r=20); label(c, s_, 0, 0, size, RED, align='center', skew=-0.08)
            c.restore()
            if self.cmp.get("icon"): draw_prop(c, self.cmp["icon"], 1640 if not NARROW else 960, 560 if not NARROW else 1010, (.8 if not NARROW else .55) * back(K(t, self.cmp["t"], .4), 1.5), t)

    def default_zoom(self): return 1.06


class Icon(Shot):
    kind = "icon"; vig = .5

    def __init__(self, *a):
        super().__init__(*a); self.setname = "void"; self.night = False
        ic = self.spec.get("icons", [{"name": "bulb"}]); n = len(ic); xs = {1: [960], 2: [620, 1300], 3: [460, 960, 1460]}.get(n, [300 + i * 1320 / max(1, n - 1) for i in range(n)])
        self.icons = [dict(d, t=self.cue(d.get("at"), .05 + .25 * i), x=d.get("x", xs[i]), y=d.get("y", 470)) for i, d in enumerate(ic)]
        if NARROW:  # icons stack down the frame
            ys = {1: [450], 2: [300, 760], 3: [240, 545, 850]}.get(n, [220 + i * (740 / max(1, n - 1)) for i in range(n)])
            if getattr(self.tl, "captions", None) and not self.spec.get("no_captions"): ys = [140 + (y - 140) * .8 for y in ys]   # leave the caption band free
            for i, d in enumerate(self.icons): d["x"] = 960; d["y"] = ys[i]; d.setdefault("s", {1: 1.35, 2: .9, 3: .62}.get(n, .55))
        self.events += [("pop", d["t"]) for d in self.icons]
        for d in self.spec.get("chars", []): self.actors.append(Actor(self, d, d.get("x", 1650), 1010, d.get("s", .8), d.get("face", -.6)))
        self.vlayout()

    def build_bg(self, c): self.info = SETS["void"](c, {"color": self.spec.get("color", "#F3E6C8"), "floor": bool(self.spec.get("chars"))})

    def world(self, c, t):
        super().world(c, t)
        for d in self.icons:
            if t < d["t"]: continue
            k = back(K(t, d["t"], .4), 1.6); fl = 8 * math.sin((t - d["t"]) * 2.2); sc = d.get("s", 1.6 if len(self.icons) == 1 else 1.2 if len(self.icons) == 2 else .95)
            draw_prop(c, d["name"], d["x"], d["y"] + fl, sc * k, t, **{x: v for x, v in d.items() if x not in ("name", "x", "y", "s", "at", "t", "label")})
            if d.get("label"):
                s_ = d["label"]; label(c, s_, d["x"], d["y"] + (150 * sc + 60 if NARROW and len(self.icons) > 1 else 210 * sc + 70), fit_size(s_, 80, (620 if len(self.icons) < 3 else 520) if not NARROW else self.cw - 40), INK, align='center', skew=-0.1, alpha=K(t, d["t"] + .2, .2))

    def label_x(self): return 960 if (len(self.icons) > 1 or NARROW) else 1440

    def default_zoom(self): return 1.06


class ListItem(Shot):
    kind = "list"; vig = .5

    def __init__(self, *a):
        super().__init__(*a); self.setname = "void"; self.night = False
        if self.spec.get("who"):
            n_ = self.spec.get("number", 1); auto = f"count{n_}" if HD.LIVE and isinstance(n_, int) and 1 <= n_ <= 5 else "explain"   # the host counts the item on their fingers
            d = dict(id=self.spec["who"], emotion=self.spec.get("emotion", "confident"), pose=self.spec.get("pose", auto), beats=self.spec.get("char_beats", []))
            self.actors.append(Actor(self, d, 1500, 1010, 1.0, -.6))
            if NARROW: a = self.actors[0]; a.x = 960; a.s = .62; a.head = (a.x, a.y - 420 * a.s)
        self.events.append(("pop", self.t0 + .1))

    def build_bg(self, c): self.info = SETS["void"](c, {"color": self.spec.get("color", "#F3E6C8"), "floor": bool(self.spec.get("who"))})

    def world(self, c, t):
        super().world(c, t); n = self.spec.get("number", 1); txt = self.spec.get("text", "")
        cx = 700 if self.actors else 960; mw_ = 1000 if self.actors else 1500; by_, ty_ = 300, 560
        if NARROW: cx = 960; mw_ = self.cw - 50; by_, ty_ = 230, 475   # the first line (tall letters too) clears the badge
        number_badge(c, n, cx, by_, t - self.t0 - .1, colr(self.spec.get("badge"), GOLD))
        lines = wrap(txt, 110 if not NARROW else 90, mw_)
        size = (110 if len(lines) <= 2 else 84) if not NARROW else (92 if len(lines) <= 3 else 72); lines = wrap(txt, size, mw_)
        for i, ln in enumerate(lines[:4 if NARROW else 3]):
            a = K(t, self.t0 + .35 + i * .15, .25); label(c, ln, cx, ty_ + i * size * 1.1, size, INK, font=FONT_HAND, align='center', skew=0, alpha=a)
        u = K(t, self.t0 + .5, .5)
        if u > 0 and lines:
            w_ = min(1300 if not NARROW else self.cw - 60, text_w(lines[0], size, FONT_HAND)) * ease(u); y = ty_ + (min(4 if NARROW else 3, len(lines)) - 1) * size * 1.1 + 40
            c.drawLine(cx - w_ / 2, y, cx + w_ / 2, y + 6, ink(14, colr(self.spec.get("badge"), GOLD)))

    def default_zoom(self): return 1.05


class Versus(Shot):
    kind = "versus"; vig = .45

    def __init__(self, *a):
        super().__init__(*a); self.setname = "void"; self.night = False
        self.sides = []
        for side, x, face in (("left", 520, .5), ("right", 1400, -.5)):
            d = dict(self.spec.get(side, {})); d.setdefault("x", x); d.setdefault("face", face)
            if NARROW: d["x"] = 960; d["face"] = .3 if side == "left" else -.3  # phone frame: left side = top half, right side = bottom half
            if d.get("who"):
                d["id"] = d["who"]; self.actors.append(Actor(self, d, d["x"], (500 if side == "left" else 1010) if NARROW else 1000, d.get("s", 1.0) if not NARROW else d.get("s", .5), face))
            self.sides.append(dict(d, t=self.cue(d.get("at"), .05 if side == "left" else .45)))
        self.events += [("pop", s_["t"]) for s_ in self.sides]

    def build_bg(self, c):
        lc, rc = self.spec.get("colors", ['#BFD9F2', '#F6C7B6'])
        if NARROW:
            c.drawRect(skia.Rect(-900, -700, W + 900, 540), fp(lc)); c.drawRect(skia.Rect(-900, 540, W + 900, H + 700), fp(rc))
            c.drawRect(skia.Rect(-900, 500, W + 900, 540), fp((0, 0, 0), 30)); c.drawRect(skia.Rect(-900, 1010, W + 900, H + 700), fp((0, 0, 0), 40)); line(c, -900, 1010, W + 900, 1010, LW)
            self.info = dict(floor=1010, ambient=None, lights=[], bulbs=[]); return
        c.drawRect(skia.Rect(-900, -700, 960, H + 700), fp(lc)); c.drawRect(skia.Rect(960, -700, W + 900, H + 700), fp(rc))
        c.drawRect(skia.Rect(-900, 1000, W + 900, H + 700), fp((0, 0, 0), 40)); line(c, -900, 1000, W + 900, 1000, LW)
        self.info = dict(floor=1000, ambient=None, lights=[], bulbs=[])

    def world(self, c, t):
        self.draw_bg(c)
        for a in self.actors:
            side = next(s_ for s_ in self.sides if s_.get("id") == a.d["id"])
            if t >= side["t"] - .05: a.draw(c, t)
        zz = skia.Path()
        if NARROW:
            zz.moveTo(-300, 520)
            for i in range(30): zz.lineTo(-300 + i * 80, 520 + (24 if i % 2 else -24))
        else:
            zz.moveTo(960, -700)
            for i in range(30): zz.lineTo(960 + (24 if i % 2 else -24), -700 + i * 80)
        c.drawPath(zz, ink(LW * 1.4)); u = K(t, self.t0 + .2, .35)
        if u > 0:
            c.save(); c.translate(960, 520 if not NARROW else 530); k = back(u, 1.6); c.scale(k, k); circ(c, 0, 0, 92, RED, LW * 1.2); label(c, "VS", 0, 34, 100, '#FFFFFF', font=MARKER, align='center', skew=0); c.restore()
        for s_ in self.sides:
            if s_.get("title"):
                top = s_ is self.sides[0]
                if NARROW: poplabel(c, s_["title"], 960, (140 if not self.story.get("parts") else 255) if top else 640, t - s_["t"], 84, CREAM if top else LIME, -3 if top else 3, max_w=self.cw - 40)
                else: poplabel(c, s_["title"], s_["x"], 180, t - s_["t"], 100, CREAM if s_["x"] < 960 else LIME, -3 if s_["x"] < 960 else 3)

    def default_zoom(self): return 1.04


class Crowd(Shot):
    kind = "crowd"; vig = .55

    def __init__(self, *a):
        super().__init__(*a); self.setname = self.setname or "void"
        if NARROW: self.vz = .86
        n = int(self.spec.get("count", 21)); r = random.Random(n); palette = ['#3B4660', '#7A5A3C', '#5A6B4A', '#6A4A6A', '#3F5F72', '#8A3A3A', '#C9A04A', '#2F6B9A']
        self.people = []
        rows = 3 if not NARROW else 4; per = math.ceil(n / rows)
        for i in range(n):
            row = i // per; x = 160 + (i % per) * (1600 / max(1, per - 1)) + (row % 2) * 40; y = 760 + row * 120; s = .42 + row * .1
            if NARROW: x = 960 - 250 + (i % per) * (500 / max(1, per - 1)) + (row % 2) * 28; y = 660 + row * 110; s = .5 + row * .08
            style = self.spec.get("style", "modern")
            if style == "arab": d = dict(outfit='thobe', color=r.choice(['#F4F0E6', '#E8E0CC', '#D8CFB8', '#F8F6EE']), hat=r.choice(['ghutra', 'shemagh', 'kufi', None]), hat_col=r.choice(['#F6F2E8', '#F6F2E8', None]), beard=r.random() < .5, hair='none')
            elif style == "ancient": d = dict(outfit=r.choice(['robe', 'tunic', 'thobe']), color=r.choice(palette), hat=r.choice(['turban', 'hood', None, 'headband']), hat_col=r.choice(['#E8E0D0', '#3A3050', '#A83A3A']), beard=r.random() < .4)
            elif style == "medieval": d = dict(outfit=r.choice(['tunic', 'armor', 'cloak', 'robe']), color=r.choice(palette), hat=r.choice(['hood', 'helmet', None, 'crown' if r.random() < .08 else None]), beard=r.random() < .3)
            else: d = dict(outfit=r.choice(['suit', 'hoodie', 'tshirt', 'dress']), color=r.choice(palette))
            d = {k: v for k, v in d.items() if v is not None}
            look = make_look(dict(dict(skin=r.choice(list(SKINS)), hair=r.choice(['short', 'slick', 'bun', 'long', 'curly', 'bald']), hair_col=r.choice(['#1C1B22', '#6B4A2A', '#C9A04A', '#8A8A92'])), **d))
            self.people.append((x, y, s, look, r.uniform(-.6, .6), r.uniform(0, 6)))
        hid = self.spec.get("highlight"); self.hl = None
        if hid:
            self.hl = dict(t=self.cue(self.spec.get("at"), .5)); mid = len(self.people) // 2 + per // 2
            x, y, s, _, f, ph = self.people[min(mid, n - 1)]; self.people[min(mid, n - 1)] = (x, y, s, self.cast[hid], f, ph); self.hl.update(x=x, y=y, s=s)
            self.events.append(("scribble", self.hl["t"]))

    def build_bg(self, c):
        o = dict(self.spec); o.setdefault("time", self.time); o["floor"] = False; self.info = SETS[self.setname](c, o)

    def world(self, c, t):
        self.draw_bg(c); em = self.spec.get("emotion", "neutral"); e = EMOTIONS.get(em, EMOTIONS["neutral"])
        for (x, y, s, look, f, ph) in self.people:
            if IDLE.LIVE and self.spec.get("idle", getattr(self.tl, "story", {}).get("idle", True)) is not False:   # every head in the crowd keeps its own rhythm
                lift, st_ = IDLE.breath(t, ph); dx, tl = IDLE.weight(t, ph)
                draw_char(c, x, y, s, look, shift=dx, face=f, eyes=IDLE.eyes_at(t, ph, e[0]), mouth=e[1], brow=e[2], brow_tilt=e[3],
                          bob=lift, squash=st_, tilt=tl * 1.4, light=-1, glance=IDLE.glance(t, ph + 1.3) if e[0] in ('dot', 'half') else 0.0)
            else:
                draw_char(c, x, y, s, look, face=f, eyes='closed' if blink(t, 2.6, ph) else e[0], mouth=e[1], brow=e[2], brow_tilt=e[3],
                          bob=3 * abs(math.sin(t * 2 + ph)), tilt=2 * math.sin(t * 1.7 + ph), light=-1)
        if self.hl: ring(c, self.hl["x"], self.hl["y"] - 330 * self.hl["s"], 190 * self.hl["s"] + 40, 330 * self.hl["s"] + 40, (t - self.hl["t"]) / .45)

    def light_on(self): return self.time != "day"
    def extra_lights(self): return []


KINDS = dict(wide=Wide, dialogue=Wide, walk=Walk, closeup=Closeup, title=Title, skyline=Skyline, table=Table, map=Map, chart=Chart,
             counter=Counter, icon=Icon, list=ListItem, versus=Versus, crowd=Crowd)


from .shots_extra import EXTRA_KINDS  # noqa: E402
KINDS.update(EXTRA_KINDS)


def build(sh, tl, cast, env):
    k = sh["spec"].get("kind", "wide")
    if k not in KINDS: raise SystemExit(f"shot {sh['k']}: unknown kind '{k}'. Kinds: {', '.join(KINDS)}")
    s = KINDS[k](sh, tl, cast, env); s.prepare(); return s
from .shots_geo import GEO_KINDS, make_map, set_geomap  # noqa: E402
KINDS.update(GEO_KINDS); KINDS["map"] = make_map
SETS["geomap"] = set_geomap

from . import shots_pro  # noqa: E402,F401  (PRO 3.0 stage / world-interaction engine registers itself as KINDS['stage'])
