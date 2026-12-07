# Releasing — missionctl suite

Jedes Tool released unabhängig über goreleaser + GitHub Actions. Ein Release = ein Git-Tag.

## Zuerst: Sicherheits-Audit (Pflicht)

Vor jedem Tag, nie danach:

1. `sh scripts/vulncheck.sh` (govulncheck in allen veröffentlichten Tools); muss mit „ALLES SAUBER“ enden.
2. Git-Historie auf Geheimnisse prüfen.
3. Den seit dem letzten Release geänderten Code prüfen (eigener Prüfer, nicht der Autor), vor allem MCP-Tools, Löschen, Schreiben und alles, was fremden Text verarbeitet.
4. Funde beheben, Tests grün. Erst dann taggen.

## Ein Tool releasen

```bash
cd <tool>            # z.B. cd taskctl
git tag v0.1.0
git push origin v0.1.0
```

Das war's. Der `release`-Workflow baut dann automatisch:

1. Binaries für macOS und Linux (arm64 + amd64, CGO-frei, Version per ldflags injiziert)
2. GitHub Release mit `.tar.gz`-Archiven + `checksums.txt` + Changelog
3. Homebrew-Formula-Update in [aeon022/homebrew-tap](https://github.com/aeon022/homebrew-tap)

Danach installierbar mit:

```bash
brew install aeon022/tap/<tool>
```

## Einmalige Einrichtung (noch offen)

Der Homebrew-Schritt braucht ein Secret, das nur du anlegen kannst:

1. **Fine-grained PAT erstellen**: github.com → Settings → Developer settings →
   Fine-grained tokens → Repository access: nur `aeon022/homebrew-tap` →
   Permissions: **Contents: Read and write**
2. **Als Secret in jedes Tool-Repo setzen**:

```bash
for repo in mailctl calctl taskctl notectl budgetctl habctl timectl diaryctl missionctl-cli; do
  gh secret set HOMEBREW_TAP_TOKEN --repo aeon022/$repo --body "<DEIN_PAT>"
done
```

Ohne das Secret schlägt der Homebrew-Publish-Schritt fehl (Release-Assets auf GitHub
werden trotzdem erstellt).

## Updates für Nutzer ohne Quellcode

`missionctl update` holt für Tools ohne lokalen Checkout das neueste Release (Archiv + `checksums.txt`), prüft SHA-256 und ersetzt
die installierte Binary. `missionctl update --check` zeigt nur, was neu wäre. Source-Builds (`dev`) werden nie überschrieben.

## CI

Jedes Repo hat zusätzlich `ci.yml`: `go vet` + `go test` + `go build` auf macos-latest
bei jedem Push auf `main` und jedem PR.

## Versionierung

- Jedes Tool: `<tool> version` und `<tool> --version` (Cobra)
- Lokale Builds zeigen `dev`; Release-Builds bekommen die Tag-Version über
  `-ldflags "-X github.com/aeon022/<tool>/cmd.Version={{ .Version }}"`

## Offene Punkte

- [ ] `HOMEBREW_TAP_TOKEN` Secret setzen (siehe oben)
- [x] ~~LICENSE-Entscheidung~~ ✅ MIT in allen Repos + `license: MIT` in den Brew-Formulas.
- [ ] Erste Tags setzen (Vorschlag: überall `v0.1.0` nach dem nächsten Commit); **postctl hat jetzt auch `.goreleaser.yaml` + `release.yml`** (Tag `v0.4.1`, wenn der `--dry-run`-Fix mitgeliefert werden soll)
- [x] Linux-Builds (amd64/arm64) in allen goreleaser-Konfigurationen (2026-10-18)
