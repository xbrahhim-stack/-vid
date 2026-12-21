"""Place a separate character asset (RGBA) on a prepared background plate and relight it to match the scene.

    python3 anime/artcomp.py SHOT_DIR --char S02_ren_child.png --x 0.5 --bottom 1.0 --height 0.72 --light backfire

--x        centre of the character across the FRAME (0..1)
--bottom   where the asset's bottom edge sits (FRAME height units; >1 = cut off by the frame)
--height   the asset's height as a fraction of the frame height
--light    backfire: the light is behind the character (an orange rim on the silhouette, the facing side a little darker)
           moon: a cold blue rim from the top right
Writes layers/<S>_char_lit.png (full working canvas, aligned) and <S>_comp_preview.png. The source asset is never modified.
"""
import argparse, json, os, sys
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from artanim import decontam

LIGHTS = {"backfire": dict(rim=(60, 150, 255), rim_k=.85, dark=.84, tint=(.92, .97, 1.06), top=.6, foot_dark=.22),
          "moon": dict(rim=(255, 220, 190), rim_k=.6, dark=.9, tint=(1.06, 1.0, .94), top=.8)}

def relight(rgba, kind, env=None):
    """env: the blurred background behind the character at the same size; the rim light takes its colour and strength from the fire actually behind each edge point."""
    L = LIGHTS[kind]; rgba = decontam(rgba)
    rgb = rgba[..., :3].astype(np.float32); a = rgba[..., 3].astype(np.float32) / 255; h = a.shape[0]
    rgb = rgb * L["dark"] * np.array(L["tint"], np.float32)
    rgb = rgb * np.linspace(1, 1 - L.get("foot_dark", 0), h)[:, None, None]                    # the lower body further from the light
    s = max(2, int(h * .010))
    inner = cv2.erode(a, np.ones((s, s), np.uint8))
    edge = np.clip(a - cv2.GaussianBlur(inner, (0, 0), s * .6), 0, 1)                            # a thin band on the silhouette's outline
    wide = np.clip(a - cv2.GaussianBlur(cv2.erode(a, np.ones((3 * s, 3 * s), np.uint8)), (0, 0), s * 2), 0, 1)
    yy = np.linspace(0, 1, h)[:, None]
    zone = np.interp(yy, [0, .33, .45, .7, 1], [1.0, 1.0, .85, .45, .25])                        # hair, then shoulders, then lower body
    if env is not None:
        e = env.astype(np.float32); lum = e.max(2, keepdims=True)
        col = e / np.maximum(lum, 1) * 255                                                       # the hue of the flames behind
        col = col * np.array([.55, .85, 1.0], np.float32) + np.array([0, 20, 40], np.float32)   # push toward fire orange (BGR)
        k = np.clip((lum[..., 0] - 40) / 150, .35, 1.0)                                          # the brighter the fire behind, the stronger the edge
    else:
        col = np.broadcast_to(np.array(L["rim"], np.float32), rgb.shape); k = np.ones_like(a)
    rim = edge * zone * k * L["rim_k"]; glow = wide * zone * k * .28
    rgb = rgb + col * rim[..., None]                                                             # additive light on the outline
    rgb = rgb * (1 - glow[..., None]) + (rgb * .4 + col * .6) * glow[..., None]                  # light wrapping just inside the edge (hair translucency)
    return np.dstack([np.clip(rgb, 0, 255), a * 255]).astype(np.uint8)

def main(argv):
    ap = argparse.ArgumentParser(); ap.add_argument("shot_dir"); ap.add_argument("--char", required=True)
    ap.add_argument("--x", type=float, default=.5); ap.add_argument("--bottom", type=float, default=1.0); ap.add_argument("--height", type=float, default=.7)
    ap.add_argument("--light", default="backfire", choices=sorted(LIGHTS)); ap.add_argument("--plate", default=None)
    a = ap.parse_args(argv)
    S = os.path.basename(os.path.normpath(a.shot_dir)); out = os.path.join(a.shot_dir, "layers")
    info = json.load(open(os.path.join(out, f"{S}_layers.json")))
    W, H = info["work_size"]; FW, FH = info["frame"]; fx0, fy0 = (W - FW) / 2, (H - FH) / 2
    plate = cv2.imread(a.plate or os.path.join(out, f"{S}_plate.png" if os.path.exists(os.path.join(out, f"{S}_plate.png")) else f"{S}_work.png"))
    src = cv2.imread(os.path.join(a.shot_dir, a.char), cv2.IMREAD_UNCHANGED)
    ys, xs = np.where(src[..., 3] > 8); src = src[ys.min():ys.max() + 1, xs.min():xs.max() + 1]          # trim the empty canvas
    k = a.height * FH / src.shape[0]; ch = cv2.resize(src, None, fx=k, fy=k, interpolation=cv2.INTER_LANCZOS4 if k > 1 else cv2.INTER_AREA)
    cx = fx0 + a.x * FW; by = fy0 + a.bottom * FH
    X0, Y0 = int(round(cx - ch.shape[1] / 2)), int(round(by - ch.shape[0]))
    envf = cv2.GaussianBlur(plate, (0, 0), 28)
    pad = cv2.copyMakeBorder(envf, ch.shape[0], ch.shape[0], ch.shape[1], ch.shape[1], cv2.BORDER_REPLICATE)
    env = pad[Y0 + ch.shape[0]:Y0 + 2 * ch.shape[0], X0 + ch.shape[1]:X0 + 2 * ch.shape[1]]
    lit = relight(ch, a.light, env)
    canvas = np.zeros((H, W, 4), np.uint8)
    x0, y0, x1, y1 = max(0, X0), max(0, Y0), min(W, X0 + lit.shape[1]), min(H, Y0 + lit.shape[0])
    canvas[y0:y1, x0:x1] = lit[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0]
    cv2.imwrite(os.path.join(out, f"{S}_char_lit.png"), canvas)
    al = canvas[..., 3:4].astype(np.float32) / 255
    comp = (canvas[..., :3] * al + plate * (1 - al)).astype(np.uint8)
    frame = comp[int(fy0):int(fy0) + FH, int(fx0):int(fx0) + FW]
    cv2.imwrite(os.path.join(a.shot_dir, f"{S}_comp_preview.png"), frame)
    info["char_layer"] = dict(file=f"{S}_char_lit.png", source=a.char, x=a.x, bottom=a.bottom, height=a.height, light=a.light, box=[x0, y0, x1, y1])
    json.dump(info, open(os.path.join(out, f"{S}_layers.json"), "w"), indent=1)
    print("ok", info["char_layer"])

if __name__ == "__main__":
    main(sys.argv[1:])
