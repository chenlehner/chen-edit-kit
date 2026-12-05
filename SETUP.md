# Setup (Mac, step by step)

The quick way: open Claude Code in the kit's top folder and say "Read SETUP-FOR-CLAUDE.md and set this kit up with me." Claude does the steps below with you. To see what your Mac already has, run `sh scripts/check_setup.sh` in this folder. The rest of this page is the same setup by hand.

Most of the time here is waiting for downloads; one of them is 1.6 GB. You'll type commands into the Terminal app (press Cmd+Space, type "Terminal", press Return). Copy each command exactly, paste it, press Return, and wait until the prompt comes back before the next one.

If anything fails, paste the error into Claude Code and ask what went wrong. That's a normal part of this.

## 1. Install Claude Code

Follow Anthropic's install page: https://code.claude.com/docs/en/setup . When it's done, typing `claude` in Terminal should start it. You need a Claude plan or an Anthropic account that includes Claude Code.

## 2. Install Homebrew (the Mac's free app installer for tools like these)

Go to https://brew.sh , copy the one-line install command shown on the page, paste it into Terminal and follow what it prints. At the end it shows two or three "Next steps" lines to paste; do that, or the `brew` command won't be found.

Check it worked:

```sh
brew --version
```

## 3. Install the video tools

```sh
brew install ffmpeg node git python whisper-cpp pillow numpy
```

- **ffmpeg** cuts, joins and measures video and audio.
- **node** (Node.js) runs the Herk kit. It must be version 22 or newer; check with `node --version`.
- **git** downloads the Herk kit.
- **python** runs the Shorts templates, and **pillow** and **numpy** are the two picture libraries they use. Install them with Homebrew as shown; `pip3 install` is refused on a Mac with Homebrew's Python.
- **whisper-cpp** transcribes speech on your own computer, for free, nothing uploaded.

Also install Google Chrome if you don't have it (the Herk kit renders its graphics in a browser).


## 4. Download a speech model for whisper.cpp

The model is the file that does the actual listening. I use large-v3-turbo: about 1.6 GB, accurate and fast on a recent Mac.

```sh
mkdir -p ~/.whisper-models
curl -L -o ~/.whisper-models/ggml-large-v3-turbo.bin https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-large-v3-turbo.bin
```

Check it: `ls -lh ~/.whisper-models` should show a file of about 1.5–1.6 GB. If disk space is tight, `ggml-base.en.bin` from the same address is much smaller and less accurate.

## 5. Install Nate Herk's Herk Edit Kit inside this kit

Nate's kit is the main editing engine: it cuts dead air and mistakes, finds the story and adds motion cards from his style library. It's his work, so you download it from his GitHub page into this kit's `engines` folder. Follow the install section of his README at https://github.com/nateherkai/herk-edit-kit , because it always has the current steps. At the time of writing, from this kit's top folder:

```sh
git clone https://github.com/nateherkai/herk-edit-kit.git engines/herk-edit-kit
cd engines/herk-edit-kit
npm ci
npm run setup
npm test
cd ../..
```

`npm run setup` creates a `.env` file for optional service keys. You don't need any keys for this kit. Never paste a key into a chat or a file you share.

Please read his `LICENSE` and `THIRD_PARTY_NOTICES.md`. His code and templates are free to use, change and share, including for paid client videos, as long as his notice stays with them. The brand assets in his examples (logos, brand tokens, some example projects) belong to the brand they show and are not yours to use.

To get Nate's updates later: `cd engines/herk-edit-kit && git stash && git pull && git stash pop && npm ci`.

## 6. Make Nate's transcription free and local (recommended)

Out of the box his `npm run transcribe` uses ElevenLabs, which is a paid service. To use whisper.cpp instead:

1. Copy `scripts/transcribe-local.mjs` from this kit into `engines/herk-edit-kit/scripts/`.
2. In `engines/herk-edit-kit/package.json`, change the `"transcribe"` line so it runs `node scripts/transcribe-local.mjs`, and add a line `"transcribe:elevenlabs": "node scripts/transcribe-elevenlabs.mjs"` so the paid version is still there when you want it. Ask Claude Code to make this change if you'd rather not edit it yourself.
3. Test it: `node engines/herk-edit-kit/scripts/transcribe-local.mjs --help` should print a usage line.

It writes the same word-timing file his own transcriber writes, so the rest of his kit doesn't notice the difference. The `git stash` and `git stash pop` around his `git pull` keep this change through an update. If transcription ever starts asking for a key, redo step 2.

## 7. The second engine: Remotion (optional)

The kit can also build the same Short with Remotion, which draws the graphics in React instead of HTML. Try both and keep what looks better to you. Set it up once with `cd engines/remotion && sh setup.sh && cd ../..`. Remotion is free for individuals and companies of up to 3 people. Anyone at a bigger company needs a paid seat (currently $25 a month per person): read https://www.remotion.dev/license before you use it at work.

## 8. The safe-zone check and the extras

1. Set up the safe-zone check once: `sh safe-zones/setup.sh`.
2. Optional review board: follow `review-board/README.md`.
3. The add-ons in `add-ons/` work when you ask for them by name in this folder. Nothing to install.

The skills (find clips, video brief, copy a style) live in this kit's `.claude/skills/` folder, so Claude Code finds them whenever you open this folder. There's nothing to copy.

## 9. First run

```sh
cd ~/chen-edit-kit
claude
```

Use your own path if you put the kit somewhere else. Then try: "Find clips in my-video.mp4." Pick one idea and ask for a draft in either engine.
