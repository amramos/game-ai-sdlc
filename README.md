# game-ai-sdlc

**A development lifecycle for making games with AI agents, packaged as Claude Code plugins.**

Agents can design with you, build, test and even playtest a game. What they can't do is tell whether
it's fun. Only you can. So this process is built around one idea:

> **Keep your judgment cheap to give and final.** Agents do the work and find the facts; you make the
> calls, in short rounds of questions you can answer with "yes, except 3"; and nothing counts as
> accepted until you've played it.

It covers the whole path, from a one-line idea to a build on itch.io:

```mermaid
flowchart LR
    idea([idea]) --> gdd[gdd / gdd-handsoff<br/>design interview]
    gdd --> proto[prototype<br/>2–3 web versions]:::optional
    proto --> setup[setup-godot<br/>repo, rules, CI]
    gdd --> setup
    setup --> art[art-direction<br/>style guide]:::optional
    setup --> plan[feature-planning<br/>rounds → ledger]
    art --> plan
    plan --> epic[issue-tracking<br/>plan → epic]
    epic --> build[team-lead<br/>agents build, review]
    build --> play[playtest<br/>blind AI + you]
    play --> release[release<br/>itch.io via CI]
    play -->|next feature| plan
    bugs([bug reports]) --> intake[bug-intake<br/>triage → fix PR]
    intake --> build
    classDef optional stroke-dasharray: 4 3
```

Two more skills run alongside everything: **`design-change`** for when you deliberately reverse a
decision, and **`docs-cleanup`**, which keeps the project's documents true at the end of every epic so
stale rules don't block new ideas.

---

## Install

### Claude Code

```text
/plugin marketplace add amramos/game-ai-sdlc
/plugin install game-sdlc@game-ai-sdlc
/plugin install game-sdlc-godot@game-ai-sdlc
```

Then **turn on auto-update**, once: `/plugin` → **Marketplaces** → `game-ai-sdlc` → **Enable
auto-update**. Claude Code doesn't do this by default for marketplaces outside Anthropic's own, and
without it you won't receive new versions (see [Updating](#updating)). Game projects that
`setup-godot` creates turn it on for you: their `.claude/settings.json` registers this marketplace
with auto-update on, which applies once you trust the project folder.

From a local copy instead of GitHub: `/plugin marketplace add /path/to/game-ai-sdlc`.

| Plugin | What's in it |
|---|---|
| **`game-sdlc`** | The process, engine-agnostic: 18 skills and 2 agents |
| **`game-sdlc-godot`** | The Godot 4 engine pack: `setup-godot` and seven Godot workflow skills |

Skills are called as `/game-sdlc:<skill>` and `/game-sdlc-godot:<skill>`.

### Codex

Codex doesn't install Claude Code plugins, so copy the skills into Codex's skill folder:

```bash
python scripts/install_codex.py          # installs into ~/.codex/skills/
python scripts/install_codex.py --check  # are they up to date?
python scripts/install_codex.py --remove # uninstall (only what this script installed)
```

The projects `setup-godot` creates work with both clients (and with omp, below): one shared `AGENTS.md`, the same hooks
registered for each, and the same three agent roles.

### GitHub Copilot CLI

Copilot CLI installs from this marketplace directly:

```bash
copilot plugin marketplace add amramos/game-ai-sdlc
copilot plugin install game-sdlc@game-ai-sdlc
copilot plugin install game-sdlc-godot@game-ai-sdlc
```

It reads the skills, the two agents and a project's `AGENTS.md`. It names skills by their plain
names (`gdd`, `team-lead`): the `game-sdlc:` prefix in the commands below is Claude Code's, and
Copilot doesn't resolve it. It doesn't run the hooks that
`setup-godot` registers for Claude Code, Codex and omp, the merge guard included, so keep hands-off builds
that merge (`team-lead-handsoff`) on those clients.

### omp (oh-my-pi) and its desktop apps

omp installs from this marketplace too:

```bash
omp plugin marketplace add amramos/game-ai-sdlc
omp plugin install game-sdlc@game-ai-sdlc game-sdlc-godot@game-ai-sdlc
```

omp doesn't auto-update plugins: run `omp plugin upgrade` after each release. A desktop app that
runs the `omp` binary uses the same install.

