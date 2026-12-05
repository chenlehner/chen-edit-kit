"""Find the speech "islands" (stretches of talking between pauses) in part of a recording,
and transcribe each one on its own. Use it to pick keep ranges for a Short: whole-file
transcripts drift on long recordings, island-by-island ones don't.

Built by Chen Lehner. Needs ffmpeg and whisper.cpp (whisper-cli).
Usage: python3 islands.py <source-name> <start-seconds> <end-seconds>
  Reads src/<source-name>.mp4. Prints "index start-end text" per island and saves
  work/isl/<source-name>_<start>.json.
  Whisper model: $WHISPER_MODEL, else ~/.whisper-models/ggml-large-v3-turbo.bin
"""
import subprocess, re, sys, json, os
if len(sys.argv) < 4 or sys.argv[1] in ("-h", "--help"):
    print(__doc__); sys.exit(0)
MODEL = os.environ.get("WHISPER_MODEL") or os.path.expanduser("~/.whisper-models/ggml-large-v3-turbo.bin")
src, a, b = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
f=f"src/{src}.mp4"
if not os.path.exists(f): sys.exit(f"{f} not found. Put the recording there first.")
# never look past the end of the recording, so no time printed is later than the file is long
total=float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f],capture_output=True,text=True).stdout)
b=min(b,total)
if b<=a: sys.exit(f"The start ({a}s) is at or past the end of {f} ({total:.2f}s).")
r=subprocess.run(["ffmpeg","-nostdin","-ss",str(a),"-to",str(b),"-i",f,"-vn","-af","highpass=f=80,silencedetect=n=-40dB:d=0.35","-f","null","-"],capture_output=True,text=True).stderr
st=[float(x)+a for x in re.findall(r"silence_start: ([\d.]+)",r)]
en=[float(x)+a for x in re.findall(r"silence_end: ([\d.]+)",r)]
isl=[]; cur=a
for i,s in enumerate(st):
    if s-cur>0.15: isl.append([cur,s])
    cur=en[i] if i<len(en) else b
if b-cur>0.15: isl.append([cur,b])
# join gaps < 0.45
m=[]
for x in isl:
    if m and x[0]-m[-1][1]<0.45: m[-1][1]=x[1]
    else: m.append(x)
os.makedirs("work/isl",exist_ok=True)
out=[]
for i,(s,e) in enumerate(m):
    w=f"work/isl/{src}_{i}.wav"
    subprocess.run(["ffmpeg","-nostdin","-loglevel","error","-y","-ss",f"{max(0,s-0.1):.2f}","-to",f"{min(total,e+0.1):.2f}","-i",f,"-ar","16000","-ac","1",w])
    t=subprocess.run(["whisper-cli","-m",MODEL,"-f",w,"-np","-nt"],capture_output=True,text=True).stdout.strip().replace("\n"," ")
    out.append([round(s,2),round(e,2),t]); print(f"{i:3d} {s:8.2f}-{e:8.2f} {t}")
json.dump(out,open(f"work/isl/{src}_{int(a)}.json","w"))
