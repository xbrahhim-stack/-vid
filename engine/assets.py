"""PRO 3.0 ASSET REGISTRY + ASSET VALIDATOR + EDIT SESSION.

    python3 -m engine assets <any-path>            -> list every asset (id, category, default size, anchors) and report duplicates
    python3 -m engine assets <any-path> --json     -> machine readable registry  (also written to docs/asset_registry.json by tests)
    python3 -m engine validate <project>           -> checks story.json: missing assets, wrong ids, unsupported poses, incompatible outfits, bad values,
                                                       out-of-frame objects, layer and timing errors. exit code 1 when errors exist.
    python3 -m engine edit <project> <shot> key=value ...   -> change one shot (x, s, emotion, outfit, background, props, camera, duration/timing); every edit is kept
                                                       in <project>/edits.json so it can be undone:  python3 -m engine edit <project> --undo | --history
    python3 -m engine preview <project> <shot> [--aspect 9:16]   -> re-renders only that shot (stills + 2 s clip)  - the rest of the film is untouched."""
import hashlib, json, os, re, copy, time
import numpy as np
import skia
from .kit import POSES, EMOTIONS, SKINS
from . import kit_extra as KX, kit_pro as PRO, cine, fx_pro
from .props import ICONS
from . import props_pro as PP2, props_pro2 as PP3

CATS = {}
for _cat, _names in getattr(PP2, "PRO_CATS", {}).items(): [CATS.setdefault(n, _cat) for n in _names]
for _n in ("bank", "hospital", "school", "mosque", "castle", "factory", "house", "tower", "lighthouse", "pyramid"): CATS.setdefault(_n, "buildings")
_HEUR = (("car", "vehicles"), ("truck", "vehicles"), ("bus", "vehicles"), ("plane", "vehicles"), ("ship", "vehicles"), ("tree", "nature_animals"), ("flag", "symbols"), ("map", "maps"), ("chart", "charts"), ("icon", "misc"))
ANCHOR_HOLD = {"suitcase": (0, 60), "cash_case": (0, 50), "handbag": (0, 46), "gift_box": (0, 30), "folder": (0, 30), "umbrella": (0, 20)}
BOTTOM = {}


def category(n):
    if n in CATS: return CATS[n]
    for k, c in _HEUR:
        if k in n: return c
    return "classic"


def measure(name):
    """Draw the icon alone at s=1 on a 700x700 canvas around (350,350): -> bbox (w,h,top,bottom), pixel hash, draw ok"""
    surf = skia.Surface(700, 700); c = surf.getCanvas(); c.clear(0)
    try: c.translate(350, 350); ICONS[name](c, 0.0, {}); ok = True
    except Exception as e: return dict(ok=False, error=f"{type(e).__name__}: {e}")
    a = surf.makeImageSnapshot().toarray(); al = a[..., 3] if a.shape[-1] == 4 else a[..., 0]; ys, xs = np.nonzero(al > 8)
    if not len(xs): return dict(ok=True, empty=True, w=0, h=0, hash="empty")
    return dict(ok=True, w=int(xs.max() - xs.min() + 1), h=int(ys.max() - ys.min() + 1), top=int(ys.min() - 350), bottom=int(ys.max() - 350), left=int(xs.min() - 350), right=int(xs.max() - 350), hash=hashlib.md5(np.ascontiguousarray(a[::2, ::2]).tobytes()).hexdigest()[:10])


def registry(probe=True):
    reg = {}
    for n in sorted(ICONS):
        m = measure(n) if probe else {}
        e = dict(id=n, name=n.replace("_", " "), category=category(n), description=(getattr(ICONS[n], "__doc__", None) or "").strip().split("\n")[0], usage=f'{{"id":"x","icon":"{n}","x":960,"s":.6}}  (stage props / decor / moving / kind icon)',
                 default_size=dict(w=m.get("w"), h=m.get("h")) if probe else None, anchors=dict(hold=ANCHOR_HOLD.get(n, [0, 40]), ground=m.get("bottom") if probe else None), customization=["s", "rot", "flip", "opts", "layer", "alpha(actors only)"],
                 alias_of=_aliases().get(n), render_ok=m.get("ok", True), source=getattr(ICONS[n], "__module__", "?").split(".")[-1])
        if probe: e["_hash"] = m.get("hash"); e["error"] = m.get("error")
        reg[n] = e
    return reg


