# What makes the art

One command shows the person's saved preference and what this computer has:

```bash
python <this skill>/scripts/art_tools.py
```

## Which tool to use

Take the first of these that answers:

1. **What the owner says now.**
2. **The game's style guide,** for the kind of asset it names a tool for. Its look came from that tool, and
   another one draws another look.
3. **Their saved preference.** It covers all their games.
4. **Your suggestion,** below, when nothing is saved or it doesn't cover this kind of asset.

**The guide's tool isn't theirs, or isn't here?** Ask once: keep it, with what installing it takes, or change to
theirs (with nothing saved, the best of what's here), which means making something the game already has again and
comparing (`lock-the-look` §5). Write the answer in the guide's *Made with*, and once it's there, follow it without
asking again. *Never suggest* is about new offers: a tool the guide already names can still come up in this question.

## Suggesting a setup

Only when a game needs a kind of made art that nothing above covers. Look at what the script found, and at **your
own tool list,** by name and deferred ones included: Higgsfield, Artlist, PixelLab, Meshy, Blender and others
connect there, and only one you can make something with counts: some connections only read. Then show one short
list, with the reason when it isn't obvious, and let them change any line:

> - **Pictures:** Codex. It's here, and signed in with your plan.
> - **3D models:** Blender. It's installed, and free.
> - **Materials and textures:** painted in Blender too.
> - **Pixel art:** nothing here is made for it. Codex can draft it, and I'd clean it up.
>
> Shall I use these for all your games? Tell me what to change, or name a tool I didn't find.

- **Name only the kinds this game needs.** The rest wait for a game that does.
- **What they already have comes first.** If two fit, take the free one unless the paid one is clearly better at this
  job, and say why.
- **The tool never decides the look.** If nothing here draws one well, show it as closely as you can, with games
  that look like it, and say what making it properly would take.
- **A key with no tool that uses it** is only worth a mention. Don't wire it up unasked.

**Nothing here for a kind the game needs?** Offer the free ones that run on their own computer, with the size of the
download. Installing needs its own yes, or its own line in
`setup-project`'s list:

- **Pictures: ComfyUI.** Private, and nothing per picture. It needs an NVIDIA card with at least 4 GB of video memory,
  and roughly 15 GB of downloads. `generate-local-art` §0 has the size for their card, and the steps.
- **3D models: Blender,** from blender.org, under 500 MB. It runs on almost any computer, and gives more control than a
  generator: an agent models with scripts, so a part can be changed without making the whole again. MaterialCraft and
  TextureCraft, from getartcraft.com, are free too, for materials and painted textures.

## Saving it

After their yes, write the file at the path the script gave. Keep what's already there and change only the lines they
answered:

```markdown
# My art tools

For all my games. A game's own style guide wins for that game.

- **Pictures:** <tool>
- **Pixel art:** <tool>
- **3D models:** <tool>
- **Materials and textures:** <tool>
- **Never suggest:** <tool>
- **Spending:** <what may be spent without asking>
```

A line only for what they've answered, and without a *Spending* line, always ask. Another kind of work, such as
sound, gets one the same way. It's about the person, so it never goes into a game's repository, and it holds no keys
or passwords. A saved tool that isn't here today is said in a line, with what you'd use meanwhile; the file stays as
it is.

## Paid tools

- **Check how it's signed in.** The same program can be part of a plan or billed per picture.
- **They say yes before the first paid call,** a test included, with the price of each and a limit for all of them.
  Their *Spending* line can allow more: then stay within it, and say what was spent.
- Credits they've already bought are money too, and a price you can't find counts as paid. Keep count.

## When the owner's away

**The game has a style guide:** its tool, if that's here. If it isn't, or their saved one differs and the guide doesn't
say they've settled it, make at most one draft with the saved tool, kept out of the game, and leave them the question
above.

**It has none yet:** what's saved, or else what's here and costs nothing more.

Either way, spend only within a budget they've already agreed, install nothing and save nothing: your suggestion goes
in the report.

## Working with them

A service's own skill or instructions say how to use it. Two things they don't say:

- **Give the engine a `.glb`,** not a `.blend`, which most engines can only open where Blender is installed. Keep the
  `.blend` or the script that made it with the project's art sources.
- **A tool you haven't used for this look gets one test** before a batch.
