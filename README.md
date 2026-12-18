# Chen Edit Kit: edit your Shorts with Claude

> **Get the setup steps on one page:** [chenlehner.com/edit-kit](https://chenlehner.com/edit-kit?utm_source=github&utm_medium=edit-kit&utm_campaign=edit-kit). Free, and you'll get my notes as I keep building the kit.

*From Chen Lehner · chenlehner.com*

This is the setup I use to turn recordings of me talking into finished vertical Shorts with Claude. It finds the moments worth making, writes the headline, cuts, adds captions and motion graphics, levels the sound, checks the result, and keeps every note I give so I never give it twice. You stay the person who says yes or no.

Three Shorts made with this kit. Click one to watch it on YouTube.

| [![Alex Hormozi's Starving Crowd](https://img.youtube.com/vi/lKPVNohEWQk/hqdefault.jpg)](https://youtu.be/lKPVNohEWQk) | [![Fable 5.2 without burning tokens](https://img.youtube.com/vi/pMkAiwZOlJQ/hqdefault.jpg)](https://youtu.be/pMkAiwZOlJQ) | [![A Claude prompt to plan tomorrow](https://img.youtube.com/vi/jm0YvuII_LA/hqdefault.jpg)](https://youtu.be/jm0YvuII_LA) |
|:-:|:-:|:-:|
| Alex Hormozi's Starving Crowd | Fable 5.2 without burning tokens | A Claude prompt to plan tomorrow |

## What you get

| Piece | What it does |
|---|---|
| **Find clips** | Reads one recording, or every new recording in a folder, and writes a short morning list of moments worth making. Each idea has timestamps, the line to open on, who it's for and what they get. It skips private calls and other people's screens, and keeps a ledger so nothing is read twice. |
| **Video brief** | One viewer, what they get, who they'd send it to, and headline options. Stops a video that isn't worth building before any work goes into it. |
| **Copy a style** | Drop in any video you like. It measures the pacing, cuts, captions and colours, and saves the look as a style you can build with. It copies the look, never the other creator's footage, brand or words. |
| **Two engines** | Build the same Short with HyperFrames (graphics in HTML, through Nate Herk's kit and his style library) or Remotion (graphics in React). Try both and keep what looks better to you. |
| **Editing rules** | Every note I've given Claude on an edit, with the reason and a check. Claude reads it before it cuts. Your own notes go in your own rules file, which wins where the two disagree. |
| **Safe zones** | A layout that keeps your words out from under the phone app's buttons, and a check that reads every frame for text that got covered. |
| **The checks** | Claude re-listens to the finished file, measures the sound, looks at every cut and has a fresh session review it before you watch. |
| **Review board** | One card per video. You leave notes on the card, Claude answers under them. Works best in Obsidian. |
| **Two add-ons** | A testimonial montage builder, and a way to rebuild a winning ad's structure for your own offer. |

## What you need

- **A Mac.** Everything here is written and tested on a Mac. It has not been tried on Windows.
- **Claude Code** (in the terminal or the Claude desktop app's Code tab) on a paid Claude plan. Codex works too: the skills are mirrored for it.
- **Time for downloads** the first time. One of them is 1.6 GB.
- **No paid tools and no keys.** Transcription runs free on your own Mac and nothing is uploaded.
- **Remotion is optional,** and it's free for you on your own or in a company of up to 3 people. In a bigger company, each person who makes videos with it needs a paid seat (currently $25 a month): https://www.remotion.dev/license . The HyperFrames engine has no such cost.

## Install

Open the Terminal app and run:

```sh
git clone https://github.com/chenlehner/chen-edit-kit.git
cd chen-edit-kit
claude
```

Then say:

> Read SETUP-FOR-CLAUDE.md and set this kit up with me.

Claude checks your Mac, installs what's missing with your OK, downloads Nate Herk's Herk Edit Kit into `engines/`, sets up Remotion if you want it, and builds one test Short from a made-up clip so you can see it work before you use your own footage. You'll be asked for your Mac password once, by your own computer, if a tool called Homebrew isn't installed yet.

If you'd rather do it by hand, every step is in `SETUP.md`. To see what your Mac already has without changing anything, run `sh scripts/check_setup.sh`.

## Get updates

```sh
git stash
git pull
git stash pop
```

The two `stash` lines set aside any change you made to the kit's own files and put it back after the update. If `git stash pop` reports a conflict, ask Claude to sort it out.

Your own files (your styles, `BRAND.md`, `MY-RULES.md`, your clip lists and ledger) are never tracked by the kit, so an update never overwrites them. Nate's kit updates on its own schedule: `cd engines/herk-edit-kit && git stash && git pull && git stash pop && npm ci`.

## How a Short gets made

1. **You record.** Your screen and webcam while you work, or just you talking.
2. **Find clips.** Claude transcribes it on your Mac and lists the moments worth making. Point it at a folder and it can do this every night.
3. **Video brief.** For the one you pick: who it's for, what they get, and headline options.
4. **Build.** Claude cuts it on the safe-zone layout in the engine and style you pick, opening on the strongest line and ending right after the payoff.
5. **Checks.** Sound, every cut, every caption, anything private on screen, text under the app's buttons. A fresh session reviews it. You get a short report of what was checked and what wasn't.
6. **You watch and give notes.** Claude fixes the video and saves each note with its reason.

## Or take one piece

- **Only want better headlines?** Attach `.claude/skills/video-brief/SKILL.md` to any Claude chat and say "follow this."
- **Only want the rules?** Attach `EDITING-RULES.md` to whatever you edit with now.
- **Only want the phone layout?** `safe-zones/SAFE-ZONES.md` is one page with the numbers.

## Good to know

- **You still have to watch your own video.** The checks catch a clipped word, a loud peak, a private screen and covered text. They can't tell you whether the video is any good.
- **It only shows what's yours to show.** Anything from a client's or employer's screen gets rebuilt as a made-up example, marked as one.
- **It doesn't post anything.** This kit ends at a finished file.
- **If you test something, change one thing at a time.** Length, look or engine: if two change together, you can't tell which one moved the numbers.
- **It has my taste in it.** The defaults in the rules file are mine. Break them on purpose and it'll note that you did.
- **The safe-zone numbers** were measured on an iPhone in the YouTube app in November 2026. Apps change. The safe-zones page shows how to re-measure.

## Whose work is in here

Mine: the rules, the skills, the Shorts templates for both engines, the checks and the add-ons. Nate Herk's Herk Edit Kit, Remotion and the free tools they use are installed from their own homes under their own licenses. `OWNERSHIP.md` has the full table and `CREDITS.md` the thanks.

MIT license: free to use, change and share. See `LICENSE`.

Questions, or something that didn't work: chenlehner.com/contact
