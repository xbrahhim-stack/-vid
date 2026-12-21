"""ZANKYO ep01 — the opening's audio (Japanese voices + music + ambiences + effects), Arabic/English subtitles, and the final assembly.

    python3 projects/zankyo/ep01/mix_opening.py            # needs render/S01.mp4 … S08.mp4 (from anime/artshot.py)
Outputs to render/: opening_mix.wav, ZANKYO_ep01_opening_ar.srt, …_en.srt, …_ja.srt, ZANKYO_ep01_opening_preview.mp4 (subtitles burned in).
"""
import os, subprocess, sys
import numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, ENG); sys.path.insert(0, HERE)
import sfx as S, score as SC, opening_art as OA
from scipy.signal import resample_poly
SR = 48000; R = OA.RENDER; VO = os.path.join(HERE, "voices")

DUR = {k: v["dur"] for k, v in OA.SHOTS.items()}
START = {}; t = 0.0
for k in OA.ORDER: START[k] = t; t += DUR[k]
TOTAL = t

SUBS = {"ZK01_001": ("音は消えても…残響は、消えない。", "Sounds fade... but their echo never does.", "الأصوات تتلاشى… لكنّ صداها لا يزول."),
        "ZK01_002": ("あの夜…すべてが燃えた。", "That night... everything burned.", "في تلك الليلة… احترق كلّ شيء."),
        "ZK01_003": ("…まだ、聞こえる。", "...I can still hear it.", "…ما زلتُ أسمعه."),
        "ZK01_004": ("レン…一人で行かないで。", "Ren... don't go alone.", "رين… لا تذهب وحدك."),
        "ZK01_005": ("…ついて来るなら、勝手にしろ。", "...If you're coming, suit yourself.", "…إن كنتِ ستأتين، فافعلي ما تشائين."),
        "ZK01_006": ("残響が…俺を呼んでいる。", "The echo... is calling me.", "الصدى… يناديني.")}

def voice(name):
    a, sr = sf.read(os.path.join(VO, f"{name}_raw.wav"), dtype="float32")
    if a.ndim > 1: a = a.mean(1)
    a = resample_poly(a, SR, sr).astype(np.float32); a = a / (np.abs(a).max() + 1e-6) * .9
    return a

def place(bus, sig, at, g=1.0, pan=0.0):
    i = int(at * SR); n = min(sig.shape[-1], bus.shape[1] - i)
    if n <= 0: return
    if sig.ndim == 1: sig = np.stack([sig * (1 - max(0, pan)), sig * (1 + min(0, pan))])
    bus[:, i:i + n] += sig[:, :n] * g

def fade(x, fi, fo):
    n = x.shape[-1]; e = np.ones(n, np.float32)
    a, b = int(fi * SR), int(fo * SR)
    if a: e[:a] = np.linspace(0, 1, a)
    if b: e[-b:] = np.minimum(e[-b:], np.linspace(1, 0, b))
    return x * e

def cue_seg(name, t0, t1, src_off=0.0):
    x, sr = sf.read(SC.cue(name), dtype="float32"); x = x.T if x.ndim > 1 else np.stack([x, x])
    n = int((t1 - t0) * SR); i = int(src_off * SR)
    seg = x[:, i:i + n]
    if seg.shape[1] < n: seg = np.pad(seg, ((0, 0), (0, n - seg.shape[1])))
    return seg

