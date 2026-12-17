"""Extra puppet looks: outfits (thobe, bisht, armor, cloak, robe, tunic), hats (ghutra, turban, crown, helmet, hood, safari, fez, kufi, headband)
and hand-held items (sword, spear, staff, torch, scroll, shield, flag, book, lantern, bow, cup, map, key).
Called from kit.draw_char. Same style rules: one ink line, flat fills, one hard shadow."""
import math
import skia
from .kit import fp, ink, shape, rect, circ, oval, poly, line, shade, INK, LW

OUTFITS = ('thobe', 'armor', 'cloak', 'robe', 'tunic', 'police', 'guard', 'trench', 'judge', 'labcoat', 'scrubs', 'firefighter', 'hivis', 'pilot', 'chef', 'overalls', 'astro', 'press')
LONG = {'thobe': -6, 'robe': -6, 'judge': -8, 'trench': -80, 'labcoat': -90}
HATS = ('ghutra', 'shemagh', 'turban', 'crown', 'helmet', 'hood', 'safari', 'fez', 'kufi', 'headband', 'police_cap', 'chef', 'hardhat', 'fire_helmet', 'pilot_cap', 'straw', 'astro_helmet', 'nurse_cap', 'beret')
ITEMS = ('badge', 'id_card', 'water_gun', 'notebook', 'magnifier', 'radio', 'stethoscope', 'camera', 'briefcase', 'gavel', 'clipboard', 'flashlight', 'pointer', 'microphone', 'sword', 'spear', 'staff', 'torch', 'scroll', 'shield', 'flag', 'book', 'lantern', 'bow', 'cup', 'map', 'key', 'telescope', 'dagger')


from . import kit_roles2 as R2
from . import kit_mil as MIL   # PRO 3.2 wave 3: professions + military branches (new hats / items / rank overlay / roles)
OUTFITS = OUTFITS + R2.OUTFITS2; HATS = HATS + R2.HATS2 + MIL.HATS_M; ITEMS = ITEMS + R2.ITEMS2 + MIL.ITEMS_M


def skirt(c, spec, lw, BODY_BOT):
    """Long garment from the waist to the feet (drawn behind the body): thobe / robe / cloak / tunic hem."""
    o = spec.get('outfit'); col = spec['suit']
    if o in ('judge', 'trench', 'labcoat'):
        hem = LONG[o]; sk = skia.Path(); sk.moveTo(-80, BODY_BOT - 60); sk.lineTo(80, BODY_BOT - 60); sk.lineTo(100, hem); sk.lineTo(-100, hem); sk.close(); shape(c, sk, col, lw)
        sh_ = skia.Path(); sh_.moveTo(24, BODY_BOT - 50); sh_.lineTo(80, BODY_BOT - 60); sh_.lineTo(100, hem); sh_.lineTo(44, hem); sh_.close(); c.save(); c.clipPath(sk, doAntiAlias=True); c.drawPath(sh_, fp(spec['suit_d'])); c.restore(); c.drawPath(sk, ink(lw))
        c.drawLine(0, BODY_BOT - 30, 0, hem, ink(lw * .55, spec['suit_d']))
        return
    if o in ('thobe', 'robe'):
        sk = skia.Path(); sk.moveTo(-76, BODY_BOT - 60); sk.lineTo(76, BODY_BOT - 60); sk.lineTo(98, -6)
        for i in range(6): sk.quadTo(98 - (i + .5) * 196 / 6, -2 + (6 if i % 2 else 0), 98 - (i + 1) * 196 / 6, -6)
        sk.close(); shape(c, sk, col, lw)
        sh = skia.Path(); sh.moveTo(20, BODY_BOT - 40); sh.lineTo(76, BODY_BOT - 60); sh.lineTo(98, -6); sh.lineTo(40, -6); sh.close(); c.save(); c.clipPath(sk, doAntiAlias=True); c.drawPath(sh, fp(spec['suit_d'])); c.restore(); c.drawPath(sk, ink(lw))
    elif o == 'tunic':
        sk = skia.Path(); sk.moveTo(-84, BODY_BOT - 40); sk.lineTo(84, BODY_BOT - 40); sk.lineTo(96, BODY_BOT + 70); sk.lineTo(-96, BODY_BOT + 70); sk.close(); shape(c, sk, col, lw)
        c.drawLine(-96, BODY_BOT + 52, 96, BODY_BOT + 52, ink(lw * .6, spec.get('shirt', '#E8D8A8')))
    elif o == 'cloak':
        cp = skia.Path(); cp.moveTo(-70, -330); cp.lineTo(70, -330); cp.lineTo(130, -20); cp.quadTo(0, 8, -130, -20); cp.close(); shape(c, cp, spec.get('cape', '#7A1F2A'), lw)


