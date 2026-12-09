Fix review: merge 3c3ff5fed7b9f2106c5b184086b6b92e69a98395

bus-nonce: a71311cf46b5674a2816482c5053717b

Round: this is a later round over the reviewed head dcc5d72edec75e386fbea2da0fe761e32d1daa58, which got `Fix review: merge`. The scope is the delta (fix-review.md step 12). The delta from dcc5d72ed to 3c3ff5fed is four merge commits (368a3176d, a6adeec03, 5fa41a38d, 3c3ff5fed), all of them merges of origin/main. The branch adds no commit of its own.

## Evidence

- RESULT carry (ev/review_carry.txt): `review_carry.py dcc5d72ed 3c3ff5fed` prints `FRESH-REVIEW`, rc 1, `why: a6adeec03658a744e73d4c93282f208db0e10cca is not the automatic merge of its parents`. So this round reviews that merge's resolution.
- RESULT merge resolution (ev/a6adeec_resolution.diff): this is git's automatic merge of a6adeec's parents (368a3176d and 2d1d24a48), auto tree e429c54b4e, diffed against a6adeec. The one hand-resolved conflict is in `tests/features_model.py`. The resolution only deletes the `<<<<<<<`/`=======`/`>>>>>>>` markers, which keeps both sides whole: the branch's `R11-D12-no-indoor-learners` section and main's mixing-valve/hybrid section. No line of either side is dropped, and nothing under `custom_components/` is hand-resolved. `structure_budgets.json` and `closures.json` were merged by the ledger driver: class_excess_loc 16929, module_excess_loc 21481, and the closures merged as sets.
- RESULT own diff unchanged: I compared the PR's three-dot patch at dcc5d72ed (base 004cfc9296) with the one at 3c3ff5fed (base 0f62c9d2cc), ignoring index lines and hunk headers. Both touch the same 42 files, with 1142 insertions and 135 deletions. The only differences are a sibling harness name in closures-list context, one hunk-context line in tests/features_model.py, and the budget figures, which still decrease by the same deltas: class_excess_loc 16930->16929, max_class_loc 7589->7588, module_excess_loc 21483->21481. The production hunks (boost, coordinator, pump_arbiter, rooms, sensor, thermal_model) are identical.
- RESULT widening (step 12): the production delta is main's own: coordinator.py, thermal_model.py, dhw_planner.py, optimizer.py, services.py, valve_store.py and the card, from the v10.2.4 stamp's hybrid-source/DHW/card fixes. coordinator.py and thermal_model.py overlap the PR's files. The risk is that main's change interacts in a way that is not obvious with the learner gate (`learner_room_unread` call sites, `rooms.advance` on the fabric close). I re-ran the full set of checks that kill the PR's mutants against the merged code (below), and they hold. I widened no further.
- RESULT CI (ev/classify.txt): `merge_train.py classify 3c3ff5fed7b9f2106c5b184086b6b92e69a98395 --pr 4136` prints `GREEN 3c3ff5fed7b9f2106c5b184086b6b92e69a98395 pending: none red: none`, rc 0. The packet's `head-ready` refusal is GraphQL being unreachable from this seat (HTTP 403), not a check state. Over REST, the PR's live head is 3c3ff5fed. The packet digest shows `tests / nightly-status` failing, but that context is not in `owed-reds`, so it is neither answered nor a block.
- RESULT merge with main (ev/merge_tree.txt): `git merge-tree --write-tree origin/main 3c3ff5fed` exits rc 0 (origin/main 11409a606b), so there is no conflict.
- RESULT untouched files: across the three-dot diff at this head, VERSION, manifest.json, RELEASE_NOTES.md and tests/golden/ are all unchanged.
- RESULT feature scripts at the head (ev/head_scripts.txt): features_model `ALL 92 ... PASSED` (82 at dcc5d72ed; the extra 10 are main's merged section), features_inputs `ALL 49`, features_actuation `ALL 116`, guard_pins `ALL 506`, block_duty `ALL 249`, all PASSED.
- RESULT kernels (ev/kernels.txt): features_model, features_inputs and features_actuation each print, under `cloud-setup.sh --kernels`, `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`.
- RESULT mutation (ev/mutants_combined.txt): `mutant_run.py --report-only --diff 0f62c9d2cc...HEAD --path custom_components` drew 53 mutants (`--list`). Its `--cmd` ran features_model, features_inputs, features_actuation, block_duty and guard_pins in sequence. The run printed no SURVIVED line and exited rc 0, so all 53 were killed. Null control (ev/mutants_null_control_true.txt): the same driver on rooms.py with `--cmd true` prints SURVIVED lines (e.g. rooms.py:147/148/154 STMT_DEL).
- RESULT vacuous probe (round note) (ev/vacuous_probe.txt): `VACUOUS-PROBE: PASS -- 6 changed production file(s); rule A 0, B 0, C 0 (6 line revert(s), 0 hand-owed)`.
- RESULT D12 matrix (owner order): the production hunks are unchanged since dcc5d72ed, so the matrix the previous verdict checked (rows 1-15 in features_model/features_actuation) still covers every reachable row. The merged main section adds hybrid/mixing-valve checks and removes none of this PR's checks.
- RESULT previous findings: the previous verdict had no blocking finding. Its three residuals are still unsettled by this PR and are carried below unchanged.
- Note: the body's figure counts were measured at earlier heads, as the body says. figure_lint resolves 12 and leaves 1 unverified: the vacuous_probe path, which is not a tree path.

## Findings

- Residual (D12, from the body's forward-carry): `tools/audit/enumerate.py d12-cells` lists no level for the room-list axis. Carry: dismissed: pending orchestrator routing, no live group owns d12 levels
- Residual (D12, from the body's forward-carry): on a two-zone, no-indoor install, `_async_learn_lower_floor_loss` replays from the plan stand-in. This has not been measured. Carry: dismissed: measure first before carrying as finding
- Residual (D12, from the body's forward-carry): `sysid.arm_refusal` has no indoor gate, so a no-indoor install can arm an experiment that then holds. This needs an owner product decision. Carry: dismissed: pending owner decision, no finding names it

## Friction

- review_packet's head-ready stage reads through GraphQL, which a cloud seat cannot reach (HTTP 403), so every cloud packet carries that refusal. My first try at the mutation re-run took `--cmd` as optional and returned rc 2 (`--cmd '<argv>' is required`); the cited run is the second.
