# beads-agent-kit – die Werkstatt

Persönlicher Arbeitsablauf mit Coding-Agenten (GitHub Copilot, Claude Code u. a.)
auf Basis von [beads](https://github.com/gastownhall/beads) (`bd`): planen,
umsetzen, prüfen und Kontext sichern, ohne dass etwas im Chat verloren geht.
Eine schlanke Variante von Gas Town: gleiche Arbeitsweise, aber nacheinander
statt parallel, ohne Server und Hintergrunddienste.

## Einrichten: vom Agenten erledigen lassen

Im Chat mit einem beliebigen Agenten (Copilot, Claude Code):

> Richte mir das beads-agent-kit ein: https://github.com/oliver-leitel/beads-agent-kit
> – folge der Anleitung in SETUP.md.

Der Agent prüft die Voraussetzungen, fragt nach deinen Repos, Modellen,
Ticketsystem und Definition of Done, und richtet alles ein. Dasselbe gilt für
Updates ("Aktualisiere das beads-agent-kit nach SETUP.md"). Von Hand:

```bash
git clone git@github.com:oliver-leitel/beads-agent-kit.git ~/beads-agent-kit
~/beads-agent-kit/install.sh            # Copilot
~/beads-agent-kit/install.sh --claude   # zusätzlich Claude Code
werkstatt doctor                        # Stand prüfen
```

**Upgrade ist verlustfrei:** `install.sh` überschreibt nie deine Daten
(`.beads/` in den Repos), die Repo-Liste, die Einstellungen oder die Definition
of Done. Erneuert werden nur Skill, Agents und Werkzeuge; Agent-Dateien, die
nicht vom Kit stammen, werden vorher als `.bak` gesichert.

## Die Werkstatt: drei Rollen

| Rolle | Was sie tut | Modell (Empfehlung) |
|---|---|---|
| **Meister** | plant mit dir im Dialog, zerlegt in Beads, gibt einzelne Aufgaben an den Gesellen, lässt prüfen, führt ein Logbuch und sichert eigenständig Kontext | stark |
| **Geselle** | bearbeitet genau einen Bead mit frischem Kontext: Branch, Umsetzung, Definition of Done, lokaler Commit, Abschluss mit Handoff | schnell/günstig |
| **Prüfer** | prüft Diff, Tests und Akzeptanzkriterien, ändert keinen Code, legt Nacharbeit als Beads an | stark |

Immer nur ein Geselle gleichzeitig: passt zu Firmenlizenzen und hält den
Überblick. Der Bead ist die Übergabe: Der Geselle braucht keine Chat-Historie.

- **Copilot:** im Agent-Auswahlmenü `meister`, `geselle` oder `pruefer` wählen.
  Für jede Geselle-Aufgabe einen neuen Chat ("Bearbeite billing-a1b").
- **Claude Code:** `claude --agent meister`; der Meister ruft Geselle und Prüfer
  selbst als Subagenten auf, nacheinander.

Modelle stehen in `~/.config/beads-agent-kit/config` (`model.geselle=...`, Namen
wie im Modell-Auswahlmenü); danach `install.sh` erneut ausführen.

### Kontext sichern wie bei Gas Town

Der Meister führt ein Logbuch-Bead im Planungs-Repo. Er schreibt ungefragt
kurze Checkpoints (nach jeder erledigten oder geprüften Aufgabe, bei
Entscheidungen, vor Themenwechseln, spätestens alle ~20 Minuten) und einen
ausführlichen Handoff bei "Pause", "Feierabend" oder wenn der Kontext voll wird.
In der nächsten Session liest er dort nach und sagt dir, wo ihr steht.
Dauerhaftes Wissen landet per `bd remember` in den Memories.

## Werkzeuge

```bash
werkstatt standup             # Daily: erledigt seit dem letzten Arbeitstag, in Arbeit, Blocker
werkstatt woche               # Wochenrückblick nach Repo und Epic
werkstatt todo "Idee …"       # schnell festhalten (Planungs-Repo), --ticket ABC-1, -p 1, -r <repo>
werkstatt pr <id>             # PR-Titel und -Beschreibung aus Bead bzw. Epic
werkstatt dod                 # Definition of Done für das aktuelle Repo
werkstatt doctor              # Installation und Repos prüfen
beads-board                   # Board im Browser (http://127.0.0.1:8787)
```

**Board:** je Repo die Epics mit Fortschritt und die Spalten In Arbeit,
Startbar, Blockiert, Erledigt; Ansichten Alles / Heute / Diese Woche; Klick zeigt
Beschreibung, Akzeptanzkriterien und Handoff; Ticket-Schlüssel als Link.
`beads-board --html stand.html` schreibt einen Schnappschuss. Nur Python 3.8+
und `bd`, lauscht nur auf 127.0.0.1, ändert nichts.

**Tickets:** Der Agent hängt den Ticket-Schlüssel an den Bead
(`--external-ref ABC-123`); mit `ticket_url=https://jira.example.com/browse/{ref}`
in der Config werden daraus Links. Jira bleibt die Wahrheit fürs Team, Beads
ist deine persönliche Zerlegung darunter. Branches heißen `abc-123-kurzer-name`,
Commits beginnen mit dem Schlüssel.

**Definition of Done:** `~/.config/beads-agent-kit/dod/default.md`, pro Repo
überschreibbar mit `dod/<repo-ordnername>.md` (konkrete Test-, Lint- und
Build-Befehle). Der Geselle arbeitet sie vor dem Abschluss ab, der Prüfer
kontrolliert sie.

## Ebenen und mehrere Repos

Eine Beads-Datenbank gehört zu einem dauerhaften Ort, nicht zu einer Aufgabe:
jedes Code-Repo hat seine eigene (`bd init --stealth`: lokal, nicht committet),
dazu ein zentrales Planungs-Repo `~/arbeit` für Übergreifendes, Meetings,
Reviews und Lernthemen. Die Repo-Liste `~/.config/beads-agent-kit/repos`:

```
planning: ~/arbeit
~/repos/billing-service
~/repos/web-frontend
```

Übergreifende Arbeit: Sammel-Bead im Planungs-Repo, Teilaufgaben in den
Code-Repos, gegenseitig per ID verlinkt (bd löst Abhängigkeiten zwischen Repos
nicht auf; der Skill arbeitet deshalb mit Verweisen und `bd -C <pfad>`).

## Inhalt

- `SETUP.md`: Einrichtungs- und Update-Anleitung für einen Agenten
- `skills/beads-workflow/SKILL.md`: der Skill (planen, umsetzen, Kontext sichern, mehrere Repos, Standup, PR)
- `agents/`: Vorlagen für Meister, Geselle, Prüfer (werden pro Werkzeug gerendert)
- `bin/`: `werkstatt`, `beads-board` (Python, nur Standardbibliothek)
- `install.sh`, `repos.example`, `config.example`, `dod/default.md`

## Hinweise für den Arbeitsrechner

- Vorher klären, ob zusätzliche Tools installiert werden dürfen.
- `bd` sendet standardmäßig anonyme Nutzungsstatistiken (Befehlsnamen, Version,
  OS); abschalten mit `bd metrics off`.
- Im Stealth-Modus bleiben die Daten lokal (eingebettete Dolt-Datenbank in
  `.beads/`). Keine Geheimnisse, Zugangsdaten oder Kundendaten in Aufgaben.
- Sicherung einzelner Repos bei Bedarf mit `bd export`.
- Kein Agent pusht oder öffnet PRs ohne deine ausdrückliche Anweisung.