def _aliases():
    from .props import ALIASES
    return ALIASES


def duplicates(reg):
    """Icons that draw the same picture under different names. Declared aliases (props.ALIASES: an old name kept for old
    stories, drawing its HD version) are not duplicates; only unexplained look-alikes are reported."""
    by = {}; al = _aliases()
    for n, e in reg.items():
        if n in al: continue
        if e.get("_hash") and e["_hash"] != "empty": by.setdefault(e["_hash"], []).append(n)
    return [v for v in by.values() if len(v) > 1]


def asset_report(as_json=False):
    reg = registry(); dups = duplicates(reg); bad = [n for n, e in reg.items() if not e["render_ok"] or e.get("empty")]
    if as_json: return json.dumps(dict(count=len(reg), duplicates=dups, broken=bad, assets=list(reg.values())), ensure_ascii=False, indent=1)
    cats = {}
    for e in reg.values(): cats.setdefault(e["category"], []).append(e)
    out = [f"ASSET REGISTRY: {len(reg)} icons, {len(cats)} categories"]
    for c, es in sorted(cats.items()): out.append(f"\n[{c}] {len(es)}\n  " + ", ".join(f"{e['id']}({e['default_size']['w']}x{e['default_size']['h']})" for e in es))
    out.append(f"\nDuplicates (identical drawings): {dups or 'none'}\nBroken / empty: {bad or 'none'}")
    out.append(f"\nCharacter library: builds {len(PRO.BUILDS)}, hair {len(PRO.HAIR3)}+classic, emotions {len(EMOTIONS)}, poses {len(POSES)}, actions {len(PRO.ACTIONS)}, outfits {len(KX.OUTFITS)}+5, hats {len(KX.HATS)}+2, roles {len(KX.ROLES)}")
    return "\n".join(out)


# ------------------------------------------------------------------------------------------------ validator
def _numeric(v): return isinstance(v, (int, float)) and not isinstance(v, bool)


