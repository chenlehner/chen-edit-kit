# Chen Edit Kit: read this first

`CLAUDE.md` and `AGENTS.md` hold the same guide. Keep them the same. Skills live in `.claude/skills/` (Claude Code); `sh scripts/sync-skills.sh` copies them to `.agents/skills/` for Codex.

This kit turns recordings of a person talking into finished vertical Shorts. It has two engines:

- **HyperFrames**, through Nate Herk's Herk Edit Kit in `engines/herk-edit-kit/` (installed from his GitHub by the setup). It is the main engine: cutting dead air and mistakes, finding the story, motion cards from his style library. The kit's own Shorts template for it is `engines/hyperframes/`.
- **Remotion**, in `engines/remotion/` (optional). Same inputs, same layout, graphics drawn in React.

When this file disagrees with the Herk kit's defaults, this file wins. The person's own brief wins over both. If the person hasn't run setup yet, follow `SETUP-FOR-CLAUDE.md` first.

## Skills in this kit

| Need | Skill |
| --- | --- |
| Find the moments worth making in one recording or a whole folder of workday recordings, and write the morning list | `find-clips` |
| Decide who a video is for, what they get, and the headline, before anything is built | `video-brief` |
| Take apart a video the person likes and turn its look into a reusable style | `copy-a-style` |

For the edit itself, use the Herk kit's skills: `short-form-edit` for Shorts, reels and short ads, `edit-video` for long-form, `style-library` to pick or add styles. Its `CLAUDE.md` lists the rest.

## Before any edit

1. Read `EDITING-RULES.md`, then `MY-RULES.md` if it exists (the person's own notes; where the two disagree, theirs win). Rules are hard; defaults can be broken on purpose, and you say so in `VERIFY.md` when you do.
2. Read `engines/herk-edit-kit/CLAUDE.md`, then the Herk kit skill for the job. Where a Herk skill says to run `transcribe-elevenlabs.mjs`, run `scripts/transcribe-local.mjs` instead (same output, free, nothing uploaded).
3. If `BRAND.md` exists in the top folder, read it. If the person named a style, read it in `styles/<name>/` (made by `copy-a-style`) or in the Herk kit's style library.
4. If no headline is picked yet, run `video-brief` and wait for the pick. No honest payout for the viewer means nothing gets built.
5. Pick the engine. If the person didn't say, ask once: HyperFrames or Remotion. Don't switch engines in the middle of a video, and if the person is testing something (length, look, engine), change only that one thing between videos.
6. For vertical Shorts on HyperFrames, copy `engines/hyperframes/` into `engines/herk-edit-kit/video-projects/<new name>/` and follow its `README.md`. On Remotion, follow `engines/remotion/README.md`. `engines/plain/` is the older, simpler style without HyperFrames. Give each Short its own visual. Don't reuse one layout for every video.
7. Lay every vertical video out on `safe-zones/SAFE-ZONES.md` before placing anything.
8. If the person uses the review board (a `Videos` folder made from `review-board/`), start the session by running `_tools/board.py` inside their `Videos` folder and work the open notes first.

## Hard rules

- **Never cut with bare ffmpeg commands typed one at a time.** Every edit goes through the engines' tools or a build script saved in the project folder, so it can be re-run, checked and changed. Ad-hoc commands leave no record of what was cut and why.
- **Preserve the raw files.** Each stage writes a new file. Never overwrite a source.
- **Transcribe locally by default** (whisper.cpp, free, nothing uploaded). Ask before any paid or uploading service, and say what it costs.
- **Never print, copy or paste the contents of a `.env` file or any key.**
- **Webcam and voice only, unless the screen is the person's own to show.** Never show a client's or employer's screen, sidebar, chat, inbox, dashboard or file name, even for a frame. Rebuild anything visual as an example card with made-up content, marked "Example recreated for this video".
- **Cut names that shouldn't be there** (clients, customers, employers, anyone who hasn't agreed) out of the audio, then re-transcribe the final and search it.
- **Headlines and cards make no claim the person can't back.** If a number appears, ask where it comes from.
- **A copied style copies the look, never the other creator's footage, logos, brand or words.**
- **Never publish, upload or send a video** unless the person asks for that exact action.

## Before the person reviews anything

Run all of these, then write `VERIFY.md` in the project folder with the results and with what you did not check.

1. Measure loudness and true peak on the exported file (about -14 LUFS, true peak below -1 dBFS).
2. Re-transcribe the final. Compare it with the intended words and the captions, word by word. Search it for names that shouldn't be there.
3. Re-hear the first and last 2 seconds of every piece and 4 s either side of every join. A changed first word means a clipped start.
4. Make frame strips across every cut and a sheet with a frame from every shot. Look at them: captions clear of faces, no private screens, no black or frozen frames, frame 0 headline readable on its own and naming a payoff.
5. Vertical videos: run `safe-zones/safezone.py` on the final file. It reads every word on screen and lists any that sit under the phone app's buttons. Look at the sheet it writes for faces and pictures in those areas, which it can't read.
6. Hand the sheets and the cut to a fresh reviewer (a subagent or new session that didn't make the edit) and fix what it finds.
7. Say plainly what was not checked, especially if nobody has listened by ear.

## After the person's notes

Fix the edit. Then sort each note: a defect, fact or privacy issue becomes a rule (with its why and a check); a matter of taste becomes a default. Write both in `MY-RULES.md` in the top folder, in the same format as `EDITING-RULES.md`, and create it if it doesn't exist. Never edit `EDITING-RULES.md` itself: it comes with the kit and gets replaced on update. Ask before adding a note.
