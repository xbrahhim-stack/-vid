"""Cut a contiguous excerpt of a finished project (voice + timing + shots) into a new project: python3 tests/make_sample.py SRC DST first_shot last_shot
The voice is cut at the excerpt boundaries, unit times are rebased to 0 and shot 's' indices renumbered; the source is never modified."""
import sys, os, json, subprocess, shutil
src, dst, a, b = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
st = json.load(open(f"{src}/story.json", encoding="utf-8")); tm = json.load(open(f"{src}/timing.json", encoding="utf-8"))
shots = st["shots"][a:b + 1]; units = sorted({u for s in shots for u in (s.get("s") or [])}); u0, u1 = min(units), max(units); sents = tm["sentences"]
t0 = sents[u0]["start"]; t1 = sents[u1]["end"] + .3; os.makedirs(dst, exist_ok=True)
new = []
for k, u in enumerate(sents[u0:u1 + 1]):
    d = json.loads(json.dumps(u)); d["i"] = k; d["start"] = round(u["start"] - t0, 3); d["end"] = round(u["end"] - t0, 3)
    for w in d.get("words", []): w["t"] = round(w["t"] - t0, 3); w["e"] = round(w.get("e", w["t"]) - t0, 3) if "e" in w else w.get("e")
    new.append(d)
tm2 = dict(tm); tm2["sentences"] = new; tm2["duration"] = round(t1 - t0, 3)
json.dump(tm2, open(f"{dst}/timing.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for s in shots:
    if s.get("s"): s["s"] = [x - u0 for x in s["s"]]
st2 = dict(st); st2["shots"] = shots; json.dump(st2, open(f"{dst}/story.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
vf = next((f for f in os.listdir(src) if f.startswith("voice") and f.split(".")[-1] in ("wav", "mp3", "m4a")), None)
subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t0:.3f}", "-t", f"{t1 - t0:.3f}", "-i", f"{src}/{vf}", "-ac", "1", f"{dst}/voice.wav"], check=True)
print(f"sample {dst}: shots {a}-{b} ({len(shots)}), units {u0}-{u1}, {t1 - t0:.1f}s")