def body_detail(c, spec, lw, BODY_TOP, BODY_BOT):
    """Decoration clipped inside the body shape."""
    o = spec.get('outfit')
    if o in R2.OUTFITS2: return R2.body_detail(c, spec, lw, BODY_TOP, BODY_BOT)
    if o in ('thobe', 'robe'):
        v = skia.Path(); v.moveTo(-26, BODY_TOP - 4); v.lineTo(0, BODY_TOP + 70); v.lineTo(26, BODY_TOP - 4); c.drawPath(v, fp(spec['suit_d']))
        c.drawLine(0, BODY_TOP + 70, 0, BODY_BOT, ink(lw * .55, spec['suit_d']))
        for k in range(3): c.drawCircle(0, BODY_TOP + 90 + k * 32, 4, fp(spec.get('shirt', '#F4EFE2')))
        if spec.get('bisht'):
            b = spec['bisht']
            for sx in (-1, 1):
                p = skia.Path(); p.moveTo(sx * 84, BODY_TOP); p.lineTo(sx * 28, BODY_TOP - 4); p.lineTo(sx * 20, BODY_BOT); p.lineTo(sx * 84, BODY_BOT); p.close(); c.drawPath(p, fp(b)); c.drawPath(p, ink(lw * .9, spec.get('trim', '#D9A940')))
    elif o == 'armor':
        mc = spec.get('metal', '#A9B0BE'); p = skia.Path(); p.addRRect(skia.RRect.MakeRectXY(skia.Rect(-70, BODY_TOP + 8, 70, BODY_BOT - 14), 50, 54)); c.drawPath(p, fp(mc)); c.drawPath(p, ink(lw * .8))
        c.drawLine(0, BODY_TOP + 10, 0, BODY_BOT - 16, ink(lw * .6)); c.drawLine(-68, BODY_TOP + 90, 68, BODY_TOP + 90, ink(lw * .5)); c.drawLine(-62, BODY_TOP + 130, 62, BODY_TOP + 130, ink(lw * .5))
        c.drawRect(skia.Rect(-84, BODY_BOT - 40, 84, BODY_BOT - 14), fp(spec.get('belt', '#6A4A2E'))); c.drawCircle(0, BODY_BOT - 27, 10, fp('#E8B84A'))
        c.drawPath(skia.Path.Polygon([(-44, BODY_TOP + 20), (-26, BODY_TOP + 60), (-60, BODY_TOP + 70)], True), fp(shade(mc, 1.35), 200))
    elif o == 'cloak':
        c.drawLine(-60, BODY_TOP + 4, 60, BODY_TOP + 4, ink(lw * 1.4, spec.get('trim', '#D9A940'))); circ(c, 0, BODY_TOP + 12, 12, '#E8B84A', lw * .6)
    elif o in ('police', 'guard'):
        c.drawRect(skia.Rect(-84, BODY_BOT - 44, 84, BODY_BOT - 18), fp('#2A2A32')); c.drawRect(skia.Rect(-12, BODY_BOT - 44, 12, BODY_BOT - 18), fp('#C9A04A'))
        v = skia.Path(); v.moveTo(-30, BODY_TOP - 4); v.lineTo(0, BODY_TOP + 50); v.lineTo(30, BODY_TOP - 4); v.close(); c.drawPath(v, fp(spec.get('shirt', '#EDEFF5')))
        poly(c, [(-9, BODY_TOP + 20), (9, BODY_TOP + 20), (11, BODY_TOP + 70), (0, BODY_TOP + 84), (-11, BODY_TOP + 70)], '#16141A', lw * .6)
        poly(c, [(26, BODY_TOP + 76), (50, BODY_TOP + 76), (50, BODY_TOP + 106), (38, BODY_TOP + 120), (26, BODY_TOP + 106)], spec.get('badge', '#E8B84A'), lw * .6)
    elif o in ('trench', 'judge', 'labcoat'):
        v = skia.Path(); v.moveTo(-30, BODY_TOP - 4); v.lineTo(0, BODY_TOP + 90); v.lineTo(30, BODY_TOP - 4); v.close(); c.drawPath(v, fp(spec.get('shirt', '#F4EFE2')))
        if o == 'judge':
            for sx in (-1, 1): poly(c, [(sx * 6, BODY_TOP + 4), (sx * 34, BODY_TOP + 4), (sx * 26, BODY_TOP + 90), (sx * 6, BODY_TOP + 90)], '#F4EFE2', lw * .5)
        else:
            for sx in (-1, 1): poly(c, [(sx * 2, BODY_TOP - 2), (sx * 40, BODY_TOP - 10), (sx * 30, BODY_TOP + 54)], shade(spec['suit'], 1.12), lw * .6)
            for k in range(3): c.drawCircle(0, BODY_TOP + 110 + k * 40, 5, fp(spec['suit_d']))
            if o == 'trench': c.drawRect(skia.Rect(-84, BODY_BOT - 50, 84, BODY_BOT - 26), fp(spec['suit_d'])); c.drawRect(skia.Rect(-10, BODY_BOT - 52, 10, BODY_BOT - 24), fp('#C9A04A'))
            else: rect(c, 34, BODY_TOP + 120, 70, BODY_TOP + 156, shade(spec['suit'], .96), lw * .5)
    elif o == 'scrubs':
        v = skia.Path(); v.moveTo(-30, BODY_TOP - 4); v.lineTo(0, BODY_TOP + 66); v.lineTo(30, BODY_TOP - 4); v.close(); c.drawPath(v, fp(spec['suit_d'])); rect(c, 22, BODY_TOP + 100, 62, BODY_TOP + 140, spec['suit'], lw * .5)
    elif o in ('firefighter', 'hivis'):
        ref = '#E8E87A' if o == 'hivis' else '#EDEDED'
        for yy in (BODY_TOP + 110, BODY_BOT - 36): c.drawRect(skia.Rect(-90, yy, 90, yy + 22), fp(ref)); c.drawRect(skia.Rect(-90, yy, 90, yy + 22), ink(lw * .4))
        for sx in (-1, 1): c.drawRect(skia.Rect(sx * 36 - 11, BODY_TOP - 2, sx * 36 + 11, BODY_BOT), fp(ref)); c.drawRect(skia.Rect(sx * 36 - 11, BODY_TOP - 2, sx * 36 + 11, BODY_BOT), ink(lw * .35))
    elif o == 'pilot':
        v = skia.Path(); v.moveTo(-30, BODY_TOP - 4); v.lineTo(0, BODY_TOP + 70); v.lineTo(30, BODY_TOP - 4); v.close(); c.drawPath(v, fp('#F4EFE2')); poly(c, [(-8, BODY_TOP + 20), (8, BODY_TOP + 20), (10, BODY_TOP + 70), (-10, BODY_TOP + 70)], '#16141A', lw * .5)
        for sx in (-1, 1):
            for k in range(2): c.drawRect(skia.Rect(sx * 66 - 18, BODY_TOP + 26 + k * 14, sx * 66 + 18, BODY_TOP + 32 + k * 14), fp('#E8B84A'))
    elif o == 'chef':
        c.drawLine(0, BODY_TOP + 10, 0, BODY_BOT, ink(lw * .6, '#C8C2B0'))
        for sx in (-1, 1):
            for k in range(3): c.drawCircle(sx * 24, BODY_TOP + 60 + k * 44, 6, fp('#C8C2B0'))
    elif o == 'overalls':
        c.drawRect(skia.Rect(-70, BODY_TOP + 90, 70, BODY_BOT), fp(spec.get('bib', '#2F5A9A'))); c.drawRect(skia.Rect(-70, BODY_TOP + 90, 70, BODY_BOT), ink(lw * .6))
        for sx in (-1, 1): c.drawRect(skia.Rect(sx * 44 - 9, BODY_TOP - 4, sx * 44 + 9, BODY_TOP + 94), fp(spec.get('bib', '#2F5A9A'))); c.drawCircle(sx * 44, BODY_TOP + 94, 7, fp('#E8B84A'))
    elif o == 'astro':
        c.drawRect(skia.Rect(-70, BODY_TOP + 30, 70, BODY_BOT - 40), fp(shade(spec['suit'], 1.1))); rect(c, -40, BODY_TOP + 70, 40, BODY_TOP + 130, '#2F3A5A', lw * .6, r=8)
        c.drawCircle(-20, BODY_TOP + 90, 6, fp('#C8242C')); c.drawCircle(0, BODY_TOP + 90, 6, fp('#5FCB72')); c.drawCircle(20, BODY_TOP + 90, 6, fp('#5AB4E8'))
    elif o == 'press':
        c.drawRect(skia.Rect(-80, BODY_TOP + 20, 80, BODY_BOT - 20), fp('#C2B28A')); c.drawRect(skia.Rect(-80, BODY_TOP + 20, 80, BODY_BOT - 20), ink(lw * .5))
        for sx in (-1, 1): rect(c, sx * 46 - 24, BODY_TOP + 90, sx * 46 + 24, BODY_TOP + 140, '#B0A07A', lw * .5)
        c.drawLine(0, BODY_TOP + 20, 0, BODY_BOT - 20, ink(lw * .6))
    elif o == 'tunic':
        c.drawLine(-84, BODY_BOT - 40, 84, BODY_BOT - 40, ink(lw * 1.5, spec.get('belt', '#6A4A2E'))); c.drawRect(skia.Rect(-12, BODY_BOT - 52, 12, BODY_BOT - 28), fp('#E8B84A'))


