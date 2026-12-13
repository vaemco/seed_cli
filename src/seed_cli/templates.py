"""Catalog of bundled project starters."""

from __future__ import annotations

from collections.abc import Iterator, Mapping
from dataclasses import dataclass
from functools import cached_property
from importlib.resources import files
from types import MappingProxyType
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from importlib.resources.abc import Traversable

GITIGNORE = """# Local configuration and secrets
.env
.env.*
!.env.example
.streamlit/secrets.toml

# Python
__pycache__/
*.py[cod]
.venv/
.pytest_cache/
.ruff_cache/

# JavaScript
node_modules/

# Generated output
build/
dist/
*.log

# Local editor and OS files
.DS_Store
.vscode/
.idea/
"""


def _walk_assets(
    directory: Traversable, prefix: str = ""
) -> Iterator[tuple[str, Traversable]]:
    for item in sorted(directory.iterdir(), key=lambda entry: entry.name):
        if item.is_dir():
            yield from _walk_assets(item, f"{prefix}{item.name}/")
        elif item.name.endswith(".seed"):
            yield f"{prefix}{item.name.removesuffix('.seed')}", item


@dataclass(frozen=True)
class Template:
    id: str
    title: str
    description: str
    directories: tuple[str, ...]
    next_steps: tuple[str, ...]
    prerequisites: str
    usage_note: str

    @cached_property
    def files(self) -> Mapping[str, str]:
        resource = files("seed_cli").joinpath("template_data").joinpath(self.id)
        readme = (
            f"# {{{{project_name}}}}\n\n"
            f"{self.description}\n\n"
            f"## Requirements\n\n{self.prerequisites}\n\n"
            "## Run locally\n\n"
            "From the generated project directory, run the following commands.\n\n"
            "```sh\n" + "\n".join(self.next_steps) + f"\n```\n\n{self.usage_note}\n"
        )
        return MappingProxyType(
            {
                "README.md": readme,
                ".gitignore": GITIGNORE,
                **{
                    name: asset.read_text(encoding="utf-8")
                    for name, asset in _walk_assets(resource)
                },
            }
        )


TEMPLATES: dict[str, Template] = {
    template.id: template
    for template in (
        Template(
            id="data-science",
            title="Data Science",
            description="Summarize a CSV dataset with Python's standard library.",
            directories=(
                "data/processed",
                "notebooks",
                "reports/figures",
                "src",
                "tests",
            ),
            next_steps=("python main.py",),
            prerequisites="Python 3.11 or newer.",
            usage_note="The script reads `data/raw/sample.csv` and prints a row count "
            "and mean. Add transformations under `src/` and keep reports in `reports/`. "
            "Review your own datasets for sensitive information before committing them.",
        ),
        Template(
            id="machine-learning",
            title="Machine Learning",
            description="Fit and evaluate a simple linear model using synthetic data.",
            directories=("data/raw", "models", "src", "metrics", "notebooks"),
            next_steps=("python train.py",),
            prerequisites="Python 3.11 or newer.",
            usage_note="The script reports the error on a two-point holdout set and "
            "writes the model coefficients to `models/linear.json`. Replace the toy "
            "dataset and evaluation with your project's data and metrics.",
        ),
        Template(
            id="bun",
            title="Web (Bun)",
            description="Serve a small HTML page and JSON health endpoint with Bun.",
            directories=("public", "tests"),
            next_steps=("bun run start",),
            prerequisites="Bun 1.2 or newer.",
            usage_note="Open <http://127.0.0.1:3000/> for the page or "
            "<http://127.0.0.1:3000/health> for the health response.",
        ),
        Template(
            id="fastapi",
            title="FastAPI",
            description="Start a JSON API with a health endpoint and interactive docs.",
            directories=("app/core", "app/services", "tests"),
            next_steps=("uv sync", "uv run uvicorn app.main:app --host 127.0.0.1"),
            prerequisites="Python 3.11 or newer and uv.",
            usage_note="Open <http://127.0.0.1:8000/docs> for interactive API documentation "
            "or <http://127.0.0.1:8000/health> for the health response.",
        ),
        Template(
            id="automation",
            title="Bot / Automation",
            description="Start an automation script with arguments and standard logging.",
            directories=("src", "config", "tests"),
            next_steps=("python main.py --name teammate",),
            prerequisites="Python 3.11 or newer.",
            usage_note="Replace the example task in `main.py` with your own logic. "
            "Run `python main.py --help` to see the available arguments.",
        ),
        Template(
            id="streamlit",
            title="Streamlit",
            description="Start an interactive dashboard with a slider and metric.",
            directories=("pages", "assets", "tests"),
            next_steps=(
                "uv sync",
                "uv run streamlit run app.py --server.address 127.0.0.1",
            ),
            prerequisites="Python 3.11 or newer and uv.",
            usage_note="Open <http://127.0.0.1:8501/> and change the slider to update the metric.",
        ),
        Template(
            id="react",
            title="React (Vite)",
            description="Start a React app with a clickable counter and a Vite build.",
            directories=("public", "src/assets", "src/components"),
            next_steps=("npm install", "npm run dev"),
            prerequisites="Node.js 20.19 or newer in the 20.x series, or Node.js 22.12 "
            "or newer, with npm.",
            usage_note="Open the URL Vite prints. Run `npm run build` to create the "
            "production assets in `dist/`.",
        ),
        Template(
            id="node",
            title="Local Server (Node.js)",
            description="Run a local JSON HTTP service using Node.js's built-in server.",
            directories=("src/routes", "tests"),
            next_steps=("npm start",),
            prerequisites="A supported Node.js version with npm.",
            usage_note="Open <http://127.0.0.1:3000/health> for the health response.",
        ),
    )
}
