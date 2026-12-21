"""Split a background into named layers (sky, mountains, castle, city, bridge…) using scene segmentation + depth + position rules from a shot-specific file.

    python3 anime/artregions.py SHOT_DIR            # reads SHOT_DIR/regions.json

regions.json (all coordinates are in the original image's pixels):
{
 "key": "S03_bg.png",
 "layers": [                                  # from far to near; any pixel not claimed by a layer goes to the layer with "rest": true
   {"name": "sky", "seg": ["sky"], "y_max": 330, "depth": 0.0},
   {"name": "mountains", "poly": [[x,y],...], "not": ["sky"], "depth": 0.04},
   {"name": "bridge", "depth_gt": 0.14, "or_seg": ["floor"], "depth": "model", "depth_map": [0.1, 0.75, 0.3, 1.0]},
   {"name": "castle", "above": [[x,y],...], "depth": [0.08, 0.12]},     # [top, bottom]: graded by height within the layer
   {"name": "city", "rest": true, "depth": [0.12, 0.28]}
 ],
 "fx": {"windows": true, "fog": true, "torches_in": "bridge"}
}
Outputs to SHOT_DIR/layers: <S>_<name>.png (RGBA, the hidden part filled), <S>_depth_syn.png (continuous parallax depth),
<S>_mask_windows.png (+ _windows_ids.png for an independent flicker per window), <S>_mask_fog.png, <S>_mask_torch.png, <S>_regions_preview.png
The original image is never modified.
"""
import json, os, sys
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import artlayers as AL

SEG = os.environ.get("SEG_ONNX", "/tmp/claude-0/s/417563996474/scratchpad/models/seg_b2.onnx")
SEG_CFG = os.environ.get("SEG_CFG", "/tmp/claude-0/s/417563996474/scratchpad/models/seg_cfg.json")

def segment(img):
    import onnxruntime as ort
    lab = {v: int(k) for k, v in json.load(open(SEG_CFG))["id2label"].items()}
    s = ort.InferenceSession(SEG); H, W = img.shape[:2]
    x = cv2.resize(img[..., ::-1], (1024, 576)).astype(np.float32) / 255
    x = (x - [.485, .456, .406]) / [.229, .224, .225]
    o = s.run(None, {s.get_inputs()[0].name: x.transpose(2, 0, 1)[None].astype(np.float32)})[0][0]
    up = np.stack([cv2.resize(c, (W, H)) for c in o]); return up.argmax(0), lab

def poly_mask(shape, pts):
    m = np.zeros(shape, np.uint8); cv2.fillPoly(m, [np.array(pts, np.int32)], 1); return m.astype(bool)

def above_mask(shape, pts):
    """Everything above a broken line running across the image."""
    H, W = shape; xs = np.arange(W); p = np.array(pts, np.float32)
    yline = np.interp(xs, p[:, 0], p[:, 1]); return np.arange(H)[:, None] < yline[None, :]

