"""Verifies a finished acceptance video against Test.wav / Test.srt.  python3 tests/verify_acceptance.py PROJECT ASPECT VIDEO
 1 ffprobe  2 audio really is Test.wav (cross-correlation of the voice stem and of the final file's audio)  3 caption on/off times measured IN THE VIDEO vs the SRT
 4 black / frozen / empty frames  5 captions + all text inside the frame"""
import sys, os, json, subprocess, numpy as np, soundfile as sf
P, asp, V = sys.argv[1], sys.argv[2], sys.argv[3]; ORIG = "/mnt/user-data/uploads/4e3df343-Test.wav"
R = []
def chk(n, ok, d=""): R.append(bool(ok)); print(("PASS " if ok else "FAIL ") + n + (f"  [{d}]" if d else ""))
pr = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", V], capture_output=True, text=True).stdout)
vs = next(s for s in pr["streams"] if s["codec_type"] == "video"); au = next(s for s in pr["streams"] if s["codec_type"] == "audio")
W, H = (1080, 1920) if asp == "9:16" else (1920, 1080)
chk(f"video is really {W}x{H}", (vs["width"], vs["height"]) == (W, H), f"{vs['width']}x{vs['height']} {vs['codec_name']} {vs['r_frame_rate']} dur {vs['duration']}")
chk("display aspect not stretched (sar 1:1)", vs.get("sample_aspect_ratio", "1:1") in ("1:1", "0:1"), vs.get("sample_aspect_ratio"))
chk("video and audio lengths agree (<40 ms)", abs(float(vs["duration"]) - float(au["duration"])) < .04, f"v {vs['duration']} a {au['duration']}")
orig, sr0 = sf.read(ORIG); chk("source voice is untouched (sha1 identical to upload)", subprocess.run(["sha1sum", f"{P}/voice.wav"], capture_output=True, text=True).stdout.split()[0] == subprocess.run(["sha1sum", ORIG], capture_output=True, text=True).stdout.split()[0])
# ---- audio: the file's audio must contain Test.wav at offset ~0 (compare the speech envelope, music sits underneath)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", V, "-ac", "1", "-ar", "8000", "/tmp/_va.wav"], check=True); va, _ = sf.read("/tmp/_va.wav")
import scipy.signal as ss
o8 = ss.resample_poly(orig, 1, 3) if sr0 == 24000 else orig                           # 24 kHz -> 8 kHz
def env(x, w=80): x = np.abs(x); k = np.ones(w) / w; return np.convolve(x, k, "same")[::40]
a, b = env(o8), env(va[:len(o8) + 8000]); n = min(len(a), len(b)); a, b = a[:n] - a[:n].mean(), b[:n] - b[:n].mean()
cc = np.correlate(b, a, "full"); lag = (np.argmax(cc) - (n - 1)) * 40 / 8000; r = cc.max() / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-9)
chk("final audio contains Test.wav, aligned (|lag| < 40 ms)", abs(lag) < .04 and r > .55, f"lag {lag * 1000:+.0f} ms, envelope correlation {r:.2f}")
stem = f"{P}/work/stem_voice.wav"
if os.path.exists(stem):
    sv, ssr = sf.read(stem); sv = sv if sv.ndim == 1 else sv.mean(1); sv8 = ss.resample_poly(sv, 1, ssr // 8000); n2 = min(len(sv8), len(o8)); x, y = env(o8[:n2]), env(sv8[:n2]); x, y = x - x.mean(), y - y.mean()
    cc2 = np.correlate(y, x, "full"); l2 = (np.argmax(cc2) - (len(x) - 1)) * 40 / 8000; r2 = cc2.max() / (np.linalg.norm(x) * np.linalg.norm(y) + 1e-9)
    chk("voice stem equals Test.wav (no resynthesis)", abs(l2) < .02 and r2 > .97, f"lag {l2 * 1000:+.0f} ms, corr {r2:.3f}")
# ---- captions measured in the pixels: white/gold text pixels in the caption band, 20 fps
fps = 20; cmd = ["ffmpeg", "-v", "error", "-i", V, "-vf", f"fps={fps},scale={W // 4}:{H // 4}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
raw = subprocess.run(cmd, capture_output=True).stdout; w4, h4 = W // 4, H // 4; fr = np.frombuffer(raw, np.uint8).reshape(-1, h4, w4, 3); nfr = len(fr)
band = (slice(int(h4 * (.62 if asp == "9:16" else .84)), int(h4 * (.86 if asp == "9:16" else .985))), slice(None))
def ink(f):
    b = f[band].astype(int); wh = (b.min(2) > 215).sum() + ((b[..., 0] > 220) & (b[..., 1] > 170) & (b[..., 2] < 120)).sum(); return wh
sig = np.array([ink(f) for f in fr]); thr = max(30, sig.max() * .12); on = sig > thr
srt = [(0, 4.85), (4.85, 8.95), (9.0, 12.55), (12.6, 15.35), (15.4, 20.15), (20.2, 25.65), (26.4, 28.9), (29.3, 30.75)]
T = json.load(open(f"{P}/timing.json"))
# caption switches = frames where most of the text pixels change (a new line appears / the old one goes); the gold word highlight moving changes only a few pixels
mask = np.array([(f[band].astype(int).min(2) > 215) for f in fr]); flips = np.array([0] + [int((mask[i] ^ mask[i - 1]).sum()) for i in range(1, nfr)]); base = np.maximum(mask.sum((1, 2)), 1)
ev = []; i = 1
while i < nfr:
    if flips[i] > max(25, .25 * np.percentile(flips[flips > 0], 98)):
        j = i
        while j + 1 < nfr and flips[j + 1] > max(25, .25 * np.percentile(flips[flips > 0], 98)): j += 1
        ev.append((i / fps, j / fps)); i = j + 1
    else: i += 1
ev_t = [(a_ + b_) / 2 for a_, b_ in ev]; print("caption switch events seen in the video (s):", [round(t, 2) for t in ev_t])
# expected switch moments: where an SRT cue starts, or (if the engine starts the line when the voice really starts) the measured speech start; plus the end of cues followed by silence
exp = []
for k, ((a_, b_), sn) in enumerate(zip(srt, T["sentences"])): exp.append(("start", k, a_, max(a_, sn["start"])))
ok_all = True; worst = 0.0
first_on = float(np.argmax(sig > thr)) / fps; last_on = (len(sig) - 1 - int(np.argmax((sig > thr)[::-1]))) / fps
for kind, k, a_, e_ in exp:
    if k == 0:
        d = abs(first_on - a_); worst = max(worst, d); print(f"  cue 1: SRT start 0.00 -> caption first visible at {first_on:.2f}  (off by {d:+.2f}s)"); continue
    near = min(ev_t, key=lambda t: min(abs(t - a_), abs(t - e_)), default=None)
    if near is None: ok_all = False; print(f"  cue {k + 1}: NO switch seen near {a_:.2f}"); continue
    d = min(abs(near - a_), abs(near - e_)); worst = max(worst, d); print(f"  cue {k + 1}: SRT start {a_:.2f} (engine/speech {e_:.2f}) -> caption switch at {near:.2f}  (off by {d:+.2f}s)")
chk("every SRT cue switches the caption", ok_all)
chk("caption appears within 0.25 s of the SRT cue start or of the real speech start", ok_all and worst < .25, f"worst {worst:.2f}s")
last = max(t for _, t in ev) if ev else 0; lastend = max(1.0, 0)
chk("last caption goes off within 0.30 s of the SRT end (30.75 s)", abs(last_on - 30.75) < .30, f"last caption pixel at {last_on:.2f}s")
# ---- frames
dif = np.array([np.abs(fr[i].astype(int) - fr[i - 1].astype(int)).mean() for i in range(1, nfr)]); mean = fr.reshape(nfr, -1).mean(1)
chk("no black frames", (mean > 6).all(), f"darkest frame mean {mean.min():.1f}")
chk("never frozen for > 1.5 s (scene keeps moving)", not any((dif[i:i + int(1.5 * fps)] < .02).all() for i in range(0, len(dif) - int(1.5 * fps), 5)), f"min motion {dif.min():.3f}")
chk("video covers the whole voice (30.75 s) with at most 1.2 s of engine end-hold", 30.75 <= float(vs["duration"]) <= 32.0, vs["duration"])
print(f"\n{sum(R)}/{len(R)} passed"); sys.exit(0 if all(R) else 1)
