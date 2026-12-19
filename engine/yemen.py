"""PRO 4.26: Yemen kit, made for the story of Abdulmalik al-Houthi but general. Hooked from syria2.setup / draw_pre / draw_post
and from Shot.screen (chapters, timeline ribbon, fact stamps).

Roles (look keys from kit_yemen: jambiya, jacket_over, maawaz, hat "shal"):
  abdulmalik, hussein_houthi, saleh, hadi, houthi_fighter, houthi_fighter_b, yemeni_man, yemeni_man_b, yemeni_elder,
  yemeni_soldier, un_expert, imam_1962, republican_officer, yemeni_woman
Factions (epic): houthi (a plain green-and-white banner, no slogan), government (Yemen flag), stc (South Yemen flag), saleh.
Map: story "provinces": {"country": "Yemen", ...} (21 governorates, syria2.gov_data); cities Saada, Amran, Hodeidah, Dhamar,
Taiz, Marib, Ibb, Hajjah, Mukalla, Marran, Dammaj, Bayda (plus Sanaa, Aden)."""
from .kit import make_look

YEMEN_ROLES = dict(
    abdulmalik=dict(outfit="thobe", color="#ECE6D6", jacket_over="#2C2E34", jambiya=True, hat="shal", hat_col="#EFE9DA", hat_band="#5E6A4E",
                    beard="full", hair_col="#141210", skin="tan", build="average"),
    hussein_houthi=dict(outfit="thobe", color="#EEE9DC", jacket_over="#4A4238", jambiya=True, hat="turban", hat_col="#F2EEE2",
                        beard="full", hair_col="#2A2622", skin="tan", build="average"),
    saleh=dict(outfit="suit", color="#2A2C34", tie="#6A1E24", hair="short", hair_col="#1E1A16", moustache=True, skin="tan", build="heavy"),
    hadi=dict(outfit="suit", color="#3A3E48", tie="#2A4A6A", hair="short", hair_col="#8C8A84", moustache=True, skin="tan", build="heavy"),
    houthi_fighter=dict(outfit="jacket", color="#5E5A44", maawaz="#4E5866", jambiya=True, hat="shal", hat_col="#D8CFB4", hat_band="#6A3A2A",
                        beard="stubble", hair_col="#1A1412", skin="tan", item="rifle", build="slim"),
    houthi_fighter_b=dict(outfit="camo", color="#6A6A4A", jambiya=True, hat="shal", hat_col="#4E5A3E", hat_band="#2A2A22",
                          beard="full", hair_col="#1A1412", skin="tan", item="rifle", build="slim"),
    yemeni_man=dict(outfit="thobe", color="#E8E2D2", jacket_over="#4A4E58", jambiya=True, hat="shal", hat_col="#E4DCC6", hat_band="#7A2E2A",
                    moustache=True, hair_col="#1E1A16", skin="tan"),
    yemeni_man_b=dict(outfit="tshirt", color="#7A8A9A", shirt="#9AAABA", maawaz="#5A4A3A", jambiya=True, hat="shal", hat_col="#C8B88A",
                      beard="stubble", hair_col="#1E1A16", skin="tan"),
    yemeni_elder=dict(outfit="thobe", color="#E6DFCC", jacket_over="#5A4E40", jambiya=True, hat="shal", hat_col="#F4F0E4", hat_band="#3A5A3A",
                      beard="full", hair_col="#D8D4CC", skin="tan"),
    yemeni_soldier=dict(outfit="camo", color="#7A6E4E", hat="helmet", hat_col="#6A6248", moustache=True, skin="tan", item="rifle"),
    un_expert=dict(outfit="suit", color="#3A4A5E", tie="#4A90C8", hair="short", hair_col="#6A5A48", glasses=True, skin="fair", item="clipboard"),
    imam_1962=dict(outfit="robe", color="#EDE6D2", bisht="#3A3226", trim="#C9A23A", hat="turban", hat_col="#FFFFFF", beard="full",
                   hair_col="#3A3430", skin="tan", build="heavy"),
    republican_officer=dict(outfit="uniform", color="#7A7250", hat="officer_cap", hat_col="#5A5238", moustache=True, skin="tan"),
    yemeni_woman=dict(outfit="robe", color="#1C1C22", hat="hood", hat_col="#1C1C22", mask="niqab", skin="tan"))
