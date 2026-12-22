#!/usr/bin/env bash
# Installs the extra video tools NEXT TO the project (not inside it):
#   OpenMontage  (AGPL-3.0, so it lives in its own folder: ../OpenMontage)
#   GSAP         (npm package, used by HyperFrames compositions)
# The motion-skills are already in .claude/skills (MIT) and load by themselves.
set -e
HERE="$(cd "$(dirname "$0")/.." && pwd)"; OM="${OM_DIR:-$HERE/../OpenMontage}"
if [ ! -d "$OM/.git" ]; then GIT_LFS_SKIP_SMUDGE=1 git clone --depth 1 https://github.com/OpenMontageInc/openmontage "$OM"; fi
( cd "$OM" && make setup )
mkdir -p "$HERE/extras/gsap_title_ar" && ( cd "$HERE/extras/gsap_title_ar" && npm install --no-audit --no-fund gsap >/dev/null && cp node_modules/gsap/dist/gsap.min.js . )
cp "$HERE/fonts/pro31/Cairo-VF.ttf" "$HERE/extras/gsap_title_ar/cairo.ttf"
echo "OK: OpenMontage in $OM ; GSAP example: cd extras/gsap_title_ar && npx hyperframes render -o out.mp4"
