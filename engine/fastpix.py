"""4.27: fast per-pixel post-processing (multiply / add light layers, finish LUT + bloom screen + vignette, colour tint, grain).

The numpy versions in kit.py / atmos.py are the reference. These kernels do the same integer and float32 maths pixel by pixel
in one pass (no temporary full-frame arrays, no float conversions of the whole frame), so the picture is the same and a 1080p
frame is post-processed several times faster.  Numba is optional: without it `OK` is False and the callers keep the numpy path.

One deliberate difference with the numpy reference: finish() used uint16 maths for `x * vignette`, which wrapped to 0 on the
very rare pixel where the bloom screen pushed x to 256 at the vignette centre (a black speck). Here x is clamped to 255 first."""
import os
import numpy as np

OK = False
if not os.environ.get("TS_NO_FAST"):
    try:
        os.environ.setdefault("NUMBA_CACHE_DIR", os.path.join(os.path.expanduser("~"), ".cache", "trickat_numba"))
        import numba as _nb
        OK = True
    except Exception:
        OK = False

if OK:
    _jit = _nb.njit(cache=True, nogil=True, fastmath=False, boundscheck=False)

    @_jit
    def _multiply(buf, m):
        H, W = buf.shape[0], buf.shape[1]
        for y in range(H):
            for x in range(W):
                for c in range(3):
                    buf[y, x, c] = (np.uint32(buf[y, x, c]) * np.uint32(m[y, x, c]) + 127) // 255

    @_jit
    def _add(buf, g):
        H, W = buf.shape[0], buf.shape[1]
        for y in range(H):
            for x in range(W):
                for c in range(3):
                    v = np.uint32(buf[y, x, c]) + np.uint32(g[y, x, c])
                    buf[y, x, c] = 255 if v > 255 else v

    @_jit
    def _finish(buf, lut, bl, has_bloom, vg, has_vig):
        H, W = buf.shape[0], buf.shape[1]
        for y in range(H):
            for x in range(W):
                v = np.uint32(vg[y, x, 0]) if has_vig else np.uint32(256)
                for c in range(3):
                    p = np.uint32(lut[buf[y, x, c]])
                    if has_bloom:
                        b = np.uint32(bl[y, x, c])
                        p = p + b - ((p * b + 255) >> 8)
                    if has_vig:
                        if p > 255: p = 255
                        p = (p * v) >> 8
                    buf[y, x, c] = 255 if p > 255 else p

    @_jit
    def _tint(buf, m, a, mix, omm, desat, omd, contrast, lum):
        H, W = buf.shape[0], buf.shape[1]
        k128 = np.float32(128.0)
        for y in range(H):
            for x in range(W):
                x0 = np.float32(buf[y, x, 0]); x1 = np.float32(buf[y, x, 1]); x2 = np.float32(buf[y, x, 2])
                if desat != 0:
                    l = x0 * lum[0] + x1 * lum[1]; l = l + x2 * lum[2]
                    ld = l * desat
                    x0 = x0 * omd + ld; x1 = x1 * omd + ld; x2 = x2 * omd + ld
                if contrast != 1:
                    x0 = (x0 - k128) * contrast + k128; x1 = (x1 - k128) * contrast + k128; x2 = (x2 - k128) * contrast + k128
                for c in range(3):
                    xc = x0 if c == 0 else (x1 if c == 1 else x2)
                    yc = xc * m[c] + a[c]
                    o = xc * omm + yc * mix
                    if o < 0: o = np.float32(0.0)
                    if o > 255: o = np.float32(255.0)
                    buf[y, x, c] = np.uint8(o)

    @_jit
    def _grain(buf, g, amt):
        H, W = buf.shape[0], buf.shape[1]
        for y in range(H):
            gy = y // 2
            for x in range(W):
                d = g[gy, x // 2] * amt
                for c in range(3):
                    o = np.float32(buf[y, x, c]) + d
                    if o < 0: o = np.float32(0.0)
                    if o > 255: o = np.float32(255.0)
                    buf[y, x, c] = np.uint8(o)


def multiply(buf, m): _multiply(buf, m)
def add(buf, g): _add(buf, g)


def finish(buf, lut, bloom_buf, vig16):
    _finish(buf, lut, bloom_buf if bloom_buf is not None else buf, bloom_buf is not None, vig16 if vig16 is not None else _ONE, vig16 is not None)


_ONE = np.full((1, 1, 1), 256, np.uint16)


def tint(buf, mul, add_, mix, desat, contrast, lum):
    _tint(buf, np.asarray(mul, np.float32), np.asarray(add_, np.float32), np.float32(mix), np.float32(1 - mix), np.float32(desat), np.float32(1 - desat), np.float32(contrast), lum)


def grain(buf, g_half, amount_scale):
    _grain(buf, g_half, np.float32(amount_scale))


# ---------------------------------------------------------------- 4.27: background / light-mask / glow resampling with OpenCV
# skia's CPU bilinear sampler takes ~80 ms to draw the 2760x1600 background (and the same again for a light mask or glow layer)
# under a zoomed camera at 1080p; cv2.warpAffine does the same bilinear resample in ~17 ms on one core.  The result differs from
# skia by at most 1 colour level on under 0.1 % of the pixels (rounding), which is invisible.  TS_NO_FAST=1 turns it off.
CV = False
if not os.environ.get("TS_NO_FAST") and not os.environ.get("TS_NO_CV"):
    try:
        import cv2 as _cv2
        _cv2.setNumThreads(1)          # the render already runs one process per core
        CV = True
    except Exception:
        CV = False

TARGET = None                          # (canvas, buf) of the frame being drawn: set by render.draw_frame around shot.world()
_SH = np.array([[1, 0, .5], [0, 1, .5], [0, 0, 1]], np.float64); _SHI = np.linalg.inv(_SH)
_NP = {}


def image_array(img):
    """RGBA/BGRA numpy pixels of a skia image (cached by object id, the images live for the whole shot)."""
    k = id(img); v = _NP.get(k)
    if v is None or v[0] is not img:
        a = np.ascontiguousarray(img.toarray()); opaque = bool(a[..., 3].min() == 255)
        if len(_NP) > 24: _NP.clear()
        v = _NP[k] = (img, a, opaque)
    return v[1], v[2]


def _mat3(m):
    return np.array([[m.getScaleX(), m.getSkewX(), m.getTranslateX()], [m.getSkewY(), m.getScaleY(), m.getTranslateY()],
                     [m.getPerspX(), m.getPerspY(), m.get(8)]], np.float64)


def warp_into(dst, img, m, border):
    """Draw skia image `img` through skia matrix `m` (image px -> device px) into the cleared buffer `dst`, bilinear.
    Returns False (caller draws with skia) when the image is not opaque, so blending would matter."""
    a, opaque = image_array(img)
    if not opaque: return False
    M3 = _mat3(m); T = _SHI @ M3 @ _SH; H, W = dst.shape[0], dst.shape[1]; persp = abs(T[2, 0]) > 1e-12 or abs(T[2, 1]) > 1e-12
    # skia (no anti-aliasing) fills the device pixels whose centre lies inside the image rect and samples them clamped to the edge:
    # replicate the border, then clear the pixels whose centre maps outside the image (only when the image does not cover the frame)
    warp = (lambda src, out, fl, bm, bv: _cv2.warpPerspective(src, T, (W, H), dst=out, flags=fl, borderMode=bm, borderValue=bv)) if persp else \
           (lambda src, out, fl, bm, bv: _cv2.warpAffine(src, T[:2], (W, H), dst=out, flags=fl, borderMode=bm, borderValue=bv))
    warp(a, dst, _cv2.INTER_LINEAR, _cv2.BORDER_REPLICATE, 0)
    inv = np.linalg.inv(M3); h, w = a.shape[0], a.shape[1]; outside = False
    for X, Y in ((.5, .5), (W - .5, .5), (.5, H - .5), (W - .5, H - .5)):
        u = inv @ np.array([X, Y, 1.0]); u = u[:2] / u[2]
        if u[0] < 0 or u[1] < 0 or u[0] >= w or u[1] >= h: outside = True; break
    if outside:
        cov = _COV.get((h, w))
        if cov is None: cov = _COV[(h, w)] = np.full((h, w), 255, np.uint8)
        # nearest-neighbour through the same centre-aligned map: round(u - .5) = floor(u), in range <=> the device centre is inside
        mk = np.empty((H, W), np.uint8)
        if persp: _cv2.warpPerspective(cov, T, (W, H), dst=mk, flags=_cv2.INTER_NEAREST, borderMode=_cv2.BORDER_CONSTANT, borderValue=0)
        else: _cv2.warpAffine(cov, T[:2], (W, H), dst=mk, flags=_cv2.INTER_NEAREST, borderMode=_cv2.BORDER_CONSTANT, borderValue=0)
        dst[mk == 0] = border
    return True


_COV = {}


def draw_image_fast(c, img, ox, oy, scale=1.0):
    """Used by Shot.draw_bg: when `c` is the frame canvas (nothing drawn on it yet, no clip), resample straight into its pixels."""
    if not CV or TARGET is None or TARGET[0] is not c: return False
    buf = TARGET[1]; cb = c.getDeviceClipBounds()
    if cb.left() > 0 or cb.top() > 0 or cb.right() < buf.shape[1] or cb.bottom() < buf.shape[0]: return False
    c.save(); c.translate(ox, oy)
    if scale != 1.0: c.scale(scale, scale)
    m = c.getTotalMatrix(); c.restore()
    return warp_into(buf, img, m, (0, 0, 0, 255))


# ---------------------------------------------------------------- 4.27: face light at night
# The night multiply mask is built once per shot, with light pools where the actors START. Faces ended up grey-blue at the
# pool edge, and an actor who walks leaves the light behind. Each frame, the darkness in the mask is lifted around every
# visible head toward a warm lamp tone T: m = T - (T - m) * (1 - k * (1 - d^2)^2), d = distance / radius (a soft key light that
# follows the face; a channel already brighter than T is left alone).
def _lift_py(m, discs, tgt):
    H, W = m.shape[0], m.shape[1]
    for cx, cy, r, k in discs:
        x0, x1 = max(0, int(cx - r)), min(W, int(cx + r) + 1); y0, y1 = max(0, int(cy - r)), min(H, int(cy + r) + 1)
        if x0 >= x1 or y0 >= y1: continue
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float64); d2 = ((xx + .5 - cx) ** 2 + (yy + .5 - cy) ** 2) / (r * r)
        f = np.where(d2 < 1, k * (1 - d2) ** 2, 0.0); q = (256 - np.floor(f * 256)).astype(np.uint32)[..., None]
        T = np.asarray(tgt, np.int64); sub = m[y0:y1, x0:x1, :3].astype(np.int64)
        m[y0:y1, x0:x1, :3] = np.where(sub < T, T - (((T - sub) * q) >> 8), sub).astype(np.uint8)