YEMEN_ROLES_AR = {"عبدالملك الحوثي": "abdulmalik", "عبد الملك الحوثي": "abdulmalik", "الحوثي": "abdulmalik", "حسين الحوثي": "hussein_houthi",
                  "حسين بدر الدين الحوثي": "hussein_houthi", "علي عبدالله صالح": "saleh", "صالح": "saleh", "هادي": "hadi",
                  "عبدربه منصور هادي": "hadi", "مقاتل حوثي": "houthi_fighter", "يمني": "yemeni_man", "مواطن يمني": "yemeni_man",
                  "شيخ يمني": "yemeni_elder", "جندي يمني": "yemeni_soldier", "خبير أممي": "un_expert", "الإمام": "imam_1962",
                  "ضابط جمهوري": "republican_officer", "يمنية": "yemeni_woman"}


def _register_roles():
    from . import kit_extra as KX
    for k, v in YEMEN_ROLES.items(): KX.ROLES[k] = v
    for k, v in YEMEN_ROLES_AR.items(): KX.ROLE_AR.setdefault(k, v)


_register_roles()


# ================================================================== scenes: skylines (Sanaa, Saada, Aden), Change Square, the dialogue hall
import math
import random
import skia
from .kit import (fp, ink, shape, rect, circ, oval, line, label, fit_size, shade, lerp, K, ease, W, H, LW, INK, NARROW, VW,
                  draw_char, text_w)


def _hw(shot):
    from . import epic as EP; return EP._vis_half(shot)


def _fl(shot): return (getattr(shot, "info", None) or {}).get("floor") or 1010


def _mountains(c, x0, x1, y, s, night, ol, col, h=(260, 120), seed=4, n=12):
    r = random.Random(seed); mt = skia.Path(); mt.moveTo(x0, y)
    for i in range(n + 1):
        mt.lineTo(lerp(x0, x1, i / n), y - (h[0] + h[1] * math.sin(i * 1.7 + seed) + r.uniform(-30, 30)) * s)
    mt.lineTo(x1, y); mt.close(); shape(c, mt, shade(col, .45) if night else col, LW * .4 * s, v=ol); return mt


def tower_house(c, x, y, w, floors, s, night, ol, wall='#9A6A44', seed=0, lit=.5):
    """A Sanaa tower house: brown stone, white gypsum bands between floors, white-framed windows, a round qamariya on top."""
    r = random.Random(seed); fh = 64 * s; top = y - floors * fh - 30 * s
    wc = '#2A2420' if night else wall; trim = '#5A5248' if night else '#F6F2EA'
    rect(c, x - w / 2, top, x + w / 2, y, wc, LW * .45 * s, v=ol)
    for f in range(floors):
        yy = y - (f + 1) * fh
        c.drawRect(skia.Rect(x - w / 2, yy - 5 * s, x + w / 2, yy + 3 * s), fp(trim))
        nwin = max(1, int(w / (46 * s)))
        for k in range(nwin):
            wx = x - w / 2 + (k + .5) * w / nwin; ww, wh = 15 * s, 26 * s; wy = yy + fh * .55
            rect(c, wx - ww - 4 * s, wy - wh - 4 * s, wx + ww + 4 * s, wy + 4 * s, trim, 0)
            lit_ = night and r.random() < lit
            rect(c, wx - ww, wy - wh, wx + ww, wy, '#F2C46A' if lit_ else ('#1A1614' if night else '#3A2A22'), 0)
            if f == floors - 1:   # the qamariya: a half-moon of coloured glass over the top windows
                q = skia.Path(); q.addArc(skia.Rect(wx - ww - 2 * s, wy - wh - 18 * s, wx + ww + 2 * s, wy - wh + 14 * s), 180, 180); q.close()
                c.drawPath(q, fp(trim)); q2 = skia.Path(); q2.addArc(skia.Rect(wx - ww + 3 * s, wy - wh - 12 * s, wx + ww - 3 * s, wy - wh + 8 * s), 180, 180); q2.close()
                c.drawPath(q2, fp('#E8B860' if night else '#C84A3A'))
    for k in range(int(w / (16 * s))):   # the crenellated white parapet
        if k % 2 == 0: c.drawRect(skia.Rect(x - w / 2 + k * 16 * s, top - 10 * s, x - w / 2 + (k + 1) * 16 * s, top), fp(trim))
    c.drawRect(skia.Rect(x - w / 2, top, x + w / 2, top + 6 * s), fp(trim))


