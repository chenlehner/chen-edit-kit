---
name: find-clips
description: Use when the user wants to know which moments in their recordings are worth turning into Shorts or a longer video. Works on one recording ("find clips in this", "what's in this recording", "any Shorts in this", "mine this recording") or on a whole folder of workday recordings, every night ("find clips in my recordings", "go through today's recordings", "nightly clips", "set up the nightly clip finder", "morning list"). Transcribes on the user's own computer, fixes the stretches where the transcriber got stuck, leaves out anything private, and writes a short dated morning list of ranked ideas the user answers yes or no. Builds nothing and uploads nothing.
---

# Find clips

**Say:** "find clips in <file>," or "find clips in my recordings" for every new recording in the folder.

The idea: you record your screen and webcam while you work, all day. Each night Claude goes through every new recording, finds the few moments worth turning into a Short, leaves out anything private, and writes a short list. In the morning you answer yes or no to each idea, which takes about 30 seconds.

Most recordings hold two or three moments worth a video and hours that aren't. This skill finds the moments and says why each one is worth making. It never edits, never uploads, and never moves, renames, changes or deletes a recording.

The helper scripts are in this skill's `scripts/` folder. `scripts/README.md` says what each one does. Below, `<scripts>` means that folder.

## The clips folder

Everything this skill writes goes in one folder the user picks, called the clips folder here (the default is the `clips` folder in the kit's top folder, which updates never touch). Nothing is ever written into the recordings folder.

- `settings.txt`: where the recordings are, and the start date. Recordings made before the start date are never looked at, so years of old files are not dug up. It is made the first time, with the recordings folder the user named and today as the start date. There is no default recordings folder.
- `recordings-ledger.md`: one line per recording: `done`, `skipped` (with the reason) or `failed` (tried once more on the next run; a second failure turns it into `skipped`). A recording is never read twice.
- `transcripts/`: the transcripts, the fixed copies and the clean copies.
- `clip-ideas/YYYY-MM-DD.md`: the morning list, one file per day.
- `logs/`: what the nightly run did.

The first time, ask the user which folder to use as the clips folder and which folder their recordings land in. Don't list or open any folder before they answer. Ask whether they want older recordings looked at too; if so, change the start date in `settings.txt` after step 1 makes it. Then go on.

## Step 1. List what's new

The first time: `node <scripts>/scan.mjs --project "<clips folder>" --recordings "<recordings folder>"`. This writes the recordings folder into a new `settings.txt`. After that: `node <scripts>/scan.mjs --project "<clips folder>"`. With no `settings.txt` and no `--recordings`, it stops and says a recordings folder is needed. It never guesses one.

It lists every recording not yet in the ledger as `done` or `skipped`, oldest first. A `failed` one comes back for one more try. Subfolders of the recordings folder are left alone.

A recording changed in the last 30 minutes is left for the next run, because it may still be recording, so a file you just made won't show up yet.

For a single recording the user named, skip this step and use that file.

## Step 2. Transcribe and fix the stuck stretches

`sh <scripts>/nightly-prep.sh "<clips folder>"`

This does the free, mechanical part for every new recording, oldest first, with no Claude messages used. It transcribes on this Mac with whisper.cpp, then runs the loop fixer, then lists the places that sound private. A long recording takes a while (very roughly a few minutes per hour of video on a recent Mac), so run it in the background and wait. If the nightly timer already ran it, the files are there and it skips past them.

Why the loop fixer matters: over long quiet stretches, the transcriber often gets stuck. It writes "Thank you." over and over, repeats one sentence for twenty minutes, or leaves a long hole where people were talking. `fix-loops.mjs` finds those stretches with fixed rules and transcribes just those stretches again in 3-minute pieces, with the setting that causes the looping turned off. Quiet pieces get no words. It writes `<name>.fixed.json` and a readable `<name>.fixed.txt`, where each line shows its start and end time, and lists every fix it made. Always read the fixed copy, never the first transcript.

To do one recording by hand instead: `node <scripts>/transcribe.mjs "<recording>" --output "<clips folder>/transcripts/<name>.json"`, then `node <scripts>/fix-loops.mjs "<clips folder>/transcripts/<name>.json" --recording "<recording>"`, then `node <scripts>/privacy.mjs flag "<clips folder>/transcripts/<name>.fixed.json"`.

Never use a paid or uploading transcription service without asking first and saying what it costs.

If a step fails, write the recording in the ledger as `failed` with the error in a few words, and go on to the next one.

## Step 3. Decide what is off-limits, before looking for ideas

Read `<name>.privacy-flags.txt` first and check every place it lists. It only catches words, so then read the whole fixed transcript, and look at the screen. `node <scripts>/frames.mjs "<recording>" --out "<clips folder>/transcripts/<name>_frames" --every 5` saves one picture every 5 minutes, and `--at 12:10,12:40` saves pictures at chosen times. Look at a picture inside every stretch you might suggest.

These are off-limits. Never suggest a clip from them:

1. **Other people's voices,** unless the user has said that this person agreed. That covers calls, meetings, a colleague in the room, and someone else's video or podcast playing. The transcriber doesn't separate speakers, so watch for the signs: answers to questions, "can you hear me", a call window on screen. The user's own words to Claude or to the room are fine.
2. **Private and family calls,** the whole stretch, the user's half too.
3. **Personal searches and browsing:** travel, shopping, health, money, dating, home, anything the user would not show a stranger.
4. **Passwords, sign-in pages, account, payment and settings screens.** Also note their times in the ledger, so an editor never uses a frame from them.
5. **A client's or employer's screen, name, numbers or files.** The only way such a moment can become an idea: the point still works when the screen is rebuilt as a made-up example card, marked "Example recreated for this video", and no real name is said. Say that on the idea ("Needs: the dashboard recreated as a made-up example"). If the point only works with the real thing, leave it out.

When unsure, leave it out and say so in the ledger note ("unsure: possible client call at 40:00"). The user can say yes later.

Then remove the off-limits stretches and read only what is left:

`node <scripts>/privacy.mjs cut "<clips folder>/transcripts/<name>.fixed.json" --off "12:00.4-18:30.2=private call" --off "56:50.1-end=personal search"`

Each line of the fixed copy starts with its start and end time to a tenth of a second, like `[12:00.4–12:07.9]`. Give each stretch from the start of its first line to the end of its last line, copied from those times, with a short reason. A word is left out when its middle falls inside the stretch, so a word that only touches the edge stays and nothing inside leaks. It writes `<name>.clean.txt`, in the same start-and-end form, where each removed stretch is one marker line saying it was left out and why. Look for ideas only in the clean copy. If nothing is off-limits, read the fixed copy.

If the whole recording is off-limits, write it in the ledger as `skipped` with the reason (for example "private call with a friend, other person's voice") and don't read it for ideas.

## Step 4. Read the whole thing before picking anything

Look for these, in this order of value:

1. **A teaching moment.** The person explains why something works, corrects a mistake, or gives a rule someone else could use today.
2. **A candid moment.** A real reaction, a pushback, a "that's wrong, and here's why."
3. **A before and after.** Something was bad, one change was made, it got better.
4. **A step-by-step walkthrough.** Lowest value for Shorts. Keep it for a longer video.

Skip any moment that only makes sense if the viewer was in the room. Skip moments where the user is replaying or re-recording a video they already made. Long stretches of quiet typing hold nothing, so move on.

Before writing the list, read the morning lists from the last 14 days in `clip-ideas/`. Don't suggest an idea the user already answered, and don't suggest the same point again from a newer recording unless it is clearly better. Say so if you replace one.

## Step 5. For each idea, write this

- **Working title** in plain words.
- **Short or long**, the recording's file name, and the start and end times.
- **Cold open:** the single strongest line anywhere in the clip, quoted exactly from the transcript with its time. People build up to their best line, so the first thing said is rarely it. The edit opens on this line and then goes back to the setup. If the first line really is the strongest, say so.
- **Who it's for and what they get:** one viewer, and what they can do after watching, in one breath. If there is no honest payout in the recording, leave the idea out.
- **Send test:** who a viewer would forward it to, and what they'd type with it ("send to my copywriter: make Claude do this"). If you can't name anyone, leave the idea out.
- **Headline starts:** two or three starting points for the text on frame 0, unranked. The `video-brief` skill writes the full set once an idea is picked. Each one promises the viewer something. Use the words the person said where you can. Never claim a result the clip doesn't show.
- **35 seconds or less?** Can a cut that short still carry the payoff? Yes or no.
- **Needs:** anything that has to happen before it can be built, such as a screen recreated as a made-up example, or a name cut. "Nothing" is a fine answer.

## Step 6. Write the morning list

One file per day: `<clips folder>/clip-ideas/YYYY-MM-DD.md`, dated the morning it's read. If the file already exists, add to it. At most five ideas, ranked best first. Rank by these, in order: the payout is clear, someone would forward it, the cold open is sharp, the screen shows it working, and nothing has to be recreated. Leave out everything below the top five, and never pad the list to reach five.

Write it so the user can decide each idea from its block alone, in a few seconds:

```markdown
# Clip ideas · 2026-12-04

From 3 new recordings (5 h 10 min in all). Write yes or no after each idea.

## 1. Make Claude research before it drafts
**Make it?** ___
- **From:** `2026-12-03 09-00-00.mov` 12:10–12:48 · Short, fits in 35 s: yes
- **Cold open:** "If it skips the research, the draft is generic every single time." (12:31)
- **For:** someone who writes with Claude and gets bland drafts · **They get:** one line to add before any draft
- **Send test:** to their content writer: "make Claude do this first"
- **Headline starts:** Tell Claude this before it writes anything / Why your Claude drafts sound generic
- **Needs:** nothing

## Left out
- `2026-12-03 14-00-00.mov` 05:00–23:30: private family call.
- `2026-12-03 16-20-00.mov`: no moments worth making, mostly quiet typing.
```

The **Left out** part names every off-limits stretch and every recording with nothing in it, one line each, so the user can see nothing was missed.

If nothing passes the payout and send tests, the file says "Nothing worth making from last night's recordings." and still lists what was left out. That is a good result. Don't stretch a weak moment into an idea.

## Step 7. Update the ledger

For every recording you looked at:

`node <scripts>/ledger.mjs --project "<clips folder>" "<file name>" done "2 ideas in clip-ideas/2026-12-04.md; off-limits 05:00–23:30 (private call); loops fixed 30:00–55:00"`

Use `skipped` with the reason when the recording was left out whole, and `failed` with the error when something broke. A skipped or failed line must have a reason. Writing a line again replaces the old one, so a recording that failed last night and worked tonight ends up with one `done` line.

## Step 8. Report back

Three lines: how many recordings were looked at, how many ideas made the list, and where the list is. Mention anything that failed.

## Running it every night

The Mac has to be awake for any of this to run on your own computer. A sleeping Mac misses the run, and the next run picks up every recording it missed, oldest first, because the ledger says which are new. A laptop with its lid closed is asleep.

**The Claude desktop app's scheduled tasks (preferred).** This runs on your Mac, with your files. In the desktop app's Code tab, click **Scheduled**, then **New task**. Turn on **Only on this computer** (under Advanced settings if it's there), pick your clips folder as the local folder, set it to **Daily** at a time after you stop recording (for example 1:30am), and write: "Run the find-clips skill on every new recording. Write today's morning list. Never upload, post, send, move or delete anything." Then click **Run now** once and choose "always allow" for each permission it asks for, so the nightly runs don't stall waiting for you. The app must be open and the Mac awake at that time. To stop the Mac sleeping when idle, turn on **Keep computer awake** in the app's settings. If the Mac was asleep, the app starts one catch-up run when it wakes. You can also ask Claude in the desktop app to "set up the nightly clip finder as a scheduled task" and it will make the task for you.

**A Mac timer (launchd), if you don't use the desktop app.** `sh <scripts>/schedule-mac.sh on "<clips folder>"` sets a timer that runs the transcribing and loop fixing every night at 1:30am, for free. Add a time and `--then-claude` (`sh <scripts>/schedule-mac.sh on "<clips folder>" 01:30 --then-claude`) to also start Claude Code with no window afterwards and write the morning list. That part uses your Claude plan and needs Claude Code installed. If the Mac is asleep at that time, macOS runs it when the Mac next wakes. If it is shut down, that night is skipped. `sh <scripts>/schedule-mac.sh off` removes it. The log is in `<clips folder>/logs/`.

A good mix: the Mac timer does the slow transcribing at 1:30am, and the desktop app's scheduled task does the reading at 4am, when the transcripts are ready.

## What happens next

The user writes yes or no after each idea. For each yes, run the `video-brief` skill to settle the viewer, payout and headline before anything is built. A no is final, so don't suggest that idea again.
