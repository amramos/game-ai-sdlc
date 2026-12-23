"""Regression fixtures for shared hooks, registration, and skill synchronization."""

from __future__ import annotations

from contextlib import redirect_stdout
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock


REPO_ROOT = Path(__file__).resolve().parents[3]
HOOKS = REPO_ROOT / ".agents" / "hooks"
SCRIPTS = REPO_ROOT / ".agents" / "scripts"
sys.path.insert(0, str(HOOKS))
sys.path.insert(0, str(SCRIPTS))

import check_edit
import engine
import guard_bash
import hook_common
import merge_guard
import pre_commit_lint
import protect_paths
import sync_skills


class PathExtractionTests(unittest.TestCase):
    def test_extracts_all_apply_patch_targets_and_deduplicates(self) -> None:
        payload = {
            "tool_name": "apply_patch",
            "tool_input": {
                "command": "*** Begin Patch\n*** Update File: rules/a.txt\n*** Move to: rules/b.txt\n*** Add File: docs/x.md\n*** End Patch"
            },
        }
        self.assertEqual(
            hook_common.touched_path_strings(payload),
            ["rules/a.txt", "rules/b.txt", "docs/x.md"],
        )

    def test_direct_and_response_paths_are_combined(self) -> None:
        payload = {
            "tool_input": {"file_path": "rules/a.txt"},
            "tool_response": {"filePaths": ["rules/b.txt", "rules/a.txt"]},
        }
        self.assertEqual(hook_common.touched_path_strings(payload), ["rules/a.txt", "rules/b.txt"])

    def test_notebook_path_is_extracted_for_claude_notebook_edit(self) -> None:
        payload = {"tool_name": "NotebookEdit", "tool_input": {"notebook_path": "notes/probe.ipynb"}}
        self.assertEqual(hook_common.touched_path_strings(payload), ["notes/probe.ipynb"])

    def test_relative_paths_use_payload_cwd(self) -> None:
        root = REPO_ROOT
        payload = {"cwd": str(root / "docs")}
        base = hook_common.payload_cwd(payload, root)
        self.assertEqual(hook_common.relative_posix(root, "../notes/probe.txt", base), "notes/probe.txt")


class ProtectionTests(unittest.TestCase):
    def test_protected_path_matrix(self) -> None:
        protected = {
            ".git/config",
            ".claude/settings.json",
            ".codex/hooks.json",
            ".codex/config.toml",
            ".omp/config.yml",
            ".omp/hooks/pre/project-safeguards.ts",
            ".agents/skills/level-design/SKILL.md",
        }
        for path in protected:
            with self.subTest(path=path):
                self.assertIsNotNone(protect_paths.protection_reason(path))

    def test_ordinary_files_are_editable(self) -> None:
        self.assertIsNone(protect_paths.protection_reason("docs/readme.md"))

    @staticmethod
    def _decide(payload: dict) -> str:
        stream = io.StringIO()
        with mock.patch.object(sys, "stdin", io.StringIO(json.dumps(payload))), redirect_stdout(stream):
            protect_paths.main()
        return stream.getvalue().strip()

    def test_targets_outside_the_repository_are_left_to_the_client(self) -> None:
        """Scratch and temp files resolve cleanly but hold nothing protected."""
        with tempfile.TemporaryDirectory() as directory:
            outside = Path(directory).resolve() / "scratchpad" / "probe.py"
            payload = {
                "cwd": str(REPO_ROOT),
                "tool_name": "Write",
                "tool_input": {"file_path": str(outside)},
            }
            self.assertEqual(self._decide(payload), "")

    @mock.patch.object(protect_paths, "resolved_path", return_value=None)
    def test_unresolvable_target_is_still_denied(self, _resolved: mock.Mock) -> None:
        """Outside-the-repo must fall through, but genuinely unparseable must deny."""
        payload = {
            "cwd": str(REPO_ROOT),
            "tool_name": "Write",
            "tool_input": {"file_path": "rules/turn.txt"},
        }
        self.assertIn("cannot be resolved", self._decide(payload))

    def test_protected_target_is_denied_from_an_absolute_path(self) -> None:
        payload = {
            "cwd": str(REPO_ROOT),
            "tool_name": "Write",
            "tool_input": {"file_path": str(REPO_ROOT / ".claude" / "settings.json")},
        }
        self.assertIn("owner-managed", self._decide(payload))


