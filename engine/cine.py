"""PRO 3.0 cinematic camera engine.

Shot keys (any shot kind that has actors):
  "angle":  wide | medium | close_up | extreme_close_up | over_the_shoulder | low_angle | high_angle | top_down | birds_eye | first_person | side_view | rear_view
  "cam": {"move": push|pull|zoom_in|zoom_out|dolly_in|dolly_out|pan_left|pan_right|tilt_up|tilt_down|tracking|follow|shake|handheld|drift|rise|fall|dolly_zoom,
          "who": actor id to follow / frame, "zoom": [a, b], "focus": ...}
  "dof":    {"blur": 9}                background depth-of-field blur (static, cached)       or just true
  "lighting": dramatic | rim | spot | golden | moody | neon | noir | day_soft
  "focus_on": {"icon": ..}         is covered by marks / props (arrows, ring) already
Everything is optional: a story without these keys renders exactly as before."""
import os
import math
import skia
from .kit import *

ANGLES = ('wide', 'medium', 'close_up', 'extreme_close_up', 'over_the_shoulder', 'low_angle', 'high_angle', 'top_down', 'birds_eye', 'first_person', 'side_view', 'rear_view')
ALIAS = dict(medium_shot='medium', wide_shot='wide', closeup='close_up', cu='close_up', ecu='extreme_close_up', ots='over_the_shoulder', over_shoulder='over_the_shoulder', low='low_angle', high='high_angle',
             top='top_down', overhead='top_down', bird='birds_eye', birdseye='birds_eye', pov='first_person', first_person_view='first_person', side='side_view', rear='rear_view', back='rear_view')
MOVES = dict(zoom_in='push', zoom_out='pull', dolly_in='dolly_in', dolly_out='dolly_out', tilt_up='rise', tilt_down='fall', shake='shake', tracking='tracking', follow='follow')
LIGHTING = ('dramatic', 'rim', 'spot', 'golden', 'moody', 'neon', 'noir', 'day_soft')


def norm_angle(a): a = ALIAS.get(a, a); return a if a in ANGLES else None


def pick(shot, who=None):
    """The actor a framing is about (cam.who > shot.who > first actor)."""
    w = who or shot.cam.get("who") or shot.spec.get("who")
    a = shot.actor(w) if w else (shot.actors[0] if shot.actors else None)
    return a


def head_xy(a, t=None):
    x = a.pos_at(t) if (t is not None and hasattr(a, "pos_at")) else a.x
    return x, a.y + HEAD_CY * a.s


HEADROOM = .12   # framed people keep at least this share of the frame height free above the head (hair included)
HAIR = 28         # hair / hats reach this far above the head circle (design px at s=1)


def headroom(shot, ang, z, fy, t):
    """Shift the frame down when a framed actor's head would touch or leave the top edge (medium, side, rear, OTS...)."""
    if ang not in ("medium", "side_view", "rear_view", "over_the_shoulder", "high_angle") or not shot.actors: return fy
    half = H / 2 / max(z, .05); top = fy - half
    heads = [q.y + (HEAD_CY - HEAD_R - HAIR) * q.s for q in shot.actors if getattr(q, "s", 1) > 0]
    if not heads: return fy
    need = min(heads) - HEADROOM * 2 * half      # the frame top must be at or above this
    return fy - (top - need) if top > need else fy


_IB = {}


def icon_bounds(icon, opts=None):
    """(x0, y0, x1, y1) of an icon drawn at s=1 around (0, 0), measured from its pixels once and cached."""
    if icon in _IB: return _IB[icon]
    b = None
    try:
        import numpy as np
        from .props import ICONS
        N = 1600; surf = skia.Surface(N, N); cv = surf.getCanvas(); cv.clear(skia.ColorTRANSPARENT); cv.translate(N / 2, N / 2)
        ICONS[icon](cv, 0.0, dict(opts or {})); a = surf.makeImageSnapshot().toarray()[:, :, 3]
        ys, xs = np.nonzero(a > 8)
        if len(xs): b = (float(xs.min() - N / 2), float(ys.min() - N / 2), float(xs.max() - N / 2), float(ys.max() - N / 2))
    except Exception:
        b = None
    _IB[icon] = b or (-140, -130, 140, 130); return _IB[icon]