def _sanaa(c, shot, o, t, y, s, night, ol, x0, x1, hw):
    _mountains(c, x0, x1, y - 60 * s, s, night, ol, '#A88A6A', h=(330, 90), seed=7)                     # Jabal Nuqum behind the old city
    r = random.Random(int(o.get("seed", 3))); x = x0 + 30 * s; i = 0
    walls = ('#9A6A44', '#8A5E3E', '#A47450', '#7E5638')
    while x < x1:   # a back row, then a front row of taller houses
        w = r.uniform(110, 170) * s; tower_house(c, x + w / 2, y - 40 * s, w, r.randint(3, 5), s * .8, night, ol, walls[i % 4], seed=i)
        x += w + r.uniform(4, 14) * s; i += 1
    cx = 960 + float(o.get("dx", 0)); x = x0 + 70 * s
    while x < x1:
        w = r.uniform(130, 190) * s
        if abs(x + w / 2 - cx) > 210 * s or not o.get("gate", True): tower_house(c, x + w / 2, y, w, r.randint(4, 7), s, night, ol, walls[(i + 1) % 4], seed=i + 40)
        x += w + r.uniform(30, 90) * s; i += 1
    if o.get("gate", True):   # Bab al-Yemen: a crenellated gate tower with a pointed arch
        gw = 300 * s; gt = y - 330 * s; wc = '#2A2420' if night else '#B08A5E'; trim = '#5A5248' if night else '#F6F2EA'
        rect(c, cx - gw / 2, gt, cx + gw / 2, y, wc, LW * .5 * s, v=ol)
        for k in range(10): rect(c, cx - gw / 2 + k * gw / 10 + 4 * s, gt - 26 * s, cx - gw / 2 + (k + .6) * gw / 10, gt, wc, LW * .3 * s, v=ol)
        ar = skia.Path(); ar.moveTo(cx - 70 * s, y); ar.lineTo(cx - 70 * s, y - 150 * s); ar.quadTo(cx, y - 260 * s, cx + 70 * s, y - 150 * s); ar.lineTo(cx + 70 * s, y); ar.close()
        shape(c, ar, '#120E0C' if night else '#3A2A20', LW * .45 * s, v=ol); c.drawRect(skia.Rect(cx - gw / 2, gt + 40 * s, cx + gw / 2, gt + 52 * s), fp(trim))
        if o.get("gate_label", True): label(c, "باب اليمن", cx, gt + 110 * s, 34 * s, '#F6F2EA' if not night else '#D8D0C0', align='center', skew=0, stroke=6, stroke_col=(30, 20, 14))


