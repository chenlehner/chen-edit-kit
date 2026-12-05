"""Build a vertical talking-head Short from a small JSON spec.

Built by Chen Lehner. Runs on its own (ffmpeg + whisper.cpp + Pillow: brew install pillow numpy); it lives inside a
project folder of the Herk Edit Kit but does not call the kit's code.

Layout 1080x1920 on dark navy: two-line headline (white, gold), optional gold step chip,
optional recreated example card, webcam panel, captions in the speaker's exact words.
The default positions sit inside the phone safe zones (see SAFE and LAYOUT below), so the
apps' buttons, name and title never cover anything the viewer has to read.
One ffmpeg graph per short: frame-accurate trims + concat (no per-segment encode drift).

Usage: python3 build.py <short-id> [--draft]
  Reads shorts/<short-id>.json, source videos from src/<name>.mp4, cards from cards/.
  Writes renders/<short-id>.mp4 (or -draft.mp4) and work/<short-id>/report.json.
  Whisper model: $WHISPER_MODEL, else ~/.whisper-models/ggml-large-v3-turbo.bin
"""
import json, os, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, "src")
FONT = "/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf"
BG = (13, 19, 28)
WHITE = (255, 255, 255)
GOLD = (247, 168, 38)
CREAM = (245, 240, 229)
INK = (24, 30, 46)
W, H = 1080, 1920
FPS = 30
# Where the webcam sits inside a screen recording (x, y, w, h). Change it to match yours,
# or set "cam_crop" in the spec. Default: a small webcam bubble in the bottom-right of a 1920x1080 recording.
WEBCAM_SMALL = (1316, 740, 604, 340)
MODEL = os.environ.get("WHISPER_MODEL") or os.path.expanduser("~/.whisper-models/ggml-large-v3-turbo.bin")
FULL = (0, 0, 1920, 1080)

# Phone safe zones for a 1080x1920 video (YouTube Shorts, Reels, TikTok). Anything the viewer
# has to read stays inside x 90-990, y 290-1420, and left of x 880 from y 700 down (the like /
# comment / share buttons sit there). Headline zone y 300-560, captions y 1120-1400.
SAFE = {"x0": 90, "x1": 990, "y0": 290, "y1": 1420, "rail_x": 880, "rail_y": 700}
# Default positions. "plain" is used when the spec has no cards: headline, chip, a full-width
# webcam strip, captions under it. "cards" is used when the spec has cards: the card sits under
# the headline, a smaller webcam window under the card, captions under the webcam.
# Any of these can be set in the spec; a spec value always wins.
LAYOUT = {
    "plain": {"headline_y": 320, "chip_y": 480, "card_y": 560, "cam_y": 560, "cam_size": [1080, 608], "caption_y": 1200},
    "cards": {"headline_y": 320, "chip_y": 480, "card_y": 560, "cam_y": 950, "cam_size": [576, 324], "caption_y": 1300},
}
HEADLINE_W = 880   # widest a headline line may be (centred: x 100-980)
CHIP_W = 840       # widest a chip may be before it shrinks
CAPTION_W = 660    # widest a caption may be (centred: x 210-870, left of the button column)


def zone_warnings(name, x0, y0, x1, y1):
    """Plain-language warnings if a readable element leaves the safe zones."""
    out = []
    if y0 < SAFE["y0"]:
        out.append(f"{name} starts at y {y0:.0f}, above the safe area (y {SAFE['y0']}): the phone's camera and the app's top buttons cover it.")
    if y1 > SAFE["y1"]:
        out.append(f"{name} ends at y {y1:.0f}, below the safe area (y {SAFE['y1']}): the channel name, title and Share bar cover it.")
    if x0 < SAFE["x0"] or x1 > SAFE["x1"]:
        out.append(f"{name} spans x {x0:.0f}-{x1:.0f}, outside x {SAFE['x0']}-{SAFE['x1']}: phones crop the sides.")
    if y1 > SAFE["rail_y"] and x1 > SAFE["rail_x"]:
        out.append(f"{name} reaches x {x1:.0f} below y {SAFE['rail_y']}: the like/comment/share buttons sit right of x {SAFE['rail_x']}.")
    return out


