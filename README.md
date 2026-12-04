# ratatouille

*Viele kleine Zutaten, sauber geschichtet, ergeben ein Gericht.*

Eine Küche für die Arbeit mit Coding-Agenten (GitHub Copilot CLI, Claude Code)
auf Basis von [beads](https://github.com/gastownhall/beads) (`bd`). Du redest mit
dem **Küchenchef**; er schreibt Bons, lässt einen **Koch** kochen, am Pass
schmeckt der **Abschmecker** ab, und das **Schichtbuch** sorgt dafür, dass die
nächste Schicht weiß, wo es weitergeht. Eine schlanke Variante von Gas Town:
gleiche Arbeitsweise, aber immer nur ein Koch am Herd, ohne Server und
Hintergrunddienste.

## Einrichten: vom Agenten erledigen lassen

Im Chat mit einem beliebigen Agenten:

> Richte mir ratatouille ein: https://github.com/oliver-leitel/ratatouille
> – folge der Anleitung in SETUP.md.

Der Agent prüft die Voraussetzungen und fragt nach Repos, Modellen,
Ticketsystem und Hausstandard. Updates genauso ("Aktualisiere ratatouille nach
SETUP.md"). Von Hand:

```bash
git clone https://github.com/oliver-leitel/ratatouille.git ~/ratatouille
~/ratatouille/install.sh            # Copilot
~/ratatouille/install.sh --claude   # zusätzlich Claude Code
kueche check                        # Stand prüfen
```

**Upgrade ist verlustfrei:** `install.sh` überschreibt nie deine Daten
(`.beads/` in den Repos), die Repo-Liste, die Einstellungen oder den
Hausstandard. Eine ältere Installation (beads-agent-kit / Werkstatt) wird einmal
übernommen: Konfiguration kopiert, alte Agents und Skill gesichert.

## Die Brigade

| Rolle | Was sie tut | Modell (Empfehlung) |
|---|---|---|
| **Küchenchef** | plant mit dir im Dialog, schreibt Bons, lässt kochen und abschmecken, führt das Schichtbuch und sichert eigenständig Kontext | stark |
| **Koch** | kocht genau einen Bon mit frischem Kontext: Branch, Umsetzung, Hausstandard, lokaler Commit, Übergabe-Notiz | schnell/günstig |
| **Abschmecker** | prüft am Pass Diff, Tests und Akzeptanzkriterien, ändert keinen Code, schreibt Nachwürz-Bons | stark |

```bash
copilot --agent kuechenchef     # Copilot CLI
claude --agent kuechenchef      # Claude Code
```

Du redest nur mit dem Küchenchef. Er startet den Koch mit `kueche kochen <id>`
als eigenen, nicht-interaktiven Prozess (in einem tmux-Fenster, zuschauen mit
`tmux attach -t kueche`), wartet auf das Ergebnis, lässt abschmecken und
berichtet. Immer nur einer am Herd. Der Koch darf im Repo Dateien schreiben und
die Shell benutzen; `git push` und `gh` sind gesperrt (einstellbar in der Config).
In VS Code wählst du die Agents im Auswahlmenü und wechselst selbst.

Modelle stehen in `~/.config/ratatouille/config` (`model.koch=...`); danach
`install.sh` erneut ausführen.

### Das Schichtbuch: Kontext sichern wie bei Gas Town

Der Küchenchef führt ein Schichtbuch (ein Bon im Planungs-Repo). Er schreibt
ungefragt kurze Checkpoints – nach jedem gekochten oder abgeschmeckten Bon, bei
Entscheidungen, vor Themenwechseln, spätestens alle ~20 Minuten – und eine
ausführliche Übergabe bei "Pause" oder "Feierabend" oder wenn sein Kontext voll
wird. Zu Schichtbeginn liest er nach und sagt dir, wo ihr steht. Dauerhaftes
Wissen kommt ins Kochbuch (`bd remember`).

## Küchenvokabular

| Küche | Bedeutung |
|---|---|
| Bon | eine Aufgabe (ein Bead) |
| Gericht | ein Epic (mehrere Bons) |
| Bonleiste | das Board im Browser |
| Schichtbuch | laufendes Protokoll und Übergabe des Küchenchefs |
| Kochbuch | dauerhaftes Wissen (`bd remember`) |
| Hausstandard | Definition of Done pro Repo |
| Am Herd / Bereit / Wartet / Serviert | in Arbeit / startbar / blockiert / erledigt |

## Werkzeuge

```bash
kueche briefing            # Daily: serviert seit dem letzten Arbeitstag, am Herd, wartet
kueche woche               # Wochenrückblick nach Repo und Gericht
kueche bon "Idee …"        # schnell festhalten (Planungs-Repo); --ticket ABC-1, -p 1, -r <repo>
kueche kochen <id>         # Koch kocht einen Bon (headless), wartet bis zu 10 min
kueche abschmecken <id>    # Abschmecker prüft einen Bon (headless, ohne Änderungen)
kueche warten | status     # auf den laufenden Koch warten / was läuft gerade
kueche stufe <bon> leicht|normal|schwer --warum "..."   # Modellstufe für den Koch (model.koch.leicht/.schwer in der config); bei Fehlschlag eine Stufe höher
# Küchenchef heißt Remy; die Köche haben eigene Namen (Remy, Linguini, ...; Liste: names.koch / names.abschmecker in der config)
kueche kosten [bon-id]      # Lauf-Journal: Läufe, Dauer, Modell pro Bon (keine Credits; die kennt nur die Abrechnung des Anbieters)
kueche anrichten <id>      # PR-Titel und -Beschreibung aus Bon bzw. Gericht
kueche hausstandard        # Definition of Done für das aktuelle Repo
kueche check               # Installation und Repos prüfen
bonleiste                  # Board im Browser (http://127.0.0.1:8787)
```

**Bonleiste:** je Repo die Gerichte mit Fortschritt und die Spalten Am Herd,
Bereit, Wartet, Serviert; Ansichten Alles / Heute / Diese Woche; Klick zeigt
Beschreibung, Akzeptanzkriterien und Übergabe; Ticket-Schlüssel als Link.
`bonleiste --html stand.html` schreibt einen Schnappschuss. Nur Python 3.8+ und
`bd`, lauscht nur auf 127.0.0.1, ändert nichts.

**Tickets:** Der Ticket-Schlüssel hängt am Bon (`--external-ref ABC-123`); mit
`ticket_url=https://jira.example.com/browse/{ref}` werden daraus Links. Jira
bleibt die Wahrheit fürs Team, die Bons sind deine persönliche Zerlegung darunter.
Branches heißen `abc-123-kurzer-name`, Commits beginnen mit dem Schlüssel.

**Hausstandard:** `~/.config/ratatouille/hausstandard/default.md`, pro Repo
überschreibbar mit `<repo-ordnername>.md` (konkrete Test-, Lint- und
Build-Befehle). Der Koch arbeitet ihn vor dem Abschluss ab, der Abschmecker
kontrolliert ihn.

## Was bringt das gegenüber nur beads?

beads ist die Speisekammer: Datenbank und Befehle. ratatouille ist die Küche:
die Arbeitsweise drumherum.

1. **Arbeitsmethode statt Befehlsliste:** Bons so schreiben, dass ein frischer
   Agent ohne Chat weitermachen kann; Akzeptanzkriterien; Nebenbefunde als
   eigene Bons; Übergaben nach festem Schema.
2. **Rollen mit eigenem Modell und frischem Kontext:** stark zum Planen und
   Prüfen, günstig zum Kochen; spart Kontingent, hält Kontexte klein.
3. **Kontext sichern, ohne dass man daran denken muss:** Schichtbuch,
   Checkpoints, "wo waren wir?" zu Schichtbeginn.
4. **Mehrere Repos, persönlich und unsichtbar:** Repo-Liste, Überblick,
   übergreifende Gerichte; alles im Stealth-Modus, nichts landet im Team-Repo.
5. **Alltag:** Briefing fürs Daily, Wochenrückblick, PR-Text, Ticket-Links,
   Hausstandard, Schnellerfassung, Bonleiste.
6. **Leitplanken:** nie pushen, keine Geheimnisse, ein Koch zur Zeit.
7. **Einrichtung per Agent** und verlustfreie Updates.

## Mehrere Repos

Eine Beads-Datenbank gehört zu einem dauerhaften Ort, nicht zu einer Aufgabe:
jedes Code-Repo hat seine eigene (`bd init --stealth`: lokal, nicht committet),
dazu ein Planungs-Repo `~/arbeit` für Übergreifendes, Meetings, Reviews und
Lernthemen. Repo-Liste `~/.config/ratatouille/repos`:

```
planning: ~/arbeit
~/repos/billing-service
~/repos/web-frontend
```

Übergreifende Arbeit: Sammel-Gericht im Planungs-Repo, Bons in den Code-Repos,
gegenseitig per ID verlinkt (bd löst Abhängigkeiten zwischen Repos nicht auf;
deshalb Verweise und `bd -C <pfad>`).

## Inhalt

- `SETUP.md`: Einrichtungs- und Update-Anleitung für einen Agenten
- `skills/kueche/SKILL.md`: der Skill (planen, kochen, Kontext sichern, mehrere Repos, Briefing, PR)
- `agents/`: Küchenchef, Koch, Abschmecker (werden pro Werkzeug gerendert)
- `bin/`: `kueche`, `bonleiste` (Python, nur Standardbibliothek)
- `install.sh`, `repos.example`, `config.example`, `hausstandard/default.md`

## Hinweise für den Arbeitsrechner

- Vorher klären, ob zusätzliche Tools installiert und Agenten unbeaufsichtigt
  (mit eng gefassten Freigaben) laufen dürfen.
- `bd` sendet standardmäßig anonyme Nutzungsstatistiken (Befehlsnamen, Version,
  OS); abschalten mit `bd metrics off`.
- Im Stealth-Modus bleiben die Daten lokal (eingebettete Dolt-Datenbank in
  `.beads/`). Keine Geheimnisse, Zugangsdaten oder Kundendaten in Bons.
- Kein Agent pusht oder öffnet PRs ohne deine ausdrückliche Anweisung.

*Der Name ist eine Verbeugung vor dem Gericht und – zugegeben – vor dem Film über
die Ratte, die beweist, dass jeder kochen kann. Mit dem Film hat das Projekt
sonst nichts zu tun.*
