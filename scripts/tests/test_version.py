"""Unit tests for the Godot project's tools/ci/version.py: python -m unittest discover -s scripts/tests"""

from __future__ import annotations

from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

GODOT = Path(__file__).resolve().parents[2] / "plugins/amramos-game-skills/skills/setup-project/engines/godot/project-template"
SCRIPT = GODOT / "tools" / "ci" / "version.py"
PROJECT = b'config_version=5\r\n\r\n[application]\r\n\r\nconfig/name="Kite Post"\r\nconfig/version="0.1.0"\r\n'


class VersionTests(unittest.TestCase):
    def setUp(self) -> None:
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.project = Path(work.name) / "project.godot"
        self.project.write_bytes(PROJECT)

    def run_script(self, *arguments: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(SCRIPT), *arguments], cwd=self.project.parent, capture_output=True, text=True
        )

    def test_prints_the_version_and_changes_nothing(self) -> None:
        result = self.run_script()
        self.assertEqual((result.returncode, result.stdout.strip()), (0, "0.1.0"))
        self.assertEqual(self.project.read_bytes(), PROJECT)

    def test_writes_only_the_version(self) -> None:
        result = self.run_script("1.20.3")
        self.assertEqual((result.returncode, result.stdout.strip()), (0, "1.20.3"))
        self.assertEqual(self.project.read_bytes(), PROJECT.replace(b"0.1.0", b"1.20.3"))

    def test_refuses_what_is_not_a_version(self) -> None:
        for wrong in ("1.2", "ampire", "1.2.3-beta", ""):
            with self.subTest(wrong):
                self.assertEqual(self.run_script(wrong).returncode, 1)
        self.assertEqual(self.project.read_bytes(), PROJECT)

    def test_says_so_when_the_project_has_no_version(self) -> None:
        for project in (PROJECT.replace(b"config/version", b"config/other"), PROJECT.replace(b"0.1.0", b"")):
            for arguments in ((), ("1.0.0",)):
                with self.subTest(project=project, arguments=arguments):
                    self.project.write_bytes(project)
                    result = self.run_script(*arguments)
                    self.assertEqual(result.returncode, 1)
                    self.assertIn("config/version", result.stderr)

    def test_new_projects_have_a_version(self) -> None:
        self.assertIn('\nconfig/version="', (GODOT / "project.godot").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
