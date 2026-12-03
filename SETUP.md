# Setup guide for a coding agent

You are a coding agent (Copilot, Claude Code or similar) and the user asked you
to set up or upgrade the beads-agent-kit ("Werkstatt") from this repository.
Work through the steps **interactively**: explain briefly what you are about to
do, ask where a decision is the user's, and run the commands yourself when the
user agrees. Talk in the user's language (usually German). Keep it short.

Ground rules:
- Ask before installing software, before changing anything outside
  `~/beads-agent-kit`, `~/.config/beads-agent-kit`, `~/.copilot`, `~/.claude`
  and `~/.local`, and before touching any repository.
- This may be a company laptop: if the user is unsure whether tools may be
  installed, stop and let them clarify first.
- Never commit or push anything in the user's repositories. `.beads/` must
  stay out of git (stealth mode).
- Never read, print or store secrets.
- An upgrade must not lose anything: existing beads data, the repo list,
  settings and Definition of Done files are kept (install.sh never overwrites them).

## 1. Check the starting point

```bash
git --version; python3 --version; bd --version; go version
ls -d ~/beads-agent-kit ~/.config/beads-agent-kit 2>/dev/null
command -v werkstatt && werkstatt doctor
```

Tell the user in two lines: fresh install or upgrade, and what is missing.
Python 3.8+ and git are required; `bd` (beads) is required; Go only if bd must be built.

## 2. Get or update the kit

- Not present: `git clone <repo-url> ~/beads-agent-kit` (the URL the user gave
  you; it may be private, so the user's git credentials must work; if cloning
  fails, ask the user to clone it).
- Present: `git -C ~/beads-agent-kit pull --ff-only`. If that fails because of
  local changes, show `git -C ~/beads-agent-kit status` and ask.
- Older installs used `board/` inside the kit; nothing to migrate by hand.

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

Ask which tools the user works with: GitHub Copilot (VS Code / Copilot CLI),
Claude Code, or both. This decides the install flags:
`./install.sh` (Copilot), `./install.sh --claude` (both),
`./install.sh --claude --no-copilot` (Claude Code only).

Run it now once, so the config files exist:

```bash
~/beads-agent-kit/install.sh [flags]
```

## 5. Repositories (`~/.config/beads-agent-kit/repos`)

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

## 6. Models per role (`~/.config/beads-agent-kit/config`)

Explain the three roles in one line each:
**Meister** plans with the user, orchestrates and keeps a log;
**Geselle** implements one bead at a time with a fresh context;
**Prüfer** reviews against acceptance criteria and the Definition of Done.

- Copilot: ask the user to open the model picker and tell you the names that
  are available (the company licence decides). Recommend a strong model for
  Meister and Prüfer and a fast/cheap one for Geselle. Write them exactly as
  shown in the picker, e.g. `model.geselle=Claude Haiku 4.5 (copilot)`. Empty is
  fine (uses the currently selected model).
- Claude Code: `claude.model.<role>=opus|sonnet|haiku|inherit`.

## 7. Tickets (optional)

Ask whether they use Jira, GitHub Issues or similar, and the URL pattern of a
ticket. Set `ticket_url=https://<host>/browse/{ref}` (Jira) or
`https://github.com/<org>/<repo>/issues/{ref}`. Do not put tokens there; the kit
only builds links.

## 8. Definition of Done

Show `~/.config/beads-agent-kit/dod/default.md` and ask whether it fits. For each
repo, offer to derive concrete commands from the repo (Makefile targets,
package.json scripts, CI workflow files, README): propose a
`~/.config/beads-agent-kit/dod/<repo-folder-name>.md` with the exact test, lint
and build commands, and write it after the user confirms.

## 9. Quick-capture alias (optional)

Offer `alias todo='werkstatt todo'` for the user's shell rc file (`~/.bashrc`,
`~/.zshrc`). Show the line and the file, append only after a yes. Also make sure
`~/.local/bin` is on PATH (same rc file, with consent).

## 10. Finish

```bash
~/beads-agent-kit/install.sh [flags]   # again, to render agents with the models
werkstatt doctor
```

Explain remaining warnings. Then give the user a short start guide:

- Copilot: in the chat's agent picker choose **meister** for planning and the
  day, **geselle** for "Bearbeite <id>", **pruefer** for "Prüfe <id>". A new
  chat per Geselle task keeps the context fresh. (VS Code may need a reload to
  pick up new agents.)
- Claude Code: `claude --agent meister` starts a session as Meister; the
  Meister can call the Geselle and the Prüfer as subagents, one at a time.
- `beads-board` for the overview in the browser, `werkstatt standup` before the daily.
- First sentence for the Meister: "Lass uns den Tag planen" or "Wo waren wir?"

Updating later: `git -C ~/beads-agent-kit pull && ~/beads-agent-kit/install.sh [flags]`
(or ask an agent to follow this file again).
