#!/usr/bin/env bash
# Links each dstack skill into ~/.claude/skills as a directory junction, so the repo stays the only copy.
set -euo pipefail
repo_skills="$(cd "$(dirname "$0")/../skills" && pwd)"
for skill in "$repo_skills"/d-*; do
  name="$(basename "$skill")"
  target="$HOME/.claude/skills/$name"
  if [ -e "$target" ]; then
    echo "exists: $name"
  else
    cmd //c mklink //J "$(cygpath -w "$target")" "$(cygpath -w "$skill")" > /dev/null
    echo "linked: $name"
  fi
done
