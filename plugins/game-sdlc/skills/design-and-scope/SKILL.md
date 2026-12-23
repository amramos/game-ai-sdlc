---
name: design-and-scope
description: Turn a prototype the owner found fun into the design of a whole game — what grows around the core, the pillars, what's in and out, the platform and the first version to build — in a few rounds of questions with recommendations, written as a short GDD. Use when the owner wants to make a real game out of something they've played and liked, asks to design or scope a game, or asks for a GDD or game design document; also when a project's documents name gdd, gdd-handsoff or gdd-core, which this replaces. An idea nobody has played yet goes to prototype-and-play first.
argument-hint: "The prototype's notes, or the game to design"
---

# Design and scope

The prototype showed that one thing is fun. This settles **what game that becomes, and what it won't
be**, before a project exists to make changing it expensive. It ends with a short GDD the owner has
read and agreed to.

**Decide only what can't wait.** A question belongs here if its answer changes the pillars, the size, the
platform or the first version. Everything else (the story's beats, the economy's numbers, each screen)
gets a better answer in `plan-and-agree`, when that feature is next and there's a game to try it in.
Write it down under *Decided later* and move on.

## 1. Start from what was played

| What's there | What to do |
|---|---|
| `prototypes/<slug>/notes.md` with the state `fun` | Start from it. If it names a GDD it came from, change only what play changed there, plus the first version, and leave the rest of that GDD alone |
| Notes still `trying` | Ask whether it's fun. If it is, finish the notes first, as `prototype-and-play` §8 says. If it isn't yet, go back there |
| A game they can already play, without notes | Play it, write its rules and numbers as they stand in a `notes.md` like `prototype-and-play`'s (its §7), and ask what's fun about it |
| Only an idea | Say once that `prototype-and-play` gets them playing before any of these questions, and recommend it. If they'd rather design first, ask what the player does and the camera before anything else, and mark the core `[OPEN]`: it's unproven, and proving it is the first version's job |
| A GDD for a game nobody has played, and no project | Take its core to `prototype-and-play` as the pitch, with the GDD's path |
| A GDD for a game already being made | Don't run this again: new ideas and changes of mind go through `plan-and-agree` |

**What's settled stays settled:** what's fun, what the player does, the camera, the rules with their
numbers, and anything else the pitch or the notes already answer, like a platform or a deadline. Say it
back in three lines for a yes instead of asking again, and leave what was dropped dropped. The notes'
*Not answered yet* list is where the questions start. Where the notes miss a rule or a number, read it from the
prototype's code and add it to them.

Read the owner's taste profile (`learn-my-taste` §1), and offer to make one if there is none.

## 2. Ask in rounds

A round asks every question that's ready and holds back those that depend on an open one. Number them,
and recommend an answer to each, worded so that "yes" accepts it. Look facts up; ask only for decisions.
Three or four rounds usually do it.

**Push back.** This is the cheapest moment to find a weak idea. When an answer is vague ("lots of
variety"), ask for one concrete moment of it. When two answers don't fit together, say so,
and offer a way to keep what they want from both. Once the pillars are picked, run your own earlier
suggestions through their tests, and take back the ones that fail.

### What game is it?

- **The loop:** what the player keeps doing, in four to six steps that lead back to the first. Draft it from
  the prototype for them to correct. For a game that doesn't repeat, say what one stretch is made of.
- **Pillars:** the three feelings the whole game is built to give. Draft five or six from what was fun,
  in their words, say which three you'd take, and let them pick, edit or write their own. Each has a
  name, one plain line saying where the player feels it, and a **test question** that any feature,
  screen or sound can fail. Drop one that would fit any game ("fun", "immersive"), one that's really
  plot, and one that prescribes a screen or a style. For example, for a delivery game on a flooding
  river: **You can't save everything.** Every load leaves something on the bank. *Test: could the player
  do everything here without leaving something behind?*
- **What each pillar turns down:** name one tempting thing that fails its test (there, a bigger boat). A
  pillar that turns nothing down won't decide anything later, so sharpen it.
- **What holds them past the first go:** the core stays; what changes around it? For a game played again
  and again, ask about the tenth time; for one played through once, the last stretch. The prototype couldn't
  show this, so it's usually the riskiest answer here.
- **The shape:** how a session starts and ends, what carries over to the next, and how the game is
  finished, if it ever is.
- **Who's making it, whether it's for sale, and any date it can't miss** (a jam's end, a festival). The
  next round depends on it.

Check your recommendations against the owner's taste before this round goes out.

### How big is it?

**For a game they'll sell,** look up the market before this round: the five or so closest games, with
price, size, reviews and what players complain about, where that can be found. Bring back at most five
lines, each one the reason for a recommendation, with its link. Without web access, say that it comes
from memory.

- **Scope:** a game jam (days), a small release (free or cheap, and nothing rides on it) or commercial
  (it has to earn back what it costs).
