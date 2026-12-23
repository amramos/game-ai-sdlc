---
name: track-issues
description: Keep the game's issue board (Linear, or GitHub Issues) in step with the work — create a ticket or an epic, turn an agreed spec into issues, read the owner's rulings in the comments before building, move statuses as work lands, and close or reorganise issues when the owner says so. Use whenever a session names an epic, feature or ticket, when a spec is agreed, when tracked work changes state, and when the user asks to add, move, close, list or tidy tickets. Also when a project's documents name issue-tracking, which this replaces.
argument-hint: "Optional: the ticket, epic or spec, and what to do with it"
---

# Track issues

**The board says what there is to do and where it stands. The repository says what the game is:** its GDD and its
agreed specs. Neither repeats the other. If an issue and its spec disagree about what to build, the later ruling from
the owner is right: correct the other one.

`AGENTS.md` says which board the project uses. If it doesn't, look for a connected tracker and at the repository's
GitHub Issues, ask the owner once, and add the line. When a project first gets a board, move the tasks in its status file there.

## What the owner asks for

Do it. "Put a ticket in for this", "create the epics for the next act", "close this one", "move it to Done": their
words are the approval, and an epic can start with no features in it. Before creating anything, check that it isn't
there already. A small thing is a ticket by itself, in the backlog unless they say otherwise. Say what you changed, with a link to
each issue.

Renaming, merging, deleting or cancelling issues they didn't mention is theirs to decide: suggest it.

## Epics and features

- **A feature** is the smallest thing with a status of its own. Anything smaller is a line in its checklist.
- **An epic** holds the features of one agreed spec, or of one goal the owner named.

**From an agreed spec:** agreeing to it covers creating its issues, and so does asking for an assumed one to be
built. A spec with parts becomes an epic, with the promise, the finish level and a link to the spec, and one feature
per part in the spec's order, with that part's checks as its checklist and its play stop if it has one. A spec without
parts becomes one feature. Write the ids back into the spec.

**From the housekeeping baseline:** the GDD's line covers these too
([housekeeping-baseline.md](../design-and-scope/housekeeping-baseline.md)). *Build* or *backlog* makes one epic with a
feature for each item that applies, its *done when* as the checklist, and the struck items with their reasons in the
epic's description. *Backlog* puts them in the backlog. *Not built* makes nothing, and an item still *waiting* gets no
feature until it's settled. Only the owner strikes an item: cancel its feature with their reason, and update the
GDD's line.

## Before building

Find the issue and **read its comments before the code**. They hold what the owner ruled in earlier sessions, and are
often newer than the spec. Search by id or title; never guess an id.

## Statuses

| Status | When |
|---|---|
| In Progress | Work on it starts |
| In Review | A feature: it's built and its checks have run. An epic: all its features are there |
| **Done** | **The owner says so,** or merges a pull request that closes it |

Done means the owner accepted it, so without their word, finished work waits in In Review. With it, move it, and don't
ask again.

**In Linear, closing or cancelling the last open child can close its parent too,** and then that one's parent. Note the
parents' statuses first, look again afterwards, and put back any the owner didn't ask to close.

## Pull requests

End the description with a line for each kind: `Closes ABC-12, ABC-13` for issues this finishes, and `Ref ABC-10` for
ones it only moves forward. When you're allowed to merge it yourself, use `Ref` for all of them: nobody has played it
yet, and `Closes` would mark it Done. After a merge, check that the statuses moved.

## Comments

Write what git can't show: a ruling in the owner's words with its reason, a finding with its numbers, or a deferral
with a link to the issue that has the work now.

## When it doesn't work

- **You can't reach the board:** say so once, go on with the work, and end with the list of changes it still needs.
- **No matching issue:** say what you searched for and offer to create it.
- **Other agents use the same board:** look again right before creating something, and leave alone what another one has
  In Progress.

## On GitHub Issues

An epic is an issue labelled `epic`, with its features as sub-issues labelled `feature` (`gh api`). *In Progress* and
*In Review* are the labels `in-progress` and `in-review`, or a project board's columns. *Done* is closed. In a pull
request, repeat the word for each issue: `Closes #12, closes #13`.
