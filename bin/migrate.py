#!/usr/bin/env python3
"""One-time migration from the old beads-agent-kit/Werkstatt layout to ratatouille.

Copies (never moves) ~/.config/beads-agent-kit to ~/.config/ratatouille if the
new one does not exist yet, renaming the role keys; retires the old skill
directory and tool links into ~/.local/share/ratatouille/backup.
"""
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kitlib import CONFIG_DIR, LEGACY_CONFIG_DIR  # noqa: E402

HOME = Path.home()
BACKUP = HOME / ".local" / "share" / "ratatouille" / "backup"
RENAMES = {"meister": "kuechenchef", "geselle": "koch", "pruefer": "abschmecker"}


def migrate_config():
    if CONFIG_DIR.exists() or not LEGACY_CONFIG_DIR.exists():
        return
    CONFIG_DIR.mkdir(parents=True)
    old_repos = LEGACY_CONFIG_DIR / "repos"
    if old_repos.exists():
        shutil.copy2(old_repos, CONFIG_DIR / "repos")
    old_cfg = LEGACY_CONFIG_DIR / "config"
    if old_cfg.exists():
        lines = []
        for line in old_cfg.read_text().splitlines():
            for old, new in RENAMES.items():
                line = line.replace(f"model.{old}=", f"model.{new}=")
            lines.append(line)
        (CONFIG_DIR / "config").write_text("\n".join(lines) + "\n")
    old_dod = LEGACY_CONFIG_DIR / "dod"
    if old_dod.is_dir():
        shutil.copytree(old_dod, CONFIG_DIR / "hausstandard")
    print(f"migrated:  {LEGACY_CONFIG_DIR} -> {CONFIG_DIR} (old directory left untouched)")


def retire_old_install():
    for base in (HOME / ".copilot" / "skills", HOME / ".claude" / "skills"):
        old = base / "beads-workflow"
        skill = old / "SKILL.md"
        if skill.exists() and "name: beads-workflow" in skill.read_text(encoding="utf-8"):
            BACKUP.mkdir(parents=True, exist_ok=True)
            target = BACKUP / f"{base.parent.name}-skill-beads-workflow"
            if target.exists():
                shutil.rmtree(target)
            shutil.move(str(old), str(target))
            print(f"retired:   {old} (replaced by the 'kueche' skill)")
    old_share = HOME / ".local" / "share" / "beads-agent-kit"
    for name in ("werkstatt", "beads-board"):
        link = HOME / ".local" / "bin" / name
        if link.is_symlink() and str(old_share) in str(link.resolve()):
            link.unlink()
            print(f"retired:   {link} (now: {'kueche' if name == 'werkstatt' else 'bonleiste'})")


if __name__ == "__main__":
    migrate_config()
    retire_old_install()
