Fix review: merge ab2570b5d14d0e76701ec6b04f3f8a1792284975

bus-nonce: 61c0b9c4523c1424b42de1af75240047

Second review, a delta from the merge verdict at 6d9c9e71511efcb65b234f193fb652fd23cd5af4 (`probe/pre-triage-friction-6d9c9e71`). Another reviewer wrote that verdict and ran its harness and mutants. I read it and re-ran none of its measurements; this one judges what changed since.

## What changed since the reviewed head

Two commits, and nothing of the branch's own:

- 6f7372af772f merges main at ed93672c0413. The merge has no conflict resolution: its combined diff is empty.
- ab2570b5d14d adds one line, the delivery row `dev/programme/delivery/4884.md`, and touches no other file.

How I compared the branch's own diff: I took `git diff <merge base with main> <head>` at each head (bases a8912b46825f and ed93672c0413), left out `dev/programme/delivery`, and compared every added and removed line. They are identical (`ev/compare.txt`).

## Live checks

- GitHub's check runs at this head: 67, of which 41 succeeded and 26 were skipped; none failed and none is pending. `gate`, `governance / policy-docs`, `tests / closures`, `tests / mutation` and `pr-contract / pr-contract` all succeeded (`ev/checks.txt`). This settles the earlier verdict's `pending-ci: gate`.
- The head merges cleanly with main as last fetched.

## Not run

- `review_carry.py` gave no answer on this machine, so this is a delta review and not a carried verdict.
- No test script, `policy_lint.mjs` or mutant was run here. GitHub's runs above stand for the suite.

## Notes

- Note: the body and the status record call P839 and P841 in flight; they have since merged as #4825. The record is dated and pinned to a8912b4682. Carry: dismissed: a snapshot at its own baseline
- Note: the P835 shadow watcher is recorded as absent and owed only in the new status file, while `RULINGS.md` lists it as built. Carry: #3656
- Note: the body's `## Red checks` still says CI has not run on this head; it has, and it is green. Carry: dismissed: the statement claims less than the record shows
- Note: `dev/governance/rules/ci-autofix.md` is policy, so the owner's approving review is owed at the merge. Carry: dismissed: the body states it
