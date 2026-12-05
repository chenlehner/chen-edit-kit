#!/bin/bash
# make-test-recording.sh
# Built by Chen Lehner. Makes a made-up recording of about 20 seconds (a computer voice and a
# drawn stand-in face in the bottom-right corner of a 1920x1080 test picture) at
# src/recording.mp4, so you can run every step once before you use your own footage.
# It also writes the keep ranges for "example-short" into shorts/specs.json, measured from the
# voice on your Mac, so the example opens on its strongest line ("A sign sells tomorrow's
# bread.") and then plays from the setup. Needs macOS ("say"), ffmpeg and python3.
cd "$(dirname "$0")" || exit 1
mkdir -p src work shorts
if [ -e src/recording.mp4 ]; then echo "src/recording.mp4 already exists. Move it away first; this script will not replace it."; exit 1; fi
say -r 175 -o work/test-voice-1.aiff "Here is a tip for any bakery owner. When a tray sells out, do not leave it empty. Put a small sign on it. Sold out, back tomorrow at seven. So I asked three regulars what they thought. They said the sign told them when to come back." || exit 1
say -r 175 -o work/test-voice-2.aiff "An empty tray says nothing." || exit 1
say -r 175 -o work/test-voice-3.aiff "A sign sells tomorrow's bread." || exit 1
len() { ffprobe -v error -show_entries format=duration -of csv=p=0 "$1"; }
GAP=0.35
ffmpeg -nostdin -v error -y -i work/test-voice-1.aiff -i work/test-voice-2.aiff -i work/test-voice-3.aiff -filter_complex \
"[0:a]aresample=48000,apad=pad_dur=$GAP[a0];[1:a]aresample=48000,apad=pad_dur=$GAP[a1];[2:a]aresample=48000[a2];[a0][a1][a2]concat=n=3:v=0:a=1[a]" \
-map "[a]" work/test-voice.wav || exit 1
D=$(len work/test-voice.wav)
ffmpeg -nostdin -v error -y -f lavfi -i "testsrc2=s=1920x1080:r=30" -f lavfi -i "color=c=0x6b8fb5:s=604x340:r=30" -i work/test-voice.wav -filter_complex \
"[1:v]drawbox=x=242:y=70:w=120:h=150:color=0xf0c9a0:t=fill,drawbox=x=265:y=115:w=18:h=14:color=black:t=fill,drawbox=x=320:y=115:w=18:h=14:color=black:t=fill,drawbox=x=280:y=175:w=44:h=10:color=0x993333:t=fill,drawbox=x=212:y=220:w=180:h=120:color=0x334455:t=fill[cam];[0:v][cam]overlay=1316:740[v];[2:a]pan=stereo|c0=c0|c1=c0[a]" \
-map "[v]" -map "[a]" -t "$D" -c:v libx264 -crf 20 -preset fast -pix_fmt yuv420p -c:a aac -b:a 192k src/recording.mp4 || exit 1
# The last line starts after the first two pieces and their gaps. Keep it first, then the whole recording.
python3 - "$(len work/test-voice-1.aiff)" "$(len work/test-voice-2.aiff)" "$GAP" "$D" <<'PY' || exit 1
import json, os, sys
d1, d2, gap, total = (float(v) for v in sys.argv[1:5])
last = round(d1 + gap + d2 + gap - 0.15, 2)
p = "shorts/specs.json"
specs = json.load(open(p)) if os.path.exists(p) else {}
specs["example-short"] = [[last, round(total, 2)], [0.0, round(total, 2)]]
json.dump(specs, open(p, "w"), indent=1)
print(f"shorts/specs.json: example-short keeps {specs['example-short']} (the last line first, then the whole recording)")
PY
echo "src/recording.mp4 ($D seconds). Next: python3 cut.py example-short"
