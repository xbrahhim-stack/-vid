"""4.27: the fast post-processing kernels (engine/fastpix.py) must give the SAME pixels as the numpy reference maths.
python3 tests/test_fastpix.py"""
import sys, os, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
os.environ.setdefault("RM_RES", "1080"); os.environ.setdefault("RM_ASPECT", "16:9")
import numpy as np
from engine import fastpix as FP, kit
R = []
def chk(n, ok, d=""): R.append(bool(ok)); print(("PASS " if ok else "FAIL ") + n + (" " + str(d) if d else ""))

# ---- numpy references (the 4.26 maths, kept here verbatim)
def ref_multiply(buf, m):
    x = buf[..., :3].astype(np.uint16); x *= m[..., :3]; x += 127; x //= 255; buf[..., :3] = x
def ref_add(buf, g):
    x = buf[..., :3].astype(np.uint16); x += g[..., :3]; np.minimum(x, 255, out=x); buf[..., :3] = x
def ref_finish_post(buf, lut, ua, v16):
    x = lut[buf[..., :3]].astype(np.uint16)
    if ua is not None:
        b = ua[..., :3].astype(np.uint16); xb = x * b; xb += 255; xb >>= 8; x += b; x -= xb
    if v16 is not None: np.minimum(x, 255, out=x); x *= v16; x >>= 8      # 4.27: clamp before the vignette (no uint16 wrap)
    np.minimum(x, 255, out=x); buf[..., :3] = x
def ref_tint(buf, mul, add=(0, 0, 0), mix=1.0, desat=0.0, contrast=1.0):
    x = buf[..., :3].astype(np.float32)
    if desat: l = (buf[..., :3].astype(np.float32) * kit.LUM).sum(-1, keepdims=True); x = x * (1 - desat) + l * desat
    if contrast != 1.0: x = (x - 128) * contrast + 128
    m = np.array(mul, np.float32); a = np.array(add, np.float32)
    y = x * m + a; buf[..., :3] = np.clip(x * (1 - mix) + y * mix, 0, 255).astype(np.uint8)
def ref_grain(buf, gh, amount):
    g = np.repeat(np.repeat(gh, 2, 0), 2, 1)[:buf.shape[0], :buf.shape[1], None] * (amount * 22)
    buf[..., :3] = np.clip(buf[..., :3].astype(np.float32) + g, 0, 255).astype(np.uint8)

if not FP.OK:
    print("SKIP numba not installed: the engine uses the numpy path"); sys.exit(0)
rng = np.random.default_rng(7); H, W = 540, 960
def rnd(): b = rng.integers(0, 256, (H, W, 4), dtype=np.uint8); b[..., 3] = 255; return b
def same(a, b): d = np.count_nonzero(a[..., :3] != b[..., :3]); return d == 0, f"{d} px differ"

for _ in range(2):
    b = rnd(); m = rnd(); g = rnd(); lut = kit._lut(.97, .012); ua = rnd(); v16 = kit._vig16(.64)[:H, :W] if kit.OH >= H else None
    a1, a2 = b.copy(), b.copy(); ref_multiply(a1, m); FP.multiply(a2, m); chk("multiply light layer", *same(a1, a2))
    a1, a2 = b.copy(), b.copy(); ref_add(a1, g); FP.add(a2, g); chk("add glow layer", *same(a1, a2))
    v = np.ascontiguousarray(kit._vig16(.64)[(kit.OH - H) // 2:(kit.OH - H) // 2 + H, (kit.OW - W) // 2:(kit.OW - W) // 2 + W])
    for bl, vg, n in ((ua, v, "bloom+vignette"), (None, v, "vignette only"), (ua, None, "bloom only"), (None, None, "lut only")):
        a1, a2 = b.copy(), b.copy(); ref_finish_post(a1, lut, bl, vg); FP.finish(a2, lut, bl, vg); chk("finish " + n, *same(a1, a2))
    for args in (((.9, .98, 1.1), (-4, 0, 8)), ((1.0, .86, .62), (22, 12, -6), 1.0, 1.0, 1.05), ((1.04, .94, .78), (14, 6, -4), 1.0, .55, .95),
                 ((1, 1, 1), (0, 0, 0), 1.0, 1.0, 1.18), ((1.04, .96, 1.1), (14, 6, 18), 1.0, 0.0, .88), ((1, 1, 1), (18, 18, 18), 1.0, .4, .82),
                 ((1.05, .97, .84), (12, 5, -6), .7, .28, 1.04)):
        a1, a2 = b.copy(), b.copy(); ref_tint(a1, *args)
        mul, ad = args[0], args[1]; mix, ds, ct = (list(args[2:]) + [1.0, 0.0, 1.0][len(args) - 2:])[:3]
        FP.tint(a2, mul, ad, mix, ds, ct, kit.LUM); chk(f"tint {args}", *same(a1, a2))
    gh = rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32)
    for amt in (.22, .35, .45):
        a1, a2 = b.copy(), b.copy(); ref_grain(a1, gh, amt); FP.grain(a2, gh, amt * 22); chk(f"grain {amt}", *same(a1, a2))

# speed at 1080p
B = np.zeros((1080, 1920, 4), np.uint8) + 120; M = B.copy(); t = time.time()
for _ in range(5): FP.finish(B, kit._lut(.97, .012), M, np.ascontiguousarray(kit._vig16(.64)) if kit.OH == 1080 else None)
chk("fast finish at 1080p is quick", (time.time() - t) / 5 < .06, f"{(time.time() - t) / 5 * 1000:.0f} ms")
print(f"\n{sum(R)}/{len(R)} passed"); sys.exit(0 if all(R) else 1)