def validate(story, timing=None):
    from .shots import KINDS
    from .sets import SETS
    from .audio import SFX
    from . import continuity as CT
    E, Wn = [], []
    cast = story.get("cast", {}); shots = story.get("shots", []); nunits = len(timing["sentences"]) if timing else None
    OUT = set(KX.OUTFITS) | {"suit", "hoodie", "tshirt", "sweater", "dress"} | set(PRO.OUTFITS3); HATS = set(KX.HATS) | {"fedora", "cap", "none"}
    HAIR = set(PRO.HAIR3) | {"slick", "short", "bun", "long", "curly", "bald", "none"}
    from . import work as WK
    ALLPOSE = set(POSES) | set(PRO.ACTIONS) | {"walk", "side_view", "rear_view"} | set(WK.RECIPES) | set(WK.ALIASES)
    for cid, look in cast.items():
        o = look.get("outfit")
        if o and o not in OUT: E.append(f"cast '{cid}': unknown outfit '{o}'")
        if look.get("hat") not in (None, True, False) and look["hat"] not in HATS: E.append(f"cast '{cid}': unknown hat '{look['hat']}'")
        if look.get("hair") and look["hair"] not in HAIR: E.append(f"cast '{cid}': unknown hair '{look['hair']}'")
        if look.get("build") and look["build"] not in PRO.BUILDS and look["build"] not in PRO.AGES: E.append(f"cast '{cid}': unknown build '{look['build']}'")
        if look.get("role") and look["role"] not in KX.ROLES and look["role"] not in KX.R2.ROLES2 and look["role"] not in KX.ROLE_AR and look["role"] not in KX.ROLE_AR2_: E.append(f"cast '{cid}': unknown role '{look['role']}'")
        if look.get("skin") and look["skin"] not in SKINS and not re.fullmatch(r"#[0-9a-fA-F]{6}", str(look["skin"])): E.append(f"cast '{cid}': bad skin '{look['skin']}'")
        if look.get("item") and look["item"] not in KX.ITEMS and look["item"] not in ("cane", "phone"): Wn.append(f"cast '{cid}': item '{look['item']}' not in the item catalogue")
        if o in PRO.OUTFITS3 and look.get("build") in ("toddler", "kid") and o in ("tuxedo", "overcoat", "redcoat"): Wn.append(f"cast '{cid}': outfit '{o}' on a small build looks wrong - use a child-size outfit")
        for ck in ("color", "hair_col", "hat_col"):
            if ck in look and not re.fullmatch(r"#[0-9a-fA-F]{6}", str(look[ck])): E.append(f"cast '{cid}': {ck} '{look[ck]}' is not a #RRGGBB colour")
    for w in CT.check(story): Wn.append(w)
    try:
        from . import context as CX   # PRO 3.2: scene-logic checks (advisory)
        for _f in CX.check_story(story, timing):
            if _f["confidence"] >= .5: Wn.append("[context] " + CX.fmt(_f))   # low-confidence findings are only listed by `engine context --all`
    except Exception as _e: Wn.append(f"context check skipped: {_e}")

    def chk_x(i, what, x, s=None):
        if _numeric(x) and not (-250 <= x <= 2170): Wn.append(f"shot {i}: {what} x={x} is outside the frame")

    for i, sh in enumerate(shots):
        k = sh.get("kind", "scene"); pre = f"shot {i}"
        if k not in KINDS: E.append(f"{pre}: unknown kind '{k}'")
        if sh.get("set") and sh["set"] not in SETS: E.append(f"{pre}: unknown set '{sh['set']}'")
        if sh.get("angle") and sh["angle"] not in cine.ANGLES and sh["angle"] not in cine.ALIAS: E.append(f"{pre}: unknown camera angle '{sh['angle']}'")
        cm = (sh.get("cam") or {}).get("move")
        if cm and cm not in cine.MOVES and cm not in ("push", "pull", "pan_left", "pan_right", "rise", "fall", "drift", "handheld", "dolly_zoom", "shake"): E.append(f"{pre}: unknown camera move '{cm}'")
        if sh.get("lighting") and sh["lighting"] not in cine.LIGHTING: E.append(f"{pre}: unknown lighting '{sh['lighting']}'")
        s = sh.get("s")
        if s is not None:
            if not (isinstance(s, list) and len(s) in (1, 2) and all(isinstance(q, int) for q in s)): E.append(f"{pre}: 's' must be [a] or [a,b] integers")
            elif nunits is not None and (max(s) >= nunits or min(s) < 0): E.append(f"{pre}: 's' {s} is outside the {nunits} timing units")
            elif len(s) == 2 and s[1] < s[0]: E.append(f"{pre}: 's' range is reversed {s}")
        ids = set(); pids = set()
        for a in sh.get("actors", []):
            aid = a.get("id"); ids.add(aid)
            if aid not in cast: E.append(f"{pre}: actor '{aid}' is not in the cast (wrong id)")
            if a.get("pose") and a["pose"] not in ALLPOSE: E.append(f"{pre}: actor '{aid}' pose '{a['pose']}' is not supported")
            if a.get("emotion") and a["emotion"] not in EMOTIONS: E.append(f"{pre}: actor '{aid}' emotion '{a['emotion']}' is not supported")
            if a.get("s") is not None and not (_numeric(a["s"]) and .2 <= a["s"] <= 3.5): E.append(f"{pre}: actor '{aid}' size {a['s']} is out of range .2-3.5")
            chk_x(i, f"actor '{aid}'", a.get("x"))
        if len(ids) < len(sh.get("actors", [])): E.append(f"{pre}: duplicate actor ids")
        for lst in ("props", "decor", "moving"):
            for p in sh.get(lst, []):
                if lst == "moving" and any(q in p for q in ("x0", "x1")): E.append(f"{pre}: moving icons use 'from' / 'to' (not x0/x1)")
                if p.get("icon") not in ICONS: E.append(f"{pre}: {lst} icon '{p.get('icon')}' does not exist")
                if "s" in p and not (_numeric(p["s"]) and 0 < p["s"] <= 8): E.append(f"{pre}: {lst} '{p.get('id', p.get('icon'))}' size {p['s']} is out of range")
                if lst == "props":
                    if p.get("id") in pids: E.append(f"{pre}: duplicate prop id '{p.get('id')}'")
                    pids.add(p.get("id"))
                    if p.get("layer", "front") not in ("front", "back", "far"): E.append(f"{pre}: prop '{p.get('id')}' layer must be front|back")
                chk_x(i, f"{lst} '{p.get('id', p.get('icon'))}'", p.get("x"))
        if k == "icon" and "icon" in sh and sh.get("icon") not in ICONS: E.append(f"{pre}: icon '{sh.get('icon')}' does not exist")
        if k == "icon":
            for _ic in sh.get("icons", []):
                if _ic.get("name") not in ICONS: E.append(f"{pre}: icon '{_ic.get('name')}' does not exist")
        if k == "stage":
            last_t = -1
            for e in sh.get("events", []):
                d = e.get("do")
                if d not in STAGE_DO: E.append(f"{pre}: event do '{d}' is unknown"); continue
                for key in ("who", "to", "with"):
                    if key == "to" and d != "give": continue
                    if key in e and e[key] not in ids: E.append(f"{pre}: event '{d}' {key}='{e[key]}' is not an actor of this shot")
                if "prop" in e and e["prop"] not in pids and d not in ("fx",): E.append(f"{pre}: event '{d}' prop='{e['prop']}' is not a prop of this shot")
                if d in ("pick", "walk_to", "run_to", "sit", "lie", "enter", "exit", "drive", "give", "handshake", "hug", "phone", "type", "push", "carry", "open", "outfit", "look", "pose", "emotion") and d not in ("open",) and "who" not in e and d != "close": E.append(f"{pre}: event '{d}' needs 'who'")
                if d == "pose" and e.get("pose") not in ALLPOSE: E.append(f"{pre}: event pose '{e.get('pose')}' is not supported")
                if d == "emotion" and e.get("emotion") not in EMOTIONS: E.append(f"{pre}: event emotion '{e.get('emotion')}' is not supported")
                if d == "fx" and e.get("name") not in fx_pro.NAMES: E.append(f"{pre}: fx '{e.get('name')}' does not exist")
                if d == "sfx" and e.get("name") not in SFX: E.append(f"{pre}: sfx '{e.get('name')}' does not exist")
                if d == "outfit":
                    o = e.get("outfit")
                    if o and o not in OUT: E.append(f"{pre}: outfit '{o}' does not exist")
                    if any(q in e for q in CT.IDENTITY): E.append(f"{pre}: outfit event may not change identity keys")
                for key in ("x", "to"):
                    if _numeric(e.get(key)) and not (-250 <= e[key] <= 2170) and d != "drive": Wn.append(f"{pre}: event '{d}' {key}={e[key]} is outside the frame")
                at = e.get("at"); 
                if _numeric(at) and at < 0: E.append(f"{pre}: event '{d}' at={at} is before the shot starts")
        for e in sh.get("fx", []):
            if e.get("name") not in fx_pro.NAMES: E.append(f"{pre}: fx '{e.get('name')}' does not exist")
        if sh.get("dof") not in (None, True, False) and not isinstance(sh.get("dof"), dict): E.append(f"{pre}: dof must be true/false or an object")
    return E, Wn


