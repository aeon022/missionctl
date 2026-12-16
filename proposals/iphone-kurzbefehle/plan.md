# iPhone-Kurzbefehle + iCloud-Inbox – Bauplan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Ausgaben, Belege, Gewohnheiten und Timer am iPhone per Kurzbefehl erfassen; der Mac verbucht sie über eine iCloud-Inbox und legt eine Übersicht zurück.

**Architecture:** Kurzbefehle schreiben JSON-Dateien nach `iCloud Drive/missionctl/inbox/`. `missionctl inbox` verbucht sie über die CLIs der Tools, verschiebt sie nach `done/` oder `failed/` und schreibt `uebersicht.html` und `listen.json`. Ein LaunchAgent startet den Lauf bei neuen Dateien.

**Tech Stack:** Go (cobra), launchd, Apple Kurzbefehle (signiert mit `shortcuts sign`).

**Spec:** `proposals/iphone-kurzbefehle/design.md`

## Global Constraints

- healthctl ist komplett ausgeschlossen: keine Eingabe, keine Namen oder Zahlen in `listen.json`/`uebersicht.html`.
- Das Handy schreibt nie in SQLite. Jede Verbuchung läuft über die vorhandene Tool-CLI.
- Inbox-Format: `{"v":1,"art":…,"zeit":RFC3339,"daten":{…}}`, `art` ∈ ausgabe, beleg, gewohnheit, timer.
- Ordner: `~/Library/Mobile Documents/com~apple~CloudDocs/missionctl/`. Per `MISSIONCTL_INBOX_DIR` überschreibbar, für Tests.
- Keine Datei wird verloren oder doppelt verbucht. Fehler landen in `failed/` mit `<name>.error.txt`.
- Neue Binaries: danach laufende Instanzen beenden, LaunchAgent mit bootout + bootstrap neu laden.

## Review Focus

- Datei ist noch iCloud-Platzhalter (`.name.json.icloud`) → überspringen, nicht nach `failed/`.
- Kaputtes JSON oder unbekannte `art` → `failed/` mit Grund, die restlichen Dateien laufen weiter.
- Zwei Läufe gleichzeitig (WatchPaths + Intervall) → Lock, der zweite Lauf beendet sich ohne Arbeit.
- Beleg-JSON da, Foto noch nicht synchronisiert → überspringen, später erneut versuchen.
- Timer-Stopp mit `zeit` vor dem Start → `failed/`, kein negativer Eintrag.

---

### Task 1: timectl `--at`

**Files:** Modify `timectl/internal/store/sqlite.go` (Start/StartLinked/Stop), `timectl/cmd/start.go`, `timectl/cmd/stop.go`; Test `timectl/internal/store/sqlite_test.go`, `timectl/cmd/cli_test.go`

**Interfaces – Produces:**
- `(*Store).StartLinkedAt(task, project, linkedTask, linkedTaskID string, at time.Time) (models.Entry, error)`; `StartLinked` ruft es mit `time.Now()` auf
- `(*Store).StopAt(notes string, at time.Time) (models.Entry, error)`; `Stop` ruft es mit `time.Now()` auf und gibt einen Fehler zurück, wenn `at` vor `StartedAt` liegt
- CLI: `timectl start TASK --at 2026-12-16T09:12:00+01:00`, `timectl stop --at …`

- [ ] Test `TestStartStopAt`: Start um 09:12, Stopp um 10:00 → Dauer 48 min. Stopp um 09:00 → Fehler, der Timer läuft weiter.
- [ ] Test schlägt fehl → umsetzen → Test läuft durch (`go test ./...`)
- [ ] Commit + Push in `timectl`

### Task 2: `missionctl inbox` (Verbuchen)

**Files:** Create `missionctl/cmd/inbox.go`, `missionctl/cmd/inbox_test.go`

**Interfaces – Produces:**
- `inboxDir() string` (Env `MISSIONCTL_INBOX_DIR`, sonst der iCloud-Pfad + `/missionctl`)
- `var inboxRun = func(name string, args ...string) ([]byte, error)` (exec, in Tests ersetzbar)
- `inboxCommand(e inboxEntry, dir string) (name string, args []string, err error)`
- `processInbox(dir string) (ok, failed, skipped int, err error)`

Zuordnung:
- ausgabe → `budgetctl add <notiz|kategorie> -c <kategorie> -d <YYYY-MM-DD> -- -<betrag>`
- beleg → `receiptctl add <dir>/inbox/<datei>`
- gewohnheit → `habctl check <name> --date <YYYY-MM-DD>`
- timer start → `timectl start <aufgabe> -p <projekt> --at <zeit>`
- timer stop → `timectl stop --at <zeit>`

