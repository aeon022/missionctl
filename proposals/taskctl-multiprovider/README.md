# taskctl Multi-Provider — Google Tasks und Microsoft To Do (Vorschlag 2026-12-15)

> **Status: Vorschlag, nicht begonnen.** Erfüllt die offenen Roadmap-Punkte „Google Tasks OAuth2“ und „Microsoft To Do OAuth2“ (ROADMAP.md, taskctl v0.5). Vorlage ist uTask (`~/Developing/Projects/TaskSync`, Python, utask.sh), das beides schon kann. Ziel: Die Funktion wandert nach taskctl (Go), uTask läuft danach aus.

## Warum

- Zwei Aufgaben-Tools (taskctl in der Suite, uTask daneben) verwirren Käufer und verdoppeln die Pflege. Zudem ist uTask in Python geschrieben, die Suite in Go: Installation, Updates und Lizenz laufen getrennt.
- „Alle Aufgaben aus Apple, Google und Microsoft in einem Terminal“ ist ein klares Verkaufsargument für das Bundle. Die meisten Aufgaben-Tools sprechen nur einen Dienst.

## Was uTask tatsächlich macht (Ist-Stand, gelesen 2026-12-15)

- **Sammelt, spiegelt nicht.** Jede Liste gehört genau einem Konto. uTask zeigt die Listen aller Konten in einer Ansicht mit Präfix (`[Google] Einkauf`, `[MS] Arbeit`), schreibt Änderungen in das jeweilige Konto zurück und kann Aufgaben zwischen Konten verschieben (`move_tasks`: beim alten Dienst löschen, beim neuen anlegen). Es gibt **keinen** Abgleich derselben Aufgabe über mehrere Dienste.
- Dienst-Schnittstelle (`providers/base.py`): `get_lists`, `get_tasks`, `create_task`, `update_task`, `delete_task`, `create_list`, `rename_list`, `delete_list`.
- Zuordnung lokale Aufgabe ↔ entfernte ID über eine eigene Tabelle (`SyncMapping`). Konflikte: neuerer Zeitstempel gewinnt. Fälligkeiten werden nur gelesen, nie zurückgeschrieben (Ausnahme: neu angelegte Aufgaben).
- **Anmeldung:** Nutzer bringen eigene Zugangsdaten mit (Google: eigenes Cloud-Projekt mit Client-ID und Secret; Microsoft: eigene App-Registrierung, Client-ID). Tokens im macOS-Schlüsselbund.
- Google: Scope `https://www.googleapis.com/auth/tasks`. Microsoft: Graph, Scope `Tasks.ReadWrite`, MSAL mit Token-Cache.
- Bekannte Schwäche für die Portierung: Die Zuordnung ist nach Dienstname (`google`, `microsoft`) geschlüsselt, nicht nach Konto. Zwei Google-Konten teilen sich damit den Schlüssel. In taskctl nach Konto schlüsseln.

## Was taskctl schon hat

- Apple Erinnerungen über EventKit (`internal/reminders`, als Paketfunktionen, ohne Interface).
- Lokale SQLite (`internal/store`) mit `tasks`, `lists`, `pending_deletes`, `pending_status`. **Achtung:** `pending_*` sind nach Titel + Liste geschlüsselt; mit mehreren Diensten reicht das nicht.
- `models.ListEntry` kennt schon `Account` und `Provider` (`"apple" | "google"`).
- Daemon, TUI, MCP-Server, `taskctl review`. In `missionctl-core`: `secure` (Schlüsselbund), `licensing` (Pro-Freischaltung), `syncdir`.

## Phase 0 — erst prüfen, dann bauen (½ Tag)

1. **Microsoft über Apple Erinnerungen:** Ein Exchange-/Microsoft-365-Konto in den macOS-Internetaccounts mit aktivierten Erinnerungen zeigt die To-Do-Listen oft schon in Apple Erinnerungen. Mit einem Testkonto prüfen: Welche Listen erscheinen, kommen Fälligkeit, Erledigt-Status und Notizen in beide Richtungen an, wie schnell? **Wenn das trägt, entfällt der eigene Microsoft-Anschluss ganz** und taskctl kann es heute schon.
2. **Google über Apple Erinnerungen:** macOS synchronisiert Google-Aufgaben nicht in Erinnerungen. Die Aussage im taskctl-README („Works with … Google accounts“) prüfen und gegebenenfalls korrigieren.
3. **Anmeldemodell entscheiden** (siehe Entscheidungen).

**Ergebnis 2026-12-15 (nur lesend):** Auf dem iMac sind drei Exchange-Konten (zwei Brücke, FH) mit Erinnerungen verbunden. Apple Erinnerungen und damit `taskctl lists` zeigen die To-Do-Standardliste „Aufgaben“ **und** selbst angelegte To-Do-Listen („Brücke Einkaufsliste“, „Verein/Bank“) samt offenen Aufgaben. Lesen trägt also. Noch offen: (a) Vergleich mit der To-Do-App, ob alle Listen ankommen; (b) Schreibtest (anlegen, erledigen, Fälligkeit, löschen) in einer Testliste, nicht in geteilten Brücke-Listen; (c) Verzögerung beim Abgleich. Fällt (b) positiv aus, entfällt Phase 3.

## Entscheidungen (vor Phase 1 zu treffen)

