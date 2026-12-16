"""Shorts from the long video (4.11): pick the best 30-60 s moments and re-render them upright (9:16) with key-word captions.

    python3 -m engine shorts <P> [--n 3] [--min 30] [--max 60] [--res 1080] [--plan] [--only 2]

  --plan   pick and build the short projects only (fast; check them with `plan` / `stills`), no render
  --only 2 render that short again (after you edit P/shorts/short_2/story.json)

How a moment is chosen (every window starts at a shot's start and ends at a shot's end, 30-60 s of voice):
  hook     the first sentence grabs: a question, a number, "imagine", "the strange thing", a superlative, "!"
           and stands alone: it does not start with "and / but / so" or point back ("this", "that", "he")
  richness numbers, maps, counters, versus, charts and acted scenes per minute (a short lives on its pictures)
  ending   it ends on a full stop, a question or the video's own ending
  length   close to 45 s
The three best that do not overlap win; they are kept in the order they appear in the video.
Each short is its own project in P/shorts/short_N/ (voice cut, timing, story with the same cast, sets and set look),
rendered 9:16 with small captions of the key words as they are spoken, then copied to P/out/shorts/."""
import json, os, re, shutil, subprocess, sys
from . import draft as D, story_ai as SA

GRAPHIC = {"counter": 2.0, "geomap": 2.0, "versus": 2.0, "chart": 2.0, "stage": 1.6, "timeline": 1.5, "list": 1.2, "crowd": 1.0,
           "icon": .8, "quote": .8, "map": 1.5, "table": 1.0, "polaroid": 1.0}
HOOK_WORDS = ("تخيل", "تخيّل", "هل تعرف", "هل تعلم", "الغريب", "السر", "سر ", "لماذا", "ليش", "كيف", "ما الذي", "وش ",
              "imagine", "did you know", "what if", "why", "how", "the secret", "strange", "nobody", "never")
WEAK_START = ("و", "ف", "لكن", "بس", "ثم", "لذلك", "عشان", "هذا", "هذه", "ذلك", "هو", "هي", "هم", "هنا", "and", "but", "so", "then",
              "this", "that", "he", "she", "they", "it", "which", "also")


def _units(timing): return {s["i"]: s for s in timing["sentences"]}


def _shot_span(sh, U):
    s = sh.get("s")
    if not s: return None
    a, b = s[0], s[-1]
    if a not in U or b not in U: return None
    return a, b, U[a]["start"], U[b]["end"]


def hook_score(text):
    t = text.strip(); tl = t.lower(); first = D.clean(t.split()[0]).lower() if t.split() else ""
    sc = 0.0
    if D.is_question(t): sc += 3
    if D.find_number(t): sc += 2
    if D.has_fact(t): sc += 2.5
    if any(h in tl for h in HOOK_WORDS): sc += 2
    if first in WEAK_START: sc -= 3
    elif first[:1] in ("و", "ف") and len(first) > 3: sc -= 1.5     # "وكان ..." usually carries on from the sentence before
    return sc


def windows(story, timing, lo=30.0, hi=60.0):
    """Every [shot i .. shot j] window of lo-hi s of voice with its score. -> [(score, i, j, a, b, why)]"""
    U = _units(timing); spans = [(k, _shot_span(sh, U)) for k, sh in enumerate(story["shots"])]
    spans = [(k, sp) for k, sp in spans if sp]
    out = []; last_shot = spans[-1][0] if spans else -1
    for x in range(len(spans)):
        i, (ua, _, a, _) = spans[x]
        for y in range(x, len(spans)):
            j, (_, ub, _, b) = spans[y]; dur = b - a
            if dur > hi: break
            if dur < lo: continue
            sh = [story["shots"][k] for k, _ in spans[x:y + 1]]
            text0 = U[ua]["text"]; textN = U[ub]["text"].strip()
            hook = hook_score(text0)
            rich = sum(GRAPHIC.get(s["kind"], 0) + (1.0 if s.get("polaroid") else 0) + .6 * bool(s.get("stamp")) for s in sh)
            nums = sum(bool(D.find_number(U[u]["text"])) for u in range(ua, ub + 1) if u in U)
            rich = (rich + nums) * 60.0 / dur
            end = 1.0 if textN.endswith((".", "!", "؟", "?", "…", "»")) else -1.0
            if j == last_shot: end += 1.5                               # the video's own ending pays off
            fit = -abs(dur - 45.0) / 15.0
            score = hook * 1.4 + rich * .5 + end + fit
            out.append((round(score, 3), i, j, a, b, dict(hook=round(hook, 1), rich=round(rich, 1), end=end, dur=round(dur, 1))))
    return out