def shoulders(c, spec, lw, SHOULDER):
    if spec.get('outfit') == 'armor':
        for sx in (-1, 1): circ(c, sx * 70, SHOULDER[1] + 4, 30, spec.get('metal', '#A9B0BE'), lw * .8)


def hat(c, name, spec, R, lw, face):
    hc = spec.get('hat_col', '#2E2E38'); band = spec.get('hat_band', '#7E1C24'); fs = face * 12
    if name in R2.HATS2: return R2.hat(c, name, spec, R, lw, face)
    if name in MIL.HATS_M: return MIL.hat(c, name, spec, R, lw, face)
    if name in ('ghutra', 'shemagh'):
        cloth = spec.get('hat_col') if spec.get('hat_col') not in (None, '#2E2E38') else '#F6F2E8'; pat = spec.get('hat_band') if spec.get('hat_band') != '#7E1C24' else (band if name == 'shemagh' else None)
        top = skia.Path(); top.addOval(skia.Rect(-R - 14, -R - 30, R + 14, R * .26))
        for sx in (-1, 1):
            fl = skia.Path(); fl.moveTo(sx * (R - 4), -20); fl.lineTo(sx * (R + 38), 40); fl.lineTo(sx * (R + 24), 138); fl.lineTo(sx * (R - 22), 118); fl.lineTo(sx * (R - 28), 30); fl.close()
            top = skia.Op(top, fl, skia.PathOp.kUnion_PathOp)
        win = skia.Path(); win.addRRect(skia.RRect.MakeRectXY(skia.Rect(-R + 16, -50, R - 16, R + 10), 44, 44)); cl = skia.Op(top, win, skia.PathOp.kDifference_PathOp)
        shape(c, cl, cloth, lw)
        c.save(); c.clipPath(cl, doAntiAlias=True)
        if pat:
            for i in range(-7, 8):
                for j in range(-4, 8):
                    if (i + j) % 2 == 0: c.drawRect(skia.Rect(i * 22, -R - 30 + j * 22, i * 22 + 22, -R - 8 + j * 22), fp(pat, 255))
        else:
            for k in range(4): c.drawLine(-R - 14, -R + 10 + k * 26, R + 14, -R + 10 + k * 26, ink(lw * .35, '#D8D0BC', 200))
        c.restore(); c.drawPath(cl, ink(lw))
        for k, dy in enumerate((-R + 4, -R + 24)):
            r_ = skia.Path(); r_.addOval(skia.Rect(-R - 4, dy, R + 4, dy + 26)); c.drawPath(r_, ink(lw * 1.5 if k == 0 else lw * 1.2, '#16141A'))
    elif name == 'turban':
        # the lowest wrap stops above the brows (eyes at y -6, brows near -35), so the face stays readable in close-ups
        for k, (w_, y0_, y1_) in enumerate(((R + 10, -R - 24, -46), (R + 2, -R - 50, -76), (R - 18, -R - 76, -108))):
            o_ = skia.Path(); o_.addOval(skia.Rect(-w_, y0_, w_, y1_)); shape(c, o_, hc if k != 1 else shade(hc, 1.15), lw)
            q = skia.Path(); q.moveTo(-w_ + 12, y0_ + (y1_ - y0_) * .45); q.quadTo(0, y0_ + (y1_ - y0_) * .85, w_ - 12, y0_ + (y1_ - y0_) * .3); c.drawPath(q, ink(lw * .55, shade(hc, .7)))
        circ(c, 0, -74, 13, '#E8B84A', lw * .7); circ(c, 0, -74, 5.5, '#C8242C', 0)
    elif name == 'crown':
        gold = spec.get('hat_col') if spec.get('hat_col') != '#2E2E38' else '#E8B84A'
        pts = [(-62, -R + 20), (-70, -R - 54), (-34, -R - 14), (0, -R - 70), (34, -R - 14), (70, -R - 54), (62, -R + 20)]
        poly(c, pts, gold, lw); rect(c, -64, -R + 8, 64, -R + 34, shade(gold, .9), lw * .8)
        for (jx, jc) in ((-34, '#C8242C'), (0, '#2F7AC8'), (34, '#C8242C')): circ(c, jx, -R + 21, 7, jc, lw * .5)
    elif name == 'helmet':
        mc = spec.get('hat_col') if spec.get('hat_col') != '#2E2E38' else '#A9B0BE'
        h = skia.Path(); h.moveTo(-R - 4, -10); h.arcTo(skia.Rect(-R - 4, -R - 16, R + 4, R - 4), 180, 180, False); h.lineTo(R + 4, -10); h.lineTo(R - 14, -44); h.lineTo(-R + 14, -44); h.close(); shape(c, h, mc, lw)
        c.drawLine(0, -R - 14, 0, -44, ink(lw * .7)); c.drawLine(-R + 14, -44, R - 14, -44, ink(lw * .7)); poly(c, [(-10, -44), (10, -44), (12, 30), (-12, 30)], shade(mc, .85), lw * .7)
        if spec.get('plume', True): pl = skia.Path(); pl.moveTo(-18, -R - 12); pl.quadTo(-10, -R - 80, 40, -R - 60); pl.quadTo(10, -R - 50, 18, -R - 12); pl.close(); shape(c, pl, band, lw * .8)
    elif name == 'hood':
        col = spec.get('hat_col') if spec.get('hat_col') != '#2E2E38' else spec.get('cape', '#3A3050')
        outer = skia.Path(); outer.addOval(skia.Rect(-R - 22, -R - 40, R + 22, R + 38)); win = skia.Path(); win.addOval(skia.Rect(-R + 14, -56, R - 14, R + 4)); cl = skia.Op(outer, win, skia.PathOp.kDifference_PathOp)
        shape(c, cl, col, lw)
        tip = skia.Path(); tip.moveTo(-30, -R - 30); tip.quadTo(10, -R - 100, 52, -R - 70); tip.quadTo(30, -R - 40, 20, -R - 24); tip.close(); shape(c, tip, col, lw * .8)
    elif name == 'safari':
        col = spec.get('hat_col') if spec.get('hat_col') != '#2E2E38' else '#D8C494'
        oval(c, -R - 56, -62, R + 56, -26, col, lw); h = skia.Path(); h.moveTo(-R + 4, -48); h.cubicTo(-R, -R - 70, R, -R - 70, R - 4, -48); h.close(); shape(c, h, col, lw)
        c.save(); c.clipPath(h, doAntiAlias=True); c.drawRect(skia.Rect(-R, -78, R, -50), fp(band)); c.restore(); c.drawPath(h, ink(lw))
    elif name == 'fez':
        col = spec.get('hat_col') if spec.get('hat_col') != '#2E2E38' else '#B42A2E'
        poly(c, [(-60, -R - 40), (60, -R - 40), (74, -50), (-74, -50)], col, lw); c.drawLine(40, -R - 40, 90, -R + 10, ink(lw * .8, '#16141A')); circ(c, 92, -R + 14, 8, '#16141A', 0)
    elif name == 'kufi':
        col = spec.get('hat_col') if spec.get('hat_col') != '#2E2E38' else '#F2EEE2'
        h = skia.Path(); h.moveTo(-R + 14, -50); h.cubicTo(-R + 18, -R - 34, R - 18, -R - 34, R - 14, -50); h.close(); shape(c, h, col, lw)
        for k in range(5): c.drawLine(-R + 28 + k * 36, -50, -R + 30 + k * 30, -R + 4, ink(lw * .35, '#B8B0A0'))
    elif name == 'police_cap':
        col = spec.get('hat_col') if spec.get('hat_col') != '#2E2E38' else '#1E2A4A'
        top = skia.Path(); top.moveTo(-R - 8, -52); top.cubicTo(-R - 10, -R - 56, R + 10, -R - 56, R + 8, -52); top.close(); shape(c, top, col, lw); rect(c, -R - 8, -64, R + 8, -42, shade(col, .75), lw * .8)
        vz = skia.Path(); vz.moveTo(-R + 6, -44); vz.quadTo(0, -20, R - 6, -44); vz.quadTo(0, -46, -R + 6, -44); vz.close(); shape(c, vz, '#16141A', lw * .8)
        poly(c, [(-14, -R + 14), (14, -R + 14), (16, -R + 40), (0, -R + 52), (-16, -R + 40)], '#E8B84A', lw * .6)
    elif name == 'chef':
        poly(c, [(-62, -50), (62, -50), (68, -30), (-68, -30)], '#F4F0E6', lw)
        for (cx_, cy_, r_) in ((-50, -R - 22, 44), (0, -R - 40, 52), (50, -R - 22, 44)): circ(c, cx_, cy_ + 20, r_, '#F8F5EC', lw)
        c.drawRect(skia.Rect(-60, -78, 60, -52), fp('#F4F0E6'))
    elif name == 'hardhat':
        col = spec.get('hat_col') if spec.get('hat_col') != '#2E2E38' else '#F2B01E'
        h = skia.Path(); h.moveTo(-R - 6, -44); h.cubicTo(-R - 4, -R - 66, R + 4, -R - 66, R + 6, -44); h.close(); shape(c, h, col, lw); rect(c, -R - 22, -54, R + 22, -36, col, lw)
        c.drawLine(0, -R - 50, 0, -50, ink(lw * .8))
    elif name == 'fire_helmet':
        col = spec.get('hat_col') if spec.get('hat_col') != '#2E2E38' else '#C8242C'
        h = skia.Path(); h.moveTo(-R - 4, -44); h.cubicTo(-R, -R - 70, R, -R - 70, R + 4, -44); h.close(); shape(c, h, col, lw)
        br = skia.Path(); br.moveTo(-R - 24, -34); br.quadTo(-R - 10, -56, 0, -54); br.quadTo(R + 10, -56, R + 40, -22); br.lineTo(R + 20, -20); br.quadTo(0, -40, -R - 24, -34); br.close(); shape(c, br, shade(col, .85), lw * .8)
        poly(c, [(-18, -R - 20), (18, -R - 20), (22, -R + 20), (0, -R + 34), (-22, -R + 20)], '#E8E8F0', lw * .6)
    elif name == 'pilot_cap':
        col = spec.get('hat_col') if spec.get('hat_col') != '#2E2E38' else '#1E2A4A'
        top = skia.Path(); top.moveTo(-R - 6, -48); top.cubicTo(-R - 8, -R - 50, R + 8, -R - 50, R + 6, -48); top.close(); shape(c, top, col, lw); rect(c, -R - 6, -58, R + 6, -38, shade(col, .8), lw * .8)
        poly(c, [(-10, -R + 20), (10, -R + 20), (0, -R + 44)], '#E8B84A', lw * .5)
    elif name == 'straw':
        col = '#E2C57A'; oval(c, -R - 70, -64, R + 70, -22, col, lw); h = skia.Path(); h.moveTo(-R + 10, -46); h.cubicTo(-R + 6, -R - 50, R - 6, -R - 50, R - 10, -46); h.close(); shape(c, h, col, lw)
        c.drawRect(skia.Rect(-R + 8, -74, R - 8, -54), fp('#B0262E'))
    elif name == 'astro_helmet':
        g = skia.Path(); g.addCircle(0, -4, R + 38); c.drawPath(g, fp((190, 225, 255), 60)); c.drawPath(g, ink(lw * 1.4, '#E8ECF4'))
        c.drawArc(skia.Rect(-R - 22, -R - 22, R + 22, R + 18), 200, 50, False, ink(lw * 1.3, '#FFFFFF', 200)); rect(c, -R - 32, R - 6, R + 32, R + 22, '#E8ECF4', lw * .8, r=10)
    elif name == 'nurse_cap':
        poly(c, [(-50, -56), (50, -56), (44, -R - 18), (-44, -R - 18)], '#F6F3EC', lw); c.drawLine(0, -R + 4, 0, -R - 14, ink(lw * 1.4, '#C8242C')); c.drawLine(-9, -R - 5, 9, -R - 5, ink(lw * 1.4, '#C8242C'))
    elif name == 'beret':
        col = spec.get('hat_col') if spec.get('hat_col') != '#2E2E38' else '#7A1F2A'
        b = skia.Path(); b.addOval(skia.Rect(-R - 14, -R - 30, R + 36, -46)); shape(c, b, col, lw); circ(c, 8, -R - 34, 7, shade(col, .7), lw * .5)
    elif name == 'headband':
        c.save(); c.clipPath(skia.Path.Circle(0, 0, R), doAntiAlias=True); c.drawRect(skia.Rect(-R, -64, R, -42), fp(band)); c.restore(); c.drawLine(-R + 4, -64, R - 4, -64, ink(lw * .7)); c.drawLine(-R + 4, -42, R - 4, -42, ink(lw * .7))
        tl = skia.Path(); tl.moveTo(R - 14, -52); tl.quadTo(R + 50, -50, R + 60, -4); tl.quadTo(R + 26, -26, R - 14, -40); tl.close(); shape(c, tl, band, lw * .7)


