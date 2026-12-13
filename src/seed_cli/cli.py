"""Command-line entry point shared by interactive and scripted use."""

import argparse
import sys
from importlib.metadata import version
from pathlib import Path
from shutil import which

from .generation import (
    GenerationError,
    Plan,
    apply_plan,
    plan_project,
    validate_project_name,
)
from .integrations import (
    IntegrationError,
    clone_repository,
    find_editor,
    open_editor,
    run_git,
)
from .templates import TEMPLATES, Template


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="seed", description="Create and preview project starters."
    )
    parser.add_argument(
        "--version", action="version", version=f"%(prog)s {version('seed-cli')}"
    )
    commands = parser.add_subparsers(dest="command", metavar="COMMAND")
    new = commands.add_parser("new", help="Create a starter in a new directory.")
    new.add_argument("name")
    new.add_argument(
        "--destination", type=Path, help="Full path for the new project directory."
    )
    init = commands.add_parser(
        "init", help="Add missing starter files to an existing directory."
    )
    init.add_argument("path", nargs="?", type=Path, default=Path("."))
    for command in (new, init):
        command.add_argument("-t", "--template", choices=TEMPLATES, required=True)
        command.add_argument(
            "--dry-run", action="store_true", help="Preview changes without writing."
        )
        command.add_argument(
            "--git", action="store_true", help="Initialize Git after generation."
        )
        command.add_argument(
            "--open", action="store_true", dest="editor", help="Open VS Code."
        )
    clone = commands.add_parser(
        "clone", help="Clone an HTTPS Git repository into a new directory."
    )
    clone.add_argument("url")
    clone.add_argument("destination", nargs="?", type=Path)
    commands.add_parser("templates", help="List starter templates.")
    preview = commands.add_parser(
        "preview", help="Show the files and next steps for a template."
    )
    preview.add_argument("template", choices=TEMPLATES)
    commands.add_parser("doctor", help="Check optional tools on this system.")
    return parser


def show_next_steps(template: Template) -> None:
    print("Template next steps (from the project directory):")
    for step in template.next_steps:
        print(f"  {step}")


def show_plan(plan: Plan) -> None:
    print(f"Destination: {plan.root}")
    for path in plan.create_dirs:
        print(f"  create directory  {path.relative_to(plan.root)}/")
    for path in plan.create_files:
        print(f"  create file       {path.relative_to(plan.root)}")
    for path in plan.skipped:
        print(f"  preserve file     {path.relative_to(plan.root)}")


def project_plan(args: argparse.Namespace) -> Plan:
    if args.command == "new":
        validate_project_name(args.name)
        root = (
            args.destination if args.destination is not None else Path.cwd() / args.name
        )
        name = args.name
    else:
        root = args.path
        name = root.resolve().name or "Project"
        if not root.is_dir():
            raise GenerationError(
                "The directory for init must already exist. Use seed new to create it."
            )
    return plan_project(root, TEMPLATES[args.template], name, new=args.command == "new")


def execute(args: argparse.Namespace, plan: Plan | None = None) -> None:
    if args.command == "templates":
        for key, template in TEMPLATES.items():
            print(f"{key:18} {template.title} - {template.description}")
    elif args.command == "preview":
        template = TEMPLATES[args.template]
        print(f"{template.title} - {template.description}")
        for path in template.directories:
            print(f"  {path}/")
        for path in template.files:
            print(f"  {path}")
        show_next_steps(template)
    elif args.command == "doctor":
        print(f"Python: {sys.version.split()[0]}")
        print(f"Git: {which('git') or 'unavailable (optional)'}")
        print(f"VS Code: {find_editor() or 'unavailable (optional)'}")
    elif args.command == "clone":
        root = clone_repository(args.url, args.destination)
        print(f"Cloned into {root}")
        print(
            "To add a starter, run seed init with a template and --dry-run from the clone."
        )
    else:
        if plan is None:
            plan = project_plan(args)
        if args.dry_run:
            show_plan(plan)
            print("Dry run. No files written.")
            return
        apply_plan(plan)
        print(f"Project: {plan.root}")
        print(
            f"Created {len(plan.create_files)} files and {len(plan.create_dirs)} directories. "
            f"Preserved {len(plan.skipped)} existing files."
        )
        if plan.skipped:
            for path in plan.skipped:
                print(f"  preserved {path.relative_to(plan.root)}")
        show_next_steps(TEMPLATES[args.template])
        if args.git and not (plan.root / ".git").exists():
            run_git(["init"], cwd=plan.root)
        if args.editor:
            open_editor(plan.root)


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command is None:
            if not (sys.stdin.isatty() and sys.stdout.isatty()):
                print(
                    "Interactive input requires a terminal. See seed --help.",
                    file=sys.stderr,
                )
                return 2
            from .interactive import wizard

            wizard(parser)
        else:
            execute(args)
    except KeyboardInterrupt:
        print("Cancelled.", file=sys.stderr)
        return 130
    except (GenerationError, IntegrationError, OSError, RuntimeError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0
