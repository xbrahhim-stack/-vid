"""Contact sheet of the PRO 3.2 detailed vehicles: python3 tests/hd_sheet.py out.png [names...]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import skia
from engine.props_hd import HD_ICONS
names = sys.argv[2:] or list(HD_ICONS); out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/hd.png'
cols = 3; cw, ch = 620, 420; rows = (len(names) + cols - 1) // cols
s = skia.Surface(cw * cols, ch * rows); c = s.getCanvas(); c.clear(skia.Color(235, 240, 246))
for i, n in enumerate(names):
    c.save(); c.translate((i % cols) * cw + cw / 2, (i // cols) * ch + ch / 2 - 10); c.scale(1.2, 1.2); HD_ICONS[n](c, 0.4, {}); c.restore()
    p = skia.Paint(Color=skia.Color(30, 30, 30)); c.drawString(n, (i % cols) * cw + 10, (i // cols) * ch + 20, skia.Font(None, 20), p)
s.makeImageSnapshot().save(out, skia.kPNG)
