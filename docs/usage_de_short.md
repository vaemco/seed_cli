# SeedCLI in drei Schritten

## 1. Installieren

Installiere [uv](https://docs.astral.sh/uv/getting-started/installation/) und [Git](https://git-scm.com/downloads). Führe dann diese Befehle im Terminal aus.

```console
git clone https://github.com/vaemco/seed_cli.git
cd seed_cli
uv tool install .
```

Falls dein Terminal `seed` danach nicht findet, führe `uv tool update-shell` aus und öffne ein neues Terminal.

## 2. Vorlage prüfen

Wechsle in den Ordner, in dem deine Projekte liegen. Lass dir die Vorlagen anzeigen und prüfe, welche Dateien SeedCLI anlegen würde.

```console
seed templates
seed new demo-api -t fastapi --dry-run
```

## 3. Projekt erstellen

```console
seed new demo-api -t fastapi
cd demo-api
```

Die erzeugte README nennt dir die nächsten Schritte. Wenn du das geführte Menü nutzen möchtest, starte `seed` ohne Argumente. Für bestehende Ordner und weitere Optionen findest du Beispiele in der [ausführlichen Anleitung](usage_de.md).
