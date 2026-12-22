# The review

Models from one vendor tend to share blind spots, so the judge comes from another.

## Run it

1. Commit the game and any evidence that belongs in the repository. Your drafted results and report
   stay outside it, where the reviewer meets them only at step 4 of the prompt.
2. Fill in the prompt and save it outside the repository too.
3. Run it:
   - **You're a Claude model:** use the Codex runner in this skill's folder. It takes minutes, so run it
     in the background.

     ```bash
     python <this skill>/scripts/codex_review.py --repo <checkout> --prompt-file <prompt> --out <review file>
     ```

     Exit 0: there's a verdict, whatever `FAILED` lines came before it. Exit 2 with `NO ROUTE`, or
     exit 3: Codex can't be reached or didn't finish, and every way was tried. Exit 2 with a usage
     error: the command is wrong, so fix it.
   - **You're another vendor's model, or Codex can't be reached:** use any other vendor's agent
     installed here that can read the repository, in its read-only mode.
   - **None works:** start a fresh agent on a different model from yours, with the same prompt.
   - **You can't start one either:** hand over without a review. Every check you'd call `Proven` is
     `Unknown`, "not judged by a reviewer".

   The report's `Reviewed by` line names which of these ran and why.

Check a finding against the game before you act on it.

## First pass

```text
You are the independent judge of a finished piece of work. You didn't build it. READ-ONLY: don't edit
files. Repository: <checkout>, at commit <sha>. The change: git diff <base>...<sha>
What was asked: <path to the plan or spec, or the request's own words, and the owner's later rulings>
Promise to the player: <promise>
Finish level: <level> — <its meaning>
Raw evidence (test output, captures, measurements): <paths>

The agreed checks, committed at <agreement commit> in <checks file>:
<number. check — how it's judged — what it leaves out>
Checks the owner waived: <number, their words and where they said them, or none>

Work through the steps in order, and write down each step's answer before you start the next.

1. Judge every check from the code, the content and the raw evidence. Commit messages, pull request
   text and documents that say it's done are claims, not evidence. For each check, one line:
   CHECK <n>: MET | NOT MET | CAN'T TELL | OWNER PLAYS — <file:line or evidence, and the reason>
   Ask of each: would this evidence look the same if the feature were broken? If so, it's CAN'T TELL.
   OWNER PLAYS is for something built and ready that only a person can judge. For a waived check,
   write WAIVED if the owner's words really waive it; otherwise judge it.
   Then one line for the whole, however the checks went:
   PROMISE: KEPT | NOT KEPT | CAN'T TELL | OWNER PLAYS — <the reason>
2. Compare the request with the checks. List anything asked for that no check covers, any check that's
   weaker than what was asked, and any that changed since the agreement commit.
3. Name up to five cases you'd try that the evidence doesn't show, most likely to fail first. For each:
   the steps, and the result the request calls for.
4. Only now open <drafted results and report>. List every claim in it that the repository or the
   evidence contradicts or doesn't back up, and anything important it leaves out.
5. List serious problems outside the checks that a player would hit: file:line and how it happens.
   No style notes.

End with exactly one line: "VERDICT: approve" if every check is MET, WAIVED or OWNER PLAYS, the promise
is KEPT or OWNER PLAYS, step 2 found nothing asked for that no check covers, however small, and steps 2,
4 and 5 found nothing else serious; otherwise "VERDICT: request-changes".
```

A requirement this pass finds in step 2 that was really asked for becomes a new check, marked `added`.

## Second pass

A new session remembers nothing, so send the whole first prompt again with the new commit, the updated
evidence and draft, and any added checks. Put this above step 1, in place of the line "Work through
the steps in order…":

```text
This is the second and last pass. Your first review: <path>
What changed since: git diff <first pass sha>...<sha>
What was done about each finding: <finding → fix, or the reason for declining it>
Results of the cases you asked for: <paths>

In step 1, judge again every check that wasn't MET or OWNER PLAYS, every added check, every check the
changes or the cases' results could have affected, and the promise. For the rest, repeat your earlier
verdict and add "(unchanged)". Skip step 3: say instead whether each fix works, whether each finding was
fairly declined, and whether each case gave the right result; a wrong result is NOT MET for the check
it belongs to. In step 4, check the whole draft again.
```
