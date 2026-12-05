# Editing rules

Read this before any edit. Built by Chen Lehner from real notes on real edits; the examples have been swapped for neutral ones.

There are two kinds of entry here, and they're treated differently.

- **Rules** are for defects (a clipped word, a caption over a mouth, a peak that distorts), facts, and anything private or legal. They stay hard. A rule that could happen again gets an automatic check in the QA steps.
- **Defaults** are taste: something you or a reviewer liked or disliked once. Start from them, but break one on purpose when you're testing that thing, and write down that you did.

Creative notes (music, colour, voice, pacing, layout) go in as defaults, never straight in as rules. A defect that gets corrected twice becomes a rule.

Every entry says why. If you can't say why, it isn't a rule yet.

## Rules

### Before you build

- **Before building anything, write down who the viewer is and what they can do after watching.** Say what they're trying to do and what's in their way, in their words, then the payout in one breath. If the recording has no honest payout, say "not worth building" and stop. *Why:* I killed four videos in one day because they had nothing useful for the viewer. *Check:* the viewer line and the payout line exist in the project notes before the first cut.
- **Run the send test.** Name who a viewer would forward this video to, and what they would type with it (for example "send to my copywriter: make Claude do this"). *Why:* if you can't name one person and one message, the video isn't worth building either.

### On-screen words

- **Each opening card has to make sense on its own. Name the thing before you point at it.** *Why:* a card that says "Here's what it gets you", followed by "$49 / here's what's in it", leaves the viewer asking "what is it?". "Your first bike tune-up is $49" followed by "Here's what the tune-up includes:" doesn't. *Check:* read frame 0 and the next card with nothing else on screen. Every "it", "this" or "that" needs its noun on the same card.
- **Captions must match what was actually said, and what you meant to say.** Check the caption words against the script or the intended text after every build, not only against the audio. *Why:* a silent pause inside a line can make the transcriber invent words (a classic is "Thanks for watching"), the build puts them on screen, and a check that only re-listens to the audio still passes. *Check:* compare caption words with the script or the approved transcript, word by word.
- **Boxed captions reveal a whole line at once, never word by word.** *Why:* the box draws at full width before its words appear, which leaves empty coloured tails.
- **Keep a two-word name on one caption line.** Join it with a non-breaking space. *Why:* a name split across two caption flashes reads as two separate words.
- **Check that the headline font has every letter the headline uses.** *Why:* some font files are cut-down copies with letters missing. One of mine had no M, J, K, Q or Z, so the M in "Make" fell back to a serif letter, and nothing flagged it. *Check:* read the headline in a rendered frame, letter by letter. If one letter looks different from its neighbours, switch to a full copy of the font.

### Captions and faces

- **Captions never sit over a mouth or a face.** *Why:* footage with the face low in frame (split screens, wide shots, someone lying down) puts a standard caption position right over the chin. *Check:* look at a frame from every shot, not only the first few seconds, and run a face-overlap check on talking-head footage across the whole video.

- **A face check that uses only one detector will call big letters faces.** Count a face only when two detectors agree and the face sits inside footage. *Why:* one detector on its own flagged large letters like G as faces.

### Caption timing

- **Check caption timing against the sound before rendering.** whisper.cpp word starts run early at the start of sentences. The animated template's `words.py` corrects for this by lining each word up with where its sound starts. *Why:* a breath 0.4 s into one of my clips pulled the first words about 1 s early, and other sentence starts ran early too, so every caption was a little bit off. Re-timing every word fixed it. A second transcriber (faster-whisper) is another way to do it, if you have it installed. *Check:* in the final, compare the first caption and three sentence starts with the voice, frame by frame.
- **One-word captions need word times accurate to a frame or two. Whisper's are not, so use 2–3 word phrase captions that start where the voice starts.** *Why:* the word starts in one of my clips were off by up to 0.33 s either way. Phrase captions hide that. One word at a time shows it, and a pop on each word makes it worse. *Check:* in the final, measure each caption start against the moment the sound begins after each pause. If any is more than 0.1 s off, switch to phrases or re-time.
- **After the cut, re-time the captions on the final mixed audio, and check them by ear and by eye at the start, the middle and the end.** *Why:* captions timed from the transcriber's word list on the cut voice still read slightly off once the sound was mixed. This came up twice. *Check:* compare each caption's first frame with where the voice starts on that word, and shift any caption that starts more than 2 frames off.

