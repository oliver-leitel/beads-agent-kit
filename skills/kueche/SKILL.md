---
name: kueche
description: Personal task tracking with beads (bd) for coding agents, across one or several repositories. Use when the user wants to plan or break down work, asks "what's next" / "was steht an" / "Überblick", wants to pick up a task, plans work spanning several repos, asks for a standup/briefing or weekly review, wants a PR description from a task, or says "save context", "Kontext sichern", "handoff", "wrap up" or "pause". Also use at the start of a session in a repo that contains a .beads/ directory, and before ending a session in which code changed.
---

# Kitchen workflow with beads (ratatouille)

`bd` (beads) is the user's personal issue tracker. It lives in the repository
(`.beads/`, often in stealth mode, i.e. local only and never committed). Use it as
the single source of truth for what is planned, in progress, decided and next.
Do not keep separate TODO lists in markdown files or in chat.

Check that it is available first: `bd status`. If the repo has no `.beads/`,
ask the user whether to run `bd init --stealth` (personal, not committed) before
creating anything.

## Rules

- Never commit or push `.beads/` unless the user explicitly says so.
- Never put secrets, tokens, customer data or personal data into beads.
- Write titles and descriptions so that a fresh agent with no chat history can
  continue: what, why, where in the code, how to verify.
- Prefer `--append-notes` over `--notes` (the latter replaces existing notes).
- Keep the user informed: after creating or closing beads, list the IDs and titles.
- When work has a ticket (Jira, GitHub issue, ...), store its key on the bead:
  `--external-ref ABC-123` (on `bd create` or `bd update`). The ticket system
  stays the team's source of truth; beads are the personal breakdown below it.

The kit (ratatouille) also installs the `kueche` command (helpers below) and
three agents: **kuechenchef** (plans with the user, orchestrates, keeps the
Schichtbuch), **koch** (cooks one bead) and **abschmecker** (reviews). Kitchen
words used with the user: bon = bead, Gericht = epic, Bonleiste = board,
Schichtbuch = running log, Kochbuch = `bd remember`, Hausstandard = Definition
of Done. Without the agents, this skill alone covers the same flows.

## Flow 1: Plan and break down work

Use when the user describes a feature, bug or larger change.

1. Clarify the goal and the acceptance criteria in one or two questions if they
   are genuinely unclear; otherwise proceed.
2. For anything bigger than about an hour, create an epic and child tasks:
   ```bash
   bd create -t epic -p 2 "Short goal" -d "Context, why, constraints"
   bd create -t task -p 2 --parent <epic-id> "Step title" \
     -d "What to change, where (files/modules), approach" \
     --acceptance "- Tests for X pass
   - Behaviour Y verified manually"
   ```
3. Express order with dependencies (the first issue depends on the second):
   `bd dep add <later-id> <earlier-id>`
4. Show the result with `bd children <epic-id>` (or `bd show <epic-id>`) and
   `bd ready`.

Good slices are independently testable and mergeable. Note open questions as
their own task (`-t spike` or `-t decision`) instead of guessing.

## Flow 2: Pick up and work on the next task

1. `bd ready` lists unblocked work; choose the highest priority one, or the one
   the user names. Read it fully: `bd show <id>`.
2. Claim it: `bd update <id> --claim`.
3. Work on a feature branch `<ticket-or-bead-id>-<short-slug>` (create it if you
   are on the default branch); commit messages start with the ticket key or
   bead ID. Never push or open a PR unless the user asks. When you discover unrelated work or a bug on the way, do not
   switch tasks: capture it and continue.
   ```bash
   bd create -t bug -p 2 "Found: ..." -d "Where, how to reproduce" --deps discovered-from:<id>
   ```
4. Record decisions as you make them (short, with the reason):
   `bd update <id> --append-notes "Decision: use X instead of Y because Z"`
