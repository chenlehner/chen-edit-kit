# Setup: instructions for Claude

You are setting up the Chen Edit Kit with the person in front of you. They are not a developer. Use plain words, say what you're about to do before you do it, and do the typing for them wherever you can.

You are running in the kit's top folder. Paths below are relative to it.

## Rules for the whole setup

- Ask before the first install, before the large download in step 3, and before the first write outside this folder.
- Never overwrite a file that already exists. Show them what's there and ask.
- Never ask for, print or paste a password, key or the contents of a `.env` file. If a step needs their Mac password, they type it themselves in the Terminal window.
- Nothing in this setup uploads, publishes or sends anything.
- If a command fails, read the error, fix what you can, and tell them in one line what happened. Don't hand them an error to solve.

## Step 1. See what's already there

Run `sh scripts/check_setup.sh` and read the result to them as two short lists: what they have, what's missing. If the computer isn't a Mac, stop and say this kit is written and tested on a Mac only.

## Step 2. Install what's missing

- **Homebrew missing:** they have to do this one, because it asks for their Mac password. Give them the one line from https://brew.sh to paste into Terminal, wait, then run the check again.
- **Everything else:** with their yes, run `brew install ffmpeg node git python whisper-cpp pillow numpy` for whichever are missing. Don't use `pip3 install` for these: on a Mac with Homebrew's Python it is refused. If Pillow or numpy is installed but the check still can't find it, Python was updated after them: run `brew upgrade python pillow numpy`.
- **Google Chrome missing:** ask them to install it from google.com/chrome.

## Step 3. The speech model

If the check shows no speech model, say: "This is a 1.6 GB download. It lets your Mac turn speech into text for free, with nothing uploaded. OK to download it now?" On yes, follow step 4 of `SETUP.md`. Run it in the background and carry on.

## Step 4. Nate Herk's Herk Edit Kit, the main engine

Tell them in two lines what this is: Nate's kit is the main editing engine (cutting, story, motion cards, his style library), it's free, and it belongs to him. Then follow step 5 of `SETUP.md`, which puts it in `engines/herk-edit-kit/`. If his README's install steps differ from `SETUP.md`, his README wins.

Point them to his `LICENSE` and `THIRD_PARTY_NOTICES.md`. The brand logos and example projects inside it are not theirs to use. No keys are needed. If his setup offers to add any, skip them.

Then follow step 6 of `SETUP.md` to make his transcription free and local, and run the check again.

## Step 5. The second engine: Remotion

Say: "The kit can also build Shorts with a second engine, Remotion, so you can compare and keep the one you like. It's free for you on your own or in a company of up to 3 people. In a bigger company, each person who makes videos with it needs a paid seat, about $25 a month. Want it?" On yes, run `sh setup.sh` from inside `engines/remotion/`. On no, skip it. The kit works without it.

## Step 6. The safe-zone check

Run `sh safe-zones/setup.sh` once. It sets up the check that catches text hidden under a phone app's buttons.

## Step 7. Their look, from what they already have

Don't interview them. Ask one thing: "Point me at something that already looks like you: your website, your channel, or one video you've posted and liked."

If it's a video, run the `copy-a-style` skill on it and save the style as their own. If it's a website or channel, write `BRAND.md` in the top folder: two or three colours (hex codes), the font you saw or the closest macOS font, how their headlines are written (case, length, tone), and whether they use music. Mark anything you guessed as `[guess: confirm]`. If they have nothing yet, say they'll start on the kit's default look and can copy a style any time. Read `BRAND.md` before every build from now on.

## Step 8. Optional pieces

Offer each in one line. Set up only what they say yes to.

- **Review board** (`review-board/`): every video gets a card; they leave notes on the card and you answer under them. Best in Obsidian, which is free. Follow its `README.md`.
- **Nightly clip finding:** if they want to record their workday and get a morning list of clip ideas, follow the scheduling section of `.claude/skills/find-clips/SKILL.md`.
- **rea-video** (for deeper `copy-a-style` breakdowns): a separate free tool by another author, installed from https://github.com/JuneYaooo/rea-video by following its Quick start. It downloads two sound models the first time it runs. `copy-a-style` works without it.

## Step 9. Prove it works

Build one Short from a made-up clip so they see it work before they use their own footage: follow steps 1 and 2 of `engines/hyperframes/README.md` (they make a 20-second made-up recording and build the example), then run that engine's `verify.py`. If they installed Remotion, build the same example there too, following `engines/remotion/README.md`, and show them both side by side. Both engines name the file after the Short, so rename the first render (for example to `sign-on-the-tray-hyperframes.mp4`) before the second one replaces it. If anything fails, fix it before moving on. Then delete only the test projects, after telling them.

## Step 10. Write KIT-INSTALLED.md

In the top folder, write `KIT-INSTALLED.md`:

- The date, and what was installed where.
- Which engines are set up.
- Anything skipped or still marked `[guess: confirm]`.
- How to remove it: delete this kit's folder, and the speech model in `~/.whisper-models` if nothing else uses it. The kit changes nothing else on their Mac apart from the Homebrew tools.

## Step 11. Hand over

End with this, filled in:

> You're set up. To make your first Short:
> 1. Put a recording somewhere and say "find clips in <file name>."
> 2. Pick one idea. I'll write who it's for, what they get, and headline options.
> 3. I build it in the engine you pick, run the checks, and show you. You tell me what's wrong. Each note you give gets saved, so you don't give it twice.

Then stop. Don't start other work unless they ask.