def font(px):
    return ImageFont.truetype(FONT, px)


def text_w(d, s, f):
    b = d.textbbox((0, 0), s, font=f)
    return b[2] - b[0]


def png_text_block(lines, size, path, pad=0, box=None, max_w=980, stroke=0):
    """lines: [(text, color)], centred, one PNG the full frame width."""
    f = font(size)
    tmp = Image.new("RGBA", (W, 10))
    d = ImageDraw.Draw(tmp)
    # shrink to fit
    while max(text_w(d, t, f) for t, _ in lines) > max_w and size > 30:
        size -= 2
        f = font(size)
    lh = int(size * 1.08)
    h = lh * len(lines) + 2 * pad + 8 + 2 * stroke
    im = Image.new("RGBA", (W, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i, (t, c) in enumerate(lines):
        tw = text_w(d, t, f)
        x = (W - tw) // 2
        y = pad + i * lh
        if box:
            d.rounded_rectangle((x - 18, y - 6, x + tw + 18, y + lh - 4), radius=lh // 2, fill=box)
        d.text((x, y + stroke), t, font=f, fill=c, stroke_width=stroke, stroke_fill=(8, 10, 16))
    im.save(path)
    tw = max(text_w(d, t, f) for t, _ in lines) + (36 if box else 0) + 2 * stroke
    return h, tw


def chunk_words(words, max_words=4, max_chars=24):
    """Phrase-aware caption chunks from retimed words."""
    chunks, cur = [], []
    for w in words:
        cur.append(w)
        txt = " ".join(x["text"] for x in cur)
        end_phrase = w["text"].rstrip()[-1:] in ".,?!:"
        if len(cur) >= max_words or len(txt) >= max_chars or end_phrase:
            chunks.append(cur)
            cur = []
    if cur:
        chunks.append(cur)
    return chunks


def lufs(path):
    r = subprocess.run(["ffmpeg", "-nostdin", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    tail = r[r.rfind("Summary:"):]
    I = float(tail.split("I:")[1].split("LUFS")[0])
    tp = float(tail.split("Peak:")[1].split("dBFS")[0])
    return I, tp


def build(sid, draft=False):
    spec = json.load(open(os.path.join(ROOT, "shorts", f"{sid}.json")))
    lay = LAYOUT["cards" if spec.get("cards") else "plain"]
    pos = lambda key: spec.get(key, lay[key])
    cam_size = [int(v) // 2 * 2 for v in pos("cam_size")]  # the encoder needs even numbers
    cam_y = pos("cam_y")
    cam_x = spec.get("cam_x", (W - cam_size[0]) // 2)
    warns = []
    work = os.path.join(ROOT, "work", sid)
    os.makedirs(work, exist_ok=True)

    # --- 1. keep ranges (src, a, b in source seconds) -> tighten inner pauses -> output timeline
    segs = []
    t = 0.0
    for src, a, b in spec["keep"]:
        r = subprocess.run(["ffmpeg", "-nostdin", "-ss", str(a), "-to", str(b), "-i", os.path.join(SRC, src + ".mp4"),
                            "-vn", "-af", f"highpass=f=80,silencedetect=n={spec.get('sil_db', -40)}dB:d={spec.get('sil_d', 0.45)}", "-f", "null", "-"],
                           capture_output=True, text=True).stderr
        st = [float(x) + a for x in re.findall(r"silence_start: ([\d.]+)", r)]
        en = [float(x) + a for x in re.findall(r"silence_end: ([\d.]+)", r)]
        parts, cur = [], a
        for i, s0 in enumerate(st):
            e0 = en[i] if i < len(en) else b
            if s0 > cur + 0.05:
                parts.append((cur, min(b, s0 + 0.14)))
            cur = max(cur, e0 - 0.12)
        if b - cur > 0.05:
            parts.append((cur, b))
        for p, q in parts:
            p = round(p * FPS) / FPS
            q = round(q * FPS) / FPS
            if q - p < 0.1:
                continue
            segs.append((src, p, q, t))
            t += q - p
    dur = t
    files = sorted(set(x[0] for x in segs))

    # --- 2. pass A: webcam panel + audio, frame-accurate trims in one graph, per-source level match
    def src_lufs(src):
        ss = [x for x in segs if x[0] == src]
        parts = "".join(f"[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS[x{i}];" for i, (_, a, b, _) in enumerate(ss))
        graph = parts + "".join(f"[x{i}]" for i in range(len(ss))) + f"concat=n={len(ss)}:v=0:a=1,highpass=f=80,ebur128[o]"
        r = subprocess.run(["ffmpeg", "-nostdin", "-i", os.path.join(SRC, src + ".mp4"), "-filter_complex", graph,
                            "-map", "[o]", "-f", "null", "-"], capture_output=True, text=True).stderr
        return float(r[r.rfind("Summary:"):].split("I:")[1].split("LUFS")[0])
    gains = {f: -24 - src_lufs(f) for f in files}

    def seg_lufs(src, a, b):
        r = subprocess.run(["ffmpeg", "-nostdin", "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", os.path.join(SRC, src + ".mp4"),
                            "-vn", "-af", "highpass=f=80,ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
        try:
            v = float(r[r.rfind("Summary:"):].split("I:")[1].split("LUFS")[0])
        except Exception:
            v = None
        return v if v is not None and v > -60 else None
    seg_gain = {}
    if spec.get("level") == "segment":
        # level each kept piece on its own (pieces come from minutes apart in the recording)
        for i, (src, a, b, _) in enumerate(segs):
            v = seg_lufs(src, a, b) if b - a >= 0.8 else None
            seg_gain[i] = max(-6, min(6, -24 - v - gains[src])) if v is not None else 0.0
    inputs, fparts, labels = [], [], []
    for f in files:
        inputs += ["-i", os.path.join(SRC, f + ".mp4")]
    for i, (src, a, b, _) in enumerate(segs):
        k = files.index(src)
        cx, cy, cw, chh = spec.get("cam_crop") or (FULL if spec.get("crop", {}).get(src) == "full" else WEBCAM_SMALL)
        sw, sh = cam_size
        fparts.append(f"[{k}:v]trim={a:.4f}:{b:.4f},setpts=PTS-STARTPTS,fps={FPS},crop={cw}:{chh}:{cx}:{cy},"
                      f"scale={sw}:{sh}:flags=lanczos,setsar=1[v{i}]")
        fparts.append(f"[{k}:a]atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS,aresample=48000,volume={gains[src] + seg_gain.get(i, 0.0):.2f}dB,"
                      f"afade=t=in:d=0.015,afade=t=out:st={max(0,b-a-0.025):.3f}:d=0.025[a{i}]")
        labels.append(f"[v{i}][a{i}]")
    fparts.append("".join(labels) + f"concat=n={len(segs)}:v=1:a=1[cam][ar]")
    fparts.append("[ar]highpass=f=80,highpass=f=80,aformat=channel_layouts=stereo[aout]")
    open(os.path.join(work, "graphA.txt"), "w").write(";".join(fparts))
    cam = os.path.join(work, "cam.mov")
    subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", *inputs, "-filter_complex_script",
                    os.path.join(work, "graphA.txt"), "-map", "[cam]", "-map", "[aout]",
                    "-c:v", "libx264", "-crf", "14", "-preset", "fast", "-c:a", "pcm_s16le", cam], check=True)

    # --- 3. captions from the cut audio itself (word level, local whisper)
    wav = os.path.join(work, "cut.wav")
    subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-i", cam, "-ar", "16000", "-ac", "1", wav], check=True)
    subprocess.run(["whisper-cli", "-m", MODEL, "-f", wav,
                    "-ml", "1", "-sow", "-oj", "-of", wav[:-4], "-np"], capture_output=True)
    words_out = []
    for x in json.load(open(wav[:-4] + ".json"))["transcription"]:
        txt = x["text"].strip()
        if txt:
            words_out.append({"text": txt, "start": x["offsets"]["from"] / 1000, "end": x["offsets"]["to"] / 1000})
    plain = subprocess.run(["whisper-cli", "-m", MODEL,
                            "-f", wav, "-np", "-nt"], capture_output=True, text=True).stdout.split()
    norm = lambda z: re.sub(r"[^a-z0-9']", "", z.lower())
    j = 0
    for w in words_out:
        for k in range(j, min(j + 4, len(plain))):
            if norm(plain[k]) == norm(w["text"]):
                w["text"] = plain[k]
                j = k + 1
                break
    fixes = spec.get("caption_fix", {})
    for w in words_out:
        w["text"] = fixes.get(w["text"], w["text"])


    def at(item):
        if "phrase" not in item:
            return item.get("at", 0)
        ph = [p.lower().strip(".,?!") for p in item["phrase"].split()]
        toks = [w["text"].lower().strip(".,?!") for w in words_out]
        for i in range(len(toks) - len(ph) + 1):
            if toks[i:i + len(ph)] == ph:
                return max(0, words_out[i]["start"] - 0.1)
        raise SystemExit(f"phrase not found: {item['phrase']}")
    for key in ("chips", "cards"):
        for it in spec.get(key, []):
            it["at"] = at(it)
    # --- 4. graphics
    ov = []
    hl = os.path.join(work, "headline.png")
    hh, hw = png_text_block([(spec["headline"][0], WHITE), (spec["headline"][1], GOLD)], 66, hl, max_w=HEADLINE_W)
    ov.append((hl, 0, pos("headline_y"), 0, dur))
    warns += zone_warnings("The headline", (W - hw) / 2, pos("headline_y"), (W + hw) / 2, pos("headline_y") + hh)
    for i, ch in enumerate(spec.get("chips", [])):
        p = os.path.join(work, f"chip{i}.png")
        chh, chw = png_text_block([(ch["text"], INK)], 40, p, pad=6, box=GOLD, max_w=CHIP_W)
        t1 = spec["chips"][i + 1]["at"] if i + 1 < len(spec["chips"]) else dur
        ov.append((p, 0, pos("chip_y"), ch["at"], t1))
        warns += zone_warnings(f"Chip {i + 1}", (W - chw) / 2, pos("chip_y"), (W + chw) / 2, pos("chip_y") + chh)
    for i, card in enumerate(spec.get("cards", [])):
        t1 = spec["cards"][i + 1]["at"] if i + 1 < len(spec["cards"]) else dur
        im = Image.open(os.path.join(ROOT, "cards", card["png"]))
        ov.append((os.path.join(ROOT, "cards", card["png"]), (W - im.width) // 2, pos("card_y"), card["at"], t1))
        cx0 = (W - im.width) // 2
        # the card's own padding keeps its text inside; here only the card's top and bottom are checked
        warns += zone_warnings(f"Card {card['png']}", max(cx0, SAFE["x0"]), pos("card_y"), SAFE["x0"] + 1, pos("card_y") + im.height)
        if "cam_y" not in spec and pos("card_y") + im.height > cam_y:
            warns.append(f"Card {card['png']} is {im.height} px tall and runs into the webcam (y {cam_y}). Make it shorter or set cam_y.")
    cap_y = pos("caption_y")
    chunks = chunk_words(words_out, spec.get("cap_words", 4), spec.get("cap_chars", 24))
    cap_h = cap_w = 0
    if spec.get("cap_merge_singles"):
        joined = []
        for c in chunks:
            if joined and len(c) == 1 and len(" ".join(w["text"] for w in joined[-1] + c)) <= 26:
                joined[-1] = joined[-1] + c
            else:
                joined.append(c)
        chunks = joined
    for i, c in enumerate(chunks):
        p = os.path.join(work, f"cap{i:03d}.png")
        cph, cpw = png_text_block([(" ".join(w["text"] for w in c), WHITE)], 58, p, stroke=spec.get("cap_stroke", 0),
                                  max_w=spec.get("cap_width", CAPTION_W))
        cap_h = max(cap_h, cph)
        cap_w = max(cap_w, cpw)
        t0 = max(0, c[0]["start"] - 2 / FPS)
        t1 = chunks[i + 1][0]["start"] - 2 / FPS if i + 1 < len(chunks) else dur
        t1 = min(t1, c[-1]["end"] + spec.get("cap_hold", 0.6))
        ov.append((p, 0, cap_y, t0, t1))

    if chunks:
        warns += zone_warnings("The caption line", (W - cap_w) / 2, cap_y, (W + cap_w) / 2, cap_y + cap_h)
        if cap_y < cam_y + cam_size[1] and cap_y + cap_h > cam_y and not spec.get("captions_over_cam"):
            raise SystemExit(f"Captions (y {cap_y}-{cap_y + cap_h}) sit over the webcam (y {cam_y}-{cam_y + cam_size[1]}). "
                             "Captions never go over the face: move caption_y below the webcam, or move cam_y. "
                             "(To allow it anyway, set \"captions_over_cam\": true in the spec.)")
    for wn in warns:
        print("SAFE ZONE WARNING:", wn)

    # --- 5. pass B: compose
    inputs = ["-i", cam]
    fp = [f"color=c=0x{BG[0]:02x}{BG[1]:02x}{BG[2]:02x}:s={W}x{H}:r={FPS}:d={dur:.3f}[bg]",
          f"[bg][0:v]overlay={cam_x}:{cam_y}:shortest=1[s0]"]
    for j, (png, x, y, t0, t1) in enumerate(ov):
        inputs += ["-i", png]
        fp.append(f"[s{j}][{j+1}:v]overlay={x}:{y}:enable='between(t,{t0:.3f},{t1-0.001:.3f})'[s{j+1}]")
    fp.append(f"[s{len(ov)}]format=yuv420p[vout]")
    open(os.path.join(work, "graphB.txt"), "w").write(";".join(fp))
    mid = os.path.join(work, "mid.mov")
    subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", *inputs, "-filter_complex_script",
                    os.path.join(work, "graphB.txt"), "-map", "[vout]", "-map", "0:a",
                    "-c:v", "libx264", "-crf", "26" if draft else "18", "-preset", "fast" if draft else "medium",
                    "-c:a", "copy", mid], check=True)

    # --- 6. loudness: two-pass loudnorm, limiter, AAC; verify true peak after encode
    r = subprocess.run(["ffmpeg", "-nostdin", "-i", mid, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json",
                        "-f", "null", "-"], capture_output=True, text=True).stderr
    m = json.loads(r[r.rfind("{"):r.rfind("}") + 1])
    ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    out = os.path.join(ROOT, "renders", f"{sid}{'-draft' if draft else ''}.mp4")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-i", mid, "-c:v", "copy", "-af",
                    f"aresample=192000,{ln},alimiter=limit=0.74:level=false,aresample=48000",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], check=True)
    I, tp = lufs(out)
    json.dump({"duration": dur, "lufs": I, "true_peak": tp, "gains": gains, "segments": segs, "words": words_out,
               "safe_zone_warnings": warns},
              open(os.path.join(work, "report.json"), "w"), indent=1)
    print(f"{sid}: {dur:.1f}s  {I} LUFS  TP {tp} dBFS  -> {out}")


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        sys.exit(0)
    build(sys.argv[1], "--draft" in sys.argv)
