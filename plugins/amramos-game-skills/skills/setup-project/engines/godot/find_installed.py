"""What this machine already has for a Godot project, so setup reuses it instead of installing it again.

    python find_installed.py --near <folder> [<folder> ...]

Lists every Godot found (GODOT_BIN, PATH, the path other projects near those folders use, and the usual
places), whether its export templates are installed, every copy of GUT in those projects, and gdtoolkit.
Reads only. Standard library only.
"""

from __future__ import annotations

import argparse
from importlib.util import find_spec
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

HOME = Path.home()
LOCAL = Path(os.environ.get("LOCALAPPDATA") or HOME / "AppData" / "Local")
PROGRAMS = Path(os.environ.get("ProgramFiles") or "C:/Program Files")
# (folder, how it might be laid out below it)
USUAL_PLACES: list[tuple[Path, tuple[str, ...]]] = [
    (HOME / "Downloads", ("Godot*", "Godot*/Godot*", "godot*/*/Godot*")),
    (HOME / "Desktop", ("Godot*", "Godot*/Godot*")),
    (HOME / "Applications", ("Godot*.app/Contents/MacOS/Godot",)),
    (HOME / "tools", ("Godot*", "[Gg]odot*/Godot*")),
    (HOME / "scoop" / "apps", ("godot*/current/[Gg]odot*",)),
    (HOME / ".local" / "bin", ("[Gg]odot*",)),
    (LOCAL / "Microsoft" / "WinGet" / "Packages", ("GodotEngine*/Godot*",)),
    (LOCAL / "Programs", ("[Gg]odot*/Godot*",)),
    (PROGRAMS, ("[Gg]odot*/Godot*",)),
    (Path("C:/Godot"), ("Godot*", "*/Godot*")),
    (Path("C:/tools"), ("[Gg]odot*/Godot*",)),
    (Path("C:/Program Files (x86)/Steam/steamapps/common/Godot Engine"), ("godot*",)),
    (Path("/Applications"), ("Godot*.app/Contents/MacOS/Godot",)),
    (Path("/usr/local/bin"), ("[Gg]odot*",)),
    (Path("/opt"), ("[Gg]odot*/[Gg]odot*",)),
]
VERSION = re.compile(r"^(\d+(?:\.\d+)+)\.([a-z]+\d*)(\.mono)?", re.MULTILINE)


def projects(*near: Path) -> list[Path]:
    """The Godot projects beside and just below each folder. Hidden folders hold leftovers, not games."""
    found: dict[str, Path] = {}
    for parent in [folder for place in near for folder in (place, place.parent)]:
        for pattern in ("*", "*/*"):
            try:
                folders = [
                    path
                    for path in parent.glob(pattern)
                    if (path / "project.godot").is_file()
                    and not any(part.startswith(".") for part in path.relative_to(parent).parts)
                ]
            except OSError:
                continue
            found.update({os.path.normcase(str(path)): path for path in folders})
    return [found[key] for key in sorted(found)]


# The names Godot's own downloads, Steam and package managers give it. Nothing else is started.
GODOT_NAME = re.compile(
    r"godot(?:[34]|_v\d[\w.\-]*|\.(?:windows|linuxbsd|macos|x11)[\w.]*)?(?:_console)?(?:\.exe|\.x86_64|\.64)?", re.IGNORECASE
)


def runnable(path: Path) -> bool:
    if not GODOT_NAME.fullmatch(path.name) or not path.is_file() or path.suffix.casefold() not in ({".exe"} if os.name == "nt" else {"", ".x86_64", ".64"}):
        return False
    return os.name == "nt" or os.access(path, os.X_OK)


def with_console(path: Path) -> Path:
    """On Windows the *_console.exe beside the editor is the one that prints to a terminal."""
    beside = path.with_name(f"{path.stem}_console.exe")
    return beside if beside.is_file() else path


