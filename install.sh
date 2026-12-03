#!/usr/bin/env bash
# Installs the beads-workflow skill as a personal skill for coding agents.
#   ./install.sh            -> ~/.copilot/skills (GitHub Copilot)
#   ./install.sh --claude   -> additionally ~/.claude/skills (Claude Code)
#   ./install.sh --check    -> only report what is installed
set -euo pipefail

here=$(cd "$(dirname "$0")" && pwd)
src="$here/skills/beads-workflow"
targets=("$HOME/.copilot/skills")
check=0
for a in "$@"; do
  case "$a" in
    --claude) targets+=("$HOME/.claude/skills") ;;
    --check) check=1 ;;
    -h|--help) sed -n '2,5p' "$0"; exit 0 ;;
    *) echo "unknown option: $a" >&2; exit 2 ;;
  esac
done

if command -v bd >/dev/null 2>&1; then
  echo "bd: $(bd --version 2>/dev/null | head -1)"
else
  echo "bd: not found - install beads first (see README)" >&2
fi

cfg="$HOME/.config/beads-agent-kit/repos"
if [ "$check" = 1 ]; then
  [ -f "$cfg" ] && echo "repo list: $cfg ($(grep -cvE '^\s*(#|$)' "$cfg") entries)" || echo "repo list: missing ($cfg)"
elif [ ! -f "$cfg" ]; then
  mkdir -p "$(dirname "$cfg")"
  cp "$here/repos.example" "$cfg"
  echo "created repo list template: $cfg (edit it)"
fi

for t in "${targets[@]}"; do
  dest="$t/beads-workflow"
  if [ "$check" = 1 ]; then
    if [ -f "$dest/SKILL.md" ]; then
      cmp -s "$src/SKILL.md" "$dest/SKILL.md" && echo "ok:       $dest" || echo "outdated: $dest"
    else
      echo "missing:  $dest"
    fi
    continue
  fi
  mkdir -p "$dest"
  cp "$src/SKILL.md" "$dest/SKILL.md"
  echo "installed: $dest"
done
