# Verzeichnisse: Stand 2026-12-25 (nichts eingereicht)

Erledigt: GitHub-Beschreibungen, Website-Link und Schlagwörter für alle Repos.
Vorbereitet: `scripts/mcpb.py mailctl calctl taskctl` baut je ein MCPB-Paket (universal macOS)
und die `server.json` nach `build/mcp/<tool>/`.

## 1. Offizielle MCP-Registry (zuerst: andere Verzeichnisse lesen von ihr ab)
Je Tool, erst nach Freigabe:
1. `.mcpb` einmal in Claude Desktop öffnen (Doppelklick) und eine Frage stellen. Ungetestet:
   ob Claude Desktop das unsignierte Programm startet und macOS die Mail-/Kalender-Rechte fragt.
2. Paket ans vorhandene Release hängen: `gh release upload v0.3.1 build/mcp/mailctl/mailctl.mcpb -R aeon022/mailctl`
3. `brew install mcp-publisher`, `mcp-publisher login github`
4. in `build/mcp/mailctl/`: `mcp-publisher validate`, dann `mcp-publisher publish`

Wird das Paket neu gebaut, ändert sich die Prüfsumme: immer Paket und `server.json` aus demselben Lauf nehmen.

## 2. Glama und PulseMCP
Übernehmen laut Berichten die Registry von selbst. Nach ein paar Tagen auf glama.ai/mcp/servers suchen.

## 3. awesome-mcp-servers (punkpeye)
Voraussetzung laut CONTRIBUTING: Glama-Eintrag, verlinkt (Badge im README des Tools).
Zeilenformat vor dem PR mit dem README der Liste abgleichen (Symbole, Kategorie, alphabetisch):

    - [aeon022/mailctl](https://github.com/aeon022/mailctl) 🏎️ 🏠 🍎 - Read, search and draft Apple Mail. Local database, CLI and TUI included.
    - [aeon022/calctl](https://github.com/aeon022/calctl) 🏎️ 🏠 🍎 - Apple Calendar: list events, find free slots, create events.
    - [aeon022/taskctl](https://github.com/aeon022/taskctl) 🏎️ 🏠 🍎 - Apple Reminders, Google Tasks and Microsoft To Do in one place.

## 4. Smithery, mcp.so
Webformular bzw. Upload der `.mcpb`. Schritte vor Ort prüfen (nicht recherchiert).

## 5. awesome-tuis, awesome-cli-apps
Ein PR pro Liste, je ein Eintrag (missionctl). CONTRIBUTING vorher lesen.
awesome-go erst später (Mindestkriterien).
