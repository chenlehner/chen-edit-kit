"""Make a contact sheet: still frames from a video, six per row, each labelled with its time.

Built by Chen Lehner. Needs ffmpeg and Pillow (brew install pillow numpy). The label font is Menlo,
which comes with macOS.
Usage: python3 sheet.py <video> <out.png> [seconds ...]
  With no times given it takes 12 frames spread evenly.
"""
import os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont


def sheet(v, out, ts=None):
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", v],
                               capture_output=True, text=True).stdout)
    ts = ts or [round(dur * i / 12 + 0.05, 2) for i in range(12)]
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", 18)
    except Exception:
        font = ImageFont.load_default()
    td = tempfile.mkdtemp()
    ims = []
    for i, t in enumerate(ts):
        p = f"{td}/{i}.png"
        subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-ss", str(t), "-i", v,
                        "-frames:v", "1", "-vf", "scale=300:-1", p])
        if not os.path.exists(p):
            continue
        im = Image.open(p).convert("RGB")
        d = ImageDraw.Draw(im)
        d.rectangle((0, 0, 70, 26), fill=(0, 0, 0))
        d.text((4, 4), f"{t:.1f}s", fill=(255, 255, 0), font=font)
        ims.append(im)
    cols = 6
    rows = (len(ims) + cols - 1) // cols
    w, h = ims[0].size
    S = Image.new("RGB", (w * cols, h * rows), (40, 40, 40))
    for i, im in enumerate(ims):
        S.paste(im, ((i % cols) * w, (i // cols) * h))
    S.save(out)
    return out


if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        sys.exit(0)
    print(sheet(sys.argv[1], sys.argv[2], [float(x) for x in sys.argv[3:]]))