class ShellGuardTests(unittest.TestCase):
    def setUp(self) -> None:
        self.root = Path(tempfile.mkdtemp()).resolve()
        self.temp = Path(tempfile.mkdtemp()).resolve()
        # These folders are in the system's temporary one, where every delete is allowed.
        temporary = mock.patch.object(guard_bash, "_temp_roots", return_value=[self.temp])
        temporary.start()
        self.addCleanup(temporary.stop)

    def assert_allowed(self, command: str) -> None:
        self.assertIsNone(guard_bash.reason_for(command, self.root), command)

    def assert_denied(self, command: str) -> None:
        self.assertIsNotNone(guard_bash.reason_for(command, self.root), command)

    def test_allowed_commands(self) -> None:
        commands = [
            "rm -f -r build/",
            "Remove-Item -Force -Recurse build",
            "Remove-Item -Recurse -ErrorAction SilentlyContinue -Force export",
            f'Remove-Item -LiteralPath "{self.temp / "probe"}" -Recurse -Force',
            "git push origin feature/test",
            "git push --force-with-lease origin feature/test",
            "git push --force-if-includes origin feature/test",
            "git reset --soft HEAD~1",
            "python -m unittest discover -s tests",
        ]
        for command in commands:
            with self.subTest(command=command):
                self.assert_allowed(command)

    def test_denied_commands(self) -> None:
        commands = [
            "git reset --hard HEAD~1",
            "git push --force origin main",
            "git push origin master -f",
            "git -c safe.directory=* push --force origin main",
            "git status && git push --force origin main",
            "git push --force",
            "git push -f origin",
            "git push --force-with-lease=stale origin HEAD",
            "rm -rf .",
            "rm -rf *",
            "rm -rf ../elsewhere",
            "rm -rf $TARGET",
            f"Remove-Item -Recurse -Force {'C:/' if os.name == 'nt' else '/'}",
            f'Remove-Item -Recurse -Force "{self.temp}"',
        ]
        for command in commands:
            with self.subTest(command=command):
                self.assert_denied(command)

    def test_branch_name_containing_a_protected_word_is_allowed(self) -> None:
        """\\bmain\\b once matched inside any branch name; only the destination counts."""
        self.assert_allowed("git push --force origin feature/main-game-hud")
        self.assert_allowed("git push --force origin fix/remaster-audio")
        self.assert_denied("git push --force origin main")
        self.assert_denied("git push --force origin HEAD:refs/heads/master")

    def test_quoted_or_echoed_policy_text_is_not_a_command(self) -> None:
        self.assert_allowed('python -c "print(\'git push --force origin main\')"')
        self.assert_allowed("echo git push --force origin main")
        self.assert_allowed("echo git reset --hard HEAD~1")
        self.assert_allowed("cat <<'POLICY'\ngit push --force origin main\ngit reset --hard HEAD~1\nPOLICY")

    def test_top_level_multiline_git_commands_are_still_guarded(self) -> None:
        self.assert_denied("Write-Output ok\ngit push --force origin main")
        self.assert_denied("echo ok\ngit reset --hard HEAD~1")
        self.assert_denied("cat <<'TEXT'\nsafe text\nTEXT\ngit push --force origin main")

    def test_forced_refspec_and_multi_ref_options_are_denied(self) -> None:
        self.assert_denied("git push origin +HEAD:main")
        self.assert_denied("git push origin +HEAD:refs/heads/master")
        self.assert_denied("git push --mirror origin")
        self.assert_denied("git push --force --all origin")
        self.assert_denied("git push --force --branches origin")
        self.assert_denied("git push --repo=origin HEAD:main")

    def test_forced_feature_refspec_is_allowed(self) -> None:
        self.assert_allowed("git push origin +HEAD:feature/route-map")


