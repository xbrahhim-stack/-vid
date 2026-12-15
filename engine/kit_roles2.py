"""Second wave of puppet looks: crime / security / military / history / Gulf / trades.
Outfits, hats, hand items, face accessories (masks, eye-patch, scar...) and ~90 `role` presets.
Generic uniforms only: no real logos, flags, agency marks or insignia."""
import math
import skia
from .kit import eye_x, fp, ink, shape, rect, circ, oval, poly, line, shade, INK

OUTFITS2 = ('striped', 'jumpsuit', 'camo', 'vest', 'pinstripe', 'apron', 'hazmat', 'uniform', 'ninja', 'hoodie2', 'jacket')
HATS2 = ('beanie', 'flat_cap', 'top_hat', 'cowboy', 'tricorn', 'peaked_cap', 'bandana', 'scrub_cap', 'agal', 'wizard', 'headset')
ITEMS2 = ('moneybag', 'cash', 'handcuffs', 'pistol', 'rifle', 'crowbar', 'baton', 'knife', 'pan', 'hammer', 'wrench', 'pickaxe', 'shovel', 'broom', 'phone', 'laptop',
          'newspaper', 'binoculars', 'trophy', 'sceptre', 'axe', 'syringe', 'paintbrush', 'tray', 'falcon', 'dallah', 'fish', 'box', 'ladder_hook', 'sign', 'guitar', 'oud',
          'wand', 'mask_item', 'bag', 'whistle', 'ticket', 'coin', 'pen', 'ruler', 'test_tube', 'cane', 'rope', 'torch_big')
MASKS = ('bandit', 'balaclava', 'ninja', 'bandana', 'surgical', 'gas')


# ---------------------------------------------------------------- outfits
def body_detail(c, spec, lw, TOP, BOT):
    o = spec.get('outfit'); col = spec['suit']; dk = spec['suit_d']
    if o == 'striped':
        st = spec.get('stripe', '#1E1C24')
        for yy in range(int(TOP) + 6, int(BOT), 34): c.drawRect(skia.Rect(-100, yy, 100, yy + 15), fp(st))
        v = skia.Path(); v.moveTo(-26, TOP - 4); v.lineTo(0, TOP + 34); v.lineTo(26, TOP - 4); c.drawPath(v, fp(spec['skin_d']))
    elif o == 'jumpsuit':
        c.drawLine(0, TOP + 6, 0, BOT, ink(lw * .7, dk))
        rect(c, 24, TOP + 70, 62, TOP + 128, shade(col, 1.1), lw * .5); rect(c, -60, TOP + 40, -18, TOP + 66, '#F4EFE2', lw * .5)
        for k in range(2): c.drawLine(-52, TOP + 50 + k * 8, -26, TOP + 50 + k * 8, ink(lw * .35, '#2A2A32'))
        c.drawRect(skia.Rect(-90, BOT - 40, 90, BOT - 28), fp(dk))
    elif o == 'camo':
        pat = ((-50, 40, 46), (30, 20, 54), (-10, 120, 50), (56, 140, 40), (-60, 200, 44), (20, 250, 52), (-30, 290, 40), (64, 300, 36))
        for (px, py, r_) in pat: c.drawOval(skia.Rect(px - r_, TOP + py - r_ * .6, px + r_, TOP + py + r_ * .6), fp(spec.get('camo', '#4A5A32')))
        for (px, py, r_) in pat[::-1][:4]: c.drawOval(skia.Rect(px - r_ * .6 + 18, TOP + py - r_ * .4 + 30, px + r_ * .6 + 18, TOP + py + r_ * .4 + 30), fp(shade(col, .6)))
        c.drawRect(skia.Rect(-90, BOT - 44, 90, BOT - 22), fp('#3A3426')); rect(c, -12, BOT - 46, 12, BOT - 20, '#C9A04A', lw * .4)
        for sx in (-1, 1): rect(c, sx * 46 - 22, TOP + 120, sx * 46 + 22, TOP + 160, shade(col, .8), lw * .5)
    elif o == 'vest':
        v = skia.Path(); v.moveTo(-30, TOP - 4); v.lineTo(0, TOP + 44); v.lineTo(30, TOP - 4); v.close(); c.drawPath(v, fp(spec.get('shirt', '#2A2A32')))
        for sx in (-1, 1):
            poly(c, [(sx * 6, TOP + 2), (sx * 84, TOP + 2), (sx * 84, BOT - 30), (sx * 6, BOT - 30)], col, lw * .6)
            for k in range(2): rect(c, sx * 46 - 24, TOP + 74 + k * 74, sx * 46 + 24, TOP + 128 + k * 74, shade(col, 1.15), lw * .5)
        poly(c, [(-70, TOP + 24), (-40, TOP + 24), (-40, TOP + 44), (-70, TOP + 44)], spec.get('patch', '#E8E8F0'), lw * .4)
    elif o == 'pinstripe':
        for xx in range(-84, 90, 22): c.drawLine(xx, TOP, xx, BOT, ink(lw * .28, shade(col, 1.9), 200))
        v = skia.Path(); v.moveTo(-30, TOP - 4); v.lineTo(0, TOP + 90); v.lineTo(30, TOP - 4); v.close(); c.drawPath(v, fp(spec.get('shirt', '#F4EFE2')))
        poly(c, [(-9, TOP + 24), (9, TOP + 24), (13, TOP + 100), (0, TOP + 124), (-13, TOP + 100)], spec.get('tie', '#A8232B'), lw * .5)
        for sx in (-1, 1): poly(c, [(sx * 2, TOP - 2), (sx * 40, TOP - 10), (sx * 22, TOP + 110)], shade(col, 1.15), lw * .6)
    elif o == 'apron':
        ap = spec.get('apron', '#F4F0E6')
        poly(c, [(-60, TOP + 44), (60, TOP + 44), (80, BOT + 4), (-80, BOT + 4)], ap, lw * .7)
        c.drawLine(-60, TOP + 44, -34, TOP - 6, ink(lw * .9, ap)); c.drawLine(60, TOP + 44, 34, TOP - 6, ink(lw * .9, ap)); rect(c, -34, TOP + 150, 34, TOP + 196, shade(ap, .92), lw * .5)
    elif o == 'hazmat':
        c.drawLine(0, TOP + 6, 0, BOT, ink(lw * .8, dk))
        for yy in (TOP + 70, TOP + 180, BOT - 50): c.drawRect(skia.Rect(-90, yy, 90, yy + 12), fp(dk))
        rect(c, -50, TOP + 98, -12, TOP + 128, '#2A2A32', lw * .5)
    elif o == 'uniform':
        for sx in (-1, 1):
            for k in range(4): c.drawCircle(sx * 18, TOP + 40 + k * 46, 6, fp(spec.get('trim', '#E8B84A')))
            poly(c, [(sx * 52, TOP - 6), (sx * 94, TOP - 6), (sx * 94, TOP + 16), (sx * 52, TOP + 16)], spec.get('trim', '#E8B84A'), lw * .5)
        v = skia.Path(); v.moveTo(-26, TOP - 4); v.lineTo(0, TOP + 40); v.lineTo(26, TOP - 4); v.close(); c.drawPath(v, fp(spec.get('shirt', '#F4EFE2')))
        for k in range(3): rect(c, -62 + k * 18, TOP + 76, -48 + k * 18, TOP + 90, ('#C8242C', '#E8B84A', '#2F7AC8')[k], lw * .3)
        c.drawRect(skia.Rect(-90, BOT - 40, 90, BOT - 20), fp(dk)); rect(c, -12, BOT - 42, 12, BOT - 18, spec.get('trim', '#E8B84A'), lw * .4)
    elif o == 'ninja':
        c.drawRect(skia.Rect(-90, BOT - 70, 90, BOT - 38), fp(spec.get('sash', '#8A1F2A'))); c.drawLine(-80, TOP + 10, 80, BOT - 90, ink(lw * 1.2, dk))
    elif o in ('hoodie2', 'jacket'):
        v = skia.Path(); v.moveTo(-30, TOP - 4); v.lineTo(0, TOP + 60); v.lineTo(30, TOP - 4); v.close(); c.drawPath(v, fp(spec.get('shirt', '#F4EFE2')))
        c.drawLine(0, TOP + 40, 0, BOT, ink(lw * .8, dk))
        if o == 'hoodie2':
            for sx in (-1, 1): c.drawLine(sx * 12, TOP + 10, sx * 12, TOP + 70, ink(lw * .5, '#E8E8F0'))
            rect(c, -46, BOT - 110, 46, BOT - 50, shade(col, .9), lw * .5, r=8)
        else:
            for sx in (-1, 1): rect(c, sx * 46 - 22, BOT - 120, sx * 46 + 22, BOT - 84, shade(col, 1.12), lw * .5)


