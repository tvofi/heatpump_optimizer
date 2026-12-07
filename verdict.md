Fix review: blocked 26e3493404dab4a0d443dbcf677af9bed3c2c811 class-open: UnflaggedCharge episode across async_learn_dynamics freeze paths: a Sample.PLANT-frozen interval inside the episode is skipped before step() and an away freeze releases then discards the held falls, so a real 4 K draw books 0.383 or 0.000 kWh where the unmetered learner books 0.928

bus-nonce: e88b46370d74107ef56d87f1880af8b0

Round: 1 (no earlier verdict ref or `Fix review:` comment on #4173).

## Block

The rule's own premise (body `## Architecture`, alternatives rejected): an under-booked real draw shrinks the p90 ready target and the tank comes up short; the counter may only keep more of a fall, never erase a real draw. Two reachable entry states of `async_learn_dynamics` break that at this head, neither enumerated in the D12/edge matrix nor tested on the draw arm:

1. `Sample.PLANT` freeze inside an open episode (`dhw_learning.py` `async_learn_dynamics`: `if frozen: return frozen` returns before `self.unflagged.step(...)`). The episode keeps its held falls; the frozen interval's tank rise lands in `_share`'s `rise_k` (first.previous_temp .. last end) while its counter heat never enters `heat_kwh`. PLANT reasons are the shared ones in `learning_freeze.py` (`defrosting`, `signals`, `tail`, `boost`, `unusable`, `ventilation`), and a defrost inside a winter DHW charge is an ordinary state. Measured with the PR's own `_uf_trace` fixtures (draw = 12 K lift, a real 4 K draw): metered books 0.3832 / 0.3832 / 0.3846 kWh with the freeze at sample 3 / 4 / 5; the same readings unmetered (base behaviour, the null control) book 0.928. The `dt_h > DHW_COOLING_MAX_SAMPLE_HOURS` early return leaves the episode held the same way (read, not run).
2. Away (`Sample.TANK_DRAW`) freeze beginning inside an open episode: `readable` is False, `step()` releases the held falls at share 1, and `if occupied: return occupied` then discards them. The held fall is from the occupied house (the interval before the away period), which base books at its own interval. Draw arm with `occupied_k=4`: metered 0.000 kWh, unmetered 0.928. The PR's `_uf_edges["frozen"]` check runs only the dip arm (8 K lift), where 0.0 is the right answer for any implementation, so it pins nothing about this; its comment ("as ChargeSettle's deferred hours are") does not hold for the draw statistics, which base folds immediately. A shower followed by leaving the house, with presence-driven away mode, is this path.

What clears it: release-and-learn (or keep-and-count) the episode on every early return and freeze, and pin the draw arm (not only the dip arm) under a PLANT freeze and an away freeze at an interval inside the episode, against the unmetered booking.

## Findings

none beyond the block.

## Evidence

- Head: `gh api repos/tvofi/heatpump_optimizer/pulls/4173 --jq .head.sha` = 26e3493404dab4a0d443dbcf677af9bed3c2c811 at verdict time; body's `## Head` names it.
- CI: `merge_train.py classify 26e3493404dab4a0d443dbcf677af9bed3c2c811 --pr 4173` -> `GREEN 26e3493404dab4a0d443dbcf677af9bed3c2c811 pending: none red: none` (twice). No owed red. review_packet refused `head-ready` only because its own live-head read used GraphQL (403 in this seat); classify read the head over REST.
- Merge: `git merge-tree --write-tree origin/main 26e3493404` exit 0 (origin/main b49ff198f5).
- Freeze probe (reviewer-built, not the finder's or the fixer's): `ev/freeze_probe_tail.py`, appended to the first 1010 lines of `tests/features_inputs.py`; output `ev/freeze_probe.out`. Clean draw arm reproduces the body: metered 0.928 == unmetered 0.928.
- Finder's harness at the head, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round11/D2/s3/m5_tankfall.py`: unplanned_max 3.0160, draw_then_charge_max 3.0160, long 0.0000, short 0.0000, inputs_equal True: matches the body (flat by design, no counter).
- Companion at the head, `r11_dhw_unflagged_charge_heat.py`: learner_takes_heat=True, unplanned_counter_max 0.0000, draw_then_charge_counter_min 0.9280, planned 0.0000, none_min 0.9280, coarse_min 0.9280: matches the body. Base end not re-derived: the landed harness reads `standby`, which the base learner lacks; the body's base figures were taken with the pre-split copy at f57eb03b.
- `PYTHONPATH=tests/hastub python3 tests/features_inputs.py` at the head: `ALL 53 FEATURE CHECKS (inputs) PASSED` (the body's `38` predates later commits). Under every kernel: `cloud-setup kernels: ran SkylakeX Haswell Sandybridge Nehalem; red on none` (`ev/kernels_features_inputs.tail`).
- Mutants re-run at this head: coordinator.py:6643 hand-off revert (`async_learn_dynamics(tank)`) killed by features_inputs (TypeError in a check's detail, not a check-level FAIL); coordinator.py:7725/7726/7727 line reverts survive features_inputs alone and are killed by features_model (AttributeError) and guard_pins (`1 of 485 GUARD PIN CHECKS FAILED`), as the body says "together". coordinator.py:1131 and 6404 reverts not run (they restore names the diff removed).
- vacuous_probe (round note) at the head: `VACUOUS-PROBE: FAIL ... rule A 0, B 0, C 6` (`ev/vacuous_probe.out`): all six are line-number drift; the body cites the same lines at 1130/6403/6649/7731-7733 from 9d5cdeb3, before the main merges moved them. Four re-run above and killed; on its own this would be paperwork, not a block. The re-cut's body re-cites them at its head.
- VERSION, manifest version, RELEASE_NOTES heading, both claim files: untouched in the three-dot diff.
- D12 matrix: rows present for counter absent/present, SEES_DHW off, mode entity absent/live, heater on, coarse counter, no tank, combi, wood, PV; the learning-freeze axis (PLANT reasons and away) inside an episode is the gap above, on the draw arm.
