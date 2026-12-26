#!/data/data/com.termux/files/usr/bin/bash
# Sets up the lab in Termux. Read it first: every step is explained and you confirm the start.
#   bash scripts/termux-setup.sh
set -euo pipefail

if [ -z "${TERMUX_VERSION:-}" ] && [ ! -d /data/data/com.termux ]; then
  echo "This script is for Termux on Android. On Windows use scripts/windows-setup.ps1"; exit 1
fi
cd "$(dirname "$0")/.."
cat <<'TEXT'
This will
  1. update Termux's packages
  2. install python, git, gh, openssh, openscad, jq, ripgrep and ready-made Python packages
  3. create a virtual environment in .venv and install the rest there with pip
Nothing outside Termux is changed.
TEXT
read -r -p "Continue? [y/N] " answer
[ "$answer" = "y" ] || exit 0

pkg upgrade -y
# Packages with C code come from pkg, because pip would try to compile them on the phone.
pkg install -y python python-numpy python-pillow python-lxml git gh openssh openscad jq ripgrep nano
python -m venv --system-site-packages .venv
. .venv/bin/activate
python -m pip install -r requirements-termux.txt
python projects/p01_calibration_cube.py
echo "Ready. In every new session: cd $(pwd) && . .venv/bin/activate"
