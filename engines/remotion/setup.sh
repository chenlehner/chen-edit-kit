#!/bin/bash
# setup.sh: run once. Installs this engine's pinned Remotion version and the browser it renders with.
# Needs Node.js 22 or newer (https://nodejs.org).
cd "$(dirname "$0")" || exit 1
command -v node >/dev/null || { echo "Node.js is not installed. Install it from https://nodejs.org, then run this again."; exit 1; }
[ "$(node -p 'process.versions.node.split(".")[0]')" -ge 22 ] || { echo "Node.js $(node -v) is too old. Remotion here needs 22 or newer: run brew upgrade node, then run this again."; exit 1; }
npm ci --no-audit --no-fund || { echo "npm ci failed. Read the messages above."; exit 1; }
npx remotion browser ensure || { echo "Remotion could not get its browser. Read the messages above."; exit 1; }
echo "Setup done. Next: build the test Short (README step 1)."
