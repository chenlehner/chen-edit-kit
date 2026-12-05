#!/bin/sh
# Sets up (or removes) a Mac timer that runs nightly-prep.sh every night.
# This is the launchd option. Use it if you don't use the Claude desktop app's scheduled tasks.
#
#   sh schedule-mac.sh on  "<your clips folder>"              transcribe and fix every night at 1:30am
#   sh schedule-mac.sh on  "<your clips folder>" 02:15        pick another time
#   sh schedule-mac.sh on  "<your clips folder>" 01:30 --then-claude
#                                                             also start Claude afterwards to write the morning list
#   sh schedule-mac.sh off                                    remove the timer
#   sh schedule-mac.sh status                                 is it set up?
#   sh schedule-mac.sh show "<your clips folder>"             print the timer file without installing it
#
# The Mac has to be awake. If it is asleep at the set time, macOS runs the job when it next wakes.
# If it is shut down, that night is skipped, and the next run picks up every recording it missed.
set -u
LABEL="com.find-clips.nightly"
PLIST="$HOME/Library/LaunchAgents/$LABEL.plist"
HERE=$(cd "$(dirname "$0")" && pwd)
JOB="${1:-}"

esc() { printf '%s' "$1" | sed -e 's/&/\&amp;/g' -e 's/</\&lt;/g' -e 's/>/\&gt;/g'; }

make_plist() {
  PROJECT="$1"; TIME="${2:-01:30}"; EXTRA="${3:-}"
  HOUR=$(printf '%s' "$TIME" | cut -d: -f1 | sed 's/^0//'); MIN=$(printf '%s' "$TIME" | cut -d: -f2 | sed 's/^0//')
  [ -n "$HOUR" ] || HOUR=0; [ -n "$MIN" ] || MIN=0
  # launchd starts with almost no PATH, so remember where node, ffmpeg, whisper-cli and claude live now.
  P="/usr/bin:/bin:/usr/sbin:/sbin"
  for t in node ffmpeg whisper-cli claude; do d=$(dirname "$(command -v $t 2>/dev/null || echo /x/x)"); [ "$d" != "/x" ] && P="$d:$P"; done
  EXTRA_ARG=""; [ -n "$EXTRA" ] && EXTRA_ARG="<string>$EXTRA</string>"
  cat <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>$LABEL</string>
  <key>ProgramArguments</key>
  <array><string>/bin/sh</string><string>$(esc "$HERE/nightly-prep.sh")</string><string>$(esc "$PROJECT")</string>$EXTRA_ARG</array>
  <key>EnvironmentVariables</key><dict><key>PATH</key><string>$(esc "$P")</string></dict>
  <key>StartCalendarInterval</key><dict><key>Hour</key><integer>$HOUR</integer><key>Minute</key><integer>$MIN</integer></dict>
  <key>StandardOutPath</key><string>$(esc "$PROJECT/logs/launchd.log")</string>
  <key>StandardErrorPath</key><string>$(esc "$PROJECT/logs/launchd.log")</string>
  <key>LowPriorityIO</key><true/>
  <key>Nice</key><integer>10</integer>
</dict>
</plist>
EOF
}

case "$JOB" in
  on)
    PROJECT="${2:-}"; [ -n "$PROJECT" ] || { echo "Say which clips folder: sh schedule-mac.sh on \"<folder>\""; exit 1; }
    mkdir -p "$PROJECT/logs" "$HOME/Library/LaunchAgents"
    make_plist "$PROJECT" "${3:-01:30}" "${4:-}" > "$PLIST"
    launchctl bootout "gui/$(id -u)/$LABEL" 2>/dev/null
    launchctl bootstrap "gui/$(id -u)" "$PLIST" && echo "Timer set: every night at ${3:-01:30}. Log: $PROJECT/logs/nightly-prep.log" ;;
  off)
    launchctl bootout "gui/$(id -u)/$LABEL" 2>/dev/null
    [ -f "$PLIST" ] && mv "$PLIST" "$HOME/.Trash/" && echo "Timer removed (the file went to the Trash)." || echo "No timer was set." ;;
  status)
    launchctl print "gui/$(id -u)/$LABEL" >/dev/null 2>&1 && echo "Timer is set: $PLIST" || echo "No timer is set." ;;
  show)
    make_plist "${2:-<your clips folder>}" "${3:-01:30}" "${4:-}" ;;
  *)
    sed -n '2,14p' "$0" | sed 's/^# \{0,1\}//' ;;
esac
