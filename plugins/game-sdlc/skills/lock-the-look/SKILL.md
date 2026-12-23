---
name: lock-the-look
description: Find a game's look by playing it — about six looks as pictures, two or three of them put on the game the owner already has (same rules, same camera, one short scene each), the ones that don't work dropped, and the winner locked in a short style guide that every later asset starts from. Use once a prototype is fun, when a game in development has no style guide or needs a new look, or when the user asks for art direction, concept art, a style guide or a look for their game; also when a project's documents name art-direction, which this replaces.
argument-hint: "The prototype's notes or the game, and any look or reference in mind"
---

# Lock the look

A picture can't show how a look moves, or whether you can still read the game in a hurry. So pictures only narrow the
choice, and **the look is picked by playing**. It's cheap now, while changing it means changing one scene and not
fifty assets.

The rules and the camera are settled, and nothing here changes them. How things are drawn is open: a figure can stand
up in a view from above. If a look shows or hides something the others don't, tell the owner.

## 1. Start from the game

**What you'll put the looks on:** a real scene of the game when there is one, on a branch where the losing looks are
never merged; otherwise the prototype that turned out fun, even if a project has been set up since. With nothing to
play, recommend `prototype-and-play` first. If they only want pictures, do §2 and say the look isn't tested.

**What's already decided:** read the notes, the GDD's section on the look or art, and any style guide.

- **A look they chose** stays chosen. Put that one on the game to see that it holds in play
  (§3), then lock it. If it can't be made here, say what's missing and leave it chosen but not tested.
- **A guide marked *assumed*,** or one with a `runners-up/` folder, is a choice still waiting for them: those looks
  are the candidates.
- **A guide they want to change:** say once what it undoes (the assets already made), then start at §2.

Ask in one message, with what the notes already say filled in: a look they have in mind, games or pictures they'd
point to and **what they like in each**, and anything they never want to see. A look they mention is one of the
candidates, not the only one, unless they call it settled.

Read their taste profile (`learn-my-taste` §1), and offer to make one if there is none. See which art
tools they use, and what's here: [art-tools.md](art-tools.md).

## 2. Narrow it with pictures

**About six looks, each really different:** in medium (pixel art, flat shapes, low-poly 3D, ink, paper…) or in how
it's drawn, never only in colour. One of them is something they wouldn't have asked for.

- **One or two from the catalog, if any fit:** `browse-styles` §1 finds ready-made looks that can work with this
  camera and kind of game. Show the preview, and say it's an example scene, not this game.
- **The others show this game,** at the moment that matters most in it. A look that will be drawn in code can start as
  its own first version, so the picture isn't wasted. With nothing that can draw one, show the games it would follow.