def main(shot_dir):
    spec = json.load(open(os.path.join(shot_dir, "regions.json")))
    S = os.path.basename(os.path.normpath(shot_dir)); out = os.path.join(shot_dir, "layers"); os.makedirs(out, exist_ok=True)
    src = cv2.imread(os.path.join(shot_dir, spec["key"])); H, W = src.shape[:2]
    info_p = os.path.join(out, f"{S}_layers.json")
    if os.path.exists(os.path.join(out, f"{S}_depth.png")):
        md = cv2.resize(cv2.imread(os.path.join(out, f"{S}_depth.png"), 0), (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    else:
        md = AL.depth(src)
    cls, lab = segment(src)
    seg = lambda names: np.isin(cls, [lab[n] for n in names])
    claimed = np.zeros((H, W), bool); masks = {}
    order = sorted(spec["layers"], key=lambda L: 0 if L.get("name") == spec.get("first", "") else 1)
    near_first = [L for L in spec["layers"] if L.get("depth") == "model"]   # nearest layers are cut first (they occlude what is behind)
    rest = [L for L in spec["layers"] if L.get("depth") != "model"]
    for L in near_first + rest:
        if L.get("rest"): continue
        m = np.ones((H, W), bool)
        if "seg" in L: m &= seg(L["seg"])
        if "depth_gt" in L:
            m &= md > L["depth_gt"]
            if "or_seg" in L: m |= seg(L["or_seg"]) & (np.arange(H)[:, None] > H * .55)
        if "poly" in L: m &= poly_mask((H, W), L["poly"])
        if "above" in L: m &= above_mask((H, W), L["above"])
        if "y_max" in L: m &= np.arange(H)[:, None] < L["y_max"]
        for n in L.get("not", []): m &= ~masks.get(n, seg([n]) if n in lab else np.zeros((H, W), bool))
        m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)).astype(bool)
        if L.get("depth") == "model":                                     # fill holes inside the near structure (e.g. inside the railings)
            m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8)).astype(bool)
        m &= ~claimed; masks[L["name"]] = m; claimed |= m
    for L in spec["layers"]:
        if L.get("rest"): masks[L["name"]] = ~claimed
    # continuous synthetic depth
    D = np.zeros((H, W), np.float32); yy = np.repeat(np.arange(H, dtype=np.float32)[:, None], W, 1)
    for L in spec["layers"]:
        m = masks[L["name"]]; dv = L["depth"]
        if dv == "model":
            a0, a1, b0, b1 = L.get("depth_map", [0, 1, 0, 1]); D[m] = np.interp(md[m], [a0, a1], [b0, b1])
        elif isinstance(dv, list):
            ys = np.where(m.any(1))[0]; y0, y1 = (ys.min(), ys.max()) if len(ys) else (0, H)
            D[m] = np.interp(yy[m], [y0, y1], dv)
        else: D[m] = dv
    D = cv2.GaussianBlur(D, (0, 0), 1.2)
    # work canvas size (same as artlayers)
    work, sc, ox, oy = AL.upscale(src); WH = work.shape[1::-1]
    def rs(a, i=cv2.INTER_LINEAR):                                      # same scale and crop as the work canvas
        b = cv2.resize(a, (int(round(W * sc)), int(round(H * sc))), interpolation=i); return b[oy:oy + WH[1], ox:ox + WH[0]]
    cv2.imwrite(os.path.join(out, f"{S}_depth_syn.png"), (rs(D) * 255).astype(np.uint8))
    files = []
    for i, L in enumerate(spec["layers"]):
        n = L["name"]; m = rs(masks[n].astype(np.float32))
        a = cv2.GaussianBlur(m, (0, 0), .8)
        nearer = np.zeros_like(m)
        for L2 in spec["layers"][i + 1:]: nearer = np.maximum(nearer, rs(masks[L2["name"]].astype(np.float32)))
        rgb = work.copy()
        hole = (nearer > .5) & (m < .5)
        if i == 0 or L.get("opaque"):                                     # the farthest layer is fully opaque: what lies behind is filled
            rgb = AL.inpaint(work, (rs((~masks[n]).astype(np.uint8), cv2.INTER_NEAREST) > 0).astype(np.uint8) * 255); a = np.ones_like(a)
        elif hole.any():
            band = cv2.dilate(m.astype(np.uint8), np.ones((41, 41), np.uint8)) > 0     # fill only a band around the layer (enough for camera movement)
            fillm = (band & hole).astype(np.uint8) * 255
            if fillm.any():
                rgb = AL.inpaint(work, fillm); a = np.maximum(a, (fillm > 0) * .999)
        f = f"{S}_{n}.png"; cv2.imwrite(os.path.join(out, f), np.dstack([rgb, (a * 255).astype(np.uint8)])); files.append(dict(file=f, name=n))
    # effects
    fxs = spec.get("fx", {}); hsv = cv2.cvtColor(src, cv2.COLOR_BGR2HSV); h, s_, v = [hsv[..., k].astype(np.int32) for k in range(3)]
    warm = ((h < 30) | (h > 170)) & (s_ > 90) & (v > 150)
    fx_out = []
    if fxs.get("torches_in"):
        tm = warm & masks[fxs["torches_in"]]; tm = cv2.dilate(tm.astype(np.uint8), np.ones((5, 5), np.uint8))
        cv2.imwrite(os.path.join(out, f"{S}_mask_torch.png"), (rs(cv2.GaussianBlur(tm.astype(np.float32), (0, 0), 2)) * 255).astype(np.uint8)); fx_out.append("torch")
    if fxs.get("windows"):
        far = ~masks[fxs.get("torches_in", "")] if fxs.get("torches_in") else np.ones((H, W), bool)
        wm = (warm & far).astype(np.uint8)
        n, ids, st, _ = cv2.connectedComponentsWithStats(cv2.dilate(wm, np.ones((3, 3), np.uint8)))
        keep = np.zeros(n, bool); keep[1:] = st[1:, cv2.CC_STAT_AREA] < 2500
        idm = np.where(keep[ids], ids, 0).astype(np.int32)
        rng = np.random.default_rng(3); lut = np.concatenate([[0], rng.integers(1, 255, n - 1)]).astype(np.uint8) if n > 1 else np.zeros(1, np.uint8)
        cv2.imwrite(os.path.join(out, f"{S}_mask_windows.png"), (rs(cv2.GaussianBlur((idm > 0).astype(np.float32), (0, 0), 1.5)) * 255).astype(np.uint8))
        cv2.imwrite(os.path.join(out, f"{S}_windows_ids.png"), rs(lut[idm], cv2.INTER_NEAREST)); fx_out.append("windows")
    if fxs.get("fog"):
        fog = (s_ < 75) & (v > 70) & (v < 215) & (h > 85) & (h < 135)
        if "sky" in masks: fog &= ~masks["sky"]
        for nm in fxs.get("fog_not", []): fog &= ~masks[nm]
        fg = cv2.GaussianBlur(fog.astype(np.float32), (0, 0), 6)
        cv2.imwrite(os.path.join(out, f"{S}_mask_fog.png"), (rs(np.clip(fg * 1.4, 0, 1)) * 255).astype(np.uint8)); fx_out.append("fog")
    info = json.load(open(info_p)) if os.path.exists(info_p) else {}
    info.update(shot=S, key=spec["key"], work_size=list(WH), frame=[1920, 1080], named_layers=files, depth_syn=f"{S}_depth_syn.png", fx_masks=fx_out)
    info.pop("layers", None)
    json.dump(info, open(info_p, "w"), indent=1)
    # preview: colour the regions, + synthetic depth, + effects
    pal = [(255, 140, 40), (60, 200, 60), (40, 40, 230), (0, 200, 255), (230, 60, 230), (255, 255, 255)]
    ov = src.copy()
    for k, L in enumerate(spec["layers"]): ov[masks[L["name"]]] = pal[k % len(pal)]
    p1 = cv2.addWeighted(src, .5, ov, .5, 0)
    p2 = cv2.cvtColor((D * 255).astype(np.uint8), cv2.COLOR_GRAY2BGR)
    fxv = (src * .35).astype(np.float32)
    for nm, c in [("windows", (0, 255, 255)), ("fog", (255, 200, 120)), ("torch", (0, 80, 255))]:
        p = os.path.join(out, f"{S}_mask_{nm}.png")
        if os.path.exists(p):
            mk = cv2.resize(cv2.imread(p, 0), (W, H)).astype(np.float32)[..., None] / 255; fxv = fxv * (1 - mk * .8) + np.array(c) * mk * .8
    p3 = np.clip(fxv, 0, 255).astype(np.uint8)
    lay = []
    for f in files:
        im = cv2.imread(os.path.join(out, f["file"]), cv2.IMREAD_UNCHANGED); al = im[..., 3:4] / 255.
        chk = ((np.indices(im.shape[:2]).sum(0) // 24) % 2 * 60 + 100)[..., None]
        t = (im[..., :3] * al + chk * (1 - al)).astype(np.uint8); cv2.putText(t, f["name"], (30, 90), 0, 3, (255, 255, 255), 6); lay.append(cv2.resize(t, (W // 2, H // 2)))
    grid = [cv2.resize(p1, (W // 2, H // 2)), cv2.resize(p2, (W // 2, H // 2)), cv2.resize(p3, (W // 2, H // 2))] + lay
    while len(grid) % 3: grid.append(np.zeros_like(grid[0]))
    rows = [np.hstack(grid[i:i + 3]) for i in range(0, len(grid), 3)]
    cv2.imwrite(os.path.join(out, f"{S}_regions_preview.png"), cv2.resize(np.vstack(rows), None, fx=.75, fy=.75, interpolation=cv2.INTER_AREA))
    print(json.dumps({k: int(v.sum()) for k, v in masks.items()}))

if __name__ == "__main__":
    main(sys.argv[1])
