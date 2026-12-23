# The lifecycle, and why each practice exists

This process was extracted from about two months of building a Godot roguelite almost entirely with
agents (Claude Code and Codex), with one person as designer, owner and playtester. Almost every
practice in it exists because something went wrong without it. This page walks the phases in order:
what each one produces, and the failure that taught it.

---

## 0. Find the fun — `prototype-and-play`

**Produces:** a rough browser game the owner wants another go at, and one page of notes. Or a cheap no.

The GDD used to come first. It took an hour or more of questions before anything could be played, and
the first play often contradicted it. Whether an idea is fun is the riskiest question a new game has,
and no document answers it.

- **A menu, not an interview.** Owners recognise what they want faster than they can describe it. The
  menu offers what you do, the camera and the colours, each with a known game beside it.
- **Compare one thing at a time.** When the idea and the camera change together, nobody can tell which
  one worked.
- **Drop, don't pick a favourite.** The best of three dull games still wins a vote. A version stays only
  if the owner wants another go.
- **One level until it's fun.** Prototypes grew menus, levels and generated art before anyone had played
  them, and were thrown away whole.
- **The owner is the playtester.** AI playtesters scored prototypes highly that the owner couldn't
  follow. Here the agent only checks that each version works.

## 1. Lock the look — `lock-the-look` (optional)

**Produces:** a playable scene in the chosen look, and a short style guide made from it.

Generated art drifts one asset at a time. A fixed reference that every generation starts from, chosen once by
you, is what keeps fifty assets looking like one game.

- **Picked by playing, before the project exists.** Looks used to be chosen from four still pictures each, after
  the GDD and the setup. Stills hide how a look moves and whether you can read it in a hurry, and choosing late
  meant rewriting the GDD and the project's settings whenever another medium won.
- **Pictures narrow, play decides.** Six pictures cost little. Two or three playable scenes are what you judge.
- **Different in medium, never only in colour.** An early test gave three directions that were all pixel art,
  because the first reference was.
- **Two rounds, then a reference.** Guessing again rarely gets closer than asking what you have in mind.
- **The tools are yours, the look is the game's.** Which art tools you pay for or like is true of you in every
  game, so it's saved once, on your computer. What made a game's look is true of that game, so its style guide
  records it, and wins there. Before, only a few tools were known, and people who had others were still pointed at
  those.
- **What's already set up comes first,** and free tools fill the gaps: ComfyUI for pictures, Blender for 3D.
- **You pick, not a critic.** A second model was scoring still pictures for an owner who was going to play the
  game anyway.

## 2. Decide what game it is — `design-and-scope`

**Produces:** a short GDD: the pitch, three pillars, the loop and the rules in words, what the whole game
is, what's in and out, and the first version to build.

This used to be a long interview that settled everything before anything was built. Most of it was decided
too early to be decided well: story, economy and screens are easier to judge with a game in front of you.

- **Only what can't wait.** A question is asked now if its answer changes the pillars, the size, the
  platform or the first version. The rest is written down with the moment it will be decided.
- **What play settled isn't asked again.** The rules come from the prototype.
- **No numbers in the GDD.** Speeds and timings change every time someone plays, and a design document full
  of them is long, soon wrong, and read as law. They stay in the prototype's notes, then in the game.
- **Three pillars, not a governing rule.** One rule that decided every cut was applied literally by agents,
  and cut variety the game needed. Pillars are the feelings the whole game is built to give, each with a
  question a feature can fail. When two pull apart, the owner decides at that moment.
- **Look for what a feature breaks.** "Which pillar does it serve?" let everything in, because anything can
  claim one. Asking what it weakens, what it brings with it and what already does its job is what cuts.
- **Count what there is to make; never estimate how long it takes.** A whole list with its numbers shows
  when a game has grown too big. Hours are guesses that look like facts, from people and agents alike.
- **One reader who wasn't there.** The author can't see a gap they remember the answer to. A fresh agent
  with only the GDD finds it.
- **`[OPEN]` instead of a guess.** An agent that meets a gap fills it with something plausible, and
  plausible is how a game drifts from what you meant. Marking undecided things made agents ask.
- **A glossary with one meaning per word.** Agents use terms literally in code. Two meanings for one word
  turned into two systems.
- **The current design, not its history.** Agents building from an early GDD took its history for rules and
  its unmarked gaps for settled answers.
- **A taste profile that filters instead of inspiring.** Games built without the owner felt more generic,
  because the owner's opinions only reached a run through a few questions. `learn-my-taste` writes them down
  once, for every project. It holds reasons, never genres or looks. At first only one agent, a judge, could
  read all of it, so that favourite ideas wouldn't end up in every game. That took pages of rules, and the
  judge itself put one theme into several unrelated games. Now any agent reads it, and a favourite theme is
  only offered: once per game, never the same idea twice, and the owner takes it or leaves it.

## 3. Foundations — `setup-project`

**Produces:** a repository where building can start, after one list and one yes.

