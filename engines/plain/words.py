"""Print word-by-word timestamps for a short window of a recording, in source seconds.
Use it to check the exact word a keep range starts and ends on.

Built by Chen Lehner. Needs ffmpeg and whisper.cpp (whisper-cli).
Usage: python3 words.py <source-name> <start-seconds> <end-seconds>
  Reads src/<source-name>.mp4.
  Whisper model: $WHISPER_MODEL, else ~/.whisper-models/ggml-large-v3-turbo.bin
"""
import subprocess, sys, json, os
if len(sys.argv) < 4 or sys.argv[1] in ("-h", "--help"):
    print(__doc__); sys.exit(0)
MODEL = os.environ.get("WHISPER_MODEL") or os.path.expanduser("~/.whisper-models/ggml-large-v3-turbo.bin")
os.makedirs("work/isl", exist_ok=True)
src,a,b=sys.argv[1],float(sys.argv[2]),float(sys.argv[3])
# the length of the recording, so no time printed is later than the file is long
total=float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f"src/{src}.mp4"],capture_output=True,text=True).stdout or 1e9)
w=f"work/isl/w_{src}_{a}.wav"
subprocess.run(["ffmpeg","-nostdin","-loglevel","error","-y","-ss",str(a),"-to",str(b),"-i",f"src/{src}.mp4","-ar","16000","-ac","1",w])
base=w[:-4]
subprocess.run(["whisper-cli","-m",MODEL,"-f",w,"-ml","1","-sow","-oj","-of",base,"-np"],capture_output=True)
d=json.load(open(base+".json"))
for s in d["transcription"]:
    t=s["text"].strip()
    if t: print(f'{min(total,a+s["offsets"]["from"]/1000):8.2f}-{min(total,a+s["offsets"]["to"]/1000):8.2f} {t}')