class DeleteGuardTests(unittest.TestCase):
    """A recursive delete passes when it could be undone, and only a recursive delete is judged."""

    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve() / "game"
        self.root.mkdir()
        self._write("levels/one.txt", "levels/two.txt", "notes/plan.txt")
        (self.root / ".gitignore").write_text("local/\n", encoding="utf-8")
        self._git("init", "-q")
        self._git("config", "core.autocrlf", "false")
        self._git("add", "-A")
        self._git("-c", "user.email=test@example.com", "-c", "user.name=test", "commit", "-q", "-m", "base")
        # The temporary folder is allowed whatever it holds, so these tests keep it elsewhere.
        names = {name: str(self.root.parent / "temp") for name in ("TEMP", "TMP", "TMPDIR")}
        roots = [self.root.parent / "temp"]
        for patch in (mock.patch.dict(os.environ, names), mock.patch.object(guard_bash, "_temp_roots", return_value=roots)):
            patch.start()
            self.addCleanup(patch.stop)

    def _git(self, *arguments: str) -> None:
        subprocess.run(["git", *arguments], cwd=self.root, check=True, capture_output=True)

    def _write(self, *names: str) -> None:
        for name in names:
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(name, encoding="utf-8")

    def _reason(self, command: str, base: Path | None = None) -> str | None:
        return guard_bash.delete_reason(command, self.root, base)

    def assert_allowed(self, *commands: str) -> None:
        for command in commands:
            with self.subTest(command=command):
                self.assertIsNone(self._reason(command))

    def assert_denied(self, *commands: str) -> None:
        for command in commands:
            with self.subTest(command=command):
                self.assertIsNotNone(self._reason(command))

    def test_a_delete_that_is_not_recursive_is_left_alone_whatever_follows_it(self) -> None:
        self._write("levels/draft.txt")
        self.assert_allowed(
            "rm -f run.log; git status --short",
            "rm -f levels/draft.txt && grep -rn enemy .",
            "rm levels/draft.txt; ls -R",
            "rm -f run.log && cp -r levels build",
            "Remove-Item -Force run.log; Get-ChildItem -Recurse",
            "echo rm -rf levels",
            "git commit -m 'rm -rf the old levels'",
        )

    def test_a_folder_git_can_restore_may_go(self) -> None:
        self.assert_allowed(
            "rm -rf levels", "rm -r levels notes", "git status && rm -rf levels 2>/dev/null", "rm -rf levels/*",
            "cd levels && rm -rf ../notes", "Remove-Item levels -Recurse -Force", "rm -rf not-there",
        )

    def test_work_git_cannot_restore_is_kept_and_named(self) -> None:
        self._write("levels/draft.txt", "local/tool")
        (self.root / "notes" / "plan.txt").write_text("changed", encoding="utf-8")
        self.assertIn("levels/draft.txt", self._reason("rm -rf levels") or "")
        self.assertIn("notes/plan.txt", self._reason("rm -rf notes") or "")
        self.assert_denied(
            "rm -r levels", "rm --recursive levels", "rm -rf build levels", "rm -rf local", "rm -rf levels/*",
            "echo ok && rm -rf levels", "if true; then rm -rf levels; fi", "for x in 1 2; do rm -rf levels; done",
            "(rm -rf levels)", "{ rm -rf levels; }", "sudo rm -rf levels", "bash -c 'rm -rf levels'", "cd levels && rm -rf ../notes",
            "Remove-Item -Recurse levels", "Remove-Item -Rec levels,build", "rd /s /q levels", "rmdir /s levels",
        )

    def test_a_staged_file_can_be_restored(self) -> None:
        self._write("levels/three.txt")
        self._git("add", "levels/three.txt")
        self.assert_allowed("rm -rf levels")

    def test_generated_and_temporary_folders_may_go(self) -> None:
        self._write("build/web/index.html")
        self.assert_allowed("rm -rf build", "rm -rf build/web", "rm -rf build/*", f"rm -rf '{self.root.parent}/temp/run1'")

    def test_every_way_of_naming_several_folders_is_seen(self) -> None:
        self._write("levels/draft.txt", "notes/draft.txt", "a,b/draft.txt")
        self.assert_denied(
            "rm -rf {levels,notes}", "rm -rf build/../{levels,x}", "rm -rf level{s,z}", "rm -rf {1..3}",
            'rm -rf "a,b"', "Remove-Item -Recurse levels,notes", "Get-Item levels | Remove-Item -Recurse -Force",
        )
        self.assert_allowed("rm -rf build/{web,linux}", "rm -rf {build,captures}/old")

    def test_a_variable_from_outside_is_not_replaced_by_a_guess(self) -> None:
        self._write("levels/draft.txt")
        with mock.patch.dict(os.environ, {"PLACE": "levels"}):
            self.assert_denied('false && PLACE=build; rm -rf "$PLACE"')
        self.assert_allowed('PLACE=build; rm -rf "$PLACE"')

    def test_a_wildcard_is_judged_by_what_it_names(self) -> None:
        self._write("levels/draft.txt", "shots/one.png", "shots/two.png", "draft[1]/one.txt")
        self.assert_denied("rm -rf 'draft[1]'", "Remove-Item -Recurse -LiteralPath 'draft[1]'")
        self.assert_allowed("rm -rf levels/one*", "rm -rf levels/nothing*", "rm -rf shotgun*")
        self.assert_denied("rm -rf levels/*", "rm -rf level*", "rm -rf shots/*.png", "rm -rf *", "rm -rf ./*", "rm -rf .g*")

    def test_a_folder_change_that_may_fail_leaves_the_place_unknown(self) -> None:
        self._write("levels/draft.txt")
        self.assert_denied("cd missing; rm -rf levels", "cd missing || true; rm -rf levels")

    def test_powershell_switches_that_prevent_the_delete_are_respected(self) -> None:
        self._write("levels/draft.txt")
        self.assert_allowed("Remove-Item -Recurse -WhatIf levels", "Remove-Item -Recurse:$false levels")
        self.assert_denied("Remove-Item -Recurse:$true levels", "Remove-Item -Recurse -WhatIf:$false levels")

    def test_a_python_cache_may_go_wherever_it_is(self) -> None:
        self._write("tools/__pycache__/draw.cpython-312.pyc")
        self.assert_allowed("rm -rf tools/__pycache__", "rm -rf tools")
        self._write("tools/draft.txt")
        self.assert_allowed("rm -rf tools/__pycache__")
        self.assert_denied("rm -rf tools")
        self._write("tools/__pycache__/notes.txt")
        self.assert_denied("rm -rf tools/__pycache__")

    def test_a_variable_the_command_sets_is_followed(self) -> None:
        self._write("levels/draft.txt")
        temp = self.root.parent / "temp"
        self.assert_allowed(
            f'S="{temp.as_posix()}"; rm -rf "$S/run1" && mkdir -p "$S/run1"',
            f'S={temp.as_posix()} && D="$S/run1"' + "\nrm -rf ${D}",
        )
        self.assert_denied(
            'S=levels; rm -rf "$S"',
            "S=build; for S in levels notes; do rm -rf $S; done",
            "S=build; read S; rm -rf $S",
            "S=build; S=$(cat list); rm -rf $S",
            "S=build; S+=/../levels; rm -rf $S",
            "S=build echo ok; rm -rf $S",
            'S=""; rm -rf "$S/levels"',
            "S=build; if true; then S=levels; fi; rm -rf $S",
            "S=levels; false && S=build; rm -rf $S",
            "S=build; eval S=levels; rm -rf $S",
            'S="build/old levels"; rm -rf $S',
            "S=build bash -c 'rm -rf levels'",
            "S=build; bash -c 'rm -rf \"$S\"'",
        )

    def test_the_repository_other_folders_and_unseen_targets_are_refused(self) -> None:
        self.assert_denied(
            "rm -rf .", "rm -rf *", "rm -rf .git", "rm -rf .git/refs", "rm -rf ..", "rm -rf /", "rm -rf ~",
            "rm -rf $DIR", "rm -rf $(cat list)", "rm -rf `cat list`", "ls | xargs rm -rf",
            "find . -name old -exec rm -rf {} +", "cd $DIR && rm -rf levels", f"rm -rf '{self.root.parent}/temp'",
            f"rm -rf '{self.root.parent}/another-game'",
        )

    def test_the_folder_holding_the_repository_is_kept_even_in_a_temporary_one(self) -> None:
        with mock.patch.object(guard_bash, "_temp_roots", return_value=[self.root.parent.parent]):
            self.assert_denied("rm -rf ..", f"rm -rf '{self.root.parent}'")
            self.assert_allowed(f"rm -rf '{self.root.parent}/another-game'")

    def test_a_worktree_is_judged_by_its_own_files_and_never_deleted_whole(self) -> None:
        self._git("worktree", "add", "-q", ".claude/worktrees/one", "-b", "one")
        worktree = self.root / ".claude" / "worktrees" / "one"
        self.assertIsNone(self._reason("rm -rf levels", worktree))
        self.assertIsNone(self._reason("rm -rf build", worktree))
        self.assertIsNotNone(self._reason("rm -rf .", worktree))
        self.assertIsNotNone(self._reason("rm -rf .claude/worktrees/one"))
        (worktree / "levels" / "draft.txt").write_text("draft", encoding="utf-8")
        self.assertIsNotNone(self._reason("rm -rf levels", worktree))

    @unittest.skipUnless(os.name == "nt", "Git Bash paths")
    def test_git_bash_paths_are_understood(self) -> None:
        self._write("levels/draft.txt")
        root = self.root.as_posix()
        self.assert_allowed("rm -rf /tmp/run1", f"rm -rf /{root[0].lower()}{root[2:]}/notes")
        self.assertIn("draft.txt", self._reason(f"rm -rf /{root[0].lower()}{root[2:]}/levels") or "")

    def test_powershell_paths_with_backslashes_are_judged(self) -> None:
        self._write("levels/draft.txt", "levels/deep/one.txt")
        payload = {
            "tool_name": "PowerShell", "cwd": str(self.root),
            "tool_input": {"command": "Remove-Item -Recurse levels\\deep"},
        }
        stream = io.StringIO()
        with mock.patch.object(guard_bash, "repo_root", return_value=self.root), mock.patch.object(
            sys, "stdin", io.StringIO(json.dumps(payload))
        ), redirect_stdout(stream):
            guard_bash.main()
        self.assertIn("levels/deep", stream.getvalue())


