"""Tests of Godot's part of the hooks (.agents/hooks/engine.py)."""

from __future__ import annotations

import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "hooks"))

import engine
import guard_bash


class GodotEngineTests(unittest.TestCase):
    def test_vendored_and_generated_paths_are_protected(self) -> None:
        for path in ("addons/gut/gut.gd", "addons", ".godot/editor/state", "assets/image.png.import"):
            with self.subTest(path=path):
                self.assertIsNotNone(engine.protection_reason(path))
        self.assertIsNone(engine.protection_reason("scenes/main.tscn"))

    def test_a_window_never_opens_on_the_owners_screen(self) -> None:
        for command in (
            "godot --path .",
            "godot -s res://tools/capture/capture.gd",
            "cd game && 'C:/Program Files/Godot_v4.7.1-stable_win64_console.exe' --path . --quit-after 60",
            "& $godot --path .",
            '"$(cat .agents/local/godot)" --path .',
            "GODOT_X=1 timeout 60 godot --path .",
            "Start-Process -FilePath godot -ArgumentList '--path','.'",
            'bash -c "godot --editor"',
            "& (Get-Content .agents/local/godot) --path .",
            "& (Get-Content .agents/local/godot -Raw).Trim() --path .",
            'Start-Process -FilePath (Get-Content .agents/local/godot) -ArgumentList "--path ."',
            'G="$(cat .agents/local/godot)"; "$G" --path .',
            "$g = Get-Content .agents/local/godot; & godot --path .",
            "$exe = 'C:/Tools/Godot_v4.exe'; & $exe --path .",
            "godot --path . -- --help",
            "godot --path . # forgot --headless",
        ):
            with self.subTest(command=command):
                self.assertIn("windowed_run.py", guard_bash.reason_for(command, Path(".")) or "")

    def test_hidden_and_windowless_runs_are_allowed(self) -> None:
        for command in (
            "godot --headless --import",
            "GODOT_X=1 godot --headless -s addons/gut/gut_cmdln.gd -gexit",
            "Start-Process godot -ArgumentList '--headless','--import'",
            "godot --version",
            "godot -h",
            "godot --display-driver headless --audio-driver Dummy",
            'Start-Process godot -ArgumentList @("--headless","--import")',
            'G="$(cat .agents/local/godot)"; "$G" --headless --import',
            "timeout 60 rg godot docs",
            "Start-Process python -ArgumentList 'tools/windowed_run.py','godot'",
            "python tools/windowed_run.py godot --path .",
            "timeout 60 python tools/windowed_run.py --show godot --path .",
            "cat .agents/local/godot",
            "cd ../godot-games && ls",
            "python tools/find_godot.py",
            "echo 'godot --path . opens a window'",
        ):
            with self.subTest(command=command):
                self.assertIsNone(guard_bash.reason_for(command, Path(".").resolve()))

    def test_the_exported_game_opens_a_window_too(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "build" / "windows").mkdir(parents=True)
            for name in ("tiny_farm.exe", "tiny_farm.pck", "setup.exe"):
                (root / "build" / "windows" / name).write_text("", encoding="utf-8")
            self.assertIsNotNone(engine.command_reason("./build/windows/tiny_farm.exe", root))
            self.assertIsNotNone(engine.command_reason("Start-Process build/windows/tiny_farm.exe", root))
            self.assertIsNone(engine.command_reason("./build/windows/setup.exe", root))
            self.assertIsNone(engine.command_reason("./build/windows/tiny_farm.exe --headless --quit-after 9", root))
            self.assertIsNone(engine.command_reason("python tools/windowed_run.py -- build/windows/tiny_farm.exe", root))

    @mock.patch.object(engine, "godot_command", return_value=None)
    @mock.patch.object(engine, "gdtoolkit_command", return_value=None)
    def test_missing_tools_never_stop_an_edit(self, _gdtoolkit: mock.Mock, _godot: mock.Mock) -> None:
        self.assertEqual(engine.check_files([Path("a.gd")], Path(".")), [])

    @mock.patch.object(engine, "run")
    @mock.patch.object(engine, "gdtoolkit_command", side_effect=lambda tool: [tool])
    def test_only_the_games_own_scripts_are_checked_before_a_commit(self, _tool: mock.Mock, run: mock.Mock) -> None:
        run.return_value = mock.Mock(returncode=1, stdout="too long", stderr="")
        self.assertEqual(engine.check_staged(["addons/gut/gut.gd", "docs/GDD.md"], Path(".")), [])
        self.assertEqual(len(engine.check_staged(["player.gd"], Path("."))), 2)

    def test_godot_comes_from_env_then_the_local_file(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ("local-godot", "env-godot"):
                (root / name).write_text("", encoding="utf-8")
            (root / ".agents" / "local").mkdir(parents=True)
            (root / ".agents" / "local" / "godot").write_text(str(root / "local-godot"), encoding="utf-8")
            with mock.patch.dict(os.environ, {"GODOT_BIN": ""}):
                self.assertEqual(engine.godot_command(root), str(root / "local-godot"))
            with mock.patch.dict(os.environ, {"GODOT_BIN": str(root / "env-godot")}):
                self.assertEqual(engine.godot_command(root), str(root / "env-godot"))

    @mock.patch.object(engine, "executable_available", return_value=False)
    def test_gdtoolkit_falls_back_to_the_python_module(self, _available: mock.Mock) -> None:
        with mock.patch.object(engine, "find_spec", return_value=object()):
            self.assertEqual(engine.gdtoolkit_command("gdlint"), [sys.executable, "-m", "gdtoolkit.linter"])
        with mock.patch.object(engine, "find_spec", return_value=None):
            self.assertIsNone(engine.gdtoolkit_command("gdformat"))


if __name__ == "__main__":
    unittest.main()
