"""Role sheets: python3 tests/role_sheet.py <outdir> [group]  -> civil.png / military.png (every PRO 3.2 wave-3 role drawn once)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import skia
from engine.kit import *
from engine import kit_mil as M
out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/roles'; os.makedirs(out, exist_ok=True)
EXIST_CIV = ['judge', 'lawyer', 'firefighter', 'paramedic']
groups = dict(civil=list(M.CIVIL) + ['agricultural_worker', 'construction_worker', 'government_official'] + EXIST_CIV,
              military=['infantry_soldier'] + list(M.MIL) + ['military_commander', 'sniper', 'commando', 'officer', 'general'])
cols, cw, ch, s = 6, 300, 430, .37
for g, roles in groups.items():
    rows = (len(roles) + cols - 1) // cols; surf = skia.Surface(cw * cols, ch * rows); c = surf.getCanvas(); c.clear(skia.Color(236, 232, 222))
    for i, r in enumerate(roles):
        x = (i % cols) * cw + cw / 2; y = (i // cols) * ch + ch - 70; spec = make_look(dict(role=r))
        draw_char(c, x, y, s, spec, clock=1.3)
        label(c, r, x, y + 44, 22, '#222222', font=KALAM, align='center', stroke=0, skew=0)
    surf.makeImageSnapshot().save(f'{out}/{g}.png'); print(g, len(roles))
