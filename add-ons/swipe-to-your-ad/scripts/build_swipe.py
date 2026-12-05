"""Build a captions-only vertical ad from your own footage, one card per shot, with the city,
business, price and offer swappable from the command line.

Built by Chen Lehner (swipe-to-your-ad add-on). Needs ffmpeg, Python 3 and Pillow.

Usage: python3 build_swipe.py ad.json [--city "Portland"] [--business "Northside Bike Tune-Up"]
                              [--price "$49"] [--offer "New customers only."] [--dry-run]
  --dry-run prints every card's text with the settings filled in, and checks the footage exists,
  without rendering. Do this for every new market before rendering.

ad.json (paths relative to this file):
  {"name": "Too Expensive - Captions",
   "footage_dir": "../footage", "music": "../music/bed.wav",   music optional: yours, made by you, or licensed for ads
   "font": "/System/Library/Fonts/Supplemental/Futura.ttc", "offer_color": [20, 90, 160],
   "defaults": {"city": "Portland", "business": "Northside Bike Tune-Up", "price": "$49", "offer": "New customers only."},
   "header": null,                                            optional line held at the top for the whole ad
   "shots": [
     ["wheel-spin.mp4", 0.0, 2.6, "big", "A bike tune-up in {city}? Way too expensive."],
     ["truing.mp4", 1.0, 2.3, "big", "Yes, we true both wheels."],
     ["stand.mp4", 4.0, 1.6, "big", "But it's too expensive...", {"dip": true}],
     ["shop.jpg", 0, 3.0, "offer", "The full service isn't cheap...|Your first tune-up is {price}.|{business} - {city}"]
   ],
   "xpos": {"truing.mp4": 0.5}}                               landscape crop position, 0 = left, 1 = right
  kinds: "big" = large outlined caption; "pill" = white hook box; "offer" = three-line box on a frozen frame
  An optional {"dip": true} lowers the music under that shot.
Output: exports/<name> - <city>.mp4 next to ad.json.
"""
import json, os, subprocess, sys, textwrap
from PIL import Image, ImageDraw, ImageFont

if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
    print(__doc__); sys.exit(0)
CFG = os.path.abspath(sys.argv[1]); BASE = os.path.dirname(CFG); cfg = json.load(open(CFG))
P = lambda x: x if os.path.isabs(x) else os.path.join(BASE, x)
S = dict(cfg.get("defaults", {}))
for k in ("city", "business", "price", "offer"):
    if f"--{k}" in sys.argv:
        S[k] = sys.argv[sys.argv.index(f"--{k}") + 1]
fill = lambda t: t.format(**S) if t else t
FOOT = P(cfg.get("footage_dir", "../footage")); MUSIC = P(cfg["music"]) if cfg.get("music") else None
WORK = P("work"); OUT = P("exports")
W, H, FPS = 1080, 1920, 30
FONT = cfg.get("font", "/System/Library/Fonts/Supplemental/Futura.ttc")
OFFER = tuple(cfg.get("offer_color", [20, 90, 160]))
XPOS = cfg.get("xpos", {})
SHOTS = cfg["shots"]; HEADER = fill(cfg.get("header"))
NAME = f"{cfg.get('name', 'ad')} - {S.get('city', '')}".strip(" -")


def f(size, idx=2):
    try:
        return ImageFont.truetype(FONT, size, index=idx)
    except Exception:
        return ImageFont.truetype(FONT, size)


if "--dry-run" in sys.argv:
    print(f"{NAME}: {sum(s[2] for s in SHOTS):.1f} s, settings {S}")
    if HEADER:
        print("  header:", HEADER)
    for i, s in enumerate(SHOTS):
        there = os.path.exists(os.path.join(FOOT, s[0]))
        print(f"  {i:02d} {s[2]:4.1f}s {s[3]:5s} {s[0]:24s} {'' if there else '(MISSING FOOTAGE) '}{fill(s[4]).replace('|', ' / ')}")
    print("  music:", MUSIC or "none", "" if not MUSIC or os.path.exists(MUSIC) else "(MISSING)")
    sys.exit(0)
os.makedirs(WORK, exist_ok=True); os.makedirs(OUT, exist_ok=True)


