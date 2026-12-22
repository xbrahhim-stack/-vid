"""Trickat StickMan engine CLI.  python3 -m engine <command> <project_dir> [options]

  srt       <P> [--srt F] [--max-len 8] [--offset S]   voice.* + subtitles .srt -> P/timing.json (MAIN PATH)
            each subtitle cue = one numbered unit; long cues are split; a shifted SRT is detected and corrected
  sentences <P>                 list the numbered units (from timing.json, else script.txt) to use in story.json
  join      <P> a.mp3 b.mp3 ..  join voiceover parts into P/voice.wav (0.45 s pauses)
  align     <P>                 voice.* + script.txt -> P/timing.json (English speech model; NOT for Arabic)
  plan      <P>                 check story.json against the timing; print the shot table
  stills    <P> [--shots 0,5,9] [--fracs .3,.7] [--full]   contact sheets in P/work/sheet_*.jpg
            (--full: full-size frames P/work/still_*.jpg, to read Arabic text closely)
  render    <P> [--jobs N] [--shots ...] [--res 720]   render shot segments (resumable) + concat
            (--res 720 = fast 1280x720 draft/final; the default is 1920x1080. Use the same --res for final.)
  audio     <P> [--mood M]      music + SFX + mix + loudness -> P/work/mix.wav
  final     <P> [--title T]     mux -> P/out/<title>.mp4
  all       <P>                 srt/align (if needed), plan, render, audio, final
  shorts    <P> [--n 3] [--min 30] [--max 60] [--res 1080] [--plan] [--only N]
            the best 30-60 s moments, re-rendered 9:16 with key-word captions -> P/out/shorts/short_N.mp4
  parts     <P>                 the cut times of the story's "parts" (series video you cut yourself) -> P/out/cuts.txt
  cut       <P> [--video F] [--subscribe F]   one MP4 per part -> P/out/parts/ (the subscribe button laid in, story "subscribe")
  chapters  <P>   YouTube chapter timestamps (story "chapters") -> P/out/chapters.txt
  thumbs    <P>                 one thumbnail per part from story "thumbs" -> P/out/thumbs/
  catalog                       list every shot kind, set, icon, document, outfit, hat, item, weather, grade, transition, camera move,
                                sound effect, ambience and music mood you can use in story.json   (python3 -m engine catalog .)
  doctor                        check the install (packages, ffmpeg, fonts)

PRO 3.1:  suggest <project> [list|accept N..|reject N..|edit N k=v|undo] | find <place>
PRO 3.0:  assets | validate | edit <shot> k=v.. [--undo|--history] | ai [--text f] | preview <shot>   (see engine/assets.py, engine/story_ai.py)
Options: --aspect 9:16 | --res 720 | --jobs N | --shots 3,8 | --fracs .2,.6 | --full | --mood M | --music-db -17 | --sfx-db -9 | --amb-db -27 | --offset S | --max-len 8
story.json (top level): title, aspect ("16:9"|"9:16"|"1:1"), lang ("ar"|"en"|"auto"), mood, cast, shots, captions (true | {"second": "subs_en.srt", "size": 54}), grade, grain, letterbox, music_file
"""
import json, os, sys, time


def write_cuts(P, show=False):
    """4.14: P/out/cuts.txt with the start / end of every part, when the story has "parts"."""
    from .timeline import Timeline
    from . import series
    st = json.load(open(os.path.join(P, "story.json"), encoding="utf-8"))
    if not st.get("parts"): show and print("story.json has no \"parts\""); return
    tl = Timeline(st, json.load(open(os.path.join(P, "timing.json"), encoding="utf-8"))); txt = series.cuts(tl)
    os.makedirs(os.path.join(P, "out"), exist_ok=True); open(os.path.join(P, "out", "cuts.txt"), "w", encoding="utf-8").write(txt)
    print(txt if show else "cuts.txt written", end="" if show else "\n")

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); __package__ = "engine"


