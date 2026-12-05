---
name: testimonial-montage
description: Turn a folder of real customer testimonial videos into one montage for a sales-call waiting room, a Zoom waiting room, the top of a sales call, or a sales page. Transcribes every clip locally, picks the strongest lines, cuts on real pauses, evens out volume and tone between speakers, handles vertical phone clips and burned-in captions, adds captions where needed, fits a file-size limit, and runs a QA list. Use when someone says "make a testimonial montage", "waiting room video", "stitch these testimonials together", "highlight reel from customer videos", or hands over a folder of testimonial clips. Add-on to the video-editing base; read its CLAUDE.md and EDITING-RULES.md first.
---

# Testimonial montage

Built by Chen Lehner as an add-on to the video-editing base (which runs on Nate Herk's Herk Edit Kit). Input: a folder of customer testimonial videos and what the montage is for. Output: one video, a `VERIFY.md`, and a pick list the person approved.

## Rules that come before everything

- **Real customers only, with their permission.** Ask the person to confirm that every speaker is a real customer and agreed to their video being used this way (in a sales setting, cut together with others). If one isn't confirmed, leave that clip out and say so.
- **Verbatim, never edited to change meaning.** You may shorten (drop a tangent, start at the strongest sentence), but never join words from different sentences into a claim the person didn't make, never cut a qualifier ("for us", "in the first month", "it took a while") that changes what they said, and never re-order a speaker's lines into a new argument. If a cut could be read as changing meaning, keep the longer version.
- **Numbers stay exactly as said,** with their context. If a speaker gives a result, the caption shows their words, not a rounded or "improved" version, and the person confirms it's accurate before the montage is used.
- **No invented speakers, no AI voices standing in for customers, no fake captions.** A caption is what they said.
- Follow every rule in the base's `EDITING-RULES.md`, especially sound matching, cutting on real pauses and burned-in caption lag.

## Helper scripts (in `scripts/`)

Built by Chen Lehner. They need ffmpeg, whisper.cpp (`whisper-cli`) with a model in `~/.whisper-models/`, Python 3, Pillow and numpy (`brew install pillow numpy`). They don't need the Herk kit. Copy them into the project's `build/` folder; each prints its instructions with `--help`.

- `find_cuts.py picks.json`: step 4. Finds each approved pick's words and puts the cuts in the real pauses. Writes `cuts.json`. Any edge it isn't sure of is marked CHECK.
- `edge_search.py cuts.json <pick> [--end]`: step 4, for every CHECK and every start. Tries cut points 30 ms apart and keeps the one that begins (or ends) on the right words.
- `build_montage.py montage.json [--draft]`: steps 5 to 8. Tone and level matching, vertical clips over a blurred fill, captions, picture delay for burned-in caption lag, cards, loudness, and a bitrate that fits a size limit.
- `qa_montage.py montage.json`: the automated part of step 9 (size, loudness, whole re-transcript, every join, piece levels side by side, frame strips around joins). Looking and listening are still yours.

The transcriber can invent words in silence (on the cards, for example "you"). That is the reason captions are checked against the speaker's words, never taken straight from a transcript of silence.

## Steps

### 1. Set up and ask

Make a project folder with `source-videos/` (originals, never edited), `build/` (scripts), `work/` and `outputs/`. Ask:

- Where it plays (waiting room, live call, sales page) and its target length. Two to four minutes is a common waiting-room length; ask rather than assume.
- Any file-size or format limit. For a Zoom waiting-room video, check Zoom's current support article on customising the Waiting Room for the size and file types it accepts at the time; the limit has changed before, so don't rely on a remembered number.
- Landscape or vertical output, and whether captions are wanted.
- Opening and closing cards: what they should say (for example "You're in the right place. While you wait, hear from people who've worked with us." and "Bring your questions. We'll bring you in shortly."). Write them through the person's copy process; don't invent claims.

### 2. Probe and transcribe every clip

For each clip, record length, size, frame rate, whether it's vertical, its loudness (LUFS), and whether it has captions burned into the picture (look at frames; don't guess). Transcribe each one locally with word timestamps (whisper.cpp large-v3-turbo). Save the plain text next to it so the person can read every clip quickly.

