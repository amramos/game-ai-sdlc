# Fun first

**Skills that take you and your AI agent from an idea to a released game.**

Your agent already knows how to code, so these skills don't teach it. They guide both of you through the process: play
something rough, decide what the game is, agree what "done" means, and prove it was built. How to build it is up to the
agent. Whether it's fun is up to you.

> **Your judgment is cheap to give, and final.** Agents do the work and find the facts. You make the calls, in short
> rounds of questions you can answer with "yes, except 3", and nothing counts as accepted until you've played it.

The whole path, from a one-line idea to a build on itch.io:

```mermaid
flowchart LR
    idea([idea]) --> fun[prototype-and-play<br/>play, drop, change until it's fun]
    fun --> look[lock-the-look<br/>play it in 2–3 looks, keep one]:::optional
    fun --> scope[design-and-scope<br/>questions → a short GDD]
    look --> scope
    scope --> setup[setup-project<br/>repo, safeguards, dev mode]
    setup --> plan[plan-and-agree<br/>questions → one spec]
    plan --> epic[track-issues<br/>spec → issues]
    epic --> build[build-and-prove<br/>build, proof, outside review]
    build --> play[playtest<br/>blind AI + you]
    play --> release[release-build<br/>itch.io, Steam]
    play -->|next feature| plan
    play -->|fixes| build
    classDef optional stroke-dasharray: 4 3
```

Changed your mind about something already decided? Say so to `plan-and-agree`: it tells you once what the change
costs, then plans it. And when a project's documents have grown stale, **`clean-up-docs`** makes them true and short
again, so old rules don't block new ideas.

---

## Install

### Claude Code

```text
/plugin marketplace add amramos/game-skills
/plugin install amramos-game-skills@game-ai-sdlc
```

Then **turn on auto-update**, once: `/plugin` → **Marketplaces** → `game-ai-sdlc` → **Enable
auto-update**. Claude Code doesn't do this by default for marketplaces outside Anthropic's own, and
without it you won't receive new versions (see [Updating](#updating)). Game projects that
`setup-project` creates turn it on for you: their `.claude/settings.json` registers this marketplace
with auto-update on, which applies once you trust the project folder.

From a local copy instead of GitHub: `/plugin marketplace add /path/to/game-skills`.

It's one plugin, **`amramos-game-skills`**, with 14 skills. Skills are called as `/amramos-game-skills:<skill>`.

**Had it as `game-sdlc`?** This is the same plugin under a new name.

- With auto-update on, there's nothing to do. The old name switches off, and the new one installs the next time you
  start Claude Code. Without it, run `claude plugin marketplace update game-ai-sdlc` once, then restart.
- The marketplace is still called `game-ai-sdlc`, so games that already use it keep updating.
- `game-sdlc-godot` switches off too. `setup-project` replaces its setup skill, and its seven `godot-*` skills are
  retired. Games it set up keep working.
- In Copilot or omp, uninstall the old name and install the new one.

### Codex

Codex doesn't install Claude Code plugins, so copy the skills into Codex's skill folder:

```bash
python scripts/install_codex.py          # installs into ~/.codex/skills/
python scripts/install_codex.py --check  # are they up to date?
python scripts/install_codex.py --remove # uninstall (only what this script installed)
```

The projects `setup-project` creates work with both clients (and with omp, below): one shared `AGENTS.md`,
and the same hooks registered for each.

### GitHub Copilot CLI

Copilot CLI installs from this marketplace directly:

```bash
copilot plugin marketplace add amramos/game-skills
copilot plugin install amramos-game-skills@game-ai-sdlc
```

It reads the skills and a project's `AGENTS.md`. It names skills by their plain
names (`design-and-scope`, `build-and-prove`): the `amramos-game-skills:` prefix in the commands below is Claude Code's, and
Copilot doesn't resolve it. It doesn't run the hooks that
`setup-project` registers for Claude Code, Codex and omp, the merge guard included, so ask for builds that
merge themselves only on those clients.

### omp (oh-my-pi) and its desktop apps

omp installs from this marketplace too:

```bash
omp plugin marketplace add amramos/game-skills
omp plugin install amramos-game-skills@game-ai-sdlc
```

omp doesn't auto-update plugins: run `omp plugin upgrade` after each release. A desktop app that
runs the `omp` binary uses the same install.

Projects that `setup-project` creates with omp chosen work in omp as they do in Claude Code: omp reads
`AGENTS.md`, `CLAUDE.md` and `.claude/skills/`, and the project's `.omp/` folder adds the rest: a hook
bridge that runs the same safeguards (the merge guard included), and a setting that keeps the Codex skill
copies from showing up twice.

### Antigravity (`agy`, its desktop app and its IDE)