def item(c, name, x, y, lw, side=1, spec=None, t=0.0):
    """Hand-held prop, drawn at the hand (x, y). side=1 is the right hand (screen left in puppet space), -1 the left."""
    spec = spec or {}; s = side
    if name in R2.ITEMS2: return R2.item(c, name, x, y, lw, s, spec, t)
    if name in MIL.ITEMS_M: return MIL.item(c, name, x, y, lw, s, spec, t)
    if name == 'sword':
        c.save(); c.translate(x, y); c.rotate(18 * s)
        poly(c, [(-8, 12), (-8, -150), (0, -176), (8, -150), (8, 12)], '#D8DCE8', lw * .8); c.drawLine(0, -150, 0, 6, ink(lw * .35, '#9AA0B4'))
        rect(c, -30, 10, 30, 24, '#E8B84A', lw * .8); rect(c, -7, 24, 7, 62, '#6A3A24', lw * .7); circ(c, 0, 66, 9, '#E8B84A', lw * .6); c.restore()
    elif name == 'dagger':
        c.save(); c.translate(x, y); c.rotate(25 * s); poly(c, [(-6, 10), (-6, -64), (0, -84), (6, -64), (6, 10)], '#D8DCE8', lw * .7); rect(c, -18, 8, 18, 20, '#E8B84A', lw * .7); rect(c, -5, 20, 5, 44, '#6A3A24', lw * .6); c.restore()
    elif name == 'spear':
        c.save(); c.translate(x, y); c.rotate(8 * s); line(c, 0, 150, 0, -330, 12, INK); line(c, 0, 150, 0, -330, 6, '#8A5A32'); poly(c, [(-18, -330), (0, -420), (18, -330)], '#D8DCE8', lw * .8); c.restore()
    elif name == 'staff':
        c.save(); c.translate(x, y); c.rotate(5 * s); line(c, 0, 170, 0, -300, 13, INK); line(c, 0, 170, 0, -300, 7, '#8A5A32'); circ(c, 0, -316, 20, '#E8B84A', lw * .7); c.restore()
    elif name == 'torch':
        c.save(); c.translate(x, y); c.rotate(8 * s); line(c, 0, 60, 0, -100, 13, INK); line(c, 0, 60, 0, -100, 7, '#7A5232')
        fl = 1 + .1 * math.sin(t * 10); f = skia.Path(); f.moveTo(-26, -100); f.quadTo(-34, -170 * fl, 0, -216 * fl); f.quadTo(36, -160 * fl, 26, -100); f.close(); shape(c, f, '#FF9A3C', lw * .7)
        f2 = skia.Path(); f2.moveTo(-12, -102); f2.quadTo(-14, -140, 0, -168 * fl); f2.quadTo(16, -136, 12, -102); f2.close(); c.drawPath(f2, fp('#FFE27A')); c.restore()
    elif name == 'scroll':
        c.save(); c.translate(x, y); c.rotate(24 * s); rect(c, -54, -22, 54, 22, '#F2E4BE', lw * .7, r=8); circ(c, -54, 0, 20, '#E6D4A2', lw * .7); circ(c, 54, 0, 20, '#E6D4A2', lw * .7)
        for k in range(3): c.drawLine(-36, -10 + k * 10, 36, -10 + k * 10, ink(lw * .3, '#8E7A52'))
        c.restore()
    elif name == 'shield':
        c.save(); c.translate(x - 20 * s, y - 10); p = skia.Path(); p.addCircle(0, 0, 78); shape(c, p, spec.get('shield', '#8A1F2A'), lw); circ(c, 0, 0, 62, spec.get('shield', '#8A1F2A'), lw * .5); circ(c, 0, 0, 22, '#E8B84A', lw * .7)
        for a in range(0, 360, 60): c.drawLine(0, 0, 62 * math.cos(math.radians(a)), 62 * math.sin(math.radians(a)), ink(lw * .35, '#F2E8C6', 180))
        c.restore()
    elif name == 'flag':
        c.save(); c.translate(x, y); c.rotate(6 * s); line(c, 0, 150, 0, -360, 12, INK); line(c, 0, 150, 0, -360, 6, '#8A5A32')
        p = skia.Path(); p.moveTo(0, -360); 
        for i in range(1, 6): p.lineTo(i * 34 * s, -360 + 8 * math.sin(t * 6 + i))
        for i in range(5, 0, -1): p.lineTo(i * 34 * s, -250 + 8 * math.sin(t * 6 + i))
        p.lineTo(0, -250); p.close(); shape(c, p, spec.get('flag', '#C8242C'), lw * .8); c.restore()
    elif name == 'book':
        c.save(); c.translate(x, y - 10); c.rotate(14 * s); rect(c, -42, -34, 42, 34, '#7A3A2A', lw * .8, r=6); rect(c, -36, -28, 36, 28, '#F2E4BE', lw * .5); c.drawLine(0, -28, 0, 28, ink(lw * .5)); c.restore()
    elif name == 'lantern':
        c.save(); c.translate(x, y); line(c, 0, -10, 0, 40, lw * .6); poly(c, [(-18, 40), (18, 40), (26, 84), (14, 116), (-14, 116), (-26, 84)], '#E8A83A', lw * .7); c.drawOval(skia.Rect(-10, 62, 10, 100), fp('#FFF3B0')); c.restore()
    elif name == 'bow':
        c.save(); c.translate(x, y); c.rotate(6 * s); p = skia.Path(); p.moveTo(0, -150); p.quadTo(-70 * s, 0, 0, 150); c.drawPath(p, ink(lw * 1.4, '#8A5A32')); c.drawLine(0, -150, 0, 150, ink(lw * .3, '#F2E8C6')); c.restore()
    elif name == 'cup':
        c.save(); c.translate(x, y - 6); poly(c, [(-14, -22), (14, -22), (10, 22), (-10, 22)], '#F4EFE2', lw * .7); c.drawPath(skia.Path.Polygon([(-8, -22), (8, -22), (6, -34), (-6, -34)], True), fp((255, 255, 255), 120)); c.restore()
    elif name == 'map':
        c.save(); c.translate(x, y - 10); c.rotate(10 * s); rect(c, -60, -44, 60, 44, '#EBD9A8', lw * .7)
        c.drawPath(skia.Path.Polygon([(-40, 20), (-10, -10), (14, 14), (44, -20)], False), ink(lw * .6, '#C8242C')); c.drawLine(36, -26, 50, -12, ink(lw * .6, '#C8242C')); c.drawLine(50, -26, 36, -12, ink(lw * .6, '#C8242C')); c.restore()
    elif name == 'key':
        c.save(); c.translate(x, y); c.rotate(20 * s); circ(c, 0, -34, 20, '#E8B84A', lw * .7); circ(c, 0, -34, 8, '#F3E6C8', 0); rect(c, -5, -14, 5, 50, '#E8B84A', lw * .6); rect(c, 5, 30, 20, 38, '#E8B84A', lw * .5); rect(c, 5, 14, 16, 22, '#E8B84A', lw * .5); c.restore()
    elif name == 'telescope':
        c.save(); c.translate(x, y); c.rotate(40 * s); rect(c, -12, -120, 12, -40, '#C9A04A', lw * .7); rect(c, -17, -40, 17, 30, '#7A4A2A', lw * .7); rect(c, -21, -150, 21, -120, '#C9A04A', lw * .7); c.restore()
    elif name == 'badge':
        c.save(); c.translate(x, y - 6); c.rotate(8 * s); rect(c, -30, -36, 30, 28, '#2A2A32', lw * .7, r=6); poly(c, [(-18, -26), (18, -26), (20, 4), (0, 22), (-20, 4)], '#E8B84A', lw * .6); circ(c, 0, -4, 6, '#FFF3B0', lw * .3); c.restore()
    elif name == 'id_card':
        c.save(); c.translate(x, y - 6); c.rotate(10 * s); rect(c, -44, -28, 44, 28, '#F4F0E6', lw * .7, r=6); rect(c, -36, -18, -8, 12, '#7FB0D8', lw * .4); c.drawLine(0, -14, 34, -14, ink(lw * .4, '#8E8A7A')); c.drawLine(0, -2, 34, -2, ink(lw * .4, '#8E8A7A')); c.drawLine(-36, 12, 34, 12, ink(lw * .4, '#8E8A7A')); c.restore()
    elif name == 'water_gun':
        c.save(); c.translate(x, y); c.rotate(-10 * s)
        poly(c, [(-8, 4), (-8, 44), (14, 44), (14, 6)], '#2FA8E0', lw * .7)
        rect(c, -10, -20, 84, 6, '#FF7A2E', lw * .8, r=6); rect(c, 74, -14, 96, 0, '#2FA8E0', lw * .6, r=3); rect(c, 4, -34, 40, -20, '#5FD0F0', lw * .6, r=6); c.restore()
    elif name == 'notebook':
        c.save(); c.translate(x, y - 10); c.rotate(14 * s); rect(c, -34, -42, 34, 42, '#2F4A7A', lw * .8, r=5); rect(c, -28, -36, 28, 36, '#F6F2E4', lw * .4)
        for k in range(4): c.drawLine(-20, -22 + k * 14, 20, -22 + k * 14, ink(lw * .3, '#8E8A7A'))
        c.restore()
    elif name == 'magnifier':
        c.save(); c.translate(x, y); c.rotate(24 * s); rect(c, -6, 0, 6, 66, '#6A3A24', lw * .7, r=4)
        r_ = skia.Path(); r_.addCircle(0, -34, 36); c.drawPath(r_, fp((190, 225, 255), 110)); c.drawPath(r_, ink(lw * 1.2, '#C9A04A')); c.drawArc(skia.Rect(-24, -58, 24, -10), 200, 50, False, ink(lw * .8, '#FFFFFF', 220)); c.restore()
    elif name == 'radio':
        c.save(); c.translate(x, y); c.rotate(8 * s); line(c, 10 * s, -20, 14 * s, -74, 10, INK); line(c, 10 * s, -20, 14 * s, -74, 5, '#2A2A32')
        rect(c, -22, -26, 26, 40, '#2A2A32', lw * .8, r=8); rect(c, -14, -18, 14, -2, '#7FD08A', lw * .4, r=3)
        for k in range(3): c.drawLine(-12, 10 + k * 8, 14, 10 + k * 8, ink(lw * .35, '#6A6A78'))
        c.restore()
    elif name == 'stethoscope':
        c.save(); c.translate(x, y)
        p_ = skia.Path(); p_.moveTo(-26, -70); p_.quadTo(-30, 0, 0, 22); p_.quadTo(30, 0, 26, -70); c.drawPath(p_, ink(lw * 1.1, '#2A2A32'))
        p2 = skia.Path(); p2.moveTo(0, 22); p2.quadTo(10, 50, 34, 44); c.drawPath(p2, ink(lw * 1.1, '#2A2A32')); circ(c, 36, 44, 13, '#C8CCD8', lw * .7); c.restore()
    elif name == 'camera':
        c.save(); c.translate(x, y - 6); c.rotate(8 * s); rect(c, -42, -26, 42, 30, '#2A2A32', lw * .8, r=8); rect(c, -20, -38, 8, -26, '#2A2A32', lw * .6, r=3)
        circ(c, 0, 2, 22, '#C8CCD8', lw * .8); circ(c, 0, 2, 12, '#3A5A8A', lw * .5); c.drawCircle(-6, -4, 4, fp((255, 255, 255), 200)); circ(c, 30, -16, 5, '#E8B84A', lw * .3); c.restore()
    elif name == 'briefcase':
        c.save(); c.translate(x, y + 30); rect(c, -50, -34, 50, 34, '#6A3A24', lw * .8, r=6); rect(c, -14, -48, 14, -34, '#6A3A24', lw * .6, r=4); c.drawLine(-50, -6, 50, -6, ink(lw * .4, '#3E200F')); rect(c, -7, -12, 7, 2, '#E8B84A', lw * .4); c.restore()
    elif name == 'gavel':
        c.save(); c.translate(x, y); c.rotate(-24 * s); rect(c, -5, -20, 5, 64, '#8A5A32', lw * .7, r=3); rect(c, -30, -48, 30, -20, '#6A3A24', lw * .8, r=6); c.restore()
    elif name == 'clipboard':
        c.save(); c.translate(x, y - 10); c.rotate(12 * s); rect(c, -34, -46, 34, 46, '#A87A4A', lw * .8, r=5); rect(c, -26, -36, 26, 38, '#F6F2E4', lw * .4); rect(c, -12, -52, 12, -40, '#B8BCC8', lw * .5, r=3)
        for k in range(4): c.drawLine(-18, -22 + k * 14, 18, -22 + k * 14, ink(lw * .3, '#8E8A7A'))
        c.restore()
    elif name == 'flashlight':
        c.save(); c.translate(x, y); c.rotate(70 * s); rect(c, -8, -10, 8, 54, '#2A2A32', lw * .7, r=4); rect(c, -14, -34, 14, -10, '#B8BCC8', lw * .7, r=3)
        bm = skia.Path(); bm.moveTo(-12, -34); bm.lineTo(-60, -170); bm.lineTo(60, -170); bm.lineTo(12, -34); bm.close(); c.drawPath(bm, fp((255, 245, 180), 70)); c.restore()
    elif name == 'pointer':
        c.save(); c.translate(x, y); c.rotate(30 * s); line(c, 0, 40, 0, -170, 8, INK); line(c, 0, 40, 0, -170, 4, '#C9A04A'); circ(c, 0, -172, 5, '#C8242C', lw * .3); c.restore()
    elif name == 'microphone':
        c.save(); c.translate(x, y); c.rotate(14 * s); rect(c, -6, -10, 6, 60, '#2A2A32', lw * .7, r=4); circ(c, 0, -26, 20, '#C8CCD8', lw * .8)
        for k in (-8, 0, 8): c.drawLine(-16, -26 + k, 16, -26 + k, ink(lw * .25, '#6A6A78'))
        c.restore()


