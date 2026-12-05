---
name: copy-a-style
description: Use when the user drops in a video whose look they like and wants that look as a reusable style for their own videos, or wants to describe a look in words and save it as a style. Triggers on "copy this style", "make a style from this video", "steal this look", "I want my videos to look like this", "study this video", "break down this Short", "how was this made", "why does this one work", "make mine like this", "add a style". Measures the video (length, cuts, words per second, dead air, colours, where text sits against the safe zones), then writes one style in three forms in styles/<style-name>/: DESIGN.md plus tokens.css for the HyperFrames style library, theme.json for the Remotion engine, and a one-page STYLE.md. Copies pacing, structure and look, never the other creator's footage, words, logos or brand.
---

# Copy a style

**Say:** "copy the style of this video: <file>." Or, with no video: "add a style by hand."

A video that worked is evidence, not a template. This skill measures how one is put together and turns its look into a style you can use on your own recordings. The style keeps the pacing, the structure and the look. Nothing from the original goes into your video.

## What it makes

One folder per style, inside the project you're working in: `styles/<style-name>/`.

- `STYLE.md`: one page in plain words. Pacing, the hook at frame 0, captions, graphics, colours and feel, and a beat sheet with timings. This is the one a person reads.
- `theme.json`: the style as numbers for the Remotion engine. Its shape is fixed (see step 6).
- `DESIGN.md` and `tokens.css`: the style in the shape Nate Herk's style library expects, so the HyperFrames engine can use it. Step 7 says how to add it to that library.

The measurements and frames from the original stay out of `styles/`. They go to `study/<style-name>/` in the kit's top folder, which git ignores, so someone else's footage never ends up in anything you share.

## What you need

