"""Create a project from setup-project's template in a temporary folder and run its own checks.

    python scripts/test_template.py [--keep]

Proves that the template fills every placeholder, for Godot and with no engine at all; that its hooks'
tests pass in a fresh project; that its Codex skill copies are in sync; that what every session loads
stays short; and that its windowed-run lock holds a second run back. Godot itself isn't needed (GUT is installed by the setup skill, not shipped in the template).
Standard library only.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import time

PACKAGE = Path(__file__).resolve().parents[1]
SETUP = PACKAGE / "plugins" / "amramos-game-skills" / "skills" / "setup-project"
# What AGENTS.md, CLAUDE.md and the status page may come to on the first day, in words.
LOADED_EVERY_SESSION = 900
# Same shape instantiate.py fills; GitHub Actions expressions (${{ ... }}) are not placeholders.
PLACEHOLDER = re.compile(r"\{\{[A-Z0-9_]+\}\}")

SAMPLE_VALUES = {
    "GAME_TITLE": "The \"Sample Game",
    "PITCH": "A sample game used to test the setup template.",
    "PILLARS": (
        "1. **Every turn costs something.** Each action spends a resource the player needs later.\n"
        "2. **The sea remembers.** What the player leaves behind comes back.\n"
        "3. **Read at a glance.** The board shows its state without opening anything."
    ),
    "PLATFORMS": "desktop (Windows, Linux, macOS) and web, through itch.io",
    "INPUT_RULE": "mouse and keyboard.",
    "GODOT_VERSION": "4.5.1",
    "GODOT_FEATURE": "4.5",
    "RENDERER_FEATURE": "GL Compatibility",
    "RENDERING_METHOD": "gl_compatibility",
    "DATE": "2026-10-20",
    "NEXT_STEP": "lock-the-look, then plan-and-agree for the core loop",
    "TEST_BASELINE": "Not run yet.",
    "PROJECT_SLUG": "sample_game",
    "AGENT_MERGES": "false",
    "WIDTH": "1920",
    "HEIGHT": "1080",
    "STRETCH_MODE": "canvas_items",
    "STRETCH_ASPECT": "expand",
    "SCALE_MODE": "fractional",
    "TEXTURE_FILTER": "1",
}


def run(command: list[str], cwd: Path) -> None:
    print("$ " + " ".join(command), flush=True)
    result = subprocess.run(command, cwd=cwd)
    if result.returncode != 0:
        raise SystemExit(f"failed ({result.returncode}): {' '.join(command)}")


def check_window_lock(project: Path) -> None:
    """A second windowed run waits for the first, and gives up with 75 when its timeout runs out."""
    wrapper = [sys.executable, "tools/windowed_run.py"]
    lock = project / ".agents" / "local" / "windowed-run.lock"
    run([*wrapper, "--", sys.executable, "-c", "pass"], project)
    holder = subprocess.Popen([*wrapper, "--", sys.executable, "-c", "import time; time.sleep(5)"], cwd=project)
    try:
        deadline = time.monotonic() + 10
        while not (lock.is_file() and lock.read_text(encoding="utf-8").strip()):
            if time.monotonic() > deadline or holder.poll() is not None:
                raise SystemExit("the windowed-run lock was never taken")
            time.sleep(0.1)
        waiter = subprocess.run([*wrapper, "--timeout", "0.5", "--", sys.executable, "-c", "pass"], cwd=project)
        if waiter.returncode != 75:
            raise SystemExit(f"a second windowed run got through while the lock was held ({waiter.returncode})")
    finally:
        holder.wait()
    run([*wrapper, "--timeout", "5", "--", sys.executable, "-c", "pass"], project)
    print("window lock OK")


def check_hidden_window(project: Path) -> None:
    """On Windows a run gets a desktop of its own, with its output and exit code; --show uses the owner's."""
    if sys.platform != "win32":
        return
    ask = (
        "import ctypes, sys; u = ctypes.windll.user32; u.GetThreadDesktop.restype = ctypes.c_void_p;"
        " name = ctypes.create_unicode_buffer(99);"
        " desktop = ctypes.c_void_p(u.GetThreadDesktop(ctypes.windll.kernel32.GetCurrentThreadId()));"
        " u.GetUserObjectInformationW(desktop, 2, name, 198, None); print(name.value); sys.exit(7)"
    )
    for options, hidden in (([], True), (["--show"], False)):
        command = [sys.executable, "tools/windowed_run.py", *options, "--", sys.executable, "-c", ask]
        result = subprocess.run(command, cwd=project, capture_output=True, text=True)
        if result.returncode != 7 or not result.stdout.strip() or ("hidden_run_" in result.stdout) != hidden:
            raise SystemExit(f"windowed_run {options}: exit {result.returncode}, desktop {result.stdout!r} {result.stderr}")
    print("hidden window OK")


def instantiate(workdir: Path, name: str, values: dict[str, str], *options: str) -> Path:
    """A project from the template, with nothing left unfilled."""
    project = workdir / name
    file = workdir / f"{name}.json"
    file.write_text(json.dumps(values), encoding="utf-8")
    script = SETUP / "scripts" / "instantiate.py"
    run([sys.executable, str(script), "--target", str(project), "--values", str(file), *options], PACKAGE)
    leftovers = [
        p.relative_to(project).as_posix()
        for p in project.rglob("*")
        if p.is_file() and p.suffix != ".pyc" and PLACEHOLDER.search(p.read_text(encoding="utf-8", errors="ignore"))
    ]
    if leftovers:
        raise SystemExit("unfilled placeholders in: " + ", ".join(leftovers))
    json.loads((project / ".agents" / "merge-policy.json").read_text(encoding="utf-8"))
    run(["git", "init", "-q", "-b", "setup/project"], project)
    run([sys.executable, "-m", "unittest", "discover", "-s", ".agents/tests"], project)
    run([sys.executable, ".agents/scripts/sync_skills.py", "--check"], project)
    return project


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--keep", action="store_true", help="keep the generated project and print its path")
    args = parser.parse_args()

    workdir = Path(tempfile.mkdtemp(prefix="game-sdlc-template-"))
    try:
        project = instantiate(workdir, "project", SAMPLE_VALUES, "--engine", "godot")
        run([sys.executable, "-m", "py_compile", "tools/ci/export_all.py", "tools/windowed_run.py", "tools/hidden_desktop.py"], project)
        check_window_lock(project)
        check_hidden_window(project)
        loaded = ("AGENTS.md", "CLAUDE.md", "docs/current-status.md")
        words = sum(len((project / name).read_text(encoding="utf-8").split()) for name in loaded)
        if words > LOADED_EVERY_SESSION:
            raise SystemExit(f"every session would load {words} words; the limit is {LOADED_EVERY_SESSION}")

        # The shared part on its own, for an engine that has no folder yet.
        parts = {f"ENGINE_{name}": "" for name in ("RULES", "CI", "README", "GITIGNORE", "GITATTRIBUTES")}
        shared = instantiate(workdir, "shared", SAMPLE_VALUES | parts)
        named = [p.name for p in shared.rglob("*") if p.is_file() and "godot" in p.read_text(encoding="utf-8", errors="ignore").lower()]
        if named:
            raise SystemExit("the shared part names an engine in: " + ", ".join(named))

        print(f"template OK ({words} words loaded every session)")
        if args.keep:
            print(f"kept: {project}")
        return 0
    finally:
        if not args.keep:
            shutil.rmtree(workdir, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