# how much of the frame height a prop fills when an angle frames a prop (shots with no actors)
PROP_FILL = dict(wide=.0, medium=.55, close_up=.9, extreme_close_up=1.15, low_angle=.6, high_angle=.5, side_view=.6, rear_view=.6, over_the_shoulder=.6, first_person=.6, birds_eye=.0)


def prop_subject(shot, t):
    """(x, y_center, height) of the prop an angle should frame when the shot has no actors: cam.who / spec.focus naming a
    prop id, else the biggest prop of the shot. None when there is no prop."""
    props = getattr(shot, "props", None)
    if not props or not isinstance(props, dict): return None
    want = shot.cam.get("who") or shot.spec.get("focus")
    p = props.get(want) if want else None
    if p is None:
        p = max(props.values(), key=lambda q: (q.get("layer") != "far", abs(q.get("s", .6)) * (icon_bounds(q["icon"])[3] - icon_bounds(q["icon"])[1])))
    def box(q):
        st = shot.prop_state(q["id"], t) if hasattr(shot, "prop_state") else dict(x=q["x"], y=q["y"])
        s = abs(q.get("s", .6)); x0, y0, x1, y1 = icon_bounds(q["icon"], q.get("opts")); sx = s * q.get("sx", 1.0)
        return [st["x"] + x0 * sx, st["y"] + y0 * s, st["x"] + x1 * sx, st["y"] + y1 * s]
    b = box(p); vw = VW if "VW" in globals() else W; sb = list(b)
    h0 = max(b[3] - b[1], (b[2] - b[0]) * H / vw)   # the subject alone
    for q in props.values():   # props drawn over the subject (a lock on the door, a letter on the bed) are part of the shot
        if q is p or q.get("layer") == "far": continue
        o = box(q)
        if o[0] < b[2] and b[0] < o[2] and o[1] < b[3] + 100 and b[1] - 100 < o[3]: b = [min(b[0], o[0]), min(b[1], o[1]), max(b[2], o[2]), max(b[3], o[3])]
    h = min(max(b[3] - b[1], (b[2] - b[0]) * H / vw), h0 * 1.25)   # props over the subject may widen the shot, but it stays a close-up
    fh, fw = h, h * vw / H   # frame size in world units at this framing (before the fill margin)

    def slide(lo, hi, size, want):   # frame centre nearest `want` that still shows the subject span lo..hi whole
        a, b_ = hi - size / 2, lo + size / 2
        return (lo + hi) / 2 if a > b_ else min(max(want, a), b_)
    return slide(sb[0], sb[2], fw, (b[0] + b[2]) / 2), slide(sb[1], sb[3], fh, (b[1] + b[3]) / 2), h


def angle_camera(shot, ang, u, zk=1.0, dx=0.0, dy=0.0, drot=0.0):
    """Framing for a named angle. zk/dx/dy/drot: a simple camera move (push, pan, drift...) layered on top of it."""
    z, fx, fy, rot, pp = _angle_camera(shot, ang, u)
    z *= zk; fx += dx / max(z, .05); fy += dy / max(z, .05); rot += drot
    fy = headroom(shot, ang, z, fy, shot.t0 + u * (shot.t1 - shot.t0))
    from .kit import NARROW
    if NARROW and getattr(shot, 'vz', 1) and z > 1.2 * shot.vz: z = shot.vz * (1 + (z / shot.vz - 1) * .5)   # a phone frame is already tight: halve the push-in
    return z, fx, fy, rot, pp


