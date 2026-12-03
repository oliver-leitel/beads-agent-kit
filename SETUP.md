# Setup guide for a coding agent

You are a coding agent (Copilot, Claude Code or similar) and the user asked you
to set up or upgrade ratatouille (the kitchen workflow on top of beads) from
this repository.
Work through the steps **interactively**: explain briefly what you are about to
do, ask where a decision is the user's, and run the commands yourself when the
user agrees. Talk in the user's language (usually German). Keep it short.

Ground rules:
- Ask before installing software, before changing anything outside
  `~/ratatouille`, `~/.config/ratatouille`, `~/.copilot`, `~/.claude` and
  `~/.local`, and before touching any repository.
- This may be a company laptop: if the user is unsure whether tools may be
  installed, stop and let them clarify first.
- Never commit or push anything in the user's repositories. `.beads/` must
  stay out of git (stealth mode).
- Never read, print or store secrets.
- An upgrade must not lose anything: existing beads data, the repo list,
  settings and Hausstandard files are kept (install.sh never overwrites them;
  an old `~/.config/beads-agent-kit` is copied over once, never deleted).

## 1. Check the starting point

```bash
git --version; python3 --version; bd --version; go version
ls -d ~/ratatouille ~/beads-agent-kit ~/.config/ratatouille ~/.config/beads-agent-kit 2>/dev/null
command -v kueche && kueche check
command -v copilot claude tmux
```

Tell the user in two lines: fresh install or upgrade, and what is missing.
Python 3.8+ and git are required; `bd` (beads) is required; Go only if bd must be built.

## 2. Get or update the kit

- Not present: `git clone <repo-url> ~/ratatouille` (the URL the user gave you;
  if cloning fails, ask the user to clone it).
- Present as `~/ratatouille`: `git -C ~/ratatouille pull --ff-only`.
- Old clone `~/beads-agent-kit` (the repo was renamed): ask, then
  `mv ~/beads-agent-kit ~/ratatouille && git -C ~/ratatouille remote set-url origin <repo-url> && git -C ~/ratatouille pull --ff-only`.
- If pulling fails because of local changes, show `git status` and ask.
- Migration of the old Werkstatt/beads-agent-kit setup happens in install.sh.

## 3. Install beads if missing (ask first)

Preferred: `go install github.com/steveyegge/beads/cmd/bd@latest` (Go 1.24+),
then make sure `$(go env GOPATH)/bin` is on PATH. Otherwise point the user to the
installation options in the beads README and wait. Then:

```bash
git config --global beads.role maintainer   # avoids a warning with bd -C
```

**Telemetry:** bd sends anonymous usage metrics (command names, version, OS)
by default. Show `bd metrics`, explain this in one sentence and ask whether to
turn it off; on a company laptop recommend `bd metrics off`.

## 4. Choose the agent tools

Ask which tools the user works with: GitHub Copilot (Copilot CLI and/or VS
Code), Claude Code, or both. The Küchenchef can start the Koch himself only from
a terminal agent (Copilot CLI or Claude Code); in VS Code the user switches agents. This decides the install flags:
`./install.sh` (Copilot), `./install.sh --claude` (both),
`./install.sh --claude --no-copilot` (Claude Code only).

Run it now once, so the config files exist:

```bash
~/ratatouille/install.sh [flags]
```

## 5. Repositories (`~/.config/ratatouille/repos`)

1. If the file already has entries (upgrade), show them and ask whether
   anything changes. Otherwise ask which repositories the user works in
   (paths); offer to look for git repos in common places (`~/repos`, `~/src`,
   `~/code`, `~/projects`, `~/git`) and let the user pick.
2. Planning repo for cross-repo work, meetings, reviews, learning topics:
   propose `~/arbeit`. If it does not exist and the user agrees:
   `mkdir -p ~/arbeit && cd ~/arbeit && git init -q && bd init --stealth -p arbeit`.
3. For every chosen repo without `.beads/`: ask, then
   `cd <repo> && bd init --stealth`. If the repo already has a committed
   `.beads/` (team uses beads), do not init; just add it to the list.
   Check afterwards that `.beads` is listed in `<repo>/.git/info/exclude` for
   stealth repos, and that `git status` in the repo shows no `.beads` files.
4. Write the list: one path per line, `planning: ~/arbeit` first.

## 6. Models per role (`~/.config/ratatouille/config`)

Explain the three roles in one line each:
**Küchenchef** plans with the user, writes bons (beads), runs the kitchen and keeps the Schichtbuch;
**Koch** cooks one bon at a time with a fresh context;
**Abschmecker** reviews against acceptance criteria and the Hausstandard.

- Copilot: ask the user to open the model picker and tell you the names that
  are available (the company licence decides). Recommend a strong model for
  Küchenchef and Abschmecker and a fast/cheap one for the Koch. Write them
  exactly as the CLI expects them (Copilot CLI: `/model` lists them, e.g.
  `model.koch=claude-haiku-4.5`). Empty is fine (uses the current model).
- Claude Code: `claude.model.<role>=opus|sonnet|haiku|inherit`.
- Runner for `kueche kochen`: `runner=copilot` or `runner=claude` (empty = auto).
  Explain the headless permissions in `config.example` (the Koch may write files
  and use the shell in the repo; `git push` and `gh` are denied) and ask whether
  that is acceptable on this machine; adjust `copilot.allow.koch` /
  `copilot.deny.koch` if the user wants it narrower.

## 7. Tickets (optional)

Ask whether they use Jira, GitHub Issues or similar, and the URL pattern of a
ticket. Set `ticket_url=https://<host>/browse/{ref}` (Jira) or
`https://github.com/<org>/<repo>/issues/{ref}`. Do not put tokens there; the kit
only builds links.

## 8. Hausstandard (Definition of Done)

Show `~/.config/ratatouille/hausstandard/default.md` and ask whether it fits. For each
repo, offer to derive concrete commands from the repo (Makefile targets,
package.json scripts, CI workflow files, README): propose a
`~/.config/ratatouille/hausstandard/<repo-folder-name>.md` with the exact test, lint
and build commands, and write it after the user confirms.

## 9. Quick-capture alias (optional)

Offer `alias bon='kueche bon'` for the user's shell rc file (`~/.bashrc`,
`~/.zshrc`). Show the line and the file, append only after a yes. Also make sure
`~/.local/bin` is on PATH (same rc file, with consent).

## 10. Finish

```bash
~/ratatouille/install.sh [flags]   # again, to render agents with the models
kueche check
```

Explain remaining warnings. Then give the user a short start guide:

- Copilot CLI: `copilot --agent kuechenchef` and talk to the Küchenchef only;
  he cooks with `kueche kochen <id>` (watch with `tmux attach -t kueche`).
  VS Code: pick `kuechenchef`, `koch` or `abschmecker` in the agent picker (a new
  chat per bon; reload VS Code if the agents do not show up).
- Claude Code: `claude --agent kuechenchef`.
- `bonleiste` for the board in the browser, `kueche briefing` before the daily.
- First sentence for the Küchenchef: "Was steht heute auf der Karte?" or "Wo waren wir?"

Updating later: `git -C ~/ratatouille pull && ~/ratatouille/install.sh [flags]`
(or ask an agent to follow this file again).
