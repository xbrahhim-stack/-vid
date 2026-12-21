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

LIGHTS = {"backfire": dict(rim=(60, 150, 255), rim_k=.85, dark=.84, tint=(.92, .97, 1.06), top=.6, foot_dark=.22),
          "moon": dict(rim=(255, 220, 190), rim_k=.6, dark=.9, tint=(1.06, 1.0, .94), top=.8)}

def relight(rgba, kind):
    L = LIGHTS[kind]; rgb = rgba[..., :3].astype(np.float32); a = rgba[..., 3].astype(np.float32) / 255
    rgb = rgb * L["dark"] * np.array(L["tint"], np.float32)
    h = a.shape[0]; s = max(2, int(h * .012))
    inner = cv2.erode(a, np.ones((s, s), np.uint8)); edge = np.clip(a - cv2.GaussianBlur(inner, (0, 0), s * .7), 0, 1)
    edge = cv2.GaussianBlur(edge, (0, 0), s * .35)
    yy = np.linspace(1, 0, h)[:, None]; edge *= (1 - L["top"]) + L["top"] * yy                    # stronger on the upper outline (hair, shoulders)
    rim = np.array(L["rim"], np.float32)[None, None, :]
    rgb = rgb + rim * (edge * L["rim_k"])[..., None]
    glow = cv2.GaussianBlur(edge, (0, 0), s * 2.5) * .35                                          # light wrapping just inside the edge
    rgb = rgb * (1 - glow[..., None]) + rim * glow[..., None] * .9 + rgb * glow[..., None] * .1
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
    lit = relight(ch, a.light)
    cx = fx0 + a.x * FW; by = fy0 + a.bottom * FH
    X0, Y0 = int(round(cx - lit.shape[1] / 2)), int(round(by - lit.shape[0]))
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
