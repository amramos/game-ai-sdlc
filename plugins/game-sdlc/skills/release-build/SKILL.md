---
name: release-build
description: Put a build of the game where people can play it — itch.io, and Steam for a game that's there. Upload a test build of any branch to the playtest page, or release a version — check main, agree the version with the owner, tag it, watch the upload and recover when one fails. Also sets up the store page's upload the first time. Use when the user asks to release, publish, ship or upload the game, to make a build for friends or testers, or to cut a version. Also when a project's documents name the release skill, which this replaces.
argument-hint: "test | release, and optionally a branch, a version or steam"
---

# Release a build

Players get what you upload, and an upload is hard to take back. So **the owner says yes to the version and the
commit before a release,** unless they already named both. A test build needs only their request, as long as it goes
to a page of its own.

**If the project has its own release skill, follow that one:** it knows this game. Otherwise read its release workflow
(`.github/workflows/`) first, because an older project's may start differently from what's below.

**Steam?** Follow [steam.md](steam.md). It uses steps 1 to 3 of *A release* below, but not the `v*` tag: pushing
that publishes on itch.io, so do it only when the owner asked for itch.io too.

## The first time

CI builds the game and uploads it to itch.io. Check what's there with `gh variable list` and `gh secret list` (it
shows names, never values), and ask only for what's missing.

**The owner,** in one message with links:

1. creates the game's page on itch.io, which can stay a draft, and a second one for test builds, set to *Restricted*,
   and sends you both addresses;
2. creates an API key (itch.io → Settings → API keys), runs `gh secret set BUTLER_API_KEY` in the project's folder and
   pastes it there. You never see or handle the key.

**You** set the repository variables `ITCH_USER`, `ITCH_GAME` (the public page's name) and `ITCH_PLAYTEST_GAME` (the
restricted one's) with `gh variable set <name> --body <value>`.

**The two pages have to be different.** On one shared page, a test build replaces what players download. The workflow
refuses that, but an older project's may not. So if a project has one page for both, stop before a test build, say so,
and ask for a second page.

## A test build

```bash
gh workflow run release.yml --ref <branch>
```

Asking for the build covers pushing that branch first. The build's version names its commit, such as `0.3.0+4f2a91c`:
go by the commit, since a release doesn't change the number in the project. Watch it as in step 5 below, then give the
owner the page's link and two lines for testers: what to try, and what isn't finished.

## A release

1. **What would ship.** `git fetch origin --tags`, then the commits on `origin/main` since the newest `v*` tag. None?
   Say so and stop.
2. **Is it healthy?** CI passed on the tip of `origin/main`; if it's still running, wait for it. Ask whether the owner
   has played this commit as a test build, and offer one if not: some problems only show in an exported build.
3. **Agree the version.** `0.3.0` → `0.3.1` for fixes, `0.4.0` for new content. Show the version, the commit and a few
   lines on what's new, written for players. Wait for the yes. If the project keeps a `CHANGELOG.md`, that yes covers a
   pull request with those lines too. Once it's merged and CI has passed on it, that merge is the commit to release, if
   those lines are all it adds to what they approved. If anything else came in, show them the new list and ask again.
4. **Tag that commit by its full id,** never your own branch, which may be somewhere else. What reached `main` after it
   waits for the next release.

   ```bash
   git tag -a v0.4.0 <commit> -m "<game> 0.4.0"
   git push origin v0.4.0
   ```
5. **Watch the right run.** The newest one may be older, or a test build of the same commit. Take the one whose
   `headSha` is your commit (it can take a moment to appear):

   ```bash
   gh run list --workflow release.yml --event push --json databaseId,headSha,status
   ```

   For a test build, the event is `workflow_dispatch`. Then wait with `gh run watch <id> --exit-status` in the background,
   and read each platform's upload and version from `gh run view <id> --log`.
6. **Tell the owner** what went up for each platform, what didn't, and what the tag doesn't change: whether the page is
   public, its price and its text are set on itch.io. An unsigned Mac build opens the first time through *System Settings →
   Privacy & Security → Open Anyway*.

The workflow refuses a build that has the dev mode in it, and one that doesn't start. If this project's workflow
doesn't check those, export and check them yourself before you tag.

Then move the issues only if the owner says they're done (`track-issues`).

## When a release fails

- **The cause is outside the game** (the network, a missing key), even if some platforms were uploaded: run it again
  with `gh run rerun <id> --failed`, after checking that it's this release's run and that no newer version is out. A
  new key is the owner's to add.
- **The workflow refused the tag's name:** you may delete the tag you just pushed, here and on GitHub, because nothing
  was uploaded from it. A different version needs the owner's yes.
- **The tag already exists:** it's an earlier release's, so never move or delete it. Propose the next version.
- **The game has to change:** leave the tag alone. Fix it through a pull request, and release the next
  version.
