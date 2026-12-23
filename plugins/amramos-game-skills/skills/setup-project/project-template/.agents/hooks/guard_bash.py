"""Backstop for shell commands that would lose work, land on main or take the owner's screen: a safety net
against mistakes."""

from __future__ import annotations

from collections.abc import Callable
import glob
import itertools
import os
from pathlib import Path
import re
import shlex
import sys

sys.dont_write_bytecode = True

import engine
from hook_common import (
    SHELLS,
    command_word,
    emit_pretool_deny,
    git_invocations,
    payload_cwd,
    read_payload,
    repo_root,
    run,
    shell_segments,
    tool_input,
    tool_name,
    with_inner_commands,
)
from merge_guard import merge_reason


_PROTECTED_BRANCHES = {"main", "master"}

# Subcommands that author a commit on the checked-out branch. `pull` is
# deliberately absent: it is how a protected branch stays current before an
# agent branches off it, and blocking it would break the very workflow this
# rule exists to enforce. A `pull` that would create a merge commit on main is
# accepted as the residual gap; `--ff-only` authors nothing.
_COMMIT_AUTHORING_SUBCOMMANDS = {"am", "cherry-pick", "commit", "merge", "rebase", "revert"}

_COMMIT_ON_PROTECTED_REASON = (
    "Committing to main/master is blocked by project policy. Create a branch first"
    " (git checkout -b feature/<slug>), then commit there and open a pull request."
)
_PUSH_TO_PROTECTED_REASON = (
    "Pushing to main/master is blocked by project policy. Push a branch instead"
    " and open a pull request."
)


def _branch_name(refspec: str) -> str:
    """Reduce a refspec such as HEAD:refs/heads/main to its destination branch."""
    destination = refspec.split(":")[-1].lstrip("+").casefold()
    for prefix in ("refs/heads/", "heads/"):
        if destination.startswith(prefix):
            return destination[len(prefix) :]
    return destination


def _current_branch_is_protected(root: Path | None) -> bool:
    """A push with no refspec targets the checked-out branch; resolve which one."""
    if root is None:
        return True
    result = run(["git", "-c", "safe.directory=*", "rev-parse", "--abbrev-ref", "HEAD"], root)
    if result.returncode != 0:
        return True
    return result.stdout.strip().casefold() in _PROTECTED_BRANCHES


_EVERY_BRANCH = {"--all", "--branches"}
_PUSH_OPTIONS_WITH_VALUES = {
    "--exec",
    "--push-option",
    "--receive-pack",
    "--repo",
}


def _push_positionals(arguments: list[str]) -> list[str]:
    positional: list[str] = []
    index = 0
    options_finished = False
    while index < len(arguments):
        token = arguments[index]
        option = token.split("=", 1)[0]
        if not options_finished and token == "--":
            options_finished = True
        elif not options_finished and option in _PUSH_OPTIONS_WITH_VALUES:
            if "=" not in token:
                index += 1
        elif not options_finished and token.startswith("-"):
            pass
        else:
            positional.append(token)
        index += 1
    return positional


def _refspecs(arguments: list[str]) -> list[str]:
    """What a push sends. The first word is the repository, unless --repo already named it."""
    named = any(token.split("=", 1)[0] == "--repo" for token in arguments)
    return _push_positionals(arguments)[0 if named else 1 :]


def _force_push_reason(arguments: list[str], on_main: Callable[[], bool]) -> str | None:
    lowered = [token.casefold() for token in arguments]
    mirror = "--mirror" in lowered
    force_option = any(
        token == "-f"
        or (token.startswith("-") and not token.startswith("--") and "f" in token[1:])
        or token == "--force"
        or token.startswith("--force=")
        or token == "--force-with-lease"
        or token.startswith("--force-with-lease=")
        for token in lowered
    )
    refspecs = _refspecs(arguments)
    forced_refspecs = [refspec for refspec in refspecs if refspec.startswith("+")]
    if not mirror and not force_option and not forced_refspecs:
        return None
    if mirror or (force_option and _EVERY_BRANCH.intersection(lowered)):
        return "Force-pushing main/master is blocked by project policy."

    relevant_refspecs = refspecs if force_option else forced_refspecs
    if not relevant_refspecs:
        if on_main():
            return "Force-pushing main/master is blocked by project policy."
        return None
    for refspec in relevant_refspecs:
        destination = _branch_name(refspec)
        if destination in _PROTECTED_BRANCHES:
            return "Force-pushing main/master is blocked by project policy."
        if destination in {"head", "@"} and on_main():
            return "Force-pushing main/master is blocked by project policy."
    return None


