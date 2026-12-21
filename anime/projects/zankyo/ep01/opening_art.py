"""ZANKYO ep01 — settings for animating the 30-second opening from the approved artwork (used by anime/artshot.py).
All coordinates are in each shot's working-canvas pixels (2088×1174); the frame is cropped from the centre at 1920×1080.
"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(HERE, "art"); RENDER = os.path.join(HERE, "render")
def rig(S): return json.load(open(os.path.join(ART, S, "layers", f"{S}_rig.json")))

# The dialogue line in each shot: (file, start within the shot in seconds, type)
LINES = {"S01": ("ZK01_001", .9, "vo"), "S02": ("ZK01_002", .9, "vo"), "S04": ("ZK01_003", .9, "cam"),
         "S05": ("ZK01_004", .8, "cam"), "S06": ("ZK01_005", .7, "cam"), "S07": ("ZK01_006", .45, "vo")}
ORDER = ["S01", "S02", "S03", "S04", "S05", "S06", "S07", "S08"]

def eyes(S, gaze, scale=1.0):
    return [dict(iris=e["iris"], r=e["r"], gaze=gaze, scale=scale) for e in rig(S)["eyes"]]

SNOW_BACK = dict(kind="snow", n=260, seed=1, layer="back", vel=(-38, 34), size=(1.0, 2.3), color=(250, 242, 236), sway=10, alpha=.95)
SNOW_FRONT = dict(kind="snow", n=46, seed=2, layer="front", vel=(-120, 90), size=(3, 6), color=(250, 244, 238), sway=18, blur=2.2, alpha=.7)

SHOTS = {
 # S01 — snow peaks; Ren walks in the snow: fixed to the ground under his feet (no sliding), his cloak streams with the wind
 "S01": dict(dur=4.5, base="S01_plate.png", depth="S01_depth.png", fade_in=1.0,
    cam=dict(zoom=(1.0, 1.04), pan=((0, 0), (-34, -6)), center=(1064, 760)),
    chars=[dict(file="S01_char.png", depth=.302, occlude=True,
                cloak=dict(mask="S01_mask_cloak.png", amp=2.2, period=1.3, dir=(1, .35), wavelen=40))],
    particles=[SNOW_BACK, SNOW_FRONT],
    fog=[dict(band=(560, 760, 90), vel=(-22, 0), alpha=.16, color=(235, 222, 210))], grain=1.6),

 # S02 — the burning village; the child from behind: fire light on his outline flickers with the fire
 "S02": dict(dur=4.0, base="S02_work.png", depth="S02_depth.png",
    cam=dict(zoom=(1.0, 1.05), pan=((0, 0), (0, 4)), center=(1044, 560)),
    chars=[dict(file="S02_char_lit.png", depth=.62, decontam=False, rim_flicker=.35,
                hair=dict(mask="S02_mask_hair.png", amp=1.4, period=2.2, dir=(1, .2)),
                breath=dict(amp=2.2, period=3.2, top=351))],
    fx=[dict(type="flicker", mask="S02_mask_fire.png", amp=.11, seed=3, tint=(.9, 1.0, 1.1)),
        dict(type="flicker", mask="S02_mask_fire_reflect.png", amp=.16, seed=3),
        dict(type="drift", mask="S02_mask_smoke.png", amp=7, speed=.16, scale=300, vel=(-5, -7))],
    particles=[dict(kind="ember", n=90, seed=5, layer="back", vel=(14, -70), size=(1.3, 2.8), color=(60, 150, 255), sway=14, glow=1.0, alpha=1.0, flick_amt=.6),
               dict(kind="ember", n=18, seed=6, layer="front", vel=(30, -140), size=(2.5, 4), color=(70, 160, 255), sway=26, blur=1.5, glow=1.0, alpha=.8, flick_amt=.5)],
    bloom=dict(th=215, r=20, k=.3), grain=2.0),

 # S03 — the bridge and the gothic city: slow push, windows flicker each on its own, fog drifts
 "S03": dict(dur=4.0, base="S03_work.png", depth="S03_depth_syn.png",
    cam=dict(zoom=(1.0, 1.05), center=(1180, 760), far=.15),
    fx=[dict(type="flicker_ids", mask="S03_mask_windows.png", ids="S03_windows_ids.png", amp=.07),
        dict(type="flicker", mask="S03_mask_torch.png", amp=.14, seed=9),
        dict(type="drift", mask="S03_mask_fog.png", amp=5, speed=.12, scale=340, vel=(8, 0))],
    fog=[dict(band=(380, 900, 160), vel=(16, 0), alpha=.17, color=(205, 190, 180)),
         dict(band=(820, 1080, 90), vel=(-26, 0), alpha=.12, color=(200, 188, 180), layer="front")],
    particles=[dict(kind="ember", n=14, seed=12, layer="back", vel=(4, -30), size=(1, 1.8), color=(70, 160, 255), sway=8, glow=.6, alpha=.6, flick_amt=.5)],
    bloom=dict(th=225, r=16, k=.22), grain=1.8),

 # S04 — Ren close-up: the iris moves a little, the hair stirs, slow push
 "S04": dict(dur=3.5, base="S04_plate.png", depth="S04_depth.png",
    cam=dict(zoom=(1.0, 1.045), center=(999, 400), far=.1, near=.6),
    chars=[dict(file="S04_char.png", depth=.9,
                hair=dict(mask="S04_mask_hair.png", amp=2.2, period=2.6, dir=(1, .25), wavelen=120),
                breath=dict(amp=1.6, period=3.4, top=600),
                eyes=eyes("S04", [(0, (0, 0)), (1.35, (-1.8, -.6)), (2.6, (.6, -.2))]))],
    fx=[dict(type="flicker", mask="S04_mask_torch.png", amp=.12, seed=14)],
    fog=[dict(band=(780, 1080, 140), vel=(18, 0), alpha=.12, color=(205, 192, 184))], grain=1.6),

 # S05 — Elena: hair and cloak stir, the iris moves, fog
 "S05": dict(dur=4.0, base="S05_plate.png", depth="S05_depth.png",
    cam=dict(zoom=(1.0, 1.04), center=(1187, 430), far=.1, near=.6),
    chars=[dict(file="S05_char.png", depth=.9,
                hair=dict(mask="S05_mask_hair.png", amp=2.4, period=2.9, dir=(-1, .2), wavelen=130),
                cloak=dict(mask="S05_mask_cloak.png", amp=2.0, period=3.4, dir=(-1, .3), wavelen=200),
                breath=dict(amp=1.8, period=3.1, top=500),
                eyes=eyes("S05", [(0, (0, 0)), (1.6, (1.6, .4)), (3.0, (-.4, 0))]))],
    fx=[dict(type="flicker", mask="S05_mask_torch.png", amp=.12, seed=15)],
    fog=[dict(band=(600, 1080, 200), vel=(-14, 0), alpha=.15, color=(210, 196, 190)),
         dict(band=(950, 1080, 80), vel=(20, 0), alpha=.10, color=(210, 196, 190), layer="front")], grain=1.6),

 # S06 — Ren and Elena: each breathes at their own pace, hair and cloak, fine particles
 "S06": dict(dur=3.5, base="S06_plate.png", depth="S06_depth.png",
    cam=dict(zoom=(1.0, 1.035), pan=((0, 0), (-14, 0)), center=(1062, 470), far=.1, near=.6),
    chars=[dict(file="S06_ren.png", depth=.85, order=0,
                hair=dict(mask="S06_mask_ren_hair.png", amp=1.6, period=2.7, dir=(1, .2)),
                cloak=dict(mask="S06_mask_ren_cloak.png", amp=1.8, period=3.3, dir=(1, .3), wavelen=220),
                breath=dict(amp=1.8, period=3.6, top=420)),
           dict(file="S06_elena.png", depth=.88, order=1,
                hair=dict(mask="S06_mask_elena_hair.png", amp=2.0, period=2.9, dir=(-1, .2)),
                cloak=dict(mask="S06_mask_elena_cloak.png", amp=1.8, period=3.0, dir=(-1, .3), wavelen=220),
                breath=dict(amp=1.6, period=3.1, phase=.9, top=520))],
    fx=[dict(type="flicker", mask="S06_mask_torch.png", amp=.12, seed=16)],
    particles=[dict(kind="snow", n=70, seed=17, layer="back", vel=(-10, 14), size=(.7, 1.4), color=(230, 225, 220), sway=6, alpha=.35),
               dict(kind="snow", n=14, seed=18, layer="front", vel=(-24, 30), size=(2, 3.5), color=(230, 225, 220), sway=10, blur=2.5, alpha=.25)],
    fog=[dict(band=(640, 1080, 220), vel=(14, 0), alpha=.12, color=(205, 192, 186))], grain=1.6),

 # S07 — the black echo: the smoke moves (the face stays as drawn), crimson pulse, embers around him, a very small eye movement
 "S07": dict(dur=3.0, base="S07_work.png", depth="S07_depth.png", depth_flat=.5,
    cam=dict(zoom=(1.0, 1.05), center=(1044, 520), shake=.6),
    chars=[],
    fx=[dict(type="drift", mask="S07_mask_smoke.png", protect="S07_mask_face_protect.png", amp=9, speed=.22, scale=240, vel=(4, -6)),
        dict(type="pulse", mask="S07_mask_crimson.png", period=1.5, amp=.22, add=.0, sharp=2.0)],
    particles=[dict(kind="ember", n=60, seed=21, layer="back", vel=(10, -55), size=(1, 2.4), color=(40, 40, 255), sway=16, glow=1.0, alpha=.9, flick_amt=.6),
               dict(kind="ember", n=16, seed=22, layer="front", vel=(-20, -120), size=(3, 5.5), color=(50, 50, 255), sway=30, blur=2.0, glow=1.0, alpha=.75, flick_amt=.5)],
    bloom=dict(th=200, r=18, k=.3), grain=2.4),

 # S08 — the title: the vortex turns slowly, the light pulses, red embers, the title fades in
 "S08": dict(dur=3.5, base="S08_work.png", depth="S08_depth.png", fade_out=.6,
    cam=dict(zoom=(1.0, 1.04), center=(1049, 537)),
    fx=[dict(type="vortex", center=(1049, 470), radius=520, deg_per_s=1.6, mask="S08_floor.png"),
        dict(type="drift", mask="S08_mask_smoke.png", amp=6, speed=.14, scale=320),
        dict(type="pulse", mask="S08_mask_light_core.png", period=2.4, amp=.16, sharp=1.2),
        dict(type="pulse", mask="S08_mask_embers.png", period=1.1, amp=.25, phase=1.0)],
    particles=[dict(kind="ember", n=46, seed=31, layer="back", vel=(12, -38), size=(1, 2.4), color=(40, 40, 255), sway=12, glow=.9, alpha=.85, flick_amt=.6)],
    title=dict(file="../S08_title_layer.png", fade=(.6, 1.7), grow=.012),
    bloom=dict(th=215, r=20, k=.25), grain=1.8),
}
