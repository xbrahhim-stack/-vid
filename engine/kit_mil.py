"""PRO 3.2 character wave 3 - professions (trade, transport, industry, public life) and a military branch library.

* new hats   : tanker_helmet, flight_helmet, naval_cap, sailor_cap, mp_helmet, dive_hood, officer_cap
* new items  : cargo_hook, stamp, scanner, tablet, chart_pad, folder, medkit, radio_pack, shell, blueprint, marshal_wands, valve_wheel
* overlays   : spec keys rank (1-4 bars) / stars (1-4) on the shoulders, straps (cross webbing), chest_patch (colour) - all optional, drawn after the outfit
* ROLES3     : role presets added ONLY where the library had no equivalent; roles the library already has are exposed as ALIASES (same template, no duplicate drawing)
Generic uniforms only: no real logos, flags, agency marks or insignia (the medic patch is a plain white cross on olive, not a protected emblem).
Everything is called from kit_extra / kit and only active when a story uses these names, so old projects render exactly as before."""
import math
import skia
from .kit import fp, ink, shape, rect, circ, oval, poly, line, shade, INK

HATS_M = ('tanker_helmet', 'flight_helmet', 'naval_cap', 'sailor_cap', 'mp_helmet', 'dive_hood', 'officer_cap')
ITEMS_M = ('cargo_hook', 'stamp', 'scanner', 'tablet', 'chart_pad', 'folder', 'medkit', 'radio_pack', 'shell', 'blueprint', 'marshal_wands', 'valve_wheel')


def _d(spec, dflt):
    v = spec.get('hat_col'); return v if v not in (None, '#2E2E38') else dflt