STAGE_DO = {"walk_to", "run_to", "pose", "emotion", "look", "outfit", "pick", "drop", "give", "carry", "open", "close", "enter", "exit", "sit", "stand", "lie", "get_up", "drive", "handshake", "hug", "phone", "type", "push", "fx", "shake", "flash", "sfx"}


def validate_project(P):
    story = json.load(open(os.path.join(P, "story.json"), encoding="utf-8")); tp = os.path.join(P, "timing.json")
    timing = json.load(open(tp, encoding="utf-8")) if os.path.exists(tp) else None
    E, W = validate(story, timing)
    for w in W: print("WARNING:", w)
    for e in E: print("ERROR:  ", e)
    print(f"validate: {len(story.get('shots', []))} shots, {len(E)} errors, {len(W)} warnings"); return 1 if E else 0


# ------------------------------------------------------------------------------------------------ edit session
def _load(P): return json.load(open(os.path.join(P, "story.json"), encoding="utf-8"))
def _save(P, st): json.dump(st, open(os.path.join(P, "story.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def _val(v):
    try: return json.loads(v)
    except Exception: return v


def apply_edit(P, i, kv):
    st = _load(P); sh = st["shots"][i]; hist_p = os.path.join(P, "edits.json"); hist = json.load(open(hist_p)) if os.path.exists(hist_p) else []
    before = copy.deepcopy(sh)
    for kvp in kv:
        k, v = kvp.split("=", 1); v = _val(v)
        if k in ("x", "s", "emotion", "pose", "face") and sh.get("actors"): sh["actors"][int(os.environ.get("EDIT_ACTOR", 0))][k] = v
        elif k in ("outfit", "color", "hat", "item", "hair", "build"):
            who = sh["actors"][int(os.environ.get("EDIT_ACTOR", 0))]["id"]
            if k in ("hair", "build"): raise SystemExit("hair/build are identity: edit the cast entry, not one shot (continuity)")
            sh.setdefault("wardrobe", {}).setdefault(who, {})[k] = v
        elif k in ("background", "set"): sh["set"] = v
        elif k in ("camera", "cam"): sh["cam"] = {"move": v} if isinstance(v, str) else v
        elif k == "angle": sh["angle"] = v
        elif k in ("duration", "timing", "s_units"): sh["s"] = v if isinstance(v, list) else [int(v)]
        elif k == "props": sh["props"] = v
        else: sh[k] = v
    hist.append(dict(time=time.strftime("%Y-%m-%d %H:%M:%S"), shot=i, before=before, after=copy.deepcopy(sh))); _save(P, st); json.dump(hist, open(hist_p, "w"), ensure_ascii=False, indent=1)
    E, W = validate(st, json.load(open(os.path.join(P, "timing.json"))) if os.path.exists(os.path.join(P, "timing.json")) else None)
    for e in E: print("ERROR:", e)
    seg = os.path.join(P, "work", "segs_9x16" if "9" in str(st.get("aspect", "")) else "segs", f"{i:04d}")
    for ext in (".mp4", ".mp4.ok", ".ok"):
        try: os.remove(seg + ext)
        except OSError: pass
    print(f"edited shot {i} ({len(kv)} change(s)); cached render of that shot removed - only it will be re-rendered"); return len(E)


def undo(P):
    hp = os.path.join(P, "edits.json"); hist = json.load(open(hp)) if os.path.exists(hp) else []
    if not hist: print("nothing to undo"); return
    last = hist.pop(); st = _load(P); st["shots"][last["shot"]] = last["before"]; _save(P, st); json.dump(hist, open(hp, "w"), ensure_ascii=False, indent=1); print(f"restored shot {last['shot']} to its state before the edit of {last['time']}")


def history(P):
    hp = os.path.join(P, "edits.json"); hist = json.load(open(hp)) if os.path.exists(hp) else []
    for n, h in enumerate(hist): print(n, h["time"], "shot", h["shot"])
    if not hist: print("no edits")
