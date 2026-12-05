#!/bin/sh
# The no-Claude half of the nightly run. Free: it uses no Claude messages at all.
# For every new recording (oldest first) it:
#   1. transcribes it on this Mac (whisper.cpp),
#   2. finds and fixes the stretches where the transcriber got stuck (fix-loops.mjs),
#   3. lists the places that sound private (privacy.mjs flag), for Claude to check first.
# It leaves the reading, the off-limits calls and the morning list to Claude (the find-clips skill).
# A recording that breaks is written in the ledger as "failed", and the next run tries it again.
#
# It never writes into the recordings folder and never moves, renames or deletes a recording.
#
# Usage: sh nightly-prep.sh "<your clips folder>"
#        sh nightly-prep.sh "<your clips folder>" --then-claude
# --then-claude: when there was something new, it then starts Claude Code with no window
# (claude -p) to do the reading and write the morning list. That part uses your Claude plan.
# Everything it does is written to <your clips folder>/logs/nightly-prep.log as well as the screen.

set -u
HERE=$(cd "$(dirname "$0")" && pwd)
PROJECT="${1:-}"
THEN_CLAUDE="${2:-}"
[ -n "$PROJECT" ] || { echo "Usage: sh nightly-prep.sh \"<your clips folder>\""; exit 1; }
mkdir -p "$PROJECT/transcripts" "$PROJECT/logs"
LOG="$PROJECT/logs/nightly-prep.log"
say_log() { echo "$(date '+%Y-%m-%d %H:%M') $*" | tee -a "$LOG"; }

say_log "start"
rm -f "$PROJECT/logs/.ready"
LIST=$(node "$HERE/scan.mjs" --project "$PROJECT" --json) || { say_log "FAILED: could not list recordings"; exit 1; }
# One "name<TAB>path" line per recording, oldest first.
ROWS=$(printf '%s' "$LIST" | node -e 'let s="";process.stdin.on("data",d=>s+=d).on("end",()=>{for(const r of JSON.parse(s).recordings)console.log(r.name+"\t"+r.path)})')
[ -n "$ROWS" ] || { say_log "no new recordings"; exit 0; }

printf '%s\n' "$ROWS" | while IFS="$(printf '\t')" read -r NAME FILE; do
  STEM="${NAME%.*}"
  OUT="$PROJECT/transcripts/$STEM"
  say_log "preparing: $NAME"
  if [ ! -f "$OUT.json" ]; then
    if ! node "$HERE/transcribe.mjs" "$FILE" --output "$OUT.json" >>"$LOG" 2>&1; then
      node "$HERE/ledger.mjs" --project "$PROJECT" "$NAME" failed "transcription failed; see logs/nightly-prep.log" >/dev/null
      say_log "FAILED: $NAME (transcription)"; continue
    fi
  fi
  if ! node "$HERE/fix-loops.mjs" "$OUT.json" --recording "$FILE" >>"$LOG" 2>&1; then
    node "$HERE/ledger.mjs" --project "$PROJECT" "$NAME" failed "loop fix failed; see logs/nightly-prep.log" >/dev/null
    say_log "FAILED: $NAME (loop fix)"; continue
  fi
  node "$HERE/privacy.mjs" flag "$OUT.fixed.json" > "$OUT.privacy-flags.txt" 2>>"$LOG"
  say_log "ready for Claude: $NAME"
  touch "$PROJECT/logs/.ready"
done

if [ "$THEN_CLAUDE" = "--then-claude" ] && [ -f "$PROJECT/logs/.ready" ]; then
  say_log "starting Claude to read the recordings and write the morning list"
  RECORDINGS=$(node -e 'import("'"$HERE"'/lib.mjs").then(l=>console.log(l.expandHome(l.readSettings(process.argv[1]).recordings_folder)))' "$PROJECT")
  cd "$PROJECT" && claude -p "Use the find-clips skill in nightly mode. The clips folder is the current folder. nightly-prep.sh has already transcribed tonight's new recordings and fixed the stuck stretches. Read each one, decide what is off-limits, update the ledger and write today's morning list. Never upload, post, send, move or delete anything." \
    --permission-mode acceptEdits \
    --allowedTools "Read" "Write" "Edit" "Glob" "Grep" "Bash(node:*)" "Bash(ffmpeg:*)" "Bash(ffprobe:*)" \
    --add-dir "$RECORDINGS" >>"$LOG" 2>&1 || say_log "FAILED: the Claude step stopped; open the log, or run the skill by hand"
fi
say_log "end"
