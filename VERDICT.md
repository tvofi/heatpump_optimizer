Fix review: blocked d5b7cd56dab2a1c4b98a49a8d5b0c75660da6479 test-red: tests/entities.py fails 5 checks at this head because tests/features.py, frozen on main, carries the new span "R11-OUTSIDE-HONEST-DHW-RUNS: hot-water charges committed on the planner's own store" and 106387 lines against the manifest's 104695; the section must move to its seam script

bus-nonce: 3b75941ec8dec99643e904cd94e4ac20

## Block

- `tests / fast (3.14, 1/4)` is red at d5b7cd56dab2a1c4b98a49a8d5b0c75660da6479, which turns `gate` red. `tests/entities.py` prints `5 of 2801 ENTITY CHECKS FAILED`, and all five are the features.py freeze checks (R11-OWNER-FEATURES-SPLIT, main's 62d50e9990 and 94d05d861c, both ancestors of this head). The head's `tests/features.py` holds the span `R11-OUTSIDE-HONEST-DHW-RUNS: hot-water charges committed on the planner's own store` (line 100760, spans 100760-102217), which `tests/features_frozen_budgets.json` does not list (252 listed, 253 live). The file is also 106387 lines, against the 104695 the manifest records.
- I re-ran this locally, in seconds: `dev/audit/harnesses/features_freeze.py`'s `tree_refusals` at d5b7cd56dab2a1c4b98a49a8d5b0c75660da6479 returns the same two refusals (`ev/freeze-rerun.txt`). The full CI log tail is in `ev/ci-fast-1of4-tail.txt`.
- This is a test-suite red, not paperwork. The fix: move the group's span into the dhw seam script, `tests/features_dhw.py` (`features_freeze.py --seam` names its home), so that `tests/features.py` falls back under the manifest's `lines`. Do not re-record the manifest: `budget-raise-gate` refuses a span appended and re-recorded in the same diff. The moved span's checks must still kill the mutant below.

## Evidence

- Round: this is a later round, the delta over the reviewed head `375a0057b65a828edfaf7ffa7484d137bcae28e4`, whose verdict on `verdict/3805` was `blocked ... test-gap` (the planner's hand-off of `dhw_charge_under_way` to `commit_charges` was unpinned). From that head, the branch's own delta is `af730f110e` and `eef5468f03`: `tests/features.py` only, 34 insertions, no production line. Everything else is merges of main (`ev/delta.txt`). By step 12 the delta does not widen the review.
- Prior finding resolved: I copied the new check verbatim (features.py 100990-101015, golden `everything_on`, engaged solve) into `ev/p_step0_check.py` and ran it on the head and on a mutant that replaces the hand-off in `dhw_planner.py:1200` (`initial_state.dhw_charge_under_way` changed to `False`; `ev/mutant-handoff.diff`). Results: head `RESULT check_2c_step0=PASS {False: 0.0, True: 2.416}`; mutant `RESULT check_2c_step0=FAIL {False: 0.0, True: 0.0}` (`ev/p_step0-clean.txt`, `ev/p_step0-mutant.txt`). The check kills the mutant, and 2.416 kW matches the cell the body quotes. Disclosure: this copy is the reviewer's own instrument. `case_select.py run --plan` cannot run the span alone (`NameError: SimpleNamespace` from the shared namespace; `ev/span-clean.txt`).
- Merge with main: `git merge-tree --write-tree origin/main d5b7cd56dab2a1c4b98a49a8d5b0c75660da6479` exits 0 (tree df4d8155db0e; `ev/merge-tree.txt`). The head is 30 commits behind main but merges cleanly, so main is not a block.
- CI: `merge_train.py classify d5b7cd56dab2a1c4b98a49a8d5b0c75660da6479 --pr 3805` returns `RED d5b7cd56dab2a1c4b98a49a8d5b0c75660da6479 pending: none red: gate` with rc=1 (`ev/classify1.txt`). `gate` reports `FAIL tests / fast (3.14, 1/4)` and `budget-raise-gate / budget-raise-gate: failure`.
- `budget-raise-gate`: `RAISE tests/structure_budgets.json: module_excess_loc: 21590 -> 21639`, then `REFUSED: tvofi's approval is on fbb4f4edd7d2, not this head d5b7cd56dab2`. The owner's approval went stale when the head moved, and it is the owner's to re-give. It is not a reviewer block.
- `VERSION`, `manifest.json` and `RELEASE_NOTES.md` are untouched in the three-dot diff.
- Steps 1-11 and 14-16 were not re-run over the whole group in this round. The delta carries no production line, so they stand on the earlier verdicts. The next round's delta must include the span's move into `tests/features_dhw.py`.

## Red checks

- Note: root-cause-detectable: `tests / fast (3.14)` / `gate`. The freeze refusal was reachable in seconds before the handoff, through `features_freeze.py`'s tree check (or `tests/entities.py` under the scoped gate) after the main merge that brought the freeze in. The body's `## Red checks` does not answer this red.
- `budget-raise-gate` is an approval the owner owes at this head, not a defect.

## Friction

- `review_packet.py render --pr 3805 --head <head>` exited 3 with UNAVAILABLE on `b2ce461c`, a hex string that is no commit in this clone (`ev/packet-refusal.txt`). `b2ce461c` appears in the PR body as a `## Forward-carry` item id. I did not trace which read in the packet took it as a SHA, so the cause is unverified and no defect is claimed. I reviewed without the packet and read the live checks directly. Carry: dismissed: cause unverified by this seat, recorded for the dispatcher's own packet render
