# SeedCLI Architect

SeedCLI generates starter projects from the terminal. Use the interactive menu for guided setup or run a command directly when you already know the template you want.

## Install

Install [uv](https://docs.astral.sh/uv/getting-started/installation/) and [Git](https://git-scm.com/downloads), then run these commands from a terminal.

```console
git clone https://github.com/vaemco/seed_cli.git
cd seed_cli
uv tool install .
seed --help
```

SeedCLI supports Python 3.10 or later. Once installed, `seed` is available from any project directory. If your shell cannot find it, run `uv tool update-shell` and open a new terminal.

## Create a project

Run `seed` to open the setup menu. For a direct workflow, preview a FastAPI project and then create it.

```console
seed new demo-api -t fastapi --dry-run
seed new demo-api -t fastapi --git
```

![Terminal output showing a preview of the files SeedCLI would create for a FastAPI project](public/seed-dry-run.png)

SeedCLI prints the next steps for the selected template. Follow those steps or open the generated README to install dependencies and start the project. SeedCLI leaves dependency installation and app startup to you.

## Choose a template

```console
seed templates
seed preview react
```

![Terminal output listing all eight bundled template IDs with descriptions](public/seed-templates.png)

## Common tasks

| Task | Command |
| --- | --- |
| Open the guided menu | `seed` |
| Create a new project with Git initialized | `seed new demo-api -t fastapi --git` |
| Scaffold an existing directory | `seed init . -t automation` |
| Clone an HTTPS Git repository | `seed clone https://github.com/vaemco/seed_cli.git seed-source` |
| Check Python, Git, and VS Code | `seed doctor` |

`seed new` requires a destination that does not exist. `seed init` adds scaffold files and preserves existing ones. Use `--dry-run` to check the plan before writing files. Cloning is a separate action. To add a template afterward, use `seed init` explicitly.

## Development

From the checkout, run the same checks as CI.

```console
uv sync --locked
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked python -m unittest discover -s tests -v
uv build
```

Run the checkout with `uv run --locked seed --help`. Built-in starter assets live in `src/seed_cli/template_data/` and their metadata lives in `src/seed_cli/templates.py`.

## Documentation

- [English quick start](docs/usage_en_short.md) and [full command guide](docs/usage_en.md)
- [Deutsche Kurzanleitung](docs/usage_de_short.md) und [ausführliche Befehlsreferenz](docs/usage_de.md)
- [MIT license](LICENSE)
