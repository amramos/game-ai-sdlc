---
name: playtest
description: Playtest a game build — have blind AI playtesters play it, through the real window or its rules as text, and report where they got lost and what they enjoyed; and turn what the owner, or people they gave the game to, noticed while playing into fixes and tickets. Use after a feature lands, before a release, when the user asks for a playtest or playtesters, or when they come back with notes from playing.
argument-hint: "What to playtest, or your notes from playing"
---

# Playtest

Tests say the code does what it was told. Only play says whether it was told the right thing. AI playtesters are quick
to find confusion and broken flows, and then a person has to play: **whether it's fun, fair or finished is the
owner's call.**

**The owner came back with notes?** Go to §3.

## 1. Two ways an agent can play

| | What the agent does | Good for |
|---|---|---|
| **Real window** | Plays the actual build: sees screenshots, sends clicks and keys | First minutes, readability, "can a newcomer find the button" |
| **As text** | Plays the game's rules: reads the state, picks from the legal actions | Balance, long sessions, many runs. Seconds per action instead of minutes |

Both need something in the game. For the window, a debug-only bridge that takes a screenshot with its clickable targets
numbered and accepts "click 7" or "press ui_accept"; players never get it. For text, rules that run without the screen, and a
small layer that says what a player can see (never hidden state) and what they can do. If the game has neither, say so
and offer to add the one that fits the question.

**The owner is using this computer, so the window never opens on their screen.** Start the build yourself, hidden, and
give the playtester only the bridge: with the project's `python tools/windowed_run.py -- <launch line>`, or, for a page, in a
headless browser drawn by the graphics card. A project without that tool needs one first (`setup-project`'s
`engines/godot/project-template/tools/` has it, for any program on Windows). Real windows are heavy: one at a time, closed
when a session ends. Text sessions can all run together.

## 2. The AI panel is blind

An agent that has read the design plays like its author. So playtesters get only the build and what a player would be
told.

**Start each one in its own folder,** made by:

```bash
python <this skill>/scripts/blind_setup.py <build or page> [--save <fresh save>] [--base <folder>]
```

It copies the build and the save there, and checks that no project instructions are in the folder or above it, because
an agent loads those by itself and would know every secret. Start the agent in the `folder:` it prints, with the
`launch:` line for a page; a real window you start yourself (§1). If it fails, run it again with `--base` outside every project. A `warning:` names a file that loads in
every folder: check that it says nothing about this game.

**Tell them** the game's name, how to see it and send input, a goal like "play one full session as a new player
would", and what to report. Nothing about the mechanics, the intent or the dev mode. For a late part, give them a save made by
normal play from just before it.

**Two to four playtesters, one of them cold:** no tutorial, and no instructions beyond the screen. Before its first
input it writes its **ten-second read**: from the first screen alone, what the goal seems to be and what it would do
first.

**Spend the real window where the screen is the question.** It costs the most and needs a strong model that can see.
When comparing versions, one plays the leading version in the window and the others play as text, unless the question
is readability: then every version gets a window. With only small models available, use text, and say the window went
unplayed.

Each one reports:

- its ten-second read, unchanged (the cold one);
- what it thinks the goal is, and the strategy it ended up with;
- the most and the least interesting decision;
- where it got stuck or confused, with the screenshot or state at that moment;
- where the game was leading it, whether it knew, and any led moment it took for a free choice;
- what it skipped reading, what it understood without reading, and which words it didn't understand, and whether it
  wanted to find out what they meant;
- anything that looked broken;
- how much it wants another session, from 1 to 10, and why in a line.

Then write a short panel report: what several playtesters agree on first, single findings after, their words kept as
they said them, and disagreement left visible instead of averaged. End it with **Pillars, felt or not**: for each of the
GDD's pillars, where playtesters described that feeling without being told, or that nobody did. The playtesters never
see the pillars.

Say what the report can't show:

- **How hard the game is for people.** Agents read everything, never tire and often find a game easier than people do. Their
  scores compare one version with another; they don't set the difficulty.
- **How it reads, if the interface is still a placeholder.** Players judge what they see as final.
- **A target that was missed** is reported as missed, with the number.

An informed playtester, one that has read the GDD, answers a different question: "does this match the design?" Label
it as informed.

## 3. When the owner has played

Their notes, or those of people they gave the game to, matter more than any panel's. Take every one of them, in their words:

1. **Find the cause** in the game before proposing anything. Several notes are often one problem in something shared,
   and fixing it there fixes the rest.
2. **Sort them,** and show the owner the list in one message: what you'll **fix now** (it's broken, or they said what
   they want), what needs **a decision** from them, with your recommendation, and what is **for later**.
3. **Fix** the first kind, without waiting for an answer about the rest, with `build-and-prove`'s short path, or its full path for a big one. A decision that would
   change how the game plays goes to `plan-and-agree`. For later means a ticket (`track-issues`), or the status file
   if there's no board.
4. **Report against their list:** each note, what changed, and the test or capture that shows it. None goes missing.

It's accepted when they've played the fixed build and said so.
