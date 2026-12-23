---
name: setup-project
description: Set up the game's repository so agents can build in it safely — reuse the engine and tools already on this machine, show one list of everything it will do, and after one yes create the project with its rules, safeguards, tests, dev mode and release workflow, prove it with a real export, and put it on GitHub. Godot is built in and tested; another engine gets the shared part, and the rest is worked out with the owner. Use after design-and-scope, or when the user asks to set up, create or scaffold a game project or repository.
argument-hint: "Optional: the folder for the new project"
---

# Set up the project

The result is a repository where building can start: the engine runs, the safeguards are on, the tests
pass, a real export starts, and the dev mode opens on one key.

**Do it, or leave it to the skill that needs it.** The owner gives one yes and gets a working project, not
a list of chores. itch.io, for one, belongs to `release-build`.

## 1. Look first

Work these out yourself. The owner is asked nothing yet.

- **The game:** read the GDD (`docs/GDD.md` or `GDD.md`), the prototype notes and the style guide it names.
  With no GDD, offer `design-and-scope`; if they'd rather go ahead, the list's first lines are the pitch and
  the platforms, as you understand them.
- **The engine:** the GDD's. If it doesn't say, recommend Godot. Read `engines/<engine>/engine.md`
  ([Godot](engines/godot/engine.md)). An engine without a folder there: §6.
- **What's installed:** as the engine's page says. **Reuse it.** Download only what is really missing, and
  mention a newer version without switching to it.
- **The owner's other game projects:** where they live, whose they are on GitHub, which board their issues are
  on, which agents they're set up for, and whether those may merge. Follow their habit.
- **The machine:** Git, Python and `gh auth status`. With no other project to go by, include each of Claude
  Code, Codex and omp that's installed.
- **Where the documents disagree,** such as a GDD that still calls the look open when the style guide has
  settled it. The later ruling of the owner's wins; the fix is a line in the list.

## 2. One list, one yes

Show everything you'll do as **one short list, with the choice you made in each line and why** when it isn't
obvious. The owner says yes, or changes a line. For example:

> 1. **Folder:** `games/lantern-post`, beside your others, named after the working title.
> 2. **Engine:** Godot 4.7.1, already installed with its export templates. Nothing to download.
> 3. **Tests:** GUT 9.7.1, copied from one of your projects.
> 4. **Display:** 1920×1080, smooth scaling, because the look is painted.
> 5. **Plays on:** Windows and web, with mouse, keyboard and gamepad (what the whole game will need, not only the
>    first version). A Linux build is made too, only to test each release.
> 6. **Agents:** Claude Code and Codex. They may not merge into `main`; you do.
> 7. **GitHub:** private repository `lantern-post`. The setup becomes `main` once it's proven, then I push it and
>    protect `main` if your plan allows it.

- **Every download is its own line,** with its source and size. That includes the engine's code for a look that came
  from the style catalog, when `docs/art/style/` won't have it (`browse-styles` §3).
