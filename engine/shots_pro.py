"""PRO 3.0 WORLD INTERACTION ENGINE - the "stage" shot kind.

A stage is a set + actors + props + a list of timed events. Characters really use the things around them: walk, open doors, sit on chairs, lie on beds, drive cars,
pick up / carry / drop / hand over objects (the object stays in the hand, falls with gravity and bounces), shake hands, hug, phone, type, push furniture,
enter and leave buildings, change clothes (identity stays), with sound effects and visual effects tied to the events.

    {"kind": "stage", "set": "bank", "s": [3, 4],
     "actors": [{"id": "thief", "x": 300, "pose": "idle"}],
     "props":  [{"id": "bag", "icon": "cash_case", "x": 1100, "s": .5}, {"id": "car", "icon": "car_sedan", "x": 1500, "s": 1.2}],
     "events": [{"at": "+0.2", "do": "walk_to", "who": "thief", "x": 1000},
                {"at": "+1.6", "do": "pick", "who": "thief", "prop": "bag"},
                {"at": "+3.0", "do": "drive", "who": "thief", "prop": "car", "to": 1900}]}

events (do): walk_to run_to pose emotion look outfit pick drop give carry open close enter exit sit stand lie get_up drive handshake hug phone type push fx shake flash sfx
common keys: at (word / +seconds), who, prop, x, dur.   props: id, icon, x, y | ground, s, rot, layer (back|front), flip, opts."""
import math
import skia
from .kit import *
from .kit import _arm
from .shots import Shot, Actor, FLOORS, colr
from . import kit_pro as PRO
from . import fx_pro, cine
from .props import ICONS as ICONS_

SPEED = 330.0
GRAV = 2600.0
HUMAN_SCALE = dict(door=2.8, bed=1.9, chair=1.1, sofa=1.5)   # minimum s (for actors at s=1) of furniture a person uses: a 0.8 chair hides behind the body
# 4.27: hand-sized things keep a believable size next to a person (a letter on a bed was drawn as tall as a pillow).
# Real longest side in cm; a person at s=1 is ~550 px = 170 cm; drawn at most SMALL_EXAG x life size so it still reads on screen.
# Only when the shot has actors (no one to compare with = a close-up / insert, any size is fine); "free_scale": true keeps s.
SMALL_REAL = dict(contract=30, photo=15, key_gold=8, key=8, smartphone=15, wallet=11, banknote=15, cash_stack=16, newspaper=40, clipboard=32,
                  cup=12, glasses=14, receipt=20, check=18, syringe=12, gem=5, camera=14, folder=32, lock=12, padlock=10, cctv=60)

SMALL_EXAG = 1.3
INSERT_EXAG = 3.0
ON_DOOR = ("lock", "padlock", "key", "key_gold", "note", "contract")
DOOR_HANDLE = (40, 12)
REACH = 205   # 4.28: where a person stands (s=1) so the "open_door" hand lands on the door   # (x, y) of the door handle in the door icon at s=1, from its centre   # 4.28: in a shot with no one in it, next to furniture
REF_REAL = dict(door=210, bed=200, sofa=200, table=150, hospital_bed=210, car_sedan=450, car_old=430, car_police=460, taxi=450, window=120)   # longest side, cm
_ICON_MAX = {}


def _icon_max(icon):
    if icon not in _ICON_MAX:
        from .assets import measure
        m = measure(icon); _ICON_MAX[icon] = max(m.get("w") or 0, m.get("h") or 0) or 300
    return _ICON_MAX[icon]


WIDEN = dict(chair=1.4)   # extra width when enlarged: a chair as tall as a person's knees is narrower than the round body, so it would vanish behind it
SEAT_TOP = dict(chair=-10, sofa=10)   # y of the seat top in the icon (s=1, icon-centre relative): hips rest there
BOTTOM = dict(car_sedan=70, car_old=70, car_police=70, taxi=70, ambulance=70, fire_truck=72, truck_box=84, bus=70, chair=100, table=100, bed=90, sofa=62, door=80, window=90, bank=60, hospital=60, school=60,
              house_pro=60, apartment=60, police_station=60, courthouse=60, prison=60, hotel=60, restaurant=60, shop=60, warehouse=60, mansion=60, computer=78, monitor=78, safe=96, suitcase=84,
              cash_case=70, handbag=70, cash_stack=40, banknote=60, gift_box=70, lamp=84, pine=100, tree=150, bush=70, traffic_cone=76, microphone=84, folder=70, book_stack=40, wallet=60, toolbox=70,
              ladder=110, wheelbarrow=90, hospital_bed=104, streetlamp=62, sign_post=60, cctv=40, trophy_gold=84, umbrella=114, bicycle=92, motorcycle=72)
