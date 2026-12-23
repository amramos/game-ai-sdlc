"""Unit tests for the package's own scripts: python -m unittest discover -s scripts/tests"""

from __future__ import annotations

import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
import zipfile

PACKAGE = Path(__file__).resolve().parents[2]
SETUP = PACKAGE / "plugins" / "amramos-game-skills" / "skills" / "setup-project"
GODOT = SETUP / "engines" / "godot"


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


export_all = load("export_all", GODOT / "project-template" / "tools" / "ci" / "export_all.py")
find_installed = load("find_installed", GODOT / "find_installed.py")
install_codex = load("install_codex", PACKAGE / "scripts" / "install_codex.py")

PRESETS = """[preset.0]

name="Windows Desktop"
platform="Windows Desktop"
runnable=true
export_path=""

[preset.0.options]

custom_template/debug=""

[preset.1]

name="My Web Build"
platform="Web"
runnable=true

[preset.1.options]

html/export_icon=true
"""


class ExportAllTests(unittest.TestCase):
    def test_reads_every_preset_name_and_platform_in_order(self) -> None:
        self.assertEqual(
            export_all.presets(PRESETS),
            [("Windows Desktop", "Windows Desktop", False), ("My Web Build", "Web", False)],
        )

    def test_a_test_only_preset_is_known_by_its_name_or_its_path(self) -> None:
        for name, path in (("Linux (test only)", "build/linux/game"), ("Linux CI", "build/test-only/linux/game")):
            config = f'[preset.0]\n\nname="{name}"\nplatform="Linux"\nexport_path="{path}"\n'
            self.assertEqual(export_all.presets(config), [(name, "Linux", True)])

    def test_slug_comes_from_the_project_name(self) -> None:
        self.assertEqual(export_all.project_slug('config/name="The Lost Fleet!"\n'), "the_lost_fleet")
        self.assertEqual(export_all.project_slug("no name here\n"), "game")

    def _build(self, folder: str, contents: bytes) -> Path:
        (Path(folder) / "game.pck").write_bytes(contents)
        return Path(folder)

    def test_a_build_with_the_dev_mode_in_it_is_refused(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            build = self._build(folder, b"..scenes/main.tscn.remap..tools/dev_mode/dev_mode.gdc..")
            self.assertIn("the dev mode is in game.pck", export_all.dev_mode_problem(build) or "")

    def test_a_clean_build_passes_and_an_unreadable_one_does_not(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            self.assertIsNone(export_all.dev_mode_problem(self._build(folder, b"..scenes/main.tscn.remap..scenes/main..")))
            engine_only = b"..project.binary..uid_cache.bin.."
            self.assertIn("couldn't read", export_all.dev_mode_problem(self._build(folder, engine_only)) or "")
            self.assertIn("couldn't read", export_all.dev_mode_problem(self._build(folder, b"scrambled")) or "")

    def test_a_loose_dev_mode_file_is_found_by_its_name(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            build = self._build(folder, b"..scenes/main.tscn.remap..")
            (build / "tools" / "dev_mode").mkdir(parents=True)
            (build / "tools" / "dev_mode" / "dev_mode.gd").write_bytes(b"extends Node")
            self.assertIn("the dev mode is in", export_all.dev_mode_problem(build) or "")

    def test_a_zipped_build_is_searched_too(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            with zipfile.ZipFile(Path(folder) / "game.zip", "w", zipfile.ZIP_DEFLATED) as archive:
                archive.writestr("Game.app/game.pck", b"scenes/main.tscn.remap tools/dev_mode/panel.gdc")
            self.assertIn("the dev mode is in", export_all.dev_mode_problem(Path(folder)) or "")


class FindInstalledTests(unittest.TestCase):
    """Setup reuses what the owner has, so finding it matters more than installing it."""

    def _project(self, parent: Path, name: str, gut: str | None = None, godot: str | None = None) -> None:
        folder = parent / name
        folder.mkdir(parents=True)
        (folder / "project.godot").write_text("", encoding="utf-8")
        if gut:
            (folder / "addons" / "gut").mkdir(parents=True)
            (folder / "addons" / "gut" / "plugin.cfg").write_text(f'[plugin]\nversion="{gut}"\n', encoding="utf-8")
        if godot:
            (folder / ".agents" / "local").mkdir(parents=True)
            (folder / ".agents" / "local" / "godot").write_text(godot + "\n", encoding="utf-8")

    def test_the_newest_gut_near_the_new_folder_comes_first(self) -> None:
        with tempfile.TemporaryDirectory() as work:
            games = Path(work).resolve() / "games"
            for name, version in (("chess", "9.6.1"), ("racer", "9.10.0"), ("empty", None), (".old", "9.11.0")):
                self._project(games, name, gut=version)
            folders = find_installed.projects(Path(work).resolve() / "elsewhere" / "deeper", games / "not-made-yet")
            self.assertEqual([path.name for path in folders], ["chess", "empty", "racer"])
            self.assertEqual([version for version, _path in find_installed.gut_copies(folders)], ["9.10.0", "9.6.1"])

    def test_the_godot_another_project_uses_is_found(self) -> None:
        with tempfile.TemporaryDirectory() as work:
            games = Path(work).resolve()
            engine = games / "engine" / ("Godot.exe" if os.name == "nt" else "Godot")
            engine.parent.mkdir()
            engine.write_text("", encoding="utf-8")
            engine.chmod(0o755)
            self._project(games, "chess", godot=engine.as_posix())
            with mock.patch.dict(os.environ, {"GODOT_BIN": ""}), mock.patch.object(find_installed, "USUAL_PLACES", []):
                self.assertIn(engine, find_installed.godots(find_installed.projects(games)))

    def test_only_godot_s_own_names_are_started(self) -> None:
        for name in ("Godot_v4.7.1-stable_win64_console.exe", "godot", "Godot.exe", "godot4", "godot.windows.opt.tools.64.exe"):
            self.assertIsNotNone(find_installed.GODOT_NAME.fullmatch(name), name)
        for name in ("GodotCrack.exe", "godot-course-setup.exe", "GodotSteamInstaller.exe"):
            self.assertIsNone(find_installed.GODOT_NAME.fullmatch(name), name)

    def test_versions_are_read_and_anything_else_is_not_godot(self) -> None:
        for output, expected in (
            ("4.7.1.stable.official.a13da4feb", ("4.7.1", "stable", False)),
            ("4.6.stable.mono.official.89cea1439", ("4.6", "stable", True)),
            ("some other program 1.2", None),
        ):
            with mock.patch.object(find_installed.subprocess, "run", return_value=mock.Mock(stdout=output)):
                self.assertEqual(find_installed.godot_version(Path("x")), expected, output)


class InstallCodexTests(unittest.TestCase):
    def test_banner_goes_after_the_frontmatter(self) -> None:
        text = install_codex.with_banner("---\nname: x\n---\n\n# Title\n", "plugins/p/skills/x/SKILL.md")
        self.assertTrue(text.startswith("---\nname: x\n---\n\n> Installed from the amramos-game-skills package"))
        self.assertTrue(text.endswith("# Title\n"))

    def test_every_skill_name_is_unique_across_plugins(self) -> None:
        names = list(install_codex.skill_sources())
        self.assertEqual(len(names), len(set(names)))
        self.assertIn("design-and-scope", names)
        self.assertIn("setup-project", names)

    def test_install_check_and_remove_round_trip(self) -> None:
        script = PACKAGE / "scripts" / "install_codex.py"
        with tempfile.TemporaryDirectory() as target:
            run = lambda *extra: subprocess.run(  # noqa: E731
                [sys.executable, str(script), "--target", target, *extra], capture_output=True, text=True
            )
            self.assertEqual(run("--check").returncode, 1)
            self.assertEqual(run().returncode, 0)
            self.assertEqual(run("--check").returncode, 0)
            foreign = Path(target) / "someone-elses-skill"
            foreign.mkdir()
            self.assertEqual(run("--remove").returncode, 0)
            self.assertEqual(sorted(p.name for p in Path(target).iterdir()), ["someone-elses-skill"])

    def test_a_retired_skill_is_set_aside_with_what_was_added_to_it(self) -> None:
        script = PACKAGE / "scripts" / "install_codex.py"
        with tempfile.TemporaryDirectory() as parent:
            target = Path(parent) / "skills"
            shelf = Path(parent) / "skills-retired"
            run = lambda *extra: subprocess.run(  # noqa: E731
                [sys.executable, str(script), "--target", str(target), *extra], capture_output=True, text=True
            )
            self.assertEqual(run().returncode, 0)
            # name -> marker: retired; a renamed copy; not ours; ours, from a plugin missing here
            for name, marker in (("gdd", "gdd"), ("my-gdd", "gdd"), ("prototype", None), ("elsewhere", "elsewhere")):
                (target / name).mkdir()
                (target / name / "mine.md").write_text("my notes", encoding="utf-8")
                if marker:
                    (target / name / install_codex.MARKER).write_text(f"{marker}\n", encoding="utf-8")
            check = run("--check")
            self.assertEqual(check.returncode, 1)
            self.assertIn("retired: gdd", check.stdout)
            self.assertIn("would set aside", run("--dry-run").stdout)
            self.assertTrue((target / "gdd").exists())
            self.assertEqual(run().returncode, 0)
            self.assertFalse((target / "gdd").exists())
            self.assertEqual((shelf / "gdd" / "mine.md").read_text(encoding="utf-8"), "my notes")
            self.assertEqual([p.name for p in shelf.iterdir()], ["gdd"])
            for kept in ("my-gdd", "prototype", "elsewhere"):
                self.assertTrue((target / kept / "mine.md").exists(), kept)
            self.assertEqual(run("--check").returncode, 0)
            (target / "gdd").mkdir()
            (target / "gdd" / install_codex.MARKER).write_text("gdd\n", encoding="utf-8")
            self.assertEqual(run().returncode, 0)
            self.assertEqual((shelf / "gdd" / "mine.md").read_text(encoding="utf-8"), "my notes")
            self.assertTrue((shelf / "gdd-2").exists())

    def test_no_current_skill_is_listed_as_retired(self) -> None:
        self.assertEqual(set(install_codex.RETIRED) & set(install_codex.skill_sources()), set())


class InstallAntigravityTests(unittest.TestCase):
    def test_install_check_and_remove_round_trip_names_its_own_script(self) -> None:
        script = PACKAGE / "scripts" / "install_antigravity.py"
        with tempfile.TemporaryDirectory() as target:
            run = lambda *extra: subprocess.run(  # noqa: E731
                [sys.executable, str(script), "--target", target, *extra], capture_output=True, text=True
            )
            self.assertEqual(run("--check").returncode, 1)
            self.assertEqual(run().returncode, 0)
            self.assertEqual(run("--check").returncode, 0)
            text = (Path(target) / "design-and-scope" / "SKILL.md").read_text(encoding="utf-8")
            self.assertIn("scripts/install_antigravity.py", text)
            self.assertNotIn("install_codex.py", text)
            self.assertEqual(run("--remove").returncode, 0)
            self.assertEqual(list(Path(target).iterdir()), [])


class InstantiateTests(unittest.TestCase):
    def test_refuses_to_write_when_a_value_is_missing(self) -> None:
        with tempfile.TemporaryDirectory() as work:
            values = Path(work) / "values.json"
            values.write_text(json.dumps({"GAME_TITLE": "Only this"}), encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(SETUP / "scripts" / "instantiate.py"), "--target", str(Path(work) / "out"),
                 "--values", str(values), "--engine", "godot"],
                capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 2)
            self.assertIn("Missing values for", result.stdout)
            self.assertFalse((Path(work) / "out").exists())


if __name__ == "__main__":
    unittest.main()