def _saada(c, shot, o, t, y, s, night, ol, x0, x1, hw):
    _mountains(c, x0, x1, y - 20 * s, s, night, ol, '#8A6A50', h=(360, 140), seed=11, n=9)              # the rugged northern mountains
    _mountains(c, x0, x1, y + 10 * s, s, night, ol, '#A07A58', h=(200, 70), seed=5, n=14)
    r = random.Random(17); x = x0 + 60 * s; i = 0
    while x < x1:   # rammed-earth (mud) towers with ribbed courses, few windows
        w = r.uniform(90, 140) * s; h = r.uniform(180, 320) * s; wc = '#2A2420' if night else ('#B88A5A', '#A87A4E', '#C49668')[i % 3]
        p = skia.Path(); p.moveTo(x, y); p.lineTo(x + 8 * s, y - h); p.lineTo(x + w - 8 * s, y - h); p.lineTo(x + w, y); p.close(); shape(c, p, wc, LW * .45 * s, v=ol)
        for k in range(int(h / (34 * s))): c.drawLine(x + 4 * s, y - (k + 1) * 34 * s, x + w - 4 * s, y - (k + 1) * 34 * s, ink(3 * s, shade(wc, .78)))
        for k in range(2): rect(c, x + w * (.3 + .3 * k) - 8 * s, y - h * .7, x + w * (.3 + .3 * k) + 8 * s, y - h * .7 + 20 * s, '#F2C46A' if night and r.random() < .5 else '#2A1E16', 0)
        c.drawRect(skia.Rect(x + 8 * s, y - h, x + w - 8 * s, y - h + 10 * s), fp('#E8E0D0' if not night else '#4A4440'))
        x += w + r.uniform(60, 200) * s; i += 1


def _aden(c, shot, o, t, y, s, night, ol, x0, x1, hw):
    cr = _mountains(c, x0, x1, y - 40 * s, s, night, ol, '#5A4A44', h=(300, 110), seed=23, n=10)        # the dark volcanic crater rim
    wy = y - 20 * s
    rr = random.Random(2); x = x0
    while x < x1:   # low white buildings at the foot of the crater
        w = rr.uniform(70, 120) * s; h = rr.uniform(50, 110) * s
        rect(c, x, wy - h, x + w, wy, '#2A2A30' if night else ('#F2EEE4', '#E6DFD0')[int(x) % 2], LW * .3 * s, v=ol); x += w + 4 * s
    c.drawRect(skia.Rect(x0, wy, x1, y + 240 * s), fp('#0E1A2E' if night else '#3E86B4'))                # the harbour
    for i in range(10): line(c, x0 + i * 160, wy + 30 * s + (i % 3) * 26 * s, x0 + i * 160 + 70, wy + 30 * s + (i % 3) * 26 * s, 3, '#8AC4E0' if not night else '#2A4A6A', 160)
    for k, (dx, L) in enumerate(((-.55, 300), (.4, 220))):   # cargo ships and a gantry crane
        sx = 960 + hw * dx + math.sin(t * .4 + k) * 8; sy = wy + 70 * s; Ls = L * s
        hull = skia.Path(); hull.moveTo(sx - Ls / 2, sy - 34 * s); hull.lineTo(sx + Ls / 2, sy - 34 * s); hull.lineTo(sx + Ls / 2 - 30 * s, sy); hull.lineTo(sx - Ls / 2 + 20 * s, sy); hull.close()
        shape(c, hull, '#2A2E3A' if night else '#B23A32', LW * .4 * s, v=ol)
        for j in range(int(L / 50)): rect(c, sx - Ls / 2 + 20 * s + j * 46 * s, sy - 64 * s, sx - Ls / 2 + 60 * s + j * 46 * s, sy - 34 * s, ('#2E6AA8', '#E8A23A', '#3A8A5A')[j % 3], LW * .25 * s, v=ol)
    gx = 960 + hw * .82; rect(c, gx - 6 * s, wy - 260 * s, gx + 6 * s, wy, '#E8A23A', LW * .3 * s, v=ol); rect(c, gx - 160 * s, wy - 270 * s, gx + 40 * s, wy - 252 * s, '#E8A23A', LW * .3 * s, v=ol)


SKY_YEMEN = {"sanaa": _sanaa, "saada": _saada, "aden": _aden}


