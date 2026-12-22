#!/usr/bin/env bash
# One-time setup for the Trickat StickMan engine.
# Installs the Python packages for drawing, Arabic text shaping (HarfBuzz) and audio.
# Timing comes from the user's SRT file, so no speech model is needed.
# Optional: `bash setup.sh --with-asr` also downloads the English speech model (~460 MB) used by the old `align` path.
set -e
PY=${PYTHON:-python3}
command -v ffmpeg >/dev/null || { echo "ffmpeg missing: install it (apt-get install -y ffmpeg / brew install ffmpeg)"; exit 1; }
PKGS="skia-python numpy scipy soundfile uharfbuzz"
[ "$1" = "--with-asr" ] && PKGS="$PKGS sherpa-onnx"
$PY -m pip install -q $PKGS 2>/dev/null || $PY -m pip install -q --break-system-packages $PKGS
# skia-python needs the system OpenGL/EGL libraries on Linux; minimal containers often lack them (ImportError: libEGL.so.1)
if ! $PY -c "import skia" 2>/dev/null && [ "$(uname)" = "Linux" ]; then
  echo "skia needs libEGL / libGL: installing them..."
  SUDO=""; [ "$(id -u)" -ne 0 ] && command -v sudo >/dev/null && SUDO="sudo"
  if command -v apt-get >/dev/null; then ($SUDO apt-get install -y -q libegl1 libgl1 >/dev/null 2>&1 || ($SUDO apt-get update -q >/dev/null 2>&1 && $SUDO apt-get install -y -q libegl1 libgl1 >/dev/null 2>&1)) || true
  elif command -v dnf >/dev/null; then $SUDO dnf install -y -q mesa-libEGL mesa-libGL >/dev/null 2>&1 || true
  elif command -v apk >/dev/null; then $SUDO apk add -q mesa-egl mesa-gl >/dev/null 2>&1 || true
  fi
  $PY -c "import skia" 2>/dev/null || { echo "skia still does not load: install the EGL/GL libraries (Debian/Ubuntu: apt-get install -y libegl1 libgl1)"; exit 1; }
fi
$PY -c "import skia, numpy, scipy, soundfile, uharfbuzz; print('python packages ok (skia, numpy, scipy, soundfile, uharfbuzz)')"
# 4.27: optional speed-ups (about 3x faster renders, same picture). If they do not install, the engine falls back to the old path.
FAST="numba opencv-python-headless"
$PY -c "import numba, cv2" 2>/dev/null || $PY -m pip install -q $FAST 2>/dev/null || $PY -m pip install -q --break-system-packages $FAST 2>/dev/null || true
$PY -c "import numba, cv2; print('fast render ok (numba, opencv)')" 2>/dev/null || echo "note: numba / opencv not installed: renders work, about 3x slower"
if [ "$1" = "--with-asr" ]; then
  M=${RM_MODELS:-$HOME/models}; mkdir -p "$M"; cd "$M"
  NAME=sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8
  if [ ! -f "$NAME/encoder.int8.onnx" ]; then
    echo "downloading English speech model (~460 MB, GitHub release)..."
    curl -sSL -O "https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/$NAME.tar.bz2" && tar xjf "$NAME.tar.bz2" && rm -f "$NAME.tar.bz2" \
      || echo "WARNING: model download failed."
  fi
fi
echo "cpus: $(nproc 2>/dev/null || sysctl -n hw.ncpu)"