def _push_to_protected_reason(arguments: list[str], on_main: Callable[[], bool]) -> str | None:
    """Deny any push whose destination is main/master, forced or not.

    Separate from _force_push_reason because the two answer different questions:
    that one asks "is this rewriting protected history", this one asks "does
    this land commits on a protected branch at all". Force-pushing main was
    already blocked while an ordinary push to it sailed through, which is the
    exact gap this closes.
    """
    lowered = [token.casefold() for token in arguments]
    if "--mirror" in lowered or _EVERY_BRANCH.intersection(lowered):
        return _PUSH_TO_PROTECTED_REASON

    refspecs = _refspecs(arguments)
    if not refspecs:
        # No refspec pushes the checked-out branch.
        return _PUSH_TO_PROTECTED_REASON if on_main() else None

    for refspec in refspecs:
        destination = _branch_name(refspec)
        if destination in _PROTECTED_BRANCHES:
            return _PUSH_TO_PROTECTED_REASON
        if destination in {"head", "@"} and on_main():
            return _PUSH_TO_PROTECTED_REASON
    return None


def _moves_to_protected(arguments: list[str], before: bool) -> bool:
    """Whether `git switch` or `git checkout` ends on main/master. One that only restores files moves nothing."""
    if "--detach" in arguments or "-d" in arguments:
        return False
    for index, token in enumerate(arguments[:-1]):
        if token in {"-b", "-B", "-c", "-C", "--create", "--force-create", "--orphan"}:
            return arguments[index + 1].casefold() in _PROTECTED_BRANCHES
    names = [token.casefold() for token in arguments if not token.startswith("-")]
    if "--" in arguments or len(names) != 1:
        return before
    return names[0] in _PROTECTED_BRANCHES


def git_reason(command: str, root: Path | None = None) -> str | None:
    moved_to_protected = False
    for subcommand, arguments in git_invocations(command):

        def on_main(moved: bool = moved_to_protected) -> bool:
            return moved or _current_branch_is_protected(root)

        if subcommand in {"switch", "checkout"}:
            moved_to_protected = _moves_to_protected(arguments, moved_to_protected)
        if subcommand == "reset" and "--hard" in [token.casefold() for token in arguments]:
            return "git reset --hard is blocked by project policy."
        if subcommand in _COMMIT_AUTHORING_SUBCOMMANDS and on_main():
            return _COMMIT_ON_PROTECTED_REASON
        if subcommand == "push":
            reason = _force_push_reason(arguments, on_main) or _push_to_protected_reason(arguments, on_main)
            if reason:
                return reason
    return None


# --- Recursive deletes ------------------------------------------------------------------------------
#
# One question decides: could this be undone? A folder the engine regenerates, a temporary one, or one
# whose every file git can bring back may go. Anything else is for the owner to delete.

_DELETE_COMMANDS = {"rm", "remove-item", "ri", "rd", "rmdir", "del", "erase"}
_FEEDERS = {"xargs", "find", "foreach-object", "%"}  # they hand a delete targets this hook can't see
_ASSIGNMENT = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*)=(.*)$", re.DOTALL)
_VARIABLE = re.compile(r"\$([A-Za-z_][A-Za-z0-9_]*)")
_BRACES = re.compile(r"([^\s;|&(){}\"']*)\{([^{}\s]*,[^{}\s]*)\}([^\s;|&(){}\"']*)")
_REDIRECT = re.compile(r"^\d*(?:>>?|<)")
_RM_CLUSTER = re.compile(r"^-[rRfivdI]+$")
_WILDCARD = re.compile(r"[*?\[]")
_MOST_MATCHES = 40
_UNRESOLVED = re.compile(r"[$`]|%[A-Za-z_][A-Za-z0-9_]*%")
_REBUILT = {".pyc", ".pyo"}  # Python makes these again wherever they are
_PS_VALUE_OPTIONS = ("erroraction", "ea", "filter", "include", "exclude")


