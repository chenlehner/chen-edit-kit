#!/bin/bash
# preview.sh <short-folder> <times>   e.g.  ./preview.sh example-short 0.5,4,8,12,16
# Built by Chen Lehner. A quick look before the full render: checks the page with HyperFrames
# lint, takes still frames at the times you give, and joins them into work/preview-<short-folder>.png.
if [ $# -lt 2 ] || [ "$1" = "-h" ] || [ "$1" = "--help" ]; then
  echo "Usage: ./preview.sh <short-folder> <comma-separated seconds>"; exit 0
fi
cd "$(dirname "$0")" || exit 1
d="${1%/}"; GSAP="../../node_modules/gsap/dist/gsap.min.js"
[ -f "$d/assets/gsap.min.js" ] || cp "$GSAP" "$d/assets/gsap.min.js" || exit 1
cp shared/lib.js "$d/assets/lib.js"; mkdir -p work; rm -rf "work/snap-$d"
(cd "$d" && npx hyperframes lint . 2>&1 | grep -E "error|warning" | tail -5
 npx hyperframes snapshot . -o "../work/snap-$d" --at "$2" --no-end 2>&1 | grep -iE "error|fail|not found" | head -5)
python3 - "$d" <<'PY'
import sys, glob
from PIL import Image
d = sys.argv[1]
fs = sorted(glob.glob(f"work/snap-{d}/frame-*.png"))
if not fs:
    sys.exit("No frames were made. Read the messages above.")
ims = [Image.open(f).convert("RGB").resize((270, 480)) for f in fs]
S = Image.new("RGB", (270 * min(5, len(ims)), 480 * ((len(ims) + 4) // 5)), (40, 40, 40))
for i, im in enumerate(ims):
    S.paste(im, ((i % 5) * 270, (i // 5) * 480))
S.save(f"work/preview-{d}.png")
print(f"work/preview-{d}.png")
PY
