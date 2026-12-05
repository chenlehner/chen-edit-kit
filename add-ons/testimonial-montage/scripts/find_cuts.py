"""Find clean cut points for each testimonial pick.

Built by Chen Lehner (testimonial-montage add-on). Needs ffmpeg, whisper.cpp (whisper-cli) and numpy.

For each pick it re-transcribes a short window around the pick (whole-file word times drift),
finds the first and last words you named, then puts the cut in the real silence next to them,
found from the audio level, not from the transcriber's word times (those stretch over pauses).
Mid-sentence edges with no pause fall back to the quietest 10 ms within 0.25 s.

Usage: python3 find_cuts.py picks.json [--out cuts.json]
picks.json:
  {"source_dir": "../source-videos",
   "hint": "Optional words the transcriber should expect (business name, product words).",
   "picks": [{"name": "ana_doubt", "file": "Ana.mp4", "start": 12.0, "end": 30.0,
              "first": "I wasn't sure", "last": "in the first week."}]}
  start/end are rough source seconds around the pick; first/last are the pick's first and last words.
Whisper model: $WHISPER_MODEL, else ~/.whisper-models/ggml-large-v3-turbo.bin
"""
import json, os, re, subprocess, sys, tempfile
import numpy as np

if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
    print(__doc__); sys.exit(0)
MODEL = os.environ.get("WHISPER_MODEL") or os.path.expanduser("~/.whisper-models/ggml-large-v3-turbo.bin")
SR, HOP = 16000, 160  # 10 ms frames
cfg_path = sys.argv[1]
out_path = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else os.path.join(os.path.dirname(os.path.abspath(cfg_path)), "cuts.json")
cfg = json.load(open(cfg_path))
src_dir = os.path.join(os.path.dirname(os.path.abspath(cfg_path)), cfg.get("source_dir", "../source-videos"))
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())


def audio(f, a, b):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a), "-t", str(b - a), "-i", f, "-map", "0:a:0", "-ac", "1",
                        "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(r, np.float32)


def words(f, a, b, hint=""):
    """Word timestamps (window seconds) for f[a:b] with whisper.cpp."""
    with tempfile.TemporaryDirectory() as tmp:
        wav = os.path.join(tmp, "w.wav")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(a), "-t", str(b - a), "-i", f, "-ac", "1", "-ar", str(SR), wav], check=True)
        cmd = ["whisper-cli", "-m", MODEL, "-f", wav, "-ml", "1", "-sow", "-oj", "-of", wav[:-4], "-np"]
        if hint:
            cmd += ["--prompt", hint]
        subprocess.run(cmd, capture_output=True, check=True)
        raw = json.load(open(wav[:-4] + ".json"))
    return [[s["text"].strip(), s["offsets"]["from"] / 1000, s["offsets"]["to"] / 1000]
            for s in raw.get("transcription", []) if s["text"].strip() and not re.match(r"^\[.*\]$", s["text"].strip())]


def find(ws, phrase, last=False):
    """Index of the first (or last) word of phrase, matched on joined text so split numbers still match."""
    target = "".join(norm(t) for t in phrase.split())
    cat = "".join(norm(w[0]) for w in ws)
    pos = cat.rfind(target) if last else cat.find(target)
    if pos < 0:
        raise SystemExit(f"not found: {phrase!r} in: {' '.join(w[0] for w in ws)}")
    acc = 0
    for i, w in enumerate(ws):
        if not last and acc >= pos:
            return i
        acc += len(norm(w[0]))
        if last and acc >= pos + len(target):
            return i
    return len(ws) - 1


