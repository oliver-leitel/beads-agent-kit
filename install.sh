#!/usr/bin/env bash
# Installs or upgrades ratatouille. Safe to run again: your beads data, repo
# list, settings and Hausstandard files are never overwritten.
#   ./install.sh               -> GitHub Copilot (~/.copilot/skills, ~/.copilot/agents)
#   ./install.sh --claude      -> additionally Claude Code (~/.claude/skills, ~/.claude/agents)
#   ./install.sh --no-copilot  -> skip the Copilot targets (combine with --claude)
#   ./install.sh --check       -> only report what is installed (kueche check)
set -euo pipefail

here=$(cd "$(dirname "$0")" && pwd)
copilot=1 claude=0 check=0
for a in "$@"; do
  case "$a" in
    --claude) claude=1 ;;
    --no-copilot) copilot=0 ;;
    --check) check=1 ;;
    -h|--help) sed -n '2,8p' "$0"; exit 0 ;;
    *) echo "unknown option: $a" >&2; exit 2 ;;
  esac
done

if [ "$check" = 1 ]; then
  [ -x "$HOME/.local/bin/kueche" ] && exec "$HOME/.local/bin/kueche" check
  echo "kueche not installed yet - run ./install.sh"; exit 1
fi

command -v python3 >/dev/null || { echo "python3 is required" >&2; exit 1; }
command -v bd >/dev/null || echo "note: bd not found - install beads first (see README)" >&2

# 0. Upgrade from the old beads-agent-kit / Werkstatt layout (copies, never deletes data).
python3 "$here/bin/migrate.py"

# 1. Personal configuration: created once, never overwritten.
cfg="$HOME/.config/ratatouille"
mkdir -p "$cfg/hausstandard"
copy_once() { if [ ! -e "$2" ]; then cp "$1" "$2"; echo "created:   $2"; else echo "kept:      $2"; fi; }
copy_once "$here/repos.example" "$cfg/repos"
copy_once "$here/config.example" "$cfg/config"
copy_once "$here/hausstandard/default.md" "$cfg/hausstandard/default.md"

# 2. Tools: kueche and bonleiste in ~/.local/bin.
share="$HOME/.local/share/ratatouille/bin"
mkdir -p "$share" "$HOME/.local/bin"
cp "$here/bin/kueche" "$here/bin/bonleiste" "$here/bin/bonleiste.html" "$here/bin/kitlib.py" "$share/"
chmod +x "$share/kueche" "$share/bonleiste"
for t in kueche bonleiste; do ln -sf "$share/$t" "$HOME/.local/bin/$t"; done
echo "installed: ~/.local/bin/kueche, ~/.local/bin/bonleiste"
case ":$PATH:" in *":$HOME/.local/bin:"*) ;; *) echo "note: add ~/.local/bin to PATH" ;; esac

# 3. Skill and the brigade (Küchenchef, Koch, Abschmecker).
skill() { mkdir -p "$1/kueche"; cp "$here/skills/kueche/SKILL.md" "$1/kueche/SKILL.md"; echo "installed: $1/kueche"; }
args=()
if [ "$copilot" = 1 ]; then skill "$HOME/.copilot/skills"; args+=(--copilot "$HOME/.copilot/agents"); fi
if [ "$claude" = 1 ]; then skill "$HOME/.claude/skills"; args+=(--claude "$HOME/.claude/agents"); fi
if [ ${#args[@]} -gt 0 ]; then python3 "$here/bin/render_agents.py" "${args[@]}"; fi

echo
echo "Next: edit $cfg/repos (models in $cfg/config), then: kueche check"
