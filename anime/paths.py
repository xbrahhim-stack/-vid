"""Shared paths for the anime toolkit (everything relative to the repository)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FONTS = os.path.join(HERE, "fonts") + os.sep   # 4.27: the anime fonts live with the anime toolkit, not in the StickMan skill
JP_GOTHIC = FONTS + "ZenKakuGothicNew-Bold.ttf"
WORK = os.path.join(HERE, "work"); OUT = os.path.join(HERE, "out")
os.makedirs(WORK, exist_ok=True); os.makedirs(OUT, exist_ok=True)
MUSIC = os.path.join(WORK, "music.wav")
for p in (ROOT, HERE):
    if p not in sys.path: sys.path.insert(0, p)
def work(name): return os.path.join(WORK, name)
def out(name): return os.path.join(OUT, name)
