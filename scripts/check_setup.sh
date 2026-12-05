#!/bin/sh
# Checks what this computer has for the video editing kit and what's missing.
# Reads only. Installs nothing, changes nothing. Built by Chen Lehner.
# Usage: sh scripts/check_setup.sh   (run from the kit's top folder)
ok=0; miss=0
have() { printf "  OK       %s\n" "$1"; ok=$((ok+1)); }
need() { printf "  MISSING  %s\n           fix: %s\n" "$1" "$2"; miss=$((miss+1)); }
note() { printf "  NOTE     %s\n" "$1"; }

echo "Video editing kit: setup check"
[ "$(uname)" = "Darwin" ] && have "Mac" || need "a Mac" "this kit is written and tested on macOS only"
command -v brew >/dev/null 2>&1 && have "Homebrew" || need "Homebrew" "see https://brew.sh (SETUP.md step 2)"
command -v ffmpeg >/dev/null 2>&1 && have "ffmpeg" || need "ffmpeg" "brew install ffmpeg"
command -v git >/dev/null 2>&1 && have "git" || need "git" "brew install git"
if command -v node >/dev/null 2>&1; then
  v=$(node --version | sed 's/^v//' | cut -d. -f1)
  [ "$v" -ge 22 ] 2>/dev/null && have "Node.js $(node --version)" || need "Node.js 22 or newer (found $(node --version))" "brew install node"
else need "Node.js 22 or newer" "brew install node"; fi
command -v python3 >/dev/null 2>&1 && have "Python 3" || need "Python 3" "brew install python"
python3 -c "import PIL" >/dev/null 2>&1 && have "Pillow (Python picture library)" || need "Pillow" "brew install pillow numpy (if already installed: brew upgrade python pillow numpy)"
python3 -c "import numpy" >/dev/null 2>&1 && have "numpy (Python number library)" || need "numpy" "brew install numpy (if already installed: brew upgrade python numpy)"
command -v whisper-cli >/dev/null 2>&1 && have "whisper.cpp (free transcription)" || need "whisper.cpp" "brew install whisper-cpp"
m="${WHISPER_MODEL:-$HOME/.whisper-models/ggml-large-v3-turbo.bin}"
[ -f "$m" ] && have "speech model ($(basename "$m"))" || need "a speech model at $m" "SETUP.md step 4 (about 1.6 GB download)"
[ -d "/Applications/Google Chrome.app" ] && have "Google Chrome" || need "Google Chrome" "install it from google.com/chrome (the Herk kit draws its graphics in it)"

k="${1:-}"
if [ -z "$k" ]; then for c in "$(dirname "$0")/../engines/herk-edit-kit" ./engines/herk-edit-kit; do [ -d "$c" ] && k="$c" && break; done; fi
if [ -n "$k" ] && [ -f "$k/package.json" ]; then
  have "Herk Edit Kit at $k"
  [ -d "$k/node_modules" ] && have "Herk kit installed (npm ci has run)" || need "the Herk kit's own install" "cd \"$k\" && npm ci && npm run setup"
  [ -f "$k/scripts/transcribe-local.mjs" ] && have "free local transcription wired into the Herk kit" || note "the Herk kit still uses its paid transcriber by default. SETUP.md step 6 switches it to the free one."
else
  need "Nate Herk's Herk Edit Kit in engines/herk-edit-kit" "SETUP.md step 5"
fi
d=$(dirname "$0")/..
[ -d "$d/engines/remotion/node_modules" ] && have "Remotion engine installed" || note "Remotion engine not installed yet (optional second engine): cd engines/remotion && sh setup.sh"
if [ -d "$d/safe-zones" ]; then
  [ -d "$d/safe-zones/.venv" ] && have "safe-zone check set up" || note "safe-zone check not set up yet: sh \"$d/safe-zones/setup.sh\" (one time)"
fi
[ -d "/Applications/Obsidian.app" ] && have "Obsidian (optional, for the review board)" || note "Obsidian not found. It's optional: the review board also works as plain files."

echo
echo "$ok found, $miss missing."
[ "$miss" -eq 0 ] && echo "Ready. Say to Claude: \"Read SETUP-FOR-CLAUDE.md and finish setting this kit up with me.\"" || echo "Fix the MISSING lines above, or say to Claude: \"Read SETUP-FOR-CLAUDE.md and set this kit up with me.\""
exit 0
