# Hausstandard (Definition of Done, default)

Copy to ~/.config/ratatouille/hausstandard/<repo-folder-name>.md for repo-specific
rules. The Koch runs these before closing a bon, the Abschmecker checks them.

- [ ] Acceptance criteria of the bon met, each with evidence
- [ ] Tests for the change added or updated; the full test suite passes
- [ ] Linter / formatter clean
- [ ] Build succeeds
- [ ] No debug output, commented-out code or secrets left behind
- [ ] Docs / changelog updated if behaviour changed for users
- [ ] Committed locally on a feature branch, message starts with ticket key or bon ID
