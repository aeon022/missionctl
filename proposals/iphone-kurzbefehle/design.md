# missionctl am iPhone: Kurzbefehle + iCloud-Inbox

Stand: 16.12.2026 · Status: Entwurf, wartet auf Freigabe

## Wozu

Das iPhone wird zum **Erfassungsgerät** für missionctl: unterwegs in Sekunden etwas eintragen. Gedacht und ausgewertet wird weiter am Mac, auch mit KI über MCP. Was es schon in Apples Apps gibt (Mail, Kalender, Erinnerungen, Notizen), bleibt dort, weil es ohnehin synchronisiert wird.

Erstmal nur für den Eigengebrauch. Ein App-Store-Produkt ist ausdrücklich nicht nötig.

## Ziele

- Am iPhone fünf Dinge eintragen: Ausgabe, Beleg, Gewohnheit, Timer, Medikament.
- Eine Tagesübersicht am iPhone lesen.
- Es funktioniert offline und ohne Server. Der Mac muss beim Eintragen nicht laufen.
- Kein Eintrag geht verloren, auch keiner mit Fehler.
- Der Zeitpunkt der Eingabe am Handy zählt, nicht der Zeitpunkt der Verarbeitung am Mac.

## Nicht-Ziele (V1)

- keine eigene iPhone-App, kein App Store, keine Web-App
- Aufgaben und Notizen bleiben bei Erinnerungen und Notizen
- kein Bearbeiten oder Löschen vom Handy aus, nur Neues anlegen
- keine Live-Daten: Die Übersicht ist so aktuell wie der letzte Lauf am Mac

## Anti-Ziele

- Das Handy schreibt nie direkt in eine SQLite-Datenbank.
- Persönliche Daten landen auf keinem fremden Server, auch nicht auf `dock`. iCloud ist erlaubt, wie bisher.

## Wege, die geprüft wurden

| Weg | Vorteil | Nachteil | Entscheid |
|---|---|---|---|
| Swift-App mit iCloud-Inbox | schön, Widgets, App Store | 99 €/Jahr, Wochen Arbeit | verworfen: App Store ist kein Muss |
| Web-App auf dem Mac über Tailscale | live, schöne Oberfläche | Mac muss wach sein | verworfen: zugeklapptes MacBook = tot |
| Web-App auf `dock` | läuft immer | Gesundheits- und Budgetdaten im Internet | verworfen: widerspricht „data stays on your machine“ |
| **Kurzbefehle + iCloud-Inbox** | offline, ohne Server, Kamera/Siri/Action-Button, in Tagen gebaut | Anzeigen nur einfach | **gewählt** |

## Aufbau

```
iPhone (Kurzbefehl)                 iCloud Drive/missionctl/          Mac
─────────────────────               ───────────────────────          ─────────────────────────
Eingabe → JSON (+Foto) ───────────▶ inbox/*.json, *.jpg   ─────────▶ missionctl inbox
                                                                       → ruft Tool-CLIs auf
                                    inbox/done/  ◀────────────────────  verarbeitet
                                    inbox/failed/ ◀───────────────────  Fehler (+ .error.txt)
Übersicht öffnen ◀───────────────── uebersicht.html  ◀──────────────── missionctl inbox --export
                                    listen.json      ◀────────────────  (Auswahllisten fürs Handy)
```

Ordner: `~/Library/Mobile Documents/com~apple~CloudDocs/missionctl/`. In der Dateien-App heißt er „iCloud Drive → missionctl“.

### Inbox-Datei (eine Eingabe = eine Datei)

Name: `<ISO-Zeit>-<art>-<zufall>.json`, also eindeutig und nach Zeit sortiert.

```json
{"v":1, "art":"ausgabe", "zeit":"2026-12-16T09:12:00+01:00", "daten":{"betrag":4.80, "kategorie":"Essen", "notiz":"Kaffee"}}
{"v":1, "art":"beleg", "zeit":"…", "daten":{"datei":"<gleicher-name>.jpg"}}
{"v":1, "art":"gewohnheit", "zeit":"…", "daten":{"name":"Laufen"}}
{"v":1, "art":"timer", "zeit":"…", "daten":{"aktion":"start", "aufgabe":"Website", "projekt":"a83"}}
{"v":1, "art":"timer", "zeit":"…", "daten":{"aktion":"stop"}}
{"v":1, "art":"medikament", "zeit":"…", "daten":{"name":"…", "status":"genommen"}}
```

