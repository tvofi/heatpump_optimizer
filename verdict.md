Fix review: blocked 26cd0864ffd28bbe6007d32a70a461eb86ce7c15 mutation-vacuous: vacuous_probe rule C lines store.py:589, :592, :593 LINE-REVERT unanswered in the body

bus-nonce: 0decacd53dd282447ff14354550f95ad

Round: 1 (first review of #4170).

## Block

The round note (R11-RCA-MUTATION-VACUOUS overlay) makes every rule A/B/C line `vacuous_probe.py` prints, if the body does not answer it, a mutation-vacuous block for a reviewer. At this head it prints `VACUOUS-PROBE: FAIL -- ... rule A 0, B 0, C 3`: `LINE-REVERT UNMEASURED` on `custom_components/heatpump_optimizer/store.py:589` (`written/silent/0` whole=), `:592` (night hour whole=) and `:593` (night minute whole=) (ev/vacuous_probe.txt). The body proves `:594 LINE_REVERT` and `:592`/`:593 CONST_SWAP` but gives no result for these three line reverts.

The block is about the body only. Run at this head, each of the three is killed, and no mutant survives (ev/probe.txt):
`PROOF custom_components/heatpump_optimizer/store.py:589 LINE_REVERT: killed by tests/finite_boundary.py, which the diff changed; green on the head and on an inert edit` (the same line for :592 and :593). Fix: add these three PROOF lines to `## Mutation proof` and re-run `vacuous_probe.py` against the edited body. No code change is owed, and the head does not move.

## Findings

- Residual: `night_before` holds the device's own reading (`pump_arbiter._observed`: `int(round(float(raw)))`, unbounded). Within a session, a register reading outside 0-23 or 0-59 is still held for the off restore. With this change, the same value is dropped when the record loads after a restart. store.py already declared that domain at the base, and a number entity ranged as a clock cannot hold such a value, so behaviour changes only for an out-of-clock reading that cannot be written back anyway. Carry: dismissed: unreachable on a clock-ranged register; the loader now matches the base's declared domain
- Note: body-stale: `## Head` names fea0bf0732 as the head. The head is 26cd0864ff, which is fea0bf0732 plus the bot's `ci: pin killed mutants` (2 ledger files). `mutant_run.py --pin-only fea0bf07 26cd0864` printed `PIN-ONLY: the reviewed diff did not move`. Carry: dismissed: paperwork, the fixer updates it with the block's body edit
- Note: body-figure: the D12 matrix says `git grep -n "\.whole\b" custom_components/` "returns only store.py's own declarations". At this head it returns nothing. The conclusion (no production reader of `.whole`) holds. Carry: dismissed: the conclusion holds, only the wording is off

## Evidence

- CI: `merge_train.py classify 26cd0864ffd28bbe6007d32a70a461eb86ce7c15 --pr 4170` printed `GREEN 26cd0864ffd28bbe6007d32a70a461eb86ce7c15 pending: none red: none`. The check-runs API at the head (ev/checks.txt) shows only `tests / nightly-status` red, and `merge_train.py owed-reds` does not list it, so it is not owed.
- Merge: `git merge-tree --write-tree origin/main 26cd0864ffd28bbe6007d32a70a461eb86ce7c15` exited 0, so it merges cleanly.
- Roles: `git diff merge-base...origin/main -- dev/governance/roles/` is empty.
- Mutation proof: the six targeted probes are all PROOF, killed by tests/finite_boundary.py: store.py:589, :592, :593, :594 LINE_REVERT; arbiter_record.py:231 CMP_BOUND; :230 CONST_SWAP (ev/probe.txt).
- Fix revert: `writable`'s night branch reverted to the base line makes tests/finite_boundary.py fail `2 of 128 FINITE BOUNDARY CHECKS FAILED`, `RESULT domain_refused=8`, rc=1. Both the domain sweep and `_duty_night_bounds_check` fail (ev/revert_writable.txt). The pinned test fails with the fix reverted.
- Kernels: `cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/finite_boundary.py` printed `ran SkylakeX Haswell Sandybridge Nehalem; red on none`, with `ALL 128 FINITE BOUNDARY CHECKS PASSED` on each (ev/kernels_head.txt).
- Figures re-derived at the base 0dca3ae40a and the head (ev/base_fb.txt, ev/kernels_head.txt). All match the body:
  - domain_cell_spent 82 to 80
  - domain_whole_fields 82 to 91
  - domain_cell_fields 204 to 202
  - domain_fields 1444 to 1458
  - domain_probes 1106 to 1120
  - class_mutants 6103 to 6249
  - class_seams 0 and 0
  - domain_refused 0 and 0
  - checks 127 to 128
- Metric: the `_A6_CELL_SPENT` fall of 2 is earned by the `whole=` declarations. Reverting the declaration lines is killed (PROOF above).
- VERSION, manifest, RELEASE_NOTES.md and both claim files are untouched. No golden moved.
- D12: the matrix rows checked against the code. The night-register writes are bounded by `quiet_windows.wall_clock` (minutes mod 1440). `writable`'s only callers are `load_record` and `_restored_slots`, so the "unreached" rows are unreached. No D12 row is reachable and untested.
- Not re-derived: prepr's diff-mutants line and archscore `dS +0.0000` (CI's `arch-score` is green at the head).