def _with_braces_expanded(command: str) -> str:
    """Write `src/{a,b}` out as `src/a src/b`, as Bash would. A range becomes a target the guard refuses."""
    command = re.sub(r"\{[^{}\s,]*\.\.[^{}\s,]*\}", "$RANGE", command)
    for _round in range(8):
        match = _BRACES.search(command)
        if match is None:
            break
        before, inside, after = match.groups()
        words = " ".join(f"{before}{part}{after}" for part in inside.split(","))
        command = command[: match.start()] + words + command[match.end() :]
    return command


def _is_recursive_flag(token: str) -> bool:
    lowered = token.casefold()
    if lowered in {"--recursive", "/s"}:
        return True
    if _RM_CLUSTER.match(token):
        return "r" in lowered
    if lowered.endswith(":$false"):
        return False
    # PowerShell accepts any unambiguous prefix, so -Rec means -Recurse.
    return len(lowered) > 1 and "-recurse".startswith(lowered.split(":")[0])


def _delete_arguments(arguments: list[str]) -> tuple[bool, list[str]]:
    """Whether these arguments of a delete command make it recursive, and what it would delete."""
    recursive = False
    targets: list[str] = []
    index = 0
    while index < len(arguments):
        token = arguments[index]
        index += 1
        if token == "--":
            targets += arguments[index:]
            break
        if _REDIRECT.match(token):
            index += token[-1] in "<>"  # `> file` as two words
        elif _is_recursive_flag(token):
            recursive = True
        elif token.casefold() in {"-whatif", "-wi"}:
            return False, []  # PowerShell only says what it would do
        elif token.startswith("-"):
            index += token.casefold().lstrip("-") in _PS_VALUE_OPTIONS
        elif re.fullmatch(r"/[a-zA-Z]", token):
            pass  # a cmd switch such as /q
        else:
            # In PowerShell a comma separates targets; in Bash it is part of the name.
            targets += [token, *(part for part in token.split(",") if part)] if "," in token else [token]
    return recursive, targets


def _native(path: str) -> str:
    """Git Bash writes C:/ as /c/, and the temporary folder as /tmp."""
    if os.name != "nt":
        return path
    if path == "/tmp" or path.startswith("/tmp/"):
        return (os.environ.get("TEMP") or path[:4]) + path[4:]
    return re.sub(r"^/([A-Za-z])(?=/|$)", r"\1:", path) + ("/" if re.fullmatch(r"/[A-Za-z]", path) else "")


def _resolve(raw_target: str, base: Path) -> Path | None:
    """The folder a target names. For a wildcard, the folder it searches."""
    parts = re.split(r"(?<=/)", _native(raw_target.strip("\"'")))
    fixed = ""
    for part in parts:
        if any(character in part for character in "*?["):
            break
        fixed += part
    try:
        path = Path(fixed or ".").expanduser()
        return (path if path.is_absolute() else base / path).resolve(strict=False)
    except (OSError, RuntimeError, ValueError):
        return None


def _inside(path: Path, folder: Path) -> bool:
    try:
        path.relative_to(folder)
    except ValueError:
        return False
    return True


def _temp_roots() -> list[Path]:
    named = [os.environ.get(name) for name in ("TEMP", "TMP", "TMPDIR")]
    return [Path(value).resolve() for value in [*named, None if os.name == "nt" else "/tmp"] if value]


def _checkout(path: Path) -> Path | None:
    """The checkout or worktree a path belongs to."""
    return next((folder for folder in (path, *path.parents) if (folder / ".git").exists()), None)