# ---------------------------------------------------------------- hats
def hat(c, name, spec, R, lw, face):
    hc = spec.get('hat_col', '#2E2E38'); d = lambda dflt: spec.get('hat_col') if spec.get('hat_col') != '#2E2E38' else dflt
    if name == 'beanie':
        col = d('#8A2F2F'); h = skia.Path(); h.moveTo(-R - 6, -40); h.cubicTo(-R - 8, -R - 70, R + 8, -R - 70, R + 6, -40); h.close(); shape(c, h, col, lw)
        rect(c, -R - 8, -62, R + 8, -34, shade(col, .8), lw * .8, r=8); circ(c, 0, -R - 54, 16, shade(col, 1.2), lw * .6)
    elif name == 'flat_cap':
        col = d('#6A5A48'); h = skia.Path(); h.moveTo(-R - 8, -44); h.cubicTo(-R, -R - 50, R + 20, -R - 54, R + 36, -46); h.lineTo(-R - 8, -44); h.close(); shape(c, h, col, lw)
        dd = 1 if face >= 0 else -1; br = skia.Path(); br.moveTo(dd * 20, -46); br.quadTo(dd * (R + 50), -50, dd * (R + 56), -34); br.lineTo(dd * 20, -38); br.close(); shape(c, br, shade(col, .75), lw * .8)
    elif name == 'top_hat':
        col = d('#1A1A22'); oval(c, -R - 34, -64, R + 34, -34, col, lw); rect(c, -R + 14, -R - 96, R - 14, -50, col, lw); c.drawRect(skia.Rect(-R + 16, -80, R - 16, -56), fp(spec.get('hat_band', '#7E1C24')))
    elif name == 'cowboy':
        col = d('#8A6A44'); b = skia.Path(); b.moveTo(-R - 76, -70); b.quadTo(-R - 20, -30, 0, -38); b.quadTo(R + 20, -30, R + 76, -70); b.quadTo(R + 30, -20, 0, -26); b.quadTo(-R - 30, -20, -R - 76, -70); b.close(); shape(c, b, col, lw)
        h = skia.Path(); h.moveTo(-R + 10, -44); h.cubicTo(-R + 6, -R - 40, -20, -R - 36, 0, -R - 20); h.cubicTo(20, -R - 36, R - 6, -R - 40, R - 10, -44); h.close(); shape(c, h, col, lw); c.drawRect(skia.Rect(-R + 10, -70, R - 10, -52), fp(shade(col, .6)))
    elif name == 'tricorn':
        col = d('#1E1C24'); h = skia.Path(); h.moveTo(-R - 80, -34); h.lineTo(-R + 6, -R - 74); h.lineTo(0, -R - 40); h.lineTo(R - 6, -R - 74); h.lineTo(R + 80, -34); h.quadTo(0, -64, -R - 80, -34); h.close(); shape(c, h, col, lw)
        c.drawPath(h, ink(lw * 1.2, '#E8B84A')); circ(c, 0, -R - 44, 8, '#E8E8F0', lw * .5)
    elif name == 'peaked_cap':
        col = d('#2F3A4A'); top = skia.Path(); top.moveTo(-R - 12, -52); top.cubicTo(-R - 14, -R - 60, R + 14, -R - 60, R + 12, -52); top.close(); shape(c, top, col, lw); rect(c, -R - 12, -66, R + 12, -42, shade(col, .75), lw * .8)
        dd = 1 if face >= 0 else -1; vz = skia.Path(); vz.moveTo(dd * 10, -44); vz.quadTo(dd * (R + 40), -40, dd * (R + 50), -22); vz.lineTo(dd * 10, -30); vz.close(); shape(c, vz, '#16141A', lw * .8)
        c.drawRect(skia.Rect(-R - 12, -56, R + 12, -50), fp(spec.get('trim', '#E8B84A'))); poly(c, [(-12, -R + 6), (12, -R + 6), (14, -R + 30), (0, -R + 42), (-14, -R + 30)], '#E8B84A', lw * .5)
    elif name == 'bandana':
        col = d('#B42A2E'); c.save(); c.clipPath(skia.Path.Circle(0, 0, R), doAntiAlias=True); c.drawRect(skia.Rect(-R, -R - 10, R, -40), fp(col))
        for k in range(5): c.drawCircle(-R + 30 + k * 36, -62 - (k % 2) * 14, 4, fp('#F4EFE2'))
        c.restore(); c.drawLine(-R + 2, -40, R - 2, -40, ink(lw * .7)); tl = skia.Path(); tl.moveTo(-R + 6, -48); tl.quadTo(-R - 40, -40, -R - 52, 0); tl.quadTo(-R - 20, -16, -R + 8, -34); tl.close(); shape(c, tl, col, lw * .7)
    elif name == 'scrub_cap':
        col = d('#4FB3A8'); h = skia.Path(); h.moveTo(-R - 4, -34); h.cubicTo(-R - 6, -R - 56, R + 6, -R - 56, R + 4, -34); h.close(); shape(c, h, col, lw); c.drawLine(-R - 2, -36, R + 2, -36, ink(lw * .8))
    elif name == 'agal':  # ghutra + black agal ring
        from .kit_extra import hat as _h
        _h(c, 'ghutra', spec, R, lw, face)
    elif name == 'wizard':
        col = d('#3A2F6A'); oval(c, -R - 50, -64, R + 50, -30, col, lw); t = skia.Path(); t.moveTo(-R + 6, -48); t.quadTo(-20, -R - 120, 30, -R - 220); t.quadTo(40, -R - 110, R - 6, -48); t.close(); shape(c, t, col, lw)
        circ(c, 10, -R - 80, 9, '#E8B84A', lw * .4)
    elif name == 'headset':
        c.drawArc(skia.Rect(-R - 6, -R - 8, R + 6, R - 4), 190, 160, False, ink(lw * 2.2, '#2A2A32'))
        for sx in (-1, 1): rect(c, sx * (R + 2) - 14, -26, sx * (R + 2) + 14, 26, '#2A2A32', lw * .7, r=8)
        c.drawLine(R + 6, 20, 30, 70, ink(lw * 1.2, '#2A2A32'))