def hat(c, name, spec, R, lw, face):
    dd = 1 if face >= 0 else -1; col = None
    if name == 'tanker_helmet':       # padded armoured-crew helmet: ribbed dome, ear cups with headset boom, goggles pushed up
        col = _d(spec, '#5A6A3E'); h = skia.Path(); h.moveTo(-R - 6, -30); h.cubicTo(-R - 10, -R - 64, R + 10, -R - 64, R + 6, -30); h.close(); shape(c, h, col, lw)
        for k in (-1, 0, 1): c.drawLine(k * 34, -R - 40 + abs(k) * 12, k * 40, -52, ink(lw * .5, shade(col, .6)))
        rect(c, -R - 8, -52, R + 8, -30, shade(col, .8), lw * .8, r=6)
        for sx in (-1, 1): rect(c, sx * (R + 2) - 15, -26, sx * (R + 2) + 15, 30, '#2A2A32', lw * .7, r=9)
        c.drawLine(dd * (R + 8), 26, dd * 40, 66, ink(lw, '#2A2A32')); circ(c, dd * 38, 68, 7, '#2A2A32', lw * .5)
        for gx in (-26, 26): circ(c, gx, -66, 15, '#8FC8E0', lw * .6)
        c.drawLine(-44, -66, 44, -66, ink(lw * .5))
    elif name == 'flight_helmet':     # white fighter helmet, dark visor, oxygen-mask clip
        col = _d(spec, '#ECEEF4'); h = skia.Path(); h.moveTo(-R - 6, 4); h.cubicTo(-R - 14, -R - 70, R + 14, -R - 70, R + 6, 4); h.close(); shape(c, h, col, lw)
        v = skia.Path(); v.moveTo(-R + 6, -40); v.cubicTo(-40, -76, 40, -76, R - 6, -40); v.lineTo(R - 10, -4); v.cubicTo(30, -22, -30, -22, -R + 10, -4); v.close(); shape(c, v, '#243652', lw * .8)
        c.drawLine(-60, -52, -20, -62, ink(lw * .5, '#8FB0E0', 190)); c.drawLine(0, -R - 36, 0, -64, ink(lw * .9, spec.get('hat_band', '#C8242C')))
        rect(c, dd * R - 10, 6, dd * R + 12, 28, '#2A2A32', lw * .6, r=4)
    elif name == 'naval_cap':         # white peaked cap, dark band, gold badge + visor braid
        col = _d(spec, '#F2F2F6'); top = skia.Path(); top.moveTo(-R - 14, -52); top.cubicTo(-R - 16, -R - 66, R + 16, -R - 66, R + 14, -52); top.close(); shape(c, top, col, lw)
        rect(c, -R - 14, -66, R + 14, -42, spec.get('hat_band') if spec.get('hat_band') != '#7E1C24' else '#1E2A4A', lw * .8)
        vz = skia.Path(); vz.moveTo(dd * 10, -44); vz.quadTo(dd * (R + 40), -40, dd * (R + 50), -22); vz.lineTo(dd * 10, -30); vz.close(); shape(c, vz, '#16141A', lw * .8)
        c.drawLine(dd * 24, -36, dd * (R + 34), -28, ink(lw * .6, '#E8B84A')); circ(c, 0, -R + 22, 13, '#E8B84A', lw * .6); c.drawLine(0, -R + 12, 0, -R + 34, ink(lw * .6, '#8A6A1E'))
    elif name == 'sailor_cap':        # round white cap with turned-up brim ("dixie")
        col = _d(spec, '#F4F4F6'); oval(c, -R - 6, -R - 18, R + 6, -50, col, lw); rect(c, -R - 10, -68, R + 10, -38, shade(col, .92), lw * .8, r=10)
        c.drawLine(-R + 6, -58, R - 6, -58, ink(lw * .5, '#1E2A4A')); c.drawLine(-R + 6, -48, R - 6, -48, ink(lw * .5, '#1E2A4A'))
    elif name == 'mp_helmet':         # white-painted helmet with a dark centre stripe and rim
        col = _d(spec, '#F0F0EE'); h = skia.Path(); h.moveTo(-R - 8, -26); h.cubicTo(-R - 12, -R - 66, R + 12, -R - 66, R + 8, -26); h.close(); shape(c, h, col, lw)
        c.save(); c.clipPath(h, doAntiAlias=True); c.drawRect(skia.Rect(-14, -R - 80, 14, -20), fp('#2A2A32')); c.restore(); c.drawPath(h, ink(lw))
        rect(c, -R - 10, -42, R + 10, -24, '#2A2A32', lw * .8, r=4)
    elif name == 'dive_hood':         # black neoprene hood, goggles lifted on the forehead
        col = _d(spec, '#1E2026'); h = skia.Path(); h.moveTo(-R - 8, 30); h.cubicTo(-R - 14, -R - 60, R + 14, -R - 60, R + 8, 30); h.lineTo(R - 14, 26); h.cubicTo(R - 24, -40, -R + 24, -40, -R + 14, 26); h.close(); shape(c, h, col, lw)
        rect(c, -R + 8, -72, R - 8, -46, '#16181E', lw * .7, r=10); circ(c, -30, -59, 16, '#6FC7D8', lw * .6); circ(c, 30, -59, 16, '#6FC7D8', lw * .6); c.drawLine(-14, -59, 14, -59, ink(lw * .7))
    elif name == 'officer_cap':       # tall-crowned peaked cap, gold braid on the visor and a gold band
        col = _d(spec, '#3E4A32'); top = skia.Path(); top.moveTo(-R - 14, -52); top.cubicTo(-R - 8, -R - 84, R + 8, -R - 84, R + 14, -52); top.close(); shape(c, top, col, lw)
        rect(c, -R - 14, -66, R + 14, -42, shade(col, .75), lw * .8); c.drawRect(skia.Rect(-R - 14, -58, R + 14, -50), fp('#E8B84A'))
        vz = skia.Path(); vz.moveTo(dd * 10, -44); vz.quadTo(dd * (R + 40), -40, dd * (R + 50), -22); vz.lineTo(dd * 10, -30); vz.close(); shape(c, vz, '#16141A', lw * .8)
        c.drawLine(dd * 22, -38, dd * (R + 38), -29, ink(lw * .6, '#E8B84A')); poly(c, [(-12, -R + 8), (12, -R + 8), (15, -R + 34), (0, -R + 46), (-15, -R + 34)], '#E8B84A', lw * .5)


