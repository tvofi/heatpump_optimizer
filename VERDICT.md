Fix review: merge be1f45c03adcc7104490835758ad46326783133a

bus-nonce: 57fdcf7447b531a78565933455869cc8

Evaluation review: approve be1f45c03adcc7104490835758ad46326783133a

Round 1 of this PR (R11-EVAL-REV7, evaluator revision 7). Full review, no `--reviewed-head`. Reviewed from a detached worktree at the head; evaluator terms (`evaluator.md`, "The reviewer") on top of the fix-review mechanics.

## Evidence

- Head: the PR head read through REST is be1f45c03adcc7104490835758ad46326783133a, the same as the dispatch head; the body's `## Head` names it. Merge base ec99a2d6cf. `git merge-tree --write-tree origin/main <head>` exits 0, so there is no conflict. `dev/governance/roles/` has not changed between the merge base and origin/main.
- Diff scope: `git diff --name-only <base>...<head>` touches 3 paths: dev/audit/yardstick/round10/OBJECTIVE.json, dev/audit/yardstick/round11/EVALUATION.json, dev/programme/delivery/4264.md. `git diff --quiet` over VERSION, the manifest, RELEASE_NOTES.md, dev/governance/decisions and dev/audit/config exits 0. Decision 0018, objective.json and every enumerator are untouched, and no code is added, so no card was built. The one `"ruling"` line in the diff is an unchanged context line of card E11-N-P744-SCOPE. That card's `paths_note` changed by a trailing comma only. No ruling was written (ev/controls.txt).
- Removes: the revision records no `remove` and no `change`. All 17 added object rows are `keep`, so no remove read is owed.
- Three keeps re-run at main cd983524fb (ev/keeps-rerun.txt):
  - `.github/workflows/main-cancel.yml`: `prelude.workset('code','')` gives the same 5 jobs, without main-cancel. The header says "the step always exits 0". `wc -l` is 47. The file is absent at v7.0.0. 0 window merges touched it. `is-ancestor 91f6e91bea v10.0.0` rc 1. Matches the row.
  - `dev/governance/dimensions/DX0.md`: `dimension_read.py --round 10` prints 0 DX0 rows. Its null control: the same command prints D0 to D6 rows, so it reads. `check_scopes.py` row `ok DX0 mode=cells seats=5 universe=1`. `wc -l` is 58. `is-ancestor e893cd3d1e v10.0.0` rc 1. Matches.
  - `tools/audit/seat/instruments/token_ledger.py.md`: the `instrument_cost.py` row is `token_ledger.py 340 0 0 0 0`, with `OBJECTS 143`. The self-test prints `18 passed, 0 failed`, rc 0. `is-ancestor 8f22a3b284 v10.0.0` rc 1. Matches.