PILLOW = dict(bed=(-85, -30))   # (pillow centre x, mattress top y) of a bed icon at s=1, pillow on the -x side
LIE_HEAD, LIE_SINK = 300, 52   # lying pose (measured): the head lands LIE_HEAD before the actor x; actor y this far below the mattress top
SURFACE = dict(bed=-30, sofa=-10, chair=5, hospital_bed=-20)   # where a sitting / lying body rests (icon-centre relative, s=1)
HOLD_OFF = dict(suitcase=(0, 60), cash_case=(0, 50), handbag=(0, 46), gift_box=(0, 30), banknote=(0, 10), cash_stack=(0, 20), safe=(0, 70), folder=(0, 30), book_stack=(0, 30), smartphone=(0, 10), trophy_gold=(0, 40),
                toolbox=(0, 50), umbrella=(0, 20), key_gold=(0, 6), photo=(0, 12), newspaper=(0, 20), clipboard=(0, 40), cup=(0, 30), wallet=(0, 10))


class Stage(Shot):
    kind = "stage"

    def __init__(self, sh, tl, cast, env):
        super().__init__(sh, tl, cast, env); self.setname = self.setname or "street"; spec = self.spec
        self.floor = {"office": 1024, "home": 1030, "street": 1000, "skyline": 1000, "board": 1060, "void": 1010}.get(self.setname) or FLOORS.get(self.setname, 1010)
        evs = sorted([dict(e, t=self.cue(e.get("at"), 0)) for e in spec.get("events", [])], key=lambda e: e["t"])
        for i, d in enumerate(spec.get("actors", [])):
            x = d.get("x", 700 + i * 300); self.actors.append(Actor(self, d, x, d.get("y", self.floor), d.get("s", 1.0), d.get("face", .7 if x < 960 else -.7)))
        self.amap = {a.d["id"]: a for a in self.actors}
        extra = [p.get("x", 960) for p in spec.get("props", []) if p.get("layer") != "far"] + [d.get("x", 960) for d in spec.get("decor", [])]
        for a in self.actors: a.walk = [e["x"] for e in evs if e.get("who") == a.d["id"] and "x" in e] + (extra if a is self.actors[0] else []) or None  # so the narrow-frame layout fits the whole route
        self.vlayout()
        for a in self.actors: a.walk = None; a.pos_fn = (lambda t, i=a.d["id"]: self._seen_x(i, t))
        self.mx = self.vmap
        self.props = {}; self.order = []
        for i, p in enumerate(spec.get("props", [])):
            pid = p.get("id", f"p{i}"); s = p.get("s", .6); y = p.get("y")
            hs = HUMAN_SCALE.get(p.get("icon")) if p.get("layer") != "far" and not p.get("free_scale") else None
            if hs:   # a door people walk through is taller than they are: s=1 draws a 210 px door next to a 550 px person
                hs *= (sum(a.s for a in self.actors) / len(self.actors)) if self.actors else 1.0
                if abs(s) < hs * .85:
                    msg = f"shot {self.sh.get('k', '?')}: prop '{pid}' ({p['icon']}) s={s} is smaller than a person; drawn at s={hs:.2f} (\"free_scale\": true keeps {s})."
                    if hasattr(self.tl, "warn") and msg not in self.tl.warn: self.tl.warn.append(msg)
                    s = hs if s > 0 else -hs; p = dict(p, sx=p.get("sx", WIDEN.get(p["icon"], 1.0)))
                    if y is not None and p.get("ground", True): y = None   # a hand-set y was for the small door: stand the big one on the floor
            real = SMALL_REAL.get(p.get("icon")) if (p.get("layer") != "far" and not p.get("free_scale")) else None
            ppc = None   # screen px per real cm
            if real and self.actors: ppc = (550 / 170) * sum(a.s for a in self.actors) / len(self.actors)
            elif real:   # no one in the shot: the furniture gives the scale, and the thing (the subject) may be 3x life size
                refs = [q for q in spec.get("props", []) if q.get("icon") in REF_REAL and q is not p and q.get("layer") != "far"]
                if refs: q = max(refs, key=lambda q: abs(q.get("s", .6)) * _icon_max(q["icon"])); ppc = abs(q.get("s", .6)) * _icon_max(q["icon"]) / REF_REAL[q["icon"]] * (INSERT_EXAG / SMALL_EXAG)
                else: real = None   # nothing to compare with: a pure insert, any size is right
            if real:
                cap = SMALL_EXAG * real * ppc / _icon_max(p["icon"])
                if abs(s) > cap * 1.05:
                    msg = f"shot {self.sh.get('k', '?')}: prop '{pid}' ({p['icon']}) s={s} is far bigger than in real life next to a person; drawn at s={cap:.2f} (show it big in a close-up shot without actors, or \"free_scale\": true keeps {s})."
                    if hasattr(self.tl, "warn") and msg not in self.tl.warn: self.tl.warn.append(msg)
                    s = cap if s > 0 else -cap
                    for q in self.props.values():   # 4.28: a lock / key / note at a door hangs on the door at the handle
                        if q["icon"] == "door" and p.get("icon") in ON_DOOR and abs(q["x"] - self.mx(p.get("x", 960))) < 110 * abs(q["s"]):
                            p = dict(p, x=None); px_ = q["x"] + DOOR_HANDLE[0] * abs(q["s"]) * (1 if q["s"] > 0 else -1); y = q["y"] + DOOR_HANDLE[1] * abs(q["s"]); p["_x"] = px_; break
                    for q in self.props.values():   # set on a bed / sofa / chair it overlaps: rest it on that surface instead of floating
                        if q["icon"] in SURFACE and abs(q["x"] - self.mx(p.get("x", 960))) < 120 * abs(q["s"]):
                            from .assets import measure
                            y = q["y"] + SURFACE[q["icon"]] * abs(q["s"]) - (measure(p["icon"]).get("bottom") or 100) * abs(s); break
            if y is None: y = self.floor - BOTTOM.get(p["icon"], 70) * s if p.get("ground", True) else 700
            self.props[pid] = dict(p, id=pid, x=p["_x"] if p.get("_x") is not None else self.mx(p.get("x", 960)), y=y, s=s, layer=p.get("layer", "front")); self.order.append(pid)
        clear = [(p["x"] - 66 * abs(p["s"]), p["x"] + 66 * abs(p["s"])) for p in self.props.values() if p["icon"] == "door" and p["layer"] == "back"]
        low = []
        for p in self.props.values():
            if p["icon"] in ("bed", "sofa", "hospital_bed") and p["layer"] == "back":
                b = cine.icon_bounds(p["icon"]); low.append((p["x"] + b[0] * abs(p["s"]), p["x"] + b[2] * abs(p["s"])))
        if clear or low: self.spec = dict(self.spec, _clear=clear, _clear_floor=low)   # the set leaves out the furniture a door / bed would stand in front of
        self.aseg = {a.d["id"]: [] for a in self.actors}; self.pseg = {pid: [] for pid in self.props}; self.fxs = []
        for who, look in (spec.get("wardrobe") or {}).items():
            if who in self.aseg: self.aseg[who].insert(0, dict(t0=-1.0, k="set", vals=dict(look=dict(look))))
        self.compile(evs)
        if not self.actors: self._frame_props()

    def _frame_props(self):
        """4.28: a shot with no one in it is about its props: a front prop the camera would cut at the frame edge (a lock half
        above the top of a close-up) is slid back inside the view, with a margin. "free_place": true keeps it where it is."""
        try: cams = [self.camera(u) for u in (0.0, .5, 1.0)]
        except Exception: return
        z, fx, fy, _r = max(cams, key=lambda c: c[0])   # the tightest framing of the shot
        hw, hh = VW / 2 / z, H / 2 / z; m = 40 / z
        for p in self.props.values():
            if p.get("layer") == "back" or p.get("free_place"): continue
            b = cine.icon_bounds(p["icon"]); sc = abs(p["s"])
            l, r, t, bt = p["x"] + b[0] * sc, p["x"] + b[2] * sc, p["y"] + b[1] * sc, p["y"] + b[3] * sc
            if r - l > 2 * (hw - m) or bt - t > 2 * (hh - m): continue   # bigger than the view: it is the backdrop
            dx = max(0.0, (fx - hw + m) - l) - max(0.0, r - (fx + hw - m)); dy = max(0.0, (fy - hh + m) - t) - max(0.0, bt - (fy + hh - m))
            if dx or dy:
                p["x"] += dx; p["y"] += dy
                msg = f"shot {self.sh.get('k', '?')}: prop '{p['id']}' ({p['icon']}) was cut by the frame edge; moved {dx:+.0f},{dy:+.0f} px into view (\"free_place\": true keeps it)."
                if hasattr(self.tl, "warn") and msg not in self.tl.warn: self.tl.warn.append(msg)

    # ------------------------------------------------------------ compile events into segments
    def _a(self, who): return self.amap[who]

    def hand(self, aid, t, side=1):
        """World position of an actor's right (side=1) / left hand at time t (analytic, frame-order independent)."""
        st = self.actor_state(aid, t); look = self.cast[aid]; pose = st["pose"]; bob = 0.0
        if pose in PRO.ACTIONS: r = PRO.ACTIONS[pose](t - st["tb"], st["face"]); arms = r.get("arms", ("down", "down")); bob = r.get("bob", 0.0)
        else: arms = POSES.get(pose, POSES["idle"])
        e, h, _ = _arm(arms[0 if side < 0 else 1]); m = 1 if side < 0 else -1; bk = 1 + (look.get("bw", 84) / 84 - 1) * .8; hk = look.get("h", 1.0); s = st["s"] * hk
        return st["x"] + h[0] * m * bk * s, st["y"] + (h[1] - bob) * s

    @staticmethod
    def _ins(lst, sg):
        """keep segments sorted by start time (stable): the replay loops stop at the first segment in the future,
        so a segment compiled later but starting earlier must not hide behind it."""
        i = len(lst)
        while i > 0 and lst[i - 1]["t0"] > sg["t0"]: i -= 1
        lst.insert(i, sg)

    def _seg(self, who, t, k, **kw): self._ins(self.aseg[who], dict(t0=t, k=k, **kw))
    def _pseg(self, pid, t, k, **kw): self._ins(self.pseg[pid], dict(t0=t, k=k, **kw))

    def _walk(self, who, t, x1, dur=None, speed=SPEED):
        x0 = self.actor_state(who, t)["x"]
        if abs(x1 - x0) < 4: return t
        dur = dur or max(.3, abs(x1 - x0) / speed)
        for sg in self.aseg[who]:   # two moves of one actor at once: the later one takes over half-way (usually a cue word that comes too early)
            if sg["k"] == "walk" and sg["t0"] < t + dur and t < sg["t0"] + sg["dur"]:
                msg = (f"shot {self.sh.get('k', '?')}: '{who}' gets a new move at {t - self.t0:.1f}s while still walking "
                       f"({sg['t0'] - self.t0:.1f}-{sg['t0'] + sg['dur'] - self.t0:.1f}s); the later move takes over. Space the events out (e.g. \"at\": \"+2.0\").")
                if hasattr(self.tl, "warn") and msg not in self.tl.warn: self.tl.warn.append(msg)
                break
        self._seg(who, t, "walk", x0=x0, x1=x1, dur=dur, face=.7 if x1 > x0 else -.7); self.events.append(("steps:%.2f" % dur, t)); return t + dur

    def _set(self, who, t, **vals): self._seg(who, t, "set", vals=vals)

    def compile(self, evs):
        for e in evs:
            do = e["do"]; t = e["t"]; w = e.get("who"); pid = e.get("prop")
            if do in ("walk_to", "run_to"):
                if do == "run_to": self._set(w, t, pose="run"); end = self._walk(w, t, self.mx(e["x"]), e.get("dur"), e.get("speed", 560)); self._set(w, end, pose=e.get("then", "idle"))
                else: self._walk(w, t, self.mx(e["x"]), e.get("dur"), e.get("speed", SPEED))
            elif do == "pose": self._set(w, t, pose=e["pose"], **({"emotion": e["emotion"]} if "emotion" in e else {}))
            elif do == "emotion": self._set(w, t, emotion=e["emotion"])
            elif do == "look": self._set(w, t, face=float(e.get("face", .7)))
            elif do == "outfit": from .continuity import strip_identity; self._set(w, t, look=strip_identity({k: v for k, v in e.items() if k not in ("at", "do", "who", "t")})); self.events.append(("cloth_rustle", t))
            elif do == "pick":
                p = self.props[pid]; self._set(w, t, pose="pick_up"); self._pseg(pid, t + .55, "attach", who=w, side=1); self._set(w, t + 1.3, pose="carry"); self.events.append(("pop", t + .55))
            elif do == "carry": self._pseg(pid, t, "attach", who=w, side=1); self._set(w, t, pose="carry")
            elif do == "drop":
                att = self._attached(pid, t); x0, y0 = self.hand(att, t) if att else (self.props[pid]["x"], self.props[pid]["y"]); p = self.props[pid]
                yg = p.get("land", self.floor - BOTTOM.get(p["icon"], 70) * p["s"]); tl = t + math.sqrt(max(2 * (yg - y0), 1) / GRAV)
                self._pseg(pid, t, "fall", x0=x0, y0=y0, yg=yg, spin=e.get("spin", 12)); self.events.append(("thud", tl)); self.fxs.append(dict(name="dust_puff", t=tl, x=x0, y=yg + BOTTOM.get(p["icon"], 70) * p["s"] * .8, k=.8, dur=.7))
                if att: self._set(att, t, pose=e.get("pose", "idle"))
            elif do == "give":
                to = e["to"]; ha = self.hand(w, t + .35); hb = self.hand(to, t + .35, -1); self._set(w, t, pose="give"); self._set(to, t - .05, pose="receive")
                self._pseg(pid, t + .35, "move", x0=ha[0], y0=ha[1], x1=hb[0], y1=hb[1], dur=.5); self._pseg(pid, t + .85, "attach", who=to, side=-1); self._set(w, t + 1.2, pose="idle"); self._set(to, t + 1.2, pose="carry"); self.events.append(("pop", t + .85))
            elif do in ("open", "close"):
                if w and pid in self.props and self.props[pid]["icon"] == "door" and not e.get("no_reach"):   # 4.28: step up to the door so the hand is on it
                    dx_ = self.props[pid]["x"]; ax_ = self.actor_state(w, t)["x"]; aa = self.amap.get(w); ss_ = aa.s if aa else 1.0
                    side = 1 if ax_ < dx_ else -1; tx = dx_ - side * (REACH * ss_)
                    if abs(ax_ - tx) > 40 * ss_:
                        t = self._walk(w, t, tx) + .05; self._set(w, t - .02, face=.7 * side)
                a0, a1 = (0.0, 1.0) if do == "open" else (1.0, 0.0); dur = e.get("dur", .6); self._pseg(pid, t, "open", a0=a0, a1=a1, dur=dur); self.events.append(("door", t + .05))
                if w: self._set(w, t - .1, pose="open_door"); self._set(w, t + dur + .3, pose="idle")
            elif do == "enter":
                p = self.props[pid]; end = self._walk(w, t, p["x"], e.get("dur"));
                if p["icon"] == "door": self._pseg(pid, end - .1, "open", a0=0.0, a1=1.0, dur=.45); self.events.append(("door", end - .1))
                self._seg(w, end, "alpha", a0=1.0, a1=0.0, dur=.4)
            elif do == "exit":
                p = self.props[pid]; self._set(w, t, face=.7); self._seg(w, t, "alpha", a0=0.0, a1=1.0, dur=.3); self._seg(w, t, "teleport", x=p["x"])
                if p["icon"] == "door": self._pseg(pid, t - .1, "open", a0=0.0, a1=1.0, dur=.4); self.events.append(("door", t - .1))
                if "x" in e: self._walk(w, t + .1, self.mx(e["x"]), e.get("dur"))
            elif do in ("sit", "type"):
                p = self.props[pid]; end = self._walk(w, t, p["x"] + e.get("dx", 0), e.get("dur")); face = e.get("face", -.7 if p.get("flip", 1) > 0 else .7)
                seat = (self.floor - (p["y"] + SEAT_TOP[p["icon"]] * abs(p["s"]))) / self.amap[w].s if p["icon"] in SEAT_TOP else None   # hips on the real seat
                self._set(w, end, pose="sit" if do == "sit" else "type", face=face, y=self.floor, seat=seat); p["layer"] = "back" if do == "sit" else p["layer"]; self.events.append(("pop", end))
            elif do == "stand":   # getting up from a seat: stand, then step off it (in front of a chair a standing body still looks seated)
                st0 = self.actor_state(w, t)
                if st0["pose"] in ("sit", "type"):
                    self._set(w, t, pose="stand_up"); self._set(w, t + PRO.SIT_T, pose="idle", seat=None)
                    if e.get("step", True): d = 1 if st0["face"] >= 0 else -1; self._walk(w, t + PRO.SIT_T + .05, st0["x"] + d * e.get("dx", 170) * self.amap[w].s, .6)
                else: self._set(w, t, pose="idle", seat=None)
            elif do == "lie":
                p = self.props[pid]; sc = abs(p["s"]); fl = 1 if p.get("flip", 1) * (1 if p["s"] > 0 else -1) > 0 else -1; asz = self.amap[w].s
                pil = PILLOW.get(p["icon"])
                if pil:   # head on the pillow, back on the mattress (the lying pose turns the body about the feet)
                    lx = p["x"] + fl * (pil[0] * sc + LIE_HEAD * asz); ly = p["y"] + pil[1] * sc + LIE_SINK * asz; face = -.7 * fl
                else: lx, ly, face = p["x"], p["y"] + SURFACE.get(p["icon"], -30) * p["s"], .7
                end = self._walk(w, t, lx, e.get("dur")); self._set(w, end, pose="lie", face=face, y=ly, emotion=e.get("emotion", "sleepy")); p["layer"] = "back"
            elif do == "get_up": self._set(w, t, pose="get_up"); self._set(w, t + 1.0, pose="idle", y=self.floor)
            elif do == "drive":
                p = self.props[pid]; to = self.mx(e["to"]) if abs(e["to"] - 960) < 960 else self.edge("right" if e["to"] > 960 else "left"); dur = e.get("dur", 2.0); self._seg(w, t, "inside", prop=pid); self._pseg(pid, t + .3, "move", x0=p["x"], y0=p["y"], x1=to, y1=p["y"], dur=dur, ease=True)
                self.events += [("car_start", t), ("car_pass", t + .5)]; self.fxs.append(dict(name="dust_trail", t=t + .3, x=p["x"], y=p["y"] + BOTTOM.get(p["icon"], 70) * p["s"], k=1.0, dur=dur, follow=pid)); self.fxs.append(dict(name="speed_lines", t=t + .5, x=960, y=p["y"], k=1.0, dur=dur - .4))
            elif do in ("handshake", "hug"):
                b = e["with"]; xa, xb = self.actor_state(w, t)["x"], self.actor_state(b, t)["x"]; mid = (xa + xb) / 2; gap = (232 if do == "handshake" else 70)
                left, right = (w, b) if xa <= xb else (b, w); e1 = self._walk(left, t, mid - gap, e.get("dur")); e2 = self._walk(right, t, mid + gap, e.get("dur")); end = max(e1, e2)
                self._set(left, end, pose="handshake" if do == "handshake" else "hug", face=.7); self._set(right, end, pose="handshake_l" if do == "handshake" else "hug", face=-.7)
                self._set(left, end + e.get("hold", 1.6), pose="idle"); self._set(right, end + e.get("hold", 1.6), pose="idle")
            elif do == "phone": self._set(w, t, pose="phone_call", look={"item": "phone"}); self._set(w, t + e.get("dur", 3.0), pose="idle", look={"item": None})
            elif do == "push":
                p = self.props[pid]; dx = self.mx(e["to"]) - p["x"] if "to" in e else e.get("dx", 200); dur = e.get("dur", 1.6); a = self.actor_state(w, t); d = 1 if dx > 0 else -1
                self._set(w, t, pose="push", face=.7 * d); self._seg(w, t, "walk", x0=a["x"], x1=a["x"] + dx, dur=dur, face=.7 * d); self._pseg(pid, t, "move", x0=p["x"], y0=p["y"], x1=p["x"] + dx, y1=p["y"], dur=dur); self._set(w, t + dur, pose="idle"); self.events.append(("steps:%.2f" % dur, t))
            elif do == "fx":
                x = self.mx(e["x"]) if "x" in e else (self.actor_state(w, t)["x"] if w else 960); self.fxs.append(dict(name=e["name"], t=t, x=x, y=e.get("y", self.floor), k=e.get("k", 1.0), dur=e.get("dur", 1.0), col=e.get("col")))
                if e["name"] in ("explosion", "impact"): self.shakes.append(t); self.events.append(("boom" if e["name"] == "explosion" else "thud", t))
            elif do == "shake": self.shakes.append(t); self.events.append(("rumble", t))
            elif do == "flash": self.flashes.append(t); self.events.append(("flash", t))
            elif do == "sfx": self.extra_sfx.append((e["name"], t))
            else: raise ValueError(f"stage event: unknown do '{do}'")

    def _attached(self, pid, t):
        att = None
        for sg in self.pseg[pid]:
            if sg["t0"] > t: break
            if sg["k"] == "attach": att = sg["who"]
            elif sg["k"] in ("fall", "move", "free"): att = None
        return att

    def _seen_x(self, aid, t):
        """x of an actor for the camera: while they are hidden (gone through a door, not in yet) the camera keeps the
        place where they were last (or will first be) seen, instead of jumping to wherever the hidden actor is."""
        st = self.actor_state(aid, t)
        if st["alpha"] > .05: return st["x"]
        for d in (-1, 1):
            tt = t
            while self.t0 - .05 <= tt + d * .1 <= self.t1 + .05:
                tt += d * .1; s2 = self.actor_state(aid, tt)
                if s2["alpha"] > .05: return s2["x"]
        return st["x"]

    # ------------------------------------------------------------ state replay
    def actor_state(self, aid, t):
        a = self.amap[aid]; st = dict(x=a.x, y=a.y, s=a.s, pose=a.base["pose"], emotion=a.base["emotion"], face=a.face, tb=self.t0, prev_pose=a.base["pose"], walking=False, alpha=1.0, look={}, inside=None, seat=None)
        for sg in self.aseg[aid]:
            if sg["t0"] > t: break
            k = sg["k"]
            if k == "walk": u = K(t, sg["t0"], sg["dur"]); st["x"] = lerp(sg["x0"], sg["x1"], u); st["walking"] = 0 < u < 1; st["face"] = sg["face"]
            elif k == "set":
                v = dict(sg["vals"])
                if "pose" in v and v["pose"] != st["pose"]: st["prev_pose"] = st["pose"]; st["tb"] = sg["t0"]
                if "look" in v: st["look"] = dict(st["look"], **v.pop("look"))
                st.update(v)
            elif k == "alpha": st["alpha"] = lerp(sg["a0"], sg["a1"], K(t, sg["t0"], sg["dur"]))
            elif k == "teleport": st["x"] = sg["x"]
            elif k == "inside": st["inside"] = sg["prop"]
        return st

    def prop_state(self, pid, t):
        p = self.props[pid]; st = dict(x=p["x"], y=p["y"], rot=p.get("rot", 0), open=0.0, att=None, side=1, spin=0.0)
        for sg in self.pseg[pid]:
            if sg["t0"] > t: break
            k = sg["k"]
            if k == "attach": st["att"] = sg["who"]; st["side"] = sg["side"]
            elif k == "move":
                u = K(t, sg["t0"], sg["dur"]); u = ease(u) if sg.get("ease") else u; st["x"] = lerp(sg["x0"], sg["x1"], u); st["y"] = lerp(sg["y0"], sg["y1"], u); st["att"] = None if u > 0 or not st["att"] else st["att"]
                if u >= 1: st["att"] = None
            elif k == "fall":
                dt = t - sg["t0"]; fall_t = math.sqrt(max(2 * (sg["yg"] - sg["y0"]), 1) / GRAV); st["att"] = None; st["x"] = sg["x0"]
                if dt < fall_t: st["y"] = sg["y0"] + .5 * GRAV * dt * dt; st["rot"] += sg["spin"] * dt * 6
                else:
                    d2 = dt - fall_t; v = GRAV * fall_t * .32; h = max(0.0, v * d2 - .5 * GRAV * d2 * d2) if d2 < 2 * v / GRAV else 0.0; st["y"] = sg["yg"] - h; st["rot"] = st["rot"] + sg["spin"] * fall_t * 6 if d2 < 2 * v / GRAV else st["rot"] * 0 + 0
            elif k == "open": st["open"] = lerp(sg["a0"], sg["a1"], K(t, sg["t0"], sg["dur"]))
        return st

    # ------------------------------------------------------------ drawing
    def draw_fx(self, c, t):
        for f in self.fxs:
            x = self.prop_state(f["follow"], t)["x"] if f.get("follow") else f["x"]; fx_pro.draw(c, f["name"], t - f["t"], x, f["y"], f.get("k", 1), f.get("dur", 1), col=f.get("col") or "#FFE9A0")
        for e in self.spec.get("fx", []):
            fx_pro.draw(c, e["name"], t - self.cue(e.get("at"), 0), self.vmap(e.get("x", 960)), e.get("y", self.floor), e.get("k", 1), e.get("dur", 1))

    def _draw_prop(self, c, pid, t, st, hold=None):
        p = self.props[pid]; icon = p["icon"]; s = p["s"] * p.get("flip", 1); x, y, rot = st["x"], st["y"], st["rot"] + p.get("rot", 0)
        if hold is not None: x, y = hold; y += HOLD_OFF.get(icon, (0, 40))[1] * p["s"]
        elif p.get("shadow", True): c.drawOval(skia.Rect(x - 90 * abs(p["s"]), self.floor - 12, x + 90 * abs(p["s"]), self.floor + 14), fp((0, 0, 0), 80, blur=7))
        c.save()
        if icon == "door" and st["open"] > 0:
            hw = 60 * p["s"]; c.translate(x - hw, y); c.drawRect(skia.Rect(0, -130 * p["s"], 2 * hw, 80 * p["s"]), fp('#1A1A22')); c.scale(max(.1, math.cos(st["open"] * 1.35)), 1); c.translate(hw, 0); c.scale(s, p["s"]); ICONS_[icon](c, t, p.get("opts", {}))
        else:
            c.translate(x, y); c.rotate(rot); c.scale(s * p.get("sx", 1.0), abs(s)); ICONS_[icon](c, t, p.get("opts", {}))
        c.restore()

    def world(self, c, t):
        if self.angle == "top_down" and self.actors: cine.world_topdown(self, c, t); return
        self.draw_bg(c); self.moving(c, t); drivers = {}
        states = {pid: self.prop_state(pid, t) for pid in self.props}; ast = {a.d["id"]: self.actor_state(a.d["id"], t) for a in self.actors}
        for aid, sa in ast.items():
            if sa["inside"]: drivers[sa["inside"]] = aid
        for pid in self.order:
            p = self.props[pid]
            if p["layer"] == "back" and not states[pid]["att"] and pid not in drivers: self._draw_prop(c, pid, t, states[pid])
        for a in sorted(self.actors, key=lambda a: ast[a.d["id"]]["y"]):
            sa = ast[a.d["id"]]
            if sa["inside"]: a.ov = None; continue
            a.ov = dict(x=sa["x"], y=sa["y"], s=sa["s"], pose=sa["pose"], prev_pose=sa["prev_pose"], emotion=sa["emotion"], face=sa["face"], tb=sa["tb"], walking=sa["walking"], alpha=sa["alpha"], seat=sa["seat"], look={k: v for k, v in sa["look"].items()}, noshadow=sa["pose"] in ("lie", "sit"))
            if not a.ov["look"]: del a.ov["look"]
            a.draw(c, t)
        for pid in self.order:
            p = self.props[pid]; st = states[pid]
            if pid in drivers:
                self._draw_prop(c, pid, t, st); a = self.amap[drivers[pid]]; sa = ast[drivers[pid]]; sc = p["s"]; ss = .46 * sc / 1.2; ya = st["y"] - 40 * sc + 353 * ss
                c.save(); c.clipRect(skia.Rect(st["x"] - 58 * sc, st["y"] - 70 * sc, st["x"] + 78 * sc, st["y"] - 14 * sc)); a.ov = dict(x=st["x"] - 4 * sc, y=ya, s=ss, pose="drive", prev_pose="idle", emotion=sa["emotion"], face=-.4, tb=self.t0, noshadow=True); a.draw(c, t); c.restore(); a.ov = None
            elif st["att"]:
                hx, hy = self.hand(st["att"], t, st["side"]); self._draw_prop(c, pid, t, st, hold=(hx, hy))
            elif p["layer"] != "back": self._draw_prop(c, pid, t, st)
        self.draw_fx(c, t)

    def camera(self, u):
        r = super().camera(u); self._cs = r; return r

    def over(self, c, t):
        """labels are pinned to the SCREEN (so zoom / angle never pushes them out of the frame); everything else in world space."""
        from .shots import poplabel, colr, MARKER, LIME, CREAM
        from .kit import NARROW, VW
        labs, self.labels = self.labels, []
        try: super().over(c, t)
        finally: self.labels = labs
        z, fx, fy, rot = getattr(self, "_cs", (1.0, 960, 540, 0))[:4]; z = max(z, .3)
        for L in labs:
            font = MARKER if L.get("font") == "marker" else None; mw = (VW / 1.12 - 70) / z if NARROW else 1300 / z
            col = colr(L.get("color"), LIME if len(labs) < 2 or labs.index(L) % 2 else CREAM)
            poplabel(c, L["text"], fx, fy + (L["y"] - 650) / z, t - L["t"], L.get("size", 120) / z, col, L["rot"] * .5, font, max_w=mw)

    def sfx_events(self): return self.events + [(n, t) for n, t in self.extra_sfx]


from .shots import KINDS  # noqa: E402
KINDS["stage"] = Stage
PRO.ACTIONS["handshake_l"] = lambda tt, f, **k: dict(arms=(PRO._raw("shake", "shake_b", .5 + .5 * math.sin(tt * 9)), "down"))
PRO.ACTIONS["hug"] = PRO.A_hug
