# SeedCLI user guide

See the [quick start](usage_en_short.md) for installation, or read the [German guide](usage_de.md).

## Commands

| Command | Behavior |
| --- | --- |
| `seed` | Opens the interactive menu. |
| `seed new NAME -t TEMPLATE` | Creates a new directory named `NAME` in the current directory. |
| `seed new NAME -t TEMPLATE --destination PATH` | Creates the project at `PATH`, the full path of the new directory. |
| `seed init [PATH] -t TEMPLATE` | Adds template files to an existing directory. The default is the current directory. |
| `seed clone URL [DESTINATION]` | Clones an HTTPS repository with Git. With no destination, SeedCLI uses the repository name. |
| `seed templates` | Lists bundled templates and their IDs. |
| `seed preview TEMPLATE` | Lists the files, directories, and next steps for a template. |
| `seed doctor` | Reports the Python version and whether Git and VS Code are available. |

Run `seed --help` or `seed COMMAND --help` for the installed version's options.

## Templates

| ID | Starter |
| --- | --- |
| `data-science` | Data analysis and notebooks |
| `machine-learning` | Model training and evaluation |
| `bun` | TypeScript project for Bun |
| `fastapi` | Python HTTP API |
| `automation` | Python automation |
| `streamlit` | Python dashboard |
| `react` | React web app using Vite |
| `node` | Local Node.js server |

Run `seed preview TEMPLATE` before generating a project to see what the template includes. The generated README includes the template's prerequisites and commands.

## Preview and create in a chosen location

```console
seed new demo-api -t fastapi --destination "./demo-api-sandbox" --dry-run
seed new demo-api -t fastapi --destination "./demo-api-sandbox"
```

The destination path includes the final project directory. The parent directory must already exist and quote paths that contain spaces. `--dry-run` does not write files, initialize Git, or launch an editor.

### Git and editor options

Add `--git` to initialize Git and `--open` to open the result in VS Code. These optional actions run after generation.

```console
seed new dashboard -t react --git --open
```

Use `seed doctor` if an integration is unavailable. SeedCLI generates the files only. Follow the generated README to install dependencies and start the application.

## Add a scaffold to a repository

Cloning and scaffolding are separate operations. Review the repository first, then preview additions.

```console
seed clone https://github.com/vaemco/seed_cli.git example
seed init example -t automation --dry-run
seed init example -t automation
```

SeedCLI preserves existing files. When a file stands where the template needs a directory, or when a write path contains a symbolic link or Windows junction, generation reports a conflict. Choose a safe destination or resolve the conflict before retrying.

Use an HTTPS URL without embedded credentials. For private repositories, use your Git credential helper.

## Troubleshooting

| Symptom | Action |
| --- | --- |
| `seed` is missing after installation | Run `uv tool update-shell`, then open a new terminal. |
| The guided menu cannot read input | Run SeedCLI in an interactive terminal or use explicit commands such as `seed new demo -t automation`. |
| `new` reports that the destination exists | Pick a new location. For an existing directory, preview `seed init PATH -t TEMPLATE --dry-run`. |
| Git, VS Code, or a template runtime is missing | Run `seed doctor` to check Git and VS Code. For template runtimes, consult the generated README. |
| You see a filesystem conflict | Check the reported path for a file where a directory is needed, a symbolic link, a junction, or insufficient permissions. |