### 3. Pick the strongest lines

Read every transcript in full. Propose a pick list: for each pick, the speaker's first and last words, the clip and rough times, its length, and why it earns a place (a specific before/after, a doubt they had and lost, a concrete number they said, a moment of feeling). Aim for variety: different speakers, different kinds of proof, no two picks saying the same thing. Order them so the montage moves: who they are and what they doubted, what happened, what changed, what they'd tell someone deciding.

Show the list and wait for approval before cutting. Mark any pick where shortening might change meaning.

### 4. Find clean cut points

- Find each pick's words in a short window around it (re-transcribe a few seconds either side; whole-file times drift).
- Put the cut in the real silence next to the first and last word, found from the audio level, not the transcriber's word times. Fill gaps under about 120 ms so a speaker's own consonants don't count as pauses. When there's no pause (mid-sentence), use the quietest 10 ms within about 0.25 s.
- **Edge search on every start:** try start points 30 ms apart around the chosen start, re-transcribe the first 2 seconds of each with the best model, keep the ones that begin exactly on the expected first word, and use the middle of that range. This catches a start that sits inside the previous sentence and a quiet speaker whose first word got clipped.
- End about 0.15 s after the last word. Use short fades (about 30 ms in, 60 ms out) on the sound at every edge.

### 5. Even out volume and tone between speakers

Different phones and rooms sound different. For each piece, measure its loudness and its below-200 Hz and above-3 kHz levels compared with its overall level. Take the middle value across all pieces as the target and nudge each piece's bass and treble toward it (cap the change at about ±8 dB, and skip changes under about 1.5 dB). Then set each piece to -24 LUFS. Clean any piece whose noise floor sits well above the rest (base rule). Pieces should land within about 2 dB of each other.

### 6. Picture

- Landscape output: vertical clips sit sharp at full height over a darkened, blurred copy of themselves filling the frame. Never stretch them.
- Vertical output: the reverse for landscape clips.
- **Burned-in captions:** check the first and last frame of every piece for words from the neighbouring sentence. If a piece opens on the last caption of the previous sentence, start the picture slightly later (hold the first frame with the right caption) while the sound starts on time.
- Add a short picture fade (about 0.13 s) between speakers so joins don't flash.

### 7. Captions

Add captions to pieces that don't already have them, in a style close to any burned-in captions so the montage looks like one piece. Two or three words at a time, broken at punctuation, timed from the re-timed word starts. Don't stack your captions on top of existing ones. Captions are the speaker's words; fix only clear mishearings (a number written wrong, a split word), and list every fix in `VERIFY.md`.

### 8. Join, loudness and size

Join opening card, pieces, closing card. Two-pass loudness normalisation to -14 LUFS, a limiter, AAC audio. If there's a size limit, work out the video bitrate from the length (size limit in bits divided by duration, minus the audio bitrate and a margin) and aim under the limit, not at it. Measure the exported file's size, loudness and true peak.

### 9. QA list (write the results in VERIFY.md)

1. File size, format, length, size and frame rate against the limits from step 1.
2. Loudness and true peak on the exported file.
3. Re-transcribe the whole montage. Compare each piece with the approved pick words: no missing first word, no extra word from a neighbouring sentence.
4. Transcribe 3 s either side of every join.
5. Each piece's loudness and bass/treble level, side by side; flag any piece more than about 2 dB off.
6. Frame strips at +0.25 s and -0.2 s around every join (burned-in caption lag, black frames, flashes).
7. A frame from every piece: faces clear of captions, vertical clips sharp, no private information on screen (other people's names on screen, phone notifications, addresses).
8. Captions against the speaker's words, word by word.
9. Meaning check: for each piece, read the full original sentence around it and confirm the cut doesn't change what the person said.
10. A fresh reviewer goes over the sheets and the cut.
11. What wasn't checked (for example, listening by ear).

## What to hand over

The montage, the approved pick list with each speaker's full original sentence beside the cut version, `VERIFY.md`, and the open questions (unconfirmed permissions, numbers that need confirming, any pick where meaning was close).
