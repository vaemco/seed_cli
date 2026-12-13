"""Plan and apply non-destructive scaffold writes."""

from __future__ import annotations

import os
import stat
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Mapping

    from .templates import Template


class GenerationError(Exception):
    """Report a conflict or failure while creating a project."""


@dataclass(frozen=True)
class Plan:
    root: Path
    create_dirs: tuple[Path, ...]
    create_files: Mapping[Path, str]
    skipped: tuple[Path, ...]


_RESERVED_NAMES = {
    "AUX",
    "CON",
    "NUL",
    "PRN",
    "CONIN$",
    "CONOUT$",
    *(prefix + digit for prefix in ("COM", "LPT") for digit in "123456789¹²³"),
}


def validate_project_name(name: str) -> None:
    """Require one portable filename component."""
    if (
        not name
        or name in {".", ".."}
        or name.casefold() == ".git"
        or name.endswith((".", " "))
        or any(ord(char) < 32 or char in '<>:"/\\|?*' for char in name)
        or name.partition(".")[0].rstrip().upper() in _RESERVED_NAMES
    ):
        raise GenerationError(f"Invalid project or template name {name!r}.")


def _template_parts(path: str) -> tuple[str, ...]:
    parts = tuple(path.split("/"))
    for part in parts:
        validate_project_name(part)
    return parts


def _entry(path: Path) -> os.stat_result | None:
    try:
        info = path.lstat()
    except FileNotFoundError:
        return None
    if stat.S_ISLNK(info.st_mode) or (
        getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
    ):
        raise GenerationError(
            f"Links and junctions are unsupported in project paths: {str(path)!r}."
        )
    return info


def _directory(path: Path) -> bool:
    info = _entry(path)
    if info is None:
        return False
    if not stat.S_ISDIR(info.st_mode):
        raise GenerationError(f"Expected a directory at {str(path)!r}.")
    return True


def _require_parent(path: Path) -> None:
    for parent in reversed(path.parents):
        if not _directory(parent):
            raise GenerationError(
                f"Destination parent does not exist: {str(parent)!r}."
            )


def _entries(
    template: Template,
) -> tuple[set[tuple[str, ...]], dict[tuple[str, ...], str]]:
    directories = set()
    files = {}
    spellings: dict[tuple[str, ...], tuple[str, ...]] = {}

    def register(parts: tuple[str, ...]) -> None:
        for index in range(1, len(parts) + 1):
            prefix = parts[:index]
            folded = tuple(part.casefold() for part in prefix)
            if spellings.setdefault(folded, prefix) != prefix:
                raise GenerationError(
                    f"Template uses inconsistent filename case: {'/'.join(parts)!r}."
                )

    for name in template.directories:
        parts = _template_parts(name)
        register(parts)
        directories.update(parts[:index] for index in range(1, len(parts) + 1))
    for name, contents in template.files.items():
        parts = _template_parts(name)
        register(parts)
        directories.update(parts[:index] for index in range(1, len(parts)))
        files[parts] = contents
    if directories.intersection(files):
        raise GenerationError("Template uses the same path for a file and directory.")
    return directories, files


def plan_project(
    root: Path, template: Template, project_name: str, *, new: bool
) -> Plan:
    """Inspect the destination and calculate writes without changing the filesystem."""
    validate_project_name(project_name)
    root = root.absolute()
    if not root.is_absolute() or ".." in root.parts or root == root.parent:
        raise GenerationError(f"Invalid destination: {str(root)!r}.")

    validate_project_name(root.name)
    if any(part.casefold() == ".git" for part in root.parts):
        raise GenerationError(
            "Git metadata directories cannot be scaffold destinations."
        )

    try:
        _require_parent(root)
        root_exists = _directory(root)
        if new and root_exists:
            raise GenerationError(
                f"Destination already exists: {str(root)!r}. Use seed init to add missing files."
            )
        template_dirs, template_files = _entries(template)
        create_dirs = [] if root_exists else [root]
        for parts in sorted(template_dirs, key=lambda parts: (len(parts), parts)):
            path = root.joinpath(*parts)
            if not _directory(path):
                create_dirs.append(path)

        create_files = {}
        skipped = []
        for parts, contents in template_files.items():
            path = root.joinpath(*parts)
            existing = _entry(path)
            if existing is None:
                if parts == ("README.md",):
                    contents = contents.replace("{{project_name}}", project_name)
                create_files[path] = contents
            elif stat.S_ISREG(existing.st_mode):
                skipped.append(path)
            else:
                raise GenerationError(f"Expected a regular file at {str(path)!r}.")
    except OSError as exc:
        raise GenerationError(
            f"Unable to inspect destination {str(root)!r}: {exc}"
        ) from exc

    return Plan(
        root, tuple(create_dirs), MappingProxyType(create_files), tuple(skipped)
    )


def _rollback(created: list[tuple[Path, os.stat_result]]) -> list[Path]:
    failed = []
    for path, original in reversed(created):
        try:
            _require_parent(path)
            current = _entry(path)
            if current is None:
                continue
            if not os.path.samestat(original, current):
                failed.append(path)
            elif stat.S_ISDIR(original.st_mode):
                path.rmdir()
            else:
                path.unlink()
        except (OSError, GenerationError):
            failed.append(path)
    return failed


def apply_plan(plan: Plan) -> None:
    """Create missing paths and clean up this run's writes if generation fails."""
    created: list[tuple[Path, os.stat_result]] = []
    try:
        for path in plan.create_dirs:
            _require_parent(path)
            path.mkdir()
            created.append((path, path.lstat()))
        for path, contents in plan.create_files.items():
            _require_parent(path)
            # Exclusive creation protects files added after planning.
            with path.open("x", encoding="utf-8", newline="\n") as stream:
                created.append((path, os.fstat(stream.fileno())))
                stream.write(contents)
    except (OSError, GenerationError, KeyboardInterrupt) as exc:
        failed = _rollback(created)
        if isinstance(exc, KeyboardInterrupt) and not failed:
            raise
        detail = (
            f" Cleanup incomplete for: {', '.join(map(str, failed))}." if failed else ""
        )
        reason = "cancelled" if isinstance(exc, KeyboardInterrupt) else str(exc)
        raise GenerationError(
            f"Unable to create project at {str(plan.root)!r}: {reason}.{detail}"
        ) from exc