# ---------------------------------------------------------------- face accessories
def mask_back(c, spec, R, lw, head, face):
    """Balaclava / ninja hood: drawn before the hat (over hair), with an eye window."""
    m = spec.get('mask')
    if m not in ('balaclava', 'ninja'): return
    col = spec.get('mask_col', '#1A1A22'); fx = face * 40
    win = skia.Path(); win.addRRect(skia.RRect.MakeRectXY(skia.Rect(-58 + fx, -30, 58 + fx, 18), 16, 16))
    cl = skia.Op(head, win, skia.PathOp.kDifference_PathOp); shape(c, cl, col, lw)
    if m == 'ninja':
        c.drawLine(-R, -34, R, -34, ink(lw * 1.6, spec.get('sash', '#8A1F2A')))
        tl = skia.Path(); tl.moveTo(-R + 4, -30); tl.quadTo(-R - 50, -20, -R - 70, 40); tl.quadTo(-R - 30, 10, -R + 8, -14); tl.close(); shape(c, tl, spec.get('sash', '#8A1F2A'), lw * .7)


def _sq(ex0, face):  # the far eye (and what covers it) narrows on a turned head
    return 1 - .3 * abs(face) if (face > 0 and ex0 > 0) or (face < 0 and ex0 < 0) else 1.0


def face_front(c, spec, R, lw, face, eyy, mx, my):
    m = spec.get('mask'); fx = face * 40
    if m == 'bandit':
        c.save(); c.clipPath(skia.Path.Circle(0, 0, R), doAntiAlias=True)
        c.drawRect(skia.Rect(-R, eyy - 26, R, eyy + 24), fp(spec.get('mask_col', '#1A1A22'))); c.restore()
        for ex0 in (-30, 30):
            ex = eye_x(ex0, face); q = _sq(ex0, face); oval(c, ex - 14 * q, eyy - 10, ex + 14 * q, eyy + 10, '#FBFBF7', lw * .5); c.drawOval(skia.Rect(ex - 5, eyy - 6, ex + 5, eyy + 6), fp(INK))
        c.drawLine(-R, eyy - 26, R, eyy - 26, ink(lw * .7)); c.drawLine(-R, eyy + 24, R, eyy + 24, ink(lw * .7))
    elif m == 'bandana':
        col = spec.get('mask_col', '#B42A2E'); p = skia.Path(); p.moveTo(-R + 2, 6); p.quadTo(0, 20, R - 2, 6); p.quadTo(R - 20, R - 6, 0, R + 30); p.quadTo(-R + 20, R - 6, -R + 2, 6); p.close(); shape(c, p, col, lw)
        for k in range(4): c.drawCircle(-36 + k * 24, 34 + (k % 2) * 10, 4, fp('#F4EFE2'))
    elif m == 'surgical':
        p = skia.Path(); p.moveTo(-R + 18, 8); p.quadTo(0, 22, R - 18, 8); p.lineTo(R - 24, 70); p.quadTo(0, R + 4, -R + 24, 70); p.close(); shape(c, p, spec.get('mask_col', '#8FD0E0'), lw * .8)
        for k in range(3): c.drawLine(-R + 28, 28 + k * 14, R - 28, 28 + k * 14, ink(lw * .3, '#5AA8BC'))
        c.drawLine(-R + 18, 8, -R - 4, -14, ink(lw * .5, '#E8E8F0')); c.drawLine(R - 18, 8, R + 4, -14, ink(lw * .5, '#E8E8F0'))
    elif m == 'gas':
        p = skia.Path(); p.addRRect(skia.RRect.MakeRectXY(skia.Rect(-R + 6, -36, R - 6, 96), 50, 60)); c.drawPath(p, fp(spec.get('mask_col', '#4A5240'))); c.drawPath(p, ink(lw))
        for ex0 in (-30, 30):
            ex = eye_x(ex0, face); q = _sq(ex0, face); g = skia.Path(); g.addOval(skia.Rect(ex - 24 * q, eyy - 22, ex + 24 * q, eyy + 22)); c.drawPath(g, fp((170, 220, 230), 200)); c.drawPath(g, ink(lw * .8))
            c.drawOval(skia.Rect(ex - 5, eyy - 8, ex + 5, eyy + 8), fp(INK))
        circ(c, 0, 66, 26, '#6A7260', lw * .8)
        for k in range(3): c.drawLine(-14, 58 + k * 8, 14, 58 + k * 8, ink(lw * .3, '#2A2E26'))
    if spec.get('eyepatch'):
        c.drawLine(-R + 4, -62, eye_x(30, face), eyy + 8, ink(lw * .7)); p = skia.Path(); p.addOval(skia.Rect(eye_x(-30, face) - 24, eyy - 22, eye_x(-30, face) + 24, eyy + 22)); c.drawPath(p, fp('#1A1A22'))
    if spec.get('sunglasses'):
        for ex0 in (-30, 30):
            ex = eye_x(ex0, face); q = _sq(ex0, face); rect(c, ex - 28 * q, eyy - 20, ex + 28 * q, eyy + 20, '#16141A', lw * .8, r=14)
        bx = (eye_x(-30, face) + eye_x(30, face)) / 2; c.drawLine(bx - 6, eyy - 8, bx + 6, eyy - 8, ink(lw * 1.2, '#16141A'))
    if spec.get('scar'):
        c.drawLine(-52 + fx, eyy - 40, -20 + fx, eyy + 40, ink(lw * .8, '#8A3A3A'))
        for k in range(3): c.drawLine(-48 + fx + k * 10 - 8, eyy - 20 + k * 22, -48 + fx + k * 10 + 8, eyy - 14 + k * 22, ink(lw * .45, '#8A3A3A'))
    if spec.get('stubble'):
        for i in range(-5, 6):
            for j in range(3): c.drawCircle(i * 12 + fx * .5 + (j % 2) * 6, 56 + j * 14 + abs(i) * 2, 1.6, fp((40, 36, 40), 170))


