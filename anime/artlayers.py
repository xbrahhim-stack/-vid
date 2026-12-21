"""Prepare an approved still (ChatGPT / painted artwork) for limited 2D animation: upscale with camera margin,
cut the character out, inpaint the clean plate behind them, and split the plate into depth layers.

    python3 anime/artlayers.py SHOT_DIR --key S01_key.png --char 780,630,970,815 --bands 0.30,0.52,0.80

Outputs in SHOT_DIR/layers/:
  <S>_work.png          the key upscaled to the working size (W x H with margin), untouched otherwise
  <S>_char.png          the character cut out (RGBA), <S>_char_mask.png its alpha
  <S>_plate.png         the key with the character removed (inpainted)
  <S>_depth.png         the depth map (white = near)
  <S>_L0..Ln.png        depth layers, far -> near (RGBA, full canvas; hidden areas inpainted so parallax never opens holes)
  <S>_layers_preview.png a contact sheet for review
Depth model: Depth Anything V2 small (ONNX). Character cut-out: rembg isnet-anime.
"""
import argparse, json, os, sys
import numpy as np, cv2

OUT_W, OUT_H, MARGIN = 1920, 1080, 1.088           # working canvas = 1920x1080 * margin, for camera moves
DEPTH_ONNX = os.environ.get("DEPTH_ONNX", "/tmp/claude-0/s/417563996474/scratchpad/models/depth_v2_small.onnx")

def upscale(img):
    W, H = int(OUT_W * MARGIN) // 2 * 2, int(OUT_H * MARGIN) // 2 * 2
    h, w = img.shape[:2]; s = max(W / w, H / h)
    big = cv2.resize(img, (int(round(w * s)), int(round(h * s))), interpolation=cv2.INTER_LANCZOS4)
    bl = cv2.GaussianBlur(big, (0, 0), 1.0); big = cv2.addWeighted(big, 1.35, bl, -.35, 0)          # gentle unsharp after the upscale
    y0 = (big.shape[0] - H) // 2; x0 = (big.shape[1] - W) // 2
    return big[y0:y0 + H, x0:x0 + W], s, x0, y0

