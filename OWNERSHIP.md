# Who owns what in this kit

This kit packages only what Chen Lehner made. Everything else is pointed to at its original home, so you get it from the person who made it, under their terms. Where a licence would allow bundling someone else's work, this kit still points to the original instead.

| Piece | Whose it is | What the licence says | What this kit does |
|---|---|---|---|
| `CLAUDE.md`, `EDITING-RULES.md`, `README.md`, `SETUP.md` | Chen Lehner | Chen's own writing | Included |
| `engines/plain/` (`build.py`, `cards.py`, `islands.py`, `words.py`, `shorts/example.json`) | Chen Lehner, written in his own sessions for his own Shorts | Chen's own work | Included, cleaned: personal recordings, specs and footage removed, example content made up. Runs on ffmpeg, whisper.cpp and Pillow; it sits in a Herk kit project folder but doesn't use the kit's code |
| `scripts/transcribe-local.mjs` | Chen Lehner (a new file added to his copy of the Herk kit) | Chen's own work | Included as a drop-in for the Herk kit |
| The one-line changes that make the Herk kit use it (`package.json` and a note in the kit's `CLAUDE.md`) | Changes to Nate Herk's files | The kit is MIT | Not included; `SETUP.md` step 6 describes the change so you make it in your own copy |
| `add-ons/testimonial-montage/` (`SKILL.md` and `scripts/`) | Chen Lehner, method and scripts built in his own sessions on a client project | Chen's own work once client details are removed | Included, rewritten as generic tools: no client names, clips, numbers, transcripts or offers. Tested on made-up clips |
| `add-ons/swipe-to-your-ad/` (`SKILL.md`, `scripts/build_swipe.py`, `scripts/example-ad.json`) | Chen Lehner, method, format-card layout and build script from his own sessions on a client project | Chen's own work once client details are removed | Included, rewritten as generic tools with a made-up business. No client footage, prices, offers, claims or compliance rules. The music file the original used is not included |
| Herk Edit Kit (its skills, scripts, style library, cards, docs, examples) | Nate Herk, https://github.com/nateherkai/herk-edit-kit | MIT for the original kit; the teaching-kit material also carries a use permission that allows copying and sharing if the notice is kept | Pointed to. Install it from GitHub yourself |
| The brand assets in the Herk kit's examples (logo, brand guideline, brand tokens, some example projects) | The brand shown, not Nate and not this kit | Not licensed for reuse, per the kit's own LICENSE | Left out. Replace them with your own brand |
| HyperFrames and its skills (bundled inside the Herk kit) | HeyGen, https://github.com/heygen-com/hyperframes | Apache-2.0 | Pointed to (comes with the Herk kit) |
| GSAP (installed by the Herk kit from npm) | GreenSock / Webflow | Its own standard licence, https://gsap.com/community/standard-license/ | Pointed to (comes with the Herk kit) |
| whisper.cpp | ggml-org, https://github.com/ggml-org/whisper.cpp | MIT | Pointed to (installed with Homebrew); its model file is downloaded in `SETUP.md` |
| ffmpeg | The FFmpeg project, https://ffmpeg.org | LGPL/GPL depending on the build | Pointed to (installed with Homebrew) |
| `add-zooms` skill | Louise de Sadeleer, https://github.com/louisedesadeleer/add-zooms | MIT | Pointed to only. Get it from its GitHub page if you want punch-in zooms |
| `.claude/skills/` (`find-clips`, `video-brief`, `copy-a-style`) | Chen Lehner | Chen's own work | Included |
| `safe-zones/`, `engines/hyperframes/`, `review-board/`, `check_setup.sh` | Chen Lehner, built in his own sessions for his own Shorts | Chen's own work | Included, cleaned of personal recordings, paths and names |
| rea-video (an optional deeper breakdown for the `copy-a-style` skill) | JuneYaooo, https://github.com/JuneYaooo/rea-video | Apache-2.0. Its sound-separation models download on first use under their own licences | Pointed to. Installed from its own page, only if you want the skill |
| `video-use` skill | Browser Use, https://github.com/browser-use/video-use | MIT | Pointed to only. Get it from its GitHub page if you want it |
| Fonts used by the scripts (Futura, DIN Condensed) | Their publishers; they come with macOS | Use on your Mac under Apple's terms | Not included; scripts load them from the system. Change the font path on another system |
| `engines/remotion/` (the Remotion Shorts template, its scripts and default theme) | Chen Lehner, written for this kit | Chen's own work, MIT like the rest of this kit | Included. Remotion itself is installed from npm by `setup.sh` |
| Remotion (https://www.remotion.dev) | Remotion AG | Free for individuals and companies of up to 3 people; larger companies need a paid license (https://www.remotion.dev/license) | Pointed to and installed from npm. Check the license before using it at work |
| Styles made with `copy-a-style` | Whoever runs it | The style copies pacing, structure and look only. The other creator's footage, logos, brand and words are never copied | Made on your own Mac, saved in `styles/` |
| Any footage, audio, transcripts, renders or `.env` files | Whoever recorded or owns them | n/a | None included |

## The rule this kit follows

Chen's own rules, scripts and methods are included even when he worked them out on client jobs, but only after every client detail is stripped (names, places, footage, prices, offers, claims, compliance specifics, customer data). Kits and tools made by other people are pointed to, never bundled.
