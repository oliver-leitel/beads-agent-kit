# beads-agent-kit

Persönlicher Aufgaben-Tracker für die Arbeit mit Coding-Agenten (GitHub Copilot,
Claude Code u. a.) auf Basis von [beads](https://github.com/gastownhall/beads) (`bd`).

Der Agent plant Arbeit als Aufgaben mit Abhängigkeiten, holt sich mit `bd ready`
den nächsten Schritt, hält Entscheidungen fest und sichert auf Zuruf den Kontext
einer Session, damit eine neue Session (oder du selbst nächste Woche) nahtlos
weitermachen kann.

Inhalt:

- `skills/beads-workflow/SKILL.md`: der Skill mit drei Abläufen
  (planen und zerlegen, nächste Aufgabe bearbeiten, Kontext sichern)
- `install.sh`: installiert den Skill als persönlichen Skill

## Einrichtung auf einem neuen Rechner

1. **beads installieren** (Go ab 1.24 vorausgesetzt; andere Wege siehe beads-README):
   ```bash
   go install github.com/steveyegge/beads/cmd/bd@latest
   bd --version
   ```
2. **Kit holen und Skill installieren:**
   ```bash
   git clone git@github.com:oliver-leitel/beads-agent-kit.git ~/beads-agent-kit
   ~/beads-agent-kit/install.sh            # nach ~/.copilot/skills
   ~/beads-agent-kit/install.sh --claude   # zusätzlich ~/.claude/skills
   ~/beads-agent-kit/install.sh --check    # Stand prüfen
   ```
   Updates: `git -C ~/beads-agent-kit pull && ~/beads-agent-kit/install.sh`
3. **Pro Repo einmal einrichten**, persönlich und unsichtbar für das Team:
   ```bash
   cd <repo>
   bd init --stealth          # .beads/ landet in .git/info/exclude, nichts wird committet
   ```
   Optional die Copilot-Integration von beads (CLI-Plugin und Repo-Anweisungen):
   `bd setup copilot`. Achtung: Das schreibt Anweisungsdateien ins Repo. Im
   Stealth-Betrieb diese Dateien nicht committen oder ebenfalls in
   `.git/info/exclude` eintragen. Meist reicht der persönliche Skill allein.

## Nutzung (Beispiele für den Chat mit dem Agenten)

- "Plane das Feature X und zerlege es in Aufgaben."
- "Was steht an?" bzw. "Nimm dir die nächste Aufgabe."
- "Kontext sichern" (vor Feierabend, bei langen Sessions, vor einem Themenwechsel)
- In einer neuen Session: "Wo waren wir?" – der Agent liest den letzten Handoff.

Selbst im Terminal:

```bash
bd ready                 # startbare Aufgaben
bd list --status in_progress
bd show <id>             # Details, Notizen, Handoff
bd q "Idee: ..."         # schnell etwas festhalten
bd memories              # gespeicherte Erkenntnisse
```

## Ebenen

- **Pro Repo (empfohlen):** `bd init --stealth` im jeweiligen Repo; der Agent findet
  `.beads/` automatisch, `bd ready` zeigt nur die Aufgaben dieses Projekts.
- **Übergreifend (optional):** ein eigenes Verzeichnis, z. B. `~/arbeit`, mit
  `git init && bd init` für Themen über mehrere Repos, Meeting-Folgen, Lernthemen.
  Von überall erreichbar mit `bd -C ~/arbeit ...`.

## Hinweise für den Arbeitsrechner

- Vorher klären, ob zusätzliche Tools installiert werden dürfen.
- Im Stealth-Modus bleiben die Daten lokal (eingebettete Dolt-Datenbank in `.beads/`).
  Keine Geheimnisse, Zugangsdaten oder Kundendaten in Aufgaben schreiben.
- Die Daten liegen nur auf dem Laptop: Wer Sicherung möchte, kann einzelne Repos
  mit `bd export` sichern.
