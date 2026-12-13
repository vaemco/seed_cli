import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from seed_cli.cli import main
from seed_cli.integrations import IntegrationError, clone_repository
from seed_cli.templates import TEMPLATES


class CliTests(unittest.TestCase):
    def run_cli(self, *args):
        with (
            contextlib.redirect_stdout(io.StringIO()) as out,
            contextlib.redirect_stderr(io.StringIO()) as err,
        ):
            status = main(list(args))
        return status, out.getvalue(), err.getvalue()

    def test_explicit_mode_lists_templates_without_tty(self):
        status, out, err = self.run_cli("templates")
        self.assertEqual(status, 0)
        self.assertIn("fastapi", out)
        self.assertEqual(err, "")

    def test_wizard_requires_tty(self):
        with patch("sys.stdin.isatty", return_value=False):
            status, _, error = self.run_cli()
        self.assertNotEqual(status, 0)
        self.assertIn("seed --help", error)

    def test_new_dry_run_changes_nothing_and_skips_integrations(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp).resolve() / "result"
            with (
                patch("seed_cli.cli.run_git") as git,
                patch("seed_cli.cli.open_editor") as editor,
            ):
                status, out, _ = self.run_cli(
                    "new",
                    "project",
                    "--destination",
                    str(path),
                    "-t",
                    "fastapi",
                    "--dry-run",
                    "--git",
                    "--open",
                )
            self.assertEqual(status, 0)
            self.assertIn("README.md", out)
            self.assertFalse(path.exists())
            git.assert_not_called()
            editor.assert_not_called()

    def test_init_preserves_files_and_new_refuses_existing_destination(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp).resolve()
            existing = path / "README.md"
            existing.write_bytes(b"existing")
            self.assertEqual(self.run_cli("init", str(path), "-t", "node")[0], 0)
            self.assertEqual(existing.read_bytes(), b"existing")
            self.assertIn("scripts", json.loads((path / "package.json").read_text()))
            self.assertNotEqual(
                self.run_cli(
                    "new", "project", "--destination", str(path), "-t", "node"
                )[0],
                0,
            )

    def test_new_rejects_git_metadata_as_destination(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp).resolve() / ".git"
            self.assertNotEqual(
                self.run_cli(
                    "new", "project", "--destination", str(path), "-t", "node"
                )[0],
                0,
            )
            self.assertFalse(path.exists())

    def test_generate_every_template(self):
        with tempfile.TemporaryDirectory() as temp:
            for template in TEMPLATES:
                with self.subTest(template=template):
                    path = Path(temp).resolve() / template
                    status, _, err = self.run_cli(
                        "new", template, "--destination", str(path), "-t", template
                    )
                    self.assertEqual(status, 0, err)
                    self.assertNotIn(
                        "{{project_name}}", (path / "README.md").read_text()
                    )
                    self.assertTrue((path / ".gitignore").is_file())


class GitTests(unittest.TestCase):
    def test_refuses_unsupported_or_credential_bearing_clone_urls(self):
        with patch("seed_cli.integrations.run_git") as git:
            for url in (
                "file:///repo",
                "http://example.test/repo",
                "https://user@example.test/repo",
            ):
                with self.subTest(url=url), self.assertRaises(IntegrationError):
                    clone_repository(url, None)
        git.assert_not_called()

    def test_clone_uses_separate_arguments_and_leaves_scaffolding_to_init(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp).resolve() / "repo"
            with patch("seed_cli.integrations.run_git") as git:
                self.assertEqual(
                    clone_repository("https://example.test/org/repo.git", path), path
                )
            args = git.call_args.args[0]
            self.assertEqual(
                args[-4:],
                ["clone", "--", "https://example.test/org/repo.git", str(path)],
            )
