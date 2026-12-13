import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from seed_cli.generation import (
    GenerationError,
    apply_plan,
    plan_project,
    validate_project_name,
)


class GenerationTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.workspace = Path(scratch.name).resolve()
        self.root = self.workspace / "sample"
        self.template = SimpleNamespace(
            directories=("data/raw",),
            files={
                "README.md": "# {{project_name}}\n",
                "src/main.py": 'print("ready")\n',
            },
        )

    def test_plan_makes_no_changes_and_apply_builds_project(self):
        plan = plan_project(self.root, self.template, "sample", new=True)
        self.assertFalse(self.root.exists())
        self.assertIn(self.root / "src", plan.create_dirs)
        apply_plan(plan)
        self.assertTrue((self.root / "data/raw").is_dir())
        self.assertEqual(
            (self.root / "README.md").read_text(encoding="utf-8"), "# sample\n"
        )
        self.assertTrue((self.root / "src/main.py").is_file())

    def test_init_preserves_existing_file_and_mtime(self):
        self.root.mkdir()
        readme = self.root / "README.md"
        readme.write_text("Keep me", encoding="utf-8")
        original_mtime = readme.stat().st_mtime_ns
        plan = plan_project(self.root, self.template, "sample", new=False)
        self.assertEqual(plan.skipped, (readme,))
        apply_plan(plan)
        apply_plan(plan_project(self.root, self.template, "sample", new=False))
        self.assertEqual(readme.read_text(encoding="utf-8"), "Keep me")
        self.assertEqual(readme.stat().st_mtime_ns, original_mtime)

    def test_new_requires_absent_destination_and_existing_parent(self):
        self.root.mkdir()
        for destination in (self.root, self.workspace / "unknown" / "sample"):
            with (
                self.subTest(destination=destination),
                self.assertRaises(GenerationError),
            ):
                plan_project(destination, self.template, "sample", new=True)

    def test_directory_conflict_is_found_before_writes(self):
        self.root.mkdir()
        (self.root / "src").write_text("Keep me", encoding="utf-8")
        with self.assertRaises(GenerationError):
            plan_project(self.root, self.template, "sample", new=False)
        self.assertFalse((self.root / "data").exists())

    def test_directory_link_and_junction_are_rejected(self):
        self.root.mkdir()
        external = self.workspace / "external"
        external.mkdir()
        alias = self.root / "src"
        if os.name == "nt":
            result = subprocess.run(
                ["cmd.exe", "/d", "/c", "mklink", "/J", str(alias), str(external)],
                capture_output=True,
                check=False,
            )
            if result.returncode:
                self.skipTest("Unable to create a test junction")
            self.addCleanup(alias.rmdir)
        else:
            alias.symlink_to(external, target_is_directory=True)
        with self.assertRaises(GenerationError):
            plan_project(self.root, self.template, "sample", new=False)
        with self.assertRaises(GenerationError):
            plan_project(alias, self.template, "src", new=False)
        self.assertEqual(list(external.iterdir()), [])

    def test_rejects_nonportable_and_traversing_names(self):
        for name in (
            "",
            ".",
            "..",
            "a/b",
            r"a\b",
            "C:foo",
            "a.",
            "NUL.txt",
            "COM¹",
            "a\n",
        ):
            with self.subTest(name=name), self.assertRaises(GenerationError):
                validate_project_name(name)

    def test_invalid_template_path_is_rejected(self):
        for filename in ("../escape", "/absolute", "data/../escape", r"..\escape"):
            with self.subTest(filename=filename), self.assertRaises(GenerationError):
                template = SimpleNamespace(directories=(), files={filename: ""})
                plan_project(self.root, template, "sample", new=True)
        self.assertFalse(self.root.exists())

    def test_template_cannot_use_case_aliases(self):
        template = SimpleNamespace(directories=("SRC",), files={"src/main.py": ""})
        with self.assertRaises(GenerationError):
            plan_project(self.root, template, "sample", new=True)

    def test_appearing_file_is_preserved_and_failed_run_rolls_back(self):
        self.root.mkdir()
        plan = plan_project(self.root, self.template, "sample", new=False)
        readme = self.root / "README.md"
        readme.write_text("Created by someone else", encoding="utf-8")
        with self.assertRaises(GenerationError):
            apply_plan(plan)
        self.assertEqual(readme.read_text(encoding="utf-8"), "Created by someone else")
        self.assertFalse((self.root / "data").exists())

    def test_failed_write_rolls_back_already_created_files(self):
        plan = plan_project(self.root, self.template, "sample", new=True)
        actual_open = Path.open

        def fail_for_main(path, *args, **kwargs):
            if path.name == "main.py":
                raise OSError("test I/O failure")
            return actual_open(path, *args, **kwargs)

        with (
            patch.object(Path, "open", fail_for_main),
            self.assertRaises(GenerationError),
        ):
            apply_plan(plan)
        self.assertFalse(self.root.exists())
