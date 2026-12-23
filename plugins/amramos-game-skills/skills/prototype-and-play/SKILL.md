---
name: prototype-and-play
description: Go from a pitch to something fun by the shortest route — a menu of what the game could be, two or three rough browser games built from the picks, and rounds of playing, dropping and changing until the owner wants another go, with no design document first. Use when the owner has a game idea, pitch or theme and no GDD yet, asks for a quick playable version of it, wants to compare ideas or cameras by playing them, or hands over an idea to build while they sleep. A new mechanic for a game that already has a project goes to plan-and-agree.
argument-hint: "The pitch, in a sentence or two, or a file with the idea"
---

# Prototype and play

One question: **does the owner want another go?** No document can answer it, and everything made
before the answer may be thrown away. So play comes first, and nothing gets written but a page of
notes.

Speed is the point. Aim to have something playable within the hour. When it's running long, cut what's
in the game, never the checks in §4.

## 1. Take the pitch as it is

A sentence is enough. If they point to notes or a brainstorm, read them. Don't interview, research the
market or ask about pillars, story or platform: none of it matters until this is fun.

Read the owner's taste profile if there is one (`learn-my-taste` §1), and go on without offering one if
there isn't.

## 2. Offer the menu

One message, with only what the pitch left open. Skip a section the pitch already answers, and skip the
menu when it answers them all.

- **What you do:** three to five options. Each is what the player does every few seconds and why that
  could be fun, never a theme or a story.
- **Camera and space:** the three or four that suit the idea. It decides what the player can see, reach
  and hide behind, so it's part of the game, not of its look.
- **Colours:** two or three moods, pick one. Every version shares it, so nobody keeps a camera because
  its palette was nicer.

Give each option a well-known game it resembles, for that one thing. Mark the two or three actions, the
camera and the colours you'd build if they said "you pick". For example, for "you drive the last tram
in a city that floods a little more each night":

```text
WHAT YOU DO
a1  Pick who gets on: there are always more people than seats (like Papers, Please)  ← recommended
a2  Drive it: brake late, take corners, keep the current from pulling you off (like Euro Truck
    Simulator)  ← recommended
a3  Choose the route as streets go under, and live with the detour (like Mini Metro)

CAMERA AND SPACE
c1  First person, in the driver's cab (like Firewatch)  ← recommended
c2  Flat, from the side, the whole tram cut open (like This War of Mine)
c3  Straight down on the city (like Mini Metro); a3 only works here

COLOURS (just one)
k1  Dark water, one warm light inside (like Inside)  ← recommended
k2  Pale and calm, low contrast (like Alto's Odyssey)
k3  Bright signs, hard contrast (like Katana ZERO)

Pick one or several actions and cameras, say "all" or "you pick", or tell me what to try instead.
```

**When the look or mood is the idea.** Imagine it in grey boxes: if there'd be nothing left to do, make
one short scene with a rough version of that look. Everywhere below, "do you want another go?" then
becomes "did it make you feel what you wanted?".

## 3. Plan the round

- **Three versions at most.** The other picks wait on the **bench**. One is enough when only one thing
  is left to try.
- **Compare one thing:** what you do, or the camera. Start with whichever is less sure, usually what
  you do.
  - Comparing what you do: every version has the same camera. An action that can't work in it waits on
    the bench for a round of its own.
  - Comparing cameras: the rules, the numbers and the length stay the same.

## 4. Build

Each version is **one HTML file the owner opens with a double click**. Three.js for 3D, a physics
library when the fun is in the physics, built into the file or from a CDN at an exact version. Import
nothing from a local file: browsers block that on a double-clicked page. Use a game engine only when
this idea belongs to a game that already has a project in one.

**In it:**

- **One level, one round or one scene,** a few minutes for a newcomer. It ends, and can be won or lost,
  if the idea has that in it: a building toy may not.
- **A first screen that shows the goal and what to touch.** Two short lines and the controls, and a
  newcomer is playing within ten seconds. If it takes a page of rules, the idea is too big: cut it down.
- **Feel:** real input, movement, sound, and an answer to every action where it happened. Fun lives
  there, so it isn't polish. Simple shapes and sounds made in code are enough. In 3D, when the fun needs a shape code
  can't make, model it in Blender if it's already here. Nothing gets installed for a prototype.
- **A reason for a second go,** unless it's a mood or a story told once: something to decide, master or
  discover that the first one didn't use up.
- **Restart on one key,** straight back into play.
- **Touch controls too,** if they'll play on a phone.

**Not in it,** until it's fun: menus, settings, saving, progression, unlocks, story, a tutorial, extra
levels, generated art. The exception is whatever the idea is made of: a story game needs a scene of its
story. Someone who has already said it's fun can ask for any of them.

**Keep the rules apart from the drawing:** one block holds the rules and the numbers to tune and never
touches the screen; another draws and listens. A new camera or a new look is then a new skin on the
same game, and the rules can be run hundreds of times in seconds without a screen.

### Check it works

Do this for **every version they'll play, including each change in §6, after your last edit to it**. A
broken game gets dropped for the wrong reason.

