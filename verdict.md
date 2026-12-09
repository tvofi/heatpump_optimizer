Fix review: merge dced98352bf01cf0ae449747d47db879793e878b

bus-nonce: a5201004d5f1c00d89f1c271d6abf469

Round: this is a later round over the reviewed head 3c3ff5fed7b9f2106c5b184086b6b92e69a98395, which got `Fix review: merge`. The scope is the delta (fix-review.md step 12). The delta is two commits: 13e7731147, a merge of origin/main d6da72aa8c, and dced98352b, which re-records `module_excess_loc` 21481 -> 21479 in `tests/structure_budgets.json`.

## Evidence

- RESULT carry (ev/review_carry.txt): `review_carry.py 3c3ff5fed dced98352` prints `FRESH-REVIEW`, rc 1, because `tests/structure_budgets.json` at the head is not the driver's merge output. The re-record commit dced98352 is what moves it.
- RESULT merge resolution (ev/merge_resolution.txt): `git merge-tree --write-tree 3c3ff5fed d6da72aa8c` gives tree d4dba5dfcb, which is the tree of 13e7731147 exactly (`git diff` is empty). So the merge has no hand resolution. The ledger driver resolved `structure_budgets.json` and `closures.json`.
- RESULT re-record (step 14) (ev/structure_head.txt, ev/structure_main_d6da72aa.txt): at the head, `tests/structure.py` prints `ok module_excess_loc 21479 <= 21479` and `STRUCTURE RATCHET PASSED`. At main d6da72aa8c it prints `RESULT module_excess_loc=21481`. The 21479 is measured by an unchanged instrument on code nobody hand-edited, since the merge is git's automatic one. The commit only lowers a cap and moves `recorded_at`, and its message gives the reason. This is a decrease, not a raise, so it owes no approval. I did not attribute the 2 lines to a module.
- RESULT widening (step 12): main's production delta touches arbiter_record.py (`writable` now bounds the night-register clock fields), store.py (whole-record `Domain`s for `pump_duty`/`dhw_legionella`), optimizer.py and the card. None of these is a file this PR changes (boost, coordinator, pump_arbiter, rooms, sensor, thermal_model). The one adjacent seam is pump_arbiter's restored record, which goes through `arbiter_record.writable`. As a check, I re-ran every script that kills the PR's mutants against the merged head (below). I widened no further.
- RESULT feature scripts at the head (ev/head_scripts.txt): features_model `ALL 92 ... PASSED`, features_inputs `ALL 49`, features_actuation `ALL 116`, guard_pins `ALL 568`, block_duty `ALL 249`.
- RESULT kernels (ev/kernels.txt): features_model under `cloud-setup.sh --kernels` prints `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`.
- RESULT mutation (ev/mutants_combined.txt): I ran `mutant_run.py --report-only --diff d6da72aa8c...HEAD --path custom_components` at the merged head. It draws 53 mutants (ev/mutants_list.txt, `--list`), the same count as the previous round. Its `--cmd` runs features_model, features_inputs, features_actuation, block_duty and guard_pins in sequence. The run printed no SURVIVED line and exited rc 0, so all 53 were killed. Null control (ev/mutants_null_control_true.txt): the same driver on rooms.py with `--cmd true` prints 17 SURVIVED lines, e.g. `rooms.py:105 RETURN_DEL`. A first attempt died with no output and was re-run. The cited log is that re-run.
- RESULT vacuous probe (round note) (ev/vacuous_probe.txt): `VACUOUS-PROBE: PASS -- 6 changed production file(s); rule A 0, B 0, C 0 (6 line revert(s), 0 hand-owed)`, base d6da72aa8c.
- RESULT merge with main (ev/merge_tree.txt): `git merge-tree --write-tree origin/main dced98352` exits rc 0, so there is no conflict.
- RESULT untouched files: across the three-dot diff from merge base d6da72aa8c, VERSION, manifest.json, RELEASE_NOTES.md and tests/golden/ are all unchanged.
- RESULT D12 matrix (owner order): the PR's production hunks are unchanged since dcc5d72ed (the previous verdict compared them), and this delta adds no production line of the branch's own. So the matrix rows the earlier rounds checked still stand.
- RESULT CI (ev/classify_poll.log): `merge_train.py classify dced98352bf01cf0ae449747d47db879793e878b --pr 4136` printed WAIT (pending: gate) until 14:40 UTC, then `GREEN dced98352bf01cf0ae449747d47db879793e878b pending: none red: none`, rc 0. The packet's digest showed `gate` failing at 13:16. The live REST check-runs list at this head now holds no failing `gate` run. The only failure left is `tests / nightly-status`.
- RESULT previous findings: the previous verdict had no blocking finding. Its three residuals are still unsettled by this PR and are carried below unchanged.
- Note: the packet's `head-ready` refusal is GraphQL being unreachable from this seat (HTTP 403), not a check state. Over REST, the PR's live head is dced98352. `tests / nightly-status` is red, but it is not in `owed-reds`, so it is neither answered nor a block.

## Findings

- Residual (D12, from the body's forward-carry): `tools/audit/enumerate.py d12-cells` lists no level for the room-list axis. Carry: dismissed: pending orchestrator routing, no live group owns d12 levels
- Residual (D12, from the body's forward-carry): on a two-zone, no-indoor install, `_async_learn_lower_floor_loss` replays from the plan stand-in. This has not been measured. Carry: dismissed: measure first before carrying as finding
- Residual (D12, from the body's forward-carry): `sysid.arm_refusal` has no indoor gate, so a no-indoor install can arm an experiment that then holds. This needs an owner product decision. Carry: dismissed: pending owner decision, no finding names it

## Friction

- review_packet's head-ready stage reads through GraphQL, which a cloud seat cannot reach (HTTP 403). The frugal inline-op guard also counts plain waits as search operations.