- **Look before asking, and before installing.** Every setup used to ask a round of questions the GDD and
  the machine already answered, and agents kept downloading an engine that was already there. Now a script
  finds what's installed, and the owner sees choices, not questions.
- **Safeguards are code.** No commits to `main`, protected vendored and generated files, every script
  checked as it's edited. A rule that depends on remembering it gets forgotten.
- **A guard that cries wolf teaches agents to go around it.** Half of what the old delete guard refused
  was no recursive delete at all: it read a later command's flags as the delete's. It now asks one
  question, whether git or a rebuild could bring the folder back.
- **Few rules, with a ceiling.** The first template loaded about 1,700 words into every session, and projects
  grew it to three times that. It's now under 900 with a limit in the file itself, and what each engine
  does wrong without saying so is a separate list, read when it matters.
- **No instructions on how to develop.** The skills and agents that described how to plan, build and debug
  were almost never used outside one project, and newer models don't need them.
- **The dev mode is there from the first feature,** started by a file the engine never exports, so the game
  holds no reference to it and an export can be checked for it.
- **One seam per engine.** Most of a setup has nothing to do with the engine. What does is one folder, so
  another engine is an addition, not a second copy.
- **The owner is using the screen.** Test and capture runs used to open real game windows, which took the
  keyboard and made the computer unusable for hours. Now they run on a hidden desktop, and a hook refuses a
  game window that nobody asked to see.

## 4. Plan — `plan-and-agree`

**Produces:** one spec you agree to: the promise, the decisions and the checks.

This is the phase with the clearest origin story. A boss system was planned, built and fully tested.
Every test passed, and the owner rejected it the first time they played it. The plan had been
technically sound, but it described a different experience from the one the owner had in mind, and
nothing in the process had checked that the two matched.

So planning now approves the **experience first**: a walkthrough of what the player sees and does,
including a failure path, before any file list. For layout decisions, the options are drawn over real
screenshots next to examples from shipped games, because prose can't be judged by eye. Every plan
asks how it could pass its tests and still be wrong. Risky work starts with a playable slice that the
owner plays before anything else gets built.

What changed since:

- **Rounds with recommendations.** The questions were often worth answering but tiring. Asking every
  question that's ready in one round, each with a recommended answer that "yes" accepts (borrowed from
  [Matt Pocock's grilling skill](https://github.com/mattpocock/skills)), made a round take a minute.
- **One spec, not two documents.** The owner read the questions and answers, not the long plan, so
  planning used to write a decisions ledger for them and a plan for the agents, plus a script and a
  reviewer to check that the two matched. Across ten real features the pair came to about 5,800 words,
  and nearly half of the plan was how to build it, which newer models work out better from the code.
  Now there's one spec, and nothing to keep in step.
- **The requirements are the checks.** Each says what someone could see and who judges it, and
  `build-and-prove` is judged against that same list. The finish level is asked early, because
  "done" had meant a rough version to the builder and a finished one to the owner.
- **One outside reviewer, not a panel.** Hands-off planning used to put three or four agents on
  every round: a designer, a player advocate, a skeptic and, for the GDD, a market analyst. A
  before/after test on two invented games and two model tiers showed that nearly all the
  disagreement came from the skeptic on another vendor's model. The same-model designer re-derived
  the lead's answers, and the panel's splits were buried where the owner didn't read them. Now the
  lead answers, one reviewer from another vendor checks them, and every assumed decision carries a
  runner-up. The first version lost a taste-profile opening on the mid-size model, because the
  reviewer put it in a note the lead never read; it now goes among the reviewer's answers. The test
  is in `research/agent-usage/`.
- **Clear text for unclear rules, scripts for skipped ones.** An adherence test of the hands-off
  skills on three model tiers sorted every miss into one of two kinds. Unclear or silent rules
  tripped every model, and rewriting them fixed that. Clear rules buried in long sentences were
  skipped by the smaller models, and more prose only made the skills longer for the models that
  skip. Where the result can be checked in a file, a script checks it now and the skill says only
  "run it and fix what it lists". What happens before any file exists, like the order of the
  concept steps, stays in the text.
- **Each moment, not one screen.** The sketches of one game's main view started out strong and then
  grew, round by round, into one screen that tried to show every mechanic at once. The rules already
  said to build each screen from the moment, but nothing asked which moments a view serves or when
  each element appears. The note written for each screen now says what shows in which moment.
- **A picture for the menus, not only rules.** Agents that had read every interface rule still drew menus that
  looked like web pages. Rules catch that, but they don't say what to draw. So you pick the look of the menus once,
  from versions drawn over your own game, and every later screen follows it. The long spec per screen went: it ran
  to thousands of words, and the picture and half a page say the same.
- **A way straight to the new part.** The owner is the only judge of feel, and in a game that runs for hours
  a new boss could be an evening away. Each feature now adds its own jump, values and numbers to a dev mode,
  so judging it takes a minute, and the owner sets a number instead of describing it to an agent.

## 5. Track — `track-issues`

**Produces:** an epic with one feature per part of the spec, or a single feature for a small one.

- **Two levels, no stories.** Story tickets once made up about 70% of the board and were almost never
  read. A story-sized piece of work is a checklist line now.
- **Rulings live in issue comments,** and agents read them before writing code. That's how a decision
  made on a Tuesday survives into Friday's session.
- **`Done` takes the owner's word.** It means the owner looked at it, so an agent marking its own work done is
  reviewing itself. When the owner says it's done, the agent moves it.
- **Tasks live in one place.** Status files used to list epics and their states too. Every session paid to read
  that copy, and it was out of date. With a board, the documents don't list tasks at all.

## 6. Build — `build-and-prove`

**Produces:** the agreed checks, committed; then a pull request with the results and a one-page
report. A bug fix or small change takes a shorter path, judged by the builder.

- **Prescribe the proof, not the build.** Newer models plan and split work well by themselves, and
  instructions on how to do it age badly. What they still can't do is vouch for their own work.
- **"Done" is agreed before the build,** and committed, so a check that moved shows in the diff.
- **A check can pass while the promise behind it fails.** It happens when the check measures something
  easier than what was promised. So those say what they leave out, evidence comes from the way the
  player meets the feature, and the reviewer judges the promise as well as the checks.
- **The judge decides before it reads the builder's results.** Reviewers judging the work itself found
  requirements that weren't met, and reviewers reading the report found claims the repository
  contradicted. The two catch different things, in that order, so the results stay out of the
  repository until the review is done.
- **One run, one pull request.** Splitting an unattended epic gave the owner nothing: they merged the
  pieces together anyway, and every piece cost another review. Commits keep each feature undoable.
- **Merge only what was delivered.** With nothing stacked on the pull request, unfinished or disputed
  work can wait for the owner, so no agent has to rule on it in their place.
- **What isn't proven comes first.** Long reports where every row says "delivered" don't get read.
- **It replaced a team of agents.** A lead used to split the work between developer agents, with a brief, a review
  and a report for each piece. One interface overhaul took 15 hours that way, and most of its cost was agents
  re-reading what others had done.
- **Review from another vendor.** A model reviewing code written by its own kind tends to share its blind
  spots. Reviews by a different vendor's model found real bugs that same-model review missed.
- **A second agent has to see something different.** Blind playtesters, another vendor's reviewer and research that
  keeps web pages out of the way earn their cost. An agent that only plays a role on the same model doesn't.
- **Settle a hands-off run before it starts.** The first one stopped on three setup questions. Now a merge guard
  stands in for branch protection, and the reviewer's verdict is a comment, so no second account is needed.

## 7. Play — `playtest`

**Produces:** blind AI playtest reports and an answer to every note the owner brings back from playing.

- **"A green suite is not acceptance."** The rejected boss system passed every test.
- **Blind means blind.** On the first AI playtest panel, playtesters were started inside the
  repository and loaded its instructions automatically, so they knew every boss trick before playing.
  Blind playtesters now start from an empty folder.
- **Look for the shared cause.** After one playtest, four of fifteen findings turned out to be one bug each in a
  shared piece of code. Fixing them there fixed ordinary play too.
- **Every note gets an answer.** Fixed, asked back as a decision, or a ticket. The separate findings document
  is gone: it was one more copy of what the board and the pull request say.
- **AI players often find a game easier than people do.** Their scores compare versions; they never set the
  difficulty.

## 8. Ship — `release-build`

**Produces:** a test build on a restricted itch.io page, a release on the public one, or an upload to Steam.

- **Start the exported build before uploading it.** The original project shipped a bug that only existed there:
  the export silently dropped settings that the editor showed, and the tests never noticed.
- **Agents could never find it.** The first version, `release`, ran only when the owner typed its name. Owners say
  "put it on itch" instead, and games ended up with release skills of their own. Those did more: a button that uploads any branch, a tag
  on the real `main`, and steps for a failed upload. This version brings that back, and answers to plain words.
- **Steam's last step is the owner's.** Steam doesn't let a script make a build public.

## 9. Keep it true — `clean-up-docs`

**Produces:** documents that guide agents without blocking ideas.

Agent instructions decay. The status file once grew to 11,000 words. Worse, old sentences started
acting as rules: a session read outdated lines as "no dialogue system" and built a proposal around
that limit, which the owner threw away. Two principles came out of it:

- **The owner beats the docs.** A direct instruction is the approval; a document that disagrees is out
  of date.
- **Mechanism, not taste.** Rules may protect the repository, but never decide creative calls.

`build-and-prove` corrects whatever its own work made untrue, in the same pull request, and `clean-up-docs` is the
full sweep, when the owner asks. Reversing a decision used to have its own skill, `design-change`. Most times it was
called, the owner was redesigning a screen, and a change of mind is planned like anything else. So `plan-and-agree`
does it: it says once what the change costs, and no document still says the old thing afterwards.

An automatic pipeline for bug reports, `bug-intake`, was dropped because no game had set it up. It's in the history (0.17.0
and earlier) if one ever needs it.
