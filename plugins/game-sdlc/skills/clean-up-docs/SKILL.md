---
name: clean-up-docs
description: Make a game project's documents true and short again, so old text doesn't steer agents or block new ideas — check the agent instructions, status file, GDD, traps and any decision records against the game and the owner's rulings, delete what's stale or repeated on the board, and flag rules that decide creative matters. Use when the user asks to clean up, tidy, shorten or reconcile the docs, or says the documents are out of date or getting in the way. Also when a project's documents name docs-cleanup, which this replaces.
argument-hint: "Optional: the area or documents to clean up; everything if you leave it out"
---

# Clean up the docs

Documents for agents go bad in one way: they grow, they describe things that are gone, and old sentences turn into rules
nobody decided. Agents then quote them back at the owner.

Two things decide every edit:

- **The owner beats the documents, and the game beats them about what exists.** What disagrees with either is out of
  date.
- **Rules protect the repository, not a taste.** How to branch, test and store data can be a rule. Who speaks, what a
  screen looks like and what the player may learn when are the owner's to change any day.

## What belongs where

One fact, one place. Everywhere else, delete it or link to it.

| Place | Holds | Doesn't hold |
|---|---|---|
| **The board**, if there is one | What there is to do, and where it stands | |
| `docs/current-status.md` | The few facts that neither the board nor the game shows, such as a system switched off on purpose or how many tests should run | Tasks, epics and their statuses, unless there's no board. What the game contains. History |
| `AGENTS.md` | Rules every session needs | Anything one kind of work needs: link to it |
| `docs/GDD.md` | What the game should become, with markers that are true | How it's built |
| `docs/traps.md` | What fails here without saying so | What a newer version fixed |
| `docs/adr/`, if the project keeps decision records | Why a decision that still holds was made | A reversed decision that reads as if it held |

Every session pays for the files it loads by itself: `AGENTS.md`, `CLAUDE.md` and what they pull in with `@`, like the
status file. Start there. `AGENTS.md` may give a limit for them.

## Do it

1. **Read the documents, then check them** against the game, the board and the owner's rulings in the issues. Before you
   take a task out of a document, find it on the board. If it isn't there, put it there first (`track-issues`).
2. **Delete before you reword.** What's gone from the game goes from the documents, with no "formerly". Git has the history.
3. **Ask, don't guess,** when a document and the game disagree and it could be the game that's wrong.
4. **Flag rules that decide creative matters.** Quote each one and propose what's left when only the protection stays:
   "scenes are data files with text keys" instead of "the story must be easy to miss". The owner decides.

Asking for the clean-up covers its branch, its commits and its pull request. Tell the owner what's shorter, with the word count before and after for the
files every session loads, what you moved to the board, and what needs their answer.
