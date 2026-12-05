# Shorts template: the plain one

This is the older, simpler style. The webcam is a full-width strip across the middle of the screen, and when you add example cards the webcam shrinks to a small window under the card, so the face gets small. For a big face with visuals cutting in over it, use the animated template instead: `engines/hyperframes/` in the kit. Use this plain one when you want a Short quickly and a headline, labels, a still card and captions are enough.

A small, working setup for vertical talking-head Shorts: a headline on frame 0, optional step labels ("chips"), optional recreated example cards, the webcam, and captions in your exact words. Built by Chen Lehner for his own Shorts. It sits inside a Herk Edit Kit project folder, but it does not call the kit's code: it only needs ffmpeg, whisper.cpp (`whisper-cli`) with a model, Python 3 and Pillow. Install Pillow with `brew install pillow numpy`. On a Mac with Homebrew's Python, `pip3 install pillow` stops with an "externally-managed-environment" error, so use the `brew` command.

The templates use fonts that come with macOS, so nothing extra has to be installed (this one uses DIN Condensed Bold); Chen's own pair is Oswald for headlines and Inter for captions, and you swap fonts by changing the `FONT` line near the top of `build.py` and `cards.py` to the path of another font file.

## Where things sit (safe zones)

Phone apps cover parts of a vertical video: the top holds the phone's camera and the app's buttons, the right side holds like, comment and share, and the bottom holds the channel name, the title and the Share bar. So everything a viewer has to read stays inside x 90 to 990 and y 290 to 1420, and left of x 880 from y 700 down. The headline goes in y 300 to 560 and captions go in y 1120 to 1400, never over the face. Everything is centred on the frame: a card is 790 pixels wide and sits at x 145 to 935, with its words left of x 870. The defaults in `build.py` already follow this, and the build prints a "SAFE ZONE WARNING" line if a position you set puts the headline, a chip, a card or the captions outside it. It stops with a plain message if captions would land on the webcam. The full explanation and the measurements are in `safe-zones/SAFE-ZONES.md` in the kit's top folder, and `verify.py` runs the safe-zone check on the finished file for you.

## Files

- `build.py`: builds one Short from `shorts/<id>.json`. Run `python3 build.py --help`.
- `islands.py`: lists the stretches of talking between pauses in part of a recording, each transcribed on its own. Use it to choose keep ranges.
- `words.py`: word-by-word timestamps for a short window, to check the exact first and last word of a keep range.
- `cards.py`: recreated example cards (cream card, "Example recreated for this video" footer). Write one function per card. Keep a card 380 pixels tall or less so it fits between the headline and the webcam.
- `verify.py`, `sheet.py`, `never-say.txt`: the check on the finished file (see "The check before anyone else watches" below).
- `shorts/example.json`: a made-up spec showing every option. It has cards, so it shows the small-webcam layout.

## How to use it

1. Copy this folder into `engines/herk-edit-kit/video-projects/` as a new project, for example `engines/herk-edit-kit/video-projects/my-shorts-2027-01-10/`. Run everything below from inside that copy.
2. Put your recordings in `src/` as `.mp4` (for example `src/talk.mp4`).
3. Find the moments: `python3 islands.py talk 0 300` prints every stretch of speech in the first five minutes. Pick the ranges you want and check their edges with `python3 words.py talk 30 45`.
4. Copy `shorts/example.json` to `shorts/my-short.json`. Put your ranges in `keep` as `["talk", start, end]`, with the strongest line first and then the piece from where the idea starts, and end the last range right after the payoff line. Write the two-line headline, and set chips and cards to switch on a spoken phrase (`"phrase": "So I asked"`), which must appear word for word in the cut. Write the words you meant to say into `shorts/my-short.txt`, so the check can compare the final with them.
5. Make any cards: edit `cards.py`, then `python3 cards.py`.
6. Draft: `python3 build.py my-short --draft`. Final: `python3 build.py my-short`. The finished file is in `renders/`; the measured loudness and true peak print at the end and are saved in `work/my-short/report.json`.
7. Check it: `python3 verify.py my-short`. This listens to the final again, measures it, and runs the safe-zone check. Open the two sheets it names.
8. Run the rest of the QA steps in `CLAUDE.md` in the kit's top folder and write `VERIFY.md` before anyone else watches it.

