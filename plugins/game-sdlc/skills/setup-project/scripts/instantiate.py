"""Copy the project template into a folder: the part every game shares, then its engine's.

    python instantiate.py --target <folder> --values values.json [--engine godot] [--force]

An engine is a folder in engines/. Its project-template/ goes over the shared one, and each file in its
fragments/ fills one {{ENGINE_...}} placeholder (rules.md fills {{ENGINE_RULES}}). Without --engine, only
the shared part is copied, and values.json supplies those too.

values.json maps the other {{PLACEHOLDERS}} (without braces) to text. A placeholder without a value stops
the script before it writes anything. Files that already exist are kept, and listed, unless --force is
given. Standard library only.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys

SKILL = Path(__file__).resolve().parents[1]
ENGINES = SKILL / "engines"
PLACEHOLDER = re.compile(r"\{\{([A-Z0-9_]+)\}\}")
TEXT_SUFFIXES = {".md", ".gd", ".tscn", ".tres", ".godot", ".json", ".toml", ".yml", ".yaml", ".py", ".sh", ".cfg", ""}


def template_files(engine: str | None) -> dict[Path, Path]:
    """Every file to write, by its path in the project. The engine's files win over the shared ones."""
    files: dict[Path, Path] = {}
    for folder in (SKILL, *([ENGINES / engine] if engine else [])):
        template = folder / "project-template"
        for path in sorted(template.rglob("*")):
            if path.is_file() and "__pycache__" not in path.parts and path.suffix != ".pyc":
                files[path.relative_to(template)] = path
    return files


def fragments(engine: str | None) -> dict[str, str]:
    if engine is None:
        return {}
    return {
        f"ENGINE_{path.stem.upper()}": path.read_text(encoding="utf-8").rstrip("\n")
        for path in sorted((ENGINES / engine / "fragments").iterdir())
    }


# Files where a value lands inside a "quoted string".
QUOTED_SUFFIXES = {".godot", ".tscn", ".tres", ".cfg", ".json", ".toml"}


def fill(text: str, values: dict[str, str], path: Path) -> str:
    quoted = path.suffix in QUOTED_SUFFIXES

    def value(match: re.Match[str]) -> str:
        found = values[match.group(1)]
        return found.replace("\\", "\\\\").replace('"', '\\"') if quoted else found

    return PLACEHOLDER.sub(value, text)


def is_text(path: Path) -> bool:
    return path.suffix in TEXT_SUFFIXES or path.name.startswith(".")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--target", required=True, type=Path)
    parser.add_argument("--values", required=True, type=Path)
    parser.add_argument("--engine", choices=sorted(path.name for path in ENGINES.iterdir() if path.is_dir()))
    parser.add_argument("--force", action="store_true", help="overwrite files that already exist")
    args = parser.parse_args()

    values: dict[str, str] = json.loads(args.values.read_text(encoding="utf-8"))
    files = template_files(args.engine)
    parts = fragments(args.engine)
    texts = {
        relative: PLACEHOLDER.sub(lambda match: parts.get(match.group(1), match.group(0)), source.read_text(encoding="utf-8"))
        for relative, source in files.items()
        if is_text(source)
    }
    missing = sorted({name for text in texts.values() for name in PLACEHOLDER.findall(text)} - set(values))
    if missing:
        print("Missing values for: " + ", ".join(missing))
        return 2

    written: list[str] = []
    skipped: list[str] = []
    for relative, source in sorted(files.items()):
        target = args.target / relative
        if target.exists() and not args.force:
            skipped.append(relative.as_posix())
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        if relative in texts:
            text = fill(texts[relative], values, relative)
            target.write_text(text, encoding="utf-8", newline="\n")
        else:
            target.write_bytes(source.read_bytes())
        written.append(relative.as_posix())

    print(f"written: {len(written)}")
    for name in skipped:
        print(f"skipped (exists): {name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
