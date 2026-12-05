# Shorts engine: Remotion

This folder builds the same vertical talking-head Short as the HyperFrames engine, but with Remotion, a tool that turns React code into video. It uses the same inputs: the camera picture and the voice that `cut.py` makes, and the word timings that `words.py` makes. The layout is the same too: a headline at the top, a big window with your face in the middle, captions in your exact words in a strip under it, a made-up example visual that cuts in over the face and back out as you speak, and a hard cut at the end with no sign-off.

The point of having both engines is that you can build one Short in each and compare them. The bakery example in `example-short/` is the same Short as the one in the HyperFrames folder, built here in Remotion.

## When to pick this one over HyperFrames

Try both on one Short and keep the one you like working with. Here is what is different, so you know what to look for.

- HyperFrames builds each Short as a web page with its own animation code. Remotion builds each Short from a small settings file (`short.json`) plus a visual written as a React component. If you like changing a settings file and letting the rest stay fixed, you may prefer Remotion. If you like one page that holds everything for a Short, you may prefer HyperFrames.
- Remotion Studio lets you scrub through the Short in your browser before you render.
- Remotion does not need the Herk Edit Kit. It needs Node.js and its own setup, below.
- Remotion has a license with a paid tier (see the end of this file). HyperFrames does not.

Neither one is better for every Short. Watch both results with the sound on and decide.

## What you need

- A Mac. The fonts and the test voice come from macOS.
- Node.js 22 or newer, from https://nodejs.org.
- ffmpeg, Python 3 and whisper.cpp, the same as for the HyperFrames engine. Its README explains how to get them and the whisper model.
- The safe-zone check, set up once, as explained in `safe-zones/SAFE-ZONES.md`.

Then run the one-time setup from inside this folder. It installs the exact Remotion version this engine was tested with (4.0.547) and the browser Remotion renders with:

```bash
./setup.sh
```

## Files

- `setup.sh`: the one-time setup.
- `preview.sh`: opens Remotion Studio with a Short, or makes a sheet of still frames.
- `render.sh`: renders a Short, puts the voice back on exactly as `cut.py` levelled it, and copies the finished file to the folder you name.
- `themes/default.json`: the look of the bakery example (colours, fonts, headline size, captions, face window size). Another theme in the same shape can go next to it. A style made with the `copy-a-style` skill stays in the kit's `styles/` folder, and `short.json` can name it there directly.
- `example-short/short.json`: the bakery example's settings. `example-short/script.txt` holds the words it is meant to say.
- `src/`: the code. `src/Short.tsx` lays out the Short. `src/visuals/` holds one file per example visual, and `src/visuals/index.ts` lists them by name.
- `tools/prepare.mjs`: run for you by `preview.sh` and `render.sh`. It checks the files, copies the picture and voice into `public/`, and prints when each beat happens.

## What goes in short.json

- `headline`: one or two lines. The second line is drawn in the theme's accent colour. Two lines at most, short enough to fit on one line each.
- `visual`: the name of the Short's example visual, as listed in `src/visuals/index.ts`.
- `beats`: the moments in the Short, each tied to a phrase you say. `at` is the phrase, written as the printed words have it. `fallback` is the second to use if the phrase is not found. `cut` is `"in"` to put the visual over the face or `"out"` to go back to the face. `name` lets the visual start one of its own animations at that moment. `nth` picks a later time the phrase is said (1 means the second time).
- `exampleLabel`: the line inside the card that says the visual is made up, for example "Example recreated for this video". Leave it out only if the visual shows nothing that stands in for a real screen.
- `keyWords`: words drawn in the highlight colour in the captions.
- `face`: where your face sits in the camera picture and how big it is. `x` is across (0 to 1080, 540 is the middle), `y` is the middle of your head down the picture (0 to 608), and `zoom` makes the head bigger. Aim for a head about 450 pixels tall with the whole head and chin inside the window.
- `theme`: a theme name from `themes/`, a style name from the kit's `styles/` folder, or a path to a theme file. For a style name, the engine reads `styles/<name>/theme.json` in the kit's top folder, which it finds by going up from the Short's folder to the first folder that holds `safe-zones/`. A name in `themes/` is used first if both exist.
- `assets`: the folder that holds `cam.mp4`, `voice.wav` and `words.js`. It is `assets` inside the Short's folder unless you change it.