Datum in der Ortszeit aus `zeit`.

- [ ] Tests: jede Art erzeugt genau den Aufruf oben; Betrag `4,80` und `4.80` ergeben beide `-4.80`; kaputtes JSON und unbekannte Art → `failed/` + `.error.txt`; `.x.json.icloud` → übersprungen; Beleg ohne Foto → übersprungen; ok-Datei samt Foto → `done/`; Reihenfolge nach Dateiname; zweiter Lauf bei gehaltenem Lock → 0 verarbeitet.
- [ ] umsetzen (Lock über `withFileLock(<dir>/.inbox.lock, false, …)`) → Tests grün
- [ ] Commit

### Task 3: Export `uebersicht.html` + `listen.json`

**Files:** Create `missionctl/cmd/inbox_export.go`, Test in `inbox_test.go`

**Interfaces – Produces:** `writeExport(dir string, now time.Time) error`; läuft am Ende jedes `missionctl inbox`, einzeln per `missionctl inbox --export`.

- `listen.json`: `{"stand":RFC3339,"kategorien":[…],"gewohnheiten":[{"name","erledigt"}],"timer":{"laeuft":bool,"aufgabe":""},"projekte":[…],"aufgaben":[…],"fehler":n}`
  - Kategorien: alle aus `budgetctl list --json` (letzte 100), sortiert, und immer eine Grundliste
  - Gewohnheiten: `habctl today --json`
  - Timer: `timectl status --json`
  - Projekte und Aufgaben: `timectl log --days 30 --json`, eindeutig
- `uebersicht.html`: eigenständig (Inline-CSS, dunkel, Systemschrift, für 390 px), Inhalt:
  - Stand
  - Fehlerhinweis
  - offene/erledigte Gewohnheiten
  - Timer
  - Budget des Monats (`budgetctl summary --json`)
  - Briefing-Text (`printBriefing`) in `<pre>`, HTML-escaped
- [ ] Tests: Ausgabe enthält kein „healthctl“ und keinen Text aus einem healthctl-Stub; HTML-Escaping eines `<script>`-Habit-Namens; ein fehlendes Tool erzeugt trotzdem gültige Dateien mit leeren Listen.
- [ ] umsetzen → grün → Commit

### Task 4: LaunchAgent + doctor

**Files:** `missionctl/cmd/inbox.go` (`--install`), `missionctl/cmd/doctor.go`

- `missionctl inbox --install` schreibt `~/Library/LaunchAgents/sh.missionctl.inbox.plist`:
  - `WatchPaths` = `<dir>/inbox`
  - `StartInterval` 600
  - Log `~/Library/Logs/missionctl/inbox.log`
  - legt die Ordner an
- doctor: Warnung bei Dateien in `inbox/failed/`
- [ ] Test: Plist enthält WatchPaths-Pfad und Interval; doctor meldet 1 Fehldatei
- [ ] grün → Commit + Push (missionctl-cli), Submodul-Zeiger im Monorepo

### Task 5: Kurzbefehle

**Files:** Create `extras/shortcuts/gen.py`, `extras/shortcuts/*.shortcut`, `extras/shortcuts/README.md`

- Vier Kurzbefehle („mc Ausgabe“, „mc Beleg“, „mc Gewohnheit“, „mc Timer“) plus „mc Übersicht“ und „missionctl“ (Menü, ruft die anderen auf).
- Erzeugt als Plist und signiert mit `shortcuts sign --mode anyone`.
- README: Import, Action-Button, Anleitung für den Bau von Hand als Rückfallebene.
- [ ] `shortcuts sign` ohne Fehler; Import auf dem Mac; „mc Übersicht“ öffnet die Datei
- [ ] Commit + Push

### Task 6: Inbetriebnahme + Landingpage

- [ ] `./setup.sh`-Weg für missionctl und timectl, alte Prozesse beenden, `missionctl inbox --install`, bootstrap
- [ ] End-to-End mit Testdaten (`*_DATA_DIR` auf ein Temp-Verzeichnis) und eine echte Datei aus iCloud
- [ ] Landingpage: Abschnitt „Am iPhone“ inkl. „Gesundheitsdaten verlassen deinen Mac nie“; `deploy/landing-src` + `publish.sh` → `deploy/landing`; README/TODO aktualisieren
