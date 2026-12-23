---
name: design-ui
description: amramos' ten commandments for game interfaces, each with a check, plus how the owner picks the look of a game's menus from pictures and how to review a screen. Use whenever you design, build, change or review anything the player sees in a game (screens, HUD, menus, text, fonts, icons, transitions), when a game screen looks like a web page or has too much text, or when the user asks for a UI review of a screen or capture; also when a project's documents name game-ui, which this replaces.
argument-hint: "Optional: a screen, scene or capture to review"
---

# Design the UI: the ten commandments

Interfaces built by agents fail in a recognisable way. They look like a web page or an app, they explain what the
screen already shows, and their elements are there because a template had them. The reasons and sources behind each
commandment are in the [research page](https://github.com/amramos/game-ai-sdlc/blob/main/research/game-ui/README.md).

**The project wins.** The owner's rulings, the GDD and the style guide (`docs/art/art-direction.md`) override
anything here except a ban. **Elements are judged against the game's pillars,** in the GDD or `AGENTS.md`. With none
yet, judge by the player decision an element supports, and say that `plan-and-agree` can settle them. Never write or
reword a pillar here.

## Banned looks

Some looks are such sure signs of an agent-built interface that they are banned outright. Only the user can lift a
ban, by asking for that look in their own words. A GDD, a style guide, an assumed decision, a reference game or a
critic's pick never counts as the user asking, and nobody proposes a banned look while the owner is away. Bans cover
the interface, not the world's art.

- **Dark shapes with yellow or gold borders or text.** No dark box, panel, button, badge, circle, square, triangle or
  any other shape with a yellow or gold border, outline or text. A gold coin in the scene is fine.

Other skills refer to this list and never restate it.

## The interface's look is picked from pictures

Rules catch a menu that looks like a web page. They don't say what to draw instead: a picture the owner chose does.
**Do this once, when a game first needs real menus or panels** and its style guide has no look for them that the owner
picked:

1. Ask which games' menus they like, and what they like in each. If they name games and nothing more, say what you'd
   take from each and let them correct it. With no answer, propose two or three that suit this game and say why.
2. Write the [short note](#before-building-a-screen) for the first screen that needs the look, then draw that screen in
   two or three versions **over a real capture** of the game (or of the prototype they chose), at real size, with its
   fullest content. Take the old labels and highlights off the capture. Each version starts from a different reference,
   yours included if they named too few, and differs in material, frame and type, never only in colour. Add a second
   picture of each with its buttons in every state. Draw them in code, so the text is real;
   [art-tools.md](../lock-the-look/art-tools.md) is only for a painted piece inside one.
3. [Review](#reviewing-a-screen) your versions, by the checks a still can answer, and fix what you find before they
   see any.
4. They pick, or take parts of several. Draw that mix and go again until they say yes. After two rounds with no
   favourite, ask for another reference instead of guessing.
5. Put the winner in the style guide: its pictures in `docs/art/frames/`, and the *Interface* section of the
   [template](../lock-the-look/style-guide-template.md) filled in from it.

**Every later screen is made from that kit.** Go back to pictures for a layout choice (`plan-and-agree` §4) or a kind
of thing the kit doesn't have, not to pick the look again.

- **Nothing to capture yet?** Plan with plain layouts, and pick the look once there's something to draw over.
- **The owner's away?** Build with the version you'd recommend, mark the section *assumed*, and keep the others. It
  isn't picked until they've seen them all, so show them when they're back. Only planning? Put your pick and the
  others in the plan, and leave the style guide alone.

## The ten commandments

### 1. Intentional

Every box, button, word, sound and omission has a reason you can name: the pillar it serves, or the decision it
supports. "Other games have one" isn't a reason.

- What serves neither isn't shown, except what every game needs: settings, pause, saving, accessibility, input help
  ([housekeeping-baseline.md](../design-and-scope/housekeeping-baseline.md)).
- The game knows more than the player should see. Show what they need to decide and to feel, and choose what to
  withhold. Before removing friction someone designed, find out why it's there.
- Results and endings show consequences. They judge the player, or say what they should have done, only when a pillar
  wants it; a character remarking on it usually teaches better.
- A word the player doesn't know yet is either intrigue the game pays off, or taught by play before a decision needs it.

*Check:* every element has its pillar or decision, and what's left out on purpose is written down.

### 2. Built from the moment

A screen comes from what the player is doing right now, not from the previous screen or a template.

- A view that serves several moments is designed for each: an element shows only in the moments that need it.
- When the mode changes, the old mode's live data and controls go. A dimmed, inert backdrop may stay.
- The same action works the same way on every screen, however different the layouts.
- A guided moment, such as a tutorial step or a forced move, looks guided: it's named, it points at the one input,
  holds the rest back, answers a wrong input, and marks when control comes back.
- Exact numbers where the player compares or calculates; meters or words where they should feel.
- **Every screen shows how to leave it,** on every device, unless the player really can't yet.

*Check:* nothing live is left from the mode before. Someone who opened the screen by accident finds the way out by
looking.

### 3. Designed with the mechanic

How the player sees a mechanic is decided with it, with a sketch, not skinned on later. If the interface can't show it
clearly, simplify the mechanic.

*Check:* a mechanic with no "how the player sees it" goes back to design.

### 4. One hierarchy, readable at a glance

- Three reads: the objects in play, the rules that matter now, minor context. Push the low ranks back on purpose.
- Emphasis is rationed. Frames, borders and titles sit in the middle: emphasis on everything is emphasis on nothing.
- About seven kinds of thing on a screen at most (a list counts once), and three menu levels.
- Shape before colour: colour never carries meaning alone. Critical state, such as health or a threat, shows in two
  ways at once.

*Check:* a greyscale and a blurred capture still show the key objects and their roles. A border is never the
strongest thing on screen.

### 5. Grouped and composed

- Things that belong together look it, by nearness, likeness and a shared panel. Boxes that all weigh the same don't
  group anything.
- What looks alike acts alike: one icon, one meaning. What can be acted on looks different from what's only read, and a
  selection shows the control that commits it.
- One grid and one frame style. Centred text alone is not a menu.
- **The layout holds still.** Within a mode, things keep their place and size as content changes, and a panel that
  resizes has a reason the player can see.

*Check:* step through the screen's states: nothing drifts, and labels stay beside their values. No spelling mistakes.

### 6. Fits the hands and the full content

- The layout suits the device: a stick picks by direction, a d-pad by grid, a mouse by nearness.
- Prompts show the player's current binding, read from the input map, never a key written into text or art.
- Design for the longest text and the most items, never a sample. With no translations yet, allow a third more length
  than English.
- A long list has structure (columns, tabs, groups) and shows where you are in it.

*Check:* at full content, on every supported device, any item is a few presses, or a short pointer move, away. After rebinding, every prompt
shows the new key.

### 7. Its own identity, minimal by default

- One material kit from the game's world, on every screen from the title to the options. Borrow from the world or from
  design outside games (maps, album covers, notebooks), never from app or web interfaces.
- Minimal unless the genre or a pillar asks for more: a card game can be all interface, an action game shouldn't be.
  Flashy and toneless both fail.
- One accent colour with one job, named in the style guide.
- In-world wording for flavour; plain verbs where a mistake costs the player.

*Check:* beside a game of the same genre, it reads as a game and not an app, and it matches the picture the owner chose.
No banned look, unless the user asked for it.

### 8. Show before telling

- The board reads without opening text, and state shows in the world where it can.
- Never restate what the screen already shows. A label names; it doesn't explain. An icon before a word for what recurs.
- Show the result, and let the working play out as motion. Spell a formula out in advance only when the player plans
  with its parts.
- A number sits on what it measures, never in something else's box.
- Every screen has a word budget, and reading something minor needs no button press.
- Text-heavy play is right only when a pillar asks for it, and then in the voice the pillars choose, not a form.

*Check:* every player-facing text fits at real size, at every text size the settings offer: a long one gets trimmed,
never a wider box. A pass that deletes what the screen already shows finds nothing left.

### 9. Alive, and fast the hundredth time

- Every press answers with a pressed state and a sound.
- **The result shows right away, where it happened.** The player sees what caused it, without having to guess.
- **One thing at a time, cause before effect.** When several things follow from a press, they come in an order that
  tells what happened. If it all moves at once, nothing is noticed.
- Motion explains a change. Repeated feedback stays short, and only the game's signature moment may hold the player up,
  briefly. One press finishes text that types out, and the next moves on.

*Check:* in play or from a sequence of frames, never a still: each press is seen and heard within about 0.3 s, and
someone watching can say what caused what. Every wait has its reason.

### 10. Type with roles

- A display face for titles, a body face for reading, two or three treatments in the whole game, the same everywhere.
- Legible at the smallest size it ships at, with letters that can't be confused.
- Text stays live, never baked into images.
- Every font covers the characters the game's languages use, and its licence allows a game to ship it. Record the
  licence and where it came from.

*Check:* text takes its look from the project's type roles, never from a font or size set in one scene.

## Before building a screen

Write a **short note in the feature's plan** (or beside the change, with no plan). Half a page at most; the picture
they agreed to carries the rest. Give a reason only where it isn't obvious:

> **The reading room.** The player picks one book for the night, knowing what each one costs them.
> - **Choosing:** the shelf, what's known of each book, tonight's hours. **Once picked:** only that book, and a way back.
> - **Left out on purpose:** how good the book is. Finding out is the game.
> - **Fullest:** 24 books, the longest title in German, on a gamepad.

**Changing a screen that exists?** Name the earlier rulings it undoes. Those the owner's request already
reverses are settled. Ask about the rest, or, with the owner away, keep to them.

## Reviewing a screen

1. **Capture it at real size in its worst real state:** the longest text at the largest text size, the most items, the
   busiest moment. Make a greyscale and a blurred copy. Enlarge to read detail, never to approve.
2. **Name every element's reason.** One without a reason is the first finding.
3. **Walk the ten checks.**
4. **Report at most ten findings,** what makes the player miss or misread something first, each as
   `[C<n>] <element>: <what's wrong> → <smallest fix>`. Then one line on what stills can't show, to be judged in play.
5. **A matter of taste is a question for the owner,** never a fix.
