"""PRO 4.26: Yemeni dress for the puppets, called from kit.draw_char.

Look keys (any role):
  "jambiya": true | "#8A5A32"      the curved dagger in its upright sheath at the front of a wide embroidered belt
  "jacket_over": "#3A3A40"         an open suit jacket worn over the thobe (Yemeni style): the thobe shows down the middle
  "maawaz": "#4A5A6A"              the wrap-around kilt (ma'awaz) to mid-shin, striped, with a border band
  hat "shal"                       the Yemeni head wrap: a patterned scarf wound low round the head with a short tail
                                   ("hat_col" the cloth, "hat_band" the pattern)
Same style rules as the rest of the kit: one ink line, flat fills."""
import skia
from .kit import fp, ink, shape, rect, circ, shade, INK


def maawaz(c, spec, lw, BODY_BOT):
    """Behind the body: the kilt from the waist to mid-shin."""
    col = spec['maawaz'] if isinstance(spec.get('maawaz'), str) else '#4A5A6A'; hem = -58
    sk = skia.Path(); sk.moveTo(-80, BODY_BOT - 50); sk.lineTo(80, BODY_BOT - 50); sk.lineTo(94, hem); sk.lineTo(-94, hem); sk.close()
    shape(c, sk, col, lw); c.save(); c.clipPath(sk, doAntiAlias=True)
    for i in range(-5, 6): c.drawLine(i * 18, BODY_BOT - 50, i * 20, hem, ink(lw * .45, shade(col, .78), 200))
    c.drawRect(skia.Rect(-100, hem - 18, 100, hem), fp(shade(col, 1.35))); c.drawLine(-100, hem - 18, 100, hem - 18, ink(lw * .45))
    c.drawLine(30, BODY_BOT - 40, 40, hem, ink(lw * .6, shade(col, .6)))   # the wrap's overlap
    c.restore(); c.drawPath(sk, ink(lw))


def body_over(c, spec, lw, TOP, BOT, body):
    """Over the torso (inside the body outline): the open jacket, then the belt and the jambiya."""
    jc = spec.get('jacket_over')
    if jc:
        c.save(); c.clipPath(body, doAntiAlias=True)
        for sx in (-1, 1):
            p = skia.Path(); p.moveTo(sx * 30, TOP - 10); p.lineTo(sx * 120, TOP - 10); p.lineTo(sx * 120, BOT + 10); p.lineTo(sx * 26, BOT + 10)
            p.lineTo(sx * 26, TOP + 120); p.close(); c.drawPath(p, fp(jc)); c.drawPath(p, ink(lw * .7))
            lp = skia.Path(); lp.moveTo(sx * 30, TOP - 6); lp.lineTo(sx * 48, TOP + 70); lp.lineTo(sx * 26, TOP + 118); c.drawPath(lp, ink(lw * .6))
        c.restore()
    jb = spec.get('jambiya')
    if jb:
        by = BOT - 66; sc = jb if isinstance(jb, str) else '#8A5A32'
        c.save(); c.clipPath(body, doAntiAlias=True)
        rect(c, -120, by - 14, 120, by + 14, '#C9A35A', lw * .6)
        for i in range(-6, 7): circ(c, i * 17, by, 3.2, '#7A2A22', 0)
        c.restore()
        # the sheath: upright, its tip curling up and to the side (the classic J), the hilt above the belt
        sh = skia.Path(); sh.moveTo(-10, by - 6); sh.lineTo(-12, by + 34); sh.quadTo(-6, by + 62, 22, by + 52); sh.quadTo(34, by + 44, 30, by + 30)
        sh.quadTo(20, by + 42, 10, by + 34); sh.lineTo(10, by - 6); sh.close(); shape(c, sh, sc, lw * .7)
        c.drawLine(-11, by + 20, 11, by + 20, ink(lw * .45, '#E8C46A'))
        hl = skia.Path(); hl.addRRect(skia.RRect.MakeRectXY(skia.Rect(-9, by - 40, 9, by - 6), 6, 6)); shape(c, hl, '#E8DCC0', lw * .6)
        circ(c, 0, by - 42, 9, '#E8DCC0', lw * .6)


def hat_shal(c, spec, R, lw, face):
    """The Yemeni head wrap, wound low so the brows stay visible."""
    hc = spec.get('hat_col') if spec.get('hat_col') not in (None, '#2E2E38') else '#E9E2CF'
    pat = spec.get('hat_band') if spec.get('hat_band') not in (None, '#7E1C24') else '#8A3A2A'
    w = skia.Path(); w.addOval(skia.Rect(-R - 8, -R - 34, R + 8, -40))
    top = skia.Path(); top.addOval(skia.Rect(-R + 6, -R - 52, R - 6, -R + 8))
    cl = skia.Op(w, top, skia.PathOp.kUnion_PathOp); shape(c, cl, hc, lw)
    c.save(); c.clipPath(cl, doAntiAlias=True)
    for k in range(5):
        y = -R - 40 + k * 15
        q = skia.Path(); q.moveTo(-R - 10, y + 10); q.quadTo(0, y + 26, R + 10, y); c.drawPath(q, ink(lw * .55, pat, 210))
    c.restore(); c.drawPath(cl, ink(lw))
    tx = R - 10 if face >= 0 else -R + 10; sgn = 1 if face >= 0 else -1   # the tail, tucked at the side
    tl = skia.Path(); tl.moveTo(tx, -56); tl.lineTo(tx + sgn * 30, -30); tl.lineTo(tx + sgn * 18, 4); tl.lineTo(tx - sgn * 6, -40); tl.close(); shape(c, tl, hc, lw * .8)