def pick(story, timing, n=3, lo=30.0, hi=60.0):
    """The n best windows that do not overlap, in video order."""
    W = sorted(windows(story, timing, lo, hi), key=lambda w: -w[0]); chosen = []
    for w in W:
        if all(w[4] <= c[3] or w[3] >= c[4] for c in chosen): chosen.append(w)
        if len(chosen) == n: break
    return sorted(chosen, key=lambda w: w[3])


def short_title(story, U, ua, k):
    words = D.key_words(U[ua]["text"], 3) or D.words_of(U[ua]["text"])[:3]
    return f"{story.get('title', 'short')} - short {k}"[:90], " ".join(words)


def build(P, story, timing, w, k, voice):
    """Write P/shorts/short_k/ (voice cut, timing, story). -> its folder."""
    from . import setvar as SV
    score, i, j, a, b, why = w; U = _units(timing)
    shots = [dict(sh) for sh in story["shots"][i:j + 1] if sh.get("s")]
    ua, ub = shots[0]["s"][0], shots[-1]["s"][-1]
    keep = [u for u in range(ua, ub + 1) if u in U]; ren = {u: n for n, u in enumerate(keep)}
    prev_end = max((U[u]["end"] for u in U if u < ua), default=None); next_start = min((U[u]["start"] for u in U if u > ub), default=None)
    c0 = max(U[ua]["start"] - .25, 0.0); c1 = U[ub]["end"] + .45                 # a breath before the first word, the tail of the last
    if prev_end is not None: c0 = min(max(c0, prev_end + .02), U[ua]["start"])   # never a word of the sentence before, never cut the first one
    if next_start is not None: c1 = min(c1, next_start - .03)
    sents = []
    for u in keep:
        s = U[u]; sents.append(dict(s, i=ren[u], start=round(s["start"] - c0, 3), end=round(s["end"] - c0, 3),
                                    words=[dict(wd, t=round(wd["t"] - c0, 3)) for wd in s.get("words", [])]))
    T = dict(duration=round(c1 - c0, 3), method="short", offset=0.0, cues=len(sents), sentences=sents, source=dict(project=os.path.basename(os.path.abspath(P)), start=round(c0, 3), end=round(c1, 3)))
    for sh in shots:
        sh["s"] = [ren[x] for x in sh["s"] if x in ren]
        sh.pop("vx", None); sh.pop("vy", None)
    st = dict(story); st["shots"] = shots; st["aspect"] = "9:16"
    title, hook = short_title(story, U, ua, k); st["title"] = title
    if st.get("variant") is None:   # the same set look as the long video (it comes from the long title)
        st["variant"] = SV.variant_of(type("ShotLike", (), dict(spec={}, story=story))())
    cap = story.get("captions") if isinstance(story.get("captions"), dict) else {}
    st["captions"] = dict({k_: v for k_, v in cap.items() if k_ == "second"}, mode="keywords")
    Q = os.path.join(P, "shorts", f"short_{k}"); os.makedirs(Q, exist_ok=True)
    for f in os.listdir(Q):
        if f.startswith("voice."): os.remove(os.path.join(Q, f))
    # seek after -i (decode from the start): exact, and safe with the odd WAV headers some voice tools write (input seeking cut those to 0 s)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", voice, "-ss", f"{c0:.3f}", "-to", f"{c1:.3f}", "-ac", "1", "-ar", "48000", os.path.join(Q, "voice.wav")], check=True)
    got = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", os.path.join(Q, "voice.wav")], capture_output=True, text=True).stdout or 0)
    want = min(c1, c0 + T["duration"]) - c0
    if got < want - .3:
        if got < (U[ub]["end"] - c0) - .1: raise SystemExit(f"shorts: the voice cut of short {k} is {got:.1f} s, expected {want:.1f} s (is the voice shorter than the subtitles?)")
        T["duration"] = round(got, 3); json.dump(T, open(os.path.join(Q, "timing.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(T, open(os.path.join(Q, "timing.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    f = lambda x: "%02d:%02d:%02d,%03d" % (x // 3600, x % 3600 // 60, x % 60, round(x % 1 * 1000) % 1000)   # the short's own subtitles (upload them with it)
    open(os.path.join(Q, "subs.srt"), "w", encoding="utf-8").write("\n\n".join(f"{k_ + 1}\n{f(s_['start'])} --> {f(s_['end'])}\n{s_['text']}" for k_, s_ in enumerate(sents)) + "\n")
    json.dump(st, open(os.path.join(Q, "story.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for f in os.listdir(P):                                     # the user's own sounds / music go along
        if f == "assets" and os.path.isdir(os.path.join(P, f)) and not os.path.exists(os.path.join(Q, f)): shutil.copytree(os.path.join(P, f), os.path.join(Q, f))
    sec = (story.get("captions") or {}).get("second") if isinstance(story.get("captions"), dict) else None
    if sec and os.path.exists(os.path.join(P, sec)): _cut_srt(os.path.join(P, sec), os.path.join(Q, os.path.basename(sec)), c0 + timing.get("offset", 0.0), c1 + timing.get("offset", 0.0))
    json.dump(dict(start=c0, end=c1, shots=[i, j], score=score, why=why, hook=hook), open(os.path.join(Q, "short.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return Q, c0, c1, hook


def _cut_srt(src, dst, a, b):
    from .timing import parse_srt
    f = lambda x: "%02d:%02d:%02d,%03d" % (x // 3600, x % 3600 // 60, x % 60, round(x % 1 * 1000) % 1000)
    out = [(max(0.0, s - a), e - a, t) for s, e, t in parse_srt(src) if e > a and s < b]
    open(dst, "w", encoding="utf-8").write("\n\n".join(f"{k + 1}\n{f(s)} --> {f(e)}\n{t}" for k, (s, e, t) in enumerate(out)) + "\n")


def run(P, n=3, lo=30.0, hi=60.0, res=None, plan_only=False, only=None):
    from .render import voice_path
    story = json.load(open(os.path.join(P, "story.json"), encoding="utf-8")); timing = json.load(open(os.path.join(P, "timing.json"), encoding="utf-8"))
    total = timing.get("duration") or timing["sentences"][-1]["end"]
    if only is None:
        if total < lo + 5: raise SystemExit(f"shorts: the voice is {total:.0f} s; a short needs at least {lo:.0f} s (use --min 20)")
        ch = pick(story, timing, n, lo, hi)
        if not ch: raise SystemExit(f"shorts: no {lo:.0f}-{hi:.0f} s window lines up with the shots; try --min 20 --max 70")
        if len(ch) < n: print(f"note: only {len(ch)} short(s) of {lo:.0f}-{hi:.0f} s fit without overlapping in {total:.0f} s of voice")
        made = []
        for k, w in enumerate(ch, 1):
            Q, c0, c1, hook = build(P, story, timing, w, k, voice_path(P)); made.append(Q)
            mm = lambda x: f"{int(x // 60)}:{x % 60:04.1f}"
            print(f"short {k}: {mm(c0)} - {mm(c1)} ({c1 - c0:.0f} s, shots {w[1]}-{w[2]})  hook {w[5]['hook']:+.1f}  pictures {w[5]['rich']:.1f}  opens: {hook}")
    else:
        made = [os.path.join(P, "shorts", f"short_{only}")]
        if not os.path.isdir(made[0]): raise SystemExit(f"no {made[0]}: run shorts without --only first")
    if plan_only:
        print("built only (--plan). Check: python3 -m engine plan " + made[0] + "   then: python3 -m engine shorts " + P); return made
    out = os.path.join(P, "out", "shorts"); os.makedirs(out, exist_ok=True)
    for Q in made:
        cmd = [sys.executable, "-m", "engine", "all", Q] + (["--res", str(res)] if res else [])
        print("rendering", os.path.basename(Q), "...", flush=True)
        r = subprocess.run(cmd, cwd=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        if r.returncode: raise SystemExit(f"render of {Q} failed (exit {r.returncode})")
        od = os.path.join(Q, "out"); mp4 = sorted((f for f in os.listdir(od) if f.endswith(".mp4")), key=lambda f: os.path.getmtime(os.path.join(od, f)))[-1]
        dst = os.path.join(out, f"{os.path.basename(Q)}.mp4"); shutil.copyfile(os.path.join(od, mp4), dst); print("  ->", dst)
    return made