- **A game that needs made art gets a line for its tools:** the ones its style guide names, then their saved preference,
  then a suggestion (`lock-the-look`'s `art-tools.md`). **A 3D game on a computer without Blender** also gets
  Blender as a line: free, to model with. Say so if the guide or their preference already covers the modelling.
- **Agent merges:** propose what their other projects do, and otherwise no. `build-and-prove` can ask later.
- **The housekeeping baseline** (saving, settings, pause and the rest) is settled by the GDD's Scope
  section. Only a GDD without that line adds one here, with the default `design-and-scope`'s
  `housekeeping-baseline.md` gives for its scope. If it becomes issues, the line says on which board.
- **Last, what only they can do,** if anything: signing in with `gh auth login`, or installing Git or Python,
  with the exact command.

Nothing is created or downloaded before the yes, and nothing outside the list after it. Never change
system settings or their `PATH`. If they're away and asked you to go ahead, the list is what you record
as assumed; downloads, and anything on GitHub, wait for them.

**The folder already has a project?** Work on a branch of it, `setup/project`, and finish with a pull request (§5).
Add what's missing, list each file you'd replace, and replace none of
them without a yes.

## 3. Create it

1. **History first,** in a new folder: `git init -b setup/project`, then copy the GDD, if there is one, to `docs/GDD.md` and commit it
   alone. There is no `main` until all of this is proven (§5).
2. **Fill the template.** Write a values file outside the project and run
   `python <skill>/scripts/instantiate.py --engine <engine> --target <folder> --values <file>`. It stops,
   writing nothing, and names any value that's missing. The shared ones:
   - `GAME_TITLE`, `PITCH`, `PLATFORMS`, `DATE`, and `PILLARS`: each pillar's name and line from the GDD, in
     its words, as a numbered list without the test questions. With no pillars: "None yet; the first
     `plan-and-agree` settles them.";
   - `AGENT_MERGES`: `true` or `false`;
   - `NEXT_STEP` (§5), and `TEST_BASELINE`: "Not run yet." until §4 gives the real numbers: the tests and
     scripts that passed, and the versions.
3. **Bring the rest of the design in:** the prototype it names, with its notes, to `docs/prototype/`; the
   look's folder (`prototypes/<slug>/art/`) to `docs/art/`, with the prototype it was played in and whatever
   that loads. A look from the style catalog gets the engine's code now. Point the documents at the copies, take out mentions of files that stayed behind, and open each
   copy in a browser: it starts, with no errors. Leave `prototypes/` where it is, since it may hold other
   games; if that's inside this folder, keep it out of git and out of the engine's import.
4. **The engine's own steps,** from its page.
5. **Remove the files of clients they don't use:** `.codex/` and `.omp/`, and their mention in
   `AGENTS.md`. Claude Code's stay: omp reads them too.
6. `python .agents/scripts/sync_skills.py --write`, for the copies Codex reads.

## 4. Prove it

Run every command on the engine's page, and `python -m unittest discover -s .agents/tests`, and **look at the
screenshot.** All of it passes before any of it becomes `main`. What this machine can't run is said, never
counted as passed.

## 5. Finish

1. Commit, then `git branch -m main`: the proven branch becomes `main`. A project that already had a `main` gets a
   pull request instead. If your own permissions stop a step here, leave it and give the owner the command.
2. **GitHub:** `gh repo create <name> --private --source . --push`, then
   `gh repo edit --delete-branch-on-merge`. Protect `main` (a pull request with no approvals needed, and the
   `test` check passing). Free plans refuse that on a private repository: the project's own hooks still keep
   agents off `main`, so say it in a line and go on.
3. **Watch the first CI run finish.** If it fails, fix it on a branch.
4. **The housekeeping baseline,** if the GDD says build or backlog: `track-issues` makes its epic. With no
   board, write it in `docs/current-status.md` as owed.
5. **For Codex,** run this package's `scripts/install_codex.py --check`, and say so if the skills are out of date.

Then tell the owner, in a few lines: it works, how to open it, what **F1** (or the engine's key) does, and
anything skipped or not proven. Offer one next step:

- `lock-the-look`, if there's no `docs/art/` and the game needs a look;
- otherwise **`plan-and-agree`** for the first version the GDD names. They can answer its questions, or have
  it work while they're away.

The next step needs only the repository, so suggest a fresh session.

## 6. An engine without a folder here

Unity, Unreal, a web game: **say plainly that this skill hasn't been tried with it,** and that the first project will
take longer. If they're still choosing, say what matters for working with agents: scenes and data
stored as text, and tests and exports that run from the command line. Unreal keeps most of its scenes in binary
files, which agents can't read or compare.

If they go ahead:

1. Run `instantiate.py` without `--engine`. That brings the rules, the hooks, the CI and release workflows.
   It asks for the engine's parts (`ENGINE_RULES`, `ENGINE_CI` and so on): use
   [Godot's](engines/godot/fragments/) as the example of what each is for, and the engine's current
   documentation for what goes in.
2. Work through the table at the end of [Godot's page](engines/godot/engine.md) with them, and supply each
   thing for this engine. Three matter most: a check after each edit, an export that is proven to start, and
   tests and captures that never open a window on the owner's screen. Godot's `tools/hidden_desktop.py` does that
   for any program on Windows; a web game uses a headless browser.
3. The dev mode has to meet `build-and-prove`'s `dev-mode.md`, above all: real saves are never written, and
   it's proven to be absent from a real export.
4. **List what's still missing** in `docs/current-status.md`, and tell the owner.