class ProtectedBranchTests(unittest.TestCase):
    """A push with no refspec targets the checked-out branch, so resolve it."""

    def _repo(self, branch: str) -> Path:
        root = Path(tempfile.mkdtemp()).resolve()
        for arguments in (
            ["init", "-q", "-b", branch],
            ["-c", "user.email=test@example.com", "-c", "user.name=test", "commit", "-q", "--allow-empty", "-m", "base"],
        ):
            subprocess.run(["git", *arguments], cwd=root, check=True, capture_output=True)
        return root

    def test_moving_to_main_in_the_same_command_counts(self) -> None:
        root = self._repo("feature/x")
        for command in (
            "git switch main && git commit -m x", "git checkout main; git merge feature/x", "git checkout main && git push",
            "git switch main && git checkout -- notes.txt && git commit -m x",
            "if true; then git switch main; git commit -m x; fi", 'bash -c "git switch main && git commit -m x"',
        ):
            with self.subTest(command=command):
                self.assertIsNotNone(guard_bash.reason_for(command, root))
        for command in (
            "git switch --detach main && git commit -m x", """bash -c 'echo "$1"' _ 'x; git push origin main'""",
            "git checkout main -- notes.txt && git commit -m x", "git checkout -b feature/y main && git commit -m x",
            "git switch main && git pull && git switch -c feature/z && git commit -m x",
        ):
            with self.subTest(command=command):
                self.assertIsNone(guard_bash.reason_for(command, root))

    def test_bare_force_push_is_denied_on_a_protected_branch(self) -> None:
        for branch in ("main", "master"):
            with self.subTest(branch=branch):
                self.assertIsNotNone(guard_bash.reason_for("git push --force", self._repo(branch)))

    def test_bare_force_push_is_allowed_on_a_feature_branch(self) -> None:
        self.assertIsNone(guard_bash.reason_for("git push --force", self._repo("feature/route-map")))

    def test_head_refspec_follows_the_checked_out_branch(self) -> None:
        self.assertIsNotNone(guard_bash.reason_for("git push -f origin HEAD", self._repo("main")))
        self.assertIsNone(guard_bash.reason_for("git push -f origin HEAD", self._repo("feature/x")))

    def test_unresolvable_branch_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            self.assertIsNotNone(guard_bash.reason_for("git push --force", Path(directory)))

    # --- Agents never commit to main -----------------------------------

    def test_committing_on_a_protected_branch_is_denied(self) -> None:
        for branch in ("main", "master"):
            with self.subTest(branch=branch):
                self.assertIsNotNone(guard_bash.reason_for('git commit -m "x"', self._repo(branch)))

    def test_committing_on_a_feature_branch_is_allowed(self) -> None:
        self.assertIsNone(
            guard_bash.reason_for('git commit -m "x"', self._repo("feature/crew-generator"))
        )

    # --- Worktrees: the branch that matters is the session's, not the root's ---
    #
    # `root` comes from repo_root(), which prefers CLAUDE_PROJECT_DIR -- the
    # primary checkout. A worktree session runs somewhere else entirely, and the
    # primary checkout is usually sitting on main while it does. Resolving HEAD
    # from `root` denied every commit a worktree session tried to make, which is
    # what these two pin: the branch that decides is the one the command will
    # actually run on.

    def test_a_worktree_on_a_feature_branch_may_commit_while_the_root_is_on_main(self) -> None:
        self.assertIsNone(
            guard_bash.reason_for(
                'git commit -m "x"', self._repo("main"), self._repo("feature/spyglass")
            )
        )

    def test_a_worktree_on_main_is_still_denied_however_the_root_sits(self) -> None:
        self.assertIsNotNone(
            guard_bash.reason_for(
                'git commit -m "x"', self._repo("feature/spyglass"), self._repo("main")
            )
        )

    def test_every_commit_authoring_subcommand_is_denied_on_main(self) -> None:
        root = self._repo("main")
        for command in (
            "git commit --amend --no-edit",
            "git merge origin/feature/x",
            "git revert 073f389",
            "git cherry-pick 073f389",
            "git rebase origin/main",
            "git am patch.mbox",
        ):
            with self.subTest(command=command):
                self.assertIsNotNone(guard_bash.reason_for(command, root))

    def test_pull_stays_allowed_on_main(self) -> None:
        """Pulling is how main stays current before an agent branches off it."""
        root = self._repo("main")
        self.assertIsNone(guard_bash.reason_for("git pull --ff-only origin main", root))
        self.assertIsNone(guard_bash.reason_for("git fetch origin", root))

    def test_the_bare_push_that_slipped_through_is_now_denied(self) -> None:
        """Regression: an ordinary `git push` while on main was allowed, because
        only *force*-pushing a protected branch was ever checked. That is how
        073f389 reached origin/main without a branch or a pull request."""
        self.assertIsNotNone(guard_bash.reason_for("git push", self._repo("main")))

    def test_pushing_a_protected_destination_is_denied_from_anywhere(self) -> None:
        root = self._repo("feature/x")
        for command in (
            "git push origin main",
            "git push origin HEAD:main",
            "git push origin feature/x:refs/heads/master",
            "git push --all origin",
            "git push --mirror origin",
        ):
            with self.subTest(command=command):
                self.assertIsNotNone(guard_bash.reason_for(command, root))

    def test_pushing_a_feature_branch_stays_allowed(self) -> None:
        root = self._repo("feature/crew-generator")
        for command in (
            "git push",
            "git push -u origin feature/crew-generator",
            "git push origin HEAD",
        ):
            with self.subTest(command=command):
                self.assertIsNone(guard_bash.reason_for(command, root))

    def test_pushing_a_feature_branch_while_sitting_on_main_stays_allowed(self) -> None:
        """The destination is what matters, not where HEAD happens to be."""
        self.assertIsNone(
            guard_bash.reason_for("git push origin feature/crew-generator", self._repo("main"))
        )


