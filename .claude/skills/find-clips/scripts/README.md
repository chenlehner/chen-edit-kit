# find-clips scripts

These small programs do the mechanical part of finding clips, so the same input always gives the same result. Claude runs them for you when you use the find-clips skill. You only need this page if you want to run one by hand or see what each one does.

They all run on your own Mac. Nothing is uploaded. They need Node.js, ffmpeg and whisper.cpp with a speech model in `~/.whisper-models`, which the kit's setup installs. None of them ever moves, renames, changes or deletes a recording, and none of them writes into your recordings folder.

To run one, open the Terminal app, type `node ` (or `sh ` for the two `.sh` files), drag the script onto the window, then add the rest of the line shown below.

## The scripts

| Script | What it does |
|---|---|
| `scan.mjs` | Lists the recordings that still need a look, oldest first. It skips recordings already in the ledger as done or skipped, recordings made before your start date, files in subfolders, and files changed in the last 30 minutes (they may still be recording). The first time, it makes `settings.txt` in your clips folder. |
| `transcribe.mjs` | Turns one recording into a transcript with word-by-word times, on this Mac. Same output as the kit's `transcribe-local.mjs`. |
| `fix-loops.mjs` | Finds the stretches where the transcriber got stuck and transcribes just those stretches again in 3-minute pieces. Writes a `.fixed.json` and a readable `.fixed.txt`. |
| `privacy.mjs` | `flag` lists the places that sound private. `cut` removes the stretches you decided are off-limits and writes a `.clean.txt` to read ideas from. |
| `frames.mjs` | Saves still pictures from a recording, so Claude can check what was on screen. |
| `ledger.mjs` | Writes one recording's line in `recordings-ledger.md`: done, skipped or failed. A recording that fails twice is marked skipped, so a broken file isn't retried every night. Delete its line to try it again. |
| `nightly-prep.sh` | Runs scan, transcribe, fix-loops and privacy flag for every new recording. Uses no Claude messages. |
| `schedule-mac.sh` | Sets up or removes a Mac timer that runs `nightly-prep.sh` every night. |
| `lib.mjs` | Shared pieces the others use. You never run it. |

## Examples

List what's new: `node scan.mjs --project "~/Video/clips"`

Do the whole nightly preparation by hand: `sh nightly-prep.sh "/Users/you/Video/clips"`

Check a transcript for stuck stretches without changing anything: `node fix-loops.mjs "transcripts/2026-12-03 09-00-00.json" --check`

Fix them: `node fix-loops.mjs "transcripts/2026-12-03 09-00-00.json" --recording "/Users/you/Movies/2026-12-03 09-00-00.mov"`

Leave out a private call: `node privacy.mjs cut "transcripts/2026-12-03 09-00-00.fixed.json" --off "12:00-18:30=private call"`

Mark a recording done: `node ledger.mjs --project "/Users/you/Video/clips" "2026-12-03 09-00-00.mov" done "2 ideas in clip-ideas/2026-12-04.md"`

## How the loop fixer decides

It uses fixed rules, not judgment. A stretch counts as stuck when any of these is true:

- The same words repeat back to back 3 or more times ("and then we and then we and then we"), or one word 6 or more times.
- The same sentence of 3 or more words comes up 3 or more times, each within 10 sentences of the last.
- There are 4 or more filler lines in a row ("Thank you.", "Okay.", "Bye."), or filler lines covering a minute or more.
- One word lasts longer than 10 seconds.
- There are no words for 2 minutes or more, but the sound there holds at least 5 seconds that are not silence. (Lines like a lone "Thank you." don't count as words here, because the transcriber makes them up over silence.)

For each stuck stretch, it redoes everything between the last good word before it and the first good word after it. It cuts that into 3-minute pieces. A piece with less than half a second of sound gets no words. Every other piece is transcribed again on its own, with the transcriber's memory of earlier text turned off, which is what makes it loop. Lines the transcriber makes up over silence ("Thank you.", "you", "Bye.") are dropped from the new pieces. If a piece still loops, it is tried again in 1-minute pieces. If it loops even then, the repeats are removed and the first copy is kept, and the fix list says so. After the first round, it checks once more for holes that the fix opened up.

"Silence" means quieter than -40 dB. If your microphone picks up a lot of room noise, try `--noise -35`.

## Running it every night

The skill's own page (`../SKILL.md`, "Running it every night") has the steps for both ways: the Claude desktop app's scheduled tasks, or the Mac timer in `schedule-mac.sh`. Either way, the Mac has to be awake. A missed night is caught up on the next run, because the ledger knows what is new.

If your recordings are in Desktop, Documents or Downloads, macOS may block a timer from reading them. Keep them in Movies, or allow access when macOS asks.
