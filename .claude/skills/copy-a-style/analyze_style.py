"""Measure the look and pace of a video, so a style can be written from facts instead of guesses.

Part of the copy-a-style skill. Needs ffmpeg and ffprobe. Uses whisper.cpp (whisper-cli) for
words per second if it is installed, and the Mac's built-in text reader for where text sits if
the safe-zone check has been set up (safe-zones/setup.sh). Without them it still runs and says
what it skipped.

Usage:
  python3 analyze_style.py <video> [<output-folder>] [--profile organic|ads] [--scene 0.15]

The output folder is normally study/<style-name>/ in the kit's top folder, which git ignores, so
someone else's frames and words never end up in anything shared. Leave it out and the script uses
study/<the video's file name>/ there.

Writes into <output-folder>:
  analysis.json       every number below, in one file
  frame0.png          the very first frame, on its own (it is the thumbnail and the hook)
  contact-sheet.jpg   one frame per second, left to right, top to bottom
  frames/sNNN.jpg     the same frames at full size, NNN = the second it was taken at
  transcript.txt      the words with times (for timing only, never to reuse)

Whisper model: $WHISPER_MODEL, else ~/.whisper-models/ggml-large-v3-turbo.bin
The same video and settings always give the same numbers.
"""
import argparse, colorsys, glob, json, math, os, re, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
ZONES_FILE = os.path.join(KIT, "safe-zones", "zones.json")
VENV_PY = os.path.join(KIT, "safe-zones", ".venv", "bin", "python")
# The first frame at or after 0 s, 1 s, 2 s ... so frame sNNN really shows second NNN.
EVERY_SECOND = "select='isnan(prev_selected_t)+gte(t-prev_selected_t\\,0.999)'"
MODEL = os.environ.get("WHISPER_MODEL") or os.path.expanduser("~/.whisper-models/ggml-large-v3-turbo.bin")

# Used only when safe-zones/zones.json can't be found. Same numbers as that file (organic).
FALLBACK_ZONES = {
    "text": {"x0": 90, "x1": 990, "y0": 290, "y1": 1420},
    "right_rail": {"x0": 880, "y0": 700, "y1": 1420},
    "bands": {
        "headline": {"x0": 90, "x1": 990, "y0": 300, "y1": 560},
        "stage": {"x0": 145, "x1": 935, "y0": 560, "y1": 1240},
        "captions": {"x0": 200, "x1": 880, "y0": 1120, "y1": 1400},
    },
}


def can_read_text():
    try:
        import Vision  # noqa: F401
        return True
    except Exception:
        return False


# If the safe-zone check's own Python is set up, rerun under it so the Mac text reader is available.
if __name__ == "__main__" and not can_read_text() and os.path.exists(VENV_PY) \
        and os.path.realpath(sys.executable) != os.path.realpath(VENV_PY) and not os.environ.get("COPY_STYLE_NO_REEXEC"):
    os.environ["COPY_STYLE_NO_REEXEC"] = "1"
    os.execv(VENV_PY, [VENV_PY] + sys.argv)


def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def probe(path):
    r = run(["ffprobe", "-v", "error", "-show_entries",
             "stream=codec_type,width,height,r_frame_rate,avg_frame_rate:format=duration", "-of", "json", path])
    if r.returncode != 0:
        sys.exit(f"ffprobe could not read the video: {r.stderr.strip()}")
    d = json.loads(r.stdout)
    v = next((s for s in d["streams"] if s["codec_type"] == "video"), None)
    if not v:
        sys.exit("No picture in this file.")
    has_audio = any(s["codec_type"] == "audio" for s in d["streams"])
    num, den = (v.get("avg_frame_rate") or v["r_frame_rate"]).split("/")
    fps = float(num) / float(den) if float(den) else 0.0
    return {"width": int(v["width"]), "height": int(v["height"]), "fps": round(fps, 3),
            "length_s": round(float(d["format"]["duration"]), 3), "has_audio": has_audio}