Antigravity doesn't read this marketplace, so copy the skills into its global skill folder, as for Codex:

```bash
python scripts/install_antigravity.py          # installs into ~/.gemini/config/skills/
python scripts/install_antigravity.py --check  # are they up to date?
python scripts/install_antigravity.py --remove # uninstall (only what this script installed)
```

For one project only, add `--target <project>/.agents/skills`. Skills are named by their plain names
(`design-and-scope`, `build-and-prove`), without the `amramos-game-skills:` prefix, which is Claude Code's. Antigravity doesn't run
the hooks that `setup-project` registers for other clients, so ask for builds that merge themselves
only on Claude Code, Codex or omp. If a skill doesn't show up, check the Customizations
panel or run `agy plugin list`, and re-run the script: Antigravity's folder layout has changed between
releases. The install was checked on `agy` 1.5.18.

### Updating

**With auto-update on**, Claude Code checks this marketplace in the background a few minutes into a
session, installs any new version, and shows *"Plugin updated … Run /reload-plugins to apply"*. The
new version loads after `/reload-plugins` or in your next session.

**Without it**, nothing tells you a new version exists. Update by hand:

```bash
claude plugin marketplace update game-ai-sdlc
claude plugin update amramos-game-skills@game-ai-sdlc
```

**To hear about new versions**, watch this repository on GitHub (*Watch → Custom → Releases*): every
version gets a release, with what changed in [CHANGELOG.md](CHANGELOG.md). Codex and Antigravity users
re-run `python scripts/install_codex.py` or `python scripts/install_antigravity.py` after updating their
copy of the repository. Skills this package has retired move to a
`skills-retired` folder beside it.

---

## Your first game, step by step

**0. Say what you like — `/amramos-game-skills:learn-my-taste`** *(optional, once)*

A 15–25 minute interview: games and other media you love, moments that got you, your own game ideas, and what
spoils a game for you. Then you correct a playback of what it inferred. Out comes one short file in your home
folder (`~/.game-sdlc/taste.md`) that every project reads: your values, the signature you want across your
games, your hard limits and some weak leanings. It holds reasons, not content, so it doesn't pick genres for
you. Agents read it before they recommend something. It works as a filter: at most one idea per game comes
from it, on its own, for you to take or leave. It's yours: any agent tool reads it, but nothing committed to
your repositories quotes it. Later skills ask before adding anything to it. `lock-the-look`,
`design-and-scope` and `plan-and-agree` offer it when it's missing; say no and they carry on as before.

**1. Find the fun — `/amramos-game-skills:prototype-and-play`**

Give it your pitch, in a sentence or two. It answers with a short menu of what the game could be: what
you do, the camera, the colours, each with games you know. Pick a few, or say "you pick". It builds two
or three rough browser games you open with a double click, and asks two things: do you want another go,
and which do you drop? What's left changes one thing at a time until you can't put it down, or you find
out cheaply that it isn't fun. Once one is left, sliders let you tune it as you play. All that's written is
one page of notes.

**2. Pick the look by playing — `/amramos-game-skills:lock-the-look`** *(optional, now or later)*

You see about six looks as pictures and pick two or three. Then you play your own game in each of them: same
rules, same camera, one short scene. Drop what doesn't work and keep one. If two rounds don't find it, you're
asked for a reference instead of more guesses. The winner becomes a short style guide that every later picture
starts from: colours, fonts, sizes, how things move, and how the art was made.