### Layout on a phone

These numbers are for a 1080×1920 vertical video (Shorts, Reels, TikTok).

- **Lay every vertical video out on the safe zones before placing anything.** Text, faces and anything the viewer has to read stay inside x 90–990 and y 290–1420, and left of x 880 from y 700 down. Background colour, texture and footage that means nothing can fill the whole frame. *Why:* I watched two Shorts on my phone in the YouTube app. The headline sat under the phone's camera and the search and menu buttons, the like and share buttons covered words on the right, and the channel name, the video title and the Share bar covered captions and labels at the bottom. An older rule that allowed text anywhere in y 200–1600 let all of that through. *Check:* pull frames across the final, draw the zones over them, and confirm nothing readable sits above y 290, below y 1420, outside x 90–990, or right of x 880 from y 700 down. Look for faces and pictures in those zones as well as words.
- **Place each thing in its own band.** The top band (y 0–290) is background only. The headline goes in y 300–560, x 90–990, two lines at most, in type 64 px or bigger. The stage (y 560–1240) holds cards, screenshots, diagrams, the face window and B-roll. Captions and short labels go in y 1120–1400, x 90–880, and never over the face. The right rail (x 880–1080, y 700–1420), the bottom band (y 1420–1920) and the side edges (x 0–90 and 990–1080) are background only. *Why:* each background-only band is where a phone or an app puts something of its own: the status bar and camera, the like, comment and share buttons, the name, title and progress bar. Phones also crop about 43 px off each side.
- **Center the stage on the frame (x = 540).** The face window, the example cards and the captions share the headline's center line. Don't slide the stage left to dodge the like and share buttons; keep text off the right rail instead. *Why:* on one Short the stage sat at x 90–880 under a centered headline, and the animations and my video looked off center, which was distracting. The x 90–880 limit is for text. It is not a box to fill. *Check:* on the frame sheet, the edges of the window and the card grid are the same distance from both sides of the frame (a 790 px window sits at x 145–935), and no text sits on the right rail.
- **Small text counts.** Credits, "Example recreated for this video", name tags and disclaimers go inside the safe area, right under the thing they belong to, at 28 px or bigger. They never go in a corner or the bottom band. *Why:* the corners and the bottom band are exactly where the app covers the picture, so a note placed there may never be read.
- **No logos or handles on screen.** *Why:* the platform already shows the name.
- **For paid vertical placements, use the tighter zone: text inside x 90–888 and y 290–1248.** *Why:* this follows Google's published safe zone for vertical YouTube ads (keep clear 288 px at the top, 672 px at the bottom, 48 px on the left and 192 px on the right), with the left side widened for the phone's side crop.
- **Landscape (1920×1080) versions keep 5% margins.** *Why:* YouTube puts no buttons over a landscape video, so a plain margin is enough.
- **Re-measure when you post somewhere new.** *Why:* the top, right and bottom numbers above were measured on my own phone in the YouTube app, where the app covered y 0–254 at the top, x 900 and beyond from y 1040 down, and everything below y 1533. The Reels and TikTok allowances are not first-hand: neither platform prints numbers for normal posts, and the third-party measurements I used agree only within about 50 px. *Check:* take a phone screenshot of one of your posted videos, match it against a frame of the render, and convert each piece of app clutter into frame pixels.

### Motion