### Zuordnung zu den Tools

| art | Aufruf | Fehlt heute |
|---|---|---|
| ausgabe | `budgetctl add "<notiz>" -c <kategorie> -d <datum> -- -<betrag>` | nichts (negativ = Ausgabe; ohne Notiz die Kategorie als Beschreibung) |
| beleg | `receiptctl add <foto>` | nichts |
| gewohnheit | `habctl check <name> --date <datum>` | nichts |
| timer | `timectl start <aufgabe> -p <projekt>` / `timectl stop` | **`--at <zeit>` für start und stop** |
| medikament | `healthctl take/skip <name>` | **`--at <zeit>`** (heute immer „jetzt“; nötig für pünktlich/verspätet) |

### `missionctl inbox`

- Arbeitet die Dateien in `inbox/` nach Zeit sortiert ab. Die Reihenfolge ist wichtig, weil ein Timer-Start vor dem zugehörigen Stopp kommen muss.
- Eine Datei, die noch iCloud-Platzhalter ist, wird übersprungen und beim nächsten Lauf erneut versucht. Die Erkennung gibt es schon in `missionctl-core/syncdir`.
- Erfolg: Die Datei und ihr Foto wandern nach `inbox/done/`.
- Fehler: Die Datei wandert nach `inbox/failed/`, daneben eine `.error.txt` mit dem Grund. Der Fehler erscheint auch in `missionctl doctor` und im Dashboard.
- Dieselbe Datei darf nie zweimal verbucht werden. Wichtig ist das vor allem beim Verschieben über iCloud hinweg, falls zwei Macs gleichzeitig laufen.
- Danach folgt `--export`: Der Befehl schreibt `uebersicht.html` und `listen.json`.

### Am Mac auslösen

Ein neuer LaunchAgent `sh.missionctl.inbox` mit `WatchPaths` auf `inbox/` und zusätzlich `StartInterval` 600 als Rückfallebene. Nach dem Neubau: bootout + bootstrap.

### `uebersicht.html`

Eine eigenständige Seite ohne externe Dateien, im Stil des Dashboards und für das Handy gemacht. Inhalt:
- Briefing des Tages
- offene Gewohnheiten
- Budget im Monat
- laufender Timer
- Medikamente heute
- Zeitstempel „Stand: …“
- Hinweis bei Einträgen in `failed/`

### `listen.json`

Die Auswahllisten für die Kurzbefehle:
- Budget-Kategorien
- heutige Gewohnheiten
- Timer-Projekte und zuletzt verwendete Aufgaben
- heutige Medikamente
- ob gerade ein Timer läuft

### Kurzbefehle

Ein Kurzbefehl „missionctl“ mit Menü, dazu einzeln aufrufbare Kurzbefehle pro Eingabe für den Action-Button und Siri. Sie werden als `.shortcut`-Dateien bzw. iCloud-Links ins Repo gelegt, mit einer kurzen Anleitung zum Einrichten. Die Kurzbefehle lesen `listen.json`. Fehlt die Datei, fragen sie per Freitext.

## Was das Bauen offen lässt (Entscheidung des Bauenden)

- Go-Struktur von `missionctl inbox` und ob die Tools als CLI oder direkt als Go-Paket aufgerufen werden. CLI ist der Standard, weil es den Weg schon gibt.
- Aussehen von `uebersicht.html` innerhalb des bestehenden Dashboard-Stils.
- Wie `--at` in timectl und healthctl umgesetzt wird.

## Getroffene Annahmen (von Claude, bitte prüfen)

- V1 umfasst genau diese fünf Eingaben.
- Der Mac, der gerade wach ist, verarbeitet. Bei zwei Macs verhindert eine Sperre die doppelte Verarbeitung.
- Ein Timer-Start vom Handy, während schon ein Timer läuft, scheitert wie am Mac („already running“) und landet in `failed/`. `listen.json` meldet dem Kurzbefehl, ob ein Timer läuft, damit das selten passiert.
- `healthctl --at` wählt wie `take` heute den frühesten offenen Termin des Tages, nur bezogen auf den angegebenen Zeitpunkt.
- Der Zugriff auf iCloud Drive klappt aus dem LaunchAgent, weil missionctl signiert ist und Festplattenvollzugriff hat. Das muss beim Bau geprüft werden.