Some of those looks come from a [style catalog](https://amramos.github.io/game-sdlc-styles/) of ten, from chunky
pixel art to a paper theatre, each with a recipe, Godot code and a demo you can open (`/amramos-game-skills:browse-styles`
lists them). For a game you're already building, it tries the looks on one of its real scenes.

The first time a game needs made art, it looks at the **art tools** you already have, connected or installed
(Higgsfield, Artlist, PixelLab, Codex, Antigravity, Meshy, Blender and others), suggests which to use for pictures,
pixel art and 3D, and lets you change any line. Your answer is saved on your computer for all your games, never in a
repository. With nothing set up, it offers the free ones: ComfyUI for pictures, Blender for 3D. It asks before
anything that costs money or needs installing.

**3. Decide what game it is — `/amramos-game-skills:design-and-scope`**

It starts from those notes, so what you settled by playing isn't asked again. In about three rounds of
questions, each with a recommendation you can answer with "yes", you settle the three feelings the game
is built on, what keeps it interesting the tenth time, what's in and what's out, where it runs, and the
first version to build. It pushes back on vague answers, and asks what you'd keep if you could only have
half of it. For a game you'll sell, it looks up the closest ones first. Story, economy and screens wait
until you plan them, when there's a game to try them in. Out comes a short GDD.

**4. Set up the repository — `/amramos-game-skills:setup-project`**

It reads your GDD and looks at your computer first, then shows **one list** of everything it will do, with
its choices already made. You say yes, or change a line. It:

- **uses what you have:** the engine and test tools already installed, instead of downloading them again;
- creates the project with a short `AGENTS.md` (the rules every agent reads, about a page and a half),
  safeguards for Claude Code, Codex and omp, tests, CI on every pull request, and an itch.io release workflow;
- puts in a **dev mode** from the first day. **F1** opens it: jump to a part, change things, tune numbers
  while you play. It starts almost empty and each feature adds its own lines. It runs on a copy of your saves,
  so your progress is never touched, and an export that contains it fails;
- proves it all with a real export that starts, then puts it on a private GitHub repository.

The safeguards stop an agent from committing to `main`, from merging when you haven't allowed it, and from
deleting a folder whose files git couldn't bring back.

Godot is built in and tested. For Unity, Unreal or a web game it says it hasn't been tried, sets up the
part every engine shares, and works out the rest with you.

**5. Plan a feature — `/amramos-game-skills:plan-and-agree <feature>`**

Rounds of questions with recommendations, the feature played through on paper (including a failure),
and sketches over real screenshots for layout choices. You agree to **one short spec**: what the player
gets, how finished it should be, every decision, and the checks that will prove it was delivered. It
doesn't say how to build it. A small feature gets one round and a few lines; for a big one, another
vendor's model reads the spec once and looks for what's missing and for checks that could pass while
the promise is broken.

Away from the keyboard? Say so, and it answers the rounds itself. Those decisions are marked *assumed*,
each with a runner-up, so when you're back you read only those.

**6. Build it — `/amramos-game-skills:build-and-prove`**

Give it a ticket, a feature, an epic or the agreed spec. A big spec can go on the board first, as an epic with one
feature per part (`track-issues`, Linear or GitHub Issues). It isn't told how to build. Its effort goes into proof:

- the checks are agreed first, and the ones that only stand in for the real promise say what they leave out;
- it builds, then gathers evidence from the final version;
- a model from another vendor, when one is available, judges every check and the promise itself before it reads the
  builder's own results.

You get one pull request, a whole epic included, and one page: what isn't proven first, what was decided without
you, and what only you can judge by playing. Bug fixes and small changes take a short path without the outside review.

You merge, or it does: allow it at setup or ask for it on a run. It merges only when everything was delivered, the
reviewer approved and CI passed, and it tags `main` first so the merge can be undone. The project's **merge guard** hook
refuses an agent's merge you didn't allow, even where your GitHub plan has no branch protection.

Each feature also joins the game's **dev mode**, which `setup-project` puts in from the start: jump straight to the new
boss or level, change your health or items, and tune the numbers as you play. What you save becomes the default, and
players never get the menu.

**7. Play it — `/amramos-game-skills:playtest`**

A panel of blind AI playtesters plays the real window or the game's rules as text, and reports where
they got confused and what they'd want to play again. Then you play, and send your notes as they come: each one
gets fixed, comes back to you as a decision, or becomes a ticket, and you hear what happened to every one.

**8. Ship it — `/amramos-game-skills:release-build`**

Ask for a test build and any branch goes to a restricted itch.io page for your testers. Ask for a release and it checks
`main`, agrees the version with you and tags it. Then CI exports every platform, starts the exported build as a smoke
test, and uploads it to your public page. A game on Steam gets uploaded to a test branch there, and you make it
public on Steam's website.

**And when you find a bug,** give it to `/amramos-game-skills:build-and-prove`: it sees the bug happen first, fixes it, and shows
that it's gone.

---

## All skills

| Skill | Called by | What you get |
|---|---|---|
| `learn-my-taste` | you, once (offered when missing) | A short file of how you judge games, used by every project's agents |
| `prototype-and-play` | you | From a pitch to something fun: rough browser games you play, drop and change, and one page of notes |
| `design-and-scope` | you | What game the prototype becomes, what's in and out, and the first version to build: a short GDD |
| `setup-project` | you | A repository ready to build in: short rules, safeguards, tests, dev mode, CI and release |
| `lock-the-look` | you | Pick the look by playing your game in two or three, then a short style guide |
| `browse-styles` | lock-the-look, or you to browse | Ready-made looks to start from, matched to your game |
| `generate-local-art` | you or agents | Free pictures made on your own graphics card, cleaned onto the palette |
| `plan-and-agree` | you | One short spec you agree to: the promise, the decisions and the checks. Can work while you're away |
| `track-issues` | you or agents | Tickets, epics and statuses on Linear or GitHub, kept in step with the work |
| `build-and-prove` | you | A ticket, feature, epic or spec built, with an honest result for each agreed check, judged by another vendor's model where one is available |
| `design-ui` | agents, or you | The ten commandments for game interfaces; you pick the look of the menus from pictures; a ranked review of a screen |
| `playtest` | you or agents | Blind AI playtest reports; your own notes turned into fixes and tickets |
| `release-build` | you | A test build or a release on itch.io, or on Steam |
| `clean-up-docs` | you | A project's documents made true and short again |

---

## The principles behind it

1. **You're the owner.** A direct instruction from you is the approval. An agent states the cost once,
   then builds it; repeating an objection you've already answered is a failure.
2. **Mechanism, not taste.** Rules may protect the repository (branches, typing, file formats). They
   never decide creative calls.
3. **Experience before mechanism.** You approve what the player sees and does, not a file list.
4. **Facts are found, decisions are asked.** Agents never ask you what they can look up.
5. **A green test suite is not acceptance.** Every gate is provisional until you've played it.
6. **A second opinion from another vendor's model.** It misses different things than the model that
   wrote the code.
7. **Docs are evidence, not law.** Every decision record says what would make it wrong; old text gets
   deleted, not appended to.
8. **Safety is code.** Hooks and CI enforce the rules that matter, so nobody has to remember them.

[docs/lifecycle.md](docs/lifecycle.md) explains each phase, and the failure that taught each practice.

---

## Optional tools the skills use when present

| Tool | Used by | Without it |
|---|---|---|
| [Codex CLI](https://github.com/openai/codex) and its Claude Code plugin | adversarial review, a second reader for specs, image generation | a different Claude model reviews instead, and says so |
| [GitHub CLI](https://cli.github.com/) | PRs, releases, GitHub Issues | the skills tell you the manual steps |
| Linear connector | `track-issues` | GitHub Issues, or the plan in the repo |
| [ComfyUI](https://github.com/comfyanonymous/ComfyUI): a free app that runs image models on your own GPU, with a model picked for your card from a maintained list (Z-Image Turbo builds from 6 GB of video memory, SDXL from 4 GB) | generate-local-art, lock-the-look | whatever else is set up: any image service or agent you have |
| [Blender](https://www.blender.org/) (free) | 3D models | another 3D tool you have, or shapes drawn in code; for a 3D game, `setup-project` offers to install it |
| Art services such as [Higgsfield](https://higgsfield.ai/), [Artlist](https://artlist.io/), [PixelLab](https://www.pixellab.ai/) and [Meshy](https://www.meshy.ai/) (paid) | pictures, pixel art, 3D | the free tools; you say yes to paid calls first |
| [pixelforge](https://github.com/amramos/pixelforge) | palette and canvas lint for pixel art | no automatic palette check |
| [butler](https://itch.io/docs/butler/) | release (in CI, installed automatically) | — |

---

## This repository

```text
.claude-plugin/marketplace.json   the marketplace: one plugin
plugins/amramos-game-skills/      the plugin's skills; each engine is a folder in
                                  skills/setup-project/engines/
scripts/install_codex.py          copy the skills into Codex
scripts/install_antigravity.py    copy the skills into Antigravity
scripts/check_package.py          lint the package: manifests, frontmatter, links, leftovers
scripts/test_template.py          create a project from the template and run its hook tests
scripts/tests/                    unit tests for the scripts
docs/lifecycle.md                 the phases, and why each practice exists
research/                         the literature behind the rules, with sources (not shipped)
```

Before publishing a change:

```bash
python scripts/check_package.py
python -m unittest discover -s scripts/tests
python scripts/test_template.py
```

To release: bump `version` in `plugin.json` and `metadata.version` in
`.claude-plugin/marketplace.json` (the checker keeps them equal; plugin entries carry no version of
their own), add a [CHANGELOG.md](CHANGELOG.md) entry, push to `main`, then
`gh release create v<version> --title <version> --notes "<the changelog entry>"`. Without a version
bump, users with auto-update don't receive the change.

## Limits, honestly

- **Only Godot is built in and tested.** The process doesn't depend on the engine, and neither do most of
  the safeguards `setup-project` installs. For another engine it says so, brings the shared part, and
  works out the rest with you.
- **Agents playing the real window need a bridge in your game**, to list click targets and take
  input, and headless text play needs your rules exposed as text. `playtest` describes both; the
  package doesn't ship a ready-made bridge yet.
- **Steam is new and untried.** `release-build` follows Steam's documentation, but no game has been uploaded with it yet,
  and Steam always leaves the last step, making a build public, to you.
- **It grew out of one solo project** with one owner deciding. A team would need its own answer to
  "who is the owner".

## Contributing

Issues and pull requests are welcome: see [CONTRIBUTING.md](CONTRIBUTING.md). Security problems go
through private reporting instead: see [SECURITY.md](SECURITY.md).

## License

[MIT](LICENSE). Use it, change it, share it.
