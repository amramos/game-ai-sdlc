---
name: learn-my-taste
description: Learn how the owner judges games and keep it in one short file that every project's agents read, so what they recommend comes closer to what the owner would choose. A short interview (games and moments they love, their own ideas, what spoils a game, a playback they correct) writes it, and nothing is added later without their yes. Use when the user wants to set up, review or change their taste profile, or accepts the offer another skill makes; other skills use it to read the profile. Also when a project's documents name taste-profile, which this replaces.
argument-hint: "Optional: review, or nothing to create one"
---

# Learn my taste

A game is good when it's intentional and its maker has opinions. Agents have neither, and drift to the average game.
The taste profile carries the owner's judgment from one game to the next.

**It's a filter, not a source of ideas.** "Avoid this" leaves every game free to be different. "I like this" finds room
in all of them, and they start to look alike. So it holds reasons, never genres, settings or art styles, and what the
owner likes is only ever offered as a suggestion.

## 1. Using it

Read `taste.md` in the folder `GAME_SDLC_TASTE` names, or in `~/.game-sdlc` when it isn't set. Where the file has its own
notes on who may read it or how, this page wins.

| Section | What it does to a recommendation |
|---|---|
| **Values** | How they judge any game. Test every option against them |
| **Never** | Avoid by default. The game can still need one: give the game's reason |
| **Leanings** | Only break a tie between options that are otherwise equal |
| **Signature** | Changes nothing. It's for the one suggestion below |

What the owner says about this game always beats the profile. When they're away and the profile decided something, mark
that decision `assumed (profile)`.

**One suggestion per game, at most.** If a Signature theme has a natural place in this game, offer it on its own, marked
as coming from their profile, never folded into an option: they should be able to turn it down without losing anything.
Look in `suggested.md`, in the same folder, first. Offer nothing if this game is listed or already has one of the themes,
if the theme is in any of the last three games listed, or if the idea is there for any game, in any wording. If it would
fit any game, it isn't worth offering. When you offer one, add a line: `<date> · <game> · <theme> · <the idea, in a few
words>`. With the owner away, it goes in your report and not in the game.

**Don't copy the profile into a project.** Other people may read a game's files, issues, commits and saved prompts.
Write the decision there with a reason that stands on the game alone.

**No profile, or you can't read it?** Go on without. If there is none, the owner is there and the skill that sent you
says to offer one, do it once, in a line: decisions closer to theirs, for 15 to 25 minutes, once for all their games.
*Never ask* means create an empty `no-taste-prompt` file in that folder; if it's there, don't offer. If a file is there
that you can't read, say so, and don't write a new one over it.

## 2. Keeping it true

With a profile there, it changes only when the owner says yes to **that item**. "Looks good" or no answer is a no.

- **What to offer:** a ruling or correction that would hold for their *other* games too. "Cut it unless it earns its
  place" would; "the third boss is too hard" wouldn't. A rule about how to build or draw things well isn't taste.
- **When:** at the end, once a GDD or spec is agreed or an epic is done, never in the middle of the work. Start with
  what's waiting in `proposals.md`, in the same folder, and take out what the profile already covers without asking. At
  most three at a time, each in plain words that make sense without having been there, answered *all my games*, *only
  the game it came from* or *no*. Whatever the answer, take it out of `proposals.md`; leave the rest there for next
  time.
- **The owner's away?** Add it to `proposals.md`: one line, with the date and the project.
- **To add one,** write it as [interview.md](interview.md), "Placing an entry" says, marked `ruled`. If it goes against an
  entry that's there, show them both: update it, drop it, or make this game an exception.

## 3. The interview, and a review

When the owner sets up a profile, accepts the offer, or calls this skill with a profile already there, follow
[interview.md](interview.md).

`taste.md` and the files beside it stay in that one folder for all their projects and tools, never in a project or a
plugin's folder. `art-tools.md`, also there, isn't part of the profile: `lock-the-look` keeps it.
