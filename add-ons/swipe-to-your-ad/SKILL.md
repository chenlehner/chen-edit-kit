---
name: swipe-to-your-ad
description: Take a winning video ad from another industry, transcribe it, break it into its structure (a format card with beats, timing, on-screen text pattern and why it might work), rewrite it for your own offer inside your own compliance rules, and build it from your own footage with a script that can swap city, price and offer. Use when someone says "swipe this ad", "make our version of this", "copy this format", "break down this ad", "format card", or hands over a screen recording or file of someone else's ad. Add-on to the video-editing base; read its CLAUDE.md and EDITING-RULES.md first.
---

# Swipe to your ad

Built by Chen Lehner as an add-on to the video-editing base (which runs on Nate Herk's Herk Edit Kit). Input: one or more ads someone else made, and your offer. Output: a format card, your rewritten script(s), and a buildable ad made only from your own material.

Every example here uses a made-up business: **Northside Bike Tune-Up, Portland. First tune-up $49 for new customers.** Swap in your own.

## Rules that come before everything

- **Copy the structure only.** Never use the other brand's words, footage, music, voice, logo, product shots or claims. What you take is the shape: the order of beats, their timing, the on-screen text pattern, the rhythm.
- **Every claim must be true for your business,** today, in the place the ad runs. If the swipe says "marked down right now" and you've never had a higher price, you can't say it. If it says "no monthly fee" and you have one, that line goes.
- **Check your platform's ad rules** (Meta, TikTok, YouTube, and so on) and any rules for your industry before building. Some industries have strict rules on before/after claims, body images, prices, urgency and testimonials. Ask the person for their compliance list; if they don't have one, say that the ad hasn't been checked against one.
- **Urgency and scarcity must be real.** "Only 10 spots" or "ends Friday" only if it's true and enforced.
- **A creator or customer in your ad says only what's true for them.** If they haven't used it, they don't say they have. Paid creators need the platform's paid-partnership label.
- **A popular swipe is a hypothesis, not proof.** You usually don't know the other ad's spend or results. Two unrelated brands running the same shape is a stronger sign than one ad's ranking. Your own results decide.

## Steps

### 1. Collect the swipe

Save the ad file (or a screen recording of it) in `sources/` with where it came from, the date, and anything known about its performance and how that was measured. Don't download from a source you weren't given permission to use; screen-record what's already on your screen if needed.

### 2. Transcribe and look

- Transcribe it locally with word timestamps.
- Make a contact sheet at one frame per second, plus frame strips at every cut.
- Measure its length, frame size, loudness, words per second, and the time of every visual change.
- Write down the on-screen text exactly as it appears and when (for analysis only; none of it goes in your ad).

If rea-video is installed (see the `study-a-video` skill), run its breakdown on the swipe first and use its shot list, cut timings and on-screen text timings as the raw material for the format card. It's optional; the steps above work without it.

### 3. Write the format card

Save it as `formats/<date>_<short-name>.md`:

```markdown
# Format: "<short name for the shape>"

Source: <what, where, date>. Known performance: <what's known, and what isn't>.
Copy the structure only. None of this brand's words, footage or claims go into our ad.

## Beats
| # | Beat | Time | What happens (described, not quoted) |
|---|---|---|---|
| 1 | Objection hook | 0.0–1.5 s | The seller says the viewer's objection first ("too expensive") |
| 2 | Name it | 1.5–3.5 s | Names the product |
| 3 | Reasons stack | 3.5–20 s | 6–9 short lines that each answer a viewer question, one every 2–3 s, each shown on screen |
| 4 | Objection returns | 20–23 s | Repeats the objection |
| 5 | Resolution | 23–28 s | Answers it with the offer |
| 6 | Soft close | 28–31 s | A friendly recommendation, not a hard sell |
| 7 | Loop | 31 s–end | Runs back into the hook |

## Proportions and rhythm
<share of runtime per beat, line spacing, speaking speed, visual changes per second>

## On-screen text pattern
<where text sits, how much, one word or one line at a time, colours, hook card>

## Why it might work (HYPOTHESIS)
<each reason, written as a guess>

## Where it clashes with what we know
<anything our own results, platform rules or compliance rules say against it>

## Mapping onto our offer
| Beat | Swipe has | We can use | Breaks a rule? |
|---|---|---|---|

## How to make it
<filmed, captions over existing footage, or both; footage needed; hours to produce>
```

Fill "Mapping onto our offer" honestly: where you lack the footage for a beat, say so (a text card, or wait until you've filmed it).

### 4. Rewrite for your offer

Write two or three versions, each a different size of change (one close to the swipe, one cheaper to make, one that tests a different hook). Write the copy through your copywriting process and an anti-AI-tells pass. Every line gets checked against your claim list and compliance list. Example for the made-up business, captions-only version:

| Card | Your footage |
|---|---|
| A bike tune-up in Portland? Way too expensive. | Mechanic spins a wheel on the stand |
| Yes, we true both wheels. | Wheel truing close-up |
| Yes, we adjust brakes and gears. | Hands on the derailleur |
| Yes, we check the chain for wear. | Chain checker on the chain |
| Yes, most tune-ups are done same day. | Shop clock, bike on the stand |
| But it's too expensive… | Hold on the stand, a beat of quiet |
| Your first tune-up is $49. | Offer box over a still of the shop |
| New customers only. | Offer box holds, cut back to card 1 |

(Each "Yes" line must be true for the shop; "same day" stays only if it's actually the case.)

### 5. Build from your own footage

- Use only footage you own or have licensed, and music you own, made yourself or licensed for ads.
- For a captions-only version, use `scripts/build_swipe.py` (built by Chen Lehner; needs ffmpeg, Python 3 and Pillow, not the Herk kit). Copy it and `scripts/example-ad.json` into the project, write your shot list in the JSON (`[clip, start, length, kind, text]` per card, with `{city}`, `{business}`, `{price}` and `{offer}` where those go), and run `python3 build_swipe.py ad.json --dry-run` to read every card before rendering. `--help` lists every option. For filmed versions or motion graphics, use the Herk kit's `short-form-edit` skill and keep the same shot list.
- Put everything that changes by market in settings, not typed into the layout: city, business name, price, offer line, and any footage swap (for example a different shop's footage). Example: `python3 build_swipe.py ad.json --city "Portland" --business "Northside Bike Tune-Up" --price "$49"`.
- Before rendering a new market, search the build for the old city, business name and price typed as plain text. Every hit should be a setting.
- Captions sit clear of faces and of the platform's button area at the bottom.
- Render a draft, run the checks, then the final.

### 6. QA (write the results in VERIFY.md)

1. Nothing from the swipe in the output: no words, footage, music, logo or voice. Compare the script with the swipe transcript line by line.
2. Every line against your claim list and compliance list; note which check each line passed.
3. Frame 0 and the next card make sense on their own (name the thing before pointing at it).
4. Loudness and true peak on the exported file.
5. A frame from every beat for every market version, side by side with the first market's: a shorter or longer city name can reflow text into a box edge or the button area.
6. Read the city, business and price on the opening and the end card of every market version.
7. No footage moment used twice unless on purpose; compare by picture.
8. A fresh reviewer goes over the sheets and the script.
9. What wasn't checked.

## What to hand over

The format card, the versions with the reason each one exists, the rendered drafts, the build script and its settings, `VERIFY.md`, and a list of open questions (unconfirmed claims, compliance items, missing footage).