def aspect_name(w, h):
    r = w / h
    for name, val in (("9:16", 9 / 16), ("4:5", 4 / 5), ("1:1", 1.0), ("16:9", 16 / 9), ("4:3", 4 / 3)):
        if abs(r - val) < 0.02:
            return name
    g = math.gcd(w, h)
    return f"{w // g}:{h // g}"


# ---------------------------------------------------------------- pictures

def grab_pictures(video, out, info):
    os.makedirs(os.path.join(out, "frames"), exist_ok=True)
    for f in glob.glob(os.path.join(out, "frames", "s*.jpg")):
        os.remove(f)
    run(["ffmpeg", "-v", "error", "-y", "-i", video, "-frames:v", "1", os.path.join(out, "frame0.png")])
    # one frame per second, at 0 s, 1 s, 2 s ...
    run(["ffmpeg", "-v", "error", "-y", "-i", video, "-vf", EVERY_SECOND, "-fps_mode", "vfr", "-q:v", "3",
         "-start_number", "0", os.path.join(out, "frames", "s%03d.jpg")])
    frames = sorted(glob.glob(os.path.join(out, "frames", "s*.jpg")))
    n = len(frames)
    portrait = info["height"] >= info["width"]
    cols = 8 if portrait else 5
    rows = max(1, math.ceil(n / cols))
    tw = 180 if portrait else 320
    th = round(tw * info["height"] / info["width"] / 2) * 2
    run(["ffmpeg", "-v", "error", "-y", "-framerate", "1", "-start_number", "0",
         "-i", os.path.join(out, "frames", "s%03d.jpg"),
         "-vf", f"scale={tw}:{th},tile={cols}x{rows}:padding=6:margin=6:color=gray",
         "-frames:v", "1", "-q:v", "3", os.path.join(out, "contact-sheet.jpg")])
    return frames, {"columns": cols, "rows": rows, "seconds_per_tile": 1,
                    "how_to_read": "Left to right, top to bottom. Tile number k (counting from 0) is second k."}


def raw_frames(video, w, h):
    """Every frame at fps, scaled to w x h, as a list of RGB byte strings."""
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-vf", f"{EVERY_SECOND},scale={w}:{h}:flags=area", "-fps_mode", "vfr",
                        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
    size = w * h * 3
    data = r.stdout
    return [data[i:i + size] for i in range(0, len(data) - size + 1, size)]


def hexc(rgb):
    return "#%02x%02x%02x" % tuple(int(round(c)) for c in rgb)


def dist(a, b):
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))


def palette(frames_rgb, keep=8):
    """Most-used colours. Pixels go into coarse buckets, each bucket's real average is kept,
    then buckets that look alike are merged."""
    buckets = {}
    total = 0
    for fr in frames_rgb:
        for i in range(0, len(fr), 3):
            r, g, b = fr[i], fr[i + 1], fr[i + 2]
            k = (r >> 5, g >> 5, b >> 5)
            e = buckets.get(k)
            if e is None:
                buckets[k] = [1, r, g, b]
            else:
                e[0] += 1; e[1] += r; e[2] += g; e[3] += b
            total += 1
    if not total:
        return []
    cols = sorted(([n, (sr / n, sg / n, sb / n)] for n, sr, sg, sb in buckets.values()), key=lambda c: -c[0])
    merged = []
    for n, rgb in cols:
        for m in merged:
            if dist(m[1], rgb) < 36:
                t = m[0] + n
                m[1] = tuple((m[1][j] * m[0] + rgb[j] * n) / t for j in range(3))
                m[0] = t
                break
        else:
            merged.append([n, rgb])
    merged.sort(key=lambda c: -c[0])
    out = []
    for n, rgb in merged[:keep]:
        h, l, s = colorsys.rgb_to_hls(*(c / 255 for c in rgb))
        out.append({"hex": hexc(rgb), "share": round(n / total, 4),
                    "lightness": round(l, 3), "saturation": round(s, 3)})
    return out


def luminance(hex_):
    r, g, b = (int(hex_[i:i + 2], 16) / 255 for i in (1, 3, 5))
    f = lambda c: c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


