"""Animation core for painted shots: a camera with continuous per-pixel depth parallax, plus character layers anchored to the ground.

- warp(): every pixel moves by the depth at its own location (smoothed and edge-aware), so the ground stays connected to the mountains with no tearing between bands.
- The character is not moved independently: its displacement equals the ground displacement at its foot point, so it never slides over the snow.
- decontam(): cleans the character edges of colour left over from the original background (prevents light or dark halos around hair and cloak).
"""
import json, os
import numpy as np, cv2

def decontam(rgba, solid=235, radius=(2, 4, 8, 16)):
    """Replace the colour of semi-transparent edge pixels with the colour of the nearest opaque pixels, keeping the alpha as is."""
    rgb = rgba[..., :3].astype(np.float32); a = rgba[..., 3]
    m = (a >= solid).astype(np.float32)
    fill = np.zeros_like(rgb); got = np.zeros(a.shape, np.float32)
    for r in radius:
        num = cv2.GaussianBlur(rgb * m[..., None], (0, 0), r); den = cv2.GaussianBlur(m, (0, 0), r)
        ok = (den > 1e-3) & (got == 0)
        fill[ok] = num[ok] / den[ok][:, None]; got[ok] = 1
    edge = (a < solid) & (got > 0)
    out = rgba.copy(); out[..., :3][edge] = np.clip(fill[edge], 0, 255).astype(np.uint8)
    return out

def smooth_depth(depth, guide, char_mask=None):
    d = depth.astype(np.float32)
    if d.max() > 1.5: d /= 255.
    if char_mask is not None and char_mask.any():                       # remove the character's depth from the plate (fill it from the ground around it)
        d8 = (d * 255).astype(np.uint8); d = cv2.inpaint(d8, cv2.dilate(char_mask, np.ones((9, 9), np.uint8)), 9, cv2.INPAINT_TELEA).astype(np.float32) / 255
    try:
        d = cv2.ximgproc.guidedFilter(guide, d, 8, 1e-3)
    except Exception:
        d = cv2.bilateralFilter(d, 9, .05, 6)
    return cv2.GaussianBlur(d, (0, 0), 2.0)

class Cam:
    """zoom: overall magnification · pan: displacement (px) of the nearest plane · far/near: share of the far and near planes in the motion"""
    def __init__(self, W, H, frame, zoom=1.0, pan=(0., 0.), center=None, far=.3, near=1.0):
        self.W, self.H = W, H; self.FW, self.FH = frame
        self.c = np.array(center if center else (W / 2, H / 2), np.float32)
        self.zoom, self.pan, self.far, self.near = zoom, np.array(pan, np.float32), far, near
    def k(self, d):  return self.far + (self.near - self.far) * d
    def scale(self, d): return 1 + (self.zoom - 1) * self.k(d)
    def shift(self, d): return self.pan[None] * np.asarray(self.k(d))[..., None] if np.ndim(d) else self.pan * self.k(d)
    def fwd(self, p, d):                                               # point in the image → on screen
        return self.c + (np.asarray(p, np.float32) - self.c) * self.scale(d) + self.pan * self.k(d)

def warp(img, depth, cam, iters=3, interp=cv2.INTER_CUBIC):
    """Backward mapping: for each output pixel find its source at the depth of the source itself (fixed-point iteration)."""
    H, W = depth.shape
    ys, xs = np.mgrid[0:H, 0:W].astype(np.float32); out = np.dstack([xs, ys])
    src = out.copy()
    for _ in range(iters):
        d = cv2.remap(depth, src[..., 0], src[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        s = cam.scale(d)[..., None]; sh = np.dstack([cam.pan[0] * cam.k(d), cam.pan[1] * cam.k(d)])
        src = cam.c + (out - cam.c - sh) / s
    return cv2.remap(img, src[..., 0], src[..., 1], interp, borderMode=cv2.BORDER_REFLECT), src

def place_char(base, base_depth_w, char_rgba, foot, foot_depth, cam, extra=(0., 0.), char_depth=None):
    """Draw the character on its ground point: its displacement and scale come from the ground depth under its feet. extra = small movement around the anchor (breathing/bob) only."""
    s = float(cam.scale(foot_depth)); f2 = cam.fwd(foot, foot_depth) + np.array(extra, np.float32)
    M = np.array([[s, 0, f2[0] - s * foot[0]], [0, s, f2[1] - s * foot[1]]], np.float32)
    H, W = base.shape[:2]
    c = cv2.warpAffine(char_rgba, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    a = c[..., 3:4].astype(np.float32) / 255
    if char_depth is not None:                                         # what is nearer than the character in the scene covers it (front snow or debris)
        occ = np.clip((base_depth_w - char_depth - .06) / .06, 0, 1)[..., None]; a = a * (1 - occ)
    return (c[..., :3] * a + base * (1 - a)).astype(np.uint8)

def crop_frame(img, cam):
    x0, y0 = int((cam.W - cam.FW) / 2), int((cam.H - cam.FH) / 2)
    return img[y0:y0 + cam.FH, x0:x0 + cam.FW]
