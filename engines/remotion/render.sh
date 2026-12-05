#!/bin/bash
# render.sh <output-folder> <short-folder> [<short-folder> ...]
# Renders each Short with Remotion, puts the voice back on exactly as cut.py levelled it,
# saves out/<short-folder>/final.mp4, copies it to <output-folder>/<short-folder>.mp4 and
# prints its loudness (the target is about -14 LUFS) and how long the render took.
if [ $# -lt 2 ] || [ "$1" = "-h" ] || [ "$1" = "--help" ]; then
  echo "Usage: ./render.sh <output-folder> <short-folder> [<short-folder> ...]"
  echo "Example: ./render.sh ../../renders example-short   (the renders folder in the kit's top folder)"; exit 0
fi
OUT="$1"; shift
mkdir -p "$OUT" || exit 1
OUT="$(cd "$OUT" && pwd)"
cd "$(dirname "$0")" || exit 1
[ -d node_modules ] || { echo "Run ./setup.sh first."; exit 1; }
for d in "$@"; do
  d="${d%/}"
  node tools/prepare.mjs "$d" || { echo "SKIPPED $d"; continue; }
  mkdir -p "out/$d"; rm -f "out/$d/video.mp4" "out/$d/final.mp4"
  start=$(date +%s)
  # the picture only: the sound is added from voice.wav below, so its loudness is not changed
  npx remotion render Short "out/$d/video.mp4" --props="public/$d/props.json" --codec=h264 --crf=16 --muted --log=error \
    > "out/render-$d.log" 2>&1
  [ -s "out/$d/video.mp4" ] || { cat "out/render-$d.log"; echo "RENDER FAILED $d (the full log is out/render-$d.log)"; continue; }
  ffmpeg -v error -y -i "out/$d/video.mp4" -i "public/$d/voice.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k \
    -shortest -movflags +faststart "out/$d/final.mp4" || { echo "SOUND STEP FAILED $d"; continue; }
  cp "out/$d/final.mp4" "$OUT/$d.mp4"
  secs=$(( $(date +%s) - start ))
  echo "$d -> $OUT/$d.mp4 (rendered in ${secs} s) $(ffmpeg -nostdin -i "out/$d/final.mp4" -af ebur128=peak=true -f null - 2>&1 | grep -E '^\s+(I:|Peak:)' | tr -s ' ' | tr '\n' ' ')"
done