Projects that `setup-godot` creates with omp chosen work in omp as they do in Claude Code: omp reads
`AGENTS.md`, `CLAUDE.md`, `.mcp.json` and `.claude/skills/`, and the project's `.omp/` folder adds
the rest. That folder has a hook bridge that runs the same safeguards (the merge guard included),
the three agent roles, and a setting that keeps the Codex skill mirrors from showing up twice. A
session doesn't need to check compatibility again. The agents set no model, so they run on the
session's model unless your omp config routes them.

### Antigravity (`agy`, its desktop app and its IDE)

Antigravity doesn't read this marketplace, so copy the skills into its global skill folder, as for Codex:

```bash
python scripts/install_antigravity.py          # installs into ~/.gemini/config/skills/
python scripts/install_antigravity.py --check  # are they up to date?
python scripts/install_antigravity.py --remove # uninstall (only what this script installed)
```

For one project only, add `--target <project>/.agents/skills`. Skills are named by their plain names
(`gdd`, `team-lead`), without the `game-sdlc:` prefix, which is Claude Code's. Antigravity doesn't run
the hooks or agents that `setup-godot` registers for other clients, so keep hands-off builds that merge
(`team-lead-handsoff`) on Claude Code, Codex or omp. If a skill doesn't show up, check the Customizations
panel or run `agy plugin list`, and re-run the script: Antigravity's folder layout has changed between
releases. The install was checked on `agy` 1.5.18. Skills marked manual-only (`bug-intake`,
`design-change`, `release`) don't appear in the model's list of skills; type `/<name>` to run them.

### Updating

**With auto-update on**, Claude Code checks this marketplace in the background a few minutes into a
session, installs any new version, and shows *"Plugin updated … Run /reload-plugins to apply"*. The
new version loads after `/reload-plugins` or in your next session.

**Without it**, nothing tells you a new version exists. Update by hand:

```bash
claude plugin marketplace update game-ai-sdlc
claude plugin update game-sdlc@game-ai-sdlc
claude plugin update game-sdlc-godot@game-ai-sdlc
```

**To hear about new versions**, watch this repository on GitHub (*Watch → Custom → Releases*): every
version gets a release, with what changed in [CHANGELOG.md](CHANGELOG.md). Codex and Antigravity users
re-run `python scripts/install_codex.py` or `python scripts/install_antigravity.py` after updating their
copy of the repository.

---

## Your first game, step by step

**0. Say what you like — `/game-sdlc:taste-profile`** *(optional, once)*

A 15–25 minute interview: games and other media you love, moments that got you, your own game ideas,
and what spoils a game for you. Then you correct a playback of what it inferred. Out comes one short
file in your home folder (`~/.game-sdlc/taste.md`) that every project reads: your values, the
signature you want across your games, your hard limits and some weak leanings. It holds reasons, not
content, so it doesn't pick genres for you. Agents that draft options see only your hard limits;
only agents that judge finished options see all of it, and they tell you which entry decided. It's
yours: any agent tool reads it, but nothing committed to your repositories quotes it. Later
skills ask before adding anything to it. `gdd`, `art-direction` and `feature-planning` offer it when it's missing; say
no and they carry on as before.

**1. Design it — `/game-sdlc:gdd`**

Start with a one-line idea, or nothing at all. The skill interviews you in rounds: genre, comparable
games, pitch, the rule that decides every cut, core loop, mechanics, art style, platforms. Every
question comes with a recommendation, so you can answer a round with "yes to all except 2". While you
answer, research agents look up comparable games and the market. You make every call. Anything you
leave undecided becomes an `[OPEN]` question instead of a quiet guess. Before it's handed over, a
blind agent tries to build from it alone and logs every decision it had to invent, and anything
blocking the first playable comes back to you. Out comes `GDD.md`, with a worked example and a first
playable.

Don't want an interview? `/game-sdlc:gdd-handsoff` needs about 30 seconds of input: an idea (or
"surprise me"), a few games you love and one you find boring, and a scope. It drafts three different
concepts and you pick one; then the lead agent writes the GDD round by round, with one outside
reviewer (a model from another vendor when available) checking every round and research agents
answering the market questions. Quality gates check that every mechanic serves one of the game's
three pillars, that the scope fits, and that the hook isn't a reskin. Blind AI playtesters then play
a quick prototype of the core loop, and the lead revises it if they don't get it or don't want
another round. You get a one-page summary: the pitch, the five decisions assumed for you (each with
its runner-up), the playtesters' verdict, and the three likeliest ways the game fails.