- **In, later and out.** Put each thing they want through four questions, and recommend from the answers:
  1. **What does it change in the loop, or which pillar is felt through it?** Neither means *later*.
  2. **Which pillar does it weaken?** Almost anything can claim to serve one, so look for what it breaks. A
     good mechanic can still be wrong for this game: change it until it fits, or leave it out.
  3. **What does it bring with it?** A shop needs money, prices and things worth buying. Those join the list
     and count against it.
  4. **Does something already in do this job?** One thing doing two jobs beats two that need connecting.

  They're for thinking with, and the owner has the last word: when they want something that fails one, say
  which, and record their call.
- **How much there is to make:** count it (eight levels, five enemies, two endings) and show the list
  whole, because a long one is easy to agree to one line at a time. Recommend moving to *later* whatever
  serves the pillars least. **Never estimate how long anything will take,** in hours, weeks or money:
  nobody can, and a made-up number looks like a fact. What the first version turns out to need says more.
- **If you could only keep half of that list, what stays?** Ask this one without a recommendation: what
  they'd give up first tells you what the game is about. Then recommend moving it to *later* now.
- **Platform, input, and where it's sold or shared,** with a price if it's sold.
- **The housekeeping baseline** (saving, settings, pausing and so on):
  [housekeeping-baseline.md](housekeeping-baseline.md) has the list, how strict to be for each scope,
  and the line to write.

### What gets built first?

- **The likeliest way this game fails,** in one sentence: say yours, and ask for theirs.
- **The first version** is the smallest build, in the real engine, that would show whether that's true.
  It's rarely the prototype again with more in it: it's often the second hour, or two systems meeting
  for the first time. Settle where it starts, what the player does from there to its end, what's real
  and what's a stand-in.
- **Its go or no-go:** something a player does or says that could come out as a no, and what changes if
  it does. "It's still fun" can't fail; "three of five new players start the next level unasked" can.
- **For anything new in it,** one rule in words is enough. Its numbers, how it looks, what it tells the
  player and its odd cases are for `plan-and-agree`.

**The look** may already be chosen. If not, offer `lock-the-look` once, before or after
this; meanwhile take any references they have in mind and leave it `[OPEN]`. The prototype's rough look was never a decision.

## 3. Write it

Fill in [gdd-template.md](gdd-template.md), at `docs/GDD.md` if there's a repository and `GDD.md` in the
current folder if not, in the owner's language. It's the one document every later skill reads.

- **What the game is, never how it's coded,** and as it stands now, without the story of how it got
  there.
- **The rules in words, the numbers in the notes.** Say what happens, what wins and loses, and why a rule
  matters when a builder might simplify it away. Exact numbers, ties and the order things happen in stay in
  the prototype's notes, where they can change without touching the design. Only a number that *is* the
  design belongs here: one hit kills you, or the game lasts five days.
- **Nothing missing quietly.** An undecided thing is either under *Decided later*, with when, or
  `[OPEN]`, with its options and your recommendation. Whether the first version works can't hang on
  either, except for an unproven core and the look.
- **One meaning per word.** The glossary holds the game's own words, since agents use them literally.

**Have it read once by someone who wasn't here.** You can't see what you left out, because you remember
it. Give one fresh agent the GDD and the prototype's notes, and nothing else, and ask it to play one stretch of the core from the
rules alone, list what it would build for the first version, and name everything it had to make up and
every contradiction. Fix what the notes or the prototype answer; the rest is one last round for the
owner. If a fix changed a core rule or the first version, have it read once more.

## 4. Agree

Show them the pitch, the pillars, what's in and out, the first version, and what's still open. Ask for a
yes to **the document**; praise for the idea isn't that yes. Then mark it `agreed`, and in a repository
commit it on a branch. If a ruling would hold for their other games too, or additions are waiting, ask about them now
(`learn-my-taste` §2).

Next, in a fresh session, since the GDD and the notes hold everything it needs:

- **No project yet:** `setup-project`.
- **A project already:** `lock-the-look` if there's no style guide yet, then `plan-and-agree` for the
  first version.

The prototype stays where it is, to compare against. None of its code goes into the game.

*Done when* the owner has said yes to the GDD, and someone could plan the first version from it without
asking what the game is.

## When the owner's away

**If nothing has been found fun yet, don't design it.** Follow `prototype-and-play`'s "When the owner's
away" instead: games to try tomorrow beat a document about one nobody has played.

Otherwise:

- Answer the questions yourself, without writing the rounds out. Mark each of your answers `assumed`,
  with the best answer you turned down as its runner-up. What the notes settled is still the owner's.
  With no scope given, assume a small release.
- Give §3's read to a model from **another vendor** ([review.md](../build-and-prove/review.md) has the
  command, and what to use when it can't be reached), and ask it too which pillar tests nothing could
  fail, and what on the list could go to *later*. What it had to make up, you settle, as `assumed`.
- The state is `assumed`, never `agreed`. Finish with the assumed decisions, the ones that would change
  the game most first. Stop there, unless they asked you to go on: a project set up on guesses is
  expensive to undo.
