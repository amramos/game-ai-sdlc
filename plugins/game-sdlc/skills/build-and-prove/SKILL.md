---
name: build-and-prove
description: Build a ticket, feature, epic, plan or spec, then prove it was delivered — agree a short list of checks before any code, build it however works best, gather evidence from the final version, and have a model from another vendor judge each check and the promise behind them. Ends with one pull request, merged when the project lets agents merge, and a one-page report that puts what isn't proven first. Use when the user invokes it, asks to build or implement a spec, plan, ticket or epic and show it does what was asked, or asks for proof of parity with a plan.
argument-hint: "The ticket, feature, epic, plan or spec to build, and anything to skip"
---

# Build and prove

The owner should be able to trust the result without reading the code or the story of the build.

**How you build is yours to decide**: the approach, the order, whether to use other agents. What's
fixed is the agreement before the build and the proof after it.

**A bug fix or a small change that has no spec** takes the short path at the end instead of steps 1 to 5.

## 1. Agree the checks

Find what was asked: the document, the issue and its comments (which hold the owner's later
rulings), and the decisions it cites. Then take the matching route:

| What you have | What to do |
|---|---|
| A spec from `plan-and-agree` | It is the checks file. `agreed`: commit it if it isn't yet, and go on to step 2. `assumed`: the same, but only if the owner asked for it to be built. First do what its planning left for later (the GDD, ADRs and board, marked assumed), and list the assumptions in the report. `draft`: back to `plan-and-agree` |
| Another plan or spec | Its requirements are the checks. Show the owner only what's new: gaps, stand-ins it didn't mention, a missing finish level |
| A ticket or a short description | Draft the checks and ask for one approval of the whole list |
| Design questions still open | Those are the owner's: offer `plan-and-agree` first. If they'd rather go straight to building, ask the questions here |
| A rebuild or port | The old version is the reference: a check compares the two, doing the same thing |

Otherwise, write the checks file as [checks-and-report.md](checks-and-report.md) describes: what makes a good
check, the finish levels, and the stand-ins to flag.

**The owner's away?** Settle a gap yourself and mark it `assumed`. The exception is a consequential
design question: one where the other answer would give the player a noticeably different game, or
mean building the thing again. Unless they told you to decide, build what doesn't depend on it, and
put the question first in the report.

**Settle who merges now, not at the end.** It's the project's preference: agents may when
`.agents/merge-policy.json` says so, and otherwise the owner does. If the owner asked this run to merge,
read [merge.md](merge.md) before you build.

**Commit the checks file before the first line of the build.** That commit is the agreement. You can
add a check later, marked `added`; only the owner changes, removes or waives one. If a check turns out
to be wrong or impossible, ask. If they're away, leave it, report its real result, and say what you'd
change.

*Done when* every requirement, decision and thing that must stay the same in the request has a check
or is listed as out of scope, the [dev mode](dev-mode.md) has one if this feature needs it, the owner has approved the list (or it's marked assumed), and it's
committed on the work's branch.

## 2. Build

Run the project's full test suite before you change anything, and keep the output: it's what tells an
old failure from a new one.

If the spec has facts to find out first, settle those before building. When one turns out not to be so,
ask before going on with whatever depends on it; with the owner away, build the rest.

Follow the project's own rules (`AGENTS.md`), pillars, style guide and the owner's rulings, and the
`design-ui` skill for anything the player sees. Being asked for the build covers its branch, commits and
pull request.

- **One run is one branch and one pull request**, a whole epic included, with a commit or more per
  feature so one can be undone alone. Split it only if the owner asks.
- **At a play stop** (a point where the plan has the owner play before the rest is built), stop and tell
  them how to play the branch and where the dev mode takes them. Take in what they tuned, and carry on in
  the same branch; the review waits for the end.
- **Give them a way straight to what you built,** and the numbers they'll want to try, as
  [dev-mode.md](dev-mode.md) says. Before you start, take in anything they tuned since the last build.
- **Write down each decision you make for the owner** as you make it: anything the player would
  notice that the request didn't settle.
- **Stuck on a check** after three real attempts that got no closer: stop spending on it, record what
  you tried, and go on with the rest.

- **Correct what this made untrue** in the project's documents: change or delete the sentence, and don't add a
  second one beside it. Only what this work touched; `clean-up-docs` does a full sweep.

*Done when* everything asked for is built to the finish level, or you're stuck on what's left, and no document
says otherwise.

## 3. Gather the evidence

Bring the branch up to date with `main` first. Then run each check on the **final version** and save
the raw result (test output, capture, measurement, playthrough log) where the owner and a reviewer
can open it, with the commit it came from.

- **Check it the way the player meets it:** the busiest real moment, in motion, through the real input. The dev
  mode gets you there faster; its page says what evidence from it can't prove.
- **Show that the riskiest checks can fail.** For up to three where a false pass would hurt most,
  break the feature on purpose, see the check fail, and restore it.
- **A later change to the game makes earlier evidence stale.** Run again whatever it could have
  touched.

Draft the results and the report ([checks-and-report.md](checks-and-report.md)) in a file **outside
the repository**. Until the review, they're only your claims.

*Done when* every check has a drafted status with evidence someone else can open.

## 4. Have it judged

Ask a model from **a vendor other than yours**, with the prompts in [review.md](review.md). That file
also says how to run it and what to do when no such model is available.

1. **First pass.** It judges each check and the promise from the game itself, then reads your draft and
   lists false claims. It also names cases it wants tried, and problems outside the checks.
2. **Fix what it found,** or decline a finding with the reason. Run its cases.
3. **Second pass,** unless the first one approved and every case it asked for gave the right result.

Then stop. Where the reviewer still disagrees, the status is `Unknown`, with both views in a line. A
requirement it finds missing this late goes in the report under *Not proven*, not in the checks file.
Anything you commit after the last pass hasn't been judged: name it in the report, and the checks it
touches are `Unknown`.

*Done when* every check carries the reviewer's verdict on the commit you're handing over, or says why
it has none.

## 5. Hand it over

Open the pull request with the report as its description, and post the results table and the review,
word for word, as comments. Move the features it completes to `In Review` (`track-issues`).

If the project lets agents merge, do it as [merge.md](merge.md) says. Otherwise the owner merges.

## The short path: a bug fix or a small change with no spec

1. Read the issue and its comments, if there is one. Before building, tell the owner in one or two
   lines how you'll know it works. Ask only if the request leaves something open.
2. For a bug, see that check fail first.
3. Build it, keep the dev mode working where it touches this, correct any document it makes untrue, and run the check and the project's tests on
   the final version.
4. Open the pull request with the check as you first said it, its result, and anything you decided,
   changed or couldn't show. Move the issue to `In Review`.

You're the judge here, so say so. Take the full path when the change touches players' saves or money,
could break things well beyond what it touches, or is something the owner called risky.