| Frage | Optionen | Empfehlung |
|---|---|---|
| Eigene OAuth-App oder „bring your own“? | **Eigene App:** Nutzer klicken nur „Anmelden“. Google verlangt für den Tasks-Scope eine App-Prüfung; bis dahin Warnbildschirm und Nutzerlimit. Microsoft: mandantenfähige App ohne Secret (PKCE), unkompliziert; Firmen- und Hochschulkonten können eine Admin-Freigabe verlangen. **BYO** (wie uTask): kein Prüfverfahren, aber eine hohe Hürde für Käufer. | Eigene App für Microsoft (falls Phase 0 sie nötig macht). Google zuerst BYO mit sehr guter Anleitung, die Prüfung parallel beantragen, danach eigene App. |
| Sammeln oder spiegeln? | Sammeln wie uTask (Liste gehört einem Konto) oder echter Abgleich derselben Aufgabe zwischen Diensten | **Sammeln** in v1. Spiegeln braucht Konfliktlösung, Dublettenerkennung und Löschlogik über Dienste hinweg; erst wenn Nutzer danach fragen. |
| Frei oder Pro? | Apple bleibt frei; Google/Microsoft frei oder Pro | **Pro** (über `missionctl-core/licensing`): Mehrdienst-Betrieb ist der Mehrwert, und Apple allein bleibt voll nutzbar. |
| Fälligkeit zurückschreiben? | uTask liest sie nur | In taskctl beide Richtungen, getestet pro Dienst (Google speichert nur das Datum ohne Uhrzeit). |

## Phase 1 — Dienst-Schnittstelle in taskctl (1–2 Tage)

- `internal/provider`: Interface nach dem Vorbild von uTask (`Lists`, `Tasks`, `Create`, `Update`, `Complete`, `Delete`, `CreateList`, `RenameList`, `DeleteList`), dazu `Account()` und `Kind()`.
- `internal/reminders` dahinter einhängen (Apple als erster Dienst), ohne Verhaltensänderung. Bestehende Tests müssen grün bleiben.
- Store: Tabelle `mappings(task_id, account, remote_id, last_sync)`. `pending_deletes` und `pending_status` auf `(account, remote_id)` umstellen, mit Migration.
- `tasks.Create/Complete/...` und MCP gehen über das Interface statt direkt an `reminders`.

## Phase 2 — Google Tasks (2–3 Tage)

- REST über `google.golang.org/api/tasks/v1` und `golang.org/x/oauth2`. Anmeldung: lokaler Loopback-Server plus Browser (wie `InstalledAppFlow` in uTask).
- Tokens in `missionctl-core/secure` (Schlüsselbund), pro Konto ein Eintrag.
- `taskctl account add google --label Privat`, `taskctl account list`, `taskctl account remove`.
- Listen in TUI und CLI mit Kontokennung (Spalte oder Präfix wie uTask), Filter `--account`.
- Tests mit Fake-Dienst (wie bei calctl), dazu einmal ein echter Lauf gegen ein Testkonto.

## Phase 3 — Microsoft To Do (2–3 Tage, entfällt wenn Phase 0 trägt)

- Graph `https://graph.microsoft.com/v1.0/me/todo/lists`. Geräte-Code- oder Loopback-Anmeldung (PKCE), Token-Cache im Schlüsselbund.
- Fehlermeldung für „Admin-Freigabe nötig“ (Firmen- und Hochschulkonten), mit Erklärung statt Stacktrace.

## Phase 4 — Verschieben, Daemon, Doku (1–2 Tage)

- `taskctl move <id> --to <konto/liste>` (anlegen, dann löschen; bei Fehler nichts löschen).
- Daemon synchronisiert alle Konten; ein Konto mit Fehler blockiert die anderen nicht (wie uTask: nur erfolgreich erreichte Konten aufräumen).
- `taskctl doctor` prüft Tokens und Bereiche pro Konto.
- README, Man-Page, missionctl.sh (taskctl-Seite), Dashboard-Karte.

## Phase 5 — uTask auslaufen lassen

- uTask-README und utask.sh: Hinweis auf taskctl, danach Umleitung `utask.sh` → missionctl.sh/taskctl.
- Bisherige Käufer des uTask-Binarys (Polar) bekommen einen Rabattcode oder eine Gratis-Lizenz für taskctl Pro. Käuferliste aus Polar (der aktuelle Token darf Bestellungen nicht lesen; Scope `orders:read` ergänzen oder im Polar-Dashboard exportieren).
- Polar-Produkte „uTask Standalone“ und „Support uTask CLI“ archivieren, Repo TaskSync auf „archiviert“ setzen.

## Aufwand

Etwa 7–11 Arbeitstage, ohne Google-App-Prüfung (läuft parallel, Dauer liegt bei Google). Mit Phase 0 positiv (Microsoft über Apple Erinnerungen) etwa 5–8 Tage.

## Nicht-Ziele (v1)

Echter Abgleich derselben Aufgabe über mehrere Dienste; Unteraufgaben bei Google/Microsoft; Anhänge; geteilte Listen; Todoist oder andere Dienste.

## Risiken

- Google-App-Prüfung dauert oder verlangt Nachweise (Datenschutzerklärung, Domain, Demo-Video).
- Firmen- und Hochschulkonten blockieren Fremd-Apps (siehe FH-Konto, Conditional Access).
- Zeitstempel-Konflikte: Google liefert `updated` sekundengenau, Apple teils ungenau; Regel „neuerer gewinnt“ mit Toleranz.
- Datenschutz: Aufgabentitel sind persönlich. Nie im Activity-Log mit Inhalt, Tokens nur im Schlüsselbund, DB 0600 (wie heute).