def arg(name, default=None):
    if name in sys.argv:
        i = sys.argv.index(name); return sys.argv[i + 1]
    return default


def find_srt(P):
    """The main SRT of the project: not the one used as captions.second (a translation)."""
    c = sorted(f for f in os.listdir(P) if f.lower().endswith(".srt")) if os.path.isdir(P) else []
    try:
        sec = (json.load(open(os.path.join(P, "story.json"), encoding="utf-8")).get("captions") or {}).get("second")
        if isinstance(sec, str): c = [f for f in c if f != os.path.basename(sec)] or c
    except Exception: pass
    return os.path.join(P, c[0]) if c else None


def has_voice(P):
    return os.path.isdir(P) and any(f.lower().startswith(("voice.", "voiceover.")) for f in os.listdir(P))


def preflight(P, cmd):
    """Stop with one clear line (what is missing, the command that makes it) instead of a traceback deep in the engine."""
    if cmd not in ("srt", "sentences", "align", "plan", "stills", "render", "audio", "final", "all"): return
    j = lambda *a: os.path.join(P, *a); run = lambda c: f"python3 -m engine {c} {P}"
    if not os.path.isdir(P): raise SystemExit(f"project folder not found: {P}")
    if cmd in ("srt", "align", "plan", "stills", "render", "audio", "all") and not has_voice(P):
        raise SystemExit(f"no voiceover in {P}: copy it there as voice.mp3 / voice.wav / voice.m4a (the audio the SRT was made from)")
    if cmd == "srt" and not (arg("--srt") or find_srt(P)):
        raise SystemExit(f"no .srt file in {P}: copy the subtitles of this voiceover there (e.g. {j('subs.srt')}) or pass --srt FILE")
    if cmd in ("align",) and not os.path.exists(j("script.txt")):
        raise SystemExit(f"no script.txt in {P}: put the exact spoken text there (one paragraph per line), or use the SRT path: {run('srt')}")
    if cmd == "sentences" and not (os.path.exists(j("timing.json")) or os.path.exists(j("script.txt"))):
        raise SystemExit(f"nothing to list yet: run {run('srt')} (voice + .srt) or write script.txt")
    if cmd in ("plan", "stills", "render", "audio", "final", "all"):
        if not os.path.exists(j("story.json")): raise SystemExit(f"no story.json in {P}: write the storyboard first (see references/story-format.md)")
        try: json.load(open(j("story.json"), encoding="utf-8"))
        except ValueError as e: raise SystemExit(f"story.json is not valid JSON: {e}")
    if cmd in ("plan", "stills", "render", "audio") and not os.path.exists(j("timing.json")):
        raise SystemExit(f"no timing.json in {P}: run {run('srt')} first (it reads voice.* and the .srt)")
    if cmd == "all" and not (os.path.exists(j("timing.json")) or find_srt(P) or os.path.exists(j("script.txt"))):
        raise SystemExit(f"no timing for {P}: add the voiceover's .srt (then {run('all')} runs srt first) or script.txt")
    if cmd == "final":
        miss = [(f, c) for f, c in ((j("work", "video.mp4"), "render"), (j("work", "mix.wav"), "audio")) if not os.path.exists(f)]
        if miss: raise SystemExit("final needs " + " and ".join(f"{os.path.relpath(f, P)} (run {run(c)})" for f, c in miss))


def ints(s): return [int(x) for x in s.split(",")] if s else None