## The spec options

| Option | What it does |
|---|---|
| `headline` | Two lines: white, then gold. Shown the whole video. |
| `keep` | List of `[source, start, end]` in source seconds. Pauses inside each range are tightened. |
| `crop` | `{"talk": "full"}` uses the whole frame; otherwise the small webcam box (`WEBCAM_SMALL` in `build.py`) is cropped out of a screen recording. |
| `cam_crop`, `cam_size` | Exact crop `[x, y, w, h]` and the size it's scaled to. Default size: 1080 x 608 with no cards, 576 x 324 with cards. |
| `cam_x` | Where the webcam's left edge sits. Default: centred. |
| `chips`, `cards` | Each item switches on at `"at"` seconds or at a spoken `"phrase"`, and stays until the next one. |
| `headline_y`, `chip_y`, `card_y`, `cam_y`, `caption_y` | Vertical positions in pixels. Defaults with no cards: headline 320, chip 480, webcam 560, captions 1200. Defaults with cards: headline 320, chip 480, card 560, webcam 950, captions 1300. |
| `cap_width` | The widest a caption may be before the type shrinks (default 660, which keeps it left of the like and share buttons). |
| `captions_over_cam` | `true` lets captions sit on the webcam. Off by default, because captions should never cover the face. |
| `cap_words`, `cap_chars`, `cap_merge_singles`, `cap_hold`, `cap_stroke` | Caption chunk size, merging lone words, how long a caption holds after its last word, and the outline. |
| `caption_fix` | Word swaps for misheard words, e.g. `{"referring": "referencing?"}`. |
| `level` | `"segment"` levels each kept piece on its own (for pieces from minutes apart in a recording). |
| `sil_db`, `sil_d` | How quiet and how long a pause must be before it's tightened (defaults -40 dB, 0.45 s). |

## What it does with sound

Each source is set to -24 LUFS with an 80 Hz high-pass, the pieces are joined with tiny fades, then two-pass loudness normalisation to -14 LUFS, a limiter, and an AAC encode. True peak is measured on the exported file, not before, because the encode can raise it.

## The check before anyone else watches

`verify.py` does five things to the finished file, so you never have to type one-off ffmpeg commands. It listens to it again, prints what it heard, and compares that word by word with the captions and with `shorts/<id>.txt` if you wrote one (the words you meant to say). It measures the loudness (the target is -14 LUFS) and the true peak (it should be -1 dBFS or lower). It runs the safe-zone check, which lists any word that sits where a phone app covers the picture and always writes a sheet with the zones drawn over the frames, at `work/safezone-<id>/safezone-sheet.png`. It searches the sound and the on-screen words for every line in `never-say.txt`. And it makes a sheet of still frames at `work/final-sheet-<id>.png`.

The safe-zone check has to be set up once: see `safe-zones/SAFE-ZONES.md` in the kit's top folder. `verify.py` finds it on its own when the project sits in `engines/herk-edit-kit/video-projects/`. If yours is somewhere else, add `--kit` and the kit's top folder, for example `python3 verify.py my-short --kit ~/video-kit`.

The on-screen words are read from the finished picture by the safe-zone check's text reader, which is the only way the words on a card are read, and from the headline, chips and captions in the spec as well. If the safe-zone check is not set up, only the spec is read, not the picture, and the output says so in plain words.

Fill in `never-say.txt` first: client names, people's names, private numbers, one per line. It starts empty, and an empty list finds nothing. The safe-zone check reads words only, so look at its sheet yourself for a face or a picture in a covered area. The check does not replace watching the video and listening to it.

## Want the Herk kit to use free local transcription too?

See `scripts/transcribe-local.mjs` and the note in `SETUP.md`, both in the kit's top folder.