# ---- roles: one word fills outfit / hat / item / colours (generic uniforms only, no real logos or agency marks) ----
ROLES = {
    'police': dict(outfit='police', color='#27406E', hat='police_cap', hat_col='#1E2A4A', item_l='radio'),
    'agent': dict(outfit='trench', color='#1F2230', hat='none', item='badge', shirt='#F4EFE2'),
    'fbi': dict(outfit='trench', color='#1F2230', hat='none', item='badge', shirt='#F4EFE2'),
    'detective': dict(outfit='trench', color='#8A7458', hat='fedora', hat_col='#5A4630', item='magnifier'),
    'judge': dict(outfit='judge', color='#1E1C24', item='gavel'),
    'lawyer': dict(outfit='suit', color='#2A2E3E', item='briefcase', glasses=True),
    'inmate': dict(outfit='tshirt', color='#7F9CC6', shirt='#E8E4D6'), 'prisoner': dict(outfit='striped', color='#E8E4D6'),
    'guard': dict(outfit='guard', color='#2B2B33', hat='police_cap', hat_col='#2B2B33', item_l='flashlight'),
    'doctor': dict(outfit='labcoat', color='#F2F4F8', item='stethoscope', glasses=True),
    'nurse': dict(outfit='scrubs', color='#4FB3A8', hat='nurse_cap', item='clipboard'),
    'firefighter': dict(outfit='firefighter', color='#C8602A', hat='fire_helmet', hat_col='#C8242C'),
    'paramedic': dict(outfit='hivis', color='#C8242C', item='radio'),
    'pilot': dict(outfit='pilot', color='#1E2A4A', hat='pilot_cap', hat_col='#1E2A4A', item='briefcase'),
    'chef': dict(outfit='chef', color='#F6F3EC', hat='chef'),
    'farmer': dict(outfit='overalls', color='#C9B27A', bib='#2F5A9A', shirt='#B04A3A', hat='straw'),
    'worker': dict(outfit='hivis', color='#E8761E', hat='hardhat', hat_col='#F2B01E'),
    'teacher': dict(outfit='sweater', color='#7A5A8A', item='pointer', glasses=True),
    'scientist': dict(outfit='labcoat', color='#F2F4F8', item='magnifier', glasses=True),
    'astronaut': dict(outfit='astro', color='#EEF0F6', hat='astro_helmet'),
    'journalist': dict(outfit='press', color='#B8A878', item='camera'),
    'reporter': dict(outfit='press', color='#B8A878', item='microphone'),
}
ROLE_AR = {'شرطي': 'police', 'عميل': 'agent', 'محقق': 'detective', 'قاضي': 'judge', 'قاضٍ': 'judge', 'محامي': 'lawyer', 'محامٍ': 'lawyer', 'حارس': 'guard',
           'طبيب': 'doctor', 'دكتور': 'doctor', 'ممرضة': 'nurse', 'ممرض': 'nurse', 'اطفاء': 'firefighter', 'إطفاء': 'firefighter', 'مسعف': 'paramedic', 'طيار': 'pilot',
           'طباخ': 'chef', 'شيف': 'chef', 'مزارع': 'farmer', 'عامل': 'worker', 'معلم': 'teacher', 'مدرس': 'teacher', 'عالم': 'scientist', 'رائد': 'astronaut', 'صحفي': 'journalist', 'مراسل': 'reporter'}