cuts = []
for p in cfg["picks"]:
    f = os.path.join(src_dir, p["file"])
    w0 = max(0.0, p["start"] - 2.5); w1 = p["end"] + 2.5
    x = audio(f, w0, w1)
    W = words(f, w0, w1, cfg.get("hint", ""))
    i, j = find(W, p["first"]), find(W, p["last"], last=True)
    db = 20 * np.log10(np.sqrt(np.convolve(x ** 2, np.ones(HOP * 3) / (HOP * 3), "same"))[::HOP] + 1e-9)
    thr = max(np.percentile(db, 10) + 12, db.max() - 38)
    speech = db > thr
    n = len(speech); k = 0
    while k < n:  # fill gaps < 120 ms so a speaker's own consonant dips don't count as pauses
        if not speech[k]:
            e = k
            while e < n and not speech[e]:
                e += 1
            if 0 < k and e < n and e - k < 12:
                speech[k:e] = True
            k = e
        else:
            k += 1

    def gap_before(q):
        sil = 0
        while q - 1 - sil >= 0 and not speech[q - 1 - sil]:
            sil += 1
        return sil

    def gap_after(q):
        sil = 0
        while q + 1 + sil < n and not speech[q + 1 + sil]:
            sil += 1
        return sil

    # Pick the pause nearest the transcriber's time: first a real pause (0.2 s or more) close by,
    # then any edge close by, and only then a real pause up to 2 s away (word times can drift that far).
    # A wide-range pick is flagged, because it can skip or clip words; re-hear it with edge_search.py.
    def choose(cands, gap, fr, near):
        close = [q for q in cands if near[0] <= q - fr <= near[1]]
        for pool, wide in (([q for q in close if gap(q) >= 20], False), (close, False),
                           ([q for q in cands if gap(q) >= 20], True)):
            if pool:
                return min(pool, key=lambda q: abs(q - fr)), wide
        return None, False

    def edge_in(ts):
        fr = int(ts / 0.01); lo = max(0, fr - 90); hi = min(n - 1, fr + 200)
        starts = [q for q in range(lo, hi) if speech[q] and (q == 0 or not speech[q - 1])]
        q, wide = choose(starts, gap_before, fr, (-90, 60))
        if q is None:
            return None, ts, False
        sil = gap_before(q) if q > 0 else 30  # speech from the very start of the file: no pause needed
        return sil * 0.01, q * 0.01 - min(0.08, sil * 0.01 / 2), wide

    def edge_out(te):
        fr = int(te / 0.01); lo = max(0, fr - 200); hi = min(n - 1, fr + 90)
        ends = [q for q in range(lo, hi) if speech[q] and not speech[q + 1]]
        q, wide = choose(ends, gap_after, fr, (-60, 90))
        if q is None:
            return None, te, False
        sil = gap_after(q)
        return sil * 0.01, (q + 1) * 0.01 + min(0.15, sil * 0.01 / 2), wide

    def dip(tc):
        fr = int(tc / 0.01); lo, hi = max(0, fr - 25), min(n, fr + 25)
        return (lo + int(np.argmin(db[lo:hi]))) * 0.01

    gi, s, wide_in = edge_in(W[i][1]); go, e, wide_out = edge_out(W[j][2])
    if gi is None or gi < 0.06:
        s = dip(W[i][1] - 0.02)
    if go is None or go < 0.06:
        e = dip(W[j][2] + 0.02)
    text = " ".join(w[0] for w in W[i:j + 1])
    cuts.append({"name": p["name"], "file": p["file"], "in": round(max(0.0, w0 + s), 2), "out": round(w0 + e, 2),
                 "first": p["first"], "last": p["last"], "words": [[w[0], round(w0 + w[1], 2), round(w0 + w[2], 2)] for w in W[i:j + 1]],
                 "pause_before": gi, "pause_after": go})
    warn = " | CHECK: no clean pause, re-hear this edge (edge_search.py)" if (gi is None or gi < 0.06 or go is None or go < 0.06 or wide_in or wide_out) else ""
    print(f"{p['name']:16s} {w0 + s:7.2f}-{w0 + e:7.2f} ({e - s:5.1f}s) pause before {gi} after {go} | {text[:60]} ... {text[-30:]}{warn}")
json.dump(cuts, open(out_path, "w"), indent=1)
print("wrote", out_path, "| total", round(sum(c["out"] - c["in"] for c in cuts), 1), "s of clips")