5. Before closing: run the Hausstandard / Definition of Done (`kueche hausstandard` prints the
   checklist for the current repo; otherwise the project's tests/linters) and
   check every acceptance criterion.
6. Close with a one-line summary: `bd close <id> -r "What was done, how verified"`.
7. Run `bd ready` and tell the user what is next.

## Flow 3: Save context (handoff)

Use when the user says "save context", "Kontext sichern", "handoff", "pause" or
"wrap up", when the conversation gets long, or before the session ends with
unfinished work. The goal: a new session (or another agent, or the user next
week) can continue without this chat.

1. Find or create the bead for the current work (`bd list --status in_progress`;
   if none fits, create one with the goal of this session).
2. Append a structured handoff from this conversation:
   ```bash
   bd update <id> --append-notes "Handoff $(date +%F):
   Goal: ...
   State: done ... / in progress ... / not started ...
   Changed: files, branch name, last commit (git status / git log -1 --oneline)
   Decisions: ... (why)
   Next steps: 1. ... 2. ...
   Open questions: ...
   How to verify: commands/tests"
   ```
3. Create beads for concrete follow-ups that are not part of this bead.
4. Store durable, cross-task knowledge (not task state) as memories:
   `bd remember "Integration tests need the VPN and TEST_DB_URL set"`
   Check existing ones first with `bd memories <keyword>` to avoid duplicates.
5. Report to the user: which bead holds the handoff, the next step, and
   uncommitted git changes if any.

Save context proactively as well: after a bead is finished, after a decision,
and before switching topics, append a short dated checkpoint (3 to 6 lines) to
the bead you are working on. Do not wait for the user to ask.

## Briefing, weekly review, PR text, cooking

- "Standup", "Briefing", "Daily", "was habe ich gestern gemacht": run `kueche briefing`
  (closed since the last working day, in progress, blockers, across all repos)
  and turn it into two or three sentences if the user wants prose.
- "Wochenrückblick", weekly report: `kueche woche` (optionally `--seit YYYY-MM-DD`).
- PR description: `kueche anrichten <id>` (epic or bead: goal, changes from the
  children, acceptance criteria, ticket link). Show it; do not open the PR
  yourself unless asked.
- Quick capture from anywhere: `kueche bon "Text" [--ticket ABC-1] [-p 1]`
  goes into the planning repo (or `-r <repo>`).
- Let a fresh agent implement or review one bead headless (one at a time):
  `kueche kochen <id>` / `kueche abschmecken <id>`, then `kueche warten` until
  it reports "Fertig"; read the bead afterwards. Normally the Küchenchef does this.

If `kueche` is not installed, use the equivalent bd commands
(`bd list --all --closed-after <date>`, `bd list --status in_progress`, `bd blocked`).

## Several repositories

Each code repository has its own beads database (`.beads/` in that repo). Work
that spans repositories lives in a central planning repo (e.g. `~/arbeit`).
The user lists all repos in `~/.config/ratatouille/repos`: one path per
line, `#` starts a comment, `~` is allowed. The line starting with `planning:`
names the central planning repo. Example:

```
planning: ~/arbeit
~/repos/billing-service
~/repos/web-frontend
```

Every bd command can target another repo with `-C`, wherever you are:
`bd -C ~/repos/billing-service ready`. The ID prefix tells you which repo an
issue belongs to (e.g. `billing-…`, `arbeit-…`); learn the mapping from
`bd -C <repo> list` once per session. Cross-repo dependencies (`bd dep add`
with an ID from another repo) are NOT resolved by bd; track them in text instead.

### Flow 4: Overview ("what's up everywhere", "Überblick")

1. Read the repo list. For each repo that exists and has `.beads/`, run
   `bd -C <repo> ready` and `bd -C <repo> list --status in_progress`.
   Skip missing paths and say so.
2. Summarise per repo: in progress (with last handoff date from the notes),
   ready by priority, and anything blocked. Then recommend what to do next.

### Cross-repo work

1. Create the umbrella issue in the planning repo:
   `bd -C <planning> create -t epic "Release 2.4" -d "Goal, scope, deadline"`
2. Create the concrete tasks in the code repos where the code lives, and mention
   the umbrella ID in their description ("Part of arbeit-abc").
3. Record the links in the umbrella issue:
   `bd -C <planning> update <umbrella> --append-notes "Parts: billing-x1, web-y2 (blocking), web-y3"`
4. When asked about the status, or before closing the umbrella, check every
   linked ID with `bd -C <repo> show <id>` and report what is still open.
   Close the umbrella only when all parts are closed.
5. Work that does not belong to any code repo (meeting follow-ups, reviews to
   do, learning topics) goes straight into the planning repo.

### Board

For a visual overview the user can run `bonleiste` (installed by the kit): a
read-only local page at http://127.0.0.1:8787 with all repos of the list, epics
with progress and columns Am Herd / Bereit / Wartet / Serviert, views
Alles / Heute / Diese Woche, and ticket links. Suggest it
when the user wants to "see" the state; `bonleiste --html <file>` writes a
snapshot. Do not start it in the background without asking.

If the repo list is missing and the user asks for cross-repo work or an
overview, offer to create it from the repos they name.

## Starting a session

In a repo with `.beads/`: run `bd ready` and `bd list --status in_progress`.
If something is in progress, read its notes (`bd show <id>`) and continue from
the latest handoff; mention it to the user in one or two lines. Consult
`bd memories` when a topic comes up that may have known pitfalls.

## Quick reference

| Purpose | Command |
|---|---|
| What can I work on | `bd ready` |
| Details | `bd show <id>` |
| Search | `bd search <text>`, `bd list --status open` |
| Quick capture | `bd q "Title"` |
| Claim | `bd update <id> --claim` |
| Notes | `bd update <id> --append-notes "..."` |
| Dependency | `bd dep add <later> <earlier>` |
| Close | `bd close <id> -r "..."` |
| Memory | `bd remember "..."`, `bd memories [kw]`, `bd forget <key>` |
| Other repo | `bd -C <path> <command>` |
| Ticket key | `bd update <id> --external-ref ABC-123` |
| Briefing / week | `kueche briefing`, `kueche woche` |
| PR text / DoD | `kueche anrichten <id>`, `kueche hausstandard` |
| Quick capture | `kueche bon "..."` |
| Cook / review headless | `kueche kochen <id>`, `kueche abschmecken <id>`, `kueche warten` |
| Full workflow help | `bd prime` |
