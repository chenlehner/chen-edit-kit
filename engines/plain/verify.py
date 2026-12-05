"""Check finished Shorts from the plain template before anyone else watches them.

Built by Chen Lehner. Needs ffmpeg, whisper.cpp (whisper-cli) and Pillow. The safe-zone part
needs the safe-zone check set up once (run setup.sh in the kit's safe-zones folder;
see SAFE-ZONES.md there).
Usage: python3 verify.py <short-id> [<short-id> ...] [--kit PATH]
  For each renders/<short-id>.mp4 (made by build.py) it:
    - listens to the final again (a fresh transcript), prints what it heard, and compares it
      word by word with the captions and, if shorts/<short-id>.txt exists, with the words you
      meant to say (put them in that file as plain text)
    - measures loudness (target -14 LUFS) and true peak (should be -1 dBFS or lower)
    - runs the safe-zone check, which reads the words in the finished picture and always
      writes a sheet with the zones drawn on: work/safezone-<short-id>/safezone-sheet.png
    - searches the sound and the on-screen words for every line in never-say.txt. The
      on-screen words are read from the finished picture by the safe-zone check (this is the
      only way the words on a card are read), and from the headline, chips and captions in
      the spec as well. If the safe-zone check is not set up, only the spec is read, and the
      output says so.
    - makes a sheet of still frames: work/final-sheet-<short-id>.png
  Results are printed and saved to work/verify-out.txt. Exit code 1 if anything needs a look.
  --kit PATH: where the kit's top folder is. Without it the script uses
    $VIDEO_EDITING_BASE, then looks four levels up from this project folder (the kit's top
    folder, when the project sits in engines/herk-edit-kit/video-projects/).
  Whisper model: $WHISPER_MODEL, else ~/.whisper-models/ggml-large-v3-turbo.bin
It does not replace watching and listening: open both sheets, and play the file with sound.
"""
import argparse, difflib, json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
MODEL = os.environ.get("WHISPER_MODEL") or os.path.expanduser("~/.whisper-models/ggml-large-v3-turbo.bin")
NUMS = dict(zip("zero one two three four five six seven eight nine ten eleven twelve".split(), map(str, range(13))))

SOURCE_NAME = "the spec (headline, chips and captions)"


def final_path(d):
    return f"renders/{d}.mp4"


def missing_hint(d):
    return f"Run: python3 build.py {d}"


def script_path(d):
    return f"shorts/{d}.txt"


def caption_words(d):
    rp = f"work/{d}/report.json"
    if not os.path.exists(rp):
        return []
    return [w["text"] for w in json.load(open(rp)).get("words", [])]


def source_text(d):
    """The words the build puts on screen, read from the spec: headline, chips and captions.
    The words on a card are a picture, so only the safe-zone check's text reader sees them."""
    spec = json.load(open(f"shorts/{d}.json"))
    parts = list(spec.get("headline", [])) + [c.get("text", "") for c in spec.get("chips", [])]
    return " ".join(parts + caption_words(d))


def never_say():
    p = os.path.join(ROOT, "never-say.txt")
    if not os.path.exists(p):
        return []
    return [ln.strip().lower() for ln in open(p) if ln.strip() and not ln.strip().startswith("#")]


def hits(words, text):
    text = re.sub(r"\s+", " ", text.lower())
    return [w for w in words if re.search(r"(?<![a-z0-9])" + re.escape(w) + r"(?![a-z0-9])", text)]


def norm_words(text):
    """Words for comparing: lower case, no punctuation, small numbers written one way."""
    out = []
    for w in text.split():
        w = re.sub(r"[^a-z0-9']", "", w.lower().replace("\u2019", "'"))
        if w:
            out.append(NUMS.get(w, w))
    return out


def differences(heard, wanted):
    """Plain-language list of where the fresh transcript differs from the wanted words."""
    a, b = norm_words(wanted), norm_words(heard)
    out = []
    for op, i0, i1, j0, j1 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == "equal":
            continue
        before = " ".join(a[max(0, i0 - 2):i0])
        want, got = " ".join(a[i0:i1]) or "(nothing)", " ".join(b[j0:j1]) or "(nothing)"
        out.append(f'after "{before}": expected "{want}", heard "{got}"')
    return out


def safe_zone_tool(kit):
    """(python, safezone.py) for the safe-zone check, or (None, why it was not found)."""
    tried = []
    for k in [kit, os.environ.get("VIDEO_EDITING_BASE"),
              os.path.join(ROOT, "..", "..", "..", ".."),  # kit/engines/herk-edit-kit/video-projects/<short>
              os.path.join(ROOT, "..", "..")]:  # this template run in place inside the kit
        if not k:
            continue
        k = os.path.abspath(os.path.expanduser(k))
        script = os.path.join(k, "safe-zones", "safezone.py")
        py = os.path.join(k, "safe-zones", ".venv", "bin", "python")
        if os.path.exists(script):
            if os.path.exists(py):
                return (py, script), None
            return None, (f"the safe-zone check in {os.path.join(k, 'safe-zones')} is not set up yet. "
                          "Run setup.sh in that folder once (sh setup.sh).")
        tried.append(k)
    return None, ("the kit's top folder (the one with safe-zones/ in it) was not found (looked in: " + "; ".join(tried) + "). "
                  "Give its place with --kit PATH.")