def item(c, name, x, y, lw, s, spec, t):
    c.save(); c.translate(x, y)
    if name == 'cargo_hook':
        line(c, 0, -120, 0, -30, 9, INK); line(c, 0, -120, 0, -30, 4, '#8A6A3A'); p = skia.Path(); p.moveTo(0, -30); p.lineTo(0, 10); p.cubicTo(0, 46, -34, 52, -36, 24); c.drawPath(p, ink(14, INK)); c.drawPath(p, ink(8, '#B8BCC8'))
    elif name == 'stamp':
        rect(c, -22, -10, 22, 22, '#3A3A44', lw * .6, r=5); rect(c, -9, -64, 9, -10, '#8A5A32', lw * .6, r=5); circ(c, 0, -70, 14, '#8A5A32', lw * .6); rect(c, -40, 30, 40, 40, '#F4EFE2', lw * .5)
    elif name == 'scanner':
        c.rotate(-10 * s); rect(c, -20, -50, 20, 50, '#2E3240', lw * .7, r=8); rect(c, -14, -42, 14, -10, '#7FE08A', lw * .4); rect(c, -8, 14, 8, 30, '#C8242C', lw * .4, r=3)
        c.drawLine(24, -20, 70, -20, ink(lw * .7, '#FF4040', 200))
    elif name == 'tablet':
        c.rotate(-6 * s); rect(c, -44, -60, 44, 40, '#23262E', lw * .7, r=8); rect(c, -36, -52, 36, 32, '#CFE6F5', lw * .4)
        for k, hh in enumerate((16, 30, 22)): rect(c, -26 + k * 20, 24 - hh, -14 + k * 20, 24, ('#2F7AC8', '#E8761E', '#4FA86A')[k], lw * .3)
    elif name == 'chart_pad':
        rect(c, -42, -66, 42, 44, '#8A6A3E', lw * .7, r=4); rect(c, -34, -56, 34, 36, '#F6F2E6', lw * .4); rect(c, -14, -72, 14, -60, '#B8BCC8', lw * .4)
        pts = [(-26, 18), (-10, 4), (4, 12), (26, -22)]
        for a, b in zip(pts, pts[1:]): c.drawLine(a[0], a[1], b[0], b[1], ink(lw * .7, '#C8242C'))
        for k in range(3): c.drawLine(-26, -36 + k * 12, 28, -36 + k * 12, ink(lw * .25, '#9AA0B0'))
    elif name == 'folder':
        c.rotate(-8 * s); poly(c, [(-46, -50), (-46, 40), (46, 40), (46, -44), (8, -44), (0, -56), (-36, -56)], '#D8B572', lw * .7); rect(c, -46, -20, 46, -8, '#B8283A', lw * .3)
    elif name == 'medkit':
        rect(c, -44, -30, 44, 34, '#5A6A3E', lw * .8, r=8); rect(c, -14, -42, 14, -28, '#3E4A2C', lw * .6, r=4)
        rect(c, -6, -18, 6, 24, '#F4F4F0', lw * .3); rect(c, -22, -3, 22, 9, '#F4F4F0', lw * .3)
    elif name == 'radio_pack':
        rect(c, -26, -46, 26, 34, '#3A4228', lw * .7, r=6); line(c, 14, -46, 30, -150, 4, INK); circ(c, 0, -20, 9, '#8A9068', lw * .4); rect(c, -16, 6, 16, 22, '#2A2E22', lw * .4)
    elif name == 'shell':
        c.rotate(10 * s); sh = skia.Path(); sh.moveTo(-18, 46); sh.lineTo(-18, -20); sh.quadTo(-18, -70, 0, -90); sh.quadTo(18, -70, 18, -20); sh.lineTo(18, 46); sh.close(); shape(c, sh, '#B8872E', lw * .8)
        rect(c, -19, -18, 19, -8, '#5A5A62', lw * .4); rect(c, -20, 36, 20, 46, '#7A5A22', lw * .4)
    elif name == 'blueprint':
        c.rotate(14 * s); rect(c, -14, -86, 14, 60, '#2F5A9A', lw * .7, r=7); c.drawOval(skia.Rect(-20, 50, 20, 70), fp('#EAF1FA')); c.drawOval(skia.Rect(-20, 50, 20, 70), ink(lw * .6))
        for k in range(4): c.drawLine(-9, -60 + k * 26, 9, -60 + k * 26, ink(lw * .3, '#EAF1FA'))
    elif name == 'marshal_wands':
        for a in (-24, 24):
            c.save(); c.rotate(a * s); line(c, 0, 30, 0, -100, 14, INK); line(c, 0, 30, 0, -100, 9, '#FF8A1E'); line(c, 0, -60, 0, -100, 9, '#FFD27A'); c.restore()
    elif name == 'valve_wheel':
        c.drawOval(skia.Rect(-44, -44, 44, 44), ink(14, INK)); c.drawOval(skia.Rect(-44, -44, 44, 44), ink(8, '#C8242C'))
        for k in range(4): a = k * math.pi / 4; line(c, -40 * math.cos(a), -40 * math.sin(a), 40 * math.cos(a), 40 * math.sin(a), 6, '#C8242C')
        circ(c, 0, 0, 9, '#8A1F2A', lw * .5)
    c.restore()