def depth(img):
    import onnxruntime as ort
    sess = ort.InferenceSession(DEPTH_ONNX, providers=["CPUExecutionProvider"])
    x = cv2.resize(cv2.cvtColor(img, cv2.COLOR_BGR2RGB), (518, 518), interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255
    x = (x - [.485, .456, .406]) / [.229, .224, .225]
    out = sess.run(None, {sess.get_inputs()[0].name: x.transpose(2, 0, 1)[None].astype(np.float32)})[0]
    d = cv2.resize(out.reshape(out.shape[-2:]), (img.shape[1], img.shape[0]), interpolation=cv2.INTER_CUBIC)
    d = (d - d.min()) / (d.max() - d.min() + 1e-6)
    return cv2.GaussianBlur(d, (0, 0), 3)

def cut_character(img, box, d=None):
    """Character alpha (0..1) on the full canvas. Large figures: rembg isnet-anime on a padded crop.
    Small figures (under ~260 px tall): GrabCut seeded by the box and, when given, by the depth map
    (the character is nearer than the ground behind it), then a soft matte edge."""
    x0, y0, x1, y1 = box
    if (y1 - y0) < 260:
        pad = 40; X0, Y0, X1, Y1 = max(0, x0 - pad), max(0, y0 - pad), min(img.shape[1], x1 + pad), min(img.shape[0], y1 + pad)
        crop = img[Y0:Y1, X0:X1]; m = np.full(crop.shape[:2], cv2.GC_BGD, np.uint8)
        m[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0] = cv2.GC_PR_BGD
        lum = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY).astype(np.float32)
        inside = np.zeros_like(lum, bool); inside[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0] = True
        ground = np.median(lum[~inside]) if (~inside).any() else lum.mean()
        seed = inside & (lum < ground - 45)
        if d is not None:      # depth decides: clearly nearer than the ground = the figure, clearly farther = background
            dc = d[Y0:Y1, X0:X1]; dr = np.percentile(dc[inside], 97)
            seed = inside & (dc > dr * .78) & (lum < ground - 25)
            m[inside & (dc < dr * .55)] = cv2.GC_BGD
            m[inside & (dc < dr * .8) & (lum > ground - 10)] = cv2.GC_BGD
        m[seed] = cv2.GC_PR_FGD
        core = cv2.erode(seed.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0; m[core] = cv2.GC_FGD
        bg, fg = np.zeros((1, 65), np.float64), np.zeros((1, 65), np.float64)
        cv2.grabCut(crop, m, None, bg, fg, 6, cv2.GC_INIT_WITH_MASK)
        a = np.isin(m, (cv2.GC_FGD, cv2.GC_PR_FGD)).astype(np.float32)
        n, lab, st, _ = cv2.connectedComponentsWithStats(a.astype(np.uint8))               # keep the main body (and pieces touching it)
        if n > 1:
            big = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]); keep = np.zeros_like(a)
            for i in range(1, n):
                if i == big or st[i, cv2.CC_STAT_AREA] > st[big, cv2.CC_STAT_AREA] * .08: keep[lab == i] = 1
            a = keep
        a = cv2.GaussianBlur(a, (0, 0), .8)
        full = np.zeros(img.shape[:2], np.float32); full[Y0:Y1, X0:X1] = a
        return full
    from rembg import remove, new_session
    pw, ph = int((x1 - x0) * .6), int((y1 - y0) * .6)
    X0, Y0, X1, Y1 = max(0, x0 - pw), max(0, y0 - ph), min(img.shape[1], x1 + pw), min(img.shape[0], y1 + ph)
    if (x1 - x0) > img.shape[1] * .45: X0, Y0, X1, Y1 = 0, 0, img.shape[1], img.shape[0]      # a large figure: the model sees the whole image (cropping breaks it)
    crop = img[Y0:Y1, X0:X1]
    k = min(1.0, 1600 / max(crop.shape[:2]))                                  # the model fails on very large images: run it at ≤1600 then scale the mask up
    small = cv2.resize(crop, None, fx=k, fy=k, interpolation=cv2.INTER_AREA) if k < 1 else crop
    rgba = remove(cv2.cvtColor(small, cv2.COLOR_BGR2RGB), session=new_session("isnet-anime"), post_process_mask=True)
    a = np.asarray(rgba)[..., 3].astype(np.float32) / 255
    if k < 1: a = cv2.resize(a, (crop.shape[1], crop.shape[0]), interpolation=cv2.INTER_CUBIC).clip(0, 1)
    keep = np.zeros_like(a); keep[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0] = 1
    a *= cv2.GaussianBlur(keep, (0, 0), 3)
    full = np.zeros(img.shape[:2], np.float32); full[Y0:Y1, X0:X1] = a
    return full

def inpaint(img, mask, r=9):
    """Fill mask (uint8 0/255) from its surroundings. Large holes are filled at low resolution and blended in."""
    if mask.max() == 0: return img.copy()
    f = 4
    small = cv2.inpaint(cv2.resize(img, None, fx=1 / f, fy=1 / f, interpolation=cv2.INTER_AREA),
                        (cv2.resize(mask, None, fx=1 / f, fy=1 / f, interpolation=cv2.INTER_AREA) > 0).astype(np.uint8) * 255, r, cv2.INPAINT_TELEA)
    coarse = cv2.resize(small, (img.shape[1], img.shape[0]), interpolation=cv2.INTER_CUBIC)
    fine = cv2.inpaint(img, cv2.dilate(mask, np.ones((3, 3), np.uint8)), 5, cv2.INPAINT_TELEA)
    big = cv2.dilate(mask, np.ones((25, 25), np.uint8)) > 0
    thin = cv2.erode(mask, np.ones((25, 25), np.uint8)) > 0                       # deep inside a big hole: the coarse fill
    out = img.copy(); out[big] = fine[big]; out[thin] = coarse[thin]
    return out

