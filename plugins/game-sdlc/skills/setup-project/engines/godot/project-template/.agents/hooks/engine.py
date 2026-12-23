"""What the shared hooks need to know about Godot: generated and vendored paths, the commands that open its
window, and its script checks.

A tool that isn't installed is skipped with a warning, so a missing linter never stops the work.
"""

from __future__ import annotations

from importlib.util import find_spec
import os
from pathlib import Path
import re
import sys

from hook_common import command_word, executable_available, local_setting, run, shell_segments, warn

GENERATED_DIRS: tuple[str, ...] = (".godot", "build", "export", "captures")
_STARTERS = {"start-process", "saps", "start", "timeout", "time", "nohup", "env"}
_NO_WINDOW = {"--headless", "--version", "--help", "-h"}
_NOT_PROGRAMS = (".py", ".sh", ".ps1", ".md", ".txt", ".gd", ".json", ".zip", ".cfg", ".log")
_ASSIGNMENT = r"[A-Za-z_][A-Za-z0-9_]*="
# The ways a command reads Godot's path from .agents/local/godot, and a variable that holds it.
_LOOKED_UP = re.compile(r"\$?\(\s*(?:get-content|gc|cat|type)\b[^()]*godot[^()]*\)(?:\.trim\(\))?", re.I)
_HELD = re.compile(r"""(?:^|[;&|\n(]\s*|\bexport\s+)\$?(?:env:)?(\w+)\s*=\s*["']?(?:[^\s"';]*[/\\])?[\w.-]*godot[\w.-]*["']?\s*(?=$|[;&|\n])""", re.I)
_WINDOW_REASON = (
    "This opens the game's window on the owner's screen and takes their keyboard. Tests, imports and exports take"
    " --headless. What has to draw goes through `python tools/windowed_run.py godot ...` (or the exported game's path), which hides the window."
    " Add --show after windowed_run.py only when the owner asked to see or play it."
)
_GDTOOLKIT_MODULES = {"gdformat": "gdtoolkit.formatter", "gdlint": "gdtoolkit.linter"}


def protection_reason(path: str) -> str | None:
    if path == "addons" or path.startswith("addons/"):
        return "Third-party addons are vendored: update one by replacing its folder with a new release."
    if path == ".godot" or path.startswith(".godot/") or path.endswith(".import"):
        return "Godot writes its import files and cache itself."
    return None


def _is_exported_game(word: str, folder: Path) -> bool:
    """Exports have their data in a .pck beside them."""
    program = Path(word.replace("\\", "/"))
    return program.suffix.casefold() in {".exe", ".x86_64"} and (folder / program).with_suffix(".pck").is_file()


def command_reason(command: str, folder: Path) -> str | None:
    """Why this command mustn't run: Godot, or the exported game, opening a window where the owner is working."""
    command = _LOOKED_UP.sub("godot", command)
    for name in _HELD.findall(command):
        command = re.sub(rf"\$(?:env:)?\{{?{name}\b\}}?", "godot", command, flags=re.I)
    command = re.sub(r"@\(([^()]*)\)", r"\1", command)  # PowerShell's list of arguments

    def opens_game(word: str) -> bool:
        name = command_word(word)
        return _is_exported_game(word, folder) or ("godot" in name and not name.endswith(_NOT_PROGRAMS))

    for words in shell_segments(command):
        comment = next((index for index, word in enumerate(words) if word.startswith("#")), len(words))
        words = words[:comment]
        starter = ""
        while words and (re.match(_ASSIGNMENT, words[0]) or command_word(words[0]) in _STARTERS or (
            starter and re.fullmatch(r"-\S*|\d+[smhd]?", words[0])
        )):
            starter = command_word(words[0]) if command_word(words[0]) in _STARTERS else starter
            words = words[1:]
        if not words or not opens_game(words[0]):
            continue
        # What follows `--` goes to the game. Start-Process takes the arguments as one word or a list.
        options = [part for word in words[1:] for part in re.split(r"[\s,'\"=]+", word)]
        options = options[: options.index("--")] if "--" in options else options
        drawn_nowhere = any(pair == ("--display-driver", "headless") for pair in zip(options, options[1:]))
        if not drawn_nowhere and not _NO_WINDOW & set(options):
            return _WINDOW_REASON
    return None


def gdtoolkit_command(tool: str) -> list[str] | None:
    """`gdformat`/`gdlint` from PATH, else the same tool as `python -m gdtoolkit.…`.

    pip often installs gdtoolkit's scripts into a folder that isn't on PATH; the module still works
    through the interpreter running this hook.
    """
    if executable_available(tool):
        return [tool]
    module = _GDTOOLKIT_MODULES[tool]
    try:
        found = find_spec(module) is not None
    except (ImportError, ValueError):
        found = False
    return [sys.executable, "-m", module] if found else None


def godot_command(root: Path) -> str | None:
    """Godot from GODOT_BIN, then .agents/local/godot (written by setup, so no restart is needed),
    then `godot` on PATH."""
    for candidate in (os.environ.get("GODOT_BIN"), local_setting(root, "godot"), "godot"):
        if candidate and executable_available(candidate):
            return candidate
    return None


def _style_failures(paths: list[str], root: Path) -> list[str]:
    failures: list[str] = []
    for tool, options in (("gdformat", ["--check"]), ("gdlint", [])):
        command = gdtoolkit_command(tool)
        if command is None:
            warn(f"{tool} is unavailable; skipping it.")
            continue
        result = run([*command, *options, *paths], root)
        if result.returncode != 0:
            failures.append(f"{tool}:\n{(result.stdout + result.stderr).strip() or f'exited {result.returncode}'}")
    return failures


def _scripts(paths: list) -> list:
    return [path for path in paths if str(path).casefold().endswith(".gd")]


def check_files(paths: list[Path], root: Path) -> list[str]:
    scripts = _scripts(paths)
    if not scripts:
        return []
    failures = _style_failures([str(path) for path in scripts], root)
    godot = godot_command(root)
    if godot is None:
        warn("Godot is unavailable (GODOT_BIN, .agents/local/godot, PATH); skipping the parse check.")
        return failures
    for path in scripts:
        result = run([godot, "--headless", "--path", str(root), "--check-only", "--script", str(path)], root)
        if result.returncode != 0:
            failures.append(f"Godot parse check ({path.name}):\n{(result.stdout + result.stderr).strip()}")
    return failures


def check_staged(paths: list[str], root: Path) -> list[str]:
    scripts = [path for path in _scripts(paths) if not path.startswith("addons/")]
    return _style_failures(scripts, root) if scripts else []
