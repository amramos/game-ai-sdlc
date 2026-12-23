"""Run Godot (or any program) that needs a window, without the window landing on the owner's screen.

    python3 tools/windowed_run.py [--show] [--timeout SECONDS] [--] <command> [arguments...]

The owner is using this computer. On Windows the program runs on a hidden desktop (hidden_desktop.py):
it draws for real, silently, and never takes the screen, the keyboard or the mouse. --show puts it on
the screen with its sound, for when the owner asked to see or play it. macOS and Linux have no such
desktop, so there the window does show, and this says so.

One run at a time in a checkout, so agents don't fill the graphics card or fight over the focus: it
holds .agents/local/windowed-run.lock for the run, waits up to --timeout seconds (default 600) while
another run holds it, and always releases it. The lock is the operating system's, so it is released
even when this process is killed. Headless runs (tests, imports, exports) don't need any of this.

A command whose first word is `godot` runs the project's Godot, found in the order the hooks use:
GODOT_BIN, then .agents/local/godot, then `godot` on PATH. Exits with the command's exit code, or 75
when the wait timed out. Standard library only.
"""

from __future__ import annotations

import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
LOCK = ROOT / ".agents" / "local" / "windowed-run.lock"
DEFAULT_TIMEOUT = 600.0
POLL_SECONDS = 0.25
TIMED_OUT = 75
# Windows file locks are mandatory, so the lock sits on a byte past the holder's note: a waiting run
# can still read who holds it.
LOCK_BYTE = 1 << 20


def parse(arguments: list[str]) -> tuple[bool, float, list[str]]:
    show = False
    timeout = DEFAULT_TIMEOUT
    rest = list(arguments)
    while rest:
        if rest[0] in ("-h", "--help"):
            print(__doc__)
            sys.exit(0)
        if rest[0] == "--show":
            show, rest = True, rest[1:]
        elif rest[0] == "--timeout" and len(rest) > 1:
            timeout, rest = float(rest[1]), rest[2:]
        elif rest[0].startswith("--timeout="):
            timeout, rest = float(rest[0].split("=", 1)[1]), rest[1:]
        elif rest[0] == "--":
            rest = rest[1:]
            break
        else:
            break
    if not rest:
        print(__doc__, file=sys.stderr)
        sys.exit(2)
    return show, timeout, rest


def godot() -> str:
    local = ROOT / ".agents" / "local" / "godot"
    candidates = [os.environ.get("GODOT_BIN", "")]
    if local.is_file():
        candidates.append(local.read_text(encoding="utf-8").strip())
    for candidate in candidates:
        if candidate and (Path(candidate).is_file() or shutil.which(candidate)):
            return candidate
    return "godot"


def try_lock(fd: int) -> bool:
    try:
        if os.name == "nt":
            import msvcrt

            os.lseek(fd, LOCK_BYTE, os.SEEK_SET)
            msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
        else:
            import fcntl

            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return True
    except OSError:
        return False


def unlock(fd: int) -> None:
    if os.name == "nt":
        import msvcrt

        os.lseek(fd, LOCK_BYTE, os.SEEK_SET)
        msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)
    else:
        import fcntl

        fcntl.flock(fd, fcntl.LOCK_UN)


def holder() -> str:
    try:
        return LOCK.read_text(encoding="utf-8", errors="replace").strip() or "another run"
    except OSError:
        return "another run"


def write_note(fd: int, note: str) -> None:
    os.ftruncate(fd, 0)
    os.lseek(fd, 0, os.SEEK_SET)
    if note:
        os.write(fd, note.encode("utf-8"))


def acquire(fd: int, timeout: float) -> bool:
    deadline = time.monotonic() + timeout
    waiting = False
    while not try_lock(fd):
        if not waiting:
            print(f"windowed_run: waiting up to {timeout:g}s for the window lock ({holder()})", file=sys.stderr)
            waiting = True
        if time.monotonic() >= deadline:
            print(f"windowed_run: still held after {timeout:g}s ({holder()}); giving up", file=sys.stderr)
            return False
        time.sleep(POLL_SECONDS)
    return True


def is_godot(program: str) -> bool:
    """Godot itself, or a game exported from it: those have their data in a .pck beside them."""
    return "godot" in Path(program).name.casefold() or Path(program).with_suffix(".pck").is_file()


def run(command: list[str], show: bool) -> int:
    if show:
        return subprocess.run(command).returncode
    if is_godot(command[0]) and "--audio-driver" not in command:
        command = [command[0], "--audio-driver", "Dummy", *command[1:]]
    if os.name == "nt":
        import hidden_desktop

        return hidden_desktop.run(command)
    print("windowed_run: this system has no hidden desktop, so the window shows on the screen", file=sys.stderr)
    return subprocess.run(command).returncode


def main() -> int:
    show, timeout, command = parse(sys.argv[1:])
    if command[0] == "godot":
        command[0] = godot()
    LOCK.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(LOCK, os.O_RDWR | os.O_CREAT, 0o644)
    try:
        if not acquire(fd, timeout):
            return TIMED_OUT
        try:
            write_note(fd, f"pid {os.getpid()} since {time.strftime('%H:%M:%S')}: {' '.join(command)}")
            return run(command, show)
        except FileNotFoundError:
            print(f"windowed_run: command not found: {command[0]}", file=sys.stderr)
            return 127
        except KeyboardInterrupt:
            return 130
        finally:
            write_note(fd, "")
            unlock(fd)
    finally:
        os.close(fd)


if __name__ == "__main__":
    sys.exit(main())