def patch_fill(img, hole):
    """Fill a small hole with real texture: copy the same rows from beside it (the side whose edge matches best),
    colour-matched to the ring around the hole and feathered in. Keeps grain and detail that inpainting smears."""
    ys, xs = np.where(hole > 0); x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max(); w = x1 - x0 + 30
    ring = (cv2.dilate(hole, np.ones((15, 15), np.uint8)) > 0) & (hole == 0)
    best = None
    for dx in (w, -w, 2 * w, -2 * w):
        M = np.float32([[1, 0, -dx], [0, 1, 0]]); src = cv2.warpAffine(img, M, (img.shape[1], img.shape[0]), borderMode=cv2.BORDER_REFLECT)
        err = np.mean(np.abs(src[ring].astype(np.float32) - img[ring].astype(np.float32)))
        if best is None or err < best[0]: best = (err, src)
    src = best[1].astype(np.float32)
    src += (img[ring].astype(np.float32).mean(0) - src[ring].mean(0))                  # match the local colour
    m = cv2.GaussianBlur((hole > 0).astype(np.float32), (0, 0), 6); m = np.clip(m * 1.6, 0, 1)[..., None]
    return np.clip(src * m + img.astype(np.float32) * (1 - m), 0, 255).astype(np.uint8)

def fx_masks(img, d, out, S):
    """Masks for environmental animation: fire (bright saturated orange: flicker + glow), fire reflections on the ground
    (shimmer), smoke (dark warm haze in the upper frame: slow drift). Saved as grey PNGs (white = effect)."""
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV); h, s_, v = [hsv[..., i].astype(np.float32) for i in range(3)]
    H = img.shape[0]; yy = np.arange(H)[:, None] / H
    fire = ((h < 28) | (h > 170)) & (s_ > 110) & (v > 150)
    fire = cv2.GaussianBlur(fire.astype(np.float32), (0, 0), 2)
    refl = fire * (yy > .62) * (d > .25)                    # flames mirrored in puddles, low in the frame
    flame = fire * (1 - (yy > .62) * (d > .25))
    smoke = ((s_ < 160) & (v > 25) & (v < 120) & ((h < 25) | (h > 160))).astype(np.float32) * (yy < .55) * (d < .2)
    smoke = cv2.GaussianBlur(smoke, (0, 0), 9)
    for nm, m in (("fire", flame), ("fire_reflect", refl), ("smoke", smoke)):
        cv2.imwrite(os.path.join(out, f"{S}_mask_{nm}.png"), (np.clip(m, 0, 1) * 255).astype(np.uint8))
    return ["fire", "fire_reflect", "smoke"]