def overlay(c, spec, lw, TOP, BOT):
    """rank bars / stars on both shoulders, cross webbing, chest patch - after the outfit, before the arms."""
    n = int(spec.get('rank') or 0); st = int(spec.get('stars') or 0)
    if n or st:   # rank plate on the left chest: dark plate + gold bars (rank) or pale stars (stars)
        rect(c, 22, TOP + 22, 70, TOP + 50, '#23262E', lw * .45, r=3)
        for k in range(n): c.drawRect(skia.Rect(28 + k * 11, TOP + 27, 36 + k * 11, TOP + 45), fp('#E8B84A'))
        for k in range(st): circ(c, 36 + k * 18, TOP + 36, 6, '#F4F0D8', lw * .3)
    if spec.get('straps'):
        for sx in (-1, 1): c.drawLine(sx * 60, TOP + 4, -sx * 40, BOT - 60, ink(lw * 1.5, spec.get('strap_col', '#3A3426')))
    if spec.get('chest_patch'):
        rect(c, 24, TOP + 52, 62, TOP + 88, spec['chest_patch'], lw * .45)
        if spec.get('chest_cross'): rect(c, 41, TOP + 58, 45, TOP + 82, '#F4F4F0', 0); rect(c, 31, TOP + 68, 55, TOP + 72, '#F4F4F0', 0)


