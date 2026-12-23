Fix review: merge 1cd150a9b167dc00f9f3209c9f2031834d5a283d

bus-nonce: a8aae047c10b6230bdb8e45ea80bb02b

Signing round for #4863, on the unsigned verdict at `probe/pre-4863-1cd150a9-local` (commit 3a34135a7589). That verdict names this same head, so the delta from its SHA to this head is empty: there was no further diff to review.

pending-ci: gate. `merge_train.py classify` read `WAIT ... pending: gate red: none`, rc 3 (ev/classify.txt), run with the tool as it stands on main ed93672c0413. The newest CI run at this head, 51338178340, started by a body edit, was cancelled with its gate job. The gates of runs 51237153016, 51237155118, 51246926883 and 51280328168 are green. The gate has to be re-run, or superseded by a new head, before the merge. I started no run.

## Earlier account

Two signed rounds at this head (`probe/rev-4863-2bd15f75`, `probe/rev-4863-49bfac92`) found the diff clean and blocked only on the gate's state. The unsigned verdict returned merge with the gate pending. It confirmed the two-file diff, a clean merge with main, and `enumerate.py --briefs` on the merged tree; its `policy_lint.mjs` run on that tree was cut with no result.

## Checked here

- The PR head was read from the API at the start and after the checks: unmoved.
- The three-dot diff is `dev/governance/dimensions/D12.md` and the delivery row, and differs from the unsigned verdict's copy only in the length of the abbreviated blob ids. I read it: the six method steps, the borders with D4, D8 and D10, the null control and the perturbation remain.
- RESULT `git merge-tree --write-tree` against main ed93672c0413: exit 0.
- RESULT mutant, `d12-cells --pairs` to `d12-bogus --pairs` in the brief: `--briefs` refuses, rc 2 (ev/briefs_mutant.txt).
- RESULT null control, `--briefs`: the merge base prints `ok D12 d12-cells`, the merged tree `ok D12 d12-cells --pairs`, rc 0 each.
- RESULT `policy_lint.mjs` on the merged tree: 0 errors across 58 files, rc 0. This closes the gap the unsigned verdict left.
- RESULT universe: 236 levels, 27477 pairs, 6 surfaces, `NO-READ AXES: 0`.
- RESULT ledger reads on the merged tree: a pair row and a comments-only ledger are refused, rc 2, with the messages the body quotes (ev/ledger_reads.txt).
- Not run here: `tests/entities.py`, the gate, `prepr.sh`, the readers' self-tests. The token figures and the other ledger refusals are carried from the first signed round at this head.

## Findings

- Note: the brief's row format says `<source>` without its accepted values. `product_reads.py` takes only simulation, bundle, install-report or property-test, and refuses any other with a message about the row's shape (ev/ledger_reads.txt, the `src` row). Carry: dismissed: the refusal is immediate and the accepted values are the SOURCES constant of enumerate.py
- Note: the brief's bar for the ledger, `RESULT` with exit 0, is met by a ledger that examines nothing. Reproduced: a row citing a script that does not exist prints `examined=0`, rc 0. Carry: dismissed: the evaluation grades the printed examined count, not the exit code
- Note: `enumerate.py --briefs` and `policy_lint.mjs` do not notice a misspelt `product_reads.py generality --ledger` citation (first signed round's evidence, not repeated). Carry: dismissed: the command itself refuses an unknown term or flag when the seat runs it
- Note: the body's Red checks section omits some deferred or cancelled gate jobs. Carry: dismissed: paperwork only, and an edit starts another CI run

The diff is code-owned policy, so tvofi's approving review is still owed.