def _angle_camera(shot, ang, u):
    """-> (zoom, fx, fy, rot, persp) for a named angle; persp is a small perspective term (+ = looking down, - = looking up)."""
    t = shot.t0 + u * (shot.t1 - shot.t0); e = ease(u); vz = shot.vz
    a = pick(shot); n = len(shot.actors)
    if not a:
        ps = prop_subject(shot, t); fill = PROP_FILL.get(ang, 0)
        if ps and fill:
            px, py, ph = ps; zz = max(1.0, min(4.5, fill * H / max(ph, 1))) * (1 + .05 * e)
            return zz * vz, px, py, 0, 0
        return 1.0 * vz, 960, 545, 0, 0
    hx, hy = head_xy(a, t); mx = sum(q.pos_at(t) if hasattr(q, "pos_at") else q.x for q in shot.actors) / n
    body_y = a.y - 200 * a.s
    if ang == "wide": return (1.0 + .05 * e) * vz, mx if n > 1 else 960, 545, 0, 0
    if ang == "medium":
        z = (1.55 + .06 * e) * vz; cx = mx if n > 1 else hx
        xs = [q.pos_at(t) if hasattr(q, "pos_at") else q.x for q in shot.actors]
        props = getattr(shot, "props", None)
        if isinstance(props, dict):   # front props near the actors (what they point at, hold out, look at) stay in the frame
            for p in props.values():
                if p.get("layer", "front") not in ("back", "far") and abs(p["x"] - cx) < 900: xs.append(p["x"])
        if len(xs) > 1:
            lo, hi = min(xs) - 220, max(xs) + 220; vw = VW if "VW" in globals() else W
            z = max(min(z, vw / (hi - lo)), 1.0 * vz); cx = (lo + hi) / 2
        return z, cx, body_y - 40, 0, 0
    if ang == "close_up": return (2.35 + .1 * e) * vz, hx, hy + 30, 0, 0
    if ang == "extreme_close_up": return (4.0 + .2 * e) * vz, hx + 8 * (a.face if hasattr(a, "face") else 0), hy + 18, 0, 0
    if ang == "low_angle": return (1.45 + .05 * e) * vz, mx if n > 1 else hx, a.y - 120 * a.s, -1.2, -.00032
    if ang == "high_angle": return (1.2 + .04 * e) * vz, mx if n > 1 else hx, a.y - 300 * a.s, 1.0, .00034
    if ang == "birds_eye": return (.95 + .05 * e) * vz, mx if n > 1 else 960, 600, 0, .00036
    if ang == "side_view": return (1.4 + .04 * e) * vz, hx, body_y, 0, 0
    if ang == "rear_view": return (1.4 + .04 * e) * vz, hx, body_y, 0, 0
    if ang == "over_the_shoulder":
        b = shot.actors[1] if n > 1 and a is shot.actors[0] else (shot.actors[0] if n > 1 else a)
        bx, by = head_xy(b, t); return (1.75 + .05 * e) * vz, bx + (140 if bx < hx else -140), by + 60, 0, 0
    if ang == "first_person":
        b = shot.actors[1] if n > 1 and a is shot.actors[0] else (shot.actors[0] if n > 1 else a)
        bx, by = head_xy(b, t); return (1.3 + .08 * e) * vz, bx, by + 120 + 5 * math.sin(t * 2.1), 1.2 * math.sin(t * 1.7), 0
    return 1.0 * vz, 960, 545, 0, 0