# ---------------------------------------------------------------- items
def item(c, name, x, y, lw, s, spec, t):
    c.save(); c.translate(x, y)
    if name == 'moneybag':
        c.translate(0, 40); sk = skia.Path(); sk.moveTo(-14, -52); sk.cubicTo(-70, -10, -66, 54, 0, 56); sk.cubicTo(66, 54, 70, -10, 14, -52); sk.close(); shape(c, sk, '#8A7A52', lw * .8)
        rect(c, -18, -62, 18, -48, '#6A5A38', lw * .6, r=4); circ(c, 0, 4, 17, '#E8B84A', lw * .6); c.drawLine(0, -6, 0, 14, ink(lw * .5, '#8A6A1E'))
    elif name == 'cash':
        c.rotate(14 * s)
        for k in range(3): rect(c, -42, -22 + k * 11, 42, -8 + k * 11, ('#4FA86A', '#5CB878', '#4FA86A')[k], lw * .5)
        rect(c, -8, -24, 8, 20, '#F4EFE2', lw * .4)
    elif name == 'handcuffs':
        for sx in (-1, 1): c.drawOval(skia.Rect(sx * 30 - 20, -12, sx * 30 + 20, 28), ink(lw * 1.6, '#C8CCD8'))
        c.drawLine(-10, 8, 10, 8, ink(lw * .9, '#8A90A4'))
    elif name == 'pistol':
        c.rotate(-12 * s); poly(c, [(-10, 6), (-10, 52), (16, 52), (14, 6)], '#3A3A44', lw * .8); rect(c, -14, -22, 86, 8, '#2A2A32', lw * .8, r=5); rect(c, 14, 8, 24, 20, '#2A2A32', lw * .4)
    elif name == 'rifle':
        c.rotate(-8 * s); rect(c, -40, -12, 190, 8, '#2A2A32', lw * .8, r=4); rect(c, -90, -16, -30, 14, '#7A4A2A', lw * .8, r=6); rect(c, 130, -22, 150, -10, '#2A2A32', lw * .5); rect(c, 0, 6, 16, 40, '#2A2A32', lw * .5)
    elif name == 'crowbar':
        c.rotate(18 * s); line(c, 0, 60, 0, -140, 11, INK); line(c, 0, 60, 0, -140, 6, '#7A808E'); p = skia.Path(); p.moveTo(0, -140); p.quadTo(-4, -170, -30, -166); c.drawPath(p, ink(11, INK)); c.drawPath(p, ink(6, '#7A808E'))
    elif name == 'baton':
        c.rotate(30 * s); rect(c, -8, -90, 8, 40, '#1E1E26', lw * .8, r=5); rect(c, -6, 20, 6, 60, '#4A4A54', lw * .5, r=4)
    elif name == 'knife':
        c.rotate(25 * s); poly(c, [(-8, 10), (-8, -70), (8, -90), (10, 10)], '#D8DCE8', lw * .7); rect(c, -7, 10, 9, 50, '#2A2A32', lw * .6, r=3)
    elif name == 'pan':
        c.rotate(-20 * s); rect(c, 0, -4, 90, 8, '#2A2A32', lw * .6, r=3); c.translate(-30, 0); c.drawOval(skia.Rect(-46, -30, 46, 30), fp('#3A3A44')); c.drawOval(skia.Rect(-46, -30, 46, 30), ink(lw * .8)); c.drawOval(skia.Rect(-34, -22, 34, 22), fp('#52525E'))
    elif name == 'hammer':
        c.rotate(14 * s); rect(c, -6, -30, 6, 70, '#8A5A32', lw * .7, r=3); rect(c, -34, -58, 34, -30, '#7A808E', lw * .8, r=5)
    elif name == 'wrench':
        c.rotate(24 * s); rect(c, -7, -60, 7, 60, '#9AA0B0', lw * .7, r=4); c.drawCircle(0, -70, 20, fp('#9AA0B0')); c.drawCircle(0, -70, 20, ink(lw * .7)); poly(c, [(-8, -92), (8, -92), (0, -66)], '#F4EFE2', 0)
    elif name == 'pickaxe':
        c.rotate(10 * s); line(c, 0, 90, 0, -150, 12, INK); line(c, 0, 90, 0, -150, 6, '#8A5A32'); p = skia.Path(); p.moveTo(-80, -126); p.quadTo(0, -190, 80, -126); p.quadTo(0, -160, -80, -126); p.close(); shape(c, p, '#8A90A4', lw * .8)
    elif name == 'shovel':
        c.rotate(8 * s); line(c, 0, 90, 0, -170, 12, INK); line(c, 0, 90, 0, -170, 6, '#8A5A32'); poly(c, [(-22, -170), (22, -170), (26, -230), (0, -250), (-26, -230)], '#8A90A4', lw * .8)
    elif name == 'broom':
        c.rotate(8 * s); line(c, 0, 90, 0, -210, 12, INK); line(c, 0, 90, 0, -210, 6, '#8A5A32'); poly(c, [(-8, -210), (8, -210), (34, -270), (-34, -270)], '#C9A04A', lw * .8)
    elif name == 'phone':
        c.rotate(12 * s); rect(c, -18, -34, 18, 34, '#16141A', lw * .8, r=6); rect(c, -14, -28, 14, 26, '#7FD0F0', lw * .3, r=3)
    elif name == 'laptop':
        c.translate(0, 20); rect(c, -50, -52, 50, 6, '#2A2A32', lw * .8, r=4); rect(c, -44, -46, 44, 0, '#6FC8F0', lw * .3); poly(c, [(-58, 6), (58, 6), (50, 18), (-50, 18)], '#8A90A4', lw * .7)
    elif name == 'newspaper':
        c.rotate(12 * s); rect(c, -42, -52, 42, 52, '#EDE6D2', lw * .7); rect(c, -34, -44, 34, -26, '#2A2A32', lw * .3)
        for k in range(5): c.drawLine(-32, -14 + k * 12, 32, -14 + k * 12, ink(lw * .3, '#6A6658'))
    elif name == 'binoculars':
        c.rotate(-30 * s)
        for sx in (-1, 1): rect(c, sx * 22 - 16, -40, sx * 22 + 16, 30, '#2A2A32', lw * .8, r=8); circ(c, sx * 22, -42, 12, '#6FA8D0', lw * .5)
        rect(c, -10, -12, 10, 6, '#3A3A44', lw * .5)
    elif name == 'trophy':
        c.translate(0, -20); p = skia.Path(); p.moveTo(-34, -40); p.lineTo(34, -40); p.quadTo(30, 20, 0, 24); p.quadTo(-30, 20, -34, -40); p.close(); shape(c, p, '#E8B84A', lw * .8)
        rect(c, -6, 22, 6, 50, '#E8B84A', lw * .6); rect(c, -24, 50, 24, 64, '#6A4A2A', lw * .7)
    elif name == 'sceptre':
        c.rotate(6 * s); line(c, 0, 150, 0, -260, 13, INK); line(c, 0, 150, 0, -260, 7, '#E8B84A'); circ(c, 0, -282, 24, '#C8242C', lw * .8); circ(c, 0, -282, 9, '#FFE27A', 0)
    elif name == 'axe':
        c.rotate(14 * s); line(c, 0, 100, 0, -130, 12, INK); line(c, 0, 100, 0, -130, 6, '#8A5A32'); poly(c, [(0, -130), (60, -150), (64, -70), (0, -90)], '#8A90A4', lw * .8)
    elif name == 'syringe':
        c.rotate(40 * s); rect(c, -9, -50, 9, 24, '#E8F0F4', lw * .7); rect(c, -2, 24, 2, 56, '#C8CCD8', lw * .5); rect(c, -16, -58, 16, -50, '#C8CCD8', lw * .5); rect(c, -6, -26, 6, 4, '#C8242C', 0)
    elif name == 'paintbrush':
        c.rotate(30 * s); line(c, 0, 40, 0, -110, 9, INK); line(c, 0, 40, 0, -110, 4, '#8A5A32'); poly(c, [(-8, -110), (8, -110), (4, -150), (-4, -150)], '#C8242C', lw * .6)
    elif name == 'tray':
        c.translate(0, -20); c.drawOval(skia.Rect(-62, -8, 62, 12), fp('#C8CCD8')); c.drawOval(skia.Rect(-62, -8, 62, 12), ink(lw * .8))
        poly(c, [(-18, -8), (18, -8), (14, -44), (-14, -44)], '#F4EFE2', lw * .6); circ(c, -38, -16, 9, '#E8B84A', lw * .5)
    elif name == 'falcon':
        c.translate(0, -50); c.drawLine(0, 20, 0, 50, ink(lw * 1.2, '#4A3A2A'))
        b = skia.Path(); b.moveTo(-34, 0); b.quadTo(-40, -50, 0, -62); b.quadTo(36, -50, 34, 4); b.quadTo(26, 40, 0, 46); b.quadTo(-26, 40, -34, 0); b.close(); shape(c, b, '#8A6A48', lw * .8)
        circ(c, 0, -66, 17, '#8A6A48', lw * .8); poly(c, [(8, -70), (30, -62), (8, -58)], '#E8B84A', lw * .5); circ(c, -2, -70, 3, '#16141A', 0)
        w = skia.Path(); w.moveTo(-34, -20); w.quadTo(-70, 10, -50, 50); w.quadTo(-30, 20, -22, 0); w.close(); shape(c, w, '#6A4A2E', lw * .6)
    elif name == 'dallah':
        c.translate(0, 10); p = skia.Path(); p.moveTo(-26, 40); p.quadTo(-44, -10, -10, -34); p.lineTo(10, -34); p.quadTo(44, -10, 26, 40); p.close(); shape(c, p, '#D8A838', lw * .8)
        rect(c, -12, -46, 12, -34, '#D8A838', lw * .6); p2 = skia.Path(); p2.moveTo(10, -30); p2.quadTo(70, -40, 40, 30); c.drawPath(p2, ink(lw * 1.4, '#D8A838')); poly(c, [(-26, 0), (-60, -50), (-50, -54), (-14, -6)], '#D8A838', lw * .6)
    elif name == 'fish':
        c.rotate(20 * s); p = skia.Path(); p.moveTo(-50, 0); p.quadTo(0, -40, 40, 0); p.quadTo(0, 40, -50, 0); p.close(); shape(c, p, '#7FB0D8', lw * .8); poly(c, [(40, 0), (66, -22), (66, 22)], '#6A9AC4', lw * .6); circ(c, -30, -4, 4, '#16141A', 0)
    elif name == 'box':
        c.translate(0, 20); rect(c, -44, -44, 44, 40, '#B88A52', lw * .8); c.drawLine(-44, -14, 44, -14, ink(lw * .5, '#8A6636')); rect(c, -10, -20, 10, -8, '#F4EFE2', lw * .4)
    elif name == 'ladder_hook':
        c.rotate(14 * s); line(c, 0, 100, 0, -140, 8, INK); p = skia.Path(); p.moveTo(0, -140); p.quadTo(30, -170, 40, -130); c.drawPath(p, ink(8, INK)); c.drawPath(p, ink(4, '#9AA0B0'))
    elif name == 'sign':
        c.rotate(4 * s); line(c, 0, 110, 0, -150, 10, INK); line(c, 0, 110, 0, -150, 5, '#8A5A32'); rect(c, -64, -230, 64, -140, '#F4EFE2', lw * .9, r=6); rect(c, -54, -220, 54, -150, spec.get('sign', '#C8242C'), lw * .5, r=4)
    elif name == 'guitar':
        c.rotate(30 * s); rect(c, -6, -130, 6, 0, '#4A3220', lw * .6); c.drawOval(skia.Rect(-34, -10, 34, 60), fp('#C07A3A')); c.drawOval(skia.Rect(-34, -10, 34, 60), ink(lw * .8)); circ(c, 0, 24, 9, '#2A1A10', 0)
    elif name == 'oud':
        c.rotate(34 * s); rect(c, -7, -130, 7, -4, '#4A3220', lw * .6); p = skia.Path(); p.moveTo(0, -6); p.cubicTo(-60, 6, -56, 76, 0, 80); p.cubicTo(56, 76, 60, 6, 0, -6); p.close(); shape(c, p, '#B8742E', lw * .8); circ(c, 0, 34, 11, '#2A1A10', lw * .4)
    elif name == 'wand':
        c.rotate(30 * s); line(c, 0, 20, 0, -80, 7, INK); line(c, 0, 20, 0, -80, 3, '#F4EFE2'); circ(c, 0, -86, 7, '#FFE27A', lw * .4)
    elif name == 'mask_item':
        p = skia.Path(); p.addOval(skia.Rect(-34, -22, 34, 22)); c.drawPath(p, fp('#1A1A22')); c.drawPath(p, ink(lw * .7))
        for sx in (-1, 1): c.drawOval(skia.Rect(sx * 16 - 9, -7, sx * 16 + 9, 7), fp('#F4EFE2'))
    elif name == 'bag':
        c.translate(0, 34); rect(c, -40, -30, 40, 40, spec.get('bag', '#4A5A7A'), lw * .8, r=10); c.drawArc(skia.Rect(-20, -58, 20, -10), 180, 180, False, ink(lw * 1.2, '#2A2A32')); c.drawLine(-40, -6, 40, -6, ink(lw * .5, '#2A3A5A'))
    elif name == 'whistle':
        rect(c, -18, -8, 18, 10, '#C8CCD8', lw * .6, r=6); c.drawLine(-18, 0, -50, 24, ink(lw * .5, '#2A2A32'))
    elif name == 'ticket':
        c.rotate(10 * s); rect(c, -36, -18, 36, 18, '#F2D890', lw * .6, r=3); c.drawLine(12, -18, 12, 18, ink(lw * .3, '#8A6A1E'))
    elif name == 'coin':
        c.translate(0, -10); circ(c, 0, 0, 24, '#E8B84A', lw * .8); circ(c, 0, 0, 16, '#F2CC6A', lw * .4)
    elif name == 'pen':
        c.rotate(30 * s); rect(c, -4, -60, 4, 30, '#2F4A7A', lw * .6, r=2); poly(c, [(-4, 30), (4, 30), (0, 46)], '#C8CCD8', lw * .4)
    elif name == 'ruler':
        c.rotate(20 * s); rect(c, -10, -70, 10, 70, '#E8D08A', lw * .6)
        for k in range(8): c.drawLine(-10, -62 + k * 16, 0, -62 + k * 16, ink(lw * .3))
    elif name == 'test_tube':
        c.rotate(24 * s); rect(c, -10, -46, 10, 34, (225, 240, 250), lw * .7, r=8); rect(c, -8, -8, 8, 32, spec.get('liquid', '#5FCB72'), 0, r=7)
    elif name == 'cane':
        c.rotate(6 * s); line(c, 0, 90, 0, -90, 8, INK); line(c, 0, 90, 0, -90, 4, '#6A3A24'); p = skia.Path(); p.moveTo(0, -90); p.quadTo(0, -120, 22, -112); c.drawPath(p, ink(8, INK)); c.drawPath(p, ink(4, '#6A3A24'))
    elif name == 'rope':
        for k in range(3): c.drawOval(skia.Rect(-32 + k * 4, -30 + k * 10, 32 - k * 4, 0 + k * 10), ink(lw * 1.4, '#C9A86A'))
    elif name == 'torch_big':
        c.rotate(8 * s); line(c, 0, 90, 0, -140, 14, INK); line(c, 0, 90, 0, -140, 8, '#7A5232')
        fl = 1 + .12 * math.sin(t * 10); f = skia.Path(); f.moveTo(-30, -140); f.quadTo(-40, -220 * fl, 0, -270 * fl); f.quadTo(42, -210 * fl, 30, -140); f.close(); shape(c, f, '#FF9A3C', lw * .7)
    c.restore()


