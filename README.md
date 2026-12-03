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
- `install.sh`: installiert den Skill als persönlichen Skill und legt die Repo-Liste an
- `board/`: `beads-board`, lokale Übersicht aller Repos im Browser
- `repos.example`: Vorlage für die Repo-Liste (mehrere Repos, zentrales Planungs-Repo)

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
- "Überblick" – was steht in allen Repos an?
- "Plane das Release 2.4 über billing und web." (übergreifend)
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

## Board: Überblick im Browser

```bash
beads-board                 # öffnet http://127.0.0.1:8787, aktualisiert sich alle 30 s
beads-board --port 9000
beads-board --html stand.html   # Schnappschuss als Datei
beads-board --repo ~/repos/x    # einzelne Repos statt der Repo-Liste
```

Zeigt je Repo die Epics mit Fortschrittsbalken und die Aufgaben in den Spalten
In Arbeit, Startbar, Blockiert und Erledigt (letzte 14 Tage); Klick auf eine Karte
zeigt Beschreibung, Akzeptanzkriterien und Notizen bzw. Handoff. Filter nach Text
und Repo, helles und dunkles Design. Braucht nur Python 3.8+ und `bd`, lauscht
nur auf 127.0.0.1 und ändert nichts.

## Ebenen und mehrere Repos

Eine Beads-Datenbank gehört zu einem dauerhaften Ort, nicht zu einer Aufgabe:
jedes Code-Repo (z. B. ein Microservice) hat seine eigene, die Aufgaben darin
sind die einzelnen Beads.

- **Pro Code-Repo:** `bd init --stealth` im jeweiligen Repo; der Agent findet
  `.beads/` automatisch, `bd ready` zeigt nur die Aufgaben dieses Projekts.
- **Zentrales Planungs-Repo** für alles Übergreifende (Release über mehrere
  Services, Meeting-Folgen, Reviews, Lernthemen):
  ```bash
  mkdir -p ~/arbeit && cd ~/arbeit && git init -q && bd init --stealth -p arbeit
  ```
- **Repo-Liste** `~/.config/beads-agent-kit/repos` (legt `install.sh` als Vorlage an):
  ```
  planning: ~/arbeit
  ~/repos/billing-service
  ~/repos/web-frontend
  ```
  Damit kennt der Agent alle Repos und erreicht sie mit `bd -C <pfad> ...`.

Was der Skill damit macht:

- "Überblick" bzw. "Was steht überall an?": geht alle Repos durch und fasst
  zusammen, was in Arbeit, startbar und blockiert ist.
- Übergreifende Aufgabe: Sammel-Bead im Planungs-Repo, konkrete Teilaufgaben in
  den Code-Repos, gegenseitig per ID verlinkt; vor dem Abschluss prüft der Agent
  alle Teile.

Hinweis: Abhängigkeiten zwischen Repos (`bd dep add` mit fremder ID) löst `bd`
nicht auf, und die eingebaute Mehr-Repo-Funktion (`bd repo add`) übernimmt im
Stealth-Modus keine Aufgaben. Deshalb arbeitet der Skill mit Verweisen und `bd -C`.

Falls `bd` warnt, dass `beads.role` nicht gesetzt ist (kommt v. a. bei `bd -C` aus einem
anderen Verzeichnis): einmal `git config --global beads.role maintainer`.

## Hinweise für den Arbeitsrechner

- Vorher klären, ob zusätzliche Tools installiert werden dürfen.
- Im Stealth-Modus bleiben die Daten lokal (eingebettete Dolt-Datenbank in `.beads/`).
  Keine Geheimnisse, Zugangsdaten oder Kundendaten in Aufgaben schreiben.
- Die Daten liegen nur auf dem Laptop: Wer Sicherung möchte, kann einzelne Repos
  mit `bd export` sichern.
