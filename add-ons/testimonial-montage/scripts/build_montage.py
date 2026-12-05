"""Build the testimonial montage: opening card, every approved pick, closing card.

Built by Chen Lehner (testimonial-montage add-on). Needs ffmpeg, Python 3 and Pillow.

Per piece: tone matched toward the group (bass below 200 Hz, treble above 3 kHz), set to -24 LUFS,
short sound fades on every edge, vertical clips sharp over a blurred fill, optional captions,
optional picture delay for burned-in caption lag. Then two-pass loudness to -14 LUFS, a limiter,
AAC, and (if max_mb is set) a bitrate worked out to land under the size limit.

Usage: python3 build_montage.py montage.json [--draft]
montage.json (paths relative to this file):
  {"source_dir": "../source-videos", "cuts": "cuts.json", "output": "../outputs/montage.mp4",
   "width": 1280, "height": 720, "fps": 30, "max_mb": null,
   "font": "/System/Library/Fonts/Supplemental/Futura.ttc", "accent": [226, 35, 26],
   "cards": {"open": ["YOU'RE IN THE RIGHT PLACE", "While you wait, hear from people\\nwho've worked with us.", 4.5],
             "close": ["BRING YOUR QUESTIONS", "We'll bring you in shortly.", 4.5]},
   "add_captions": ["ana_doubt"],            pick names that get captions (leave out clips with burned-in ones)
   "video_shift": {"ben_result": 64.62},     start the picture at this source second (holds that frame) while sound starts on time
   "caption_fixes": [["17,000 dollars", "$17,000"]]}
Writes work/pieces.json (piece lengths, for qa_montage.py).
"""
import json, os, re, statistics, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
    print(__doc__); sys.exit(0)
CFG_PATH = os.path.abspath(sys.argv[1]); BASE = os.path.dirname(CFG_PATH)
cfg = json.load(open(CFG_PATH))
P = lambda x: os.path.join(BASE, x)
SRC = P(cfg.get("source_dir", "../source-videos"))
CUTS = json.load(open(P(cfg.get("cuts", "cuts.json"))))
OUT = P(cfg.get("output", "../outputs/montage.mp4"))
W, H, FPS = cfg.get("width", 1280), cfg.get("height", 720), cfg.get("fps", 30)
FONT = cfg.get("font", "/System/Library/Fonts/Supplemental/Futura.ttc")
ACCENT = tuple(cfg.get("accent", [226, 35, 26])); INK = (11, 11, 13)
CARDS = cfg.get("cards", {})
OWN_CAPTIONS = set(cfg.get("add_captions", []))
VIDEO_SHIFT = cfg.get("video_shift", {})
FIX = [tuple(x) for x in cfg.get("caption_fixes", [])]
TMP = P("work"); os.makedirs(TMP, exist_ok=True); os.makedirs(os.path.dirname(OUT), exist_ok=True)
DRAFT = "--draft" in sys.argv


def run(cmd): subprocess.run(cmd, check=True)


def font(sz, i=4):
    try:
        return ImageFont.truetype(FONT, sz, index=i)
    except Exception:
        return ImageFont.truetype(FONT, sz)


def is_vertical(f):
    w, h = map(int, subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                             "stream=width,height", "-of", "csv=p=0", f], text=True).strip().split(",")[:2])
    return (h > w) != (H > W)  # shape differs from the output


def card_png(key):
    head, sub, _ = CARDS[key]
    im = Image.new("RGB", (W, H), INK); d = ImageDraw.Draw(im)
    f1, f2 = font(int(H * 0.089)), font(int(H * 0.047), 0)
    hw = d.textlength(head, font=f1)
    d.text(((W - hw) / 2, H * 0.35), head, font=f1, fill="white")
    d.rectangle([(W - 120) / 2, H * 0.48, (W + 120) / 2, H * 0.48 + 6], fill=ACCENT)
    d.multiline_text((W / 2, H * 0.55), sub, font=f2, fill=(220, 220, 220), anchor="ma", align="center", spacing=14)
    p = f"{TMP}/card_{key}.png"; im.save(p); return p


