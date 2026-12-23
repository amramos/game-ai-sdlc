---
name: plan-and-agree
description: Plan a feature or change with the owner and end with one short spec they agree to — rounds of questions with recommendations, the feature played through on paper, sketches for layout choices, and the checks that will prove it was delivered. Use when the owner wants to plan, design or think through a feature, mechanic or change before it's built, asks to be questioned about one, wants it planned while they're away, or accepts it as the next step; also when a project's documents name feature-planning or feature-planning-handsoff, which this replaces. Also when the owner changes their mind about something already decided or built, or a project's documents name design-change, which this replaces.
argument-hint: "The feature or change to plan"
---

# Plan and agree

A feature can be well built, pass every test, and still not be the game the owner had in mind. This
closes that gap before anything is built. It ends with **one spec** the owner has read and agreed to,
which `build-and-prove` builds from and is judged against.

The spec says **what the player gets and how we'll know**. How to build it is the builder's choice.

## 1. Size it

| What's asked | What to do |
|---|---|
| Nothing the player would notice is left open | No plan needed: offer `build-and-prove`, which drafts the checks itself |
| One round of questions would settle it | The short way: that round, then a spec with only its state, promise, finish level, decisions, checks and anything to find out first, plus what §4 asks for a new or reworked screen. Agree it as in §7 |
| More than that | Everything below |

**Whatever the size, when how it feels is a real question** (a new mechanic, a changed control or
timing), the first thing built is the smallest version that would answer it, with real input, timing
and feedback. A play stop follows it, before anything that depends on the answer.

## 2. Start from what they want

Read the GDD's pillars and the sections this touches, the owner's earlier rulings, and the game as it
is now. Where the GDD gives no numbers, they're in the game once it's
built, and until then in the prototype's notes it names. A fact the plan depends on that you can't check from here goes in the spec under *Find out
first*. Read their taste profile (`learn-my-taste` §1), and offer to make one if there is none.

Before any question about details, settle with the owner:

- **The promise:** what's different for the player afterwards.
- **The finish level:** blockout, playable or game-ready
  ([checks-and-report.md](../build-and-prove/checks-and-report.md) defines them). Always ask: it changes
  the cost more than anything else here.
- **What stays as it is, what goes away, and what's out of scope.**
- **The cost,** said once: earlier rulings, content or work this undoes.

**When they're changing their mind,** the request is the new ruling. The GDD, decision records and old specs then
show what the change costs, never why they can't have it, however firmly they're worded. Name what stops being true: the
documents, the tests, the content, and what's left with no use. Then plan it. Bring up only new facts after that. Rules that
protect the repository still hold, and changing one is a task of its own.

**No pillars yet?** The first round settles them, by `design-and-scope`'s rules for pillars (its §2).

## 3. Ask in rounds

Each decision opens others. A round asks **every question that's ready** and holds back those that
depend on an open one. Keep going until nothing that matters is left open.

- **Number each question and recommend an answer,** worded so that "yes" accepts it. Say which pillar
  it serves.
- **Ask what changes the result:** what the player sees, does, learns or risks; what failure costs;
  what happens on cancelling or coming back later. Leave out what the owner couldn't judge.
- **Look facts up** in the code, the game or the web. Questions are for decisions.
- **Test a broad wish on two or three concrete moments** ("it should feel fair") before it becomes a
  requirement.
- **Two pillars pulling apart** is a question of its own.
- **Something new to the game** goes through `design-and-scope`'s four questions first (its §2, *In, later
  and out*): what it changes, what it weakens, what it brings with it, and what already does its job.
- **Before a round about the pillars, tone, art style, the hook or the interface's identity,** check your
  recommendations against their taste.

For example, in a tower defence game:

```text
3. Where does the next wave's preview appear: in a side panel, or at the path's entrance?
   → At the entrance, three seconds before the wave, so planning happens on the map.
     Serves "Plan before the pressure".
```

## 4. Play it through on paper

Write the shortest complete run of the feature, step by step, as the player lives it: how they come
to it, what they notice, what they choose, what happens, **at least one failure**, and the way back
to the rest of the game. Say where each pillar is felt. Whatever the owner corrects here is a
mistake you didn't build. For something new to their game, or a change to its core, ask them to tell
one moment of it in their own words before you show yours: a mismatch is a question for the next
round.