def contrast(a, b):
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return round((la + 0.05) / (lb + 0.05), 2)


def crop(fr, w, h, x0, y0, x1, y1):
    """Part of a raw RGB frame, as raw RGB bytes."""
    out = bytearray()
    for y in range(max(0, y0), min(h, y1)):
        out += fr[(y * w + max(0, x0)) * 3:(y * w + min(w, x1)) * 3]
    return bytes(out)


def zone_palettes(video, info, z):
    """Colours inside the headline and caption bands. Text colours show up here, where they
    are too small to count in the whole-frame palette."""
    w = 270
    h = max(2, round(w * info["height"] / info["width"] / 2) * 2)
    frames = raw_frames(video, w, h)
    sx, sy = w / 1080, h / 1920
    res = {}
    for name in ("headline", "captions"):
        bz = z["bands"][name]
        parts = [crop(fr, w, h, int(bz["x0"] * sx), int(bz["y0"] * sy), int(bz["x1"] * sx), int(bz["y1"] * sy)) for fr in frames]
        res[name] = palette(parts, keep=10)
    return res


def palette_roles(pal, zones):
    """First guesses only. Claude checks them against the frames."""
    if not pal:
        return {}
    bg = pal[0]["hex"]
    near_bg = lambda c: dist(*(tuple(int(x[i:i + 2], 16) for i in (1, 3, 5)) for x in (c, bg))) < 40
    head = [p for p in zones.get("headline", []) if p["share"] >= 0.01 and not near_bg(p["hex"])]
    pool = head or [p for p in pal[1:] if p["share"] >= 0.005]
    text = max(pool, key=lambda p: contrast(bg, p["hex"]))["hex"] if pool else ("#ffffff" if luminance(bg) < 0.4 else "#000000")
    def vivid(band, skip=()):
        c = [p for p in zones.get(band, []) if p["share"] >= 0.003 and p["saturation"] >= 0.4
             and 0.2 <= p["lightness"] <= 0.8 and p["hex"] != text and p["hex"] not in skip and not near_bg(p["hex"])]
        return max(c, key=lambda p: p["saturation"] * math.sqrt(p["share"]))["hex"] if c else None
    accent = vivid("headline")
    highlight = vivid("captions", skip=(accent,))
    return {"background": bg, "text": text,
            "accent": accent or highlight,
            "punch": highlight if accent else None,
            "caption_highlight": highlight,
            "text_on_background_contrast": contrast(bg, text),
            "note": "Guesses from pixel counts in the headline and caption bands. A colour on a person's skin, clothes or a screenshot is not a style colour. Check every one against the frames."}


# ---------------------------------------------------------------- cuts

def scene_scores(video):
    """How much each frame differs from the one before, 0 to 1 (ffmpeg's scene score)."""
    r = run(["ffmpeg", "-v", "error", "-i", video, "-an", "-vf", "select='gte(scene,0)',metadata=print:file=-", "-f", "null", "-"])
    pts = [float(x) for x in re.findall(r"pts_time:([0-9.]+)", r.stdout)]
    sc = [float(x) for x in re.findall(r"scene_score=([0-9.]+)", r.stdout)]
    return list(zip(pts, sc))


def peaks(scores, threshold, length):
    times = []
    for t, s in scores:
        if s >= threshold and 0.05 < t < length - 0.05:
            if times and t - times[-1] < 0.25:
                continue  # one change, counted once
            times.append(round(t, 2))
    return times


