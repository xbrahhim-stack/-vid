"""PRO 3.0 cinematic camera engine.

Shot keys (any shot kind that has actors):
  "angle":  wide | medium | close_up | extreme_close_up | over_the_shoulder | low_angle | high_angle | top_down | birds_eye | first_person | side_view | rear_view
  "cam": {"move": push|pull|zoom_in|zoom_out|dolly_in|dolly_out|pan_left|pan_right|tilt_up|tilt_down|tracking|follow|shake|handheld|drift|rise|fall|dolly_zoom,
          "who": actor id to follow / frame, "zoom": [a, b], "focus": ...}
  "dof":    {"blur": 9}                background depth-of-field blur (static, cached)       or just true
  "lighting": dramatic | rim | spot | golden | moody | neon | noir | day_soft
  "focus_on": {"icon": ..}         is covered by marks / props (arrows, ring) already
Everything is optional: a story without these keys renders exactly as before."""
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


def angle_camera(shot, ang, u):
    z, fx, fy, rot, pp = _angle_camera(shot, ang, u)
    from .kit import NARROW
    if NARROW and getattr(shot, 'vz', 1) and z > 1.2 * shot.vz: z = shot.vz * (1 + (z / shot.vz - 1) * .5)   # a phone frame is already tight: halve the push-in
    return z, fx, fy, rot, pp


def _angle_camera(shot, ang, u):
    """-> (zoom, fx, fy, rot, persp) for a named angle; persp is a small perspective term (+ = looking down, - = looking up)."""
    t = shot.t0 + u * (shot.t1 - shot.t0); e = ease(u); vz = shot.vz
    a = pick(shot); n = len(shot.actors)
    if not a: return 1.0 * vz, 960, 545, 0, 0
    hx, hy = head_xy(a, t); mx = sum(q.pos_at(t) if hasattr(q, "pos_at") else q.x for q in shot.actors) / n
    body_y = a.y - 200 * a.s
    if ang == "wide": return (1.0 + .05 * e) * vz, mx if n > 1 else 960, 545, 0, 0
    if ang == "medium": return (1.55 + .06 * e) * vz, mx if n > 1 else hx, body_y - 40, 0, 0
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
