"""Word-by-word timings for a Short's voice, so captions and visuals can follow the speech.

Built by Chen Lehner. Needs ffmpeg and whisper.cpp (whisper-cli); nothing else to install.
Usage: python3 words.py <short-id> [<short-id> ...]
  Reads <short-id>/assets/voice.wav (made by cut.py).
  Writes <short-id>/assets/words.js (read by the page through shared/lib.js) and
  work/<short-id>/words.json, prints the words, and sets the length (data-duration) on the
  root and camera elements of <short-id>/index.html to match the voice.
  Whisper model: $WHISPER_MODEL, else ~/.whisper-models/ggml-large-v3-turbo.bin

How it works: one pass gives the text with normal punctuation. A second pass gives the moment
each word ends (whisper.cpp's "dtw" timing). Each word's start is then moved to where the sound
really begins, so a word after a pause does not start early. If the second pass gives no
timings on your whisper.cpp version, the script says so and uses the rougher built-in ones.
"""
import array, difflib, json, math, os, re, subprocess, sys, wave

ROOT = os.path.dirname(os.path.abspath(__file__))
MODEL = os.environ.get("WHISPER_MODEL") or os.path.expanduser("~/.whisper-models/ggml-large-v3-turbo.bin")
FPS = 30


def norm(s):
    return re.sub(r"[^a-z0-9']", "", s.lower())


def dtw_preset():
    """whisper.cpp wants the model family by name, e.g. ggml-large-v3-turbo.bin -> large.v3.turbo"""
    if os.environ.get("WHISPER_DTW"):
        return os.environ["WHISPER_DTW"]
    name = os.path.basename(MODEL)
    name = re.sub(r"^ggml-|\.bin$", "", name)
    name = re.sub(r"-q\d.*$", "", name)
    return name.replace("-", ".")


def quiet_runs(wav, min_len=0.12):
    """Stretches of near-silence in the voice, as (start, end) seconds."""
    w = wave.open(wav)
    sr = w.getframerate()
    a = array.array("h", w.readframes(w.getnframes()))
    hop = sr // 100
    db = []
    for i in range(0, len(a) - hop, hop):
        s = sum(v * v for v in a[i:i + hop]) / hop
        db.append(10 * math.log10(s + 1))
    if not db:
        return []
    floor = max(db) - 38
    runs, st = [], None
    for i, v in enumerate(db + [1e9]):
        if v < floor and st is None:
            st = i
        elif v >= floor and st is not None:
            if (i - st) / 100 >= min_len:
                runs.append((st / 100, i / 100))
            st = None
    return runs


def timed_words(wav, base):
    """[(text, start, end)] from whisper.cpp. Returns (words, how)."""
    subprocess.run(["whisper-cli", "-m", MODEL, "-f", wav, "-dtw", dtw_preset(), "-nfa", "-ojf",
                    "-of", base + "_dtw", "-np"], capture_output=True)
    words = []
    try:
        segs = json.load(open(base + "_dtw.json"))["transcription"]
    except Exception:
        segs = []
    for s in segs:
        for tk in s.get("tokens", []):
            tx = tk["text"]
            if tx.startswith("[_") or not tx.strip():
                continue
            end = tk.get("t_dtw", -1) / 100
            if tx.startswith(" ") or not words:
                words.append([tx.strip(), end])
            else:
                words[-1][0] += tx
                if re.search(r"[A-Za-z0-9]", tx):
                    words[-1][1] = end
    if words and all(e > 0 for _, e in words[1:]):
        quiet = quiet_runs(wav)
        out, prev = [], 0.0
        for tx, end in words:
            end = max(end, prev + 0.04)
            start = prev
            for q0, q1 in quiet:  # start after the last pause that sits between the two words
                if q0 >= prev - 0.05 and q1 < end - 0.03:
                    start = max(start, q1 - 0.02)
            out.append((tx, round(start, 3), round(end, 3)))
            prev = end
        return out, "dtw"
    # fallback: whisper.cpp's built-in word offsets (can run 0.2-0.4 s early after a pause)
    subprocess.run(["whisper-cli", "-m", MODEL, "-f", wav, "-ml", "1", "-sow", "-oj", "-of", base + "_ml", "-np"],
                   capture_output=True)
    out = []
    for x in json.load(open(base + "_ml.json"))["transcription"]:
        if x["text"].strip():
            out.append((x["text"].strip(), x["offsets"]["from"] / 1000, x["offsets"]["to"] / 1000))
    return out, "built-in"


def main(sid):
    os.chdir(ROOT)
    voice = f"{sid}/assets/voice.wav"
    if not os.path.exists(voice):
        raise SystemExit(f"{voice} not found. Run: python3 cut.py {sid}")
    if not os.path.exists(MODEL):
        raise SystemExit(f"Whisper model not found at {MODEL}. Set WHISPER_MODEL or download the model (see the README).")
    os.makedirs(f"work/{sid}", exist_ok=True)
    wav = f"work/{sid}/v16.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", voice, "-ac", "1", "-ar", "16000", wav], check=True)
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", voice],
                               capture_output=True, text=True).stdout)
    timed, how = timed_words(wav, wav[:-4])
    if how != "dtw":
        print("NOTE: this whisper.cpp gave no dtw timings, so the rougher built-in word times were used. "
              "Check the caption timing by eye.")
    # the text as people read it (capitals, full stops), from a plain pass
    plain = subprocess.run(["whisper-cli", "-m", MODEL, "-f", wav, "-np", "-nt"],
                           capture_output=True, text=True).stdout.split()
    a, b = [norm(x) for x in plain], [norm(t[0]) for t in timed]
    words = []
    for op, i0, i1, j0, j1 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == "delete" or i1 == i0:
            continue  # words with no timing are left out; timed-only words are dropped too
        if j1 == j0:
            continue
        if i1 - i0 == j1 - j0:
            for k in range(i1 - i0):
                words.append({"t": plain[i0 + k], "s": timed[j0 + k][1], "e": timed[j0 + k][2]})
        else:  # the two passes heard a different number of words here: share the time evenly
            s, e, n = timed[j0][1], timed[j1 - 1][2], i1 - i0
            for k in range(n):
                words.append({"t": plain[i0 + k], "s": round(s + (e - s) * k / n, 3), "e": round(s + (e - s) * (k + 1) / n, 3)})
    if not words:
        words = [{"t": t, "s": s, "e": e} for t, s, e in timed]
    data = {"dur": dur, "words": words}
    open(f"{sid}/assets/words.js", "w").write("window.WORDS=" + json.dumps(data) + ";")
    json.dump(data, open(f"work/{sid}/words.json", "w"), indent=1)
    # keep the page's length in step with the voice
    page = f"{sid}/index.html"
    d = f"{math.floor(dur * FPS) / FPS:.3f}"
    if os.path.exists(page):
        html = open(page).read()
        fixed = re.sub(r"<[^>]*\bid=\"(?:root|cam)\"[^>]*>",
                       lambda mm: re.sub(r'data-duration="[^"]*"', f'data-duration="{d}"', mm.group(0)), html)
        if fixed != html:
            open(page, "w").write(fixed)
    print(f"== {sid}  {dur:.2f}s  ({how} timings, page length set to {d})\n" + " ".join(w["t"] for w in words))


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        sys.exit(0)
    for s in sys.argv[1:]:
        main(s)