- **Number them.** For each, one line on what it does for this game, and one on what it asks for later ("a 3D model
  for every object").
- None has one of [design-ui](../design-ui/SKILL.md)'s banned looks, unless they asked for it.

Recommend two or three that suit the game and differ most from each other; check that against their
taste first. They pick by number, or say "you pick".

## 3. Play them

**Put each look on the same game:** the same rules, numbers and camera, from the same start. A small prototype can be
played whole; in a bigger game, take one short scene. Add a key that skips to the busiest moment, for this comparison
only: in a real game it belongs in the dev mode, never in what players get. Keep what every look shares (rules, input,
timing, scaling) in one place, so a fix reaches them all, and each look still opens the way the game does now. For a
browser prototype that's one file each that opens with a double-click, `<name>-<look>.html`.

Each scene has:

- the busiest moment, and the thing that's hardest to read;
- **movement in that look's own manner:** how things walk, get hit, appear and leave;
- words, in fonts that belong to it and that the game is allowed to ship;
- as much care as the others. A look should lose because it's wrong, not because it got less work.

Draw it in code where that holds up. Where the look needs made pictures, make the few this scene shows. **A look you
can't really make here doesn't go on the game,** since a poor copy would lose for the wrong reason: say what making it
would take, and offer the next one instead.

**Check before they play,** each version the way they'll open it:

- It plays from start to end by its own input with no errors, and the rules do what they did before.
- It fills the window at the size they'll use and at a small one, with nothing cut off.
- Capture **the same moment** of each, the busiest, at real size. What the player must read is found at a glance, and
  still is with the colour taken out.
- Side by side, each is plainly its own look in more than colour.

Then say where each one is, and ask:

1. **Which one do you want to keep playing in?**
2. **Which do you drop, and why,** in a few words?

| Why | What happens |
|---|---|
| It's the wrong look for this game | It's out |
| Hard to read, or clumsy | Fix that once, and let them play it again |
| They like parts of two | Make that mix, and stretch it (§4) before they play it |
| None of them | One more round, with different looks chosen by why these failed |

**After two rounds with no winner, stop guessing.** A mix or a second fix counts as a round. Ask for a reference: a
game, a film, a picture, a place, and what they'd take from it. Make that one.

## 4. Lock it

**Stretch the winner before writing anything down,** since a look that breaks is cheap to fix now. In the playable
scene, add what this game will ask of it most:

- the screen with the most words, at their longest, or the busiest one if there are few words;
- the loudest moment the game has;
- one more of whatever the game needs many of.

Then find the thing that's hardest to read, and look at it against the worst background and light it will really meet:
something clear almost everywhere can vanish in one room. If any of this changed how the look comes across, **they
play it again before it's locked.**

**Then write the style guide** from [style-guide-template.md](style-guide-template.md), in `docs/art/` for a project
and `prototypes/<slug>/art/` without one:

- `art-direction.md`: the guide. Only what someone making the next asset would otherwise get wrong;
- `frames/`: captures from the scene they played: the key moment, the wordiest screen, the loudest moment;
- `palette.gpl`: the colours, by the job each one does;
- `style/`, for a catalog look: the copies `browse-styles` §3 lists.

In a project, it replaces an older guide whole, in one commit: its frames, palette and `runners-up/` go too, and git
keeps them. **A look they picked for the menus stays,** with its pictures and any versions still waiting for them; if it
clashes with the new look, ask whether to pick again. Beside a prototype, the looks that lost move to `dropped/`, and the notes say why.

Record the choice where it will be looked for: the notes' *Look* line (add one if it's missing), and the GDD's section
on the look if there is one, along with anything there it contradicts. In a project, change the settings the look
needs in the same commit (the display table in `setup-project`'s page for the engine), and run its tests.

*Done when* they've played the look they chose, and someone who wasn't here could make the next asset from the guide
without asking.

## 5. Every asset after this

- **Start from the guide:** its frames as references, its prompt opening or its way of drawing in code, and the same
  tool. Another tool draws another look, so changing it means making the frames again and comparing. When the
  guide names none for this kind, or the owner now prefers another: [art-tools.md](art-tools.md).
- **One before many.** The owner sees one of a kind in the game before the rest are made.
- **Never as it came out of a generator.** Bring it to the guide's colours and size, and look for what generators
  leave: real-looking skin or gloss where the look has none, or a variant that changed colour and not shape. Pixel
  art is only mirrored or scaled by whole numbers, and redrawn instead of rotated; `generate-local-art`'s `pixel_post.py`
  helps clean and inspect it, and the project's palette tool puts it on the palette.
- **Judge it in the game,** at real size and next to its neighbours, never alone on a sheet. First say what it reads
  as, then whether it's pretty: a beautiful thing that reads as the wrong thing loses.
- **Words are live text** in the game's font, never part of a picture.
- **It can be made again:** keep the prompt, seed, tool and model, and the licence of anything that isn't yours. What
  derives from another asset (recolours, extra frames) comes from a script.

**The engine will draw it a little differently** from a browser. The first feature built there gets a check: the same
moment, beside the frame, looks like the same game. The owner is the judge.

## 6. Next

In a fresh session, since the guide and the notes hold what's needed: `design-and-scope` if there's no GDD yet,
`setup-project` if there's a GDD and no project, and otherwise `plan-and-agree`.

## When the owner's away

Pick two or three looks yourself, put them on the game and check them (§2 and §3). Then stop: **which one stays is
theirs,** even if they said "you pick" about the pictures. Leave where to open each, what to ask themselves, and the
pictures you passed over. Nothing later has to wait for it: the design can leave the look open, and a first build can
use plain shapes.