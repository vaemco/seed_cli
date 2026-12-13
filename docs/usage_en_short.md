# SeedCLI quick start

Install [uv](https://docs.astral.sh/uv/getting-started/installation/) and [Git](https://git-scm.com/downloads). Open a terminal and install SeedCLI from a local checkout.

```console
git clone https://github.com/vaemco/seed_cli.git
cd seed_cli
uv tool install .
```

If `seed` is unavailable afterward, run `uv tool update-shell` and open a new terminal.

From the directory where you keep your projects, choose a template, check the plan, and create the project.

```console
seed templates
seed new demo-api -t fastapi --dry-run
seed new demo-api -t fastapi
cd demo-api
```

Follow the next steps in the generated README. Run `seed` without arguments for the guided menu.

For an existing project, run `seed init . -t fastapi --dry-run` to see which files would be added or preserved. See the [complete guide](usage_en.md) for cloning, destination paths, and troubleshooting.
