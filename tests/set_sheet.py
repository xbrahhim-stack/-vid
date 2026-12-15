"""Set catalog: python3 tests/set_sheet.py <outdir> [names...]  -> PNG with every set (or the named ones) with a reference character."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import skia
from engine.kit import *
from engine.sets import SETS
from engine.scenes_pro import PRO_SETS, PRO_FLOORS, PRO_TIME
out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/st'; os.makedirs(out, exist_ok=True); names = sys.argv[2:] or list(PRO_SETS)
cols = 3; cw, ch = 640, 360; rows = (len(names) + cols - 1) // cols; sheet = skia.Surface(cw * cols, ch * rows); sc = sheet.getCanvas(); sc.clear(skia.Color(20, 20, 24))
for i, n in enumerate(names):
    surf = skia.Surface(1920, 1080); c = surf.getCanvas(); c.clear(skia.Color(0, 0, 0)); time = PRO_TIME.get(n, 'day')
    info = SETS[n](c, {'time': time}); fl = (info or {}).get('floor') or 1010
    draw_char(c, 960, fl, 1.0, make_look(dict(color='#2F6ACB', build='average')), face=-.3)
    img = surf.makeImageSnapshot(); sc.save(); sc.translate((i % cols) * cw, (i // cols) * ch); sc.scale(cw / 1920, ch / 1080); sc.drawImage(img, 0, 0); sc.restore()
    label(sc, n, (i % cols) * cw + 10, (i // cols) * ch + 30, 26, '#FFFFFF', font=KALAM, stroke=4)
sheet.makeImageSnapshot().save(f'{out}/sets.png'); print('ok', len(names))
