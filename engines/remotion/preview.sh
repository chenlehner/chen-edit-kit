#!/bin/bash
# preview.sh <short-folder> [seconds]
#   ./preview.sh example-short                     opens Remotion Studio in your browser with this Short
#   ./preview.sh example-short 0,3,5,8,12,16.5     makes a sheet of still frames at those seconds
# The sheet is saved as out/preview-<short-folder>.png.
if [ $# -lt 1 ] || [ "$1" = "-h" ] || [ "$1" = "--help" ]; then
  echo "Usage: ./preview.sh <short-folder> [comma-separated seconds]"; exit 0
fi
cd "$(dirname "$0")" || exit 1
[ -d node_modules ] || { echo "Run ./setup.sh first."; exit 1; }
d="${1%/}"
node tools/prepare.mjs "$d" || exit 1
if [ -z "$2" ]; then
  echo "Opening Remotion Studio. Pick \"Short\" on the left. Press Ctrl+C here to stop it."
  npx remotion studio --props="public/$d/props.json"
  exit 0
fi
frames=$(python3 -c "import sys; print(','.join(str(round(float(t)*30)) for t in sys.argv[1].split(',') if t.strip()))" "$2") || exit 1
rm -rf "out/snap-$d"; mkdir -p "out/snap-$d"
for f in ${frames//,/ }; do
  npx remotion still Short "out/snap-$d/frame-$(printf %05d "$f").png" --frame="$f" --props="public/$d/props.json" --log=error || exit 1
done
n=$(ls "out/snap-$d"/frame-*.png | wc -l | tr -d ' ')
cols=$(( n < 5 ? n : 5 )); rows=$(( (n + 4) / 5 ))
ffmpeg -v error -y -pattern_type glob -i "out/snap-$d/frame-*.png" -vf "scale=270:480,tile=${cols}x${rows}:color=0x282828" -frames:v 1 "out/preview-$d.png" || exit 1
echo "out/preview-$d.png"
