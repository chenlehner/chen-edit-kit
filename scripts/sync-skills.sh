#!/bin/sh
# Copies the kit's skills from .claude/skills (Claude Code) to .agents/skills (Codex),
# so both assistants see the same skills. Run it after you change a skill.
cd "$(dirname "$0")/.." || exit 1
rm -rf .agents/skills
mkdir -p .agents
cp -R .claude/skills .agents/skills
echo "Copied .claude/skills to .agents/skills."