def cap_png(text, tag):
    """Bold caps, white, last word in the accent colour, dark outline, no box."""
    f = font(int(H * 0.075)); words = text.upper().split()
    im = Image.new("RGBA", (W, int(H * 0.17)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    widths = [d.textlength(w + " ", font=f) for w in words]
    x = (W - sum(widths) + d.textlength(" ", font=f)) / 2
    for k, w in enumerate(words):
        d.text((x, int(H * 0.04)), w, font=f, fill=ACCENT if k == len(words) - 1 else "white", stroke_width=4, stroke_fill=(0, 0, 0))
        x += widths[k]
    p = f"{TMP}/cap_{tag}.png"; im.save(p); return p


def chunks(words, t0):
    """2-3 word groups, break on punctuation, timed from re-timed word starts."""
    out, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) == 3 or re.search(r"[.,?!]$", w[0]) or (len(cur) == 2 and len(" ".join(x[0] for x in cur)) > 16):
            out.append(cur); cur = []
    if cur:
        out.append(cur)
    res = []
    for k, g in enumerate(out):
        a = g[0][1] - t0
        b = (out[k + 1][0][1] - t0) if k + 1 < len(out) else g[-1][2] - t0 + 0.25
        txt = " ".join(x[0] for x in g)
        for o, n in FIX:
            txt = txt.replace(o, n)
        res.append((txt.strip(" .,"), a, b))
    return res


def card_piece(key):
    png = card_png(key); dur = CARDS[key][2]; out = f"{TMP}/{key}.mov"
    run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-t", str(dur), "-i", png, "-f", "lavfi", "-t", str(dur), "-i", "anullsrc=r=48000:cl=stereo",
         "-vf", f"fps={FPS},format=yuv420p,fade=in:st=0:d=0.4,fade=out:st={dur - 0.4}:d=0.4", "-c:v", "libx264", "-crf", "16",
         "-c:a", "pcm_s16le", "-shortest", out])
    return out


def level(c, f=""):
    o = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-ss", str(c["in"]), "-t", str(c["out"] - c["in"]), "-i", os.path.join(SRC, c["file"]),
                        "-af", f"{f}ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", o)[-1])


# tone match: nudge each piece's bass and treble toward the group's middle value
bal = {c["name"]: (level(c, "lowpass=f=200,") - level(c), level(c, "highpass=f=3000,") - level(c)) for c in CUTS}
ml = statistics.median(v[0] for v in bal.values()); mh = statistics.median(v[1] for v in bal.values())
TONE = {}
for name, (lo, hi) in bal.items():
    gl = max(-8, min(8, ml - lo)); gh = max(-8, min(8, mh - hi))
    TONE[name] = (f"bass=g={gl:.1f}:f=200," if abs(gl) > 1.5 else "") + (f"treble=g={gh:.1f}:f=3000," if abs(gh) > 1.5 else "")
    print(f"tone {name:16s} low {lo:5.1f} high {hi:5.1f} -> {TONE[name] or 'none'}")


