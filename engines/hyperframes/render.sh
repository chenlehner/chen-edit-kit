#!/bin/bash
# render.sh <output-folder> <short-folder> [<short-folder> ...]
# Built by Chen Lehner. Renders each Short's page to video with HyperFrames, adds the voice,
# saves <short-folder>/renders/final.mp4, copies it to <output-folder>/<short-folder>.mp4 and
# prints its loudness. Run it from this project folder, inside the Herk Edit Kit's video-projects/.
if [ $# -lt 2 ] || [ "$1" = "-h" ] || [ "$1" = "--help" ]; then
  echo "Usage: ./render.sh <output-folder> <short-folder> [<short-folder> ...]"
  echo "Example: ./render.sh ../../../../renders example-short   (the renders folder in the kit's top folder)"; exit 0
fi
cd "$(dirname "$0")" || exit 1
OUT="$1"; shift
mkdir -p "$OUT" || exit 1
GSAP="../../node_modules/gsap/dist/gsap.min.js"
for d in "$@"; do
  d="${d%/}"
  for need in index.html assets/cam.mp4 assets/voice.wav assets/words.js; do
    [ -f "$d/$need" ] || { echo "MISSING $d/$need (run cut.py and words.py first)"; continue 2; }
  done
  if [ ! -f "$d/assets/gsap.min.js" ]; then
    [ -f "$GSAP" ] || { echo "MISSING $GSAP: this folder must sit inside the Herk Edit Kit's video-projects/, with the kit's setup done"; exit 1; }
    cp "$GSAP" "$d/assets/gsap.min.js"
  fi
  cp shared/lib.js "$d/assets/lib.js"; mkdir -p "$d/renders"
  rm -f "$d/renders/video.mp4"
  mkdir -p work
  (cd "$d" && npx hyperframes render . -o renders/video.mp4 -q high --quiet) > "work/render-$d.log" 2>&1
  grep -E "^\[(WARN|ERROR)\]" "work/render-$d.log"
  [ -s "$d/renders/video.mp4" ] || { echo "RENDER FAILED $d (the full log is work/render-$d.log)"; continue; }
  ffmpeg -v error -y -i "$d/renders/video.mp4" -i "$d/assets/voice.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart "$d/renders/final.mp4" || { echo "SOUND STEP FAILED $d"; continue; }
  cp "$d/renders/final.mp4" "$OUT/$d.mp4"
  echo "$d -> $OUT/$d.mp4 $(ffmpeg -nostdin -i "$d/renders/final.mp4" -af ebur128=peak=true -f null - 2>&1 | grep -E '^\s+(I:|Peak:)' | tr -s ' ' | tr '\n' ' ')"
done