def foreground(shot, c, t):
    """Screen-space layer (design units, 0..VW x 0..H) for angles that need something in front of the lens."""
    ang = getattr(shot, "angle", None)
    if ang == "over_the_shoulder":
        a = pick(shot); look = shot.cast[a.d["id"]] if a else {}
        sx = 0 if (a is None or a.x < 960) else VW; flip = 1 if sx == 0 else -1
        c.save(); c.translate(sx + flip * 110, H + 120); c.scale(3.1 * flip, 3.1); c.saveLayer(None, skia.Paint(Alpha=255))
        draw_char(c, 0, 0, 1.0, make_look(dict(look, hat=look.get("hat"))), face=0, eyes="dot", mouth="smile", rear=True, light=-1)
        c.restore(); c.restore()
    elif ang == "first_person":
        a = pick(shot); look = make_look(shot.cast[a.d["id"]]) if a else make_look({})
        sway = 6 * math.sin(t * 2.3)
        for side in (-1, 1):
            hx = VW / 2 + side * 150 + sway; hy = H - 90 + 4 * math.sin(t * 3 + side)
            p = skia.Path(); p.moveTo(hx + side * 90, H + 40); p.quadTo(hx + side * 60, hy + 80, hx, hy); c.drawPath(p, ink(70, look["suit"])); c.drawPath(p, ink(60, look["suit"]))
            circ(c, hx, hy, 34, look["skin"], 6); c.drawOval(skia.Rect(hx - 16, hy - 6, hx + 16, hy + 22), fp(look["skin_d"], 120))
    if getattr(shot, "dof_on", False) and ang in ("first_person",): pass


# ------------------------------------------------------------------ top-down plan view
def top_figure(c, x, y, s, look, face=0.0, t=0.0, walk=False):
    """A person seen from above: shoulders, two hands, head with hair."""
    look = make_look(look); lw = max(5, 4.0 / s)
    c.save(); c.translate(x, y); c.scale(s, s); c.rotate(face * 30)
    c.drawOval(skia.Rect(-70, 10, 70, 70), fp((0, 0, 0), 70, blur=6))
    sw = 18 * math.sin(t * 11) if walk else 0
    for sx in (-1, 1): oval(c, sx * 88 - 20, -8 + sx * sw, sx * 88 + 20, 52 + sx * sw, look["suit"], lw)
    oval(c, -78, -20, 78, 42, look["suit"], lw); oval(c, -56, -14, 56, 12, look["suit_d"], 0)
    for sx in (-1, 1): circ(c, sx * 96, 58 + sx * sw, 13, look["skin"], lw * .7)
    circ(c, 0, -2, 56, look["skin"], lw); hair = look.get("hair", "short")
    if hair != "bald": c.drawOval(skia.Rect(-56, -58, 56, 26), fp(look["hair_col"])); c.drawOval(skia.Rect(-56, -58, 56, 26), ink(lw * .6))
    if look.get("hat"): c.drawOval(skia.Rect(-60, -62, 60, 40), fp(look.get("hat_col", "#2E2E38"))); c.drawOval(skia.Rect(-60, -62, 60, 40), ink(lw)); circ(c, 0, -10, 24, shade(look.get("hat_col", "#2E2E38"), 1.2), lw * .6)
    c.restore()


def floor_plan(c, shot):
    from .scenes_pro import INDOOR
    col = dict(office="#C9B79A", home="#C9B79A", bank="#D8D0C0", mall="#D8D0C8", street="#6A6E7A", park="#6CBF6A", snow="#EEF4FA", desert="#E6C890").get(shot.setname, "#B9B6AE")
    c.drawRect(skia.Rect(-900, -700, W + 900, H + 700), fp(col))
    for i in range(-6, 22): c.drawLine(i * 140, -700, i * 140, H + 700, ink(3, shade(col, .86))); c.drawLine(-900, i * 140 - 200, W + 900, i * 140 - 200, ink(3, shade(col, .86)))


def world_topdown(shot, c, t):
    floor_plan(c, shot); n = len(shot.actors)
    for d in shot.spec.get("decor", []): c.save(); c.translate(d.get("x", 960), d.get("py", 300 + 120 * (hash(d["icon"]) % 5))); c.scale(d.get("s", .5) * .8, d.get("s", .5) * .8); ICONS_[d["icon"]](c, t, d.get("opts", {})); c.restore()
    for i, a in enumerate(sorted(shot.actors, key=lambda a: a.d.get("py", 0))):
        px = a.pos_at(t) if hasattr(a, "pos_at") else a.x; py = a.d.get("py", 540 + (i - (n - 1) / 2) * 190)
        top_figure(c, px, py, 1.9, shot.cast[a.d["id"]], face=a.face, t=t, walk=bool(a.walk or a.enter))
    for p in shot.spec.get("props", []):
        draw_prop_(c, p["icon"], shot.vmap(p.get("x", 1500)), p.get("py", 540), p.get("s", .6), t)


