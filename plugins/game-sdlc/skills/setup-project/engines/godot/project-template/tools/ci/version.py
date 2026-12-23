"""The game's version, as project.godot has it.

    python tools/ci/version.py          print it
    python tools/ci/version.py 1.2.0    write it, for the build that's about to be exported

Standard library only; run from the project root.
"""

from __future__ import annotations

from pathlib import Path
import re
import sys

LINE = re.compile(r'^config/version="([^"\r\n]+)"', flags=re.MULTILINE)


def main(arguments: list[str]) -> int:
    path = Path("project.godot")
    # Bytes, so the file keeps its own line endings.
    text = path.read_bytes().decode("utf-8")
    found = LINE.search(text)
    if not found:
        print("project.godot has no config/version: set it in Project > Project Settings > Config.", file=sys.stderr)
        return 1
    if not arguments:
        print(found.group(1))
        return 0
    version = arguments[0]
    if len(arguments) > 1 or not re.fullmatch(r"\d+\.\d+\.\d+", version):
        print(f"A version is three numbers, like 1.2.0. Got: {' '.join(arguments)}", file=sys.stderr)
        return 1
    path.write_bytes((text[: found.start(1)] + version + text[found.end(1) :]).encode("utf-8"))
    print(version)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
