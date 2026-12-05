# The review board

The review board is one place to see every video you are making with Claude. Each video or idea is a card, which is a plain text file. You watch the video on its card, type your notes under it, and Claude answers under each note. The card's status says whose turn it is, so neither of you has to ask "what's next?"

## What you need

- **Obsidian.** It is a free notes app. Use a recent version and turn on the built-in Bases feature (Settings, then Core plugins, then Bases). Bases is what turns the cards into a board.
- **Or no app at all.** The cards are plain text files, so the board also works without Obsidian. You edit the cards in any text editor, and `board.py` lists what is open. You need Python 3 for that, which Claude can run for you.

## Set it up in five steps

1. Copy this `review-board` folder into the kit's top folder and rename the copy `Videos`. (Your workspace means the folder you open Claude in, which is the kit's top folder. `Videos` is kept out of updates.)
2. Open that folder in Obsidian ("Open folder as vault"). If your workspace is already an Obsidian vault, you can skip this step, because the folder is already inside it.
3. Open `Videos.base`. This is the board. The two cards in `Example` show you what a filled-in board looks like, and you can delete that folder whenever you like. One example note is left open on purpose, so you can see how an unanswered note looks; `board.py` will list it until you delete `Example`.
4. Make your first card. Create a folder inside `Videos` named after the client or channel, copy `_templates/Video.md` into it, rename the copy to the video's title and fill in the fields at the top.
5. Say "check the videos" to Claude. Claude runs `python3 Videos/_tools/board.py`, which lists every open note you have left, every card that is Claude's turn and any card with a broken status. Claude works the open notes first, then its own cards.

`board.py` only reads the cards. It never changes anything, and it finds the board folder by its own location, so the folder can live anywhere.

## The tabs on the board

- **Kanban** opens first. It has one column per status and shows every card. Dragging a card to another column changes its status, so dragging a card to `approved` is you approving it. If this tab does not show up, update Obsidian. The other tabs work without it.
- **Review queue** shows only the cards waiting on you.
- **Ideas** shows the cards that have not been built yet.
- **Live** shows the videos that are public.
- **Everything** is the full list as a table.

The board shows every note in the vault that has both a `type` and a `status` field, except the template. If you keep other notes in the same vault that use both of those fields, ask Claude to limit the board to the `Videos` folder.

## Status: whose turn it is

| status | what it means | where you see it |
|---|---|---|
| `your-turn` | You have something to watch, pick or decide. The `check` field says exactly what, in one line. | Review queue |
| `our-turn` | Claude has work to do on it. The `check` field says what. | Kanban |
| `approved` | You set this yourself: the video is done. Claude writes the title and description options on the card, then sets `your-turn`. | Kanban |
| `on-hold` | You parked it. The `check` field says why and what would restart it. | Kanban |
| `idea` | It has not been built yet. | Ideas |
| `live` | It is public. The `youtube` field holds the link. | Live |
| `killed` | You said no. | Kanban only |

The one rule that matters most: whenever Claude stops working on a card and anything is waiting on you, the card is `your-turn` and `check` says what. Claude never leaves something that needs you in any other status, and never asks you to pick something that is not written on the card itself. When you answer, the card goes back to `our-turn` until the work is done.

## Notes: how you and Claude talk on a card

Everything goes under "Notes for Claude" at the bottom of the card.

- **You write plain lines,** anywhere in that section. Bullets, checkboxes, a word under an option ("This one") and a timestamp all count. Every plain line is one of your notes.
- **Claude writes only in quote lines** (lines starting with `>`), indented under the line it answers. Nothing Claude writes is ever a plain line.
  - `> ✅ Claude (YYYY-MM-DD): what changed` means your note is handled.
  - `> ❓ Claude (YYYY-MM-DD): the question`, followed by `> - option` lines, means you have to pick or decide.
- **Every quote line Claude writes starts with ✅, ❓ or `- `.** A quote line that starts with anything else is treated as you typing inside a reply, and `board.py` counts it as your note.
- **A ❓ carries everything you need right under it:** the options themselves, and a `[[link]]` to any file or card it mentions. Claude never writes "see above" or gives you a file to go and find. The `check` line follows the same rule.
- **A note is open** until a `> ✅` line sits under it. `board.py` finds every open note on every card, whatever the card's status.
- **Claude only writes ✅ when you can see the change.** That means the new video file exists, the card's `file` and `cover` point to it, and Claude has looked at the frames that changed. If the fix needs another step first, such as a headline pick or a new render, Claude writes ❓ or nothing.
- **Approving and killing.** Setting `status` to `approved`, ticking the `approve` checkbox at the top of the card or writing "approved" as a note all mean the video itself is done. Writing "kill" or ticking the `kill` checkbox means the card becomes `killed`. Claude unticks the box once it has acted on it.

## Card fields

- `client`: the client or channel the video is for.
- `type`: Long-form, Short, Ad, Explainer, or whatever kinds you make.
- `format` (optional): the style, such as Voiceover or B-roll cut.
- `status`: one of the seven in the table above.
- `approve` and `kill`: the two checkboxes described under Notes.
- `date`: when the video was made, or when the idea was logged. Add `length` and `versions` when you know them.
- `file`: the main video. `cover`: the picture shown on the card. `youtube`: the link once the video is uploaded.
- `check`: one line that says what is waiting and on whom. It is empty when nothing is waiting.

Keep one card per video idea, not one per file. Different cuts of the same video go on the same card.

## Layout

- `Videos.base`: the board.
- `<Client or channel>/<Title>.md`: one card per video or idea. A new client or channel gets a new folder.
- `_templates/Video.md`: the blank card you copy.
- `_tools/board.py`: the check Claude runs at the start of a session.
- `Example/`: two made-up cards for a made-up bakery.

The video files stay wherever they already are. A card only links to its video, so never move or rename a video to suit the board.
