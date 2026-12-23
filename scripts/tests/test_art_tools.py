"""Tests for lock-the-look's art_tools.py, with a fake environment (no real ComfyUI, CLIs or keys)."""

from __future__ import annotations

import importlib.util
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

PACKAGE = Path(__file__).resolve().parents[2]
SCRIPT = PACKAGE / "plugins" / "amramos-game-skills" / "skills" / "lock-the-look" / "scripts" / "art_tools.py"

spec = importlib.util.spec_from_file_location("art_tools", SCRIPT)
art_tools = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(art_tools)


# Keeps the tests away from the real, private preference of whoever runs them.
NO_PREFERENCE = {"GAME_SDLC_TASTE": str(PACKAGE / "scripts" / "tests" / "no-such-folder")}


def nothing(_name):
    return None


def down(_url):
    return False


def up(_url):
    return True


class ArtToolsTests(unittest.TestCase):
    def test_an_empty_machine_reports_nothing_and_points_at_the_agents_own_tools(self) -> None:
        inv = art_tools.inventory(places={}, env={**NO_PREFERENCE}, which=nothing, ping=down)
        self.assertEqual(inv["comfyui"]["state"], "absent")
        self.assertEqual(inv["programs"], [])
        self.assertEqual(inv["keys"], [])
        self.assertIn("your own tool list", art_tools.render(inv))

    def test_a_running_server_counts_even_without_comfyui_root(self) -> None:
        inv = art_tools.inventory(places={}, env={**NO_PREFERENCE, "COMFYUI_URL": "http://host:9000/"}, which=nothing, ping=up)
        self.assertEqual(inv["comfyui"]["state"], "running")
        self.assertEqual(inv["comfyui"]["url"], "http://host:9000")

    def test_an_installed_but_stopped_comfyui_lists_its_missing_models(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            vae = Path(tmp) / "ComfyUI" / "models" / "vae"
            vae.mkdir(parents=True)
            (vae / "ae.safetensors").write_bytes(b"")
            inv = art_tools.inventory(places={}, env={**NO_PREFERENCE, "COMFYUI_ROOT": tmp}, which=nothing, ping=down)
        self.assertEqual(inv["comfyui"]["state"], "installed")
        self.assertEqual(len(inv["comfyui"]["missing_models"]), 2)
        self.assertNotIn("vae/ae.safetensors", inv["comfyui"]["missing_models"])

    def test_a_comfyui_root_without_the_comfyui_folder_is_absent(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            inv = art_tools.inventory(places={}, env={**NO_PREFERENCE, "COMFYUI_ROOT": tmp}, which=nothing, ping=down)
        self.assertEqual(inv["comfyui"]["state"], "absent")

    def test_programs_on_path_say_what_they_make_and_cost(self) -> None:
        found = art_tools.programs(which=lambda name: "/bin/" + name if name in {"codex", "blender"} else None, places={})
        self.assertEqual([(p["name"], p["cost"]) for p in found], [("Codex", art_tools._BY_SIGN_IN), ("Blender", "free")])

    def test_the_newest_blender_is_found_where_its_installer_puts_it(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            for version in ("3.6", "5.2", "5.10"):
                (Path(tmp) / f"Blender {version}").mkdir()
                (Path(tmp) / f"Blender {version}" / "blender.exe").write_bytes(b"")
            found = art_tools.programs(which=nothing, places={"Blender": [(Path(tmp), "Blender */blender.exe")]})
        self.assertEqual([p["name"] for p in found], ["Blender"])
        self.assertIn("Blender 5.10", found[0]["path"])

    def test_a_saved_preference_comes_first_and_a_missing_one_says_where_it_would_go(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            env = {"GAME_SDLC_TASTE": tmp}
            text = art_tools.render(art_tools.inventory(places={}, env=env, which=nothing, ping=down))
            self.assertIn("none yet", text.splitlines()[0])
            self.assertIn(Path(tmp).as_posix() + "/art-tools.md", text.splitlines()[0])
            (Path(tmp) / "art-tools.md").write_text("- **Pictures:** crayons\n", encoding="utf-8")
            text = art_tools.render(art_tools.inventory(places={}, env=env, which=nothing, ping=down))
        self.assertLess(text.index("crayons"), text.index("FOUND HERE"))

    def test_a_preference_that_cannot_be_read_is_never_taken_for_none(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "art-tools.md").write_bytes(b"\xff\xfe\x00broken")
            inv = art_tools.inventory(places={}, env={"GAME_SDLC_TASTE": tmp}, which=nothing, ping=down)
        self.assertEqual(inv["preference"]["state"], "unusable")
        self.assertIn("Save nothing there", art_tools.render(inv))

    def test_a_relative_folder_is_refused_so_nothing_lands_in_a_game(self) -> None:
        saved = art_tools.preference({"GAME_SDLC_TASTE": "."})
        self.assertEqual(saved["state"], "unusable")
        self.assertIn("full path", saved["error"])

    def test_no_home_folder_does_not_stop_the_rest(self) -> None:
        with mock.patch.object(art_tools.Path, "expanduser", side_effect=RuntimeError("no home")):
            self.assertEqual(art_tools.preference({})["state"], "unusable")

    def test_a_folder_named_like_the_program_is_not_the_program(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "Blender 5.2" / "blender.exe").mkdir(parents=True)
            self.assertEqual(art_tools.programs(nothing, {"Blender": [(Path(tmp), "Blender */blender.exe")]}), [])

    def test_a_preference_in_any_script_prints_on_an_old_windows_console(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "art-tools.md").write_text("絵", encoding="utf-8")
            env = {**os.environ, "GAME_SDLC_TASTE": tmp, "PYTHONIOENCODING": "cp1252", "COMFYUI_URL": "http://127.0.0.1:9"}
            run = subprocess.run([sys.executable, str(SCRIPT)], env=env, capture_output=True, timeout=60)
        self.assertEqual(run.returncode, 0, run.stderr.decode(errors="replace"))
        self.assertIn("絵", run.stdout.decode("utf-8"))

    def test_keys_are_reported_by_name_and_never_by_value(self) -> None:
        secret = "placeholder-value"
        inv = art_tools.inventory(places={}, env={**NO_PREFERENCE, "OPENAI_API_KEY": secret, "FAL_KEY": "  "}, which=nothing, ping=down)
        self.assertEqual([k["name"] for k in inv["keys"]], ["OPENAI_API_KEY"])
        self.assertNotIn(secret, art_tools.render(inv))
        self.assertNotIn(secret, repr(inv))


if __name__ == "__main__":
    unittest.main()
