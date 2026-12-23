"""What the shared hooks need to know about this game's engine. setup-project puts the engine's own
version here; this neutral one stands in where an engine has none yet, and checks nothing.
"""

from __future__ import annotations

from pathlib import Path

# Folders the engine or a build regenerates, so deleting them loses nothing.
GENERATED_DIRS: tuple[str, ...] = ("build", "export")


def protection_reason(path: str) -> str | None:
    """Why this path (lower case, from the repository root) must not be edited by hand, if it mustn't."""
    return None


def command_reason(command: str, folder: Path) -> str | None:
    """Why this command mustn't run, such as opening the engine's window on the owner's screen."""
    return None


def check_files(paths: list[Path], root: Path) -> list[str]:
    """What is wrong with files just edited."""
    return []


def check_staged(paths: list[str], root: Path) -> list[str]:
    """What is wrong with files about to be committed."""
    return []
