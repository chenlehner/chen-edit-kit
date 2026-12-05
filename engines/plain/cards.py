"""Recreated example cards for a Short: cream card, ink type, DIN Condensed.

Built by Chen Lehner. Needs Pillow (brew install pillow numpy) and the DIN Condensed font that comes with macOS
(change FONT for another system). Every card carries the footer
"EXAMPLE RECREATED FOR THIS VIDEO", because the card stands in for a real screen
you must not show (a client's report, inbox, dashboard or chat).

Usage: python3 cards.py            -> writes the example cards into cards/
       python3 cards.py --help
Write one function per card you need, using the helpers below, and call it at the bottom.
Safe zones: keep a card 380 px tall or less (MAX_H) and its text left of TEXT_R, so nothing
readable lands under the phone apps' buttons.
Name the PNG in your short's spec ("cards": [{"png": "report-before.png", "phrase": "..."}]).
"""
import os
import sys
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "cards")
FONT = "/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf"
CREAM = (245, 240, 229)
INK = (24, 30, 46)
GREY = (120, 120, 112)
RED = (196, 52, 44)
GREEN = (46, 125, 72)
GOLD = (247, 168, 38)
LINE = (220, 212, 196)
CW = 790   # card width. Centred on the 1080 frame it sits at x 145-935.
PAD = 36   # left padding inside the card
TEXT_R = 725  # text stays left of this (frame x 870), clear of the like/comment/share buttons
MAX_H = 380   # with the default layout a card sits at y 560 and the webcam window starts at y 950


def f(px):
    return ImageFont.truetype(FONT, px)


def card(h):
    """A blank cream card h pixels tall."""
    im = Image.new("RGBA", (CW, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, CW - 1, h - 1), radius=22, fill=CREAM)
    return im, d


def tag(d, x, y, text, color, px=26):
    """A small coloured pill with white text. Returns its width."""
    w = d.textbbox((0, 0), text, font=f(px))[2]
    d.rounded_rectangle((x, y, x + w + 24, y + px + 10), radius=(px + 10) // 2, fill=color)
    d.text((x + 12, y + 6), text, font=f(px), fill=(255, 255, 255))
    return w + 24


def footer(d, h):
    d.text((PAD, h - 46), "EXAMPLE RECREATED FOR THIS VIDEO", font=f(28), fill=GREY)


def wrap(d, text, px, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textbbox((0, 0), t, font=f(px))[2] > maxw and cur:
            lines.append(cur)
            cur = w
        else:
            cur = t
    lines.append(cur)
    return lines


# ---------- example: a review report, before and after sorting (made-up content)
ITEMS = ["Signup form email bounces", "Launch date differs in two places",
         "Footer still shows last year", "Headline: needs work"]


def report_before():
    h = 370
    im, d = card(h)
    d.text((PAD, 26), "REVIEW REPORT: NEW SIGNUP PAGE", font=f(44), fill=INK)
    y = 92
    for it in ITEMS:
        tw = tag(d, PAD, y + 2, "BLOCKER", RED)
        d.text((PAD + tw + 18, y), it, font=f(38), fill=INK)
        y += 54
    footer(d, h)
    im.save(os.path.join(OUT, "report-before.png"))


def report_after():
    h = 370
    im, d = card(h)
    mid = 370
    d.text((PAD, 26), "REVIEW REPORT: NEW SIGNUP PAGE", font=f(44), fill=INK)
    d.line((mid, 92, mid, h - 64), fill=LINE, width=3)
    tag(d, PAD, 92, "BLOCKERS", RED, 30)
    y = 148
    for ln in wrap(d, ITEMS[0], 38, mid - PAD - 20):
        d.text((PAD, y), ln, font=f(38), fill=INK)
        y += 40
    tag(d, mid + 26, 92, "MINOR", GOLD, 30)
    y = 148
    for it in ["Launch date differs", "Footer year", "Headline: what's wrong?"]:
        for ln in wrap(d, it, 36, TEXT_R - mid - 26):
            d.text((mid + 26, y), ln, font=f(36), fill=INK)
            y += 46
    footer(d, h)
    im.save(os.path.join(OUT, "report-after.png"))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        sys.exit(0)
    os.makedirs(OUT, exist_ok=True)
    report_before()
    report_after()
    print(sorted(os.listdir(OUT)))
