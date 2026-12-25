Fix review: blocked d4a8445a9feced9a9fb5ccdc482656e0c870fa61 tests: the room history's report takes about twice as long as on main and fails its limit in stress.py
pending-ci: gate

This replaces my merge verdicts at this head and at 7c537169, 29a60acb and d0608f6a: all four miss the fault. It was found by the second reviewer and by the cloud run of `tests/stress.py`, whose evidence is in `probe/pre-batch-d1-d4a8445a-local`; I have not measured it again. Repair: one line in `room_history.py`, then `stress.py` with that check green. Everything below stands apart from that. Carry: dismissed: the block above holds it until the repaired head

Delta over 7c53716945ef53c7890884c7c23a3cd0be02fdff, whose verdict stands and is repeated below. One file, `dev/audit/rounds/round4/D10/qs_rules.py`: the rule "devices" looked for the text `DeviceInfo(` in `coordinator.py`. `device_info` now calls the class through a typed local name, so the text is gone while the device is built as before. The rule reads the syntax tree instead: a function that calls `DeviceInfo`, by its name or by a local name bound to it. Run here: `declared_mismatch=0`, "devices" done; done for a direct call; not done where the name is bound and never called. `harness_headers.py` as a whole was not run. Every other file is the same blob.

# The verdict at 7c53716945ef53c7890884c7c23a3cd0be02fdff

Delta over 29a60acb297eeab47b289c7eac683be2f0932d3f, whose verdict stands and is repeated below. One line returns to the list `spans` of `tests/features_frozen_budgets.json`: the section on the frost hold, which now stands in `tests/features_surface.py`. Against main that file now changes in its line cap alone, which falls from 106168 to 106159, so nothing in it is raised. Every other file is the same blob. The freeze check passes at this head.

# The verdict at 29a60acb297eeab47b289c7eac683be2f0932d3f

Delta over d0608f6a78aa0d12cc005fe601b4fa17eeb3a5b7, whose verdict stands and is repeated below. One commit, two lines of `dev/audit/config/scopes.json`: the pattern that names `tests/finite_boundary.py` goes from audit seat s8 of D5 to s6, because s8 was over its size cap; what s8 loses, s6 gains. Every other file is the same blob. `tools/audit/check_scopes.py` did not end within 155 s here, so it counts as not run; the author reports rc 0 for all dimensions, and mypy and `structure.py` as passed at the head below.

# The verdict at d0608f6a78aa0d12cc005fe601b4fa17eeb3a5b7

Batch D, part 1: the join of ten reviewed changes, on main 638ef80fdb1f990188cb8d0341f410251e81b5bf (v11.1.0). Reviewed as a join: each member's own change unaltered, nothing of the solver part in it, and what was put in by hand.

## The members

All ten reviewed heads are in the history: `ea9f52cb`, `e586a2f4`, `15307de9`, `33b5aef4`, `d95f382e`, `9d94d8cf`, `7b2942ed`, `6f7ec1d1`, `f988e0f2`, `b8a0b437`. Each has a verdict that reads merge. Every line a member adds was looked up in the joined tree (`ev/members-lines.txt`). The lines that are not there are accounted for:

- Budget figures, measured again on the joined tree.
- Lines another member replaced: the rounding in `published_plan.py`, the replay of zone groups in `zone_learning.py`, the away fold in `coordinator.py`. The later form holds both rules.
- The peak charge's checks, moved whole from `tests/features_model.py` to `tests/features_plan.py`, where they stand first.
- `from_config`'s two charge offsets and the card's what-if note, both below.

No solver line of part 2 is in the tree: no cycle placement, no everyday limit of a combi store, no change to the cap repair.

## Since the join I read at 4b13bf22f20c69b6a26af769135273dd5ccc2a16

- **Product code.** One change. `ThermalParameters.from_config` returns a copy with the two charge offsets where it assigned them. A copy runs the clamp once more and drops the derived caches. On 24 configurations the clamp changes nothing the second time, and `from_config` leaves every cache empty, so nothing is lost. Three comments in `zone_groups.py` are shorter sentences.
- **Checks.** Tables for the arbiter, the coordinator, the early cut-off, the zone groups, the ledger and the plan's reasons. The limits are pinned from both sides. The finite guard of the joint heat-loss fit, which I asked for, has its check: no fit for a gain or a loss that is no number, and none for readings too vast to square, with eight ordinary days as the null control.
- **Records.** The ledger has 471 unpinned sites against 474 on main and a cap of 779, and every surviving mutant has an owner that exists. `mutation_table.py --scope changed` agrees with the inventory. No structure figure rises: class excess 15622 to 15602, module excess 20242 to 20075, largest class 6860 to 6823, seam cut 404 to 402, copies 6 to 3. `recorded_at` is a commit of main.
- **The merge of main.** Merged again, the hand work is in four files, and all of it is right:
  - The card's what-if. A stored hot-water minimum above the slider's limit is named and stays stored until the slider is moved. One the user chose gets the note from #4920. With both, the stored one is named, which is right, because the draft then equals what was seeded and nothing is written. The six languages carry both texts.
  - `docs/dashboard-card.md` says the same.
  - `tests/card.mjs`: two expected texts follow the new wording, and still ask for the stored figure and the limit.
  - `tests/features_surface.py` keeps both new sections.
- **Claims.** `claims-for` is 11.1.0, as `VERSION` is. Seven fixtures are claimed. The six captures move by the same three keys each: `schedule` and `dhw_schedule` leave, `horizon` enters.

## Combination matrix

The join must not move a plan. The reviewer of the no-worse table compared the solves bit for bit against main 88b4b398 at 4b13bf22: 484 of 484 the same, combi stores, separate tanks, one zone, two zones and zone groups, plus 12 of 12 rolling cold houses. The product change since then is the one above, which changes no parameter.

## Run here at this head

- Every module of the integration imports.
- `mutation_table.py --scope changed --max 0`: passes, as above.
- `tests/plan_view.py`: passes.
- `tests/card.mjs` on that plan: 2320 checks, all pass.

## Not run here

`tests/entities.py`, `tests/env_drift.py`, `tests/structure.py`, the feature scripts, mypy, the mutants themselves and the gate.

## Notes

- Note: when the user drags the minimum above the limit while a stored one is above it too, the note names the stored figure and not the dragged one. The slider shows the limit either way. Carry: dismissed: nothing is stored until the slider ends on another value, and the stored figure is the one the user has to know