def _not_in_git(target: Path, checkout: Path) -> list[str] | None:
    """The files under `target` that git couldn't bring back; None when git can't say."""
    options = ["git", "-c", "safe.directory=*", "-c", "core.quotepath=off"]
    status = run([*options, "status", "--porcelain", "--untracked-files=all", "--ignored", "--", str(target)], checkout)
    if status.returncode != 0:
        return None
    # The second column is the working tree against the index: anything there would be lost.
    lost = [line[3:] for line in status.stdout.splitlines() if line[1:2] != " "]
    return [name for name in lost if not _made_again(checkout / name.strip('"'))]


def _made_again(path: Path) -> bool:
    if "__pycache__" not in path.parts:
        return False
    files = [item for item in path.rglob("*") if item.is_file()] if path.is_dir() else [path]
    return all(item.suffix in _REBUILT for item in files)


def _target_reason(raw_target: str, base: Path | None, root: Path) -> str | None:
    if _UNRESOLVED.search(raw_target):
        return f"Write out the path to delete: this hook can't see what '{raw_target}' stands for."
    clean = _native(raw_target.strip("\"'"))
    if base is None and not Path(clean).expanduser().is_absolute():
        return f"Write out the full path of '{raw_target}': the command changes folder first."
    target = _resolve(raw_target, base or root)
    if target is None:
        return f"'{raw_target}' can't be resolved to a folder."
    root = root.resolve()
    if target != root and _inside(root, target):
        return f"'{raw_target}' holds this whole repository. Ask the owner to delete it."
    checkout = _checkout(target)
    if checkout is None or not _inside(checkout, root):
        # Outside git, or this repository sits inside a bigger one: then only the root's own rules apply.
        checkout = checkout if checkout and checkout == _checkout((base or root).resolve()) else root
    if not _inside(target, checkout):
        if any(target != temp and _inside(target, temp) for temp in _temp_roots()):
            return None
        return f"'{raw_target}' is outside this repository. Ask the owner to delete it."
    everything_here = target == checkout and re.split(r"[/\\]", clean)[-1] in {"*", "**", ".*", "*.*"}
    # Quoted, `draft[1]` is a name, and the quotes are gone by now: a folder really called that is judged as one.
    literal = os.path.lexists((base or root) / Path(clean).expanduser())
    if literal and _WILDCARD.search(clean):
        reason = _loss_reason(((base or root) / Path(clean).expanduser()).resolve(), raw_target, checkout)
        if reason:
            return reason
    if _WILDCARD.search(clean) and not everything_here:
        matches = _matches(clean, base or root)
        if matches is not None:
            return next(filter(None, (_loss_reason(path, raw_target, checkout) for path in matches)), None)
    return _loss_reason(target, raw_target, checkout)


def _matches(pattern: str, base: Path) -> list[Path] | None:
    """What a wildcard names now, hidden files included; None when that's too much to check one by one."""
    try:
        found = glob.iglob(str(base / Path(pattern).expanduser()), include_hidden=True)
        paths = [Path(item).resolve() for item in itertools.islice(found, _MOST_MATCHES + 1)]
    except (OSError, TypeError, ValueError):  # TypeError: include_hidden is new in Python 3.11
        return None
    return paths if len(paths) <= _MOST_MATCHES else None


def _loss_reason(target: Path, raw_target: str, checkout: Path) -> str | None:
    """Why deleting this path of a checkout can't be undone, if it can't."""
    if target == checkout or not _inside(target, checkout) or ".git" in target.relative_to(checkout).parts:
        return f"Deleting '{raw_target}' would take a whole repository or worktree with it."
    if any(_inside(target, (checkout / name).resolve()) for name in engine.GENERATED_DIRS) or not target.exists():
        return None
    lost = _not_in_git(target, checkout)
    if lost is None:
        return f"Git can't say whether '{raw_target}' can be brought back."
    if lost:
        names = ", ".join(lost[:3]) + (f" and {len(lost) - 3} more" if len(lost) > 3 else "")
        return f"'{raw_target}' holds work git can't bring back ({names}). Commit it, or ask the owner to delete it."
    return None