def cuts(video, threshold, length):
    scores = scene_scores(video)
    times = peaks(scores, threshold, length)
    hard = peaks(scores, 0.4, length)
    edges = [0.0] + times + [length]
    shots = [round(b - a, 2) for a, b in zip(edges, edges[1:])]
    s = sorted(shots)
    per10 = lambda n: round(n / length * 10, 2) if length else 0
    return {
        "scene_threshold": threshold,
        "cut_times_s": times,
        "cuts": len(times),
        "cuts_per_10s": per10(len(times)),
        "full_frame_cuts": len(hard),
        "full_frame_cut_times_s": hard,
        "full_frame_cuts_per_10s": per10(len(hard)),
        "shot_lengths_s": shots,
        "shot_length_median_s": s[len(s) // 2] if s else None,
        "shortest_shot_s": s[0] if s else None,
        "longest_shot_s": s[-1] if s else None,
        "first_cut_s": times[0] if times else None,
        "note": "cuts = every clear picture change, including a card or window swapping while the rest of the frame stays (score >= scene_threshold). full_frame_cuts = only changes of most of the frame (score >= 0.4). Fast animation can count as a cut and a slow dissolve can be missed. Check against the contact sheet.",
    }


# ---------------------------------------------------------------- sound and words

def silences(video, length):
    r = run(["ffmpeg", "-v", "info", "-i", video, "-vn", "-af", "silencedetect=noise=-35dB:d=0.4", "-f", "null", "-"])
    starts = [float(x) for x in re.findall(r"silence_start: (-?[0-9.]+)", r.stderr)]
    ends = [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", r.stderr)]
    runs = []
    for i, st in enumerate(starts):
        en = ends[i] if i < len(ends) else length
        runs.append({"from_s": round(max(st, 0), 2), "to_s": round(en, 2), "length_s": round(en - max(st, 0), 2)})
    return runs


def ts_ms(s):
    h, m, rest = s.split(":")
    sec, ms = rest.split(",")
    return (int(h) * 3600 + int(m) * 60 + int(sec)) * 1000 + int(ms)


def transcribe(video, out, tmp):
    if not shutil.which("whisper-cli"):
        return None, "whisper-cli is not installed"
    if not os.path.exists(MODEL):
        return None, f"no whisper model at {MODEL} (set WHISPER_MODEL)"
    wav = os.path.join(tmp, "voice.wav")
    run(["ffmpeg", "-v", "error", "-y", "-i", video, "-vn", "-ac", "1", "-ar", "16000", wav])
    base = os.path.join(tmp, "words")
    r = run(["whisper-cli", "-m", MODEL, "-f", wav, "-l", "auto", "-ml", "1", "-sow", "-oj", "-of", base, "-np"])
    if not os.path.exists(base + ".json"):
        return None, "whisper-cli ran but wrote no transcript: " + (r.stderr.strip().splitlines() or ["no message"])[-1]
    with open(base + ".json", encoding="utf-8", errors="replace") as f:
        d = json.load(f)
    words = []
    for seg in d.get("transcription", []):
        t = seg.get("text", "").strip()
        if not re.search(r"[A-Za-z0-9À-￿]", t):
            continue
        off = seg.get("offsets") or {}
        a = off.get("from", ts_ms(seg["timestamps"]["from"])) / 1000
        b = off.get("to", ts_ms(seg["timestamps"]["to"])) / 1000
        words.append({"w": t, "from_s": round(a, 2), "to_s": round(b, 2)})
    with open(os.path.join(out, "transcript.txt"), "w") as f:
        f.write("# For timing only. Never reuse these words.\n")
        for w in words:
            f.write(f"{w['from_s']:7.2f}  {w['w']}\n")
    return words, None


def speech_stats(words, sil, length):
    res = {"dead_air": sil, "dead_air_total_s": round(sum(s["length_s"] for s in sil), 2),
           "longest_dead_air_s": max((s["length_s"] for s in sil), default=0),
           "sound_starts_at_s": 0.0}
    if sil and sil[0]["from_s"] <= 0.05:
        res["sound_starts_at_s"] = sil[0]["to_s"]
    if words:
        first, last = words[0]["from_s"], words[-1]["to_s"]
        talk = max(last - first, 0.01)
        quiet_inside = sum(max(0, min(s["to_s"], last) - max(s["from_s"], first)) for s in sil)
        res.update({
            "words": len(words),
            "first_word_at_s": first,
            "last_word_ends_s": last,
            "words_per_second_whole_video": round(len(words) / length, 2),
            "words_per_second_while_talking": round(len(words) / max(talk - quiet_inside, 0.01), 2),
            "words_per_minute_while_talking": round(60 * len(words) / max(talk - quiet_inside, 0.01)),
            "gaps_between_words_over_0_5s": [{"after_word": i + 1, "from_s": a["to_s"], "to_s": b["from_s"]}
                                             for i, (a, b) in enumerate(zip(words, words[1:])) if b["from_s"] - a["to_s"] > 0.5],
        })
    return res


# ---------------------------------------------------------------- where text sits

def load_zones(profile):
    try:
        with open(ZONES_FILE) as f:
            z = json.load(f)["profiles"][profile]
        return z, "safe-zones/zones.json (" + profile + ")"
    except Exception:
        return FALLBACK_ZONES, "built-in copy of the organic safe zones (zones.json not found)"


def read_text_boxes(img, W, H):
    import Vision
    from Foundation import NSURL
    req = Vision.VNRecognizeTextRequest.alloc().init()
    req.setRecognitionLevel_(Vision.VNRequestTextRecognitionLevelAccurate)
    req.setUsesLanguageCorrection_(False)
    req.setMinimumTextHeight_(0.008)
    h = Vision.VNImageRequestHandler.alloc().initWithURL_options_(NSURL.fileURLWithPath_(img), None)
    h.performRequests_error_([req], None)
    out = []
    for obs in (req.results() or []):
        c = obs.topCandidates_(1)
        if not c or c[0].confidence() < 0.4:
            continue
        b = obs.boundingBox()
        out.append({"text": str(c[0].string()),
                    "x0": b.origin.x * W, "x1": (b.origin.x + b.size.width) * W,
                    "y0": (1 - b.origin.y - b.size.height) * H, "y1": (1 - b.origin.y) * H})
    return out


def zone_of(box, z, W, H):
    """Which band a text line's centre falls in, on a 1080x1920 frame."""
    cy = (box["y0"] + box["y1"]) / 2
    b = z["bands"]
    t = z["text"]
    if cy < t["y0"]:
        return "top band (no-go)"
    if cy > t["y1"]:
        return "bottom band (no-go)"
    if b["headline"]["y0"] <= cy < b["headline"]["y1"]:
        return "headline"
    if b["captions"]["y0"] <= cy <= b["captions"]["y1"]:
        return "captions"
    if b["stage"]["y0"] <= cy < b["stage"]["y1"]:
        return "stage"
    return "between bands"


def outside_safe(box, z):
    t = z["text"]
    if box["x0"] < t["x0"] - 4 or box["x1"] > t["x1"] + 4 or box["y0"] < t["y0"] - 4 or box["y1"] > t["y1"] + 4:
        return True
    rr = z.get("right_rail")
    if rr and box["x1"] > rr["x0"] + 4 and box["y1"] > rr["y0"] and box["y0"] < rr["y1"]:
        return True
    return False


def text_by_ocr(frames, info, z):
    W, H = 1080, 1920
    sx, sy = W / info["width"], H / info["height"]
    per_zone, lines_out, frame0 = {}, [], []
    frames_with_text = 0
    all_boxes = []
    for f in frames:
        sec = int(os.path.basename(f)[1:4])
        boxes = read_text_boxes(f, info["width"], info["height"])
        if boxes:
            frames_with_text += 1
        seen = set()
        for bx in boxes:
            bx = {"text": bx["text"], "x0": bx["x0"] * sx, "x1": bx["x1"] * sx, "y0": bx["y0"] * sy, "y1": bx["y1"] * sy}
            zn = zone_of(bx, z, W, H)
            e = per_zone.setdefault(zn, {"lines": 0, "seconds_with_text": 0, "sizes": {}})
            e["lines"] += 1
            hgt = bx["y1"] - bx["y0"]
            g = e["sizes"].setdefault(int(round(hgt / 8.0)), {"h": [], "cy": [], "cx": [], "words": [], "letters": 0, "upper": 0, "secs": set()})
            g["h"].append(hgt)
            g["cy"].append((bx["y0"] + bx["y1"]) / 2)
            g["cx"].append((bx["x0"] + bx["x1"]) / 2)
            g["words"].append(len(bx["text"].split()))
            g["letters"] += sum(ch.isalpha() for ch in bx["text"])
            g["upper"] += sum(ch.isupper() for ch in bx["text"])
            g["secs"].add(sec)
            if zn not in seen:
                e["seconds_with_text"] += 1
                seen.add(zn)
            if sec == 0:
                frame0.append({"text": bx["text"], "zone": zn, "y": round(bx["y0"]), "height_px": round(bx["y1"] - bx["y0"])})
            if outside_safe(bx, z):
                lines_out.append({"second": sec, "text": bx["text"][:40], "box": [round(bx["x0"]), round(bx["y0"]), round(bx["x1"]), round(bx["y1"])], "zone": zn})
            all_boxes.append((sec, zn))
    med = lambda v: sorted(v)[len(v) // 2] if v else None
    zones = {}
    for zn, e in per_zone.items():
        # Lines of about the same height are one kind of text (a caption, a headline, a small label).
        merged = []
        for key in sorted(e["sizes"]):
            g = e["sizes"][key]
            if merged and key - merged[-1][0] <= 1:
                m = merged[-1][1]
                for f in ("h", "cy", "cx", "words"):
                    m[f] += g[f]
                m["letters"] += g["letters"]; m["upper"] += g["upper"]; m["secs"] |= g["secs"]
                merged[-1][0] = key
            else:
                merged.append([key, {f: list(g[f]) for f in ("h", "cy", "cx", "words")} | {"letters": g["letters"], "upper": g["upper"], "secs": set(g["secs"])}])
        kinds = []
        for _, g in merged:
            kinds.append({"line_height_px": round(med(g["h"])), "lines": len(g["h"]), "seconds_seen": len(g["secs"]),
                          "centre_y_px": round(med(g["cy"])), "centre_x_px": round(med(g["cx"])),
                          "words_per_line": med(g["words"]),
                          "share_uppercase_letters": round(g["upper"] / g["letters"], 2) if g["letters"] else None})
        kinds.sort(key=lambda k: (-k["seconds_seen"], -k["line_height_px"]))
        zones[zn] = {"lines": e["lines"], "seconds_with_text": e["seconds_with_text"], "kinds_of_text": kinds[:4]}
    return {"method": "Mac text reader on one frame per second, mapped to a 1080x1920 frame",
            "seconds_with_any_text": frames_with_text, "seconds_checked": len(frames),
            "by_zone": zones, "frame0_text": frame0,
            "text_outside_safe_area": lines_out,
            "text_outside_safe_area_count": len(lines_out)}


def text_by_edges(video, info, z):
    """No text reader: count sharp light/dark edges per zone. Text makes lots of them. A rough guess."""
    w, h = 135, 240
    frames = raw_frames(video, w, h)
    sx, sy = 1080 / w, 1920 / h
    bands = dict(z["bands"])
    bands["top band (no-go)"] = {"x0": 0, "x1": 1080, "y0": 0, "y1": z["text"]["y0"]}
    bands["bottom band (no-go)"] = {"x0": 0, "x1": 1080, "y0": z["text"]["y1"], "y1": 1920}
    score = {k: 0 for k in bands}
    area = {k: max(1, ((v["x1"] - v["x0"]) / sx) * ((v["y1"] - v["y0"]) / sy)) for k, v in bands.items()}
    for fr in frames:
        g = [0.299 * fr[i] + 0.587 * fr[i + 1] + 0.114 * fr[i + 2] for i in range(0, len(fr), 3)]
        for y in range(h):
            for x in range(1, w):
                if abs(g[y * w + x] - g[y * w + x - 1]) > 70:
                    X, Y = x * sx, y * sy
                    for k, v in bands.items():
                        if v["x0"] <= X < v["x1"] and v["y0"] <= Y < v["y1"]:
                            score[k] += 1
    n = max(1, len(frames))
    dens = {k: round(score[k] / area[k] / n, 4) for k in bands}
    return {"method": "edge count guess (no text reader; run safe-zones/setup.sh for real text reading)",
            "sharp_edge_density_by_zone": dens,
            "busiest_zone": max(dens, key=dens.get) if dens else None,
            "note": "High density means text or busy detail. Look at the frames to tell which."}


# ---------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("out", nargs="?", default=None,
                    help="where to write (default: study/<video name>/ in the kit's top folder)")
    ap.add_argument("--profile", default="organic", choices=["organic", "ads"])
    ap.add_argument("--scene", type=float, default=0.15, help="picture-change threshold, 0 to 1 (default 0.15)")
    a = ap.parse_args()
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        sys.exit("Needs ffmpeg and ffprobe. On a Mac: brew install ffmpeg")
    video = os.path.abspath(a.video)
    if a.out:
        out = os.path.abspath(a.out)
    else:
        stem = re.sub(r"[^a-z0-9]+", "-", os.path.splitext(os.path.basename(video))[0].lower()).strip("-") or "video"
        out = os.path.join(KIT, "study", stem)
    os.makedirs(out, exist_ok=True)
    info = probe(video)
    L = info["length_s"]
    skipped = []
    res = {"video": {"file": os.path.basename(video), **info, "aspect": aspect_name(info["width"], info["height"])}}

    frames, sheet = grab_pictures(video, out, info)
    res["files"] = {"frame0": "frame0.png", "contact_sheet": "contact-sheet.jpg", "contact_sheet_layout": sheet,
                    "frames": "frames/sNNN.jpg (NNN = second)", "frame_count": len(frames)}

    res["pacing"] = cuts(video, a.scene, L)

    pw, ph = 54, max(2, round(54 * info["height"] / info["width"] / 2) * 2)
    rgb = raw_frames(video, pw, ph)
    pal_all = palette(rgb, keep=10)
    first = subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-frames:v", "1", "-vf", f"scale={pw}:{ph}:flags=area",
                            "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    z, zsrc = load_zones(a.profile)
    zp = zone_palettes(video, info, z)
    res["palette"] = {"whole_video": pal_all, "frame0": palette([first], keep=6),
                      "headline_band": zp["headline"], "caption_band": zp["captions"],
                      "roles_guess": palette_roles(pal_all, zp)}

    if info["has_audio"]:
        sil = silences(video, L)
        with tempfile.TemporaryDirectory() as tmp:
            words, why = transcribe(video, out, tmp)
        if why:
            skipped.append("words per second: " + why)
        res["speech"] = speech_stats(words or [], sil, L)
        if words:
            res["files"]["transcript"] = "transcript.txt"
    else:
        skipped.append("sound: the video has no sound track")

    portrait916 = res["video"]["aspect"] == "9:16"
    if not portrait916:
        skipped.append("safe zones: they are drawn for 9:16 video; positions below are scaled to 1080x1920 and only rough")
    if can_read_text():
        res["text"] = text_by_ocr(frames, info, z)
    else:
        skipped.append("text reading: the Mac text reader isn't set up (run sh setup.sh in safe-zones), so text position is an edge-count guess")
        res["text"] = text_by_edges(video, info, z)
    res["text"]["safe_zones"] = zsrc

    res["skipped"] = skipped
    with open(os.path.join(out, "analysis.json"), "w") as f:
        json.dump(res, f, indent=2)
    p = res["pacing"]; s = res.get("speech", {})
    print(f"Wrote {os.path.join(out, 'analysis.json')}")
    print(f"  {L:.1f} s, {info['width']}x{info['height']} ({res['video']['aspect']}), {info['fps']} fps")
    print(f"  {p['cuts']} cuts, {p['cuts_per_10s']} per 10 s")
    if "words" in s:
        print(f"  {s['words']} words, {s['words_per_second_while_talking']} per second while talking, first word at {s['first_word_at_s']} s")
    if s:
        print(f"  dead air {s['dead_air_total_s']} s in total")
    print("  palette: " + ", ".join(c["hex"] for c in pal_all[:6]))
    for k in skipped:
        print("  skipped " + k)


if __name__ == "__main__":
    main()
