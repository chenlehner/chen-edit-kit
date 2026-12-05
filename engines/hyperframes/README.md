# Shorts template: the animated one

This is how Chen Lehner builds his vertical talking-head Shorts now. A script cuts the webcam picture and the voice out of a recording, a second script works out when each word is spoken, and then each Short is built as its own animated page: a headline, a big window with your face that fills the middle of the screen, captions in your exact words, and a made-up example visual that cuts in over the face and back out as you speak. HyperFrames, which is part of Nate Herk's Herk Edit Kit, turns the page into a video. You build these with Claude Code: you say what the Short is about and what the visual should show, and Claude writes the page.

## When to use this instead of the plain template

Use the plain template (`engines/plain/` in the kit) when you want a Short quickly and a headline, a still example card and captions are enough. It does not use HyperFrames. It is the older, simpler style, and when it shows a card the face gets small. Use this one when you want a big face with visuals cutting in, or when the idea is easier to understand if the viewer watches it happen: a list that sorts itself, a number that climbs, a sign that drops onto an empty tray. It takes longer, because every Short gets a visual of its own.

## The one rule: every Short gets its own visual

Do not copy `example-short/` and only change the words. Chen's own note on his first batches was that every video looked the same, and that note is why this method exists. The safe zones, the scripts and the helper file stay the same from Short to Short. The visual, the colours, the type and the way the face window sits should come from what that one Short is about. Ask Claude for two or three different ideas for the visual before it builds anything.

## What you need

- A Mac. The fonts and the test voice come from macOS.
- The Herk Edit Kit, installed by following its own instructions: https://github.com/nateherkai/herk-edit-kit. This folder is copied into the kit's `video-projects/` folder, and the scripts use the kit's HyperFrames and animation library from there.
- ffmpeg, Python 3 and Pillow. Install Pillow with `brew install pillow numpy`. On a Mac with Homebrew's Python, `pip3 install pillow` stops with an "externally-managed-environment" error, so use the `brew` command.
- whisper.cpp (`brew install whisper-cpp`, which gives you `whisper-cli`) and a model file. The scripts look for the model at `~/.whisper-models/ggml-large-v3-turbo.bin`, or wherever you point `WHISPER_MODEL`. `SETUP.md` in the kit's top folder explains how to get it.
- The safe-zone check, set up once: it lives in the kit's `safe-zones` folder, and `SAFE-ZONES.md` in that folder explains the setup. `verify.py` runs it for you and finds the kit's top folder on its own when the project sits in `engines/herk-edit-kit/video-projects/`. If yours is somewhere else, add `--kit` and the kit's top folder, for example `python3 verify.py my-short --kit ~/video-kit`.

## Files

- `config.json`: the settings for `cut.py`. `source` is your recording. `camera_crop` is where your camera sits in the recording, as `[x, y, width, height]` in pixels, or `"full"` when the whole picture is the camera. `silence_db` and `silence_seconds` say how quiet and how long a pause must be before it is tightened. `mic_left_minus_right` is off; turn it on only for a call recording where the other person is on both sound channels and your mic is on the left one, because it removes their voice. `noise_reduction` takes a little hiss off the voice.
- `shorts/specs.json`: the parts of the recording each Short keeps, as `[start, end]` in seconds, joined in the order you list them. Put the strongest line first and the whole piece after it, so the Short opens on its best line and then plays from the setup.
- `cut.py`: cuts the camera picture and the voice for one Short, tightens the pauses, and sets the voice to the standard loudness.
- `words.py`: works out when each word is spoken, using whisper.cpp. It also sets the page's length to match the voice.
- `shared/lib.js`: the helpers every page uses: find the moment a phrase is spoken, build the captions, fit the face into its window and set how big the head is.
- `preview.sh`: checks a page and makes a sheet of still frames, so you can look before the full render.
- `render.sh`: turns the page into a video, adds the voice, and copies the finished file to the folder you name.
- `verify.py`, `sheet.py`, `never-say.txt`: the check on the finished file (below).
- `make-test-recording.sh`: makes a made-up recording of about 20 seconds with a computer voice, so you can run every step once before you use your own footage. It also writes the example's keep ranges into `shorts/specs.json`, measured from the voice on your Mac.
- `example-short/`: one complete made-up example, a bakery owner's tip. `index.html` is the page, `script.txt` holds the words the Short is meant to say, and the other two small files tell HyperFrames its size.

