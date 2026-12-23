"""After an edit: the engine's own checks on every file it touched. It can't undo the edit; it reports."""

from __future__ import annotations

import os
from pathlib import Path
import sys

sys.dont_write_bytecode = True

import engine
from hook_common import emit_posttool_block, payload_cwd, read_payload, relative_posix, repo_root, touched_path_strings


def touched_files(payload: dict, root: Path) -> list[Path]:
    """The files inside the repository that the edit touched and that still exist, each once."""
    found: dict[str, Path] = {}
    base = payload_cwd(payload, root)
    for raw_path in touched_path_strings(payload):
        relative = relative_posix(root, raw_path, base)
        if relative is None:
            continue
        path = (root / relative).resolve(strict=False)
        if path.is_file():
            found[os.path.normcase(str(path))] = path
    return [found[key] for key in sorted(found)]


def main() -> int:
    payload = read_payload()
    if payload is None:
        return 0
    root = repo_root(payload)
    if root is None:
        return 0
    failures = engine.check_files(touched_files(payload, root), root)
    if failures:
        emit_posttool_block("The edited files fail their checks. Fix before continuing.\n\n" + "\n\n".join(failures))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
