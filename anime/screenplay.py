"""Screenplay -> scene. Write a scene as plain text; the camera, shot lengths and positions are worked out for you.

    python3 anime/scene.py anime/scenes/ep01_s2.scr                    # render straight from the screenplay
    python3 anime/scene.py anime/scenes/ep01_s2.scr --json out.json    # see the generated scene JSON

Format (one instruction per line; '#' starts a comment):

    TITLE EP01 「火の夜」
    CUE night                                   music cue from here (score.py names, or none)
    CAST minato outfit=gown extra.bandage=1     defaults for the whole file

    SCENE hospital day ecg                      new location: place, grade, fx... (an establishing wide shot is added; NOWIDE to skip)
    AT minato x=760 bed ; akari x=1240 [worry]  where everyone is (front view; they turn toward each other by themselves)
    akari [cry]: Thank God... || الحمد لله... || よかった…           a line: who [emotion] : English || Arabic || Japanese
    (minato): Who is she...? || مين هذي...؟                           inner voice (no mouth movement)
    akari -> close: Hayate... || هاياتي...                             force a camera: wide full medium close extreme two ots
    akari [sob] {face}: ... || ...                                       a gesture during the line: think face cover_mouth arms_crossed hips
                                                                        fists shrug reach_out stop hand_chest hand_heart point wave chest arms_out pockets
    minato: ... @ voices/ep01_031.wav                                   a voice file (its length sets the timing)
    DO akari walk x=980 ; minato turn=.4 sit=1                         an action shot: walk/run to x, or set any key
    DO minato view=back ; akari pose=fists tremble=.6                   view front/side/back (turns smoothly), pose, tremble 0..1
    WAIT 1.5                                    a silent beat on the last listener (reaction)
    SFX door_close [gain=.6]                    an effect at the start of the next shot
    INSERT phone sender=颯 msg="今夜十一時…" clock=22:30 missed=3 wet=1
    CARD もう一つの名前 | THE SECOND NAME | الاسم الثاني
    FX rain fire_back                           change the effects of the current location
"""
import re, shlex

CAMS = ("wide", "full", "medium", "close", "extreme", "two", "ots")
STRONG = {"cry", "sob", "shout", "shock", "angry", "rage", "scream", "despair", "horror"}

ALIAS = {"worry": "worried", "fear": "shock", "scared": "shock", "surprised": "shock", "crying": "cry", "mad": "angry", "rage": "angry",
         "laugh": "grin", "calm": "soft", "gentle": "soft", "hurt": "pain", "exhausted": "tired", "yell": "shout", "scream": "shout"}
def emo(e):
    import anime_draw as A
    e = ALIAS.get(e, e)
    if e not in A.EXPR: print(f"screenplay: unknown emotion '{e}' (use one of {', '.join(sorted(A.EXPR))})"); return "neutral"
    return e

def _val(v):
    if v in ("true", "yes"): return True
    if v in ("false", "no"): return False
    try: return int(v)
    except ValueError: pass
    try: return float(v)
    except ValueError: return v

def _kv(tokens, spec):
    """key=value tokens into a dict; bare words become flags (bed, chair, side, walk, run)."""
    for tk in tokens:
        if "=" in tk:
            k, v = tk.split("=", 1)
            if "." in k: a, b = k.split(".", 1); spec.setdefault(a, {})[b] = _val(v)        # extra.bandage=1, items.R=phone
            else: spec[k] = _val(v)
        elif tk.startswith("[") and tk.endswith("]"): spec["emotion"] = emo(tk[1:-1])
        elif tk in ("side", "front"): spec["view"] = tk
        else: spec[tk] = True
    return spec

LINE = re.compile(r"^(\()?\s*([a-z_0-9]+)\s*\)?\s*(\[([a-z_]+)\])?\s*(\{([a-z_]+)\})?\s*(->\s*([a-z]+))?\s*:\s*(.*)$")