def protest_draw(c, shot, o, t):
    """Change Square (2011): rows of blue tarp tents, a long banner, a crowd with raised hands and signs."""
    hw = _hw(shot); fl = _fl(shot); s = float(o.get("s", .62 if NARROW else .8)); x0, x1 = 960 - hw - 80, 960 + hw + 80
    r = random.Random(5)
    for row, (yy, sc) in enumerate(((fl - 260, .7), (fl - 170, .85))):
        x = x0 - r.uniform(0, 80)
        while x < x1:
            tw = 170 * sc; th = 110 * sc; col = ('#3E78B8', '#E8E4D8', '#4E88C4', '#D8A23A')[r.randint(0, 3)]
            tp = skia.Path(); tp.moveTo(x, yy); tp.lineTo(x + tw * .5, yy - th); tp.lineTo(x + tw, yy); tp.close(); shape(c, tp, col, LW * .35, v=INK)
            c.drawLine(x + tw * .5, yy - th, x + tw * .5, yy, ink(2.5, shade(col, .7))); x += tw + r.uniform(10, 40)
    txt = o.get("banner", "ساحة التغيير")
    if txt:
        bw = min(1400, hw * 1.7); by = float(o.get("banner_y", fl - 520 if not NARROW else fl - 640)); sz = fit_size(txt, 64, bw - 60)
        c.drawLine(960 - bw / 2 - 20, by - 50, 960 - bw / 2 - 20, fl - 150, ink(8, '#6A5A44')); c.drawLine(960 + bw / 2 + 20, by - 50, 960 + bw / 2 + 20, fl - 150, ink(8, '#6A5A44'))
        sw = math.sin(t * 2) * 6; bp = skia.Path(); bp.moveTo(960 - bw / 2, by - 50); bp.quadTo(960, by - 40 + sw, 960 + bw / 2, by - 50); bp.lineTo(960 + bw / 2, by + 40)
        bp.quadTo(960, by + 50 + sw, 960 - bw / 2, by + 40); bp.close(); shape(c, bp, '#F6F2EA', LW * .45)
        label(c, txt, 960, by + sz * .35 + sw * .5, sz, '#B8262E', align='center', skew=0)
    n = int(o.get("n", 9 if not NARROW else 6)); roles = ("yemeni_man", "yemeni_man_b", "yemeni_elder", "yemeni_man")
    signs = o.get("signs", ["ارحل", "تغيير", "كرامة"])
    for i in range(n):
        x = 960 + (i - (n - 1) / 2) * (2 * hw * .9 / max(1, n - 1)); y = fl + 40; jump = abs(math.sin(t * 4 + i * 1.3)) * 14 * s
        look = make_look({"role": roles[i % len(roles)]}); up = ('cheer', 'down') if i % 2 else ('down', 'cheer')
        draw_char(c, x, y - jump, s, look, face=r.uniform(-.3, .3), mouth='open', brow=.3, arms=up, clock=t)
        if signs and i % 3 == 1:
            side = -1 if up[0] == 'cheer' else 1; hx = x + side * 152 * s; hy = y - jump - 350 * s; sg = signs[(i // 3) % len(signs)]
            c.drawLine(hx, hy, hx, hy - 150 * s, ink(5, '#6A5A44')); ssz = 40 * s; tw_ = text_w(sg, ssz) + 30 * s
            rect(c, hx - tw_ / 2, hy - 240 * s, hx + tw_ / 2, hy - 150 * s, '#F6F2EA', LW * .4, r=6)
            label(c, sg, hx, hy - 180 * s, ssz, '#B8262E', align='center', skew=0)


def dialogue_draw(c, shot, o, t):
    """The National Dialogue Conference (2013): a hall, a banner over the stage, delegates at round tables, microphones."""
    hw = _hw(shot); fl = _fl(shot); s = float(o.get("s", .5 if NARROW else .62))
    c.drawRect(skia.Rect(-2000, -2000, W + 2000, fl), fp('#2E3A4E'))
    for i in range(-10, 30): c.drawRect(skia.Rect(i * 140, 0, i * 140 + 8, fl), fp('#26324A'))
    c.drawRect(skia.Rect(-2000, fl, W + 2000, H + 2000), fp('#5A2A2E')); c.drawRect(skia.Rect(-2000, fl, W + 2000, fl + 8), fp('#2A1418'))
    txt = o.get("banner", "مؤتمر الحوار الوطني الشامل"); bw = min(1500, hw * 1.8); by = float(o.get("banner_y", 170 if not NARROW else 330)); sz = fit_size(txt, 60, bw - 80)
    rect(c, 960 - bw / 2, by - 70, 960 + bw / 2, by + 50, '#1E5A8A', LW * .5, r=10)
    label(c, txt, 960, by + sz * .2, sz, '#FFFFFF', align='center', skew=0)
    from . import modern2 as MW2
    for side in (-1, 1):   # flags on stands either side of the banner
        fx = 960 + side * (bw / 2 + 60); fy = by - 40
        if abs(fx - 960) < hw - 40:
            c.drawLine(fx, fy, fx, fl - 380, ink(6, '#B8902A')); MW2.mini_flag(c, o.get("flag", "yemen"), fx, fy, t, s=.9, d=-side)
    n = int(o.get("tables", 3 if not NARROW else 2)); roles = o.get("roles") or ["yemeni_man", "hadi", "yemeni_elder", "houthi_fighter", "un_expert", "yemeni_man_b"]
    cast = getattr(shot, "cast", {}) or {}
    for k in range(n):
        tx = 960 + (k - (n - 1) / 2) * (2 * hw * .85 / max(1, n)); ty = fl - 40
        for j, dx in enumerate((-110, 0, 110)):   # delegates behind the table: only their upper bodies show
            rid = roles[(k * 3 + j) % len(roles)]; look = cast.get(rid) or make_look({"role": rid})
            draw_char(c, tx + dx * s * 1.6, ty + 70, s, look, face=(-.3, 0, .3)[j], mouth='mid' if (int(t * 3) + j + k) % 4 == 0 else 'flat', arms=('down', 'down'))
        tb = skia.Path(); tb.addOval(skia.Rect(tx - 300 * s, ty - 260 * s, tx + 300 * s, ty - 150 * s)); shape(c, tb, '#F2EEE6', LW * .5)
        rect(c, tx - 290 * s, ty - 205 * s, tx + 290 * s, ty + 10, '#E8E2D6', LW * .5); c.drawLine(tx - 290 * s, ty - 160 * s, tx + 290 * s, ty - 160 * s, ink(4, '#C9A23A'))
        for dx in (-160, 0, 160):
            mx = tx + dx * s; c.drawLine(mx, ty - 210 * s, mx + 10, ty - 300 * s, ink(4, '#222222')); circ(c, mx + 10, ty - 304 * s, 7, '#222222', 0)
            rect(c, mx - 40 * s, ty - 216 * s, mx + 40 * s, ty - 196 * s, '#FFFFFF', LW * .2)


# ================================================================== hooks (chained from syria2)
def setup(shot):
    sp_ = shot.spec
    def on(k):
        v = sp_.get(k); return {} if v is True or v == {} else (v if v else None)
    o = on("protest"); shot.protest = dict(o) if o is not None else None
    if shot.protest is not None: shot.events += [("cheer", shot.t0 + .2), ("cheer", shot.t0 + 2.4)]
    o = on("dialogue_hall"); shot.dialogue_hall = dict(o) if o is not None else None
    for k in ("handshake", "split", "fuel", "flashback"):
        setattr(shot, "ye_" + k, None)
    from . import yemen2 as Y2; Y2.setup(shot)


def draw_pre(shot, c, t):
    if getattr(shot, "dialogue_hall", None) is not None: dialogue_draw(c, shot, shot.dialogue_hall, t)
    from . import yemen2 as Y2; Y2.draw_pre(shot, c, t)


def draw_post(shot, c, t):
    if getattr(shot, "protest", None) is not None: protest_draw(c, shot, shot.protest, t)
    from . import yemen2 as Y2; Y2.draw_post(shot, c, t)