## One Short, from recording to finished file

1. Copy this folder into `engines/herk-edit-kit/video-projects/` and give it a name, for example `engines/herk-edit-kit/video-projects/my-shorts-2027-01-10/`. Run everything below from inside that copy.
2. Try the whole chain once with the made-up recording: `./make-test-recording.sh`, then steps 5 to 10 with `example-short` (for step 8, `./preview.sh example-short 0,3,5,8,12,14.5,16.5,18.5`). If that gives you a finished video of about 19 seconds, your setup works. Delete `src/recording.mp4` afterwards.
3. Put your recording at `src/recording.mp4`, or change `source` in `config.json`. Set `camera_crop` to where your camera sits. If you are not sure, ask Claude to take one frame from the recording and find the box.
4. Pick the moment. Ask Claude to transcribe the recording and suggest the stretches worth keeping, then put their start and end seconds in `shorts/specs.json` under a name for the Short. List the strongest line first, then the piece from where the idea starts, for example `"sign-on-the-tray": [[88.1, 90.4], [62.4, 71.0], [80.2, 93.5]]`. The last range ends right after the payoff line, so the Short ends on a hard cut with no sign-off.
5. Cut it: `python3 cut.py sign-on-the-tray`. This makes the folder `sign-on-the-tray/assets/` with `cam.mp4` and `voice.wav`. Listen to `voice.wav`. If a word is clipped at an edge, move that number in `specs.json` and cut again. If speech is being cut out in the middle, lower `silence_db` (for example to -48).
6. Get the word timings: `python3 words.py sign-on-the-tray`. It prints the words it heard. Read them against what you said.
7. Build the page. Tell Claude what the Short is about, give it the printed words, and ask for a new `sign-on-the-tray/index.html` laid out on the safe zones, with `example-short/index.html` as the pattern for the structure only. Copy `meta.json` and `hyperframes.json` from `example-short/` and change the name inside `meta.json`. Write the words you meant to say into `sign-on-the-tray/script.txt`. Then run `python3 words.py sign-on-the-tray` once more so the page's length matches the voice.
8. Look before rendering: `./preview.sh sign-on-the-tray 0,4,8,12,16` (the numbers are seconds). Open `work/preview-sign-on-the-tray.png` and check that the head is big and whole inside its window, that nothing overlaps, and that the visual changes when the words do.
9. Render: `./render.sh <kit folder>/renders sign-on-the-tray`. The first part is the folder the finished file goes to; the kit's `renders/` folder is kept out of updates. The finished file is `renders/sign-on-the-tray.mp4`.
10. Check it: `python3 verify.py sign-on-the-tray`. This also runs the safe-zone check on the finished file. Open the two sheets it names, then watch the video with the sound on.

## Where things sit (safe zones)

Phone apps cover the top, the right side and the bottom of a vertical video. Everything a viewer has to read stays inside x 90 to 990 and y 290 to 1420, and left of x 880 from y 700 down. The headline goes in y 300 to 560, at 64 pixels or bigger and two lines at most. The stage, y 560 to 1240, holds the face window and the example visual, and it is centred on the frame: a 790-pixel window sits at x 145 to 935, the same distance from both sides. The window itself may run past x 880, but the head and every word stay left of it. Captions go in y 1120 to 1400, centred, and never over the face. Small text counts too: the line "Example recreated for this video" sits inside the card, right under the visual, at 28 pixels or bigger. The example page follows all of this, and `safe-zones/SAFE-ZONES.md` in the kit's top folder has the full explanation.

