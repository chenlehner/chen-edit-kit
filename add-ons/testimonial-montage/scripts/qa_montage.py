"""Automated checks on a finished montage. Prints a report and saves work/qa.txt and frame strips.

Built by Chen Lehner (testimonial-montage add-on). Needs ffmpeg and whisper.cpp (whisper-cli).
Checks: spec and file size against max_mb, loudness and true peak on the exported file,
the whole montage re-transcribed, 3 s either side of every join, each piece's loudness and
bass/treble side by side, and frame strips at -0.2 s and +0.25 s around every join (burned-in
caption lag, black frames). Looking at the strips and listening are still your job.

Usage: python3 qa_montage.py montage.json
Whisper model: $WHISPER_MODEL, else ~/.whisper-models/ggml-large-v3-turbo.bin
"""
import json, os, re, subprocess, sys, tempfile

if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
    print(__doc__); sys.exit(0)
MODEL = os.environ.get("WHISPER_MODEL") or os.path.expanduser("~/.whisper-models/ggml-large-v3-turbo.bin")
BASE = os.path.dirname(os.path.abspath(sys.argv[1])); cfg = json.load(open(sys.argv[1]))
F = os.path.join(BASE, cfg.get("output", "../outputs/montage.mp4")); TMP = os.path.join(BASE, "work")
pieces = json.load(open(os.path.join(TMP, "pieces.json")))
lines = []
say = lambda s: (print(s), lines.append(s))

pr = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration,size:stream=codec_name,width,height,r_frame_rate", "-of", "json", F]))
mb = int(pr["format"]["size"]) / 1e6
say(f"SPEC {[(s['codec_name'], s.get('width'), s.get('height'), s.get('r_frame_rate')) for s in pr['streams']]} | {float(pr['format']['duration']):.2f} s | {mb:.2f} MB"
    + (f" (limit {cfg['max_mb']} MB: {'OK' if mb < cfg['max_mb'] else 'OVER'})" if cfg.get("max_mb") else ""))
e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", F, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
say(f"LOUDNESS {re.findall(r'I:\s+(-?[\d.]+) LUFS', e)[-1]} LUFS | true peak {re.findall(r'Peak:\s+(-?[\d.]+) dBFS', e)[-1]} dBFS (want about -14 and below -1)")


def hear(a, b):
    with tempfile.TemporaryDirectory() as tmp:
        wav = os.path.join(tmp, "h.wav")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(max(0, a)), "-t", str(b - max(0, a)), "-i", F, "-ac", "1", "-ar", "16000", wav], check=True)
        return " ".join(subprocess.run(["whisper-cli", "-m", MODEL, "-f", wav, "-nt", "-np"], capture_output=True, text=True).stdout.split())


bounds, t = [], 0.0
for p in pieces:
    t += p["dur"]; bounds.append(t)
say("WHOLE " + hear(0, bounds[-1]))
os.makedirs(os.path.join(TMP, "joins"), exist_ok=True)
for k, b in enumerate(bounds[:-1]):
    say(f"JOIN {b:6.2f}: ...{hear(b - 3, b)} || {hear(b, b + 3)}...")
    strip = os.path.join(TMP, "joins", f"join{k + 1:02d}.png")
    tiles = []
    for d in (-0.2, 0.25):
        png = os.path.join(TMP, "joins", f"j{k + 1:02d}_{d:+.2f}.png")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(0, b + d):.2f}", "-i", F, "-frames:v", "1", "-vf", "scale=640:-2", png], check=True)
        tiles.append(png)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tiles[0], "-i", tiles[1], "-filter_complex", "hstack", strip], check=True)
starts = [0.0] + bounds[:-1]
for k, (a, b) in enumerate(zip(starts, bounds)):
    if k == 0 and "open" in cfg.get("cards", {}) or (k == len(bounds) - 1 and "close" in cfg.get("cards", {})):
        continue

    def lv(f=""):
        o = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-ss", str(a), "-t", str(b - a), "-i", F, "-af", f"{f}ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
        return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", o)[-1])
    full = lv()
    say(f"PIECE {k}: {full:6.1f} LUFS | low {lv('lowpass=f=200,') - full:5.1f} | high {lv('highpass=f=3000,') - full:5.1f} (pieces should sit within about 2 dB)")
say(f"Frame strips (-0.2 s | +0.25 s around each join): {os.path.join(TMP, 'joins')}")
open(os.path.join(TMP, "qa.txt"), "w").write("\n".join(lines) + "\n")
