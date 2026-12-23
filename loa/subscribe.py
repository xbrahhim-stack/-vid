"""Subscribe button (channel picture in the circle) overlaid at a few quiet moments of the episode.
The keyed frames come from the user's green-screen clip; they are cropped, cleaned and scaled once into a cache."""
import os, glob
import numpy as np, skia
from PIL import Image

SRC = '/tmp/claude-0/s/417563996474/scratchpad/sub/out_png2'
CACHE = os.path.join(os.path.dirname(__file__), '..', 'out_loa', 'sub_cache')
CROP = (300, 280, 1620, 1080)   # button + cursor area in the 1920x1080 source
SCALE = .42
FPS = 30
_frames = None


def _build():
    from scipy import ndimage
    os.makedirs(CACHE, exist_ok=True)
    for f in sorted(glob.glob(SRC + '/*.png')):
        out = os.path.join(CACHE, os.path.basename(f))
        if os.path.exists(out): continue
        im = Image.open(f).crop(CROP); a = np.asarray(im).copy()
        lab, n = ndimage.label(a[..., 3] > 20)
        if n:
            sizes = ndimage.sum(np.ones_like(lab), lab, range(1, n + 1)); keep = np.isin(lab, 1 + np.nonzero(sizes > 400)[0])
            a[..., 3] = np.where(ndimage.binary_dilation(keep, iterations=3), a[..., 3], 0)   # drop stray specks
        Image.fromarray(a).resize((int(a.shape[1] * SCALE), int(a.shape[0] * SCALE)), Image.LANCZOS).save(out)


def frames():
    global _frames
    if _frames is None:
        _build(); _frames = []
        for f in sorted(glob.glob(CACHE + '/*.png')):
            a = np.asarray(Image.open(f).convert('RGBA'))
            _frames.append(skia.Image.fromarray(np.ascontiguousarray(a), colorType=skia.kRGBA_8888_ColorType))
    return _frames


def draw(c, t, starts, x=50, y=72):
    fr = frames()
    for s in starts:
        i = int((t - s) * FPS)
        if 0 <= i < len(fr): c.drawImage(fr[i], x, y)
