"""Fix a clipped or early start (or, with --end, a late or clipped ending): try cut points 30 ms
apart, re-hear 2 s next to each, keep the ones that begin (or end) exactly on the expected words,
and use the middle of that range.

Built by Chen Lehner (testimonial-montage add-on). Needs ffmpeg and whisper.cpp (whisper-cli).

Usage: python3 edge_search.py cuts.json <pick-name> ["expected words"] [--end] [--source-dir ../source-videos] [--dry-run]
  Expected words default to the pick's "first" (or with --end, "last") words in cuts.json.
  Updates that pick's "in" (or "out") in cuts.json unless --dry-run.
Whisper model: $WHISPER_MODEL, else ~/.whisper-models/ggml-large-v3-turbo.bin
"""
import json, os, re, subprocess, sys, tempfile

args = [a for a in sys.argv[1:] if not a.startswith("--")]
if len(args) < 2 or "-h" in sys.argv or "--help" in sys.argv:
    print(__doc__); sys.exit(0)
MODEL = os.environ.get("WHISPER_MODEL") or os.path.expanduser("~/.whisper-models/ggml-large-v3-turbo.bin")
path, name = args[0], args[1]
src_dir = sys.argv[sys.argv.index("--source-dir") + 1] if "--source-dir" in sys.argv else os.path.join(os.path.dirname(os.path.abspath(path)), "../source-videos")
if "--source-dir" in sys.argv:
    args = [a for a in args if a != src_dir]
cuts = json.load(open(path))
c = next((x for x in cuts if x["name"] == name), None)
if not c:
    raise SystemExit(f"no pick named {name}")
norm = lambda s: re.sub(r"[^a-z ]", "", s.lower()).split()
END = "--end" in sys.argv
want = norm(args[2] if len(args) > 2 else c.get("last" if END else "first", ""))
if not want:
    raise SystemExit("give the expected words")
ref = c["out"] if END else c["in"]
ok = []
with tempfile.TemporaryDirectory() as tmp:
    wav = os.path.join(tmp, "e.wav")
    rng = range(-30, 15) if END else range(-15, 20)
    for k in rng:
        t = round(ref + k * 0.03, 3)
        if t < 0:
            continue
        a = max(0.0, t - 2.2) if END else max(0.0, t)
        b = t if END else t + 2.2
        if b - a < 0.5:
            continue
        subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a), "-t", str(b - a), "-i", os.path.join(src_dir, c["file"]), "-ac", "1", "-ar", "16000", "-y", wav], check=True)
        got = norm(subprocess.run(["whisper-cli", "-m", MODEL, "-f", wav, "-nt", "-np"], capture_output=True, text=True).stdout)
        good = (got[-len(want):] if END else got[:len(want)]) == want
        print(f"{t:8.3f} {'OK ' if good else '   '} {' '.join(got[-6:] if END else got[:6])}")
        if good:
            ok.append(t)
if not ok:
    raise SystemExit("no cut point matched those words; pick this edge by ear")
key = "out" if END else "in"
pick = ok[len(ok) // 2]
if END:
    pick = min(ok[-1], ok[0] + 0.15)  # about 0.15 s after the last word, never past the clean range
c[key] = round(max(0.0, pick), 3)
print(f"-> {name} {key} {c[key]} (clean range {ok[0]}-{ok[-1]})")
if "--dry-run" not in sys.argv:
    json.dump(cuts, open(path, "w"), indent=1)