- Attacks for 0018's false moves (ev/cards-attack.txt, ev/card-merged-and-built.txt). This revision adds no card, so each attack targets a card the revision moved or newly cites as a builder:
  - Layer 1, verdict false move ("keep everything; record every term NO-READ with no card"): every keep is NO-READ because its object landed after v10.0.0 (rc 1 on each one I re-ran). 0018 forbids a `remove` on a NO-READ. Re-pointing builders to cards would be the false move only if a card did not actually name the read. E11-N-INTAKE-BUILDER's proposal names all 6 of regret, operation, generality, unowned, escapes and coverage. E11-INJECTED names `injected` and E11-SCORECARD names `product_green`, both in the card's `term` field rather than its `proposal`, so the body's "proposal names that read" is loose for these two, but both cards name the term. Each cited `built` merge is on origin/main: 3704 33b1e089bc, 3665 54cb721164, 3644 d4968fe08b, 3906 8f22a3b284. regret_oracle.py, product_reads.py (`operation`, `generality`), round_metrics.py (`lead_time`, `product_green`) and token_ledger.py are all present at the head.
  - Layer 2, E11-N-P744-SCOPE `merged: 5854e4f69e` (`lead_time`, `closure_slip`): both 5854e4f69e (#3658) and 2c911234e1 (#3657) are on main's first-parent line. #3658 is later (row 527 against 540 from the tip). Its diff touches tools/audit/seat/round_metrics.py, which is in the card's `paths`. `closure_slip|unexamined` appears 0 times in the parent and 18 times at the merge. The `merged` value is earned.
  - Layer 3, `tokens_per_change`: its builder is the group R11-CLOSEOUT-CLEANUP, not a card. `roster_lib.carry_receivable` gives False on origin/main (stage `carries-open`) and True on 1c56193dac and on the current handoff/audit-r11-roster tip 99d5e3bf5d (stage `not-started`). That is exactly what the body's null control claims.
- check_scopes (ev/check_scopes.txt):
  - At base cd983524fb: `FAIL ... 31 gap(s)`, of which 17 are missing-verdict lines and 12 are builder lines, as the body says.
  - At the head: `2 gap(s)`. No missing-verdict line remains for any object.
  - The P744 line is gone because `merged` is now recorded.
  - Two lines remain: the `tokens_per_change` builder (the roster-branch dependency above) and the review sha.
  - Perturbation: deleting the added `toolchain.py.md` row makes check_scopes refuse it by name, giving 3 gaps (ev/controls.txt).
  - `check_scopes.py --self-test` passes.
- Review sha, brief item 3: it is not moved, and moving it to the graded main cannot clear the gap. check_scopes.py lines 391-403 require `objects` at the review sha to equal the record's, and main cd983524fb's EVALUATION.json lacks the 17 rows. The gap clears only when `review.sha` names a commit that holds these rows: this approve's head, written as the reviewer's field. The body's Friction item states this correctly.
- vacuous probe (round note): `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous-probe.txt). There is no production line, so step 1 draws no mutant. The record's null control stands in, and I re-ran it.
- Steps 4-6 and 16: no fixture and no claim file moved, and no custom_components/ or www/ path was touched, so the D12 matrix is not reached. No actuator write is involved.
- CI: `gate` id 150837986921 concluded failure at this head. Its log reads `FAIL run(s) [49036726121] at this head are still being judged; their gate decides`. This is the superseded duplicate run deferring to the other run, not a defect of the diff. `merge_train.py classify` was polled at 70 s intervals (ev/classify.log); its final line is quoted below.

## CI

- `merge_train.py classify be1f45c03adcc7104490835758ad46326783133a --pr 4264` gives `GREEN be1f45c03adcc7104490835758ad46326783133a pending: none red: none` (rc 0, 23:49:11 UTC). A later `gate` (id 150847258297) concluded success at this head. The early `gate` failure (150837986921) is the deferring duplicate described above, so no owed red is unanswered.

## Findings

- Note: record-account: `revision_7.changes["dev/audit/yardstick/round10/OBJECTIVE.json.terms.tokens_per_change.builder"]` reads "untouched: R11-PRE-TOKEN-LEDGER". The term at the head reads `"builder": "R11-CLOSEOUT-CLEANUP"` and also has a `built` key, so the revision's own account contradicts its diff (it predates the orchestrator's ruling that the body cites). It is not a block: no check or card reads the account, and the OBJECTIVE.json row, which check_scopes does read, is the one the body describes. Carry: dismissed: the OBJECTIVE.json row is the authoritative record and is correct; the stale account line has no reader, and the next evaluator revision that writes `changes` replaces it
- Note: review-sha-owed: check_scopes' review-sha gap clears only when `review.sha` names a commit that holds the 17 new rows, which this approve's head does; it cannot clear at the graded main as brief item 3 worded it (check_scopes.py:396-403). Carry: dismissed: the evaluation reviewer's own field, which the relay sets to this approved head
- Note: builder-roster-dependency: the `tokens_per_change` builder gap stays open on main until handoff/audit-r11-roster lands; R11-CLOSEOUT-CLEANUP is receivable there and not on main (verified). Carry: dismissed: the roster branch's merge, the orchestrator's, already named in the body's Friction
