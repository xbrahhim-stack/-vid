"""Animate a painted shot (artwork approved by the user) without changing its drawing: camera + environmental effects + small character movements.

    python3 anime/artshot.py SPEC_MODULE SHOT [--still t] [--out file.mp4]

SPEC_MODULE: a Python file holding SHOTS = {"S01": {...}, ...} (see projects/zankyo/ep01/opening_art.py).
All coordinates are in the shot's working-canvas pixels (layers/<S>_work.png); the frame is cropped from its centre at 1920×1080.

Principles:
- The drawing does not change: all motion is a smooth displacement of existing pixels or soft light on top of them; no repainting.
- The camera is a depth warp per pixel (artanim.warp) so the ground stays connected to what lies behind it.
- A character moves with the depth of its place (dc); with dc = the ground depth under its feet it never slides.
- Faces: only the iris inside the eye moves (a small shift fading inside the eye); no other warp touches the face.
"""
import importlib.util, json, math, os, subprocess, sys
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import artanim as A

FPS = 24; FW, FH = 1920, 1080

def ease(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)
def lerp(a, b, t): return np.asarray(a, np.float32) * (1 - t) + np.asarray(b, np.float32) * t

def flick(t, seed, fast=1.0):
    """Natural fire flicker: a sum of sines with random frequencies (~-1..1)."""
    r = np.random.default_rng(seed); f = r.uniform(2.5, 9.0, 5) * fast; p = r.uniform(0, 6.3, 5); w = r.uniform(.4, 1, 5)
    return float(np.sum(w * np.sin(2 * np.pi * f * t + p)) / np.sum(w))

class Field:
    """A smooth, time-varying 2D vector field (for smoke, fog and swirling), computed on a coarse grid then upscaled."""
    def __init__(self, W, H, seed, scale=260.0, speed=.25, n=5, step=8):
        r = np.random.default_rng(seed); self.W, self.H, self.step = W, H, step
        ys, xs = np.mgrid[0:H:step, 0:W:step].astype(np.float32); self.xs, self.ys = xs, ys
        ang = r.uniform(0, 2 * np.pi, n); k = 2 * np.pi / (scale * r.uniform(.6, 1.6, n))
        self.kx, self.ky = np.cos(ang) * k, np.sin(ang) * k; self.w = 2 * np.pi * speed * r.uniform(.5, 1.5, n)
        self.p = r.uniform(0, 2 * np.pi, (2, n)); self.amp = r.uniform(.5, 1, n)
    def __call__(self, t):
        dx = np.zeros_like(self.xs); dy = np.zeros_like(self.xs)
        for i in range(len(self.w)):
            ph = self.kx[i] * self.xs + self.ky[i] * self.ys + self.w[i] * t
            dx += self.amp[i] * np.sin(ph + self.p[0, i]); dy += self.amp[i] * np.cos(ph * .9 + self.p[1, i])
        s = self.amp.sum() * .5
        return (cv2.resize(dx / s, (self.W, self.H), interpolation=cv2.INTER_CUBIC), cv2.resize(dy / s, (self.W, self.H), interpolation=cv2.INTER_CUBIC))