def _expand(token: str, known: dict[str, str | None]) -> str:
    """Fill in the variables the command itself set to plain text; leave the rest, to be refused."""

    def value(match: re.Match[str]) -> str:
        text = known.get(match.group(1))
        return match.group(0) if text is None else text

    return _VARIABLE.sub(value, token)


def _learn(segment: list[str], known: dict[str, str | None]) -> bool:
    """Follow the variables a command sets. True when this part of it does nothing else.

    None marks one that could hold more than one thing, such as a value set again after `&&`.
    """
    words = segment[1:] if segment[0] in {"export", "local", "declare", "readonly"} else segment
    if words and all(_ASSIGNMENT.match(word) for word in words):
        for word in words:
            name, value = _ASSIGNMENT.match(word).groups()
            value = _expand(value, known)
            # Unquoted, a value with a space becomes several targets. One already in the environment may
            # stay as it is, if this assignment turns out not to run.
            clear = not _UNRESOLVED.search(value) and not re.search(r"\s", value)
            clear = clear and known.get(name, os.environ.get(name, value)) == value
            known[name] = value if clear else None
        return True
    # Anything else that names a variable may change it: a loop, `read`, `unset`, `NAME+=`.
    for word in segment:
        known[re.split(r"\+?=", word)[0]] = None
    return False


def delete_reason(command: str, root: Path, base: Path | None = None) -> str | None:
    folder: Path | None = base or root
    known: dict[str, str | None] = {}
    # The tokenizer would split ${NAME} at its braces.
    command = re.sub(r"\$\{([A-Za-z_][A-Za-z0-9_]*)\}(?![A-Za-z0-9_])", r"$\1", command)
    for segment in shell_segments(_with_braces_expanded(command)):
        if _learn(segment, known):
            continue
        as_written = segment
        segment = [_expand(token, known) for token in segment]
        while segment and (_ASSIGNMENT.match(segment[0]) or segment[0] == "env"):
            segment = segment[1:]
        if not segment:
            continue
        word, arguments = command_word(segment[0]), segment[1:]
        if word in {"cd", "pushd", "set-location", "sl"}:
            names = [item for item in arguments if not item.startswith("-")]
            clear = folder is not None and len(names) == 1 and not _UNRESOLVED.search(names[0])
            folder = _resolve(names[0], folder) if clear else None
            if folder is not None and not folder.is_dir():
                folder = None  # it may be made by then, or the shell may stay where it is
        elif word in SHELLS:
            for inner in with_inner_commands(shlex.join(as_written))[1:]:
                reason = delete_reason(inner, root, folder)
                if reason:
                    return reason
        elif word in _FEEDERS:
            words = [command_word(item) for item in arguments]
            position = next((index for index, item in enumerate(words) if item in _DELETE_COMMANDS), None)
            if position is not None and _delete_arguments(arguments[position + 1 :])[0]:
                return "A recursive delete whose targets come from another command is blocked. List them, then name them."
        elif word in _DELETE_COMMANDS:
            recursive, targets = _delete_arguments(arguments)
            if recursive and not targets:
                return "Name what this recursive delete takes: this hook can't see it."
            for target in targets if recursive else []:
                reason = _target_reason(target, folder, root)
                if reason:
                    return reason
    return None


def reason_for(command: str, root: Path, base: Path | None = None) -> str | None:
    for inner in with_inner_commands(command):
        reason = git_reason(inner, base or root) or merge_reason(inner, root, base) or engine.command_reason(inner, base or root)
        if reason:
            return reason
    return delete_reason(command, root, base)


def main() -> int:
    payload = read_payload()
    if payload is None:
        return 0
    command = tool_input(payload).get("command")
    if not isinstance(command, str) or not command.strip():
        return 0
    root = repo_root(payload)
    if root is None:
        return 0
    if tool_name(payload) == "PowerShell":
        # There a backslash separates folders; to the tokenizer it would be an escape.
        command = command.replace("\\", "/")
    reason = reason_for(command, root, payload_cwd(payload, root))
    if reason:
        emit_pretool_deny(reason)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
