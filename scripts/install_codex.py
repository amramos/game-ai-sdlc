"""Copy this package's skills into Codex's user skill folder (~/.codex/skills by default).

Codex doesn't install Claude Code plugins, so this mirrors every plugins/*/skills/<name>/ folder into
<target>/<name>/, adds a generated banner after each SKILL.md's frontmatter, and drops a marker file so
later runs only ever update or remove folders this script created. A skill the package has retired
moves to <target>-retired/, with anything that was added to it.

    python scripts/install_codex.py            # install or update
    python scripts/install_codex.py --check    # exit 1 if anything is missing or stale
    python scripts/install_codex.py --remove   # remove what this script installed
    python scripts/install_codex.py --dry-run  # show what would change

Standard library only.
"""

from __future__ import annotations

import argparse
from pathlib import Path
import shutil
import sys

PACKAGE = Path(__file__).resolve().parents[1]
MARKER = ".installed-by-game-sdlc"
RETIRED = (
    "art-direction", "feature-planning", "feature-planning-core", "feature-planning-handsoff", "game-prototype",
    "gdd", "gdd-core", "gdd-handsoff", "godot-architecture", "godot-code-review", "godot-debug", "godot-feature-dev",
    "godot-plan", "godot-refactor", "godot-scene-inspector", "prototype", "setup-godot",
)
BANNER = "> Installed from the amramos-game-skills package (`{source}`); re-run `scripts/{script}` to update.\n\n"


def with_banner(text: str, source: str, script: str = "install_codex.py") -> str:
    text = text.replace("\r\n", "\n")
    if not text.startswith("---\n"):
        raise ValueError(f"{source}: SKILL.md must begin with YAML frontmatter")
    closing = text.find("\n---\n", 4)
    if closing < 0:
        raise ValueError(f"{source}: no closing frontmatter delimiter")
    cut = closing + len("\n---\n")
    return text[:cut] + "\n" + BANNER.format(source=source, script=script) + text[cut:].lstrip("\n")


def skill_sources() -> dict[str, Path]:
    sources: dict[str, Path] = {}
    for skill_md in sorted(PACKAGE.glob("plugins/*/skills/*/SKILL.md")):
        folder = skill_md.parent
        if folder.name in sources:
            raise ValueError(f"two skills named {folder.name}: {sources[folder.name]} and {folder}")
        sources[folder.name] = folder
    return sources


def expected_files(name: str, folder: Path, script: str = "install_codex.py") -> dict[Path, bytes]:
    files: dict[Path, bytes] = {}
    for path in sorted(p for p in folder.rglob("*") if p.is_file() and "__pycache__" not in p.parts):
        relative = path.relative_to(folder)
        if path.name == "SKILL.md" and len(relative.parts) == 1:
            source = path.relative_to(PACKAGE).as_posix()
            files[relative] = with_banner(path.read_text(encoding="utf-8"), source, script).encode("utf-8")
        else:
            files[relative] = path.read_bytes()
    files[Path(MARKER)] = f"{name}\n".encode("utf-8")
    return files


def retired(target: Path) -> list[Path]:
    """Folders this script installed for a skill the package has since dropped.

    Only names in RETIRED count, so a package with a plugin missing never looks like a mass retirement. The
    marker holds the skill's name, so a copy someone renamed isn't one of them either.
    """
    return [
        target / name for name in RETIRED
        if (target / name / MARKER).is_file() and not (target / name).is_symlink()
        and (target / name / MARKER).read_text(encoding="utf-8", errors="replace").strip() == name
    ]


def set_aside(folder: Path) -> Path:
    """Move a retired skill beside the skills folder, where no client loads it. Never deletes: its owner may
    have added files."""
    shelf = folder.parent.with_name(f"{folder.parent.name}-retired")
    shelf.mkdir(parents=True, exist_ok=True)
    destination, number = shelf / folder.name, 2
    while destination.exists():
        destination, number = shelf / f"{folder.name}-{number}", number + 1
    folder.rename(destination)
    return destination


def main(
    default_target: Path | None = None, script: str = "install_codex.py", description: str | None = __doc__
) -> int:
    parser = argparse.ArgumentParser(description=description, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--target", type=Path, default=default_target or Path.home() / ".codex" / "skills")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--remove", action="store_true")
    mode.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    sources = skill_sources()
    problems: list[str] = []
    for name, folder in sources.items():
        destination = args.target / name
        if destination.exists() and not (destination / MARKER).exists():
            problems.append(f"skip {name}: {destination} exists and wasn't installed by this script")
            continue
        if args.remove:
            if destination.exists():
                print(f"remove {destination}")
                if not args.dry_run:
                    shutil.rmtree(destination)
            continue
        wanted = expected_files(name, folder, script)
        stale = [rel for rel, data in wanted.items() if not (destination / rel).is_file() or (destination / rel).read_bytes() != data]
        extra = []
        if destination.exists():
            present = {p.relative_to(destination) for p in destination.rglob("*") if p.is_file()}
            extra = sorted(present - set(wanted))
        if not stale and not extra:
            continue
        if args.check:
            problems.append(f"out of date: {name} ({len(stale)} changed, {len(extra)} extra)")
            continue
        print(f"{'would update' if args.dry_run else 'update'} {name}")
        if args.dry_run:
            continue
        for rel in extra:
            (destination / rel).unlink()
        for rel, data in wanted.items():
            (destination / rel).parent.mkdir(parents=True, exist_ok=True)
            (destination / rel).write_bytes(data)

    for folder in retired(args.target):
        if args.check:
            problems.append(f"retired: {folder.name}")
        elif args.dry_run:
            print(f"would set aside {folder}")
        else:
            print(f"set aside {folder} -> {set_aside(folder)}")

    for line in problems:
        print(line)
    if args.check:
        if problems:
            return 1
        print(f"{len(sources)} skills in sync under {args.target}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