class Particles:
    """Snow / embers / dust in frame space. layer=back (behind characters) or front."""
    def __init__(self, kind, n, seed, layer="back", vel=(0, 0), size=(1, 3), color=(255, 255, 255), area=(0, 0, FW, FH), sway=8.0, blur=0.0, glow=0.0, alpha=1.0, flick_amt=0.0):
        r = np.random.default_rng(seed); x0, y0, x1, y1 = area
        self.p = np.c_[r.uniform(x0, x1, n), r.uniform(y0, y1, n)].astype(np.float32); self.area = area
        self.v = (np.array(vel, np.float32)[None] * r.uniform(.6, 1.4, (n, 1))).astype(np.float32)
        self.s = r.uniform(*size, n).astype(np.float32); self.ph = r.uniform(0, 6.3, n); self.fr = r.uniform(.2, .6, n)
        self.kind, self.layer, self.color, self.sway, self.blur, self.glow, self.alpha, self.fa = kind, layer, np.array(color, np.float32), sway, blur, glow, alpha, flick_amt
    def draw(self, t):
        x0, y0, x1, y1 = self.area; w, h = x1 - x0, y1 - y0
        P = self.p + self.v * t; P[:, 0] += self.sway * np.sin(2 * np.pi * self.fr * t + self.ph)
        P[:, 0] = x0 + np.mod(P[:, 0] - x0, w); P[:, 1] = y0 + np.mod(P[:, 1] - y0, h)
        a = np.zeros((FH, FW), np.float32)
        for (x, y), s, ph in zip(P, self.s, self.ph):
            b = 1.0 if not self.fa else max(0.0, 1 - self.fa * (.5 + .5 * math.sin(7 * t + ph * 3)))
            cv2.circle(a, (int(x * 4), int(y * 4)), max(1, int(s * 4)), b, -1, cv2.LINE_AA, 2)
        if self.blur: a = cv2.GaussianBlur(a, (0, 0), self.blur)
        if self.glow: a = a + cv2.GaussianBlur(a, (0, 0), 6) * self.glow
        return np.clip(a * self.alpha, 0, 1.5)

