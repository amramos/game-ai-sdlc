# Hooks

Python scripts, standard library only, that Claude Code, Codex and omp all run through `run.sh`, which
finds a working Python and remembers it in `.agents/local/python`.

| Script | When | What it does |
|---|---|---|
| `protect_paths.py` | before an edit | Refuses git's files, the hook registrations, generated and vendored files |
| `guard_bash.py` | before a command | Refuses a commit or push to `main`, a force-push to it, a hard reset, an agent's merge the policy or CI doesn't allow (`merge_guard.py`), and a recursive delete that couldn't be undone |
| `pre_commit_lint.py` | before a commit | Checks the staged files and the Codex skill copies |
| `check_edit.py` | after an edit | Checks the edited files, and tells the agent what's wrong |

`engine.py` holds everything that depends on the engine. The rest never does.

They are a safety net against mistakes, not a security boundary: a tool that's missing, or a request they
can't read, is let through. Test them with `python -m unittest discover -s .agents/tests`.

If a broken registration blocks every command, repair it in a terminal outside the agent, then start a
new session.