- **Nothing that holds text to read, or the face, may shake, boil or bob on a loop.** *Why:* a paper-collage look that jittered every other frame was, in my words, "nauseating and horrible", and a face tile that drifted up and down made me feel sick and pulled me off the words. *Check:* search the animation for repeating moves on anything with text or the camera, and remove them. Motion that stays in the background is fine.
- **Face windows show the whole head and chin.** *Why:* a camera box that cut off the top of my head and my chin "looks weird". *Check:* on the frame sheet, find the top of the hair and the chin inside the window in at least three frames.
- **Transition and title cards stay still long enough to read: about 1.5–2 s parked, with the slide in and the slide out at least 0.5 s each.** Anything the card covers (a panel popping in, a list's first items) moves to after the card leaves. *Why:* the chapter cards in one long-form video flashed across the screen and couldn't be read. The timing was short on paper, but the real fault was worse: the slide-in never showed at all, so the card was only visible while it slid out, for about 0.35 s. The cause was a start position set in CSS (`transform: translateX(-100%)`) that the animation library, GSAP, added on top of its own move. *Check:* never trust the timeline numbers alone. Pull frames every 0.25 s across every card in the final and confirm the words sit still and readable in at least 6 frames in a row. If you animate with GSAP, set start positions with `gsap.set`, never with a CSS `transform`.
- **Spread the motion across the whole clip.** Don't leave the first half still while the end is busy. *Why:* on one Short nothing happened on screen through the beginning and early middle, and a lot happened later on. *Check:* on a frame sheet with a frame every 3 s, something new appears or changes at least every 3 to 5 s from the start.

### Sound

- **When a clip joins moments from different parts of a long recording, match the tone and level of every piece before the final loudness pass.** *Why:* if you moved closer to the mic three minutes in, that part can be about 3 dB louder and much bassier, and the audio seems to "completely change" at the join. A low shelf around -4.5 dB at 220 Hz and a high shelf around +4 dB at 3 kHz, then each piece set to -24 LUFS, fixed it in my case; measure yours. *Check:* measure each piece's loudness (LUFS) and its below-200 Hz and above-3 kHz levels. Pieces should sit within about 2 dB of each other.
- **Measure the noise floor of every section that comes from a different part of a recording, and clean any that sit well above the rest.** *Why:* one section can carry a low rumble or hum (mine was around 28 and 56 Hz, about 25 dB above the quiet sections) that the rest doesn't. An 80 Hz high-pass (two passes) plus ffmpeg's `afftdn=nr=12:nf=-50:tn=1` cut it about 20 dB without touching the voice. *Check:* the quietest 10% of each section (its 10th-percentile level in 100 ms windows) and how much of its energy sits below 70 Hz.
- **Check the true peak after the final encode, not before.** *Why:* the AAC encode can push peaks up. A limiter that looked safe before the encode still let a video reach +0.7 dBFS, and another pass hit +2.2 dBFS, which distorts on phones. What worked: two-pass loudness normalisation run at a 192 kHz sample rate, then a limiter, landing around -14 LUFS and -1.5 to -3 dBFS true peak. *Check:* run `ebur128=peak=true` on the exported file itself.
- **Re-measure loudness on the exported file, not the WAV.** *Why:* a short clip measured -14.1 LUFS as a WAV and -14.7 as the final file. Target -14 LUFS for social.

### Cutting

- **Cut repeated lines.** Keep one statement of each idea. *Why:* openers often say the same thing twice in a row ("Today is editing day." / "We're doing video editing today."), and it reads as padding. Deliberate repeats for a laugh or for rhythm stay; ask if you're not sure.
- **Cut on the real pause, then re-hear the start of each piece.** Find cut points from measured silence in the audio, not from the transcriber's word times. Then transcribe the first 2 seconds of every piece again with the best model you have. *Why:* word times stretch over pauses and swing by about ±0.3 s, so a cut can start inside the previous sentence's last word, or clip the first word of a quiet speaker. If the start is wrong, try start points 30 ms apart and keep the middle of the range that begins on the right word. *Check:* the first word of every piece, re-heard.
- **Leave about 0.15 s after the last word of a piece.** *Why:* cutting right on the last word reads as a bad cut; long dead air does too.
- **A line that starts on a soft sound ("Tap", "Then", "So") can lose its first letter.** Start that piece about 0.1 s earlier. *Why:* a start 0.05 s late turned "Tap" into "App". *Check:* a changed first word in the re-transcript means a clipped start, not a mishearing.
- **Judge pauses by measured silence, not by transcript times.** *Why:* the transcriber's pause length moved by ±0.3 s on the same audio.

### Long recordings

- **On recordings longer than a few minutes, don't trust one whole-file transcript for cut points.** Re-transcribe in chunks of about 45 s split at silences, and check every join by transcribing 4 s either side of it in the output. *Why:* on a 16-minute recording, whole-file word times drifted by up to about 2 s and one whole sentence was missing. Four joins came out wrong (leftover "Boom", "actually", "okay", and a clipped number) until each was re-checked.

### Footage you didn't shoot for this edit

- **When a source already has captions burned into the picture, they lag the voice.** Check the first and last frame of every clip for words from the neighbouring sentence. *Why:* a clip that opens on the previous sentence's caption makes it look like the speaker said that line out of nowhere. Fix it by starting the picture a little later (hold the first clean frame) while the sound starts on time. *Check:* a frame at +0.25 s and -0.2 s around every join.
- **Footage in a different shape sits sharp at its own size over a blurred copy of itself, not blown up to fill the frame.** *Why:* a landscape or 720p clip stretched to full vertical looks soft. The same goes for vertical phone clips in a landscape video.
- **Different file is not different shot.** *Why:* two files can show nearly the same picture; a viewer sees the repeat even if the file names differ. *Check:* compare frames by picture, not by filename.
- **Cut every B-roll moment into its own file.** *Why:* many tools play a clip from its start, so using one long clip twice repeats the same moment, and separate files make "no moment used twice" checkable.
- **When you rename or split a line, update everything that points to it** (B-roll anchors, card switches). *Why:* a pointer to a missing line can be skipped silently and leave black frames. *Check:* a black-frame and freeze-frame check on every build.

- **A stale burned-in caption with no clean frame to hold gets a patch.** Cover just the caption box with the same area cut from a caption-free frame of that speaker in the same shot. *Why:* one clip opened on the previous sentence's caption for 1.1 s and there was no clean frame to hold. ffmpeg's `delogo` left a visible smear; the patch was invisible. *Check:* look at the frames under the patch for a seam.
- **Burned-in captions in the wrong colour can be recoloured, not only covered.** Swap the colour only inside the caption band, and only on strongly coloured pixels (for yellow: red above 120, green above 100, green minus blue above 50). *Why:* this keeps the source's own timing and outline, so mixed clips can match one highlight colour. Never run it on the full frame, because skin and wood can pass the same test.
- **In a layout that previews footage and then features it, the feature uses a different moment.** *Why:* the opening cards and the feature cards of one video first played the same two moments from the start. A grid that replays its own tiles on purpose is the exception; mark those as a reprise.

### Ad rounds and local versions

- **A new hook over the same picture is not a new ad.** Every round has to look different from the last at frame 0 and across the whole video. *Why:* Meta groups near-identical creatives, so ads that look alike wear out together. *Check:* compare the layout and colour of each new video against the last round's exports by picture. I flag anything 0.80 or more alike. Prove the check fails on a pair you know is too alike before you trust it. Versions that differ only by place name will score as the same by design, so leave those out of the comparison and note it at launch.
- **When you make a version for another place, change only what that place differs on. Never swap a specific line for a vague one.** *Why:* replacing "ready in about 10 minutes" with "ready after a little while" throws away the detail that made the line work. Keep the specific line unless that place's own page gives a different fact. Ask for each new place's prices, equipment and names; don't assume them.
- **Reuse audio before you regenerate it.** If a line already exists in the same voice and settings, cut it in. When only the place name changes, record only the lines that say it and splice them onto the approved read. *Why:* one local version needed 88 characters of new voice, not a 400-character full read, and the rest stayed exactly as approved. *Check:* cut inside the silences, keep each pause at its approved length, and confirm the volume matches within 1 LU and the transcript reads back right.
- **The transcriber will misspell local names and fail the word checks.** A short name before a common word can also be heard as a stock phrase: a short town name in front of a common word came back as a familiar stock phrase. *Why:* this showed up in every local version I built. *Check:* confirm by reading the captions, which come from the script, and by listening. Put the exact phrase in the transcriber's word hint, not only the name.
- **Give the check each version's own expected words.** *Why:* the work files had the same names for every version, and my first run checked all of them against one version's script.
- **Before making a local version of a layout, search its code for the home town, the business name and the price typed in as plain text.** Turn every hit into a setting before rendering. *Why:* one layout had the town and the business name typed straight into three places (the opening footer and the end card), which are the parts nobody re-reads. *Check:* after the search comes back clean, pull a frame from the opening and the end card of each new version and read the place name on both.
- **A name swap on a text-led video can reflow the layout.** *Why:* a shorter town name moved a word up a line in one headline and moved the marker circle with it. Every automated check passed. *Check:* render the same timestamps from both versions and look at them side by side.

### Privacy and truth

- **Webcam and voice only, unless the screen is yours to show.** Never show a client's or employer's screens, inboxes, chats, dashboards or file names. Rebuild anything you need to show as an example card marked "Example recreated for this video", with made-up content. *Why:* one frame of someone else's inbox is enough to break a confidence, and you won't catch it by watching at normal speed. *Check:* a frame sheet of every shot, looked at by eye.
- **Cut client, customer and employer names out of the audio unless you have permission to use them.** Then re-transcribe the final and search it. *Why:* you say names without noticing when you talk freely.
- **No result you can't back.** Headlines and cards promise what the video delivers, and any number on screen is one you can show the source for.
- **A format that numbers or orders the steps makes a claim about the order.** *Why:* for example, a dog groomer's card that says "Step 1 isn't the bath" tells the viewer something else comes first. If nobody has confirmed the order, the layout has invented a fact. *Check:* run every on-screen line through the same truth check as the script, including lines that only exist because of the layout.
- **Before cutting a line or hiding part of the screen for privacy, name the person or company it exposes. If you can't name one, keep it.** Your own candid lines (swearing, a hard month, a real quote off your own screen) are often the best part. *Why:* a build cut every personal line to be safe and the video went flat; the note was "try re-cutting this and keeping more of the personal details."
- **When a strong clip says or shows a client's name, try the cut before asking for a re-record.** Drop the sentences with the name, crop to the webcam or blur that part of the screen, and rebuild anything the viewer needs as a recreated graphic. *Why:* a good clip sat unused for ten days waiting on a re-record that heavier cuts made unnecessary.

### Review

- **Have a fresh reviewer look at the frame sheets and the cut before the person who asked for the video does.** A fresh reviewer is a new Claude session or subagent that didn't make the edit, or another person. *Why:* the one who made the edit sees what they meant; a second pair of eyes caught five real problems that every automated check had passed.
- **Look at a frame from the middle of every layout, not only frame 0.** *Why:* in a nine-tile grid, the last tile covered every cell, so the whole video showed one shot, and a single still of it was misread. *Check:* a mid-video frame shows what the layout is supposed to show, not just that it rendered.
- **Only call a note fixed when the person can see the change.** The new render exists, the link they open points to it, and you have looked at the frames that changed. *Why:* I was told a note was handled, opened the video, and nothing looked different. If the fix still needs a step (a headline pick, a render), say what is waiting.

### Testing

- **A test changes one thing. Everything else stays the same, including the look, the length, the hashtags and the cover.** *Why:* a length test ran while the look changed on every video, so nobody could tell which one moved the views and the results were useless. *Check:* before any new rule or style starts, check it against every test that's running. If it changes something a test holds fixed, it waits or becomes its own test. Write down every other thing that differed between videos, and check those columns before calling a result.

## Defaults (taste: start here, break on purpose)

- **Every clip gets an on-screen headline on frame 0 that promises a payoff or gives a reason to watch to the end.** *Why:* a clip with no headline, or one that just names the topic, felt boring and had no reason to watch through. What worked: a contrarian headline ("Stop writing 'here's what it gets you'") or a promise plus a counter ("My setup was bloated. Here are the 5 fixes." with "Fix 1 of 5" labels as it goes). *Check:* frame 0 shows a headline that names a payoff, and longer step-by-step clips show progress.
- **Teaching moments and candid clips beat process walkthroughs.** *Why:* in my own ranking, a candid clip and a short teaching clip both beat a step-by-step setup walkthrough.
- **Keep a deliberate pause (about 0.8–1.0 s) after a callout opener** ("Small business owners. … Here's what…"). *Why:* without it the callout runs into the next line. Tools that tighten every pause will remove it unless you protect it.
- **Give a price its own line and a short hold (about 0.5 s) after it.** *Why:* the next caption jumped in early when the transcriber stretched the next word back over the pause. *Check:* the gap after the price word is at least 0.5 s, and the next caption appears within 0.1 s of the next word.
- **Give a still a slow push so nothing sits frozen.**
- **No music or sound effects on talking-head teaching Shorts** unless you're testing them. Music, colour grade and voice choices are tests, not rules.

- **Write the on-screen headline to one named viewer and the outcome they get, and check it against keyword research first.** Offer 3 to 5 options, unranked. *Why:* I asked for keyword research to be part of production after headlines were chosen with no search check. Then the literal keyword headlines came back "meh". The versions I wrote lead with the viewer's tool, an action and the result they want ("Tell Claude to Do *This* When Editing Videos to Get Better Cuts"). Headlines that only describe the video fail. *Check:* look up the topic in YouTube's search suggestions, write one line naming the viewer, then write the headline to them using the strongest phrase the clip honestly delivers.
- **An AI voice can still read a callout with the wrong inflection, even with a pause after it.** *Why:* I accepted one read of an opening callout but flagged the inflection. Fix it with the voice settings (stability, style) or a different voice, not with more pauses.
- **Captions highlight the word being spoken, not the last word of the group.** *Why:* the highlight colour sat on the last word of each caption group and I asked for it to move with the words. One caption image per word, each shown from that word's start to the next word's start, does it.
- **A picture has to show the viewer something real: the thing itself, or a fact they can use. Don't draw a generic diagram of what the speaker is already saying.** *Why:* a panel that restated my words as two labelled buttons was "weird, not helpful at all" while the real page sat unused. *Check:* for each picture, ask what the viewer learns from it that the voice doesn't already say. If nothing, show the real screen, page or result instead.
- **Pick the richer, diagram-led look when two styles fit, and make the picture explain the idea.** Text on cards over the face isn't enough. *Why:* my note on a plain text-card Short was that the style was "super basic" and should have more diagrams. *Check:* on the frame sheet, at least half the frames show a drawn diagram that moves, and an earlier picture comes back later (a callback).
- **A captions-only video has to grab the eye on its own:** bold, high-contrast pictures, big type and a quick pace. *Why:* soft pastel cartoons with small caption boxes read as dull. *Check:* the key word of every beat is about 100 px or bigger, and the picture changes at least every 2 seconds.
- **A complaint or pushback clip needs the setup around it.** Read the minutes before and after it and add what was going on, what went wrong and what you did about it. *Why:* a 14-second complaint with no context was "lacking some context."

### Openings and endings

- **Open a talking-head Short on its best line, then play the piece from the top.** *Why:* I asked to "try using the new editing approach and pull the best snippet to put at the front, then go into the whole piece." *Check:* the first words of the final are the best line, and the piece after it starts where the idea starts.
- **End a Short with a hard cut right after the payoff line.** No sign-off, no "follow for more", no fade. If the last line leads back into the opening line, even better, because replays count. *Why:* this comes from Nate Herk's clipping guide (payoff, then a hard cut that loops back to the start). I agreed to adopt it and haven't tested it on my own numbers yet. *Check:* the last half second of the final is still the speaker talking or the payoff card, not a closing card or silence.
- **Cut a set-up that never pays off, even if it means ending earlier.** *Why:* one Short ended on a line about being "at 42%" with no follow-up showing where that went, and it "doesn't really add anything". It now ends earlier.
- **Skip the cold open on a short clip.** In a clip under about 25 seconds, the opening line comes back seconds later and sounds like a stutter. *Check:* if the cold-open line plays again less than about 15 seconds after the open, drop the cold open or pick a line that isn't repeated.

### The face window and the look

- **Make the face big.** On a talking-head Short the face window fills the stage (about 790×660, with the head roughly 450 px tall). Cut example cards in over it and back out, rather than shrinking the face to a corner bubble. *Why:* about a 200 px face circle I said "my head here is WAY too small. i don't like this." *Check:* on the frame sheet, the face takes the stage whenever no card is up, and the head is at least about 400 px tall.
- **Face windows have clean edges.** No feathered mask, glow or soft vignette around the face. *Why:* about a soft spotlight pool around my face I said "i don't like the fuzzy outline around my portrait. that looks really weird." *Check:* search the layout for `mask-image` or a blurred `box-shadow` on the face window.
- **No toy or cartoon looks.** That means a toy shelf, rounded bubbly type, purple and pink candy colours, or a retro TV around the face. *Why:* my note on one Short built that way was "I hate this style. pick something different." *Check:* before building, ask whether the look would sit on a toy box or a kids' show. If yes, pick another.
- **No Didot or italic serif type.** *Why:* I didn't like it on captions. Oswald for headlines with Inter for captions and labels is the pair I use now. *Check:* search the layout for `Didot`, `Bodoni` and `italic` before rendering.

## QA steps before anyone watches

1. Spec: size, frame rate, length, file size if there's a limit.
2. Loudness and true peak on the exported file (target -14 LUFS, true peak below -1 dBFS).
3. Re-transcribe the whole final. Compare it with the intended words, and search it for any name that shouldn't be there.
4. Re-hear the first and last 2 seconds of every piece, and 4 s either side of every join.
5. Frame strips across every cut, plus a sheet with a frame from every shot and one from the middle of every layout: faces clear of captions, no private screens, no black or frozen frames, frame 0 headline readable on its own.
6. Vertical videos: run `safe-zones/safezone.py` on the final file and look at the sheet it writes, which draws the safe zones over the frames. Nothing readable, and no face, above y 290, below y 1420, outside x 90–990, or right of x 880 from y 700 down. The stage is centered.
7. Motion: frames every 0.25 s across every transition or title card (words still and readable in at least 6 frames in a row), and a frame every 3 s across the whole clip (something changes at least every 3 to 5 s). Nothing with text or the face moves on a loop.
8. Captions against the script, word by word, and the first caption and three sentence starts against the voice for timing.
9. The opening and the ending: the first words are the chosen opening line, and the last half second is the payoff, unless you broke that default on purpose.
10. A fresh reviewer goes over the sheets and the cut.
11. Write `VERIFY.md`: what was checked, the measured numbers, and what wasn't checked (for example "not listened to by ear").
