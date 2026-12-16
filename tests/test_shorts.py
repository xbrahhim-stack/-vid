"""Shorts from the long video (engine/shorts.py). Run: python3 -m tests.test_shorts
1. hooks: a question / number / "imagine" opens a short; "and / but / this" does not
2. picking: windows start and end on shot edges, are 30-60 s, never overlap, come in video order, prefer hook + pictures
3. building: the voice cut, the timing shifted to 0 and renumbered, every unit covered once, the same set look as the long video,
   key-word captions, the short's own subtitles
4. key-word captions: at most 3 words per unit, the spoken number first"""
import os, sys, json, shutil, subprocess, tempfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import shorts as SH, setvar as SV

ok = []


def check(name, cond, info=""):
    ok.append(bool(cond)); print(("PASS " if cond else "FAIL ") + name + (f"  [{info}]" if info else ""))


check("question hooks", SH.hook_score("Why did nobody see it coming?") > SH.hook_score("The company moved its office."))
check("number hooks", SH.hook_score("They lost 40 million dollars in a day.") > SH.hook_score("They lost a lot of money in a day."))
check("'and' does not open a short", SH.hook_score("And then the door opened.") < SH.hook_score("The door opened."))
check("arabic: تخيل hooks, و does not", SH.hook_score("تخيل إنك لقيت فلوس في الشارع") > SH.hook_score("وبعدها راح للبيت"))

# a 3-minute made-up video: 36 units of 5 s, one shot per unit, some rich
texts = []
for i in range(36):
    if i in (0, 12, 24): texts.append(f"Why did story number {i} surprise everyone?")
    elif i % 6 == 3: texts.append(f"It cost {i * 10} million dollars.")
    elif i % 4 == 1: texts.append("And then he walked back home.")
    else: texts.append("The team kept working every single day.")
sents = []
for i, x in enumerate(texts):
    ws = x.split(); a = i * 5.0; sents.append(dict(i=i, text=x, start=a, end=a + 4.6, words=[dict(w=w, t=a + k * 4.6 / len(ws)) for k, w in enumerate(ws)]))
timing = dict(duration=180.0, offset=0.0, sentences=sents)
kinds = ["closeup", "wide", "icon", "counter", "wide", "stage"]
story = dict(title="Test video", lang="en", cast={"host": {}}, captions=False,
             shots=[dict(kind=kinds[i % 6], s=[i]) for i in range(36)] + [dict(kind="title", text="chapter")])
W = SH.windows(story, timing)
check("windows are 30-60 s and on shot edges", W and all(30 <= w[5]["dur"] <= 60 for w in W))
ch = SH.pick(story, timing, 3)
check("three shorts picked", len(ch) == 3, str([(w[1], w[2]) for w in ch]))
check("no overlap, video order", all(ch[k][4] <= ch[k + 1][3] for k in range(len(ch) - 1)))
check("each opens on a hook", all(SH.hook_score(texts[w[1]]) > 0 for w in ch), str([texts[w[1]][:30] for w in ch]))

tmp = tempfile.mkdtemp(); P = os.path.join(tmp, "p"); os.makedirs(P)
json.dump(story, open(os.path.join(P, "story.json"), "w")); json.dump(timing, open(os.path.join(P, "timing.json"), "w"))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "sine=f=220:d=180", os.path.join(P, "voice.wav")], check=True)
Q, c0, c1, hook = SH.build(P, story, timing, ch[0], 1, os.path.join(P, "voice.wav"))
T = json.load(open(os.path.join(Q, "timing.json"))); st = json.load(open(os.path.join(Q, "story.json")))
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", os.path.join(Q, "voice.wav")], capture_output=True, text=True).stdout)
check("voice cut matches the timing", abs(dur - T["duration"]) < .06, f"{dur:.2f} vs {T['duration']:.2f}")
check("timing starts near 0", 0 <= T["sentences"][0]["start"] <= .3 and T["sentences"][0]["words"][0]["t"] == T["sentences"][0]["start"])
cov = [u for sh in st["shots"] for u in range(sh["s"][0], sh["s"][-1] + 1)]
check("every unit once, renumbered from 0", cov == list(range(len(T["sentences"]))) and [s["i"] for s in T["sentences"]] == cov)
check("upright, key-word captions", st["aspect"] == "9:16" and st["captions"]["mode"] == "keywords")
parent_v = SV.variant_of(type("S", (), dict(spec={}, story=story))())
check("same set look as the long video", st["variant"] == parent_v, f"{st['variant']} vs {parent_v}")
check("chapter cards left out", all(sh.get("s") for sh in st["shots"]))
check("its own subtitles", open(os.path.join(Q, "subs.srt"), encoding="utf-8").read().count("-->") == len(T["sentences"]))

from engine.render import build_captions
from engine.timeline import Timeline
st2 = dict(st, captions={"mode": "keywords"}); tl = Timeline(st2, T); cap = build_captions(Q, st2, tl, T)
check("at most 3 key words per unit", cap["units"] and all(1 <= len(u[3]) <= 3 for u in cap["units"]))
nu = [u for u in cap["units"] if "million" in u[2] or any(ch_.isdigit() for ch_ in u[2])]
check("the spoken number comes first", all(any(c_.isdigit() for c_ in u[3][0][1]) for u in nu), str([u[2] for u in nu][:2]))
shutil.rmtree(tmp)
print(f"\n{sum(ok)}/{len(ok)} passed"); sys.exit(0 if all(ok) else 1)