**2. Try the core first — `/game-sdlc:prototype`** *(optional)*

It builds two or three throwaway browser prototypes, each taking a different approach to the core
mechanic. Each opens with what it tests and what to ignore, teaches itself in a few guided steps,
and draws the game in its own camera rather than as text. You play them, and so do blind AI
playtesters, who play without ever seeing the design; one of them skips the tutorial, to show what
the screen teaches on its own. You pick one, the GDD is updated with its tuned values, and the rest
are thrown away.

**3. Set up the repository — `/game-sdlc-godot:setup-godot`**

One round of questions (folder, Godot version, renderer, resolution, input, working style), which you
can answer with "use every recommendation". Then one list of everything it will do, and one yes. It:

- installs what's missing, including the export templates;
- creates a Godot project with `AGENTS.md` (the rules every agent follows, with your GDD's terms as
  its glossary), day-one decision records (ADRs), safety hooks for Claude and Codex, GUT tests, CI on
  every pull request, and an itch.io release workflow;
- proves the export presets with a real export, and boots the build;
- merges the scaffold into `main`, creates the private GitHub repository and pushes it.

It doesn't hand you a chore list. The hooks find Python, gdtoolkit and Godot on their own (no `PATH`
edits, no restarts), and itch.io setup waits for the first `release`. What's left for you is approving
the Godot MCP server the first time Claude Code opens the project.

Your **working style** (hands-off or interactive) is written into `AGENTS.md`, so every later skill
offers its next step in that style: after `gdd-handsoff`, the next feature is offered as
`feature-planning-handsoff`.

**4. Set the look — `/game-sdlc:art-direction`** *(optional)*

It looks in the style catalog first (`/game-sdlc:style-catalog` lists it): ten ready-made looks, from
chunky pixel art and neon vector to an ink graphic novel, a paper theatre and a tabletop diorama,
each with rules, a recipe and Godot code tested against it. Browse them, with demos you can play, in
the [style catalog](https://amramos.github.io/game-sdlc-styles/); the plugin itself ships only the
text agents read and a small preview of each. When an entry fits your game, you get one set of frames in that look, made
your own with your palette, fonts and setting, instead of a search across directions. When none
fits, it says which came closest and why, and builds a look from scratch, as follows.

It generates two or three style directions as style frames (a scene, a character, a prop, a UI panel)
and you pick one. Directions differ in more than colour: if the GDD's style was only assumed (as
`gdd-handsoff` does), they're in different media — say pixel art, vector and low-poly 3D, with one
keeping the GDD's style. If you chose the style yourself, they stay in it and differ in rendering. If
a different medium wins, the GDD and the project's display settings are updated to match. The frames, palette, sizes and the exact prompt are saved in `docs/art/`, and every
later asset is generated against them. It first checks what can already make images: the agent's own
image tool (Codex has one), connected image tools, an installed ComfyUI. It offers to set one up only
when nothing fits, explaining what each option needs.

In a hands-off project, a critic agent picks the direction instead. The pick is marked *assumed*, and
you're shown the chosen direction next to the runners-up: reply with another direction's name to swap.

**5. Plan a feature — `/game-sdlc:feature-planning <feature>`**

Rounds of questions about what the player will see and do, a walkthrough that includes a failure path,
sketches over real screenshots for layout decisions, and a list of ways the plan could pass and still
be wrong. You approve a short **decisions ledger**: every decision, who made it, and when. The long
technical plan is for the agents, and a reviewer checks that it contains every decision and invents
none.

