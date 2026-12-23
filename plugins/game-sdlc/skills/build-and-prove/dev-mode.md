# The dev mode

A menu inside the game, for the person making it. It lets them play the part they need to judge, without
playing everything before it. A game that takes hours, or saves its best part for last, can't be judged
without one.

**It can do three things.** Add only what helps the owner try this feature, and reuse what's already there:

- **Jump** to a part: a level, a boss, a day, a scene. They arrive with what a player would usually have by
  then, so the part is judged as it will be met. A part anyone can reach in under a minute needs none.
- **Change** the state: health, money, unlocked abilities, choices made earlier in a story; and switches,
  like taking no damage or running faster.
- **Tune** the numbers that decide how something feels, while playing, with a way back to the defaults. Name
  them for what the player notices ("how long you hang in the air"), and keep it to about five. Some
  features have none.

`setup-project` puts it in every new project, almost empty; the project's `tools/README.md` says how to use it. Where
there is none, the first feature that needs it brings a plain list on one key. Each feature adds its own lines, and
takes out what no longer does anything. It's a tool, so `design-ui` and the style guide don't apply.

**What must hold:**

- **It never touches their real progress:** saves, unlocks, settings, achievements, scores or anything online.
  Show it: use it, restart, and find everything as it was.
- **The screen says it's on** once it has changed anything, so nobody reports a bug they switched on.
- **Players don't get it,** neither the menu nor its keys. It isn't in a released build, or in one for testers
  unless the owner asks. Check that on an exported build, before it's published.

**It has a check of its own,** agreed with the rest: what the owner can reach, change and tune for this feature,
and that the three rules above hold. A small change that breaks a jump or a number it uses fixes it too.

## When the owner has tuned something

*Save* writes a small file in the project that an agent can read: each number, what it was, what it is now,
and one line on what they were after ("I want to feel chased"). **Look for it after every time they play, and
at the start of every build,** since they may have tuned after the last one ended. Then:

1. Compare it with the game as it is now. Where a default has changed since they tuned, ask which they want.
2. Make their values the defaults, and run again every check they could have changed: a faster enemy can make
   a level impossible. If one breaks, say so and offer the nearest values that pass. They choose.
3. Record them as the owner's decision, with the reason, in the spec, or in the commit if there isn't one.
4. Commit, and only then empty the file.

A number the owner set stays set: change it later only by asking. The reason matters more than the number,
because it's what gets the next ones right.

## What it can't prove

- **Getting there.** A jump skips the way, so a check about reaching a part, or about what carries over from
  earlier, starts from normal play or a save made by it.
- **How hard or how clear it is,** with anything changed or switched on. That needs the defaults, and what a
  player would really have. Say in the evidence when the dev mode was used, and for what.
