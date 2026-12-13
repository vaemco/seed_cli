"""Explicit Git and editor operations."""

import os
import shutil
import subprocess
from pathlib import Path
from urllib.parse import unquote, urlsplit

from .generation import validate_project_name


class IntegrationError(Exception):
    """An external command or its inputs could not be used."""


def run_git(args: list[str], cwd: Path | None = None, *, quiet: bool = False) -> None:
    try:
        subprocess.run(
            ["git", *args],
            cwd=cwd,
            check=True,
            stderr=subprocess.DEVNULL if quiet else None,
        )
    except FileNotFoundError as exc:
        raise IntegrationError("Git was not found on PATH.") from exc
    except subprocess.CalledProcessError as exc:
        raise IntegrationError(f"Git exited with status {exc.returncode}.") from exc


def clone_repository(url: str, destination: Path | None) -> Path:
    try:
        if any(c.isspace() or ord(c) < 32 or ord(c) == 127 for c in url):
            raise ValueError
        parsed = urlsplit(url)
        if (
            parsed.scheme != "https"
            or not parsed.hostname
            or parsed.username is not None
            or parsed.password is not None
            or parsed.query
            or parsed.fragment
            or not parsed.path.strip("/")
            or any(c in url for c in ("?", "#", chr(92)))
        ):
            raise ValueError
        port = parsed.port
        if port == 0:
            raise ValueError
    except ValueError as exc:
        raise IntegrationError(
            "Enter an HTTPS Git URL without credentials, query, or fragment."
        ) from exc

    if destination is None:
        name = unquote(parsed.path.rstrip("/").rsplit("/", 1)[-1]).removesuffix(".git")
        validate_project_name(name)
        destination = Path.cwd() / name
    destination = destination.absolute()
    validate_project_name(destination.name)
    if os.path.lexists(destination):
        raise IntegrationError(
            "The clone destination already exists. Choose a new path."
        )
    if not destination.parent.is_dir():
        raise IntegrationError("The parent directory for the clone must already exist.")
    try:
        run_git(
            [
                "-c",
                "protocol.allow=never",
                "-c",
                "protocol.https.allow=always",
                "clone",
                "--",
                url,
                str(destination),
            ],
            quiet=True,
        )
    except IntegrationError as exc:
        raise IntegrationError(
            f"Clone failed. {exc} Check the URL, access, and Git credentials."
        ) from exc
    return destination


def find_editor() -> str | None:
    if os.name != "nt":
        return shutil.which("code")
    if executable := shutil.which("Code.exe"):
        return executable
    for variable, folder in (
        ("LOCALAPPDATA", "Programs/Microsoft VS Code"),
        ("ProgramFiles", "Microsoft VS Code"),
    ):
        if base := os.environ.get(variable):
            candidate = Path(base) / folder / "Code.exe"
            if candidate.is_file():
                return str(candidate)
    return None


def open_editor(path: Path) -> None:
    editor = find_editor()
    if not editor:
        raise IntegrationError(
            "VS Code was not found. Open the project from your editor."
        )
    subprocess.Popen([editor, str(path)])