def mix():
    n = int(TOTAL * SR); bus_m = np.zeros((2, n), np.float32); bus_a = np.zeros((2, n), np.float32); bus_v = np.zeros((2, n), np.float32)
    # music: mystery → tension → mystery → climax, with crossfades
    plan = [("mystery", 0, START["S02"] + .6, 0), ("tension", START["S02"] - .6, START["S03"] + .6, 2.0),
            ("mystery", START["S03"] - .6, START["S07"] + .3, 8.0), ("climax", START["S07"] - .3, TOTAL, 0)]
    for nm, a, b, off in plan:
        place(bus_m, fade(cue_seg(nm, a, b, off), .6 if a > 0 else 1.5, .6 if b < TOTAL else 1.2), a, SC_GAIN.get(nm, 1.0))
    # ambiences per shot
    amb = [("wind", "S01", .55), ("fire", "S02", .6), ("town_night", "S03", .5), ("town_night", "S04", .35), ("town_night", "S05", .35), ("town_night", "S06", .35), ("wind", "S07", .3)]
    for nm, sh, g in amb:
        x = S.ambience(nm, DUR[sh] + .5); place(bus_a, fade(x[:, :int((DUR[sh] + .5) * SR)], .25, .35), max(0, START[sh] - .25), g)
    # effects
    place(bus_a, S.shot("whoosh"), START["S07"] - .35, .55)
    for k in range(3): place(bus_a, S.shot("heartbeat"), START["S07"] + .2 + k * .95, .5)
    place(bus_a, S.shot("impact"), START["S08"] + .05, .8)
    # voices: inner voice (VO) with a soft reverb; on-camera: dry with a small room
    duck = np.ones(n, np.float32); subs = []
    for sh, (name, off, kind) in OA.LINES.items():
        v = voice(name); at = START[sh] + off
        if kind == "vo": v = (S.reverb(v, 1.6, .28, 3, 5200)[:len(v) + SR] if hasattr(S, "reverb") else v)
        else: v = S.reverb(v, .5, .1, 4, 7000)[:len(v) + SR // 3]
        place(bus_v, v, at, .95)
        i0, i1 = int((at - .25) * SR), int((at + len(v) / SR) * SR); duck[max(0, i0):i1] = .45
        subs.append((name, at, at + len(voice(name)) / SR + .35))
    k = int(.25 * SR); duck = np.convolve(duck, np.ones(k) / k, mode="same").astype(np.float32)
    out = bus_m * .55 * duck + bus_a * .6 * (.6 + .4 * duck) + bus_v
    out = out / (np.abs(out).max() + 1e-6) * .9
    out = fade(out, .8, 1.0)
    os.makedirs(R, exist_ok=True); sf.write(os.path.join(R, "opening_mix.wav"), out.T, SR)
    return subs

SC_GAIN = getattr(SC, "SC_GAIN", {"tension": .85, "climax": .9})

def ts(t): h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60; return f"{h:02d}:{m:02d}:{int(s):02d},{int(round((s - int(s)) * 1000)):03d}"

def write_srt(subs):
    for li, lang in ((0, "ja"), (1, "en"), (2, "ar")):
        with open(os.path.join(R, f"ZANKYO_ep01_opening_{lang}.srt"), "w", encoding="utf-8") as f:
            for i, (name, a, b) in enumerate(subs, 1): f.write(f"{i}\n{ts(a)} --> {ts(b)}\n{SUBS[name][li]}\n\n")

def sub_overlays(subs):
    """Each line as a transparent PNG in the engine's caption style (English above, Arabic below, same size)."""
    import skia, scene as SN
    files = []
    for name, a, b in subs:
        surf = skia.Surface(1920, 1080); c = surf.getCanvas(); c.clear(skia.ColorTRANSPARENT)
        SN.sub_at(c, (a + b) / 2, a - 1, b + 1, SUBS[name][1], SUBS[name][2])
        p = os.path.join(R, f"sub_{name}.png"); surf.makeImageSnapshot().save(p, skia.kPNG); files.append((p, a, b))
    return files

def assemble(subs):
    lst = os.path.join(R, "shots.txt")
    with open(lst, "w") as f:
        for k in OA.ORDER: f.write(f"file '{os.path.join(R, k + '.mp4')}'\n")
    raw = os.path.join(R, "opening_video.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", raw], check=True)
    ov = sub_overlays(subs); inp = ["-i", raw, "-i", os.path.join(R, "opening_mix.wav")]; fl = []; last = "0:v"
    for i, (p, a, b) in enumerate(ov):
        inp += ["-loop", "1", "-t", f"{TOTAL:.2f}", "-i", p]; j = i + 2
        fl.append(f"[{j}:v]format=rgba,fade=t=in:st={a:.2f}:d=0.2:alpha=1,fade=t=out:st={b - .2:.2f}:d=0.2:alpha=1[s{i}]")
        fl.append(f"[{last}][s{i}]overlay=0:0:enable='between(t,{a:.2f},{b:.2f})'[v{i}]"); last = f"v{i}"
    out = os.path.join(R, "ZANKYO_ep01_opening_preview.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", *inp, "-filter_complex", ";".join(fl), "-map", f"[{last}]", "-map", "1:a",
                    "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-shortest", out], check=True)
    clean = os.path.join(R, "ZANKYO_ep01_opening_clean.mp4")             # without burned subtitles (for the SRT files)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-i", os.path.join(R, "opening_mix.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", clean], check=True)
    return out

if __name__ == "__main__":
    subs = mix(); write_srt(subs); print("mix + srt ok", [(n, round(a, 2), round(b, 2)) for n, a, b in subs])
    if "--mix-only" not in sys.argv: print(assemble(subs))