# ------------------------------------------------------------------------------------------------------------------ roles
# (role -> template) ; ALIASES map a requested id to a template the library already had.
CIVIL = dict(
    dockworker=dict(outfit='hivis', color='#2F7A9A', hat='hardhat', hat_col='#F2F2EE', item='cargo_hook', build='muscular', skin='brown', stubble=True),
    customs_officer=dict(skin='olive', outfit='uniform', color='#5A6A58', hat='police_cap', hat_col='#3E4A40', trim='#CFCFC8', item='stamp'),
    refinery_worker=dict(outfit='overalls', color='#D9541E', hat='hardhat', hat_col='#F2F2EE', item='valve_wheel', mask='surgical'),
    crane_operator=dict(skin='tan', outfit='hivis', color='#C9B22E', hat='hardhat', hat_col='#E8C020', item='radio', build='average'),
    warehouse_worker=dict(skin='brown', hair_col='#2A211C', outfit='vest', color='#6A8A2E', shirt='#E8E8EC', hat='flat_cap', hat_col='#3A3A44', item='scanner', patch='#E8E8F0'),
    dispatcher=dict(outfit='jacket', color='#2A3A5A', hat='headset', item='tablet'),
    economist=dict(skin='olive', outfit='suit', color='#3A4A5E', glasses=True, item='chart_pad'),
    insurance_agent=dict(skin='fair', outfit='suit', color='#2E5A5A', tie='#B8283A', item='folder'),
    oil_rig_worker=dict(outfit='overalls', color='#C8381E', hat='hardhat', hat_col='#C8381E', item='wrench', build='muscular', stubble=True),
    diplomat=dict(outfit='tuxedo', color='#1E2A44', item='folder'),
    train_driver=dict(skin='fair', moustache='pencil', outfit='jacket', color='#2E4A7A', hat='peaked_cap', hat_col='#2E4A7A', trim='#CFCFC8', item='lantern'),
    airport_worker=dict(skin='brown', outfit='hivis', color='#E8761E', hat='headset', item='marshal_wands'),
    civilian=dict(outfit='jacket', color='#5A7A8A'),
    consumer=dict(skin='olive', outfit='tshirt', color='#7A5AA8', item='bag', item_l='coin'),
    refugee=dict(outfit='winter', color='#6A6458', hat='beanie', hat_col='#4A4640', item='bag', stubble=True, build='slim'),
)
MIL = dict(
    armored_soldier=dict(skin='brown', outfit='jumpsuit', color='#6A7448', hat='tanker_helmet', straps=True),
    tank_commander=dict(skin='olive', moustache='pencil', outfit='jumpsuit', color='#58623C', hat='tanker_helmet', hat_col='#4A5632', item='binoculars', rank=1),
    armored_vehicle_operator=dict(outfit='jumpsuit', color='#6A7448', hat='tanker_helmet', hat_col='#6A7448', item='radio'),
    field_officer=dict(skin='fair', outfit='camo', color='#6A7A4A', hat='beret', hat_col='#6A4A2E', item='map', rank=2),
    company_commander=dict(skin='tan', outfit='uniform', color='#4A5A3A', hat='beret', hat_col='#7A1F2A', item='radio', rank=3, trim='#C9A04A'),
    battalion_commander=dict(skin='olive', moustache='pencil', outfit='uniform', color='#3E4A32', hat='officer_cap', hat_col='#3E4A32', item='map', stars=2, trim='#E8B84A'),
    artillery_soldier=dict(skin='brown', outfit='camo', color='#6A7A4A', hat='helmet', plume=False, hat_col='#5A6A3A', item='shell', build='muscular', straps=True),
    military_engineer=dict(skin='olive', glasses=True, outfit='camo', color='#6A7A4A', hat='hardhat', hat_col='#6A7448', item='blueprint', straps=True),
    military_police=dict(skin='tan', outfit='uniform', color='#3E4A32', hat='mp_helmet', item='baton', chest_patch='#1E1C24', trim='#CFCFC8'),
    combat_medic=dict(skin='fair', outfit='camo', color='#6A7A4A', hat='helmet', plume=False, hat_col='#6A7A4A', item='medkit', chest_patch='#5A6A3E', chest_cross=True),
    military_signal_operator=dict(skin='olive', outfit='camo', color='#6A7A4A', hat='headset', item='radio_pack'),
    military_logistics_soldier=dict(skin='olive', outfit='camo', color='#7A8658', hat='beret', hat_col='#4A4A32', item='box', item_l='clipboard'),
    fighter_pilot=dict(skin='fair', outfit='jumpsuit', color='#6B7280', hat='flight_helmet', build='slim', straps=True, strap_col='#2A2E3A'),
    military_transport_pilot=dict(skin='olive', moustache='pencil', outfit='jumpsuit', color='#7A7F5A', hat='headset', item='clipboard', rank=1),
    aircraft_technician=dict(skin='brown', outfit='overalls', color='#6B7280', hat='headset', item='wrench'),
    military_air_traffic_controller=dict(outfit='uniform', color='#4A5560', hat='headset', item='binoculars', trim='#CFCFC8'),
    naval_officer=dict(skin='tan', outfit='uniform', color='#F0F0F4', shirt='#1E2A4A', hat='naval_cap', item='telescope', rank=2, trim='#E8B84A'),
    naval_sailor=dict(skin='fair', outfit='uniform', color='#1E2A4A', shirt='#F0F0F4', hat='sailor_cap', trim='#F0F0F4'),
    warship_captain=dict(outfit='uniform', color='#F0F0F4', shirt='#1E2A4A', hat='naval_cap', item='binoculars', rank=4, trim='#E8B84A', beard='full', build='stocky'),
    military_diver=dict(skin='olive', outfit='jumpsuit', color='#1E2026', hat='dive_hood', item='knife'),
    military_intelligence_officer=dict(skin='fair', outfit='uniform', color='#2E3438', hat='beret', hat_col='#1E1C24', item='folder', rank=2, trim='#B8BCC8'),
    intelligence_analyst=dict(outfit='jacket', color='#4A5058', glasses=True, item='laptop'),
    military_guard=dict(skin='brown', stubble=True, outfit='guard', color='#4A5A3A', hat='helmet', plume=False, hat_col='#4A5A3A', item='flashlight', straps=True),
)
# requested id -> existing template (same drawing, no duplicate); optional override keys
ALIASES = dict(
    agricultural_worker=('farmer', dict(item='shovel')), construction_worker=('builder', {}), government_official=('politician', dict(item='clipboard')),
    infantry_soldier=('soldier', {}), military_commander=('commander', {}),
)
ROLE_AR3 = {
    'عامل ميناء': 'dockworker', 'موظف جمارك': 'customs_officer', 'عامل مصفاة': 'refinery_worker', 'مشغل رافعة': 'crane_operator', 'مشغّل رافعة': 'crane_operator', 'عامل مستودع': 'warehouse_worker',
    'منسق شحن': 'dispatcher', 'منسّق شحن': 'dispatcher', 'محلل اقتصادي': 'economist', 'اقتصادي': 'economist', 'موظف تأمين': 'insurance_agent', 'عامل منصة نفط': 'oil_rig_worker', 'عامل زراعي': 'agricultural_worker',
    'دبلوماسي': 'diplomat', 'مسؤول حكومي': 'government_official', 'عامل بناء': 'construction_worker', 'سائق قطار': 'train_driver', 'عامل مطار': 'airport_worker', 'مواطن': 'civilian', 'مستهلك': 'consumer', 'لاجئ': 'refugee',
    'جندي مشاة': 'infantry_soldier', 'جندي مدرعات': 'armored_soldier', 'قائد دبابة': 'tank_commander', 'مشغل مدرعة': 'armored_vehicle_operator', 'مشغّل مدرعة': 'armored_vehicle_operator', 'ضابط ميداني': 'field_officer',
    'قائد سرية': 'company_commander', 'قائد كتيبة': 'battalion_commander', 'جندي مدفعية': 'artillery_soldier', 'مهندس عسكري': 'military_engineer', 'شرطي عسكري': 'military_police', 'مسعف عسكري': 'combat_medic',
    'جندي اتصالات': 'military_signal_operator', 'جندي إمدادات': 'military_logistics_soldier', 'جندي تموين': 'military_logistics_soldier', 'طيار مقاتلة': 'fighter_pilot', 'طيار نقل عسكري': 'military_transport_pilot',
    'فني طائرات': 'aircraft_technician', 'مراقب جوي عسكري': 'military_air_traffic_controller', 'ضابط بحري': 'naval_officer', 'بحار عسكري': 'naval_sailor', 'قائد سفينة حربية': 'warship_captain',
    'غواص عسكري': 'military_diver', 'قائد عسكري': 'military_commander', 'ضابط استخبارات': 'military_intelligence_officer', 'محلل استخبارات': 'intelligence_analyst', 'حارس عسكري': 'military_guard'}

