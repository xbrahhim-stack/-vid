"""PRO 3.1 control panel, engine side.

docs/panel.html (open it on the phone) is the visual panel: it lists ONLY real engine options (fonts, templates, animations, map styles, regions, cities), lets you set
everything and produces a small JSON.  The REAL preview is rendered by the engine from that JSON:

    python3 -m engine panel panel.json [--out DIR] [--aspect 9:16|16:9] [--res 540]     -> PNG stills at 3 moments + (with --video) a 5 s clip
    python3 -m engine panel panel.json --apply <project> --shot N                         -> put the panel's texts / background keys into shot N (other keys of the shot are kept; numbered backup)
    python3 -m engine panel x --undo <project>                                              -> restore the story from the last backup

panel.json:  { "aspect": "9:16", "duration": 5,
               "background": {"kind": "stage", "set": "city_modern"}            # any shot spec (stage, geomap ...) - the map settings go here
               "texts": [ ... typo.py items ... ] }"""
import json, os, subprocess, sys, shutil


def build_project(spec, out):
    from tests.mkproj import make_project
    bg = dict(spec.get("background") or {"kind": "stage", "set": "city_modern"}); bg.setdefault("kind", "stage"); bg["s"] = [0]
    if bg["kind"] == "stage": bg.setdefault("actors", [])
    if spec.get("texts"): bg["texts"] = spec["texts"]
    story = dict(lang=spec.get("lang", "ar"), aspect=spec.get("aspect", "9:16"), cast={}, music=False, captions=False, shots=[bg])
    if spec.get("fonts"): story["fonts"] = spec["fonts"]
    d = float(spec.get("duration", 5))
    return make_project(out, story, [d], [spec.get("narration", "نص تجريبي للمعاينة preview")])


def cli(args):
    g = lambda k, d=None: args[args.index(k) + 1] if k in args else d
    if "--undo" in args:   # restore the story as it was before the LAST panel apply (backups are numbered, never overwritten)
        P = os.path.abspath(g("--undo")); bk = sorted(f for f in os.listdir(P) if f.startswith("story.before_panel.") and f.endswith(".json"))
        if not bk: raise SystemExit("nothing to undo: no story.before_panel.N.json backup in the project")
        last = os.path.join(P, bk[-1]); shutil.copy(last, os.path.join(P, "story.json")); os.remove(last); print(f"restored story.json from {bk[-1]}"); return
    spec = json.load(open(args[0], encoding="utf-8")); asp = g("--aspect", spec.get("aspect", "9:16")); spec["aspect"] = asp
    if "--apply" in args:
        P = os.path.abspath(g("--apply")); i = int(g("--shot")); sp_ = os.path.join(P, "story.json"); raw = open(sp_, "rb").read(); st = json.loads(raw.decode("utf-8")); sh = st["shots"][i]
        bg = dict(spec.get("background") or {}); bg.pop("s", None); newk = bg.pop("kind", None)
        same = {"map": "geomap"}.get(sh.get("kind"), sh.get("kind")) == {"map": "geomap"}.get(newk, newk)
        if newk and not same and "--replace-background" not in args:
            raise SystemExit(f"shot {i} is a '{sh.get('kind')}' shot but the panel's background is '{newk}': applying would drop its own content (characters, props...). Apply only the texts by removing 'background' from the JSON, or add --replace-background to convert the shot on purpose. Nothing was changed.")
        n = 1
        while os.path.exists(os.path.join(P, f"story.before_panel.{n:03d}.json")): n += 1
        open(os.path.join(P, f"story.before_panel.{n:03d}.json"), "wb").write(raw)
        if spec.get("texts"): sh["texts"] = spec["texts"]
        if newk and not same: sh.clear(); sh.update(dict(s=st["shots"][i].get("s", [i]), kind=newk))
        for k, v in bg.items(): sh[k] = v
        if "s" not in sh: raise SystemExit("internal error: shot lost its units")
        json.dump(st, open(sp_, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"panel applied to shot {i} (backup story.before_panel.{n:03d}.json; undo: engine panel x --undo {P})"); return
    out = os.path.abspath(g("--out", "/tmp/panel_preview")); shutil.rmtree(out, ignore_errors=True); build_project(spec, out); res = g("--res", "540")
    env = dict(os.environ, PYTHONPATH=os.getcwd()); sh_ = [sys.executable, "-m", "engine"]
    subprocess.run(sh_ + ["stills", out, "--fracs", ".25,.55,.9", "--res", res, "--aspect", asp], check=True, env=env)
    if "--video" in args: subprocess.run(sh_ + ["render", out, "--jobs", "2", "--res", res, "--aspect", asp], check=True, env=env)
    print("preview:", os.path.join(out, "work"))