# ------------------------------------------------------------------ depth of field + lighting
def blur_image(img, sigma, w, h):
    s = skia.Surface(w, h); cc = s.getCanvas(); p = skia.Paint(); p.setImageFilter(skia.ImageFilters.Blur(sigma, sigma)); cc.drawImage(img, 0, 0, skia.SamplingOptions(skia.FilterMode.kLinear), p)
    return s.makeImageSnapshot()


def lighting_info(shot, info, name):
    """-> (ambient, extra lights, grade) for a named cinematic lighting style (applied by Shot.prepare)."""
    A = shot.actors; lights = []
    if name == "dramatic": amb = "#2E3560"; lights = [("pool", a.x, a.y - 300 * a.s, 420 * a.s, 1.0) for a in A]
    elif name == "rim": amb = "#4A5290"; lights = [("pool", a.x + 140, a.y - 320 * a.s, 360 * a.s, .9) for a in A]
    elif name == "spot": amb = "#1A1E3A"; lights = [("pool", a.x, a.y - 330 * a.s, 300 * a.s, 1.3) for a in A[:1]]
    elif name == "golden": amb = "#E8B070"; lights = []
    elif name == "moody": amb = "#4A4A66"; lights = [("pool", a.x, a.y - 280 * a.s, 340 * a.s, .7) for a in A]
    elif name == "neon": amb = "#4A2A7A"; lights = [("pool", a.x - 160, a.y - 320 * a.s, 300 * a.s, .9) for a in A] + [("pool", a.x + 220, a.y - 260 * a.s, 260 * a.s, .7) for a in A[:1]]
    elif name == "noir": amb = "#30343C"; lights = [("pool", a.x, a.y - 340 * a.s, 280 * a.s, 1.1) for a in A]
    else: amb = "#F4EFE8"; lights = []
    return amb, lights


from .props import ICONS as ICONS_, draw_prop as draw_prop_  # noqa: E402


CINE_MOVES = ('follow', 'tracking', 'dolly_in', 'dolly_out', 'shake')


def move(shot, mv, u):
    """Moves that need to know where the actors are. -> (zoom, fx, fy, rot)."""
    t = shot.t0 + u * (shot.t1 - shot.t0); e = ease(u); vz = shot.vz; a = pick(shot); n = len(shot.actors)
    ax = a.pos_at(t) if hasattr(a, "pos_at") else a.x; mx = sum(q.pos_at(t) for q in shot.actors) / n; by = a.y - 260 * a.s
    if mv == "follow": return 1.4 * vz, ax + (60 if getattr(a, "face", 0) < 0 else -60) * 0, by, 0
    if mv == "tracking": return 1.18 * vz, mx + 80 * math.sin(u * 1.2), 560, 0
    if mv == "dolly_in": return lerp(1.0, 1.5, e) * vz, lerp(960, ax, e), lerp(545, by, e), 0
    if mv == "dolly_out": return lerp(1.55, 1.0, e) * vz, lerp(ax, 960, e), lerp(by, 545, e), 0
    if mv == "shake": return 1.1 * vz, 960 + 16 * math.sin(t * 38) + 9 * math.sin(t * 13), 545 + 14 * math.cos(t * 41), 1.0 * math.sin(t * 29)
    return 1.0 * vz, 960, 545, 0


# ------------------------------------------------------------------ 4.28: a foreground element when a room repeats
FG_LIVE = os.environ.get("TS_FG", "1") != "0"
FG_INDOOR = ("home", "office", "bedroom", "living_room", "kitchen", "hospital", "classroom", "lab", "newsroom", "bank", "court", "police_station", "hall", "cafe", "library")


