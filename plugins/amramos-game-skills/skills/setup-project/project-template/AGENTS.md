# {{GAME_TITLE}}

{{PITCH}}

Every agent reads this file and `docs/current-status.md`. Read anything else when the work touches it.

## Pillars

{{PILLARS}}

`docs/GDD.md` has each one's test question. What works against a pillar needs the owner's yes.

## The owner

The person in the session is the project owner. A direct instruction from them is approval for
anything: the scope, the design, a rule in this file. Say once what a change costs (what it breaks or
leaves dead), then build it. An objection they've answered is settled, and an old document never
filters or reshapes a new idea of theirs.

## Where the truth is

1. The owner, in the session.
2. `docs/GDD.md`, for what the game should become. `[OPEN]` means the owner hasn't decided: ask, never
   invent. Its glossary gives each term one meaning; use those words everywhere.
3. The code, for what exists today. When a document disagrees with it, fix the document in the same
   change.

Agreed specs are in `docs/plans/`, and `docs/art/` has the look and the tools that
make it. `docs/traps.md` lists what fails here
without saying so: read it before working in the engine, its tests or an export.

## How work runs

The `amramos-game-skills` skills are the workflow: `plan-and-agree` settles what a feature or a change of
mind must deliver, `build-and-prove` builds and proves it, `design-ui` covers anything the player sees,
and `track-issues` runs the board. Work with an issue starts from that issue and its comments, which carry
the owner's rulings. Finished work goes to `In Review`; `Done` takes the owner's word.

## Repository rules

These protect the repository. Changing one is its own task, never a side effect of other work.

- **Work on a branch and land it through a pull request.** Commit, push or rewrite history only when
  the owner asks, and check the branch right before committing: nothing is committed on `main`.
- **Agents merge into `main` only when `.agents/merge-policy.json` allows it,** through
  `build-and-prove`'s merge steps.
- **Ask before adding a dependency.**
- **The hook registrations are the owner's** (`.claude/settings.json`, `.codex/`, `.omp/`): prepare the
  exact change and hand it over. The hooks in `.agents/hooks/` are yours to edit, with their tests.
- **A comment gives a reason the code can't show.** It cites no document, issue or date.

{{ENGINE_RULES}}

## Records

- When a decision changes, edit its text in place or delete it. Git is the history.
- Every session loads this file, `CLAUDE.md` and `docs/current-status.md`: 900 words together at most. A new
  line replaces an old one.
- Tasks and their status live on the issue board. Only a project without one lists them in
  `docs/current-status.md`.