def godots(folders: list[Path]) -> list[Path]:
    candidates = [os.environ.get("GODOT_BIN") or "", shutil.which("godot") or "", shutil.which("godot4") or ""]
    for folder in folders:
        setting = folder / ".agents" / "local" / "godot"
        if setting.is_file():
            candidates.append(setting.read_text(encoding="utf-8", errors="replace").strip())
    paths = [Path(shutil.which(value) or value) for value in candidates if value]
    for place, patterns in USUAL_PLACES:
        for pattern in patterns:
            try:
                paths += sorted(place.glob(pattern))
            except OSError:
                continue
    unique: dict[str, Path] = {}
    for path in paths:
        if runnable(path):
            path = with_console(path)
            unique.setdefault(os.path.normcase(str(path.resolve())), path)
    return list(unique.values())


def godot_version(path: Path) -> tuple[str, str, bool] | None:
    """(4.7.1, stable, is it the C# build), or None when it doesn't answer like Godot."""
    try:
        result = subprocess.run([str(path), "--version"], capture_output=True, text=True, timeout=30, errors="replace")
    except (OSError, subprocess.TimeoutExpired):
        return None
    match = VERSION.search(result.stdout)
    return (match.group(1), match.group(2), bool(match.group(3))) if match else None


def templates_folder(editor: Path) -> Path:
    if any((editor.parent / name).exists() for name in ("._sc_", "_sc_")):  # a self-contained Godot
        return editor.parent / "editor_data" / "export_templates"
    if os.name == "nt":
        return Path(os.environ.get("APPDATA") or HOME / "AppData" / "Roaming") / "Godot" / "export_templates"
    if sys.platform == "darwin":
        return HOME / "Library" / "Application Support" / "Godot" / "export_templates"
    return Path(os.environ.get("XDG_DATA_HOME") or HOME / ".local" / "share") / "godot" / "export_templates"


def number(version: str) -> tuple[int, ...]:
    return tuple(int(part) for part in re.findall(r"\d+", version))


def gut_copies(folders: list[Path]) -> list[tuple[str, Path]]:
    """Copies of GUT, newest first. A copy with local changes is left out."""
    copies = []
    for folder in folders:
        config = folder / "addons" / "gut" / "plugin.cfg"
        if not config.is_file():
            continue
        version = re.search(r'^version="([^"]+)"', config.read_text(encoding="utf-8", errors="replace"), re.MULTILINE)
        try:
            changes = subprocess.run(
                ["git", "-c", "safe.directory=*", "status", "--porcelain", "--", "addons/gut"],
                cwd=folder, capture_output=True, text=True, timeout=30,
            ).stdout
        except (OSError, subprocess.TimeoutExpired):
            changes = ""
        if version and not changes.strip():
            copies.append((version.group(1), config.parent))
    return sorted(copies, key=lambda copy: number(copy[0]), reverse=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--near", type=Path, nargs="+", default=[Path.cwd()], help="where the owner's projects are")
    near = [folder.expanduser().resolve() for folder in parser.parse_args().near]

    folders = projects(*near)
    print(f"Godot projects near {', '.join(folder.as_posix() for folder in near)}: {len(folders)}")
    if not folders:
        print("  Is that where the owner keeps their games? If not, run this again with --near that folder.")
    found = [(version, path) for path in godots(folders) if (version := godot_version(path))]
    found.sort(key=lambda item: (item[0][1] == "stable", number(item[0][0]), not item[0][2]), reverse=True)
    for (version, status, mono), path in found:
        folder = templates_folder(path) / f"{version}.{status}{'.mono' if mono else ''}"
        templates = "export templates installed" if (folder / "version.txt").is_file() else f"NO export templates in {folder}"
        print(f"Godot {version} {status}{' (C# build)' if mono else ''}: {path.as_posix()} ({templates})")
    if not found:
        print("Godot: none found")
    copies = gut_copies(folders)
    for version in dict.fromkeys(version for version, _path in copies):
        path = next(path for other, path in copies if other == version)
        print(f"GUT {version}: {path.as_posix()} ({sum(other == version for other, _path in copies)} project(s) have it)")
    if not copies:
        print("GUT: no copy found")
    toolkit = find_spec("gdtoolkit") is not None or bool(shutil.which("gdformat"))
    print(f"gdtoolkit: {'installed' if toolkit else 'not found'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