## One Short, from recording to finished file

1. Try the whole chain once with the made-up recording. In the HyperFrames engine's folder, run `./make-test-recording.sh`, then `python3 cut.py example-short` and `python3 words.py example-short`. Copy `cam.mp4`, `voice.wav` and `words.js` from its `example-short/assets/` folder into this folder's `example-short/assets/`. Then run steps 7 to 9 below with `example-short`. If you get a finished video of about 19 seconds, your setup works.
2. Put your recording where the HyperFrames engine's `config.json` points, and set `camera_crop` there, as its README explains.
3. Pick the moment and put its keep ranges in the HyperFrames engine's `shorts/specs.json`, strongest line first, ending right after the payoff line.
4. Cut it and time the words there: `python3 cut.py sign-on-the-tray`, then `python3 words.py sign-on-the-tray`. Read the printed words against what you said.
5. Make a folder for the Short here, for example `sign-on-the-tray/`, with an `assets/` folder inside. Copy `cam.mp4`, `voice.wav` and `words.js` from the HyperFrames Short's `assets/` folder into it. Write the words you meant to say into `sign-on-the-tray/script.txt`.
6. Build the Short. Tell Claude what the Short is about, give it the printed words, and ask for a new visual in `src/visuals/` and a `sign-on-the-tray/short.json`, using the bakery example as the pattern for the structure only. Every Short gets its own visual: ask Claude for two or three different ideas first. Do not copy the bakery shelf and change the words.
7. Look before rendering: `./preview.sh sign-on-the-tray 0,4,8,12,16` (the numbers are seconds) makes `out/preview-sign-on-the-tray.png`. Or run `./preview.sh sign-on-the-tray` with no seconds to open Remotion Studio in your browser and scrub through it. Check that the head is big and whole inside its window, that nothing overlaps, that each beat line it prints says a time and not "NOT FOUND", and that the visual changes when the words do.
8. Render: `./render.sh ../../renders sign-on-the-tray`. The first part is the folder the finished file goes to, here the `renders` folder in the kit's top folder. The finished file is `renders/sign-on-the-tray.mp4` in the kit's top folder. It prints the loudness, which should be about -14 LUFS, because the voice is put back exactly as `cut.py` levelled it.
9. Check it: run the safe-zone check on the finished file (`safe-zones/SAFE-ZONES.md` has the command), look at the sheet it writes, and watch the video with the sound on. The HyperFrames engine's `verify.py` reads that engine's page, so it does not check a Remotion Short's captions; compare the captions with `script.txt` yourself.

## Where things sit (safe zones)

The layout is the same as the HyperFrames engine's and passes `safe-zones/safezone.py`. The headline sits in y 300 to 560. The face window and the example card share one box centred on x 540, starting at y 560, sized by `faceWindow` in the theme (790 by 660 in the default theme, so x 145 to 935). Captions sit in a strip at y 1250 to 1390, x 200 to 880, and never over the face. The "Example recreated for this video" line sits inside the card under the visual, at 28 pixels. If you make the face window bigger in a theme, run the safe-zone check again.

## Themes

A theme sets the colours (`background`, `text`, `accent` for the second headline line, `punch` for highlights inside a visual), the fonts, the headline size, case and weight, the captions, the pacing and the face window. For captions, `position` is `"bottom-strip"` (the strip under the stage) or `"center"` (centred in the space between the face window and y 1400; captions never go over the face). `box` draws the dark strip behind them. `case` is `"upper"`, `"lower"` or anything else for the words as heard. `pacing` is not enforced: `preview.sh` and `render.sh` print how many cuts per 10 seconds and words per second the Short has, next to what the theme aims for. Words per second is measured while talking, the same way the `copy-a-style` skill measures it: the words, divided by the time from the first word to the last, less every pause of 0.4 seconds or more. So the number for your Short and the number in a style made from another video can be compared directly.

Use fonts that come with macOS, such as Avenir Next Condensed, Futura or DIN Condensed, so nothing has to be installed. Name the font exactly as macOS does. After a font change, look at the preview sheet and read the headline letter by letter to check that no letter fell back to another font.

## License

Remotion is free for individuals and for companies of up to 3 people. Anyone working at a bigger company needs a paid seat, currently $25 a month per person. The details are at https://www.remotion.dev/license.