def caption_png(kind, text, path):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if HEADER:
        ft = f(64, 4); lines = textwrap.wrap(HEADER, 18); lh = 76; h = lh * len(lines) + 50; y0 = 150
        d.rounded_rectangle((90, y0, W - 90, y0 + h), 22, fill=OFFER + (255,))
        for i, ln in enumerate(lines):
            d.text((W / 2, y0 + 25 + i * lh + lh / 2), ln, font=ft, fill="white", anchor="mm")
    if kind == "pill":
        ft = f(66); tw = d.textlength(text, font=ft); y = 520
        d.rounded_rectangle((W / 2 - tw / 2 - 40, y - 60, W / 2 + tw / 2 + 40, y + 60), 28, fill=(255, 255, 255, 255))
        d.text((W / 2, y), text, font=ft, fill="black", anchor="mm")
    elif kind == "big":
        ft = f(84); lines = textwrap.wrap(text, 17); lh = 104; y0 = 1180 - lh * len(lines) / 2
        for i, ln in enumerate(lines):
            d.text((W / 2, y0 + i * lh), ln, font=ft, fill="white", anchor="mm", stroke_width=7, stroke_fill="black")
    elif kind == "offer":
        parts = (text.split("|") + ["", "", ""])[:3]
        fa, fb, fc = f(52), f(92), f(46, 0)
        la = textwrap.wrap(parts[0], 30); lb = textwrap.wrap(parts[1], 15)
        h = 70 * len(la) + 112 * len(lb) + 150; y0 = 960 - h / 2
        d.rounded_rectangle((80, y0, W - 80, y0 + h), 34, fill=OFFER + (240,)); y = y0 + 65
        for ln in la:
            d.text((W / 2, y), ln, font=fa, fill="white", anchor="mm"); y += 70
        y += 20
        for ln in lb:
            d.text((W / 2, y), ln, font=fb, fill="white", anchor="mm"); y += 112
        d.text((W / 2, y + 5), parts[2], font=fc, fill="white", anchor="mm")
    im.save(path)


def frame_vf(src):
    w, h = map(int, subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                                             "-of", "csv=p=0", src], text=True).strip().split(",")[:2])
    if w > h:
        x = XPOS.get(os.path.basename(src), 0.5)
        return f"scale=-2:{H},crop={W}:{H}:(iw-{W})*{x}:0"
    return f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}"


segs, dips, t = [], [], 0.0
for i, shot in enumerate(SHOTS):
    clip, st, dur, kind, text = shot[:5]; opts = shot[5] if len(shot) > 5 else {}
    src = os.path.join(FOOT, clip); png = f"{WORK}/{i:02d}.png"; seg = f"{WORK}/{i:02d}.mp4"
    caption_png(kind, fill(text), png)
    if clip.lower().endswith((".jpg", ".jpeg", ".png")):
        inp = ["-loop", "1", "-t", str(dur), "-i", src]
    elif kind == "offer":  # freeze the clip's frame at st
        still = f"{WORK}/{i:02d}_still.png"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(st), "-i", src, "-frames:v", "1", still], check=True)
        inp = ["-loop", "1", "-t", str(dur), "-i", still]
    else:
        inp = ["-ss", str(st), "-t", str(dur), "-i", src]
    dim = ",eq=brightness=-0.12" if kind == "offer" else ""
    vf = f"[0:v]{frame_vf(src)}{dim},fps={FPS},setsar=1[v];[v][1:v]overlay=0:0,format=yuv420p"
    subprocess.run(["ffmpeg", "-v", "error", "-y", *inp, "-i", png, "-filter_complex", vf, "-t", str(dur), "-an",
                    "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-r", str(FPS), seg], check=True)
    segs.append(seg)
    if opts.get("dip"):
        dips.append((t, t + dur))
    t += dur
lst = f"{WORK}/list.txt"
open(lst, "w").write("".join(f"file '{s}'\n" for s in segs))
out = f"{OUT}/{NAME}.mp4"
if MUSIC:
    vol = "".join(f",volume=enable='between(t,{a:.2f},{b:.2f})':volume=0.25" for a, b in dips)
    af = f"atrim=0:{t}{vol},afade=t=in:d=0.2,afade=t=out:st={t - 0.6}:d=0.6,loudnorm=I=-14:TP=-1.5:LRA=11"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-i", MUSIC,
                    "-filter_complex", f"[1:a]{af}[a]", "-map", "0:v", "-map", "[a]", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", out], check=True)
else:
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", out], check=True)
print(out, f"{t:.1f}s")
