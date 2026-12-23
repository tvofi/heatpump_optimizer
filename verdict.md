Fix review: merge 1cd150a9b167dc00f9f3209c9f2031834d5a283d

Confirmation of #4863. The head has not moved since the two earlier verdicts (`probe/rev-4863-2bd15f75`, `probe/rev-4863-49bfac92`). Both found the diff clean and blocked only on the state of the `gate` check. No finding on code, tests or harness is open.

pending-ci: gate. The newest CI run at this head, 51338178340, was started by a body edit and cancelled before its gate ran, so a red `gate` still stands beside the green ones of runs 51237153016, 51237155118, 51246926883 and 51280328168 (`ev/runs.txt`). That cancelled run refused nothing about the diff. It has to be re-run, or superseded by a new head, before the merge.

## Prior findings

- `enumerate.py --briefs` and `policy_lint.mjs` do not notice a misspelt `product_reads.py generality --ledger` citation. Carry: dismissed: the command itself refuses an unknown term or flag when the seat runs it
- The brief's bar for the ledger, `RESULT` with exit 0, is met by a ledger that examines nothing. Carry: dismissed: the evaluation grades the printed examined count, not the exit code
- The body's Red checks section omits some deferred or cancelled gate jobs. Carry: dismissed: paperwork only, and an edit starts another CI run

I agree with the three dismissals. None concerns a production, test or harness line.

## Evidence

- The three-dot diff, read whole again, is two files: `dev/governance/dimensions/D12.md` and the delivery row (`ev/diff.txt`). The six method steps, the ownership borders with D4, D8 and D10, the null control and the perturbation are all still there after the shortening; I found no dropped obligation.
- RESULT `git merge-tree --write-tree` against main ed93672c0413: exit 0. Main has moved under this pull request, so on that merged tree I ran `enumerate.py --briefs`: exit 0, `ok D12 d12-cells --pairs` (`ev/merged_briefs.txt`). The `product_reads.py` flags the brief cites, `--ledger`, `--repo` and `--pairs-out`, exist there.
- Carried from the earlier verdicts at this same head, not repeated: the mutant and null control of the `--pairs` citation, the ledger refusals, the token figures.
- Not run: `policy_lint.mjs` on the merged tree gave no result (cut at 110 s on a loaded machine); `tests/entities.py` and the gate were not started.
- The diff is code-owned policy, so tvofi's approving review is still owed.