def catalog():
    from .shots import KINDS
    from .sets import SETS
    from .props import ICONS, DOCS
    from . import kit_extra as KX, atmos, audio, audio_extra as AX
    from .kit import EMOTIONS, POSES
    def p(t, items): print(f"\n{t} ({len(items)}):\n  " + ", ".join(items))
    p("shot kinds", sorted(KINDS)); p("sets", sorted(SETS)); from .props import ALIASES; p("icons", sorted(n for n in ICONS if n not in ALIASES and not n.endswith("_legacy"))); p("icon aliases (old name = icon)", [f"{a}={b}" for a, b in sorted(ALIASES.items())]); p("table documents", sorted(DOCS))
    p("outfits", ["suit", "hoodie", "tshirt", "sweater", "dress"] + list(KX.OUTFITS)); p("hats", ["fedora", "cap"] + list(KX.HATS)); p("hand-held items (item / item_l)", list(KX.ITEMS)); p("roles (cast: {\"role\": ...})", sorted(set(KX.ROLES) | set(KX.R2.ROLES2)))
    from . import geo as _G, marks as _M
    p("map regions (geomap: region / bbox)", list(_G.REGIONS)); p("map styles", list(_G.STYLES)); p("projections", list(_G.PROJ))
    p("cities with real coordinates (geomap places: English or Arabic name)", [c["en"] + " / " + c["ar"] for c in _G._CITY_LIST])
    p("arrow / mark / sign types (any shot: \"arrows\": [...])", list(_M.TYPES))
    p("emotions", sorted(EMOTIONS)); p("poses", sorted(POSES))
    from . import work as _WK; p("work poses (a table + a recipe; \"result_at\": word, \"result\": \"fail\")", sorted(_WK.RECIPES))
    p("weather", ["rain", "storm", "snow", "sandstorm", "fog", "dust", "embers", "fireflies", "leaves", "birds", "clouds", "smoke", "shooting_star"])
    p("grades", ["warm", "cold", "sepia", "vintage", "bw", "noir", "dream", "neon", "faded"]); p("transitions", ["fade", "fade_white", "iris", "wipe", "flash", "glitch"])
    p("camera moves (cam.move)", ["push", "pull", "pan_left", "pan_right", "rise", "fall", "drift", "handheld", "dolly_zoom"])
    p("sound effects (sfx)", sorted(audio.SFX)); p("ambience beds", sorted(AX.AMB)); p("music moods", sorted(set(audio.MOODS) | set(AX.MODAL)))
    print("\ntimes of day: night day dusk dawn")


def doctor():
    import importlib, shutil
    ok = True
    for m in ("skia", "numpy", "scipy", "soundfile", "uharfbuzz"):
        try: importlib.import_module(m); print("ok  ", m)
        except Exception as e: ok = False; print("MISSING", m, "-> run: bash scripts/setup.sh")
    print("ok  ffmpeg" if shutil.which("ffmpeg") else "MISSING ffmpeg"); ok = ok and bool(shutil.which("ffmpeg"))
    from .kit import FD
    import glob; print(f"ok   {len(glob.glob(FD + '*.ttf'))} fonts in {FD}")
    from . import fastpix as FP   # 4.27: optional speed-ups
    print("ok   fast post-processing (numba)" if FP.OK else "slow post-processing: pip install numba (about 2x faster renders)")
    print("ok   fast background resample (opencv)" if FP.CV else "slow background resample: pip install opencv-python-headless (about 1.6x faster renders)")
    print("cpus:", os.cpu_count()); print("ALL GOOD" if ok else "FIX THE ITEMS ABOVE")