Away from the keyboard? `/game-sdlc:feature-planning-handsoff` has the lead answer the rounds
instead, with one reviewer from another model vendor checking each round. Decisions that are really
yours get marked *assumed*, each with a runner-up (the reviewer's answer where they disagreed), so
when you're back you read only those.

**6. Build it — `/game-sdlc:team-lead`**

The approved plan becomes an epic, with one feature per work package (`issue-tracking`, Linear or
GitHub Issues). A lead agent writes a brief, agrees the interfaces, and runs developer agents: in
parallel for independent pieces, one after another for pieces that share state. Each piece is reviewed adversarially by a model from another vendor as it lands, then the
lead playtests the result, runs every check, cleans the docs, and opens a pull request for each
checkpoint you'll actually look at (usually the playable slice, then the rest).
You merge. The run ends with a short story page: who did what, pushback, disagreements, the results,
and how to try it yourself.

`/game-sdlc:team-lead-handsoff` merges reviewed work to `main` itself, behind a checklist (CI green,
reviewer approval, the exported build boots, a tag before every merge so it can be reverted). It
doesn't stop to ask about setup:
- if the project hasn't allowed agent merges yet, it records that with an ADR first (`setup-godot`
  can do this on day one);
- the reviewer's verdict goes on the PR as a comment, so no second GitHub account is needed;
- where your GitHub plan has no branch protection, the project's **merge guard** hook refuses an
  agent's merge into `main` unless CI passed and the latest verdict approves the exact commit being
  merged;
- review stops after two cycles, and then the lead decides: it fixes, declines or defers what the
  reviewer still holds, posts that ruling on the PR, and merges. It stops a PR only for a finding that
  risks data, security or the repository's own rules;
- every role has a capability floor, and the report names the model that filled it. If no reviewer
  at or above the floor ran, the lead leaves the PRs for you instead of merging.

*New, and still being tried out:* `/game-sdlc:build-and-prove` builds a ticket, feature, epic or spec
without prescribing how, and spends its effort on proof instead. The checks are agreed first, and the
ones that only stand in for the real promise say what they leave out. Then it builds, gathers evidence
from the final version, and a model from another vendor (when one is available) judges every check and
the promise itself before it reads the builder's own results. You get one pull request, a whole epic
included, and one page: what isn't proven first, what was decided without you, and what only you can
judge by playing. If you chose to let agents merge at setup, it merges the work itself, but only when
everything was delivered and the reviewer approved. Bug fixes and small changes take a short path without the outside review.

**7. Play it — `/game-sdlc:playtest`**

A panel of blind AI playtesters plays the real window or the game's rules as text, and reports where
they got confused and what they'd want to play again. Then you play. Your findings become a document
that maps each finding to its fix and the test that now covers it.

**8. Ship it — `/game-sdlc:release playtest`** (or `public`)

It writes release notes from what merged since the last tag, pushes a tag, and CI exports every
platform, boots the exported build as a smoke test, and uploads to itch.io with butler. Playtest builds
go to a restricted page.

**And when bugs come in — `/game-sdlc:bug-intake`** sets up a pipeline once: a bug on GitHub or Linear
gets an agent's triage (reproduction, confidence, recommendation), and when you label it `agent-ready`,
a fix agent opens a pull request that starts from a failing test.

---

## All skills

| Skill | Plugin | Called by | What you get |
|---|---|---|---|
| `taste-profile` | game-sdlc | you, once (offered when missing) | A short file of how you judge games, used by every project's agents |
| `gdd` | game-sdlc | you | A GDD from a design interview with research |
| `gdd-handsoff` | game-sdlc | you | A provisional GDD from a 30-second intake, a concept pick, a lead and an outside reviewer |
| `gdd-core` | game-sdlc | the two above | The shared method (hidden from the menu) |
| `prototype` | game-sdlc | you | 2–3 web prototypes, played and compared |
| `setup-godot` | game-sdlc-godot | you | A Godot repo with rules, ADRs, hooks, GUT, CI, release |
| `art-direction` | game-sdlc | you | A style guide every asset is generated against |
| `style-catalog` | game-sdlc | art-direction, or you to browse | Ready-made looks to start from, matched to your game |
| `comfyui-art` | game-sdlc | you or agents | Local image generation, cleaned onto the palette |
| `feature-planning` | game-sdlc | you | A plan and a decisions ledger you approve |
| `feature-planning-handsoff` | game-sdlc | you | The same, decided by the lead and an outside reviewer while you're away |
| `feature-planning-core` | game-sdlc | the two above | The shared method (hidden from the menu) |
| `issue-tracking` | game-sdlc | agents | Epic → Feature on Linear or GitHub, statuses kept current |
| `build-and-prove` | game-sdlc | you | A ticket, feature, epic or spec built, with an honest result for each agreed check, judged by another vendor's model where one is available |
| `team-lead` | game-sdlc | you | An epic built by an agent team, as PRs for you to merge |
| `team-lead-handsoff` | game-sdlc | you | The same, merged to `main` behind a checklist |
| `game-ui` | game-sdlc | agents, or you | The ten commandments for game interfaces; a screen spec; a ranked UI review of a screen |
| `playtest` | game-sdlc | you or agents | Blind AI playtest reports; your findings mapped to fixes |
| `release` | game-sdlc | you | A playtest or public build on itch.io |
| `bug-intake` | game-sdlc | you, once | Bugs triaged and fixed as PRs, automatically |
| `design-change` | game-sdlc | you | A deliberate reversal, with its cost stated and records closed |
| `docs-cleanup` | game-sdlc | agents | Docs kept true and short after every epic |
| `godot-plan`, `godot-feature-dev`, `godot-debug`, `godot-refactor`, `godot-architecture`, `godot-code-review`, `godot-scene-inspector` | game-sdlc-godot | agents | Godot-specific ways of working |