class CheckEditTests(unittest.TestCase):
    def test_touched_files_are_each_checked_once_and_must_exist(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            for name in ("a.txt", "b.txt"):
                (root / name).write_text(name, encoding="utf-8")
            payload = {"tool_response": {"filePaths": ["b.txt", "missing.txt", "a.txt", "a.txt"]}}
            self.assertEqual(check_edit.touched_files(payload, root), [root / "a.txt", root / "b.txt"])

    def test_the_engine_part_answers_the_shared_hooks(self) -> None:
        self.assertIn("build", engine.GENERATED_DIRS)
        self.assertIsNone(engine.protection_reason("docs/gdd.md"))
        self.assertIsNone(engine.command_reason("git status", REPO_ROOT))
        self.assertEqual(engine.check_files([], REPO_ROOT), [])
        self.assertEqual(engine.check_staged([], REPO_ROOT), [])

    def test_local_setting_is_one_trimmed_line_or_none(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.assertIsNone(hook_common.local_setting(root, "tool"))
            (root / ".agents" / "local").mkdir(parents=True)
            (root / ".agents" / "local" / "tool").write_text("  /opt/tool \n", encoding="utf-8")
            self.assertEqual(hook_common.local_setting(root, "tool"), "/opt/tool")


@unittest.skipIf(shutil.which("bash") is None, "bash is not available")
class RunnerTests(unittest.TestCase):
    """run.sh picks a working Python, caches it, and passes the hook's stdin through."""

    def _project(self, directory: str) -> Path:
        hooks = Path(directory) / ".agents" / "hooks"
        hooks.mkdir(parents=True)
        shutil.copy(HOOKS / "run.sh", hooks / "run.sh")
        (hooks / "echo_hook.py").write_text(
            "import sys\nsys.stdout.write('ran:' + sys.stdin.read())\n", encoding="utf-8"
        )
        return hooks

    def _run(self, hooks: Path, env: dict[str, str]) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            # The resolved path: on Windows, a bare "bash" from Python starts WSL's bash in System32.
            [str(shutil.which("bash")), (hooks / "run.sh").as_posix(), "echo_hook.py"],
            input="payload", capture_output=True, text=True, env={**os.environ, **env},
        )

    def test_runs_the_hook_with_stdin_and_caches_the_interpreter(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            hooks = self._project(directory)
            result = self._run(hooks, {"PYTHON": Path(sys.executable).as_posix()})
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout, "ran:payload")
            self.assertTrue((hooks.parent / "local" / "python").read_text(encoding="utf-8").strip())

    def test_a_cached_interpreter_is_used_first(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            hooks = self._project(directory)
            (hooks.parent / "local").mkdir()
            (hooks.parent / "local" / "python").write_text(Path(sys.executable).as_posix() + "\n", encoding="utf-8")
            result = self._run(hooks, {"PYTHON": "definitely-not-a-python"})
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout, "ran:payload")


GREEN = [{"__typename": "CheckRun", "name": "test", "status": "COMPLETED", "conclusion": "SUCCESS"}]


class MergeGuardTests(unittest.TestCase):
    """`gh pr merge` into main needs the policy and green CI."""

    def _root(self, directory: str, allowed: bool | None) -> Path:
        root = Path(directory)
        if allowed is not None:
            (root / ".agents").mkdir()
            (root / ".agents" / "merge-policy.json").write_text(
                json.dumps({"agent_merges_to_main": allowed}), encoding="utf-8"
            )
        return root

    def _reason(self, command: str, allowed: bool | None, pr: dict | None) -> str | None:
        with tempfile.TemporaryDirectory() as directory:
            root = self._root(directory, allowed)
            result = mock.Mock(returncode=1 if pr is None else 0, stdout=json.dumps(pr or {}), stderr="")
            with mock.patch.object(merge_guard, "run", return_value=result) as run_mock:
                reason = merge_guard.merge_reason(command, root)
                self.last_command = run_mock.call_args[0][0] if run_mock.call_args else None
                return reason

    def _pr(self, **changes: object) -> dict:
        pr = {"baseRefName": "main", "statusCheckRollup": GREEN}
        pr.update(changes)
        return pr

    def test_finds_gh_pr_merge_with_env_prefixes_and_chains(self) -> None:
        self.assertEqual(merge_guard.gh_pr_merges("GH_TOKEN=x gh pr merge 12 --merge && echo ok"), [["12", "--merge"]])
        self.assertEqual(merge_guard.gh_pr_merges("gh -R owner/game pr merge 12"), [["-R", "owner/game", "12"]])
        self.assertEqual(merge_guard.gh_pr_merges("if true; then gh pr merge 12; fi"), [["12"]])
        self.assertEqual(merge_guard.gh_pr_merges("gh pr view 12; git status"), [])
        self.assertEqual(merge_guard.gh_pr_merges("echo 'gh pr merge 3'"), [])

    def test_target_skips_option_values(self) -> None:
        self.assertEqual(merge_guard.merge_target(["--body", "x", "-R", "o/r", "42", "--merge"]), ("42", "o/r"))
        self.assertEqual(merge_guard.merge_target(["--repo=o/r", "--squash"]), (None, "o/r"))

    def test_allows_a_green_merge_under_the_policy(self) -> None:
        self.assertIsNone(self._reason("gh pr merge 7 --merge --delete-branch", True, self._pr()))
        self.assertEqual(self.last_command[:4], ["gh", "pr", "view", "7"])

    def test_refuses_merges_to_main_without_the_policy(self) -> None:
        for allowed in (None, False):
            with self.subTest(allowed=allowed):
                self.assertIn("owner's job", self._reason("gh pr merge 7", allowed, self._pr()))

    def test_allows_merges_into_another_branch_without_the_policy(self) -> None:
        self.assertIsNone(self._reason("gh pr merge 7", None, self._pr(baseRefName="feature/x")))

    def test_refuses_failing_pending_or_missing_checks(self) -> None:
        cases = {
            "failure": [{"__typename": "CheckRun", "name": "test", "status": "COMPLETED", "conclusion": "FAILURE"}],
            "running": [{"__typename": "CheckRun", "name": "test", "status": "IN_PROGRESS", "conclusion": ""}],
            "pending status": [{"__typename": "StatusContext", "context": "ci", "state": "PENDING"}],
            "none": [],
        }
        for label, rollup in cases.items():
            with self.subTest(label):
                self.assertIn("CI", self._reason("gh pr merge 7", True, self._pr(statusCheckRollup=rollup)))

    def test_admin_and_unreadable_pull_requests_are_refused(self) -> None:
        self.assertIn("--admin", self._reason("gh pr merge 7 --admin", True, self._pr()))
        self.assertIn("--admin", self._reason("gh pr merge 7 --admin=true", True, self._pr()))
        self.assertIn("--admin", self._reason("gh -R owner/game pr merge 7 --admin", True, self._pr()))
        self.assertIn("couldn't read", self._reason("gh pr merge 7", True, None))

    def test_commands_without_a_merge_never_call_gh(self) -> None:
        self.assertIsNone(self._reason("git status && gh pr list", True, self._pr()))
        self.assertIsNone(self.last_command)


class PreCommitTests(unittest.TestCase):
    def test_only_git_commit_is_selected(self) -> None:
        self.assertTrue(pre_commit_lint.is_git_commit("git commit -m test"))
        self.assertTrue(pre_commit_lint.is_git_commit("echo ok && git.exe commit"))
        self.assertFalse(pre_commit_lint.is_git_commit("git status"))
        self.assertFalse(pre_commit_lint.is_git_commit("echo 'git commit'"))
        self.assertFalse(pre_commit_lint.is_git_commit("echo git commit"))
        self.assertFalse(pre_commit_lint.is_git_commit('python -c "print(\'git commit\')"'))

    def test_environment_prefixed_and_indented_commits_are_selected(self) -> None:
        """The gate is the only thing enforcing lint and mirror freshness."""
        for command in (
            "GIT_EDITOR=true git commit -m test",
            "env FOO=1 git commit",
            "env -u GIT_EDITOR git commit",
            "git -c safe.directory=* commit -m test",
            "  git commit -m test",
            "\tgit commit --amend",
            "Write-Output ok\ngit commit -m test",
        ):
            with self.subTest(command=command):
                self.assertTrue(pre_commit_lint.is_git_commit(command))

    @mock.patch.object(pre_commit_lint, "run")
    def test_skill_check_operational_error_fails_open(self, run_mock: mock.Mock) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            script = root / ".agents" / "scripts" / "sync_skills.py"
            script.parent.mkdir(parents=True)
            script.write_text("", encoding="utf-8")
            run_mock.return_value = mock.Mock(returncode=2, stdout="", stderr="unavailable")
            self.assertIsNone(pre_commit_lint.check_skill_sync(root))

    @mock.patch.object(pre_commit_lint, "run")
    def test_skill_drift_blocks(self, run_mock: mock.Mock) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            script = root / ".agents" / "scripts" / "sync_skills.py"
            script.parent.mkdir(parents=True)
            script.write_text("", encoding="utf-8")
            run_mock.return_value = mock.Mock(returncode=1, stdout="stale", stderr="")
            self.assertEqual(pre_commit_lint.check_skill_sync(root), "stale")


class SkillSyncTests(unittest.TestCase):
    def test_banner_is_after_frontmatter(self) -> None:
        generated = sync_skills.inject_banner("---\nname: sample\n---\n\n# Title\n", ".claude/skills/sample/SKILL.md")
        self.assertIn("---\n\n> GENERATED MIRROR", generated)
        self.assertTrue(generated.endswith("# Title\n"))

    def test_invalid_source_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            sync_skills.inject_banner("# Missing frontmatter\n", "source")

    def test_invalid_source_returns_drift_exit_code(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / ".claude" / "skills" / "invalid" / "SKILL.md"
            source.parent.mkdir(parents=True)
            source.write_text("# Missing frontmatter\n", encoding="utf-8")
            with mock.patch.object(sync_skills, "repo_root", return_value=root), mock.patch.object(
                sys, "argv", ["sync_skills.py", "--check"]
            ):
                self.assertEqual(sync_skills.main(), 1)

    def test_missing_source_returns_operational_exit_code(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            with mock.patch.object(sync_skills, "repo_root", return_value=root), mock.patch.object(
                sys, "argv", ["sync_skills.py", "--check"]
            ):
                self.assertEqual(sync_skills.main(), 2)


class RegistrationTests(unittest.TestCase):
    @unittest.skipUnless((REPO_ROOT / ".codex").is_dir(), "this project doesn't use Codex")
    def test_codex_registration_has_exact_shared_entrypoints(self) -> None:
        hooks_path = REPO_ROOT / ".codex" / "hooks.json"
        data = json.loads(hooks_path.read_text(encoding="utf-8"))
        commands = [
            hook["command"]
            for groups in data["hooks"].values()
            for group in groups
            for hook in group["hooks"]
        ]
        entrypoints = [command.split()[-1] for command in commands]
        self.assertCountEqual(entrypoints, [
            "protect_paths.py",
            "guard_bash.py",
            "pre_commit_lint.py",
            "check_edit.py",
        ])
        for command in commands:
            self.assertIn("safe.directory=*", command)
            self.assertIn("/.agents/hooks/run.sh", command)

    def test_claude_registration_has_exact_shared_entrypoints(self) -> None:
        settings_path = REPO_ROOT / ".claude" / "settings.json"
        data = json.loads(settings_path.read_text(encoding="utf-8"))
        hooks = [
            hook
            for groups in data["hooks"].values()
            for group in groups
            for hook in group["hooks"]
        ]
        commands = [hook["command"] for hook in hooks]
        entrypoints = [command.split()[-1] for command in commands]
        self.assertCountEqual(entrypoints, [
            "protect_paths.py",
            "guard_bash.py",
            "pre_commit_lint.py",
            "check_edit.py",
        ])
        for hook in hooks:
            self.assertEqual(hook["shell"], "bash")
            self.assertIn('$CLAUDE_PROJECT_DIR/.agents/hooks/run.sh', hook["command"])
        shells = [group["matcher"] for group in data["hooks"]["PreToolUse"] if "guard_bash.py" in str(group)]
        self.assertEqual(shells, ["Bash|PowerShell"])

    @unittest.skipUnless((REPO_ROOT / ".omp").is_dir(), "this project doesn't use omp")
    def test_omp_bridge_runs_the_shared_entrypoints(self) -> None:
        text = (REPO_ROOT / ".omp" / "hooks" / "pre" / "project-safeguards.ts").read_text(encoding="utf-8")
        self.assertIn('".agents", "hooks", "run.sh"', text)
        for entrypoint in ("protect_paths.py", "guard_bash.py", "pre_commit_lint.py", "check_edit.py"):
            self.assertIn(f'"{entrypoint}"', text)
        config = (REPO_ROOT / ".omp" / "config.yml").read_text(encoding="utf-8")
        self.assertIn("enableAgentsProject: false", config)


if __name__ == "__main__":
    unittest.main()
