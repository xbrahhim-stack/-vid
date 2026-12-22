"""Build the StickMan skill package:  python3 scripts/package.py  ->  Trickat_StickMan_PRO_<version>.zip in the repository root.

Only the skill goes in (SKILL.md, engine, docs, fonts, scripts, tests, examples, acceptance, references): git-tracked files only,
so caches and renders never ship. Left out: the anime toolkit (a separate project), review sheets (docs/sheets),
old reports (docs/archive) and the internal roadmap."""
import os, sys, subprocess, zipfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
from engine import __version__ as V
KEEP = (".gitignore", "CREDITS.md", "SKILL.md", "acceptance/", "docs/", "engine/", "examples/", "fonts/", "references/", "scripts/", "tests/")
DROP = ("docs/sheets/", "docs/archive/", "docs/ROADMAP_ar.md", "docs/hd_vehicles_sheet.png")
files = subprocess.run(["git", "-C", ROOT, "ls-files", "-z"], capture_output=True, text=True, check=True).stdout.split("\0")
files = [f for f in files if f and f.startswith(KEEP) and not f.startswith(DROP) and os.path.isfile(os.path.join(ROOT, f))]
name = f"Trickat_StickMan_PRO_{V}"; out = os.path.join(ROOT, name + ".zip")
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for f in sorted(files): z.write(os.path.join(ROOT, f), f"{name}/{f}")
with zipfile.ZipFile(out) as z: bad = z.testzip()
print(f"{out}  {len(files)} files  {os.path.getsize(out) / 1e6:.1f} MB  {'OK' if bad is None else 'BROKEN: ' + bad}")
