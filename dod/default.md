# Definition of Done (default)

Copy to ~/.config/beads-agent-kit/dod/<repo-folder-name>.md for repo-specific
rules. The Geselle runs these before closing a bead, the Prüfer checks them.

- [ ] Acceptance criteria of the bead met, each with evidence
- [ ] Tests for the change added or updated; the full test suite passes
- [ ] Linter / formatter clean
- [ ] Build succeeds
- [ ] No debug output, commented-out code or secrets left behind
- [ ] Docs / changelog updated if behaviour changed for users
- [ ] Committed locally on a feature branch, message starts with ticket key or bead ID