# context metadata (used by engine/context.py): role -> (kind, sets where the role belongs naturally, spoken-topic hints)
ROLE_INFO = {}
for _r in ('dockworker', 'crane_operator'): ROLE_INFO[_r] = ('port', ('port', 'warehouse', 'sea'), ('maritime', 'trade'))
ROLE_INFO.update(customs_officer=('customs', ('port', 'airport', 'highway', 'warehouse'), ('trade', 'security', 'border')), refinery_worker=('oil', ('factory', 'construction', 'port'), ('energy', 'industrial')),
                 oil_rig_worker=('oil', ('sea', 'factory', 'desert', 'construction'), ('energy',)), warehouse_worker=('logistics', ('warehouse', 'port', 'factory'), ('trade', 'industrial')),
                 dispatcher=('logistics', ('office', 'warehouse', 'port', 'airport', 'train_station'), ('trade',)), economist=('office', ('office', 'newsroom', 'bank', 'hall', 'board', 'classroom'), ('finance',)),
                 insurance_agent=('office', ('office', 'bank', 'port', 'home'), ('finance', 'insurance')), agricultural_worker=('farm', ('village', 'oasis', 'desert', 'park'), ('farm',)),
                 diplomat=('state', ('hall', 'office', 'airport'), ('diplomacy',)), government_official=('state', ('hall', 'office', 'court'), ('state',)), construction_worker=('industrial', ('construction', 'city_modern', 'street'), ('industrial',)),
                 train_driver=('transport', ('train_station',), ('transport',)), airport_worker=('aviation_ground', ('airport',), ('aviation',)), civilian=('civilian', None, ()), consumer=('civilian', ('mall', 'souq', 'street', 'neighborhood', 'home'), ('finance',)),
                 refugee=('civilian', ('street', 'desert', 'mountains', 'snow', 'city_old', 'abandoned', 'battlefield'), ('conflict',)))
