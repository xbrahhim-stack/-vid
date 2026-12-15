"""Build a throw-away project (timing.json + silent voice.wav + story.json) so shots can be rendered without a recording.
   from tests.mkproj import make_project;  make_project('/tmp/p', story, [2.0, 3.5, ...])   # one number per unit (seconds)"""
import json, os, subprocess
from engine.timing import norm


def make_project(path, story, unit_secs, texts=None):
    os.makedirs(path, exist_ok=True); t = 0.0; sents = []
    for i, d in enumerate(unit_secs):
        txt = (texts[i] if texts else f"مقطع {i + 1}"); words = txt.split(); n = len(words)
        sents.append(dict(i=i, text=txt, start=round(t, 3), end=round(t + d, 3), words=[dict(w=w, n=norm(w), t=round(t + d * (k + .1) / n, 3), e=round(t + d * (k + .9) / n, 3)) for k, w in enumerate(words)], type="narration"))
        t += d
    json.dump(dict(duration=round(t, 3), method="srt", matched=1.0, offset=0.0, sentences=sents), open(f"{path}/timing.json", "w"), ensure_ascii=False)
    json.dump(story, open(f"{path}/story.json", "w"), ensure_ascii=False, indent=1)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", f"{t + .5:.2f}", f"{path}/voice.wav"], check=True)
    return path
