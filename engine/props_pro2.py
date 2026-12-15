"""PRO 3.0 graphic library, part 2: everyday objects, money & evidence, nature & animals, tools & equipment (see props_pro.py)."""
import math
import skia
from .kit import fp, ink, shape, rect, circ, oval, poly, line, shade, label, KALAM, MARKER, LW, INK
from .props_pro import R, P, Cc, wheel, windows, SKY, TIRE, GLASS, BRICK, CONC, WHITE, RED, BLUE, YEL, WOOD, GREEN


def _path(c, p, f, w=LW): shape(c, p, f, w)


# ============================================================== EVERYDAY OBJECTS
def ic_monitor(c, t, o): R(c, -110, -90, 110, 40, '#2A2A32', LW, r=10); R(c, -98, -78, 98, 28, o.get('screen', '#4FB3E8'), 0); R(c, -24, 40, 24, 66, '#8A8E9A', LW); R(c, -60, 66, 60, 78, '#8A8E9A', LW)
def ic_computer(c, t, o): R(c, -90, -100, 90, 10, '#C9CDD6', LW, r=8); R(c, -78, -88, 78, -2, '#4FB3E8', 0); R(c, -120, 36, 120, 70, '#B8BCC8', LW, r=6); [R(c, -104 + i * 34, 44, -78 + i * 34, 52, '#8A8E9A', 0) for i in range(7)]; R(c, -20, 10, 20, 36, '#8A8E9A', LW)
def ic_tv(c, t, o): R(c, -120, -80, 120, 50, '#3A3A44', LW, r=10); R(c, -106, -66, 106, 36, '#7AA0C8', 0); line(c, -40, 50, -60, 76, LW, INK); line(c, 40, 50, 60, 76, LW, INK); line(c, -20, -80, -50, -120, LW * .8, INK); line(c, 20, -80, 50, -120, LW * .8, INK)
def ic_wristwatch(c, t, o): R(c, -24, -130, 24, 130, '#3A3A44', LW); Cc(c, 0, 0, 62, '#F4EFE2', LW); Cc(c, 0, 0, 52, WHITE, LW * .4); line(c, 0, 0, 0, -34, LW, INK); line(c, 0, 0, 24, 8, LW, INK); [c.drawLine(40 * math.sin(i * math.pi / 6), -40 * math.cos(i * math.pi / 6), 48 * math.sin(i * math.pi / 6), -48 * math.cos(i * math.pi / 6), ink(3)) for i in range(12)]
def ic_suitcase(c, t, o): R(c, -110, -60, 110, 70, o.get('col', '#7A4A2E'), LW, r=14); R(c, -30, -84, 30, -60, '#7A4A2E', LW, r=8); R(c, -24, -4, 24, 18, YEL, LW * .7); line(c, -110, 4, 110, 4, LW * .8, INK); R(c, -80, 70, -60, 84, INK, 0); R(c, 60, 70, 80, 84, INK, 0)
def ic_glasses(c, t, o): c.drawCircle(-56, 0, 44, ink(LW * 1.3)); c.drawCircle(56, 0, 44, ink(LW * 1.3)); c.drawOval(skia.Rect(-100, -44, -12, 44), fp((180, 220, 250), 90)); c.drawOval(skia.Rect(12, -44, 100, 44), fp((180, 220, 250), 90)); line(c, -12, -6, 12, -6, LW * 1.2, INK); line(c, -100, -6, -140, -20, LW, INK); line(c, 100, -6, 140, -20, LW, INK)
def ic_folder(c, t, o): P(c, [(-110, 70), (-110, -60), (-30, -60), (-10, -40), (110, -40), (110, 70)], '#E8C050', LW); R(c, -100, -30, 100, 70, '#F2D470', LW)
def ic_chair(c, t, o): R(c, -60, -110, 60, -10, WOOD, LW, r=10); R(c, -70, -10, 70, 20, '#B07A4A', LW); line(c, -56, 20, -64, 100, LW * 1.4, INK); line(c, 56, 20, 64, 100, LW * 1.4, INK); line(c, -56, -10, -50, 100, LW * 1.1, INK) if False else None
def ic_table(c, t, o): R(c, -130, -20, 130, 6, '#B07A4A', LW); line(c, -110, 6, -110, 100, LW * 1.6, INK); line(c, 110, 6, 110, 100, LW * 1.6, INK); R(c, -110, 40, 110, 50, '#8A5A32', LW * .6)
def ic_bed(c, t, o): R(c, -140, 0, 140, 50, '#B07A4A', LW); R(c, -130, -30, 130, 4, '#E8E8F0', LW, r=8); R(c, -130, -30, -40, -6, WHITE, LW * .7, r=10); R(c, -40, -30, 130, 4, o.get('col', '#4F7AC8'), LW * .8); R(c, -148, -80, -128, 80, '#8A5A32', LW); R(c, 128, -30, 148, 80, '#8A5A32', LW)
def ic_sofa(c, t, o): R(c, -130, -50, 130, 20, o.get('col', '#7A5AA8'), LW, r=22); R(c, -150, -10, -110, 60, shade(o.get('col', '#7A5AA8'), .85), LW, r=14); R(c, 110, -10, 150, 60, shade(o.get('col', '#7A5AA8'), .85), LW, r=14); R(c, -110, 10, 110, 60, shade(o.get('col', '#7A5AA8'), 1.15), LW, r=10); line(c, 0, 10, 0, 60, LW * .6, INK)
def ic_lamp(c, t, o): P(c, [(-50, -60), (50, -60), (74, -130), (-74, -130)], '#F4E0A0', LW); line(c, 0, -60, 0, 70, LW * 1.4, INK); R(c, -40, 70, 40, 84, '#8A5A32', LW); c.drawOval(skia.Rect(-140, -130, 140, 20), fp('#FFE9A0', 30, blur=18))
def ic_door(c, t, o): R(c, -60, -130, 60, 80, o.get('col', WOOD), LW); R(c, -40, -110, 40, -20, shade(o.get('col', WOOD), 1.12), LW * .6); R(c, -40, 0, 40, 60, shade(o.get('col', WOOD), 1.12), LW * .6); Cc(c, 40, 0, 7, YEL, LW * .6)
def ic_window(c, t, o): R(c, -80, -90, 80, 90, '#8A5A32', LW); R(c, -68, -78, 68, 78, SKY, LW * .6); line(c, 0, -78, 0, 78, LW * .9, '#8A5A32'); line(c, -68, 0, 68, 0, LW * .9, '#8A5A32')
def ic_cup(c, t, o): P(c, [(-50, -50), (50, -50), (40, 60), (-40, 60)], WHITE, LW); c.drawArc(skia.Rect(30, -30, 80, 30), -90, 180, False, ink(LW)); R(c, -46, -50, 46, -30, '#6A3A1E', 0); [Cc(c, -18 + i * 22, -80 - 8 * math.sin(t * 3 + i), 8, (255, 255, 255, 120) if False else '#E8E8F0', LW * .3) for i in range(2)]
def ic_umbrella(c, t, o): p = skia.Path(); p.moveTo(-130, 0); p.cubicTo(-130, -110, 130, -110, 130, 0); p.quadTo(90, -20, 65, 0); p.quadTo(40, -20, 0, 0); p.quadTo(-40, -20, -65, 0); p.quadTo(-90, -20, -130, 0); _path(c, p, o.get('col', RED)); line(c, 0, 0, 0, 90, LW * 1.2, INK); c.drawArc(skia.Rect(-22, 70, 22, 114), 0, 180, False, ink(LW * 1.2))
def ic_handbag(c, t, o): R(c, -90, -30, 90, 70, o.get('col', '#B04A7A'), LW, r=16); c.drawArc(skia.Rect(-50, -90, 50, -10), 180, 180, False, ink(LW * 1.2)); R(c, -16, -6, 16, 14, YEL, LW * .6)
def ic_wallet(c, t, o): R(c, -100, -60, 100, 60, '#6A3A24', LW, r=14); R(c, 40, -20, 100, 20, '#8A5A32', LW, r=8); Cc(c, 70, 0, 7, YEL, LW * .5); line(c, -90, -40, 90, -40, LW * .5, '#4A2A14')
def ic_key_pro(c, t, o): Cc(c, -70, 0, 40, YEL, LW); Cc(c, -70, 0, 16, '#FFFFFF', LW * .6); R(c, -34, -8, 110, 8, YEL, LW); R(c, 70, 8, 84, 36, YEL, LW * .8); R(c, 94, 8, 108, 28, YEL, LW * .8)
def ic_phone_pro(c, t, o): R(c, -50, -110, 50, 110, '#2A2A32', LW, r=18); R(c, -42, -88, 42, 84, o.get('screen', '#4FB3E8'), 0); Cc(c, 0, 98, 6, '#8A8E9A', LW * .4)
def ic_newspaper_icon(c, t, o): R(c, -110, -80, 110, 80, '#F0EBDD', LW); R(c, -96, -66, 96, -36, '#2A2A32', 0); [line(c, -96 + 100 * (i % 2), -20 + 22 * (i // 2), -10 + 100 * (i % 2) + 10, -20 + 22 * (i // 2), 4, '#8E8878') for i in range(6)]; R(c, 6, -20, 96, 50, '#B8BCC8', LW * .5)
def ic_book_stack(c, t, o): [R(c, -90 + 6 * i, 40 - i * 36, 90 - 4 * i, 6 - i * 36, col, LW) for i, col in enumerate(('#B04A3A', '#3A6AB8', '#4FA86A', '#F2C14E'))]
def ic_trophy_pro(c, t, o): p = skia.Path(); p.moveTo(-60, -80); p.lineTo(60, -80); p.cubicTo(60, 10, 30, 30, 0, 30); p.cubicTo(-30, 30, -60, 10, -60, -80); _path(c, p, YEL); line(c, 0, 30, 0, 66, LW * 1.4, INK); R(c, -40, 66, 40, 84, '#8A5A32', LW); c.drawArc(skia.Rect(-100, -74, -40, -10), 90, 180, False, ink(LW)); c.drawArc(skia.Rect(40, -74, 100, -10), -90, 180, False, ink(LW))
def ic_clipboard(c, t, o): R(c, -80, -110, 80, 110, '#B07A4A', LW, r=8); R(c, -64, -90, 64, 96, '#F4EFE2', LW * .6); R(c, -28, -120, 28, -96, '#8A8E9A', LW); [line(c, -46, -50 + i * 30, 46, -50 + i * 30, 4, '#8E8878') for i in range(5)]
def ic_microphone_pro(c, t, o): oval(c, -34, -110, 34, -20, '#3A3A44', LW); [line(c, -30, -90 + i * 14, 30, -90 + i * 14, 2.5, '#8A8E9A') for i in range(5)]; R(c, -14, -20, 14, 70, '#8A8E9A', LW); R(c, -40, 70, 40, 84, '#3A3A44', LW)
def ic_cctv(c, t, o): R(c, -100, -60, 30, 20, '#C9CDD6', LW, r=12); P(c, [(30, -52), (90, -80), (90, 40), (30, 12)], '#8A8E9A', LW); Cc(c, 90, -20, 18, '#1E1C24', LW); Cc(c, 90, -20, 7, '#C8242C' if int(t * 2) % 2 == 0 else '#6A1A1E', 0); line(c, -100, 0, -130, 40, LW * 1.4, INK); R(c, -150, 34, -110, 48, '#8A8E9A', LW)
def ic_traffic_cone(c, t, o): P(c, [(-24, -110), (24, -110), (60, 60), (-60, 60)], '#E8761E', LW); P(c, [(-35, -50), (35, -50), (42, -20), (-42, -20)], WHITE, LW * .6); R(c, -76, 56, 76, 76, '#C85A14', LW)
def ic_gift_box(c, t, o): R(c, -80, -30, 80, 70, o.get('col', RED), LW); R(c, -90, -56, 90, -26, shade(o.get('col', RED), 1.15), LW); R(c, -14, -56, 14, 70, YEL, LW * .6)


# ============================================================== MONEY & EVIDENCE
def ic_banknote(c, t, o): R(c, -120, -60, 120, 60, '#8FD08A', LW, r=8); R(c, -104, -46, 104, 46, '#A8DE9E', LW * .5); Cc(c, 0, 0, 30, '#7AC078', LW * .7); label(c, '$', 0, 16, 56, '#2F6A3A', font=MARKER, align='center', stroke=0, skew=0); [Cc(c, sx * 84, 0, 10, '#7AC078', LW * .5) for sx in (-1, 1)]
def ic_cash_stack(c, t, o): [R(c, -100, 40 - i * 36, 100, 40 - i * 36 + 32, '#8FD08A' if i % 2 == 0 else '#A8DE9E', LW, r=4) for i in range(4)]; R(c, -22, -100, 22, 74, '#E8C050', LW * .7)
def ic_safe(c, t, o): R(c, -100, -100, 100, 80, '#6A6E7C', LW, r=10); R(c, -80, -80, 80, 60, '#8A8E9A', LW * .8, r=6); Cc(c, 10, -10, 34, '#B8BCC8', LW); Cc(c, 10, -10, 8, INK, 0); [line(c, 10 + 26 * math.cos(i * math.pi / 2), -10 + 26 * math.sin(i * math.pi / 2), 10 + 36 * math.cos(i * math.pi / 2), -10 + 36 * math.sin(i * math.pi / 2), 4, INK) for i in range(4)]; R(c, -70, -30, -56, 10, '#3A3A44', LW * .5); R(c, -90, 80, -60, 96, INK, 0); R(c, 60, 80, 90, 96, INK, 0)
def ic_cash_case(c, t, o): R(c, -110, -60, 110, 70, '#2A2A32', LW, r=10); R(c, -90, -44, 90, 0, '#8FD08A', LW * .6); [line(c, -90, -44 + 11 * i, 90, -44 + 11 * i, 2.5, '#6AB070') for i in range(1, 4)]; R(c, -90, 6, 90, 54, '#3A3A44', LW * .6); R(c, -22, 14, 22, 34, YEL, LW * .6); R(c, -34, -84, 34, -60, '#2A2A32', LW, r=8)
def ic_receipt_icon(c, t, o): P(c, [(-70, -120), (70, -120), (70, 110), (46, 98), (24, 110), (0, 98), (-24, 110), (-46, 98), (-70, 110)], WHITE, LW); [line(c, -48, -86 + i * 28, 48 if i % 2 else 20, -86 + i * 28, 4, '#8E8878') for i in range(6)]
def ic_contract(c, t, o): R(c, -80, -110, 80, 110, '#F4EFE2', LW); [line(c, -56, -76 + i * 26, 56, -76 + i * 26, 4, '#8E8878') for i in range(5)]; line(c, -50, 76, -10, 58, 5, '#2F4A8A'); Cc(c, 50, 76, 20, RED, LW * .7)
def ic_photo(c, t, o): R(c, -100, -80, 100, 90, WHITE, LW); R(c, -86, -66, 86, 52, '#9AC8E8', LW * .6); P(c, [(-86, 52), (-30, -10), (10, 30), (40, 0), (86, 52)], '#5FA86A', LW * .6); Cc(c, 50, -34, 14, YEL, LW * .5)
def ic_fingerprint(c, t, o):
    for i in range(1, 8): c.drawArc(skia.Rect(-14 * i, -14 * i - 10, 14 * i, 14 * i - 10), 190 + (i % 2) * 20, 270 - (i % 3) * 14, False, ink(LW * .75, '#2F4A8A'))
    line(c, 0, -10, 0, 90, LW * .7, '#2F4A8A')
def ic_map_pro(c, t, o): P(c, [(-120, -70), (-40, -90), (40, -70), (120, -90), (120, 80), (40, 100), (-40, 80), (-120, 100)], '#EBDDB0', LW); line(c, -40, -90, -40, 80, LW * .6, '#B8A870'); line(c, 40, -70, 40, 100, LW * .6, '#B8A870'); c.drawPath(_dash(), ink(LW * .7, RED)) if False else None; Cc(c, 60, 20, 10, RED, LW * .6)
def ic_case_file(c, t, o): R(c, -90, -100, 90, 100, '#D8B070', LW); R(c, -90, -100, -20, -76, '#C09850', LW); R(c, -60, -50, 60, 30, WHITE, LW * .6); label(c, 'CASE', 0, 0, 44, '#C8242C', font=MARKER, align='center', stroke=0, skew=0, rot=-8) if False else None; R(c, -48, 46, 48, 58, '#8E8878', 0)
def ic_handcuffs(c, t, o): c.drawCircle(-60, 10, 50, ink(LW * 1.6, '#B8BCC8')); c.drawCircle(60, 10, 50, ink(LW * 1.6, '#B8BCC8')); c.drawCircle(-60, 10, 50, ink(LW * .4)); R(c, -16, -10, 16, 30, '#8A8E9A', LW * .8); [Cc(c, -60 + 120 * i, -40, 5, INK, 0) for i in range(2)]
def ic_evidence_bag(c, t, o): P(c, [(-70, -90), (70, -90), (80, 90), (-80, 90)], (230, 240, 250), LW); R(c, -70, -90, 70, -62, '#E8C050', LW * .7); Cc(c, 0, 10, 24, '#B0B4C0', LW * .7); line(c, 0, 10, 20, 40, LW * 1.2, INK)
def ic_gavel(c, t, o): c.save(); c.rotate(-30); R(c, -80, -50, 40, 10, '#8A5A32', LW, r=8); R(c, -20, -64, -6, 24, '#6A4020', LW * .6); R(c, -80, 10, -66, 90, '#B07A4A', LW * .8) if False else None; line(c, -20, 30, -20, 120, LW * 2.2, INK); line(c, -20, 30, -20, 120, LW * 1.2, '#B07A4A'); c.restore(); R(c, 30, 70, 130, 90, '#8A5A32', LW)
def ic_scales(c, t, o): line(c, 0, 90, 0, -90, LW * 1.4, INK); line(c, -100, -60, 100, -60, LW * 1.4, INK); [line(c, sx * 100, -60, sx * 100 - sx * 30, 10, LW * .8, INK) for sx in (-1, 1)]; [line(c, sx * 100, -60, sx * 100 + sx * 30, 10, LW * .8, INK) for sx in (-1, 1)]; [oval(c, sx * 100 - 46, 6, sx * 100 + 46, 34, YEL, LW) for sx in (-1, 1)]; R(c, -40, 90, 40, 104, '#8A5A32', LW)
def ic_dollar(c, t, o): Cc(c, 0, 0, 90, YEL, LW); Cc(c, 0, 0, 72, '#F8D870', LW * .5); label(c, '$', 0, 40, 130, '#8A6A1E', font=MARKER, align='center', stroke=0, skew=0)
def ic_credit_card(c, t, o): R(c, -120, -76, 120, 76, o.get('col', '#2F4A8A'), LW, r=14); R(c, -120, -40, 120, -10, '#1E1C24', 0); R(c, -96, 14, -46, 42, YEL, LW * .6, r=5); R(c, -96, 54, 40, 62, '#B8BCC8', 0)


# ============================================================== NATURE & ANIMALS
def ic_pine(c, t, o): R(c, -16, 40, 16, 100, '#6A4A2E', LW); [P(c, [(-90 + 14 * i, 50 - 70 * i), (0, -34 - 70 * i + 40), (90 - 14 * i, 50 - 70 * i)], '#3A8A5A' if i % 2 == 0 else '#4FA86A', LW) for i in range(3)]
def ic_flower(c, t, o): line(c, 0, 100, 0, -10, LW * 1.4, '#3A8A4A'); [Cc(c, 44 * math.cos(i * 1.2566), -40 + 44 * math.sin(i * 1.2566), 26, o.get('col', '#FF6FA0'), LW * .8) for i in range(5)]; Cc(c, 0, -40, 20, YEL, LW * .8); P(c, [(0, 70), (50, 40), (14, 54)], '#4FA86A', LW * .7)
def ic_rocks(c, t, o): P(c, [(-130, 60), (-110, -20), (-60, -50), (-10, -10), (0, 60)], '#8A8E9A', LW); P(c, [(-20, 60), (10, -60), (60, -90), (110, -40), (130, 60)], '#A4A8B4', LW); P(c, [(-60, 60), (-30, 20), (10, 20), (40, 60)], '#B8BCC8', LW)
def ic_river(c, t, o):
    p = skia.Path(); p.moveTo(-60, -130); p.cubicTo(60, -80, -80, -10, 20, 40); p.cubicTo(70, 70, 40, 100, 90, 130); p.lineTo(150, 130); p.cubicTo(100, 90, 130, 60, 80, 20); p.cubicTo(-10, -40, 130, -70, 40, -130); p.close(); _path(c, p, '#5FB0E8')
def ic_lake(c, t, o): oval(c, -140, -50, 140, 70, '#5FB0E8', LW); [c.drawArc(skia.Rect(-60 + 50 * i, -10 + 10 * (i % 2), 0 + 50 * i, 20 + 10 * (i % 2)), 200, 140, False, ink(3, '#EAF6FF')) for i in range(3)]
def ic_bush(c, t, o): [Cc(c, x, y, r, '#4FA86A', LW) for x, y, r in ((-60, 20, 44), (0, -10, 56), (60, 20, 44))]; R(c, -90, 40, 90, 70, '#4FA86A', 0)
def ic_dog(c, t, o): R(c, -80, -20, 70, 40, '#C98A4A', LW, r=26); oval(c, 40, -70, 120, 0, '#C98A4A', LW); P(c, [(50, -64), (70, -100), (84, -60)], '#8A5A2A', LW); Cc(c, 104, -30, 7, INK, 0); oval(c, 100, -24, 134, -4, INK, LW * .5); [R(c, x, 36, x + 20, 90, '#C98A4A', LW) for x in (-70, -34, 20, 50)]; line(c, -80, -4, -118, -44, LW * 1.8, INK)
def ic_cat(c, t, o): oval(c, -80, -10, 60, 56, '#8A8E9A', LW); Cc(c, 70, -30, 40, '#8A8E9A', LW); P(c, [(40, -58), (46, -100), (68, -66)], '#8A8E9A', LW); P(c, [(72, -66), (94, -100), (100, -52)], '#8A8E9A', LW); [Cc(c, 60 + 20 * i, -34, 5, INK, 0) for i in range(2)]; c.drawArc(skia.Rect(-140, -60, -60, 30), 120, 180, False, ink(LW * 1.8, '#8A8E9A')); [R(c, x, 40, x + 18, 76, '#8A8E9A', LW) for x in (-60, 30)]
def ic_cow(c, t, o): R(c, -90, -40, 70, 40, WHITE, LW, r=22); [Cc(c, x, y, r, INK, 0) for x, y, r in ((-40, -10, 22), (20, 10, 18))]; oval(c, 50, -50, 120, 20, WHITE, LW); R(c, 84, -10, 124, 20, '#F0A0A0', LW * .7); P(c, [(60, -50), (64, -76), (78, -52)], YEL, LW * .7); [R(c, x, 36, x + 18, 90, WHITE, LW) for x in (-76, -40, 20, 46)]
def ic_sheep(c, t, o): [Cc(c, x, y, 38, '#F4F4F0', LW) for x, y in ((-50, -10), (0, -30), (50, -10), (-20, 20), (30, 20))]; oval(c, 60, -30, 120, 20, '#3A3A44', LW); [R(c, x, 40, x + 12, 90, '#3A3A44', LW) for x in (-50, -10, 20, 56)]
def ic_lion(c, t, o): Cc(c, 0, 0, 90, '#C97A2A', LW); Cc(c, 0, 10, 56, '#E8B04A', LW); [Cc(c, 24 * i, -6, 7, INK, 0) for i in (-1, 1)]; P(c, [(-8, 14), (8, 14), (0, 24)], '#C8602A', LW * .6); c.drawArc(skia.Rect(-22, 22, 0, 40), 0, 180, False, ink(LW * .7)); c.drawArc(skia.Rect(0, 22, 22, 40), 0, 180, False, ink(LW * .7))
def ic_bird(c, t, o): oval(c, -60, -30, 60, 50, o.get('col', '#4F9AE8'), LW); Cc(c, 56, -34, 28, o.get('col', '#4F9AE8'), LW); P(c, [(80, -36), (112, -28), (80, -22)], YEL, LW * .7); Cc(c, 62, -40, 5, INK, 0); P(c, [(-60, 10), (-120, 40), (-60, 30)], shade(o.get('col', '#4F9AE8'), .8), LW); P(c, [(-30, -10), (10, -70 + 12 * math.sin(t * 8)), (20, -10)], shade(o.get('col', '#4F9AE8'), .9), LW)
def ic_fish(c, t, o): oval(c, -90, -50, 70, 50, o.get('col', '#F29A3C'), LW); P(c, [(60, 0), (130, -50), (130, 50)], o.get('col', '#F29A3C'), LW); Cc(c, -50, -12, 8, WHITE, LW * .5); Cc(c, -48, -12, 3.5, INK, 0); P(c, [(-10, -48), (10, -80), (30, -44)], shade(o.get('col', '#F29A3C'), .8), LW * .7)
def ic_rabbit(c, t, o): oval(c, -60, -10, 60, 66, WHITE, LW); Cc(c, 56, -30, 34, WHITE, LW); oval(c, 38, -120, 58, -50, WHITE, LW); oval(c, 66, -112, 86, -48, WHITE, LW); oval(c, 43, -108, 53, -60, '#F0A0B0', 0); Cc(c, 66, -36, 5, INK, 0); Cc(c, 90, -26, 6, '#F0A0B0', 0); Cc(c, -64, 30, 14, WHITE, LW * .7)
def ic_duck(c, t, o): oval(c, -70, -10, 60, 60, YEL, LW); Cc(c, 50, -40, 34, YEL, LW); P(c, [(78, -42), (116, -36), (78, -28)], '#E8761E', LW * .7); Cc(c, 56, -48, 5, INK, 0); P(c, [(-70, 20), (-110, 0), (-70, 0)], '#E8B030', LW * .7)
def ic_cloud(c, t, o):
    p = skia.Path()
    for dx, dy, r in ((-70, 20, 44), (-20, -10, 60), (40, -4, 52), (84, 26, 36)): p.addCircle(dx, dy, r)
    p.addRect(skia.Rect(-110, 20, 120, 62)); c.drawPath(p, ink(LW * 2)); c.drawPath(p, fp('#F4F8FC'))
def ic_snowman(c, t, o): Cc(c, 0, 50, 56, WHITE, LW); Cc(c, 0, -22, 40, WHITE, LW); Cc(c, 0, -78, 28, WHITE, LW); P(c, [(0, -80), (30, -76), (0, -72)], '#E8761E', LW * .6); [Cc(c, sx * 10, -88, 3.5, INK, 0) for sx in (-1, 1)]; R(c, -24, -122, 24, -106, INK, LW * .6); R(c, -16, -150, 16, -122, INK, LW * .6)
def ic_sunflower(c, t, o): line(c, 0, 110, 0, -10, LW * 1.6, '#3A8A4A'); [Cc(c, 50 * math.cos(i * math.pi / 4), -40 + 50 * math.sin(i * math.pi / 4), 24, YEL, LW * .7) for i in range(8)]; Cc(c, 0, -40, 34, '#6A3A1E', LW)


# ============================================================== TOOLS & EQUIPMENT
def ic_hammer(c, t, o): c.save(); c.rotate(-35); R(c, -12, -40, 12, 130, '#B07A4A', LW); R(c, -64, -90, 54, -40, '#8A8E9A', LW, r=6); c.restore()
def ic_wrench(c, t, o): c.save(); c.rotate(40); R(c, -14, -60, 14, 130, '#B8BCC8', LW); Cc(c, 0, -80, 44, '#B8BCC8', LW); R(c, -16, -140, 16, -80, '#EBDDB0', 0); R(c, -16, -144, 16, -90, SKY, 0); c.restore()
def ic_saw(c, t, o): P(c, [(-130, -10), (80, -50), (80, 20), (-130, 40)], '#C9CDD6', LW); [P(c, [(-120 + 18 * i, 36 - 2 * i), (-112 + 18 * i, 52 - 2 * i), (-104 + 18 * i, 36 - 2 * i)], '#C9CDD6', LW * .5) for i in range(11)]; R(c, 80, -64, 130, 30, '#B07A4A', LW, r=10)
def ic_shovel(c, t, o): c.save(); c.rotate(20); R(c, -8, -130, 8, 40, '#B07A4A', LW); P(c, [(-40, 40), (40, 40), (30, 120), (0, 140), (-30, 120)], '#8A8E9A', LW); c.restore()
def ic_pickaxe(c, t, o): c.save(); c.rotate(25); R(c, -8, -90, 8, 130, '#B07A4A', LW); p = skia.Path(); p.moveTo(-110, -60); p.quadTo(0, -130, 110, -60); p.lineTo(100, -48); p.quadTo(0, -100, -100, -48); p.close(); _path(c, p, '#8A8E9A'); c.restore()
def ic_drill(c, t, o): R(c, -90, -40, 50, 20, o.get('col', '#E8761E'), LW, r=12); R(c, -30, 20, 20, 100, '#3A3A44', LW, r=8); R(c, 50, -20, 100, 0, '#8A8E9A', LW); P(c, [(100, -20), (140, -10), (100, 0)], '#B8BCC8', LW * .7)
def ic_toolbox(c, t, o): R(c, -110, -30, 110, 70, RED, LW, r=10); R(c, -110, -30, 110, -4, shade(RED, 1.15), LW); c.drawArc(skia.Rect(-50, -90, 50, -10), 180, 180, False, ink(LW * 1.4)); R(c, -14, -8, 14, 14, '#B8BCC8', LW * .6)
def ic_pan(c, t, o): oval(c, -90, -40, 50, 40, '#3A3A44', LW); oval(c, -76, -28, 36, 28, '#5A5A66', LW * .5); R(c, 50, -10, 140, 10, '#8A5A32', LW, r=6)
def ic_pot(c, t, o): R(c, -80, -30, 80, 70, '#B8BCC8', LW, r=16); R(c, -90, -50, 90, -28, '#8A8E9A', LW); R(c, -120, -10, -80, 6, '#8A8E9A', LW); R(c, 80, -10, 120, 6, '#8A8E9A', LW); [Cc(c, -20 + 30 * i, -80 - 10 * math.sin(t * 3 + i), 8, '#E8E8F0', LW * .3) for i in range(2)]
def ic_cutlery(c, t, o): line(c, -50, 100, -50, -20, LW * 1.6, '#B8BCC8'); [line(c, -50 + 16 * i - 16, -20, -50 + 16 * i - 16, -100, LW * 1.2, '#B8BCC8') for i in range(3)]; P(c, [(40, -100), (84, -70), (84, 100), (40, 100)], '#B8BCC8', LW)
def ic_microscope(c, t, o): c.save(); c.rotate(-20); R(c, -14, -110, 14, 20, '#3A3A44', LW); R(c, -24, -140, 24, -110, '#8A8E9A', LW); c.restore(); c.drawArc(skia.Rect(-70, -40, 90, 100), -60, 240, False, ink(LW * 1.8, '#3A3A44')); R(c, -80, 90, 100, 106, '#3A3A44', LW); R(c, -50, 20, 30, 30, '#8A8E9A', LW)
def ic_flask(c, t, o): P(c, [(-24, -100), (24, -100), (24, -30), (90, 80), (-90, 80), (-24, -30)], (220, 240, 250), LW); P(c, [(-48, 20), (48, 20), (90, 80), (-90, 80)], o.get('col', '#5FD08A'), LW * .6); R(c, -30, -112, 30, -96, '#B07A4A', LW * .7); [Cc(c, -20 + 22 * i, 40 - 14 * ((t * 2 + i) % 1), 6, '#EAFFF0', LW * .3) for i in range(2)]
def ic_syringe(c, t, o): c.save(); c.rotate(-35); R(c, -90, -24, 50, 24, (230, 240, 250), LW); R(c, -90, -24, -10, 24, '#5FD08A', LW * .6); R(c, 50, -6, 130, 6, '#B8BCC8', LW * .8); R(c, -130, -34, -90, 34, '#B8BCC8', LW); R(c, -170, -6, -130, 6, '#8A8E9A', LW * .8); c.restore()
def ic_stethoscope(c, t, o): c.drawArc(skia.Rect(-70, -110, 70, 40), 0, 180, False, ink(LW * 1.4)); line(c, -70, -36, -70, -110, LW * 1.4, INK); line(c, 70, -36, 70, -110, LW * 1.4, INK); line(c, 0, 40, 0, 80, LW * 1.4, INK); Cc(c, 0, 100, 26, '#B8BCC8', LW)
def ic_xray(c, t, o): R(c, -90, -110, 90, 110, '#1A2A3A', LW); [oval(c, -30 + 4 * i, -80 + 36 * i, 30 - 4 * i, -64 + 36 * i, '#D8E8F0', LW * .4) for i in range(5)]; line(c, 0, -90, 0, 100, LW * 1.4, '#D8E8F0'); R(c, -90, -110, 90, -100, '#3A3A44', 0)
def ic_camera_tripod(c, t, o): R(c, -70, -90, 70, -10, '#2A2A32', LW, r=10); Cc(c, 0, -50, 28, '#6A6E7C', LW); Cc(c, 0, -50, 14, '#1A1A22', 0); line(c, 0, -10, -60, 100, LW * 1.4, INK); line(c, 0, -10, 60, 100, LW * 1.4, INK); line(c, 0, -10, 0, 100, LW * 1.4, INK)
def ic_film_camera(c, t, o): R(c, -90, -40, 60, 60, '#3A3A44', LW, r=10); P(c, [(60, -10), (130, -40), (130, 70), (60, 40)], '#6A6E7C', LW); Cc(c, -40, -70, 34, '#2A2A32', LW); Cc(c, 30, -70, 34, '#2A2A32', LW); Cc(c, -40, -70, 12, '#8A8E9A', 0)
def ic_tractor(c, t, o): R(c, -90, -60, 30, 20, '#3F9A4A', LW, r=8); R(c, 30, -30, 110, 30, '#3F9A4A', LW, r=8); R(c, -70, -110, 0, -60, GLASS, LW); line(c, -70, -110, 0, -110, LW * 1.4, INK); wheel(c, -60, 44, 54); wheel(c, 80, 56, 32); R(c, 30, -80, 42, -30, INK, 0)
def ic_watering_can(c, t, o): P(c, [(-70, -30), (50, -30), (60, 70), (-80, 70)], '#4F9AE8', LW); P(c, [(50, 0), (130, -60), (140, -48), (60, 24)], '#4F9AE8', LW); c.drawArc(skia.Rect(-70, -90, 30, 10), 180, 180, False, ink(LW * 1.4)); R(c, 128, -76, 152, -56, '#2F6ACB', LW * .6)
def ic_ladder(c, t, o): line(c, -40, 110, -22, -120, LW * 1.6, INK); line(c, 40, 110, 22, -120, LW * 1.6, INK); [line(c, -38 + i * 1.6, 90 - i * 44, 38 - i * 1.6, 90 - i * 44, LW * 1.2, INK) for i in range(5)]
def ic_wheelbarrow(c, t, o): P(c, [(-90, -30), (70, -30), (40, 50), (-60, 50)], '#E8761E', LW); line(c, 60, -10, 140, 10, LW * 1.4, INK); line(c, -90, -10, -140, 10, LW * 1.4, INK); wheel(c, 0, 64, 26)
def ic_hospital_bed(c, t, o): R(c, -130, 0, 130, 30, '#E8E8F0', LW); R(c, -130, -20, -40, 6, WHITE, LW, r=8); line(c, -130, -50, -130, 80, LW * 1.4, INK); line(c, 130, -20, 130, 80, LW * 1.4, INK); wheel(c, -110, 90, 14); wheel(c, 110, 90, 14); R(c, 40, -60, 54, -10, '#B8BCC8', LW * .8); R(c, 30, -80, 64, -60, '#EAFFF0', LW * .7)
def ic_fire_extinguisher(c, t, o): R(c, -36, -60, 36, 100, RED, LW, r=18); R(c, -16, -90, 16, -60, '#2A2A32', LW); line(c, 16, -80, 60, -50, LW * 1.4, INK); line(c, 60, -50, 60, 0, LW, INK); R(c, -36, 0, 36, 30, WHITE, LW * .6)


OBJECTS = dict(monitor=ic_monitor, computer=ic_computer, tv=ic_tv, wristwatch=ic_wristwatch, suitcase=ic_suitcase, glasses=ic_glasses, folder=ic_folder, chair=ic_chair, table=ic_table, bed=ic_bed,
               sofa=ic_sofa, lamp=ic_lamp, door=ic_door, window=ic_window, cup=ic_cup, umbrella=ic_umbrella, handbag=ic_handbag, wallet=ic_wallet, key_gold=ic_key_pro, smartphone=ic_phone_pro,
               newspaper=ic_newspaper_icon, book_stack=ic_book_stack, trophy_gold=ic_trophy_pro, clipboard=ic_clipboard, microphone=ic_microphone_pro, cctv=ic_cctv, traffic_cone=ic_traffic_cone, gift_box=ic_gift_box)
EVIDENCE = dict(banknote=ic_banknote, cash_stack=ic_cash_stack, safe=ic_safe, cash_case=ic_cash_case, receipt=ic_receipt_icon, contract=ic_contract, photo=ic_photo, fingerprint=ic_fingerprint,
                map_sheet=ic_map_pro, case_file=ic_case_file, handcuffs=ic_handcuffs, evidence_bag=ic_evidence_bag, gavel=ic_gavel, scales=ic_scales, dollar=ic_dollar, credit_card=ic_credit_card)
NATURE = dict(pine=ic_pine, flower=ic_flower, rocks=ic_rocks, river=ic_river, lake=ic_lake, bush=ic_bush, dog=ic_dog, cat=ic_cat, cow=ic_cow, sheep=ic_sheep, lion=ic_lion, bird=ic_bird, fish=ic_fish,
              rabbit=ic_rabbit, duck=ic_duck, cloud=ic_cloud, snowman=ic_snowman, sunflower=ic_sunflower)
TOOLS = dict(hammer=ic_hammer, wrench=ic_wrench, saw=ic_saw, shovel=ic_shovel, pickaxe=ic_pickaxe, drill=ic_drill, toolbox=ic_toolbox, pan=ic_pan, pot=ic_pot, cutlery=ic_cutlery, microscope=ic_microscope,
             flask=ic_flask, syringe=ic_syringe, stethoscope=ic_stethoscope, xray=ic_xray, camera_tripod=ic_camera_tripod, film_camera=ic_film_camera, tractor=ic_tractor, watering_can=ic_watering_can,
             ladder=ic_ladder, wheelbarrow=ic_wheelbarrow, hospital_bed=ic_hospital_bed, fire_extinguisher=ic_fire_extinguisher)

from .props_pro import VEHICLES, BUILDINGS, STREET  # noqa: E402
PRO_CATS = {'vehicles': VEHICLES, 'buildings': BUILDINGS, 'street': STREET, 'objects': OBJECTS, 'money_evidence': EVIDENCE, 'nature_animals': NATURE, 'tools_equipment': TOOLS}
PRO_ICONS = {k: f for cat in PRO_CATS.values() for k, f in cat.items()}
