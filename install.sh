#!/usr/bin/env bash
# Install the deep-learn skill for Claude Code (personal skills folder).
# Usage: ./install.sh            (from a clone)   or   curl -fsSL <raw url>/install.sh | bash
set -euo pipefail
REPO="https://github.com/shbhatnagar/deep-learn.git"
SRC="${DEEP_LEARN_HOME:-$HOME/.deep-learn}"
DEST="${CLAUDE_SKILLS_DIR:-$HOME/.claude/skills}/deep-learn"

here="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")" 2>/dev/null && pwd || true)"
if [ -n "$here" ] && [ -f "$here/skills/deep-learn/SKILL.md" ]; then
  SRC="$here"                                  # running from a clone: link to it
elif [ -d "$SRC/.git" ]; then
  git -C "$SRC" pull --ff-only --quiet          # already installed: update
else
  git clone --depth 1 --quiet "$REPO" "$SRC"
fi

command -v python3 >/dev/null || echo "note: python3 not found; the mind map and diagrams need it"
mkdir -p "$(dirname "$DEST")"
if [ -e "$DEST" ] && [ ! -L "$DEST" ]; then
  echo "stop: $DEST exists and is not a link; move it away and run again" >&2; exit 1
fi
ln -sfn "$SRC/skills/deep-learn" "$DEST"
echo "deep-learn installed: $DEST -> $SRC/skills/deep-learn"
echo "Try it: open Claude Code and say \"Teach me <topic>. Goal: ... I already know: ...\""