def main(argv):
    ap = argparse.ArgumentParser(); ap.add_argument("shot_dir"); ap.add_argument("--key", required=True)
    ap.add_argument("--char", help="x0,y0,x1,y1 around the character in the ORIGINAL image's pixels")
    ap.add_argument("--bands", default="0.33,0.55,0.8", help="depth thresholds (0 far .. 1 near) between layers")
    ap.add_argument("--fx", action="store_true", help="also write fire / reflection / smoke masks for environmental animation")
    a = ap.parse_args(argv)
    S = os.path.basename(os.path.normpath(a.shot_dir)); out = os.path.join(a.shot_dir, "layers"); os.makedirs(out, exist_ok=True)
    src = cv2.imread(os.path.join(a.shot_dir, a.key), cv2.IMREAD_COLOR)
    work, s, ox, oy = upscale(src); cv2.imwrite(os.path.join(out, f"{S}_work.png"), work)
    H, W = work.shape[:2]; info = dict(shot=S, key=a.key, src_size=[src.shape[1], src.shape[0]], work_size=[W, H], scale=s, offset=[ox, oy], frame=[OUT_W, OUT_H])
    plate = work
    if a.char:
        x0, y0, x1, y1 = [int(round(float(v) * s)) for v in a.char.split(",")]; x0 -= ox; x1 -= ox; y0 -= oy; y1 -= oy
        x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)                                   # rounding can push the box outside the canvas
        al = cut_character(work, (x0, y0, x1, y1), depth(work))
        rgba = np.dstack([work, (al * 255).astype(np.uint8)]); cv2.imwrite(os.path.join(out, f"{S}_char.png"), rgba)
        cv2.imwrite(os.path.join(out, f"{S}_char_mask.png"), (al * 255).astype(np.uint8))
        hole = cv2.dilate((al > .08).astype(np.uint8) * 255, np.ones((9, 9), np.uint8))
        plate = patch_fill(work, hole) if hole.sum() / 255 < 120000 else inpaint(work, hole); cv2.imwrite(os.path.join(out, f"{S}_plate.png"), plate)
        ys, xs = np.where(al > .5); info["char_box"] = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]
        info["char_foot"] = [int(np.median(xs[ys > ys.max() - 6])), int(ys.max())]
    d = depth(plate); cv2.imwrite(os.path.join(out, f"{S}_depth.png"), (d * 255).astype(np.uint8))
    th = [float(v) for v in a.bands.split(",")]; edges = [0.0] + th + [1.01]; soft = .025
    layers = []
    for i in range(len(edges) - 1):
        lo, hi = edges[i], edges[i + 1]
        # alpha: this band and everything nearer is opaque for the far layer; each nearer layer holds only its own band
        if i == 0: al = np.ones_like(d)
        else: al = np.clip((d - lo) / soft + .5, 0, 1)
        al = cv2.GaussianBlur(al, (0, 0), 1.2)
        # fill what nearer layers cover, so parallax shows plausible content behind them
        nearer = (d >= hi + soft).astype(np.uint8) * 255 if i < len(edges) - 2 else np.zeros_like(d, np.uint8)
        fill = inpaint(plate, cv2.dilate(nearer, np.ones((15, 15), np.uint8)))
        rgba = np.dstack([fill, (al * 255).astype(np.uint8)])
        name = f"{S}_L{i}.png"; cv2.imwrite(os.path.join(out, name), rgba); layers.append(dict(file=name, depth=[lo, min(hi, 1.0)]))
    info["layers"] = layers
    if a.fx: info["fx_masks"] = fx_masks(plate, d, out, S)
    json.dump(info, open(os.path.join(out, f"{S}_layers.json"), "w"), indent=1)
    # contact sheet: work, plate, depth, each layer on a checkerboard, the character
    tiles = [work, plate, cv2.cvtColor((d * 255).astype(np.uint8), cv2.COLOR_GRAY2BGR)]
    chk = ((np.indices((H, W)).sum(0) // 24) % 2 * 60 + 120).astype(np.uint8); chk = cv2.merge([chk, chk, chk])
    for L in layers + ([dict(file=f"{S}_char.png")] if a.char else []):
        im = cv2.imread(os.path.join(out, L["file"]), cv2.IMREAD_UNCHANGED); al = im[..., 3:4].astype(np.float32) / 255
        tiles.append((im[..., :3] * al + chk * (1 - al)).astype(np.uint8))
    tw, thh = 640, int(640 * H / W); cols = 3; rows = (len(tiles) + cols - 1) // cols
    sheet = np.zeros((rows * thh, cols * tw, 3), np.uint8)
    for k, tl in enumerate(tiles): r, c_ = divmod(k, cols); sheet[r * thh:(r + 1) * thh, c_ * tw:(c_ + 1) * tw] = cv2.resize(tl, (tw, thh), interpolation=cv2.INTER_AREA)
    cv2.imwrite(os.path.join(out, f"{S}_layers_preview.png"), sheet)
    print(json.dumps(info, indent=1))

if __name__ == "__main__":
    main(sys.argv[1:])
