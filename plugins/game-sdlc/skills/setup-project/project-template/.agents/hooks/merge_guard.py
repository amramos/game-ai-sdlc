"""The merge guard: when an agent may merge a pull request into main.

GitHub offers branch protection on private repositories only on paid plans. This stands in for it on
the agent's side: a `gh pr merge` whose base is main/master is refused unless
`.agents/merge-policy.json` says agents may merge, and every CI check on the pull request passed.
Whether the work was reviewed is for the skill that merges to check, not this hook.

It is a safety net against mistakes, not a security boundary: a merge through another path (the
GitHub API or website) doesn't pass through it. `gh pr merge --admin` is always refused.
"""

from __future__ import annotations

import json
from pathlib import Path
import re
from typing import Any

from hook_common import command_word, run, shell_segments

POLICY_PATH = Path(".agents") / "merge-policy.json"
_PROTECTED = {"main", "master"}
_PASSING = {"SUCCESS", "NEUTRAL", "SKIPPED"}
_ENV_ASSIGNMENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*=")
_VALUE_OPTIONS = {
    "-b", "--body", "-F", "--body-file", "-t", "--subject", "-A", "--author-email",
    "--match-head-commit", "-R", "--repo",
}


def gh_pr_merges(command: str) -> list[list[str]]:
    """The arguments of every `gh pr merge` in a shell command."""
    found: list[list[str]] = []
    for segment in shell_segments(command):
        index = 0
        while index < len(segment) and _ENV_ASSIGNMENT.match(segment[index]):
            index += 1
        if index == len(segment) or command_word(segment[index]) != "gh":
            continue
        # --repo may stand before `pr` or `merge`; keep it with the arguments.
        rest, words = segment[index + 1 :], []
        kept: list[str] = []
        while rest and len(words) < 2:
            size = 2 if rest[0] in {"-R", "--repo"} else 1
            if rest[0].startswith("-"):
                kept += rest[:size]
            else:
                words.append(rest[0].casefold())
            rest = rest[size:]
        if words == ["pr", "merge"]:
            found.append(kept + rest)
    return found


def merge_target(arguments: list[str]) -> tuple[str | None, str | None]:
    """The pull request selector (number, URL or branch) and the --repo value, if given."""
    selector: str | None = None
    repo: str | None = None
    index = 0
    while index < len(arguments):
        token = arguments[index]
        option = token.split("=", 1)[0]
        if option in {"-R", "--repo"}:
            if "=" in token:
                repo = token.split("=", 1)[1]
                index += 1
            else:
                repo = arguments[index + 1] if index + 1 < len(arguments) else None
                index += 2
            continue
        if option in _VALUE_OPTIONS:
            index += 1 if "=" in token else 2
            continue
        if not token.startswith("-") and selector is None:
            selector = token
        index += 1
    return selector, repo


def agent_merges_allowed(root: Path) -> bool:
    try:
        data = json.loads((root / POLICY_PATH).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False
    return isinstance(data, dict) and data.get("agent_merges_to_main") is True


def pull_request(root: Path, selector: str | None, repo: str | None) -> dict[str, Any] | None:
    command = ["gh", "pr", "view"]
    if selector:
        command.append(selector)
    if repo:
        command += ["--repo", repo]
    command += ["--json", "baseRefName,statusCheckRollup"]
    result = run(command, root)
    if result.returncode != 0:
        return None
    try:
        data = json.loads(result.stdout or "")
    except ValueError:
        return None
    return data if isinstance(data, dict) else None


def checks_problem(rollup: list[dict[str, Any]]) -> str | None:
    if not rollup:
        return "the pull request has no CI checks yet"
    for check in rollup:
        name = check.get("name") or check.get("context") or "a check"
        if check.get("__typename") == "CheckRun" and str(check.get("status", "")).upper() != "COMPLETED":
            return f"CI check '{name}' hasn't finished"
        state = str(check.get("conclusion") or check.get("state") or "").upper()
        if state not in _PASSING:
            return f"CI check '{name}' is {state.lower() or 'pending'}"
    return None


def merge_reason(command: str, root: Path, base: Path | None = None) -> str | None:
    for arguments in gh_pr_merges(command):
        if any(token.casefold() == "--admin" or re.match(r"--admin=(?!false)", token.casefold()) for token in arguments):
            return "gh pr merge --admin bypasses the repository's rules and is blocked by project policy."
        selector, repo = merge_target(arguments)
        pr = pull_request(base or root, selector, repo)
        if pr is None:
            return (
                "The merge guard couldn't read the pull request with `gh pr view` (is gh installed and"
                " signed in?), so the merge is blocked."
            )
        if str(pr.get("baseRefName") or "").casefold() not in _PROTECTED:
            continue
        if not agent_merges_allowed(root):
            return (
                "Merging into main is the owner's job in this project. Leave the pull request open, or, if the"
                " owner asked you to merge, set agent_merges_to_main to true in .agents/merge-policy.json on"
                " the work's branch."
            )
        problem = checks_problem(pr.get("statusCheckRollup") or [])
        if problem:
            return f"Merge blocked by the merge guard: {problem}."
    return None