## The face window

The face window fills the stage: about 790 by 660 pixels, with the head roughly 450 pixels tall and the whole head and chin inside. One line in the page sets this: `fitCam(video, 790, 660, 540, 1.5, 270)`. The fourth number is where your face sits across the camera picture (0 to 1080, and 540 is the middle). The fifth is the zoom: raise it until your head is about 450 pixels tall. The sixth is where the middle of your head sits down the camera picture (0 to 608). Check it on the preview sheet. The example visual cuts in over the face as a card of the same size and cuts back out. Do not shrink the face to a small box to make room for a visual, and do not put a soft edge or glow around the window.

## Openings and endings

The Short opens on its strongest line, then plays the piece from where the idea starts, and ends with a hard cut right after the payoff line: no sign-off, no closing card, no fade. You set this with the order of the keep ranges in `shorts/specs.json`. In the example the strongest line is "A sign sells tomorrow's bread." It is said first, the tip then plays from the setup, and the Short ends on that same line.

## Made-up examples only

The visual stands in for a real screen you should not show, such as a client's report, an inbox or a dashboard. Make up the content, and mark the visual "Example recreated for this video".

## The check before anyone else watches

`verify.py` does five things to the finished file. It listens to it again, prints what it heard, and compares that word by word with the captions and with `script.txt` in the Short's folder (the words you meant to say). It measures the loudness (the target is -14 LUFS) and the true peak (it should be -1 dBFS or lower). It runs the safe-zone check, which lists any word that sits where a phone app covers the picture and always writes a sheet with the zones drawn over the frames, at `work/safezone-<name>/safezone-sheet.png`. It searches the sound and the on-screen words for every line in `never-say.txt`. And it makes a sheet of still frames at `work/final-sheet-<name>.png`.

The on-screen words are read from the finished picture by the safe-zone check's text reader, and from the page's source as well. If the safe-zone check is not set up, only the page's source is read, not the picture, and the output says so in plain words.

Fill in `never-say.txt` first: client names, people's names, private numbers, one per line. It starts empty, and an empty list finds nothing. The safe-zone check reads words only, so look at its sheet yourself for a face or a picture in a covered area. The check does not replace watching the video and listening to it.

## Word timings, in plain terms

`words.py` uses whisper.cpp twice: once for the text with normal punctuation, and once for the moment each word ends. It then moves each word's start to where the sound really begins, so a caption after a pause does not come up early. If your whisper.cpp gives no timings on the second pass, the script says so and falls back to rougher ones. If captions then look early or late, the other route is the Python package faster-whisper, which gives word timings directly. Homebrew has no package for it, so install it into a `.venv` folder inside this project (`python3 -m venv .venv`, then `.venv/bin/pip install faster-whisper`) and run it with `.venv/bin/python`. Ask Claude to write `assets/words.js` from it in the same shape, `window.WORDS={"dur": seconds, "words": [{"t": "word", "s": start, "e": end}]};`.

A phrase you time a visual to must match the printed words exactly. Whisper writes some numbers as digits ("7", not "seven"), so check the printed words before you pick a phrase. In the example page each timing has a fallback number of seconds in case the phrase is not found.

## Fonts

The templates use fonts that come with macOS, so nothing extra has to be installed; Chen's own pair is Oswald for headlines and Inter for captions, and you swap fonts by changing the `@font-face` line and the `font` lines at the top of the page's styles.

The example page uses Avenir Next Condensed Bold. The page names it in a `@font-face` line; without that line HyperFrames reports an error and may swap the font. If you want another font, use one that is installed on your Mac and name it the same way, or put the font file in the Short's `assets/` folder and load it in the page. HyperFrames also swaps some common font names for its own (Helvetica and Avenir Next become Inter, for example), so look at the preview sheet after any font change, and read the headline letter by letter to check that no letter fell back to another font.
