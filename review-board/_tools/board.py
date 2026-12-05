#!/usr/bin/env python3
"""Start-of-session check for the video board. Rules: README.md in the board folder.

Lists every open note you left (a run of your plain lines under "Notes for Claude"
with no `> ✅` reply after it), the cards that are our turn, the cards waiting on
you, and any card with a status outside the allowed set. Reads only; changes nothing.
The board folder is the folder that holds this _tools folder, wherever you put it.
"""
import pathlib, re, sys

BOARD = pathlib.Path(__file__).resolve().parent.parent
STATUSES = {"your-turn", "our-turn", "approved", "on-hold", "idea", "live", "killed"}
SKIP_LINE = re.compile(r"^(Watch it, then|<!--)")

def front(text):
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    out = {}
    if m:
        for line in m.group(1).splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                out[k.strip()] = v.strip().strip('"')
    return out

def notes(text):
    """Return (open, asked) lists of your notes.

    Every plain line under "Notes for Claude" is one of your notes. Its answer is the
    first quote block that follows it, unless one of your lines at the same or a
    shallower indent comes first (then it has no answer and is open). Lines you write
    deeper under it (a continuation) are skipped over.
    """
    if "## Notes for Claude" not in text:
        return [], []
    rows = []
    for raw in text.split("## Notes for Claude", 1)[1].splitlines():
        s = raw.strip()
        if not s or SKIP_LINE.match(s):
            continue
        indent = len(raw.expandtabs(4)) - len(raw.expandtabs(4).lstrip())
        if s.startswith(">"):
            body = s.lstrip(">").strip()
            if not (body.startswith("✅") or body.startswith("❓") or body.startswith("- ")):
                s = body  # you typed inside a quote block: it's your note
        rows.append((indent, s))
    open_, asked = [], []
    for i, (ind, s) in enumerate(rows):
        if s.startswith(">"):
            continue
        state = "open"
        for ind2, s2 in rows[i + 1:]:
            if s2.startswith(">"):
                state = "open"
                block_start = rows.index((ind2, s2), i + 1)
                for ind3, s3 in rows[block_start:]:
                    if not s3.startswith(">"):
                        break
                    body = s3.lstrip("> ").strip()
                    if body.startswith("✅"):
                        state = "done"; break
                    if body.startswith("❓"):
                        state = "asked"; break
                break
            if ind2 <= ind:
                break
        if state == "open":
            open_.append([s])
        elif state == "asked":
            asked.append([s])
    return open_, asked

def main():
    open_notes, ours, yours, bad = [], [], [], []
    for card in sorted(BOARD.glob("*/*.md")):
        if card.parent.name.startswith("_"):
            continue
        text = card.read_text()
        fm = front(text)
        st, chk = fm.get("status", ""), fm.get("check", "")
        rel = card.relative_to(BOARD)
        if st not in STATUSES:
            bad.append(f"{rel}: status '{st}'")
        if st == "killed":
            continue
        if fm.get("kill") == "true":
            ours.append(f"{rel} | you ticked kill: set status killed, untick")
            continue
        if fm.get("approve") == "true":
            ours.append(f"{rel} | you ticked approve: write title options on the card, untick, then your-turn")
        o, _ = notes(text)
        for g in o:
            open_notes.append((rel, st, g))
        if st == "our-turn":
            ours.append(f"{rel} | {chk or '(check empty: say what the work is)'}")
        if st == "approved":
            ours.append(f"{rel} | you approved it: write title options on the card, then your-turn")
        if st == "your-turn":
            yours.append(f"{rel} | {chk or '(check empty: say what you should do)'}")
    print(f"OPEN NOTES FROM YOU ({len(open_notes)}): do these first")
    for rel, st, g in open_notes:
        print(f"- {rel} [{st}]")
        for line in g:
            print(f"    {line[:200]}")
    print(f"\nOUR TURN ({len(ours)})")
    for l in ours: print("- " + l)
    print(f"\nWAITING ON YOU, in your Review queue ({len(yours)})")
    for l in yours: print("- " + l)
    if bad:
        print(f"\nBROKEN STATUS ({len(bad)}): fix to one of {sorted(STATUSES)}")
        for l in bad: print("- " + l)
    return 0

if __name__ == "__main__":
    sys.exit(main())
