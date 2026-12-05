# Safe zones: where things can go on a vertical video

Every 1080×1920 video (Shorts, Reels, TikTok) is laid out on this template before anything is placed, and checked against it after the render. The numbers live in `zones.json`. This file explains them.

## Why

The phone app draws its own buttons and labels on top of your video. I watched two of my Shorts on my iPhone in the YouTube app in November 2026. The headline sat under the phone's camera and the search and menu buttons. The like, comment and share buttons covered words on the right. The channel name, the video title and the Share bar covered the captions and labels at the bottom. A loose rule such as "keep text between y 200 and y 1600" let all of that through.

## Where the numbers come from

- **Measured on my iPhone in the YouTube app, November 2026.** I matched phone screenshots against the original video frames. The app shows the video from the very top of the screen and cuts about 43 px off each side. In frame pixels, the status bar, camera and back, search and menu buttons cover y 0–254. The like, comment and share column covers x 900 and up, from y 1040 down. The avatar, channel name, title and Share bar cover everything below y 1533.
- **Google's own YouTube vertical-ad safe zone** (read from the image on Google Ads Help, answer 9128498): keep clear 288 px at the top, 672 px at the bottom, 48 px on the left and 192 px on the right.
- **Instagram Reels and TikTok.** Neither Meta nor TikTok prints numbers for organic posts on its help pages. Meta only says to keep the bottom 40% of a Reels ad free of text and logos, and TikTok offers download files. Third-party measurements agree within about 50 px. Reels covers roughly 220–270 px at the top, 420 px at the bottom and 120–130 px on the right. TikTok covers roughly 130–220 px at the top, 420–480 px at the bottom and 120–140 px on the right, and its button column starts higher, around the middle of the screen. These numbers are not first-hand. Re-measure from a phone screenshot before you rely on them (the method is at the bottom of this file).

The **organic** profile below is the strictest of the three platforms for organic posts. The **ads** profile is Google's ad zone, for paid placements.

## The template (organic, 1080×1920)

| Zone | Pixels | What goes there |
|---|---|---|
| Top band | y 0–290 | Background only. Status bar, camera, search and menu, Instagram and TikTok tabs. |
| **Headline** | y 300–560, x 90–990 | The on-screen headline. Two lines at most, type 64 px or bigger. |
| **Stage** | y 560–1240, centred on x 540 (a 790 px window or card sits at x 145–935) | Cards, screenshots, diagrams, the face window, B-roll. Text inside a card stays left of x 880 from y 700 down. |
| **Captions** | y 1120–1400, centred on x 540, no wider than x 200–880 | Captions and short labels. Never over the face. |
| Right rail | x 880–1080, y 700–1420 | Background only. Like, comment, share, remix, sound. |
| Bottom band | y 1420–1920 | Background only. Name, title, sound, Share bar, progress bar. |
| Side edges | x 0–90 and 990–1080 | Background only. Phones crop about 43 px per side. |

Rules that go with it:

- **Anything the viewer has to read stays inside x 90–990, y 290–1420, and left of x 880 from y 700 down.** Background colour, texture and footage that means nothing can fill the whole frame.
- **The stage is centred on the frame (x = 540).** The face window, the example cards and the captions share the headline's centre line. Do not slide the stage left to dodge the like and share buttons. The x 880 limit is for text, not a box to fill: a face window or a picture may run to about x 935, as long as the head and every word in it stay left of x 880 below y 700. A 790 px window sits at x 145–935, the same distance from both sides.
- **Small text counts.** Credits, "Example recreated for this video", name tags and disclaimers go inside the safe area, right under the thing they belong to, 28 px or bigger. They never go in a corner or the bottom band.
- **The face window sits in the stage, centred**, with the whole head and chin inside it (see `EDITING-RULES.md` in the kit's top folder). A name tag on the face window sits inside the window.
- **No logos or handles.** The platform already shows the name.
- **Landscape (1920×1080) versions** have no buttons drawn over them on YouTube. Keep 5% margins.

## Paid ads (profile `ads`)

Text stays inside x 90–888, y 290–1248. These are Google's numbers, with the left side widened for the phone's side crop. Centre the stage on x 540 here too.

## How to use it

The check works on a Mac only, because it uses the Mac's built-in text reader. The template table, the rules and the two overlay pictures work on any computer.

1. **Once per computer:** in Terminal, go into the kit's `safe-zones` folder and run the setup. It installs what the check needs into a `.venv` folder beside the script, so nothing is added to the rest of your Mac, and it redraws the two overlay pictures. You also need `ffmpeg` installed.

```bash
sh setup.sh
```

2. **Before placing anything:** lay the composition out on the bands above. In HyperFrames or Remotion, drop `overlay-organic.png` (1080×1920, see-through) in as the top layer while you draft, and remove it before the final render.
3. **After every render:** run the check and look at the sheet. From inside the `safe-zones` folder the command is:

```bash
.venv/bin/python safezone.py path/to/final.mp4
```

From any other folder, give both files with their full path. The Shorts templates' `verify.py` does this for you: it finds the kit's top folder on its own when the project sits in `engines/herk-edit-kit/video-projects/`, and takes `--kit` followed by the kit's top folder if you keep the project somewhere else.

The check reads every word on screen and lists any text in a no-go zone with its times. It ends with exit code 1 if it finds any. Pass or fail, it always writes `safezone-sheet.png` into a new folder beside the video (named after the video, ending in `_safezone`): twelve frames from across the video with the zones drawn on, and each problem word boxed in red. Add `--profile ads` for paid placements, or `--fps 1` for a faster pass.

The check reads text only. Look at the sheet yourself for faces and pictures in the no-go zones, and to see that the stage is centred.

## Re-measuring a platform

1. Post a video, open it in the app on your phone and take a screenshot.
2. Ask Claude to match the screenshot against the same frame of your original video. Claude resizes the frame until it lines up with the screenshot, which gives a scale and an offset.
3. Convert each button or label the app draws into frame pixels with `frame = (screen + offset) / scale`.
4. Update `zones.json` and the table in this file, with the date, then run `sh setup.sh` again so the overlay pictures match.

In `zones.json`, `text` and `right_rail` are what the check flags. The `bands` are only drawn on the overlay and the sheet as a guide.