def clip_piece(c, idx):
    a, b = c["in"], c["out"]; dur = b - a; src = os.path.join(SRC, c["file"]); eq = TONE.get(c["name"], "")
    m = subprocess.run(["ffmpeg", "-hide_banner", "-ss", str(a), "-t", str(dur), "-i", src, "-af", eq + "loudnorm=I=-24:TP=-3:print_format=json",
                        "-f", "null", "-"], capture_output=True, text=True).stderr
    j = json.loads(m[m.rfind("{"):m.rfind("}") + 1])
    af = f"{eq}volume={-24 - float(j['input_i']):.2f}dB,aresample=48000,afade=in:st=0:d=0.03,afade=out:st={dur - 0.06}:d=0.06"
    inputs = ["-ss", str(a), "-t", str(dur), "-i", src]
    if c["name"] in VIDEO_SHIFT:
        sh = VIDEO_SHIFT[c["name"]] - a
        inputs += ["-ss", str(VIDEO_SHIFT[c["name"]]), "-t", str(dur - sh), "-i", src]
        base = f"[1:v]fps={FPS},tpad=start_duration={sh:.3f}:start_mode=clone"
    else:
        base = f"[0:v]fps={FPS}"
    if is_vertical(src):  # sharp at its own size over a darkened blur of itself
        vf = (f"{base},split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=30:2,eq=brightness=-0.18[bg];"
              f"[b]scale={W}:{H}:force_original_aspect_ratio=decrease:flags=lanczos[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,setsar=1[v0]")
    else:
        vf = f"{base},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},setsar=1[v0]"
    last = "v0"; n_in = 2 if c["name"] in VIDEO_SHIFT else 1
    if c["name"] in OWN_CAPTIONS:
        for k, (txt, s, e) in enumerate(chunks(c["words"], a)):
            inputs += ["-i", cap_png(txt, f"{idx}_{k}")]
            vf += f";[{last}][{n_in + k}:v]overlay=0:{int(H * 0.79)}:enable='between(t,{max(0, s):.2f},{e:.2f})'[v{k + 1}]"; last = f"v{k + 1}"
    vf += f";[{last}]fade=in:st=0:d=0.13,fade=out:st={dur - 0.13:.3f}:d=0.13,format=yuv420p[vout]"
    out = f"{TMP}/{idx:02d}_{c['name']}.mov"
    run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", vf, "-map", "[vout]", "-map", "0:a:0", "-af", af, "-ac", "2",
         "-c:v", "libx264", "-crf", "16", "-c:a", "pcm_s16le", "-t", str(dur), out])
    print(f"{c['name']:16s} source {j['input_i']} LUFS -> -24")
    return out


pieces = []
if "open" in CARDS:
    pieces.append(card_piece("open"))
for i, c in enumerate(CUTS):
    pieces.append(clip_piece(c, i + 1))
if "close" in CARDS:
    pieces.append(card_piece("close"))
dur_of = lambda p: float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], text=True))
json.dump([{"file": p, "dur": dur_of(p)} for p in pieces], open(f"{TMP}/pieces.json", "w"), indent=1)
open(f"{TMP}/list.txt", "w").write("".join(f"file '{p}'\n" for p in pieces))
run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{TMP}/list.txt", "-c", "copy", f"{TMP}/joined.mov"])
m = subprocess.run(["ffmpeg", "-hide_banner", "-i", f"{TMP}/joined.mov", "-af", "loudnorm=I=-14:TP=-1.5:print_format=json", "-f", "null", "-"],
                   capture_output=True, text=True).stderr
j = json.loads(m[m.rfind("{"):m.rfind("}") + 1])
total = dur_of(f"{TMP}/joined.mov")
if cfg.get("max_mb"):
    kbps = int(cfg["max_mb"] * 0.92 * 8e6 / total / 1000) - 96  # aim about 8% under the limit, minus the audio
    venc = ["-b:v", f"{kbps}k", "-maxrate", f"{int(kbps * 1.4)}k", "-bufsize", f"{kbps * 2}k"]
    print("video bitrate", kbps, "kbps for", cfg["max_mb"], "MB limit")
else:
    venc = ["-crf", "26" if DRAFT else "18"]
run(["ffmpeg", "-v", "error", "-y", "-i", f"{TMP}/joined.mov",
     "-af", f"aresample=192000,volume={-14 - float(j['input_i']):.2f}dB,alimiter=limit=0.7:level=false,aresample=48000",
     "-c:v", "libx264", "-profile:v", "high", "-preset", "fast" if DRAFT else "slow", *venc, "-pix_fmt", "yuv420p",
     "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", OUT])
print("wrote", OUT, round(os.path.getsize(OUT) / 1e6, 2), "MB", round(total, 1), "s")