if OK:
    @_jit
    def _lift_nb(m, discs, tgt):
        H, W = m.shape[0], m.shape[1]
        for i in range(discs.shape[0]):
            cx, cy, r, k = discs[i, 0], discs[i, 1], discs[i, 2], discs[i, 3]
            x0 = max(0, int(cx - r)); x1 = min(W, int(cx + r) + 1); y0 = max(0, int(cy - r)); y1 = min(H, int(cy + r) + 1)
            for y in range(y0, y1):
                for x in range(x0, x1):
                    d2 = ((x + .5 - cx) ** 2 + (y + .5 - cy) ** 2) / (r * r)
                    if d2 >= 1: continue
                    q = np.uint32(256 - np.floor(k * (1 - d2) ** 2 * 256))
                    for c in range(3):
                        v = np.int64(m[y, x, c]); T = np.int64(tgt[c])
                        if v < T: m[y, x, c] = T - (((T - v) * np.int64(q)) >> 8)


def lift(m, discs, tgt=(255, 236, 212)):
    """tgt: the lamp tone in the buffer's channel order (render passes it BGR-aware)."""
    if not discs: return
    if OK and m.flags.c_contiguous: _lift_nb(m, np.asarray(discs, np.float64), np.asarray(tgt, np.int64))
    else: _lift_py(m, discs, tgt)