for _r in ('infantry_soldier', 'armored_soldier', 'tank_commander', 'armored_vehicle_operator', 'field_officer', 'company_commander', 'battalion_commander', 'artillery_soldier', 'military_engineer', 'military_police',
           'combat_medic', 'military_signal_operator', 'military_logistics_soldier', 'military_commander', 'military_guard'): ROLE_INFO[_r] = ('military_land', ('battlefield', 'desert', 'mountains', 'city_old', 'abandoned', 'void', 'black', 'airport', 'castle'), ('military',))
ROLE_INFO['military_police'] = ('military_land', ('battlefield', 'airport', 'port', 'highway', 'street', 'desert'), ('military', 'security'))
ROLE_INFO['combat_medic'] = ('military_medical', ('battlefield', 'hospital', 'desert', 'mountains'), ('military', 'medical'))
for _r in ('fighter_pilot', 'military_transport_pilot', 'aircraft_technician', 'military_air_traffic_controller'): ROLE_INFO[_r] = ('military_air', ('airport', 'battlefield', 'sea', 'desert', 'void', 'black'), ('military', 'aviation'))
for _r in ('naval_officer', 'naval_sailor', 'warship_captain', 'military_diver'): ROLE_INFO[_r] = ('military_naval', ('sea', 'port', 'battlefield', 'void', 'black'), ('military', 'maritime'))
for _r in ('military_intelligence_officer', 'intelligence_analyst'): ROLE_INFO[_r] = ('military_intel', ('office', 'newsroom', 'hall', 'board', 'void', 'black', 'lab'), ('military', 'security'))
