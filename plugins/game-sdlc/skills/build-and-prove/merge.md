# Merging it yourself

The project's preference is `.agents/merge-policy.json`: agents may merge when it has
`"agent_merges_to_main": true`. The project's merge guard reads it too, and refuses a
merge that it or CI doesn't allow; the review is yours to check. When the owner asked this run
to merge and it doesn't say that:

- **There's no such file:** their request settles it. Add `{"agent_merges_to_main": true}` on the
  work's branch before the review, and say in the report that it now holds for later runs too, and
  that `false` undoes it.
- **It says `false`:** that was an earlier no. Ask once, before building. If they're away, leave the pull
  request open.

**Merge only what's `delivered`.** Anything less stays open for the owner, with the report saying what's
missing. Nothing else is waiting on it, so there's no reason to rule on it in their place.

1. **Post each pass of the review as its own comment,** word for word, ending with the marker for the
   commit that pass judged. The merge guard of an older project reads it, and it shows anyone what was judged:

   ```text
   <!-- game-sdlc-review: approve sha=<full commit sha> -->
   ```

   (or `request-changes`). Write only the verdict the reviewer gave.
2. **Check that all of this is true:**
   - the reviewer's last verdict is `approve`, for the pull request's current head commit;
   - CI passed on that commit;
   - the exported build starts and runs without errors;
   - there are no conflicts with `main`, and the plan doesn't ask for the owner's playtest first.
3. **Tag `main`** as `pre-merge/<slug>-<yyyymmdd>` and push the tag, so the merge can be undone.
4. **Merge** the commit that was judged, and only that one, never with `--admin`:
   `gh pr merge <n> --merge --delete-branch --match-head-commit <sha>`. If the guard refuses, fix what it
   names or leave the pull request open. Going around it isn't an option.
5. **Pull `main` and run the full test suite.** If something new fails, open a pull request that reverts
   the merge (the one time a run has two), leave it for the owner, and put it first in the report.

A project's `AGENTS.md` may name an older skill's merge checklist. These steps meet it.

The merge is provisional until the owner has played it. So the pull request says `Ref` for its issues, not `Closes`,
which would mark them Done. They stay `In Review`, and the report says it's merged, with the tag.
