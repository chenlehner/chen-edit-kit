#!/bin/sh
# One-time setup for the safe-zone check (macOS only: it uses the built-in Vision text reader).
cd "$(dirname "$0")"
python3 -m venv .venv
.venv/bin/pip -q install "opencv-python-headless<5" numpy pyobjc-framework-Vision pyobjc-framework-Quartz
.venv/bin/python safezone.py --overlay --profile organic
.venv/bin/python safezone.py --overlay --profile ads
