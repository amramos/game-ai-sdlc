# The checks and the report

Two places, so nobody mistakes one for the other:

- **The checks file** is what was agreed. A spec from `plan-and-agree` is one already; otherwise it's
  `docs/plans/<slug>-checks.md`, or wherever the project keeps its plans. It's committed before the
  build and holds no results.
- **The results and the report** go on the pull request. With no pull request to post on, save them
  beside the checks file after the review.

## What a spec must give you

Ask only for what's missing:

1. **The promise:** what's different for the player afterwards, in a sentence or two.
2. **The requirements:** what someone could see, do or measure when it's true.
3. **The finish level** (below).
4. **What's out of scope,** and what must stay as it is.
5. **The decisions already made,** and by whom.

## A good check

- **Someone could see it fail.** "Combat feels better" can't; "a missed parry costs the player their
  next turn" can.
- **It's about the result,** never the code's structure or a file existing.
- **You'd notice if it were missing.** Merge or drop a line nobody would miss, unless the approved plan
  lists it. Never merge two that could have different results.
- **It covers failure too:** cancelling, losing, running out, coming back later, where they apply.
- **It names its judge:** `test`, `capture`, `measured`, `playthrough`, or `owner plays` for feel,
  look and fun. Never dress up one of those as a test. An AI playtester works from screenshots, so
  what's heard is `measured` or `owner plays`.

**Tie each check to its promise.** When a check measures something easier than the promise itself,
mark it as a stand-in and say what it leaves out, even when the plan's own requirement is the
stand-in. The owner accepts that gap by approving the list; on an `assumed` list nobody has, so the
report names it.

**Two checks always come last:** the finish level is met, and nothing else broke (the project's full
test suite passes, apart from failures that the run from before the build shows too).

## Finish levels

| Level | It means |
|---|---|
| **Blockout** | The rules work. Placeholder art, sound and words are fine |
| **Playable** | A new player gets from start to end without help. Placeholders are fine where they don't confuse |
| **Game-ready** | You'd ship it: final art, sound, words and motion in the game's style, on every input and screen size it supports, with no placeholders |

With no level given, ask. If the owner's away, assume **playable**.

## The checks file

```markdown
# <Feature> — checks

**Asked for in:** <plan, issue or message> · **Finish level:** <level>
**Agreed:** <owner, date> | assumed, <date>

**Promise:** <what's different for the player>
**Out of scope:** <…> · **Must stay the same:** <…>

| # | Check | From | Judged by | Stand-in: what it leaves out |
|---|---|---|---|---|
| 1 | <what someone could see, do or measure> | <requirement or decision> | <judge> | <…, or —> |
```

An example row, for a rhythm game that promises "hits feel on the beat, whatever you play through":

`| 3 | Every hit in the recorded run is judged within 30 ms of its sound | R4 | measured | One wired
headset; wireless delay isn't covered |`

## Statuses

| Status | It means |
|---|---|
| `Proven` | Evidence from the final version shows it, and the reviewer agrees |
| `Failed` | The evidence shows it isn't true |
| `Unknown` | Not checked, couldn't be checked, not judged by a reviewer, or the two of you disagree |
| `Not built` | It isn't there |
| `Owner plays` | Built, and only a person can judge it. Say what to try and what to look for |
| `Waived` | The owner dropped it. Quote them, with the date |

A check that's partly true gets the worse status, with what's true and what isn't in its evidence. A
placeholder where the finish level wants the real thing is `Failed`.

## The results

```markdown
**Judged at:** <commit> · **Checks agreed at:** <commit>

| # | Check | Status | Evidence | Reviewer |
|---|---|---|---|---|
| 1 | <short> | <status> | <file, test name, capture or numbers> | <its verdict> |

**Broken on purpose:** <check: what was broken, and that the check failed>
**The reviewer's cases:** <case → result>
**Declined findings:** <finding → reason>
```

## The report

One page: the pull request's description, and your last message.

```markdown
**<Feature>: <delivered | partly delivered | not delivered>. <n> of <total> checks proven.**
<Does the player get what was promised? One or two sentences, with any stand-in that matters.>

**Not proven** (or "Every check is proven")
- <check>: <status> — <why, and what it would take>

**Decided without you**
- <decision> — <the alternative>

**For you to play**
- <where to start (the dev mode's jump, if there is one), what to try, what to look for>

**Reviewed by:** <model and vendor, or why it wasn't another vendor> · **Results:** <link>
```

It's `delivered` only when every check is `Proven`, `Waived` or `Owner plays`, nothing else that was
asked for is missing, and the reviewer agrees the promise is kept, or can only be judged by playing.
The build's story, the agents used and the review rounds stay out unless the owner asks.