- **Open it the way they will,** the file itself and not through a local server, and play it through
  the real input: start it, reach every ending it has, and restart, with no errors in the console. A
  script may read the game's state to find its way.
- **Look at what's on screen** at the start, in the middle and at each ending.
- **Where there's winning and losing, neither comes for free:** someone who does nothing doesn't win,
  and doesn't lose before they've understood what's going on.

That shows it works, not that it's fair or fun. Fun isn't yours to judge, and AI playtesters don't
belong here either: they've scored games highly that a person couldn't follow.

## 5. The owner plays

Say where each version is and how to open it, whether it needs the internet, how they differ in one
line each, and what to ignore (the art, the balance). Offer a private link only if they want it on a
phone or for a friend. Keep your own favourite to yourself until they've answered:

1. For each one: **do you want another go right now?**
2. **Which do you drop, and why,** in a few words?

**A version stays only on a yes to the first.** The best of three dull games is still dull. For the
ones that don't stay, the reason decides what happens:

| Why it failed | What happens |
|---|---|
| What you do is dull | That idea is out. Its camera isn't, unless they blamed it too |
| The camera gets in the way | That camera is out for this pitch. The idea goes to the bench, to try in another |
| It's clumsy, unclear or broken | Fix that and let them play once more, before judging the idea |
| A change made it worse (§6) | Only the change is out. Go back to the file they liked |

Move dropped files into `dropped/`. Don't defend them.

## 6. Go again

**It's fun when they say so,** best of all when they go back to it unasked, or a friend won't give it
back. Then stop changing it, and go to §8.

Until then, take the first line that fits, check the result (§4) and go back to §5:

1. **Three rounds in a row got no better, by their word:** line 6.
2. **Something was clumsy, unclear or broken:** fix it. The fix isn't a round.
3. **More than one stayed:** they choose which goes on, and the others go to the bench. Two half-good
   games cost twice as much to improve.
4. **One stayed:** if they picked cameras it hasn't been tried in, compare those. Otherwise change **one
   thing**, the one that would most make them want another go, in a copy of the file (`<name>-v2.html`).
   The last version they liked is always the one to go back to.
5. **None stayed, and the bench hasn't had its round:** give it one, with the best of what's there.
6. **Back to the drawing board.** Say so plainly and offer both ways out: a new menu, built from why the
   others failed, or letting the idea go. That's a good result for a day's work.

### Let them tune it

**Once one version is left and they want another go, give it a tuning panel,** because they'll feel that a jump
is too slow long before they can say by how much. If they love it as it is, offer the panel once before §8.

- **Five numbers at most,** the ones that change how it feels most, named for what the player notices. They move
  while the game runs, and one button puts them back.
- **Out of the way** until a key or a small corner button opens it.
- **A button that copies the values,** with a line for what they were after ("I want to feel chased"). Show the
  text too, since copying can be blocked.
- **If the good part comes late,** a button that jumps to it.

Not before one is left: sliders make it tempting to rescue a dull game that should be dropped. What they send
back becomes the defaults in a new copy, and isn't a round. Put it in the notes straight away. If tuning twice
hasn't made it better, the numbers aren't what's wrong: change something else.

## 7. The notes

Keep `notes.md` beside the files, one page, rewritten each round, so a fresh session can carry on from
it:

```markdown
# <Working title>

**Pitch:** <theirs, word for word> <· **From:** the GDD's path, when it came from one>
**State:** trying | fun, <date> | dropped, <date>
**What's fun:** <their words, once there's something>
**Colours:** <…> · **Look:** <not chosen, or what they chose and the file that shows it>

**Rounds without getting better:** <0 to 3> · **Bench round:** not yet | done

## In play
| File | What you do | Camera | What this round changed | Verdict |
|---|---|---|---|---|
| <file> | <one sentence> | <…> | <…> | waiting, or their words |

**Last one they liked:** <file, or none yet>

## The rules
<Only once one version is left. Short and exact, with the numbers, read from the code: including what it
settles without saying, like the order things happen in, ties and randomness.>

## Tuned by them
- <number>: <old → new>, <what they were after>, <better or not>

## Dropped
- <version>: <why, in their words>

## Bench
- <pick not tried yet>

## Not answered yet
- <what the prototype skips and the real game will need>
```

Everything lives in `prototypes/<slug>/` in the current folder.

## 8. When it's fun

**Finish the notes first,** while the winner is in front of you: name the file they mean, write its exact
rules from the code, and set the state to `fun`.

Then ask whether they want to make the game, or just enjoyed trying it. If they do, two things come next:

1. **`lock-the-look`:** they play this same game in two or three looks and keep one. It can also wait, since
   `design-and-scope` works with the look still open.
2. **`design-and-scope`.** It starts from the notes, so nothing they've decided by
   playing gets asked again.

Start each in a fresh session.

Only the rules carry over to the real game. The code and the rough look are thrown away.

## When the owner's away

Skip sending the menu: work out the options, take your own recommendations for whatever the pitch left
open, and plan, build and check one round as usual. Then stop: **what stays and what goes is theirs.**
Leave §5's message, with what you picked and what's on the bench.