def repeat_run(shot):
    """How many shots in a row (before this one) used the same set: 0 for the first, 1 for the second ..."""
    shots = getattr(shot.tl, "shots", None); k = shot.sh.get("k")
    if not shots or not isinstance(k, int): return 0
    n = 0; me = shot.spec.get("set")
    for j in range(k - 1, -1, -1):
        if shots[j]["spec"].get("set") == me and shots[j]["spec"].get("kind", "wide") in ("stage", "wide", "dialogue", "walk"): n += 1
        else: break
    return n


def fg_element(shot, c, t):
    """A dark, out-of-focus shape at one edge of the frame (a plant, a curtain or a door frame) for the 2nd, 3rd ... shot
    in the same room, alternating sides, so the cut feels like a new angle. "fg": false on the shot / story turns it off;
    "fg": "plant" | "curtain" | "frame" picks one (and draws it even on the first shot)."""
    o = shot.spec.get("fg", shot.story.get("fg", "auto") if hasattr(shot, "story") else "auto")
    if not FG_LIVE or o is False or shot.card or getattr(shot, "angle", None) in ("over_the_shoulder", "first_person", "birds_eye", "top_down", "pov"): return
    if shot.spec.get("set") not in FG_INDOOR and o == "auto": return
    run = repeat_run(shot)
    if o == "auto" and run == 0: return
    kind = o if o in ("plant", "curtain", "frame") else ("plant", "curtain", "frame")[(run + (_hh(shot.spec.get("set", "")) % 3)) % 3]
    from . import kit as _k; side = -1 if run % 2 else 1; sw = _k.VW if _k.NARROW else _k.W   # read live: the aspect is set after import
    k_in = min(1.0, max(0.0, (t - shot.t0) / .5)); drift = (t - shot.t0) * 7 * -side    # a slow parallax drift
    dark = (10, 9, 14) if getattr(shot, "night", False) else (34, 28, 26)
    edge = sw if side > 0 else 0          # the frame edge the element hangs from
    X = lambda d: edge - side * d + drift # d = distance in from that edge
    c.saveLayer(None, skia.Paint(ImageFilter=skia.ImageFilters.Blur(10, 10), Alpha=int(240 * k_in)))
    if kind == "plant":
        bx, by = X(60), H + 60
        for i in range(8):
            ang = math.radians(-90 - side * (8 + i * 9))       # fans in, toward the middle of the frame
            L = 520 + 90 * ((i * 37) % 3); tx, ty = bx + math.cos(ang) * L, by + math.sin(ang) * L
            nx, ny = -(ty - by) / L * 70, (tx - bx) / L * 70
            p = skia.Path(); p.moveTo(bx, by); p.quadTo((bx + tx) / 2 + nx, (by + ty) / 2 + ny, tx, ty); p.quadTo((bx + tx) / 2 - nx * .3, (by + ty) / 2 - ny * .3, bx, by)
            c.drawPath(p, fp(dark))
    elif kind == "curtain":
        w = 230; xa, xb = sorted((X(-20), X(w)))
        c.drawRect(skia.Rect(xa, -20, xb, H + 20), fp(dark))
        for i in range(4): xx = X(30 + i * 52); c.drawRect(skia.Rect(xx - 7, -20, xx + 7, H + 20), fp((0, 0, 0), 120))
    else:
        w = 140; xa, xb = sorted((X(-20), X(w))); c.drawRect(skia.Rect(xa, -20, xb, H + 20), fp(dark))
        xx = X(w - 26); c.drawRect(skia.Rect(xx - 10, -20, xx + 10, H + 20), fp((60, 50, 44) if not getattr(shot, "night", False) else (26, 22, 30)))
    c.restore()


def _hh(s):
    import zlib
    return zlib.crc32(str(s).encode("utf-8")) & 0xFFFF
