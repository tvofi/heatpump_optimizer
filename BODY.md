R11-RECUT-prepr-receipt, Carry 0, built here: C1 and C2 of `dev/audit/rca/R10-RCA-OPEN-PREPR-SLOW.md` section 6 (body items 41176b97, 300fa7f0), moved from R11-CLOSEOUT-CLEANUP carry 5. `tools/audit/seat/body_push.sh` `prepr_trailer` now takes the receipt from this checkout's `hpo-prepr-receipt`, else from the parent body tip's one `Prepr:` trailer, and writes it when its sha is an ancestor of the code head (equal included) and its tree is that sha's tree (C1); otherwise the body commit carries `Prepr-absent: local=<why> parent=<why>` naming the failed condition: `no-file`, `no-parent`, `no-trailer`, `malformed`, `not-ancestor:<sha12>` or `tree-mismatch:<sha12>` (C2). The condition is one function, `receipt_fault`, applied to both candidates. `app_push.sh`'s `reuse_verdict` is unchanged and still re-proves the receipt from git objects, so a receipt carried past a non-merge commit is written and still runs the full prepr. `dev/audit/rca/open_prepr_receipts.py` splits its `never` rows by the tip's `Prepr-absent:` reason (`unrecorded` where none). `tools/pr/prepr.sh`'s four receipt arms read the new outputs.

Alternatives: changing `reuse_verdict` to accept a non-merge descendant was not taken, because the tree test is what makes the reuse sound; recording the reason only in the push's stdout (no trailer) was not taken, because `open_prepr_receipts.py` reads git alone and stdout is lost.

## Head

1a41416be4264a3c459dddd094c4c9fb196a09fd, measured over origin/main 5b5d86ff383a44e8cb40b7a95c56aad619d40c66 at 2026-12-02T22:10Z. The code figures below were taken at its parent 2bfaf2380b, whose code tree it keeps; 1a41416be4 adds only `tools/ci/selftest_closures.json`'s `tools/pr/app_push.sh` entry. `git merge-tree --write-tree origin/main HEAD` reports no conflict.

## Mutation proof

- `tools/audit/seat/body_push.sh --self-test` drives two in-tree mutants from copies: `mut:parent` (the parent-tip arm's `printf 'Prepr: ...'; return 0` replaced by `:`) and `mut:ancestor` (`merge-base --is-ancestor` replaced by sha equality). Both KILLED: the lines `MUTANT mut:parent ... no Prepr, so the C1 arm would fail` and `MUTANT mut:ancestor ... no Prepr at the merge, so the C1 arm would fail` read `ok`, meaning the C1 arm fails under each.
- Whole-fix deletion: origin/main's `prepr_trailer` substituted for the head's in a copy of the head's `body_push.sh`, then that copy's `--self-test` run: `61 checks, 11 failed`. Failing checks: `C2 no-file ...`, `... and the line names it`, `C1: a second clone with no receipt, at a clean merge of main past it, keeps the parent tip's Prepr`, `... and app_push.sh's reuse_verdict reuses it`, `(null) a non-merge commit past the receipt keeps the trailer`, `... and reuse_verdict refuses it at the tree test`, `C2 not-ancestor`, `C2 tree-mismatch`, `C2 malformed`, `C2 no-trailer`, `(null) a parent receipt on a non-ancestor writes no Prepr, and names it`. Restored (the copy deleted, `git status --short` empty).
- `open_prepr_receipts.py --self-test` carries its own parse mutant (killed); the new `neverwhy` and `unrecorded` checks pass at the head.

## Null control

- A valid receipt at the code head writes `Prepr:` and no `Prepr-absent:` (`(null) a valid receipt at the code head writes Prepr and no Prepr-absent`, ok).
- A non-merge commit past the receipt keeps the trailer but `reuse_verdict` returns 1 at the tree test (`is not the clean merge of code`), so no reuse is granted (ok).
- A parent receipt on a non-ancestor writes no `Prepr:` and names `parent=not-ancestor:<sha12>` (ok).
- In `open_prepr_receipts.py`, a `never` tip without a `Prepr-absent:` line reads `unrecorded` (ok).

## Figures

- `bash tools/audit/seat/body_push.sh --self-test`: 61 checks, 0 failed (head).
- `python3 dev/audit/rca/open_prepr_receipts.py --self-test`: PASS, 0 failed (head).
- `bash tools/pr/prepr.sh --self-test`: 576 passed, 0 failed (predecessor seat at this head, same code tree; not re-taken).
- Reach, `python3 dev/audit/rca/open_prepr_receipts.py tips --since 2026-11-15 --until 2026-12-03` over all fetched `handoff-body/*` refs: tips=319, code=283, trailer=72, no_trailer=211; split same=1 merge-only=3 non-merge=29 not-ancestor=0 never=178; tree_equal=0 of 32; never_by unrecorded=178. Origin/main's copy of the script over the same window prints the same first three lines (null control: the split is additive). Reading: C1 would have written a carried trailer on the 32 ancestor rows, none of which `reuse_verdict`'s tree test would have reused in this window, so C1's measured time saving here is 0; C2's reach is the 178 `never` rows, all `unrecorded` today because no body was pushed with C2. Neither arm is answered by main: `git grep -c 'Prepr-absent\|receipt_fault' origin/main -- tools` prints nothing.
- Scope: `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)`: `MODE: SCOPED -- 1 script(s) run, 36 scoped out`; `PYTHONPATH=tests/hastub python3 tests/doc_claims.py`: ALL 449 checks PASSED.
- `python3 tests/structure.py`: STRUCTURE RATCHET PASSED.
- `PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh <body>` at 2bfaf2380b (3931 s): step `ci predict` predicted 2 reds on `governance / instrument-self-tests`, both `UNDER-SCOPED step body-patch`: `files misses ['tools/pr/app_push.sh']` (this diff: body_push.sh's self-test now evals app_push.sh's `reuse_verdict`) and `dirs misses ['tests/hastub']` (printed with `the merge base draws it too, main's to absorb`). Repaired by `python3 tools/ci/selftest_scope.py record --step body-patch` (`recorded 1 step(s) ... 0 failed`), which added `tools/pr/app_push.sh` only. After it, `python3 tools/pr/ci_predict.py --base origin/main --only under-scoped` and `--only selftest-scope` each print `CI PREDICT: no closures, fast, governance or instrument red predicted`.
- `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh <body>` at 1a41416be4 (the delta since the full run is one data file): rc=0, `ci predict` ok on the head merged with origin/main 5b5d86ff38.
- `python3 tools/audit/archscore/score.py --diff $(git merge-base origin/main HEAD)`: `Architecture score: dS +0.0000 NULL`.

## Red checks

- `tools/pr/prepr.sh` step "machinery ratchet", arm `target nonproduction_merges`: refuses this head because main's first-parent merge count past anchor b3831ff64eca is beyond the declining target in `dev/governance/config/machinery_target_budgets.json`; the count is `git rev-list --first-parent --merges b3831ff64eca..origin/main`, main's history alone, so the refusal is inherited and not this diff's. PR #4012's re-anchor clears it. No cheaper detector is owed: the refusal is not a defect of this branch.

## Forward-carry

none

## Friction

none