def main(dirs, kit):
    from sheet import sheet
    os.chdir(ROOT)
    os.makedirs("work", exist_ok=True)
    ban = never_say()
    tool, why_not = safe_zone_tool(kit)
    log = open("work/verify-out.txt", "w")
    bad = False

    def say(msg):
        print(msg)
        log.write(msg + "\n")
    if not ban:
        say("NOTE: never-say.txt has no words in it, so nothing was searched for. Add the names that must stay private.\n")
    if not tool:
        say(f"NOTE: the safe-zone check did not run: {why_not}\n")
    for d in dirs:
        d = d.rstrip("/")
        f = final_path(d)
        if not os.path.exists(f):
            say(f"== {d}: {f} not found. {missing_hint(d)}\n")
            bad = True
            continue
        notes = []
        # 1. listen again
        subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-i", f, "-ar", "16000", "-ac", "1", "work/v.wav"], check=True)
        txt = subprocess.run(["whisper-cli", "-m", MODEL, "-f", "work/v.wav", "-np", "-nt"],
                             capture_output=True, text=True).stdout.strip().replace("\n", " ")
        if not txt:
            notes.append("no speech heard in the final")
        # 2. compare with the captions and with the intended words
        caps = " ".join(caption_words(d))
        cap_diff = differences(txt, caps) if caps else None
        sp = script_path(d)
        script_diff = differences(txt, open(sp).read()) if os.path.exists(sp) else None
        lines = []
        if cap_diff is None:
            lines.append(" captions: no caption words found to compare with")
        elif cap_diff:
            notes.append("the final does not match the captions word for word")
            lines.append(" captions: " + str(len(cap_diff)) + " difference(s) from what was heard\n   " + "\n   ".join(cap_diff))
        else:
            lines.append(" captions: match what was heard, word for word")
        if script_diff is None:
            lines.append(f" intended words: no {sp}, so the final was compared with the captions only. "
                         "Put the words you meant to say in that file to compare with them too.")
        elif script_diff:
            notes.append(f"the final does not match {sp} word for word (it may only be how the transcriber spells a word)")
            lines.append(f" intended words ({sp}): " + str(len(script_diff)) + " difference(s)\n   " + "\n   ".join(script_diff))
        else:
            lines.append(f" intended words ({sp}): match what was heard, word for word")
        # 3. loudness, true peak, size
        r = subprocess.run(["ffmpeg", "-nostdin", "-i", f, "-af", "ebur128=peak=true", "-f", "null", "-"],
                           capture_output=True, text=True).stderr
        t = r[r.rfind("Summary:"):]
        I = float(t.split("I:")[1].split("LUFS")[0])
        tp = float(t.split("Peak:")[1].split("dBFS")[0])
        size = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                               "-of", "csv=p=0", f], capture_output=True, text=True).stdout.strip().replace(",", "x")
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f],
                                   capture_output=True, text=True).stdout)
        if size != "1080x1920":
            notes.append(f"size is {size}, expected 1080x1920")
        if not -15.5 <= I <= -13.0:
            notes.append(f"loudness {I} LUFS is outside -15.5 to -13")
        if tp > -1.0:
            notes.append(f"true peak {tp} dBFS is above -1")
        # 4. safe zones, and the words in the finished picture
        seen, zone_lines = "", []
        if tool:
            tj = f"work/screen-text-{d}.json"
            if os.path.exists(tj):
                os.remove(tj)
            z = subprocess.run([*tool, f, "--out", f"work/safezone-{d}", "--text-out", tj], capture_output=True, text=True)
            zone_lines = [ln for ln in z.stdout.strip().splitlines() if ln.strip()]
            if z.returncode == 1:
                notes.append("words in the areas the phone apps cover (see the safe-zone lines and sheet)")
            elif z.returncode != 0:
                notes.append("the safe-zone check stopped with an error")
                zone_lines += [ln for ln in z.stderr.strip().splitlines()[-3:]]
            if os.path.exists(tj):
                by_frame = {}
                for it in json.load(open(tj))["text"]:
                    by_frame.setdefault(it["t"], []).append(it["text"])
                seen = " | ".join(" ".join(v) for v in by_frame.values())
                where = (f"the on-screen words were read from the finished picture ({len(by_frame)} frames with text) "
                         f"and from {SOURCE_NAME}")
            else:
                where = f"the on-screen words were read from {SOURCE_NAME} only, not from the picture, because the safe-zone check gave no text"
                notes.append("on-screen words were not read from the picture")
        else:
            where = f"the on-screen words were read from {SOURCE_NAME} only, not from the picture, because the safe-zone check did not run"
            notes.append("the safe-zone check did not run, and on-screen words were not read from the picture")
        # 5. never-say search
        ah = hits(ban, txt)
        sh = sorted(set(hits(ban, seen) + hits(ban, source_text(d))))
        if ah:
            notes.append("never-say words in the sound")
        if sh:
            notes.append("never-say words on screen")
        # 6. frame sheet
        ts = [0, 0.5] + list(range(3, int(dur), 3))
        sh_png = sheet(f, f"work/final-sheet-{d}.png", ts)
        bad = bad or bool(notes)
        say(f"== {d}  {size}  {dur:.2f}s  {I} LUFS  true peak {tp} dBFS\n"
            f" heard: {txt}\n" + "\n".join(lines) + "\n"
            f" never-say words heard: {ah or 'none'}\n"
            f" never-say words on screen: {sh or 'none'} ({where})\n"
            + ("".join(f" {ln.strip()}\n" for ln in zone_lines) if zone_lines else " safe zones: not checked\n")
            + f" frame sheet: {sh_png}\n"
            f" result: {'LOOK AT: ' + '; '.join(notes) if notes else 'clear'}\n")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        sys.exit(0)
    ap = argparse.ArgumentParser(add_help=False)
    ap.add_argument("shorts", nargs="+")
    ap.add_argument("--kit")
    a = ap.parse_args()
    main(a.shorts, a.kit)
