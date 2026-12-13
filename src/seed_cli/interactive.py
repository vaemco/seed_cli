"""Interactive prompts for the same commands used by scripts."""

import argparse

import questionary
from rich.console import Console
from rich.text import Text

from .cli import execute, project_plan, show_plan
from .templates import TEMPLATES


def wizard(parser: argparse.ArgumentParser) -> None:
    Console().print(Text("SeedCLI", style="bold cyan"))
    action = questionary.select(
        "What would you like to do?",
        choices=[
            questionary.Choice("Create a new project", "new"),
            questionary.Choice("Add starter files to a directory", "init"),
            questionary.Choice("Clone a repository", "clone"),
            questionary.Choice("Browse templates", "templates"),
            questionary.Choice("Exit", "exit"),
        ],
    ).unsafe_ask()
    if action == "exit":
        return
    if action == "templates":
        execute(parser.parse_args(["templates"]))
        return
    if action == "clone":
        url = questionary.text(
            "HTTPS repository URL",
            validate=lambda value: bool(value.strip()) or "Enter an HTTPS URL.",
        ).unsafe_ask()
        execute(parser.parse_args(["clone", "--", url.strip()]))
        return

    template = questionary.select(
        "Starter template",
        choices=[
            questionary.Choice(f"{item.title} - {item.description}", key)
            for key, item in TEMPLATES.items()
        ],
    ).unsafe_ask()
    if action == "new":
        value = questionary.text(
            "Project name",
            validate=lambda name: bool(name.strip()) or "Enter a project name.",
        ).unsafe_ask()
    else:
        value = questionary.text("Existing directory", default=".").unsafe_ask()
    args = parser.parse_args([action, "-t", template, "--", value.strip()])
    plan = project_plan(args)
    show_plan(plan)
    if questionary.confirm("Apply these changes?", default=False).unsafe_ask():
        execute(args, plan=plan)
    else:
        print("Cancelled.")
