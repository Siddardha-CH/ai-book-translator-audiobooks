#!/usr/bin/env bash
# One-time setup. Run it again at any time; finished downloads are kept.
# Mac: Python environment + voice model (~350 MB download).
#   Set PYTHON=/path/to/python3.x to choose the interpreter (3.10-3.13).
# Linux: the same as setup.bat on Windows: Python, ffmpeg, voice model and the
#   heaviest translation model the NVIDIA card holds. No sudo. Takes --model.
set -euo pipefail
cd "$(dirname "$0")"

if [[ "$(uname)" == "Linux" ]]; then
  [[ "$(uname -m)" == "x86_64" ]] || { echo "Only 64-bit Intel/AMD machines are supported." >&2; exit 1; }
  glibc="$(getconf GNU_LIBC_VERSION | cut -d' ' -f2)"
  if [[ "$(printf '%s\n' 2.38 "$glibc" | sort -V | head -1)" != 2.38 ]]; then
    echo "This Linux is too old for the translation program: Ubuntu 24.04 or newer is needed." >&2; exit 1
  fi
  command -v curl >/dev/null || { echo "First run: sudo apt install curl" >&2; exit 1; }

  tools="$PWD/.cache/tools"
  export UV_PYTHON_INSTALL_DIR="$PWD/.cache/python" UV_NO_CACHE=1
  mkdir -p "$tools"
  if [[ ! -x "$tools/uv" ]]; then
    echo "Downloading uv, which installs Python"
    curl -fL --progress-bar -o "$tools/uv.tar.gz" \
      https://github.com/astral-sh/uv/releases/download/0.14.0/uv-x86_64-unknown-linux-gnu.tar.gz
    echo "5ef099434875a9c9178db4c6d058b829f9b0619aaf9258ee38dec848acc216b9  $tools/uv.tar.gz" | sha256sum -c --quiet
    tar -xzf "$tools/uv.tar.gz" -C "$tools" --strip-components=1
    rm "$tools/uv.tar.gz"
  fi
  # A .venv copied from another computer does not run, so it is replaced.
  .venv/bin/python -c '' 2>/dev/null || "$tools/uv" venv --clear --managed-python --python 3.12 .venv
  "$tools/uv" pip install --python .venv/bin/python -r requirements.txt
  .venv/bin/python -m kit.setup "$@"
  echo
  echo "Ready.  Translate a book:   python3 translate.py"
  echo "        Make an audiobook:  python3 audiobook.py"
  exit 0
fi

python="${PYTHON:-}"
if [[ -z "$python" ]]; then
  for candidate in python3.13 python3.12 python3.11 python3.10 python3; do
    if command -v "$candidate" >/dev/null 2>&1 &&
       "$candidate" -c 'import sys; sys.exit(not (3, 10) <= sys.version_info[:2] <= (3, 13))'; then
      python="$candidate"; break
    fi
  done
fi
[[ -n "$python" ]] || { echo "No Python 3.10-3.13 found; set PYTHON=..." >&2; exit 1; }
echo "Using $("$python" --version)"

# Some Homebrew Pythons link the wrong libexpat, which breaks pip.
if [[ "$(uname)" == "Darwin" && -d /opt/homebrew/opt/expat/lib ]]; then
  export DYLD_LIBRARY_PATH=/opt/homebrew/opt/expat/lib
fi

export PIP_NO_CACHE_DIR=1  # Keep everything inside this folder.
# A half-made or copied .venv does not run, so it is replaced.
.venv/bin/python -m pip --version >/dev/null 2>&1 || "$python" -m venv --clear .venv
.venv/bin/python -m pip install --quiet --upgrade pip
.venv/bin/python -m pip install --quiet -r requirements.txt
.venv/bin/python -m kit.narrate --download-models

command -v ffmpeg >/dev/null 2>&1 || echo "MISSING: ffmpeg (brew install ffmpeg / apt install ffmpeg)"
echo "Ready.  Translate a book:   python3 translate.py   (the first time, it downloads a 1.9 GB model)"
echo "        Make an audiobook:  python3 audiobook.py"
