# SeedCLI-Anleitung

In der [Kurzanleitung](usage_de_short.md) findest du die Installationsschritte. Es gibt auch eine [englische Fassung](usage_en.md).

## Befehle

| Befehl | Verhalten |
| --- | --- |
| `seed` | Öffnet das geführte Menü. |
| `seed new NAME -t VORLAGE` | Erstellt im aktuellen Ordner ein neues Projektverzeichnis namens `NAME`. |
| `seed new NAME -t VORLAGE --destination PFAD` | Erstellt das Projekt unter `PFAD`. Gib den vollständigen Zielpfad einschließlich Projektverzeichnis an. |
| `seed init [PFAD] -t VORLAGE` | Ergänzt Vorlagendateien in einem vorhandenen Verzeichnis. Ohne Pfad verwendet SeedCLI das aktuelle Verzeichnis. |
| `seed clone URL [ZIEL]` | Klont ein Repository per HTTPS mit Git. Ohne Ziel verwendet SeedCLI den Repository-Namen. |
| `seed templates` | Listet alle mitgelieferten Vorlagen und ihre IDs auf. |
| `seed preview VORLAGE` | Listet die Dateien, Ordner und nächsten Schritte einer Vorlage auf. |
| `seed doctor` | Zeigt die Python-Version und prüft, ob Git und VS Code verfügbar sind. |

Mit `seed --help` oder `seed BEFEHL --help` siehst du die Optionen deiner installierten Version.

## Vorlagen

| ID | Einstieg |
| --- | --- |
| `data-science` | Datenanalyse und Notebooks |
| `machine-learning` | Modelltraining und Auswertung |
| `bun` | TypeScript-Projekt für Bun |
| `fastapi` | HTTP-API mit Python |
| `automation` | Automatisierung mit Python |
| `streamlit` | Dashboard mit Python |
| `react` | React-Webanwendung mit Vite |
| `node` | Lokaler Node.js-Server |

Mit `seed preview VORLAGE` prüfst du den Inhalt einer Vorlage vor der Erstellung. Die erzeugte README nennt die Voraussetzungen und Startbefehle für das gewählte Projekt.

## Projekt am gewünschten Ort anlegen

```console
seed new demo-api -t fastapi --destination "./demo-api-sandbox" --dry-run
seed new demo-api -t fastapi --destination "./demo-api-sandbox"
```

Der Zielpfad enthält den neuen Projektordner. Der übergeordnete Ordner muss schon existieren. Setze Pfade mit Leerzeichen in Anführungszeichen. Bei `--dry-run` schreibt SeedCLI keine Dateien, initialisiert kein Git und öffnet keinen Editor.

### Git und Editor

Mit `--git` initialisierst du Git. Mit `--open` öffnest du das Ergebnis in VS Code. SeedCLI führt diese optionalen Schritte nach der Erstellung aus.

```console
seed new dashboard -t react --git --open
```

Nutze `seed doctor`, wenn ein Werkzeug fehlt. SeedCLI erzeugt die Projektdateien. Wie du Abhängigkeiten installierst und die Anwendung startest, steht in der erzeugten README.

## Ein geklontes Repository ergänzen

Klonen und Ergänzen sind zwei eigene Schritte. Prüfe das Repository und lass dir anschließend die geplanten Ergänzungen anzeigen.

```console
seed clone https://github.com/vaemco/seed_cli.git beispiel
seed init beispiel -t automation --dry-run
seed init beispiel -t automation
```

Vorhandene Dateien bleiben erhalten. Befindet sich eine Datei an der Stelle eines benötigten Ordners oder enthält ein Schreibpfad einen symbolischen Link oder eine Windows-Verzeichnisverknüpfung, meldet SeedCLI einen Konflikt. Wähle einen sicheren Zielpfad oder behebe den Konflikt vor dem nächsten Versuch.

Verwende eine HTTPS-URL ohne eingebettete Zugangsdaten. Für private Repositorys kannst du die Zugangsdatenverwaltung von Git nutzen.

## Fehlerbehebung

| Problem | Lösung |
| --- | --- |
| Das Terminal findet `seed` nach der Installation nicht | Führe `uv tool update-shell` aus und öffne ein neues Terminal. |
| Das geführte Menü kann keine Eingabe lesen | Nutze ein interaktives Terminal oder einen direkten Befehl wie `seed new demo -t automation`. |
| `new` meldet, dass das Ziel bereits existiert | Wähle einen neuen Ordner. Prüfe vorhandene Ordner mit `seed init PFAD -t VORLAGE --dry-run`. |
| Git, VS Code oder eine Laufzeitumgebung fehlt | Führe `seed doctor` aus, um Git und VS Code zu prüfen. Die Voraussetzungen einer Vorlage findest du in der erzeugten README. |
| SeedCLI meldet einen Dateisystemkonflikt | Prüfe den gemeldeten Pfad auf Datei- und Ordnerkonflikte, Verknüpfungen und fehlende Berechtigungen. |
