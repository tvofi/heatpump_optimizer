Fix review: merge fdc41f499e95a240dd70630e33132edf82cb5fb6

bus-nonce: 36672b7bc6d4aa4585040d1d42daaadf
pending-ci: gate

## Scope

This is round 10 on #3907, a later round over the reviewed head `b976ba9c0f`. That head carries a `merge` verdict on `probe/rev-3907-2a6b54dd` (commit `125959bc49`). The packet's `## Review scope` reads `full` only because `verdict/3907` holds no verdict at `b976ba9c0f`: the probe verdict was never relayed. This round reviews the delta `git diff b976ba9c0f fdc41f499e` under fix-review.md step 12. `review_carry.py b976ba9c0f fdc41f499e` prints `FRESH-REVIEW`, because `fdc41f499e` is not the automatic merge of its parents (`ev/review_carry.txt`).

The delta has two branch commits:
- `f1c4ce4082` merges origin/main `c037279b0b` into `b976ba9c0f`. `git show --remerge-diff` shows no hand resolution, so it is the automatic merge.
- `fdc41f499e` merges origin/main `bd1bb6e791`. Its only hand resolution is in `dev/audit/harnesses/r11_honest_starts_runs.py` (`ev/remerge_fdc41f49.diff`). Both sides had extended the mode list in the usage docstring and the `__main__` dispatch: this PR added `approach`, and main's #3995 added `scan` and `gap`. The resolution is their union. The ledger driver printed `resolved` for `tests/structure_budgets.json` and `tests/closures.json`.

Main's production side of the delta (#3930 inputs freshness, #3992 solver pins) touches `coordinator.py`, `inputs.py` and `plan_step.py` (`ev/delta_prod_files.txt`). I compared the functions each side changes, by AST span over the hunks (`ev/main_pr_overlap.txt`):
- `coordinator.py`: no shared function. The PR changes `_file_lead_predictions`, `_fold_measured_cop`, `_interval_space_power`, `_record_accuracy`, `_solve_record` and `_whatif_solve`. Main changes the weather, forecast, PV and ECL110 readers, `_update_current_state` and imports.
- `inputs.py` and `plan_step.py`: neither is one of the PR's eight production files.

The one cross-seam read is `self._measured_power`, which feeds the PR's `draw_range.fold` and `MeasuredCop.judge_floor`. Its assignment, `reader.read_power_kw(CONF_POWER_ENTITY)`, is unchanged by the delta. Main moved only the reader's age clock, which is main's own reviewed behaviour, and the PR's fold already takes `None`. So the delta puts no reviewed code at a non-obvious risk, and the review does not widen past it.

## Prior findings

The verdict at `b976ba9c0f` left three notes:
- `stale-body`: still paperwork. The body's `## Head` now describes both new heads.
- `round-count`: still the orchestrator's call; this is round 10.
- `root-cause-unanswered` on `tests / closures` (the `ha_contract.py` `_release` no-copies collision): main repaired it in #3989 (`0a2e8ad7f8`, `_release_key`), and this head carries that repair.

## Mutation proof over the hand-resolved file

Each mutant drops one key from the resolved `__main__` dispatch and runs that mode at the head (`ev/dispatch_mutants.txt`):
- drop `approach`: rc 1, `KeyError: 'approach'`
- drop `scan`: rc 1, `KeyError: 'scan'`
- drop `gap`: rc 1, `KeyError: 'gap'`
- null, the unmutated head: `approach` rc 0 (`ev/approach-at-head.txt`), and `gap` rc 0.
- RESULT mutants=3 killed=3 survived=0 null=passed

## Evidence

- `ev/HEAD.txt` names the reviewed head `fdc41f499e95a240dd70630e33132edf82cb5fb6`. The PR head, re-read before writing, is the same SHA, and the body's `## Head` names it.
- The body re-keys two `## Unpinned sites` lines from `f1c4ce4082` to this head: `coordinator.py:5256` -> `5282` and `9747` -> `9767`. Each pair has identical text at the two SHAs (`ev/rekey-check.txt`).
- Merge with main: `git merge-tree --write-tree origin/main fdc41f499e` exits 0. origin/main is `32a9297869`, and the driver printed `LEDGER-MERGE: resolved tests/closures.json` (`ev/checks.txt`).
- Role contracts: `git diff $(merge-base)...origin/main -- dev/governance/roles/` is empty.
- `VERSION`, `manifest.json`, `RELEASE_NOTES.md` and both claim files have no three-dot diff (`ev/checks.txt`).
- Review packet (`ev/review-packet.md`):
  - `CARRY-AUDIT: 0 finding item(s)`
  - `FIGURES: 17 resolved, 7 not verified, 0 refused`
  - one refusal, `introduced-red: unreadable` on `governance / instrument-self-tests`, which was `in_progress` at render. Classify decides that check; see `## CI`.

## CI

- I ran `merge_train.py classify fdc41f499e --pr 3907` from 08:52 to 09:21 UTC. Every run printed `WAIT fdc41f499e95a240dd70630e33132edf82cb5fb6 pending: gate red: none`, exit 3 (`ev/classify_last.txt`). The review is complete, so this verdict returns with `pending-ci: gate`.
- Still running at 09:21 UTC: `tests / closures` and `tests / mutation-pins (1..12)` (`ev/check_runs.txt`).
- `governance / instrument-self-tests` has concluded `success`, so the packet's `introduced-red: unreadable` refusal is settled.
- Every other check is `success` or `skipped`, except `tests / mutation` (see `## Red checks`).

## Red checks

- `tests / mutation` (job 142513231421) is red: `MUTATION TABLE REFUSED -- 1346 unpinned site(s) against 1250 at the ratchet base 32a9297869, 96 of them added by this diff`. This is the killed-unpinned-mutant red that `mutation-autofix` repairs (ci-autofix.md). The body's `## Red checks` names it, with the same 96 added sites and with `ci_predict.py` as its cheaper detector. The delta writes no production line.

## Notes

- Note: round-count: this is round 10, and fix-review.md owes a re-cut from the fourth round. This round's delta is a main merge with one harness dispatch union. Carry: dismissed: the rounds are driven by main merges re-heading the PR, and the production diff has carried merge verdicts since 6a354d0ed5