# ---------------------------------------------------------------- roles (English id -> look)
# colour helpers
BLK, NAVY, GRY = '#1E1C24', '#27406E', '#6A6A74'
ROLES2 = {
    # --- crime ---
    'thief': dict(outfit='striped', color='#F2F2EE', stripe='#1E1C24', mask='bandit', hat='beanie', hat_col='#1E1C24', item='moneybag'),
    'burglar': dict(outfit='hoodie2', color='#2A2A32', hat='beanie', hat_col='#1E1C24', mask='bandit', item='crowbar', item_l='flashlight'),
    'robber': dict(outfit='jacket', color='#2A2A32', mask='balaclava', item='pistol', item_l='bag'),
    'bandit': dict(outfit='tunic', color='#6A4A32', hat='cowboy', hat_col='#6A4A32', mask='bandana', item='pistol'),
    'masked': dict(outfit='jacket', color='#1E1C24', mask='balaclava'),
    'pickpocket': dict(outfit='jacket', color='#5A4A3A', hat='flat_cap', hat_col='#4A4036', item='cash'),
    'gangster': dict(outfit='pinstripe', color='#23232E', hat='fedora', hat_col='#23232E', hat_band='#F4EFE2', moustache=True, item='cash'),
    'mafia': dict(outfit='pinstripe', color='#1E1C24', hat='fedora', hat_col='#1E1C24', hat_band='#8A1F2A', sunglasses=True, item='briefcase'),
    'criminal': dict(outfit='jumpsuit', color='#E8761E', stubble=True, item='handcuffs'),
    'prisoner': dict(outfit='jumpsuit', color='#E8761E', stubble=True, hair='short'),
    'convict': dict(outfit='striped', color='#F2F2EE', stripe='#1E1C24', hat='flat_cap', hat_col='#F2F2EE', stubble=True),
    'suspect': dict(outfit='hoodie2', color='#4A4A56', hat='hood', hat_col='#4A4A56', stubble=True, item='handcuffs'),
    'smuggler': dict(outfit='jacket', color='#5A4A3A', hat='flat_cap', hat_col='#3A3228', sunglasses=True, item='box', stubble=True),
    'scammer': dict(outfit='pinstripe', color='#6A2E3A', moustache=True, sunglasses=True, hair='slick', item='cash'),
    'hacker': dict(outfit='hoodie', color='#2A2A32', hat='hood', hat_col='#2A2A32', glasses=True, item='laptop'),
    'kidnapper': dict(outfit='jacket', color='#1E1C24', mask='balaclava'),
    'assassin': dict(outfit='trench', color='#1A1A22', hat='fedora', hat_col='#1A1A22', sunglasses=True, item='dagger'),
    'ninja': dict(outfit='ninja', color='#1A1A22', mask='ninja', item='dagger'),
    'pirate': dict(outfit='uniform', color='#7A2A2A', trim='#C9A04A', hat='tricorn', hat_col='#1E1C24', eyepatch=True, beard=True, item='sword'),
    'villain': dict(outfit='cloak', color='#2A1E3A', cape='#5A1A2A', scar=True, moustache=True, item='dagger'),
    'ancient_thief': dict(outfit='robe', color='#2A2A32', hat='shemagh', hat_col='#2A2A32', hat_band='#2A2A32', mask='bandana', mask_col='#2A2A32', item='dagger'),
    # --- security / military ---
    'jailer': dict(outfit='guard', color='#4A5260', hat='police_cap', hat_col='#3A4250', item='key', item_l='baton'),
    'prison_guard': dict(outfit='guard', color='#4A5260', hat='police_cap', hat_col='#3A4250', item='key'),
    'soldier': dict(outfit='camo', color='#6A7A4A', hat='helmet', hat_col='#4A5A32', plume=False, item='rifle'),
    'sniper': dict(outfit='camo', color='#5A6A3A', hat='bandana', hat_col='#4A5A32', item='rifle', item_l='binoculars'),
    'commando': dict(outfit='vest', color='#2A2E26', hat='helmet', hat_col='#2A2E26', plume=False, mask='balaclava', item='rifle'),
    'swat': dict(outfit='vest', color='#22262E', shirt='#2A2A32', hat='helmet', hat_col='#22262E', plume=False, mask='balaclava', item='rifle'),
    'officer': dict(outfit='uniform', color='#4A5A3A', trim='#C9A04A', hat='peaked_cap', hat_col='#4A5A3A', item_l='binoculars'),
    'general': dict(outfit='uniform', color='#3E4A32', trim='#E8B84A', hat='peaked_cap', hat_col='#3E4A32', moustache=True, item='map'),
    'commander': dict(outfit='uniform', color='#2F3A4A', trim='#E8B84A', hat='peaked_cap', hat_col='#2F3A4A', item='map'),
    'traffic_police': dict(outfit='police', color='#E8E4D6', shirt='#2A2A32', hat='police_cap', hat_col='#E8E4D6', item='whistle', item_l='flashlight'),
    'plainclothes': dict(outfit='jacket', color='#3A3E4A', sunglasses=True, item='id_card', item_l='radio'),
    'bodyguard': dict(outfit='suit', color='#16141A', sunglasses=True, item_l='radio', stubble=True),
    'spy': dict(outfit='trench', color='#2A2E3A', hat='fedora', hat_col='#2A2E3A', sunglasses=True, item='phone'),
    'border_guard': dict(outfit='guard', color='#5A6A4A', hat='peaked_cap', hat_col='#5A6A4A', item='id_card'),
    'sheriff': dict(outfit='jacket', color='#8A6A44', hat='cowboy', hat_col='#8A6A44', moustache=True, item='badge'),
    'cowboy': dict(outfit='jacket', color='#6A4A32', hat='cowboy', hat_col='#8A6A44', moustache=True, item='rope'),
    # --- history / royalty / Gulf ---
    'king': dict(outfit='cloak', color='#7A1F2A', cape='#7A1F2A', hat='crown', beard=True, item='sceptre'),
    'queen': dict(outfit='dress', color='#7A3A8A', hat='crown', hair='long', item='sceptre'),
    'vizier': dict(outfit='robe', color='#2F4A7A', hat='turban', hat_col='#E8E0C8', beard=True, item='scroll'),
    'knight': dict(outfit='armor', color='#A9B0BE', hat='helmet', hat_col='#A9B0BE', item='sword', item_l='shield'),
    'warrior': dict(outfit='armor', color='#8A6A4A', hat='helmet', hat_col='#8A6A4A', plume=False, item='spear', item_l='shield'),
    'archer': dict(outfit='tunic', color='#4A6A3A', hat='hood', hat_col='#4A6A3A', item='bow'),
    'viking': dict(outfit='tunic', color='#6A4A32', hat='helmet', hat_col='#8A8E9A', plume=False, beard=True, item='axe', item_l='shield'),
    'sheikh': dict(outfit='thobe', color='#F6F2E8', bisht='#4A3A2A', trim='#D9A940', hat='ghutra', beard=True),
    'bedouin': dict(outfit='thobe', color='#D8C8A4', hat='shemagh', hat_col='#F6F2E8', hat_band='#B42A2E', stubble=True, item='staff'),
    'gulf_man': dict(outfit='thobe', color='#F6F2E8', hat='ghutra', beard=True),
    'falconer': dict(outfit='thobe', color='#D8C8A4', hat='shemagh', hat_col='#F6F2E8', hat_band='#B42A2E', item='falcon'),
    'pearl_diver': dict(outfit='tunic', color='#4A6A8A', hat='headband', stubble=True, item='box'),
    'coffee_server': dict(outfit='thobe', color='#F6F2E8', hat='ghutra', item='dallah', item_l='cup'),
    'oud_player': dict(outfit='thobe', color='#F6F2E8', hat='ghutra', item='oud'),
    'scholar': dict(outfit='robe', color='#2F4A3A', hat='turban', hat_col='#F6F2E8', beard=True, item='book'),
    'caliph': dict(outfit='robe', color='#F6F2E8', bisht='#2F4A3A', trim='#D9A940', hat='turban', hat_col='#F6F2E8', beard=True, item='sceptre'),
    'merchant': dict(outfit='robe', color='#8A5A32', hat='turban', hat_col='#C8A460', moustache=True, item='moneybag'),
    'trader': dict(outfit='robe', color='#6A4A3A', hat='shemagh', hat_col='#F6F2E8', item='scroll'),
    'slave_trader': dict(outfit='robe', color='#6A4A3A', hat='turban', hat_col='#7A5A3A', moustache=True),
    'caravan_man': dict(outfit='robe', color='#B8A47A', hat='shemagh', hat_col='#F6F2E8', hat_band='#7E1C24', item='staff'),
    'pharaoh': dict(outfit='tunic', color='#F4EFE2', hat='crown', hat_col='#E8B84A', item='sceptre'),
    'roman': dict(outfit='tunic', color='#F4EFE2', hat='helmet', hat_col='#C9A04A', item='sword', item_l='shield'),
    'gladiator': dict(outfit='armor', color='#8A6A4A', metal='#8A6A4A', hat='helmet', hat_col='#9AA0B0', plume=False, item='sword', item_l='shield'),
    'monk': dict(outfit='robe', color='#8A5A32', hat='hood', hat_col='#8A5A32', item='book'),
    'wizard': dict(outfit='robe', color='#3A2F6A', hat='wizard', hat_col='#3A2F6A', beard=True, item='wand'),
    'magician': dict(outfit='pinstripe', color='#1A1A22', hat='top_hat', hat_col='#1A1A22', moustache=True, item='wand'),
    'prophet_era_man': dict(outfit='robe', color='#E8E0C8', hat='shemagh', hat_col='#E8E0C8', beard=True, item='staff'),
    'explorer': dict(outfit='jacket', color='#B8A47A', hat='safari', item='telescope', item_l='map'),
    'captain': dict(outfit='uniform', color='#1E2A4A', trim='#E8B84A', hat='peaked_cap', hat_col='#1E2A4A', beard=True, item='telescope'),
    'sailor': dict(outfit='tunic', color='#E8E8F0', belt='#1E2A4A', hat='beanie', hat_col='#1E2A4A', item='rope'),
    'fisherman': dict(outfit='overalls', color='#C9B27A', bib='#4A6A3A', shirt='#8A7A5A', hat='straw', stubble=True, item='fish'),
    # --- trades / public ---
    'engineer': dict(outfit='hivis', color='#2F5A9A', hat='hardhat', hat_col='#F2F2EE', glasses=True, item='clipboard'),
    'builder': dict(outfit='overalls', color='#C9B27A', bib='#3A5A8A', shirt='#E8761E', hat='hardhat', hat_col='#F2B01E', item='hammer'),
    'mechanic': dict(outfit='overalls', color='#4A5A7A', bib='#4A5A7A', shirt='#8A8E9A', hat='flat_cap', hat_col='#2A2A32', item='wrench'),
    'miner': dict(outfit='overalls', color='#6A6A74', bib='#4A4A54', shirt='#8A6A44', hat='hardhat', hat_col='#E8B84A', item='pickaxe'),
    'gardener': dict(outfit='overalls', color='#7AA05A', bib='#3A5A8A', shirt='#E8E0C8', hat='straw', item='shovel'),
    'cleaner': dict(outfit='hivis', color='#2F7AC8', hat='flat_cap', hat_col='#2F7AC8', item='broom'),
    'delivery': dict(outfit='jacket', color='#E8761E', hat='cap', hat_col='#E8761E', item='box'),
    'driver': dict(outfit='jacket', color='#3A4A5A', hat='flat_cap', hat_col='#2A2E3A', sunglasses=True),
    'waiter': dict(outfit='apron', color='#F4EFE2', apron='#16141A', hair='slick', item='tray'),
    'barista': dict(outfit='apron', color='#E8E0D0', apron='#5A3A2A', hat='beret', hat_col='#5A3A2A', item='cup'),
    'baker': dict(outfit='apron', color='#F4EFE2', apron='#F4F0E6', hat='chef', item='box'),
    'butcher': dict(outfit='apron', color='#F4EFE2', apron='#E8E0D8', hat='flat_cap', hat_col='#F4F0E6', moustache=True, item='knife'),
    'vendor': dict(outfit='apron', color='#C8A460', apron='#7A5A3A', hat='flat_cap', hat_col='#7A5A3A', item='box'),
    'shopkeeper': dict(outfit='sweater', color='#5A6A8A', glasses=True, moustache=True, item='coin'),
    'pharmacist': dict(outfit='labcoat', color='#F2F4F8', glasses=True, item='test_tube'),
    'dentist': dict(outfit='scrubs', color='#6AB8D8', mask='surgical', hat='scrub_cap', hat_col='#6AB8D8', glasses=True),
    'surgeon': dict(outfit='scrubs', color='#4FB3A8', mask='surgical', hat='scrub_cap', hat_col='#4FB3A8', item='syringe'),
    'vet': dict(outfit='labcoat', color='#F2F4F8', item='stethoscope', stubble=True),
    'mad_scientist': dict(outfit='labcoat', color='#F2F4F8', hair='curly', hair_col='#D8D8E0', glasses=True, item='test_tube'),
    'hazmat': dict(outfit='hazmat', color='#E8D030', mask='gas', item='test_tube'),
    'student': dict(outfit='hoodie', color='#4A7AB8', item='book', item_l='bag'),
    'schoolboy': dict(outfit='tshirt', color='#4A7AB8', item_l='bag', item='pen'),
    'principal': dict(outfit='suit', color='#4A3A3A', glasses=True, item='ruler'),
    'professor': dict(outfit='sweater', color='#6A5A4A', glasses=True, beard=True, hair='bald', item='book'),
    'artist': dict(outfit='apron', color='#E8E0D0', apron='#B04A6A', hat='beret', hat_col='#2A2A32', moustache=True, item='paintbrush'),
    'musician': dict(outfit='jacket', color='#5A2A6A', hair='long', item='guitar'),
    'singer': dict(outfit='jacket', color='#C8242C', sunglasses=True, item='microphone'),
    'photographer': dict(outfit='jacket', color='#6A6A5A', item='camera'),
    'cameraman': dict(outfit='jacket', color='#2A2A32', hat='cap', hat_col='#2A2A32', item='camera'),
    'anchor': dict(outfit='suit', color='#2A3A5A', item='microphone'),
    'politician': dict(outfit='suit', color='#2A2E3E', hair='slick', item='scroll'),
    'president': dict(outfit='suit', color='#16141A', hair='slick', item='pen'),
    'ceo': dict(outfit='suit', color='#2E3446', hair='slick', glasses=True, item='phone'),
    'accountant': dict(outfit='sweater', color='#7A8A6A', glasses=True, item='notebook'),
    'secretary': dict(outfit='suit', color='#6A5A7A', hair='bun', glasses=True, item='clipboard'),
    'programmer': dict(outfit='hoodie', color='#3A3A4A', glasses=True, item='laptop'),
    'bankrobber_victim': dict(outfit='suit', color='#3A4660', item='briefcase'),
    'old_man': dict(outfit='sweater', color='#7A6A5A', hair='bald', beard=True, hair_col='#D8D8E0', item='cane', glasses=True),
    'old_woman': dict(outfit='dress', color='#8A6A7A', hair='bun', hair_col='#D8D8E0', item='cane', glasses=True),
    'beggar': dict(outfit='tunic', color='#6A5A48', hat='flat_cap', hat_col='#4A4036', stubble=True, item='cup'),
    'traveler': dict(outfit='jacket', color='#5A7A8A', hat='cap', hat_col='#2A3A4A', item='bag', item_l='ticket'),
    'tourist': dict(outfit='tshirt', color='#E8761E', hat='safari', sunglasses=True, item='camera', item_l='map'),
    'athlete': dict(outfit='tshirt', color='#2F7AC8', hat='headband', item='trophy'),
    'referee': dict(outfit='tshirt', color='#16141A', item='whistle'),
    'coach': dict(outfit='jacket', color='#C8242C', hat='cap', hat_col='#C8242C', item='whistle'),
    'doctor_mask': dict(outfit='labcoat', color='#F2F4F8', mask='surgical', glasses=True, item='stethoscope'),
}
ROLE_AR2 = {
    'حرامي': 'thief', 'لص': 'thief', 'سارق': 'thief', 'لصوص': 'thief', 'نشال': 'pickpocket', 'سارق منازل': 'burglar', 'مقتحم': 'burglar', 'مجرم': 'criminal', 'مطلوب': 'criminal',
    'سجين': 'prisoner', 'محكوم': 'convict', 'متهم': 'suspect', 'مشتبه': 'suspect', 'مشتبه به': 'suspect', 'مهرب': 'smuggler', 'مهرّب': 'smuggler', 'محتال': 'scammer', 'نصاب': 'scammer',
    'هاكر': 'hacker', 'مخترق': 'hacker', 'خاطف': 'kidnapper', 'قاتل': 'assassin', 'قاتل مأجور': 'assassin', 'نينجا': 'ninja', 'قرصان': 'pirate', 'شرير': 'villain', 'عصابة': 'gangster',
    'زعيم عصابة': 'mafia', 'مافيا': 'mafia', 'قاطع طريق': 'bandit', 'ملثم': 'masked', 'لص مسلح': 'robber', 'سطو': 'robber', 'لص قديم': 'ancient_thief',
    'سجان': 'jailer', 'سجّان': 'jailer', 'حارس سجن': 'prison_guard', 'جندي': 'soldier', 'عسكري': 'soldier', 'قناص': 'sniper', 'كوماندوز': 'commando', 'قوات خاصة': 'swat',
    'ضابط': 'officer', 'جنرال': 'general', 'لواء': 'general', 'قائد': 'commander', 'شرطي مرور': 'traffic_police', 'مباحث': 'plainclothes', 'حارس شخصي': 'bodyguard',
    'جاسوس': 'spy', 'حرس حدود': 'border_guard', 'شريف': 'sheriff', 'كاوبوي': 'cowboy',
    'ملك': 'king', 'ملكة': 'queen', 'وزير': 'vizier', 'فارس': 'knight', 'محارب': 'warrior', 'رامي': 'archer', 'رام': 'archer', 'فايكنغ': 'viking', 'شيخ': 'sheikh', 'بدوي': 'bedouin',
    'خليجي': 'gulf_man', 'صقار': 'falconer', 'غواص': 'pearl_diver', 'مقهوي': 'coffee_server', 'عازف عود': 'oud_player', 'عالم دين': 'scholar', 'خليفة': 'caliph',
    'تاجر': 'merchant', 'تاجر قديم': 'trader', 'تاجر عبيد': 'slave_trader', 'قافلة': 'caravan_man', 'رجل قافلة': 'caravan_man', 'فرعون': 'pharaoh', 'روماني': 'roman', 'مصارع': 'gladiator',
    'راهب': 'monk', 'ساحر': 'wizard', 'مشعوذ': 'magician', 'رجل قديم': 'prophet_era_man', 'مستكشف': 'explorer', 'قبطان': 'captain', 'بحار': 'sailor', 'صياد': 'fisherman', 'صياد سمك': 'fisherman',
    'مهندس': 'engineer', 'بناء': 'builder', 'ميكانيكي': 'mechanic', 'عامل منجم': 'miner', 'منجم': 'miner', 'بستاني': 'gardener', 'عامل نظافة': 'cleaner', 'مندوب': 'delivery', 'توصيل': 'delivery',
    'سائق': 'driver', 'نادل': 'waiter', 'جرسون': 'waiter', 'باريستا': 'barista', 'خباز': 'baker', 'جزار': 'butcher', 'بائع': 'vendor', 'بياع': 'vendor', 'صاحب محل': 'shopkeeper',
    'صيدلي': 'pharmacist', 'طبيب اسنان': 'dentist', 'طبيب أسنان': 'dentist', 'جراح': 'surgeon', 'بيطري': 'vet', 'عالم مجنون': 'mad_scientist', 'مواد خطرة': 'hazmat',
    'طالب': 'student', 'تلميذ': 'schoolboy', 'مدير مدرسة': 'principal', 'بروفيسور': 'professor', 'استاذ': 'professor', 'أستاذ': 'professor', 'فنان': 'artist', 'رسام': 'artist',
    'موسيقي': 'musician', 'مغني': 'singer', 'مصور': 'photographer', 'مصور تلفزيوني': 'cameraman', 'مذيع': 'anchor', 'سياسي': 'politician', 'رئيس': 'president',
    'مدير': 'ceo', 'مدير تنفيذي': 'ceo', 'محاسب': 'accountant', 'سكرتيرة': 'secretary', 'مبرمج': 'programmer', 'عجوز': 'old_man', 'جد': 'old_man', 'جدة': 'old_woman', 'عجوزة': 'old_woman',
    'متسول': 'beggar', 'شحات': 'beggar', 'مسافر': 'traveler', 'سائح': 'tourist', 'رياضي': 'athlete', 'لاعب': 'athlete', 'حكم': 'referee', 'مدرب': 'coach',
}