def main():
    if len(sys.argv) < 3: print(__doc__); return
    cmd, P = sys.argv[1], os.path.abspath(sys.argv[2])
    if cmd == "catalog": return catalog()
    if cmd == "find":  # PRO 3.1: look a place up in the geographic data (so a route / map never uses a guessed spelling)
        from . import geo31
        for pop, en, ar, ctry, la, lo in geo31.search(sys.argv[2]): print(f"{en:28} {ar or '':22} {ctry:24} lat {la:8.3f} lon {lo:9.3f}")
        return
    if cmd == "panel":  # PRO 3.1: real preview of what the control panel produced
        from . import panel; return panel.cli(sys.argv[2:])
    if cmd == "suggest":  # PRO 3.1: map / text-card suggestions you can accept, reject or edit
        from . import suggest; return suggest.cli(P, sys.argv[3:])
    if cmd == "doctor": return doctor()
    if cmd == "context":  # PRO 3.2: which character (if any) belongs in each scene + the 7 scene-logic checks; --fix applies the safe fixes (backup first)
        from . import context as CX
        res = CX.report(P, "--all" in sys.argv)
        if "--fix" in sys.argv:
            import shutil; sp = os.path.join(P, "story.json"); tp = os.path.join(P, "timing.json")
            st = json.load(open(sp, encoding="utf-8")); T = json.load(open(tp, encoding="utf-8")) if os.path.exists(tp) else None
            new, log = CX.fix_story(st, T); shutil.copy(sp, os.path.join(P, "story.pre_context.json"))
            json.dump(new, open(sp, "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("\n".join(["FIXED:"] + (log or ["nothing to fix"])), "\n(backup: story.pre_context.json)")
        return
    if cmd == "library":  # PRO 3.2: description / category / uses / allowed environments of every icon; library <name> for one; --json writes docs/library_catalog.json
        from . import context as CX
        lib = CX.library(); one = sys.argv[3] if len(sys.argv) > 3 and not sys.argv[3].startswith("--") else None
        if "--json" in sys.argv:
            out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs", "library_catalog.json"); json.dump(lib, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("wrote", out, len(lib), "icons"); return
        for n, m_ in sorted(lib.items()):
            if one and n != one: continue
            print(f"{n:22} {m_['category']:20} {m_['quality']:9} env={m_['environments'] if one else (str(m_['environments'])[:40])}  {m_['description'][:70]}")
        return
    if cmd == "assets":
        from .assets import asset_report; print(asset_report("--json" in sys.argv)); return
    if cmd == "validate":
        from .assets import validate_project; sys.exit(validate_project(P))
    if cmd == "edit":
        from .assets import apply_edit, undo, history
        if "--undo" in sys.argv: return undo(P)
        if "--history" in sys.argv: return history(P)
        return apply_edit(P, int(sys.argv[3]), sys.argv[4:])
    if cmd == "cut":      # 4.24: one MP4 per part, the subscribe button laid in
        from .publish import cut; cut(P, arg("--video"), arg("--subscribe")); return
    if cmd == "chapters":   # 4.26: YouTube chapter timestamps from story "chapters"
        from .timeline import Timeline
        from . import yemen2 as YE2
        st = json.load(open(os.path.join(P, "story.json"), encoding="utf-8"))
        tl = Timeline(st, json.load(open(os.path.join(P, "timing.json"), encoding="utf-8"))); txt = YE2.chapters_txt(tl)
        os.makedirs(os.path.join(P, "out"), exist_ok=True); open(os.path.join(P, "out", "chapters.txt"), "w", encoding="utf-8").write(txt); print(txt, end=""); return
    if cmd == "thumbs":   # 4.24: one thumbnail per part, same design, only the number changes
        from .publish import thumbs; thumbs(P); return
    if cmd == "parts":    # 4.14: where each part of a series video starts and ends -> P/out/cuts.txt
        return write_cuts(P, True)
    if cmd == "shorts":   # 4.11: the best 30-60 s moments, re-rendered 9:16 with key-word captions
        from .shorts import run as shorts_run
        o = arg("--only"); shorts_run(P, int(arg("--n", 3)), float(arg("--min", 30)), float(arg("--max", 60)), arg("--res"), "--plan" in sys.argv, int(o) if o else None); return
    if cmd == "draft" or (cmd == "ai" and os.path.exists(os.path.join(P, "timing.json")) and "--scenes" not in sys.argv and not arg("--text")):
        from .draft import run as draft_run   # storyboard draft built unit by unit from the real narration
        draft_run(P, arg("--aspect"), "--force" in sys.argv); return
    if cmd == "ai":  # text -> directed story (Visual Intelligence)
        from .story_ai import run
        txt = arg("--text"); run(P, open(txt, encoding="utf-8").read() if txt else None, arg("--aspect", "9:16")); print("story.json written:", P); return
    if cmd == "preview":  # re-render ONE shot (stills + clip); the rest of the film stays untouched
        os.environ.setdefault("RM_RES", arg("--res", "540")); i = int(sys.argv[3]); sys.argv += ["--shots", str(i)]
        import subprocess; env = dict(os.environ); sh = [sys.executable, "-m", "engine"]
        subprocess.run(sh + ["stills", P, "--shots", str(i), "--fracs", ".2,.5,.8"] + (["--aspect", arg("--aspect")] if arg("--aspect") else []) + ["--res", arg("--res", "540")], check=True)
        subprocess.run(sh + ["render", P, "--shots", str(i), "--jobs", "1"] + (["--aspect", arg("--aspect")] if arg("--aspect") else []) + ["--res", arg("--res", "540")], check=True); return
    if arg("--res"): os.environ["RM_RES"] = arg("--res")  # must be set before the kit is imported (workers inherit it)
    asp = arg("--aspect")
    if not asp:  # story.json "aspect": "16:9" | "9:16" | "1:1" | "4:5"
        try: asp = json.load(open(os.path.join(P, "story.json"), encoding="utf-8")).get("aspect")
        except Exception: asp = None
    if asp: os.environ["RM_ASPECT"] = str(asp)
    from .timing import sentences, align, from_srt
    if cmd == "join":  # join numbered voice parts into P/voice.wav with 0.45 s pauses
        import subprocess
        parts = sys.argv[3:]; lst = os.path.join(P, "parts.txt"); gap = os.path.join(P, "gap.wav")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono", "-t", "0.45", gap], check=True)
        norm_ = []
        for i, p in enumerate(parts):
            q = os.path.join(P, f"part{i:02d}.wav"); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", p, "-ac", "1", "-ar", "48000", q], check=True); norm_.append(q)
        with open(lst, "w") as fh:
            for i, q in enumerate(norm_): fh.write(("" if i == 0 else f"file '{gap}'\n") + f"file '{q}'\n")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, os.path.join(P, "voice.wav")], check=True)
        for q in norm_ + [gap, lst]: os.remove(q)
        print("joined", len(parts), "parts ->", os.path.join(P, "voice.wav")); return
    tj = os.path.join(P, "timing.json")
    preflight(P, cmd)
    if cmd == "srt" or (cmd == "all" and not os.path.exists(tj) and find_srt(P)):
        from .render import voice_path
        src = arg("--srt") or find_srt(P)
        if not src: raise SystemExit(f"no .srt file in {P}: copy the subtitles there (e.g. {P}/subs.srt) or pass --srt FILE")
        off = arg("--offset"); T, notes = from_srt(src, voice_path(P), float(arg("--max-len", 8)), None if off is None else float(off))
        json.dump(T, open(tj, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
        with open(os.path.join(P, "script.txt"), "w", encoding="utf-8") as fh: fh.write("\n".join(s["text"] for s in T["sentences"]) + "\n")
        for n in notes: print(n)
        print(f"srt: {T['cues']} cues -> {len(T['sentences'])} units, {T['duration']:.1f} s of voice, offset {T['offset']:+.2f}s"
              + (f", speech inside subtitle time {T['speech_cover']:.0%}" if T.get('speech_cover') is not None else ""))
        if T.get("speech_cover") is not None and T["speech_cover"] < .6: print("WARNING: little speech inside the subtitle times: check that the SRT belongs to this voiceover")
        long_ = [s["i"] for s in T["sentences"] if s["end"] - s["start"] > 9]; short_ = [s["i"] for s in T["sentences"] if s["end"] - s["start"] < .3]
        if long_: print("long units (>9 s):", long_)
        if short_: print("very short units (<0.3 s):", short_)
        if cmd == "srt": cmd = "sentences"
    if cmd == "sentences" and os.path.exists(tj):
        T = json.load(open(tj, encoding="utf-8"))
        for s in T["sentences"]: print(f"{s['i']:3d}  {s['start']:7.2f}-{s['end']:7.2f}  {s['text']}")
        print(f"\n{len(T['sentences'])} units, {T['duration'] / 60:.2f} min of voice (method={T['method']})"); return
    if cmd == "sentences":
        ss = sentences(open(os.path.join(P, "script.txt"), encoding="utf-8").read()); nw = sum(len(s.split()) for s in ss)
        for i, s in enumerate(ss): print(f"{i:3d}  {s}")
        print(f"\n{len(ss)} sentences, {nw} words, about {nw / 130:.1f} min at about 130 Arabic words per minute ({nw / 115:.1f}-{nw / 145:.1f} min)"); return
    if cmd in ("align", "all") and (cmd == "align" or not os.path.exists(tj)):
        from .render import voice_path
        ss = sentences(open(os.path.join(P, "script.txt"), encoding="utf-8").read()); t = time.time()
        T = align(ss, voice_path(P)); json.dump(T, open(os.path.join(P, "timing.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
        print(f"aligned {len(T['sentences'])} sentences, {T['duration']:.1f} s of voice, method={T['method']} matched={T['matched']:.0%} ({time.time() - t:.0f}s)")
        if T["method"] == "fallback": print("WARNING: no speech model; timing is estimated from pauses. Check the plan carefully.")
        bad = [s for s in T["sentences"] if s["end"] - s["start"] < .25]
        if bad: print("very short sentences (check):", [s["i"] for s in bad])
        if cmd == "align": return
    if cmd in ("plan", "all"):
        from .render import load_project, whip_flags
        story, tl, cast = load_project(P); wh = whip_flags(tl)
        for s, w in zip(tl.shots, wh):
            sp = s["spec"]; rng_ = f"{s['sents'][0]}-{s['sents'][-1]}" if s["sents"] else "silent"
            print(f"#{s['k']:3d} {sp.get('kind', 'wide'):9s} {sp.get('set', ''):8s} {s['t0']:7.2f}-{s['t1']:7.2f} ({s['t1'] - s['t0']:4.1f}s) sents {rng_:9s}{' whip' if w else ''}")
        print(f"\n{len(tl.shots)} shots, {tl.duration / 60:.2f} min, {tl.total_frames} frames")
        for w in tl.warn: print("WARNING:", w)
        # build every shot once so cue warnings and bad params surface before rendering
        from .render import setup, _G
        from .shots import build
        setup(P); n0 = len(tl.warn)
        for s in _G["tl"].shots: build(s, _G["tl"], _G["cast"], _G["env"])
        for w in _G["tl"].warn[n0:]: print("WARNING:", w)
        if cmd == "plan": return
    if cmd == "stills":
        from .render import stills
        fr = [float(x) for x in arg("--fracs", ".5").split(",")]; stills(P, ints(arg("--shots")), fr, full="--full" in sys.argv); return
    if cmd in ("render", "all"):
        from .render import render_all
        j = arg("--jobs"); render_all(P, int(j) if j else None, ints(arg("--shots")))
        if cmd == "render": return
    if cmd in ("audio", "all"):
        from .audio import build, loudness
        raw = build(P, arg("--mood"), float(arg("--music-db", -17)), float(arg("--sfx-db", -9)), float(arg("--amb-db", -27)))
        loudness(raw, os.path.join(P, "work", "mix.wav"))
        if cmd == "audio": return
    if cmd in ("final", "all"):
        from .audio import mux
        story = json.load(open(os.path.join(P, "story.json"), encoding="utf-8"))
        mux(P, arg("--title", story.get("title", "final")))
        if story.get("parts"): write_cuts(P)
        return
    if cmd not in ("all",): print(__doc__)


if __name__ == "__main__":
    main()