**Layout choices are shown, never described.** When the options differ in what's on screen, where,
or how it looks, draw two or three side by side over a real capture (or the style frames, or a plain
diagram labelled as one, when there's nothing to draw over), at their fullest content, with "no
change" or the cheapest fix among them and an example from a shipped game. A new or reworked screen
also gets `design-ui`'s short note in the spec, and a game whose menus have no look
picked yet picks it there first.

## 5. Write the spec

Fill in [spec-template.md](spec-template.md), saved where the project keeps its plans
(`docs/plans/<slug>.md`). Keep it to what someone would act on: everything above the checks should
take the owner five minutes, and a decision nobody would argue with doesn't need a row.

- **Every requirement is a check,** written by the rules in
  [checks-and-report.md](../build-and-prove/checks-and-report.md): what someone could see, who judges
  it, and what it leaves out when it only stands in for the promise.
- **Ask how it could pass every check and still be wrong,** then add the check that would catch it.
  Usual ways: feedback nobody notices in play, a tutorial covering for something unclear, a guided step
  that feels like a free choice.
- **A new mechanic has a check that it earns its place:** a move or decision the player wouldn't have
  without it (try it with the mechanic removed: a solver or a bot where the rules can be run
  without a screen, someone playing it where they can't).
- **The housekeeping baseline** ([its list](../design-and-scope/housekeeping-baseline.md): saving,
  rebinding, skipping and so on) gives checks, not questions: the items this touches, unless the GDD's
  baseline line leaves them out. An item it marks *waiting* on this feature is settled here, in that
  line.
- **The first feature that shows the chosen look in the engine** has a check against the style guide's frames:
  the same moment, side by side, looks like the same game. The owner is the judge.
- **A big feature is split into parts,** each something the owner could play, the one most likely to be
  wrong first. Mark each **play stop**, with what to try and what the answer would change.
- **How the owner gets to it.** Say what the [dev mode](../build-and-prove/dev-mode.md) needs for this: a part to
  jump to, what they'd want to change there, and the few numbers they'll probably want to tune. A number the owner already
  set, here or in the prototype, starts from theirs; the others start as your best guess, so don't spend a
  round on them. It gets one check in the list, not a feature of its own.
- **Notes for the builder** hold only what they couldn't find by looking: a trap that already cost time,
  or a technical choice the owner made.

## 6. Have it read once

For a spec with parts, a reversal of an earlier decision, or any spec made with the owner away, ask a
model from **another vendor** to read it. `build-and-prove`'s [review.md](../build-and-prove/review.md)
has the command, and what to use when that vendor can't be reached; the spec needn't be committed for
it. With no reader at all, go on, and tell the owner nobody else has read it.

```text
READ-ONLY: don't edit files. Repository: <checkout>. Read the spec at <path>, and the parts of the GDD
and the game it touches. It hasn't been built. You're looking for what would make the owner reject
the result.
1. What's missing or could be read two ways, that a player would notice?
2. Which checks could pass while the promise is broken? Give the case.
3. What contradicts the game, the GDD or an earlier ruling?
4. For each decision marked "assumed": agree, or a better answer with the reason.
5. As a player meeting this for the first time: what would you misread, and what would annoy you?
Leave out style, and how to build it. At most ten points, worst first. End with exactly one line:
VERDICT: approve or VERDICT: request-changes
```

One read is enough. Fix what's right, and tell the owner what you changed since, because nobody else
has read that. What changes the game for the player goes back to them as a last round.

## 7. Agree

Show the owner the spec, starting with the promise, the finish level and any stand-ins, and ask for a
yes to **the spec**. Praise for an idea isn't that yes. Then, before anything is built:

1. Record rulings where they'll be looked for: mechanics in the GDD. Where one reverses an earlier
   decision, change every place that still says the old thing: the GDD, `AGENTS.md`, the status file, and a decision
   record's own status line if the project keeps those. What's left with no use becomes part of the spec: it goes, or the
   owner keeps it.
2. Put it on the board with `track-issues`, if the project has one.
3. Commit it all on the branch the build will use. Their yes covers that commit; it isn't pushed.
4. If a ruling would hold for their other games too, or additions to their taste profile are waiting, ask about
   them now (`learn-my-taste` §2).

Then offer `build-and-prove`, in a fresh session: it needs the spec, not this conversation. A question
that opens during the build and changes what the player gets comes back here.

*Done when* the owner has said yes to the spec, nothing that matters is open in it, and it's committed.

## When the owner's away

Only when they've said so. Before they go, ask one thing: stop at the spec, or go on to build it?
If they're already gone, stop at the spec.

- **Answer the questions yourself,** as the designer, without writing the rounds out. Mark each answer
  of yours `assumed` with its runner-up: the best answer you turned down. Their own words are still
  `owner`. With no finish level given, assume playable.
- **Never reverse an earlier ruling of theirs** that the request didn't ask to reverse. Plan within it,
  and put the question to them at the end.
- **The read in §6 always happens.** Where it disagrees, you decide, and the other answer becomes the
  runner-up.
- **The state is `assumed`, never `agreed`.** This replaces §7:
  - **Stopping at the spec:** commit it on the branch the build will use, and nothing else. The GDD and
    the board wait for their yes.
  - **Going on to build:** asking for that lets you decide what they left open. Do §7's steps 1 to 3,
    with every line of the GDD, or of another record, that rests on an assumed decision marked assumed, then start
    `build-and-prove` on the spec.
- **Their rulings that would hold for other games** go to their taste profile's proposals (`learn-my-taste` §2).
- **Finish with the assumed decisions,** the ones that would change the game most first, so that's all
  they have to read. Any they overturn is a change to the spec, not an argument.