ROLE_AR2_ = R2.ROLE_AR2


def apply_role(d):
    r = str(d.get('role')).strip(); r = ROLE_AR.get(r, ROLE_AR2_.get(r, r)).lower().replace(' ', '_')
    base = ROLES.get(r) or R2.ROLES2.get(r)
    if base is None: raise ValueError(f"unknown role '{r}'. Known: {', '.join(sorted(set(ROLES) | set(R2.ROLES2)))}")
    d = dict(d)
    for k, v in base.items():
        if v == 'none': v = None
        if k not in d: d[k] = v
    return d


from . import kit_pro as _KP  # noqa: E402  (PRO 3.0: add the new outfits once this module is complete)
_KP.merge_kx()


# PRO 3.2 wave 3: register the new role presets, the aliases onto existing templates, and the Arabic names (never overrides an existing role)
for _k, _v in {**MIL.CIVIL, **MIL.MIL}.items():
    if _k not in ROLES and _k not in R2.ROLES2: R2.ROLES2[_k] = _v
for _k, (_base, _ov) in MIL.ALIASES.items():
    _b = ROLES.get(_base) or R2.ROLES2.get(_base)
    if _b is not None and _k not in ROLES and _k not in R2.ROLES2: R2.ROLES2[_k] = {**_b, **_ov}
for _k, _v in MIL.ROLE_AR3.items(): R2.ROLE_AR2.setdefault(_k, _v)
