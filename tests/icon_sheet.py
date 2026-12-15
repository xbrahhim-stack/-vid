"""Icon catalog sheets: python3 tests/icon_sheet.py <outdir>  -> one PNG per category (+ 'all_old')."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import skia
from engine.kit import *
from engine.props import ICONS
from engine.props_pro2 import PRO_CATS
out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/ic'; os.makedirs(out, exist_ok=True)
def sheet(name, names, cols=6, cw=300, ch=260, s=.5):
    rows = (len(names) + cols - 1) // cols; surf = skia.Surface(cw * cols, ch * rows); c = surf.getCanvas(); c.clear(skia.Color(236, 232, 222)); bad = []
    for i, n in enumerate(names):
        x = (i % cols) * cw + cw / 2; y = (i // cols) * ch + ch / 2 - 10
        c.save(); c.translate(x, y); c.scale(s, s)
        try: ICONS[n](c, 1.3, {})
        except Exception as e: bad.append((n, repr(e))); 
        c.restore(); label(c, n, x, y + 118, 24, '#222222', font=KALAM, align='center', stroke=0, skew=0)
    surf.makeImageSnapshot().save(f'{out}/{name}.png'); print(name, len(names), 'errors:', bad)
for cat, d in PRO_CATS.items(): sheet(cat, list(d))