def parse(path):
    lines = open(path, encoding="utf-8").read().splitlines()
    d = {"title": "", "cast": {}, "shots": []}
    st = {"place": None, "grade": None, "fx": [], "who": {}, "pending_sfx": [], "pending_cue": None, "k": 0, "last": None, "listener": None, "wide": True}

    def faces():
        """Everyone in the scene turns a little toward the nearest other person (front view)."""
        ws = st["who"]
        for w, s in ws.items():
            if s.get("view", "front") != "front" or "turn_set" in s: continue
            others = [o for o in ws if o != w]
            if others:
                o = min(others, key=lambda o: abs(ws[o]["x"] - s["x"])); s["turn"] = .32 if ws[o]["x"] > s["x"] else -.32

    def cast_now(extra=None):
        out = {}
        for w, s in st["who"].items():
            c = {k: v for k, v in s.items() if k not in ("turn_set", "_view_next")}
            out[w] = c
        for w, ks in (extra or {}).items(): out.setdefault(w, {}).update(ks)
        return out

    def push(shot):
        if st["place"] is not None and "place" not in shot and "insert" not in shot and "card" not in shot:
            shot.update(place=st["place"], grade=st["grade"], fx=list(st["fx"]))
        if st["pending_sfx"]: shot["sfx"] = st["pending_sfx"]; st["pending_sfx"] = []
        if st["pending_cue"] is not None: shot["cue"] = st["pending_cue"]; st["pending_cue"] = None
        d["shots"].append(shot)

    def establish():
        if st["wide"] and st["who"]:
            push({"dur": 2.6, "in": "fade", "camera": {"shot": "wide", "on": next(iter(st["who"])), "to": {"shot": "full", "on": next(iter(st["who"]))}},
                  "cast": cast_now()})
        st["wide"] = False

    for raw in lines:
        ln = raw.split("#", 1)[0].strip() if not raw.strip().startswith(("INSERT", "CARD")) else raw.strip()
        if not ln: continue
        word = ln.split()[0]
        if word == "TITLE": d["title"] = ln[5:].strip(); continue
        if word == "CUE":
            c = ln.split()[1]
            if not d["shots"] and "cue" not in d: d["cue"] = c
            else: st["pending_cue"] = c
            continue
        if word == "CAST":
            tk = shlex.split(ln)[1:]; d["cast"][tk[0]] = _kv(tk[1:], d["cast"].get(tk[0], {})); continue
        if word == "SCENE":
            tk = ln.split()[1:]; st.update(place=tk[0], grade=tk[1] if len(tk) > 1 else "day", fx=tk[2:], who={}, k=0, wide="NOWIDE" not in tk)
            st["fx"] = [f for f in st["fx"] if f != "NOWIDE"]; continue
        if word == "FX": st["fx"] = ln.split()[1:]; continue
        if word == "AT":
            for part in ln[2:].split(";"):
                tk = shlex.split(part.strip())
                if not tk: continue
                s = st["who"].setdefault(tk[0], {"x": 960, "size": .42})
                _kv(tk[1:], s)
                if "turn" in s: s["turn_set"] = True
            faces(); continue
        if word == "SFX":
            tk = ln.split(); e = {"t": 0, "s": tk[1]}; _kv(tk[2:], e); st["pending_sfx"].append(e); continue
        if word == "INSERT":
            tk = shlex.split(ln)[1:]; ins = _kv(tk[1:], {"kind": tk[0]})
            push({"dur": float(ins.pop("dur", 3.4)), "insert": ins}); continue
        if word == "CARD":
            p = [x.strip() for x in ln[4:].split("|")] + ["", ""]
            push({"dur": 4.0, "in": "fade", "card": {"jp": p[0], "en": p[1], "ar": p[2]}}); continue
        establish()
        if word == "WAIT":
            dur = float(ln.split()[1]) if len(ln.split()) > 1 else 1.5; who = st["listener"] or next(iter(st["who"]))
            push({"dur": dur, "camera": {"shot": "close", "on": who}, "cast": cast_now()}); continue
        if word == "DO":
            keys = {}; dur = 0.0; mover = None
            for part in ln[2:].split(";"):
                tk = shlex.split(part.strip())
                if not tk: continue
                w = tk[0]; s = st["who"].setdefault(w, {"x": 960, "size": .42}); k = _kv(tk[1:], {})
                kd = float(k.pop("dur", 0)) or None
                if "x" in k:
                    dx = abs(k["x"] - s["x"]); spd = (520 if k.get("run") else 230) * s.get("size", .42) / .42
                    kd = kd or max(.8, dx / spd); mover = mover or w
                    if s.get("view", "front") == "front" and (k.get("walk") or k.get("run")) and dx > 60: k.setdefault("_side", True)
                kd = kd or .8; dur = max(dur, kd + .2)
                if "view" in k: s["_view_next"] = k["view"]
                key = {"t": .2, "dur": kd, **{a: b for a, b in k.items() if not a.startswith("_")}}
                if k.get("_side"):          # people walk across the frame in profile, then face front again
                    keys.setdefault(w, []).append({"t": 0, "view": "side"})
                    keys[w].append(key); keys[w].append({"t": .2 + kd + .05, "view": "front"})
                else: keys.setdefault(w, []).append(key)
            cast = cast_now()
            for w, ks in keys.items():
                cast[w]["keys"] = ks
                for kk in ks:                      # remember where everyone ends up
                    for a, b in kk.items():
                        if a not in ("t", "dur", "walk", "run", "view"): st["who"][w][a] = b
                        if a == "turn": st["who"][w]["turn_set"] = True
            for w in keys:
                v = st["who"][w].pop("_view_next", None)
                if v: st["who"][w]["view"] = v
            faces()
            on = mover or next(iter(keys))
            push({"dur": round(dur + .6, 2), "camera": {"shot": "full", "on": on}, "cast": cast}); continue
        m = LINE.match(ln)
        if not m: raise SyntaxError(f"{path}: can't read: {raw}")
        vo, who, _, e_, _, gest, _, cam, text = m.groups(); e_ = emo(e_) if e_ else None
        if gest:
            import anime_body as B
            if gest not in B.POSES: print(f"screenplay: unknown gesture '{gest}' (use one of {', '.join(sorted(B.POSES))})"); gest = None
        voice = None
        if " @ " in text: text, voice = [x.strip() for x in text.rsplit(" @ ", 1)]
        parts = [x.strip() for x in text.split("||")] + ["", ""]
        line = {"who": who, "t": .3, "en": parts[0], "ar": parts[1]}
        if parts[2]: line["jp"] = parts[2]
        if vo: line["vo"] = True
        if voice: line["voice"] = voice
        est = max(1.2, .07 * len(parts[0]) + .6)
        if who in st["who"] and e_: st["who"][who]["emotion"] = e_
        others = [o for o in st["who"] if o != who]
        listener = (st["last"] if st["last"] in others else (others[0] if others else None))
        k = st["k"]; strong = (e_ in STRONG)
        if cam: camera = {"shot": cam, "on": who if who in st["who"] else next(iter(st["who"]), who)}
        elif who not in st["who"]: camera = {"shot": "close", "on": listener or next(iter(st["who"]), who)}      # off-screen voice: stay on someone present
        elif not listener: camera = {"shot": "close" if (strong or vo) else "medium", "on": who}
        elif strong: camera = {"shot": "close", "on": who, "to": {"shot": "extreme", "on": who}}
        elif k % 5 == 0: camera = {"shot": "two", "on": who}
        elif vo: camera = {"shot": "close", "on": who}
        elif k % 2 == 1: camera = {"shot": "close", "on": who, "ots": listener}
        else: camera = {"shot": "medium", "on": who}
        if camera.get("shot") == "ots": camera = {"shot": "close", "on": who, "ots": listener}
        shot = {"dur": round(est + .6, 2), "camera": camera, "cast": cast_now(), "lines": [line]}
        if gest and who in shot["cast"]:          # a gesture for this line only: forms during the line, the next shot starts from rest
            shot["cast"][who].setdefault("keys", []).append({"t": .1, "pose": gest, "dur": .45})
        if voice: shot.pop("dur"); shot["_voice_dur"] = True
        push(shot)
        st["k"] += 1; st["last"] = who; st["listener"] = listener
    for sh in d["shots"]:            # a shot with a voice file: its length comes from the file (scene.py fills "dur")
        if sh.pop("_voice_dur", False): sh["dur"] = "voice"
    return d
