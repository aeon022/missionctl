# missionctl am iPhone (Kurzbefehle)

Am iPhone in Sekunden eintragen, der Mac verbucht es. Ohne App, ohne Server, ohne Abo: Die Kurzbefehle legen kleine Dateien in deinem iCloud Drive ab, `missionctl inbox` auf dem Mac holt sie ab.

| Kurzbefehl | Was er tut | Landet in |
|---|---|---|
| mc Ausgabe | Betrag, Kategorie, Notiz | budgetctl |
| mc Beleg | Foto mit der Kamera | receiptctl (liest den Beleg aus) |
| mc Gewohnheit | eine der offenen Gewohnheiten von heute abhaken | habctl |
| mc Timer Start / mc Timer Stopp | Timer mit dem Zeitpunkt am Handy | timectl |
| mc Übersicht | Tagesseite: Timer, Gewohnheiten, Budget, Briefing | nur lesen |

**Gesundheitsdaten bleiben auf dem Mac.** Es gibt bewusst keinen Kurzbefehl für healthctl, und weder `listen.json` noch `uebersicht.html` enthalten Medikamente.

## Einrichten

1. Am Mac einmal:
   ```bash
   missionctl inbox --install
   launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/sh.missionctl.inbox.plist
   ```
   Das legt `iCloud Drive/Shortcuts/missionctl/` an, schreibt die erste Übersicht und verbucht künftig jede neue Datei, sobald der Mac wach ist (spätestens alle 10 Minuten).
2. Die `.shortcut`-Dateien aus diesem Ordner am Mac doppelklicken → „Kurzbefehl hinzufügen“. Über iCloud erscheinen sie auf dem iPhone.
3. Am iPhone in der Kurzbefehle-App einen Ordner „missionctl“ anlegen, die sechs hineinschieben, dann das **Kurzbefehle-Widget** mit diesem Ordner auf den Home-Bildschirm legen. Das ist dein Menü. Einzelne Kurzbefehle lassen sich auf den Action-Button oder Siri legen („mc Ausgabe“).
4. Beim ersten Lauf fragt iOS, ob der Kurzbefehl auf Dateien zugreifen darf: „Immer erlauben“.

## Was passiert mit den Einträgen

- `inbox/*.json` → verbucht → `inbox/done/`
- Fehler (z. B. Gewohnheit unbekannt, Timer läuft schon) → `inbox/failed/` mit `.error.txt` daneben; `missionctl doctor` und die Übersicht zeigen das an. Nichts geht verloren, nichts wird doppelt verbucht.
- Eintrag am Handy, Mac schläft: wird beim nächsten Aufwachen verbucht, mit der Uhrzeit vom Handy.

## Neu erzeugen

```bash
python3 extras/shortcuts/gen.py
```

## Von Hand bauen (falls ein Import nicht klappt)

Jeder Kurzbefehl macht dasselbe: Werte erfragen → **Wörterbuch** mit `art`, `zeit` (Aktuelles Datum, ISO 8601 mit Uhrzeit) und den Feldern → **Datei sichern** nach `missionctl/inbox/<Datum>-<art>-<Zufallszahl>.json`, „Fragen, wo gesichert werden soll“ aus.

| art | Felder |
|---|---|
| ausgabe | `betrag`, `kategorie`, `notiz` |
| beleg | `datei` (Name des daneben gesicherten JPEG) |
| gewohnheit | `name` |
| timer | `aktion` (`start`/`stop`), `aufgabe`, `projekt` |

Auswahllisten: **Datei abrufen** `missionctl/listen.json` → **Wörterbuch abrufen** → **Wörterbuchwert** `kategorien`, `offene_gewohnheiten` oder `projekte` → **Aus Liste auswählen**.