def fog_tile(seed, W, H):
    r = np.random.default_rng(seed); n = np.zeros((H, W), np.float32)
    for s, g in [(180, 1.0), (70, .5), (28, .22)]:
        z = r.standard_normal((H // s * 2 + 3, W // s * 2 + 3)).astype(np.float32)
        n += cv2.resize(z, (W, H), interpolation=cv2.INTER_CUBIC) * g
    n = (n - n.min()) / (n.max() - n.min()); return np.clip((n - .35) / .5, 0, 1) ** 1.4

class Shot:
    def __init__(self, spec, root):
        self.sp = spec; self.root = root; L = lambda f: os.path.join(root, f)
        self.base = cv2.imread(L(spec["base"])).astype(np.float32)
        H, W = self.base.shape[:2]; self.W, self.H = W, H
        dep = cv2.imread(L(spec["depth"]), 0)
        dep = cv2.resize(dep, (W, H)) if dep.shape != (H, W) else dep
        if spec.get("depth_flat") is not None: self.D = np.full((H, W), spec["depth_flat"], np.float32)
        else: self.D = A.smooth_depth(dep, cv2.cvtColor(self.base.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32) / 255)
        self.ld = lambda f, flag=0: None if f is None else cv2.resize(cv2.imread(L(f), flag), (W, H)).astype(np.float32) / (255 if flag == 0 else 1)
        self.fx = spec.get("fx", []); self.masks = {}
        for e in self.fx:
            if "mask" in e and e["mask"] not in self.masks: self.masks[e["mask"]] = self.ld(e["mask"])
            if e.get("ids"): self.masks[e["ids"]] = cv2.resize(cv2.imread(L(e["ids"]), 0), (W, H), interpolation=cv2.INTER_NEAREST).astype(np.float32)
            if e.get("protect"): self.masks[e["protect"]] = self.ld(e["protect"])
        self.fields = {i: Field(W, H, 11 + i, e.get("scale", 260), e.get("speed", .2)) for i, e in enumerate(self.fx) if e["type"] in ("drift", "swirl")}
        self.chars = []
        for c in spec.get("chars", []):
            rgba = cv2.imread(L(c["file"]), cv2.IMREAD_UNCHANGED)
            if rgba.shape[:2] != (H, W): rgba = cv2.resize(rgba, (W, H))
            if c.get("decontam", True): rgba = A.decontam(rgba)
            ch = dict(c, rgba=rgba.astype(np.float32))
            for key in ("hair", "cloak"):
                if c.get(key): ch[key + "_m"] = self.ld(c[key]["mask"])
            if c.get("rim_flicker"):
                a = rgba[..., 3].astype(np.float32) / 255; s = 9
                ch["rim_m"] = np.clip(a - cv2.GaussianBlur(cv2.erode(a, np.ones((s, s), np.uint8)), (0, 0), 5), 0, 1)
                ch["rim_m"] *= np.interp(np.arange(H), [0, H * .55, H], [1, .7, .2])[:, None]
            ys, xs = np.where(rgba[..., 3] > 128); ch["bottom"] = (float(np.median(xs)), float(ys.max())) if len(xs) else (W / 2, H)
            self.chars.append(ch)
        self.parts = [Particles(**p) for p in spec.get("particles", [])]
        self.fogs = []
        for i, f in enumerate(spec.get("fog", [])):
            tile = fog_tile(100 + i, FW * 2, FH * 2)
            zone = np.ones((FH, FW), np.float32)
            if "band" in f:
                y0, y1, soft = f["band"]; yy = np.arange(FH, dtype=np.float32)[:, None]
                zone = np.clip(np.minimum((yy - y0) / soft + 1, (y1 - yy) / soft + 1), 0, 1) * np.ones((1, FW), np.float32)
            if "zone_mask" in f:
                zm = self.ld(f["zone_mask"]); zone = zone * A.crop_frame(cv2.GaussianBlur(zm, (0, 0), 25), self._cam(0))
            self.fogs.append((f, tile, zone))
        self.title = None
        if spec.get("title"):
            ti = cv2.imread(L(spec["title"]["file"]), cv2.IMREAD_UNCHANGED).astype(np.float32); self.title = (spec["title"], ti)
        self.vig = self._vignette(spec.get("vignette", .28))

    def _vignette(self, k):
        yy, xx = np.mgrid[0:FH, 0:FW].astype(np.float32); r = np.hypot((xx - FW / 2) / (FW / 2), (yy - FH / 2) / (FH / 2))
        return (1 - k * np.clip(r - .55, 0, 1) ** 1.6)[..., None]

    def _cam(self, t):
        c = self.sp["cam"]; u = ease(t / self.sp["dur"]) if c.get("ease", True) else t / self.sp["dur"]
        z = float(lerp(*c.get("zoom", (1, 1)), u)); pan = lerp(*c.get("pan", ((0, 0), (0, 0))), u)
        if c.get("shake"): pan = pan + np.array([math.sin(t * 1.3) * c["shake"], math.sin(t * 1.7 + 1) * c["shake"] * .6], np.float32)
        return A.Cam(self.W, self.H, (FW, FH), zoom=z, pan=tuple(pan), center=c.get("center"), far=c.get("far", .3), near=c.get("near", 1.0))

    def _base_fx(self, t):
        img = self.base.copy(); H, W = self.H, self.W
        dx = np.zeros((H, W), np.float32); dy = np.zeros((H, W), np.float32)
        for i, e in enumerate(self.fx):
            ty = e["type"]; m = self.masks.get(e.get("mask"))
            if ty == "flicker":
                f = flick(t, e.get("seed", i), e.get("fast", 1.0)) * e.get("amp", .08)
                tint = np.array(e.get("tint", (1, 1, 1)), np.float32)
                img = img * (1 + f * m[..., None] * tint)
            elif ty == "flicker_ids":
                ids = self.masks[e["ids"]]; fr = .35 + (ids / 255.) * .9; ph = ids * .37
                f = np.sin(2 * np.pi * fr * t + ph) * .6 + np.sin(2 * np.pi * fr * 2.3 * t + ph * 1.7) * .4
                img = img * (1 + (f * e.get("amp", .06) * m)[..., None])
            elif ty == "pulse":
                p = .5 + .5 * math.sin(2 * math.pi * t / e["period"] + e.get("phase", 0)); p = p ** e.get("sharp", 1.5)
                col = np.array(e.get("color", (40, 30, 255)), np.float32)
                img = img * (1 + (e.get("amp", .15) * p * m)[..., None] * e.get("gain_mul", 1.0)) + col * (e.get("add", .0) * p * m)[..., None]
            elif ty in ("drift", "swirl"):
                fx_, fy_ = self.fields[i](t); a = e.get("amp", 6.0)
                w = m if m is not None else 1.0
                if e.get("protect"): w = w * (1 - self.masks[e["protect"]])
                vx, vy = e.get("vel", (0, 0))
                dx += w * (fx_ * a + vx * t); dy += w * (fy_ * a + vy * t)
            elif ty == "vortex":
                cx, cy = e["center"]; R = e["radius"]; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
                r = np.hypot(xx - cx, yy - cy); wgt = np.exp(-((r - R * .85) / (R * .55)) ** 2)
                if m is not None: wgt = wgt * (1 - m)                          # mask here = what must not turn (the floor)
                th = math.radians(e["deg_per_s"] * t) * wgt; c, s = np.cos(th), np.sin(th)
                sx = cx + (xx - cx) * c - (yy - cy) * s; sy = cy + (xx - cx) * s + (yy - cy) * c
                dx += xx - sx; dy += yy - sy
        if np.abs(dx).max() > .01 or np.abs(dy).max() > .01:
            ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
            img = cv2.remap(img, xs - dx, ys - dy, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        return img

    def _char(self, ch, t):
        rgba = ch["rgba"]; H, W = self.H, self.W
        dx = np.zeros((H, W), np.float32); dy = np.zeros((H, W), np.float32)
        ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
        for key, defa in (("hair", 2.5), ("cloak", 3.5)):
            if ch.get(key):
                c = ch[key]; m = ch[key + "_m"]; a = c.get("amp", defa); T = c.get("period", 2.8); d = c.get("dir", (1, .25))
                wave = np.sin(2 * np.pi * t / T - ys / c.get("wavelen", 140.) - xs / 400.) * .7 + np.sin(2 * np.pi * t / (T * .47) - ys / 60. + 1.3) * .3
                dx += m * a * (d[0] * wave + c.get("bias", 0) * d[0]); dy += m * a * d[1] * wave
        if ch.get("breath"):
            b = ch["breath"]; px, py = b.get("pivot", ch["bottom"])
            sc = b.get("amp", 1.5) * math.sin(2 * math.pi * t / b.get("period", 3.5) + b.get("phase", 0)) / max(1.0, py - b.get("top", 0))
            w = np.clip((py - ys) / max(1.0, py - b.get("top", 0)), 0, 1)
            dy += -(py - ys) * sc * w * (rgba[..., 3] > 0)
        for e in ch.get("eyes", []):
            ex, ey = e["iris"]; r = e["r"]; sh = self._gaze(t, e)
            g = np.exp(-((xs - ex) ** 2 + (ys - ey) ** 2) / (2 * (r * .62) ** 2))
            dx += g * sh[0]; dy += g * sh[1]
        if np.abs(dx).max() > .01 or np.abs(dy).max() > .01:
            rgba = cv2.remap(rgba, xs - dx, ys - dy, cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
        if ch.get("rim_flicker"):
            f = flick(t, 7, 1.0) * ch["rim_flicker"]; rgba = rgba.copy(); rgba[..., :3] *= (1 + f * ch["rim_m"])[..., None]
        return rgba

    def _gaze(self, t, e):
        """Gaze: still, then a quick move (0.15 s) to a new point, then still — as eyes move in anime."""
        keys = e.get("gaze", [(0, (0, 0))]); sh = np.array(keys[0][1], np.float32)
        for (t0, p0), (t1, p1) in zip(keys, keys[1:]):
            if t >= t1: sh = np.array(p1, np.float32)
            elif t >= t0: sh = lerp(p0, p1, ease((t - t1 + .15) / .15)) if t > t1 - .15 else np.array(p0, np.float32)
        return sh * e.get("scale", 1.0)

    def frame(self, t):
        cam = self._cam(t)
        base = self._base_fx(t)
        img, _ = A.warp(base, self.D, cam)
        Dw, _ = A.warp(self.D, self.D, cam) if any(c.get("occlude") for c in self.chars) else (None, None)
        fr = A.crop_frame(img, cam).astype(np.float32)
        back = [p for p in self.parts if p.layer == "back"]; front = [p for p in self.parts if p.layer == "front"]
        for p in back: fr = self._part(fr, p, t)
        for f, tile, zone in self.fogs:
            if f.get("layer", "back") == "back": fr = self._fog(fr, f, tile, zone, t)
        for ch in sorted(self.chars, key=lambda c: c.get("order", 0)):
            rgba = self._char(ch, t); dc = ch["depth"]
            s = float(cam.scale(dc)); off = cam.fwd((0, 0), dc)
            M = np.array([[s, 0, off[0]], [0, s, off[1]]], np.float32)
            c = cv2.warpAffine(rgba, M, (self.W, self.H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
            a = c[..., 3:4] / 255.
            if ch.get("occlude") and Dw is not None: a = a * (1 - np.clip((Dw - dc - .06) / .06, 0, 1))[..., None]
            cf = A.crop_frame(c[..., :3], cam); af = A.crop_frame(a, cam)
            fr = cf * af + fr * (1 - af)
        for f, tile, zone in self.fogs:
            if f.get("layer") == "front": fr = self._fog(fr, f, tile, zone, t)
        for p in front: fr = self._part(fr, p, t)
        if self.sp.get("bloom"):
            b = self.sp["bloom"]; lum = fr.max(2, keepdims=True); hi = np.clip((lum - b.get("th", 200)) / 55, 0, 1) * fr
            fr = fr + cv2.GaussianBlur(hi, (0, 0), b.get("r", 18)) * b.get("k", .35)
        if self.title:
            tsp, ti = self.title; a0, a1 = tsp.get("fade", (.6, 1.6)); al = ease((t - a0) / max(.01, a1 - a0))
            if al > 0:
                sc = 1 + tsp.get("grow", .015) * t / self.sp["dur"]; tim = cv2.warpAffine(ti, np.array([[sc, 0, FW / 2 * (1 - sc)], [0, sc, FH / 2 * (1 - sc)]], np.float32), (FW, FH))
                ta = tim[..., 3:4] / 255. * al; fr = tim[..., :3] * ta + fr * (1 - ta)
        fr = fr * self.vig
        g = self.sp.get("grain", 2.0)
        if g: fr = fr + np.random.default_rng(int(t * 1000)).normal(0, g, (FH // 2, FW // 2, 1)).repeat(2, 0).repeat(2, 1)
        fi = self.sp.get("fade_in", 0); fo = self.sp.get("fade_out", 0)
        k = 1.0
        if fi: k *= ease(t / fi)
        if fo: k *= ease((self.sp["dur"] - t) / fo)
        return np.clip(fr * k, 0, 255).astype(np.uint8)

    def _part(self, fr, p, t):
        a = p.draw(t)[..., None]
        if p.kind in ("ember", "glow"): return fr + p.color * a                                     # additive light
        return fr * (1 - np.clip(a, 0, 1)) + p.color * np.clip(a, 0, 1)

    def _fog(self, fr, f, tile, zone, t):
        vx, vy = f.get("vel", (12, 0)); ox = int(abs(vx * t)) % FW; oy = int(abs(vy * t)) % FH
        if vx < 0: ox = FW - ox
        n = tile[oy:oy + FH, ox:ox + FW]
        a = (n * zone * f.get("alpha", .2))[..., None]; col = np.array(f.get("color", (200, 190, 185)), np.float32)
        return fr * (1 - a) + col * a

def load_spec(path):
    sp = importlib.util.spec_from_file_location("shots", path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m

def render(spec_path, shot, out=None, still=None, fps=FPS):
    m = load_spec(spec_path); spec = m.SHOTS[shot]; root = os.path.join(m.ART, shot, "layers")
    S = Shot(spec, root)
    if still is not None:
        f = S.frame(float(still)); p = out or os.path.join(m.ART, "_review", f"{shot}_t{still}.png"); cv2.imwrite(p, f); return p
    out = out or os.path.join(m.RENDER, f"{shot}.mp4"); os.makedirs(os.path.dirname(out), exist_ok=True)
    n = int(round(spec["dur"] * fps))
    pr = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{FW}x{FH}", "-r", str(fps), "-i", "-",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for i in range(n):
        pr.stdin.write(S.frame(i / fps).tobytes())
        if i % 24 == 0: print(f"{shot} {i}/{n}", flush=True)
    pr.stdin.close(); pr.wait(); return out

if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(); ap.add_argument("spec"); ap.add_argument("shot"); ap.add_argument("--still", type=float); ap.add_argument("--out")
    a = ap.parse_args(); print(render(a.spec, a.shot, a.out, a.still))