Agents: `team-developer` and `adversarial-reviewer` (in `game-sdlc`); `setup-godot` adds
`godot-developer`, `godot-debugger` and `godot-reviewer` to each project.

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
| [Codex CLI](https://github.com/openai/codex) and its Claude Code plugin | adversarial review, the round reviewer in hands-off planning, image generation | a different Claude model reviews instead, and says so |
| [GitHub CLI](https://cli.github.com/) | PRs, releases, bug intake | the skills tell you the manual steps |
| Linear connector | issue-tracking, bug intake | GitHub Issues, or the plan in the repo |
| [ComfyUI](https://github.com/comfyanonymous/ComfyUI): a free app that runs image models on your own GPU, with a model picked for your card from a maintained list (Z-Image Turbo builds from 6 GB of video memory, SDXL from 4 GB) | comfyui-art, art-direction | whatever else is set up: the agent's own image tool, the Codex CLI, an image API through MCP, Meshy |
| [Meshy](https://www.meshy.ai/) (paid) | 3D art | 2D only; every paid call is confirmed first |
| [pixelforge](https://github.com/amramos/pixelforge) | palette and canvas lint for pixel art | no automatic palette check |
| [butler](https://itch.io/docs/butler/) | release (in CI, installed automatically) | — |

---

## This repository

```text
.claude-plugin/marketplace.json   the marketplace: two plugins
plugins/game-sdlc/                the process plugin (skills/, agents/)
plugins/game-sdlc-godot/          the Godot pack (setup-godot and its project-template/, godot-* skills)
scripts/install_codex.py          copy the skills into Codex
scripts/install_antigravity.py    copy the skills into Antigravity
scripts/check_package.py          lint the package: manifests, frontmatter, links, leftovers
scripts/test_template.py          instantiate the Godot template and run its hook tests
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

To release: bump `version` in both `plugin.json` files and `metadata.version` in
`.claude-plugin/marketplace.json` (the checker keeps them equal; plugin entries carry no version of
their own), add a [CHANGELOG.md](CHANGELOG.md) entry, push to `main`, then
`gh release create v<version> --title <version> --notes "<the changelog entry>"`. Without a version
bump, users with auto-update don't receive the change.

## Limits, honestly

- **Godot only, for now.** The process skills don't depend on the engine, but only Godot has a setup
  skill and a CI pipeline. Another engine is another pack (`setup-unity`, …).
- **Agents playing the real window need a bridge in your game**, to list click targets and take
  input, and headless text play needs your rules exposed as text. `playtest` describes both; the
  package doesn't ship a ready-made bridge yet.
- **Steam isn't automated.** `release` covers itch.io; Steam is described as a later step.
- **It grew out of one solo project** with one owner deciding. A team would need its own answer to
  "who is the owner".

## Contributing

Issues and pull requests are welcome: see [CONTRIBUTING.md](CONTRIBUTING.md). Security problems go
through private reporting instead: see [SECURITY.md](SECURITY.md).

## License

[MIT](LICENSE). Use it, change it, share it.