- The video as a file on this computer. The person supplies it. Don't download a video from a platform for them without asking, and never one they have no right to study.
- `ffmpeg` and `ffprobe`, and `python3`. The kit already needs these. Nothing else to install for the basic run.
- For words per second: `whisper-cli` (whisper.cpp) and a model at `WHISPER_MODEL` or `~/.whisper-models/ggml-large-v3-turbo.bin`. The kit's setup already installs these. Without them the run skips the word counts and says so.
- For reading the text on screen: the safe-zone check's setup (`sh setup.sh` in the kit's `safe-zones` folder, once, Mac only). The script finds it by itself. Without it, the script guesses where text sits from sharp edges, and says so.
- Optional, for a deeper shot-by-shot breakdown: **rea-video**, a free tool by JuneYaooo (https://github.com/JuneYaooo/rea-video, Apache-2.0). It is not part of this kit and this skill works without it. See step 4.

## Ground rules, before you start

- **Borrow the shape, leave the content.** No words, footage, music, faces, voices, logos or branding from the original. The style describes how things look and move, not what was said or shown.
- **Colours are a look, not a brand.** If the original's colours are clearly a company's brand colours, shift them so the style doesn't read as that company. Keep the relationships instead: light or dark background, how strong the contrast is, one warm accent.
- **Fonts: pick a close free font or one that comes with every Mac, and say so.** Never name a paid font as if the person has it. Write in `STYLE.md` which font it looked like and which free one you picked, so they can swap it.
- **Name the style after what it looks like,** never after the creator or channel. "cream-window-pill", "dark-glow-cards", "paper-cutout-bold". Kebab case, two to four words.
- **One video is one example.** Why it worked is a guess. Write "this might be why", never "this is why".

## Steps

### 1. Pick a working name and make the folders

Watch the first frames (or skip ahead to step 3 and come back) and pick a name for the look. Tell the person the name in one line. They can rename it.

### 2. Run the measurements

From the kit folder:

```bash
python3 .claude/skills/copy-a-style/analyze_style.py "<video>" study/<style-name>
```

It takes under a minute for a Short. If you leave out the folder, it uses `study/<the video's file name>/`. It writes `analysis.json`, `frame0.png`, `contact-sheet.jpg`, one full-size frame per second in `frames/` (`s007.jpg` is second 7), and `transcript.txt`. The same video always gives the same numbers. Use `--profile ads` for a paid ad, and `--scene 0.25` if it counts too many cuts in a busy animated video (or `0.1` if it misses card swaps).

What the numbers mean:

- `pacing.cuts_per_10s` counts every clear picture change, including a card or window swapping while the rest of the frame stays. `full_frame_cuts_per_10s` counts only changes of most of the frame.
- `speech.words_per_second_while_talking` leaves out pauses before, after and between. `dead_air` lists every stretch of 0.4 s or more with no sound. `first_word_at_s` says how fast the talking starts.
- `palette.whole_video` is the most-used colours. `headline_band` and `caption_band` are the colours inside those safe-zone bands, where text colours show up. `roles_guess` is a first guess at background, text, accent and caption highlight.
- `text.by_zone` says which safe-zone band text sits in, and splits each band into kinds of text by size (a caption, a small label). `line_height_px` is the height of the box around a line, close to the type size on a 1080x1920 frame. `share_uppercase_letters` near 1 means all caps. `text_outside_safe_area` lists text that sits under the phone app's buttons.
- `skipped` says what the run couldn't measure and why.

### 3. Look at it yourself, then check every number

Open `frame0.png`, then `contact-sheet.jpg` (left to right, top to bottom, one tile per second), then the full frames either side of each cut in `pacing.cut_times_s` and any frame that looks different. You are the second measurement. For each line below, write what the JSON says and what you see. Where they disagree, trust your eyes, write the corrected value, and say in `STYLE.md` which you changed and why.

- Cuts: does each listed time match a visible change on the sheet? Any change it missed?
- Colours: is each role colour really part of the design? Skin, clothes, a product photo and screenshots are not style colours. Sample a pixel if you need to be sure (crop 2x2 pixels at a spot with ffmpeg and read the raw RGB).
- Text: where are the headline and captions, how big, what case, how many words per caption?
- Shapes: is there a face window or card? Measure its width, height and corner radius from a full frame.
- Motion: what moves between seconds? Look at two or three neighbouring frames. Note how text arrives (pops, slides, types on, word by word).
- Frame 0: what is on screen before anything moves? That frame is the thumbnail and the hook.

### 4. Optional: a deeper breakdown with rea-video

Use this when the person wants to know how each shot was made (filmed, animated, screen recording, AI), or wants the sound picked apart. Skip it for a look-only style.

If rea-video isn't installed, ask before installing it, then follow the Quick start in its README. Its free, offline mode is enough. It can also use a paid video model for a closer read; ask and say what that costs before using one. Its own docs are partly in Chinese; its commands and `--lang en` reports are in English.

Run its breakdown on the same file, into `study/<style-name>/rea/`. Read the `VIDEO.md` it writes layer by layer, starting from the top card, and open only the per-shot files you need. Use it to fill in the beat sheet and the graphics section. Where its numbers differ from `analysis.json`, look at the frames and say which you went with.

### 5. Check the look against this kit

A video that worked with its headline under the phone app's buttons is not a reason to put yours there. Compare what you saw with `safe-zones/SAFE-ZONES.md` and `EDITING-RULES.md`. The style follows the kit wherever they disagree. Write in `STYLE.md` each place you moved something and why: "the original's captions sat at y 1600, under the app's title; this style puts them in the caption band at y 1120 to 1400."

The face window has a fixed slot in the kit: the stage, y 560 to 1240, centred on x 540, about 790 px wide. If the original's window is bigger, keep its proportions and fit it to the stage.

### 6. Write the three files

Copy the templates from `.claude/skills/copy-a-style/templates/` into `styles/<style-name>/` and fill them in. Every number comes from step 3, after your corrections.

**`STYLE.md`** (template `STYLE.md`). One page, plain words, full sentences. The beat sheet gives each beat a job and a length ("promise, 0 to 2 s"), never the original's words. Paraphrase what each beat does, in general terms.

**`theme.json`** (template `theme.json`). Exactly this shape, nothing added, nothing left out, because another engine reads it:

```json
{ "name": "str", "colors": {"background": "#hex", "text": "#hex", "accent": "#hex", "punch": "#hex"}, "fonts": {"headline": "str", "body": "str"}, "headline": {"size": 0, "case": "upper|title|sentence", "weight": 0}, "captions": {"position": "bottom-strip|center", "wordsPerCaption": 0, "case": "str", "highlightColor": "#hex", "box": true}, "pacing": {"cutsPer10s": 0.0, "wordsPerSecond": 0.0}, "faceWindow": {"width": 0, "height": 0, "radius": 0}, "notes": "str" }
```

How to fill it:

- `name`: the style name.
- `colors`: `background` and `text` from the roles, checked. `accent` is the main colour that isn't text, often the second headline line or the graphics. `punch` is the small loud colour used once or twice a beat, often the caption highlight. All four are six-digit hex.
- `fonts`: the free or Mac font names you picked.
- `headline.size`: the headline's `line_height_px`, rounded, in pixels on a 1080x1920 frame. Keep it 64 or bigger (the safe-zone rule). `case`: `upper` if `share_uppercase_letters` is about 0.85 or more, `title` if most words start with a capital, else `sentence`. `weight`: 400 regular, 600 semibold, 700 bold, 800 or 900 black, by eye.
- `captions.position`: `bottom-strip` if captions sit low in the caption band (below the stage), `center` if they sit over the middle of the frame. `wordsPerCaption`: the caption kind's `words_per_line`, checked on the frames. `case`: `upper`, `title`, `sentence` or `lower`. `highlightColor`: the colour of the stressed word, or the text colour if nothing is highlighted. `box`: true if captions sit on a solid or see-through block.
- `pacing.cutsPer10s` and `pacing.wordsPerSecond`: from `analysis.json` after your corrections (`words_per_second_while_talking`).
- `faceWindow`: width, height and corner radius in pixels, fitted to the stage (step 5). If there is no face window, use 790, 680 and the card radius, and say so in `notes`.
- `notes`: one or two sentences: the font swaps, anything measured that the fields can't hold (frame 0 rule, motion feel), and what you corrected.

Then check it:

```bash
python3 .claude/skills/copy-a-style/check_theme.py styles/<style-name>/theme.json
```

To use the style in the Remotion engine, write `"theme": "<style-name>"` in the Short's `short.json`. The engine finds `styles/<style-name>/theme.json` in the kit's top folder on its own.

**`DESIGN.md` and `tokens.css`** (templates of the same names). These follow the blueprint in Nate Herk's style library (`style-library/_blueprint/` in the Herk Edit Kit), so the variable names match what his cards read: `--bg`, `--fg`, `--accent`, `--muted`, `--font-display`, `--font-body`, `--font-mono`, the four `--size-*` values, the `--ease-*` and `--dur-*` motion values, `--radius` and `--pad`. The template adds a few for this kit (`--punch`, the caption and face-window values). Keep the same colours and fonts as `theme.json`. If you pick a free Google font, keep the `@import` line at the top of `tokens.css`.

### 7. Add it to the style library (HyperFrames engine)

The style library lives in the Herk Edit Kit, not in this kit. In the Herk Edit Kit folder:

1. See which numbers are taken: `ls style-library`. Pick the next free two-digit number.
2. Make the style's folder from the blueprint: `node scripts/style-library/new-style.mjs <NN> <style-name> "<Style Name>"`.
3. Copy your `DESIGN.md` and `tokens.css` over the two in `style-library/<NN>-<style-name>/`.
4. Open that folder's `style.json` and fill in the top part: `name`, `summary`, `palette` (`bg`, `fg`, `accent` from `tokens.css`), `fonts` (`display`, `body`, `mono`), `motion` and `transitions` (one line each, from `DESIGN.md`). In `inspiration`, describe the look, not the creator ("warm paper background, framed face window, pill captions; measured from one reference video").
5. Leave `references/` empty, or put in your own sketches. Frames from someone else's video don't go in the library.
6. The blueprint's two example cards come along and already read the tokens. Build more cards when a video needs them, following the library's `GUIDE.md`.
7. Rebuild the index: `node scripts/style-library/build-registry.mjs`. It should list your style with no warnings.

### 8. Show it and stop

Show the person `STYLE.md` and a one-line summary of the numbers. Say what you corrected from the measurements and what was a guess. Ask before building any video in the style.

## Using the style on a video

- Take the person's recording and their `video-brief` (viewer, payout, headline). Say which beats their recording can fill, which it can't, and what would have to be recorded. Borrow one or two things from the beat sheet, not all of it.
- For an ad: if the person wants a winning ad's structure for their own offer, hand the beat sheet to the `swipe-to-your-ad` add-on. Its format card is the next step.
- Before anyone watches the result, compare its script with the original's transcript line by line. No shared phrasing beyond common words.

## Add your own style by hand

For people who would rather describe a look than drop in a video.

1. Ask five questions, one at a time: background light or dark, and what colour? The one accent colour, and one small loud colour for highlights? Headline font feel (condensed and bold, rounded, serif, handwritten) and case? Captions: where, how many words at a time, on a box or not? How fast: calm (about 1 cut per 10 s), steady (2 to 3) or quick (4 or more)?
2. Turn the answers into numbers with these defaults where they don't say: headline 80 px, weight 700, sentence case; captions 3 words, bottom strip, on a box; 2.5 words per second for calm talking, 3.2 for brisk; face window 790 by 680 with a 28 px radius.
3. Pick close free fonts and say which.
4. Write the same three files from the templates, fill `STYLE.md`'s beat sheet with the default Short shape (promise 0 to 2 s, proof, the how, payoff, end), and say in `notes` that the style was described, not measured.
5. Run `check_theme.py`, then step 7 if they use the HyperFrames engine.

## Hard rules

- **Borrow the shape. Leave the content.** No footage, frames, words, music, faces, voices, logos or branding from the original in the style folder or in any video made with it.
- **Keep the study files out of anything shared.** `study/` holds someone else's frames and words. Never copy them into `styles/`, the style library, or a published video.
- **No claim the person can't back,** even if the original made it.
- **The kit's safe zones and editing rules win** over what the original did.
- **Say what you didn't measure.** Anything listed under `skipped`, or anything you judged by eye only, gets a line in `STYLE.md`.
