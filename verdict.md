Fix review: blocked 885689e75a98964d30262a9d4e383296c0c513af ratchet: N-stale-step-actuation reads 27 seams, its record is 26

pending-ci: gate

Delta review of e9454efe..885689e7, one merge of main 7fb57fa3 (#4872) with hand resolutions. The signed verdict at e9454efe (`probe/rev-4855-d8ae4d44`) stands for everything unchanged.

## What blocks

`tools/audit/classes/n_stale_step_actuation.py` prints 27 seams at this head. `dev/audit/config/class_ratchet.json` records 26, so `tests/class_ratchet.py` refuses it, and that script runs in a required check. e9454efe alone reads 26 and main 7fb57fa3 alone 25: the count rises only once both are in one tree. Against main the two new seams are `_freq_view` and `_grid_view` (`ev/seams-main.txt`, `ev/seams-head.txt`).

Neither is a stale write. The enumerator joins a call it cannot decide to every function of that bare name, and `whatif.steady_pair` calls its callback parameter `build`.

What repairs it: rename that parameter. On a copy of this head with only `build` renamed to `make_job` inside `steady_pair`, the enumerator reads 26. The production caller and the test both pass it by position, so nothing else changes. Do not raise the record. Carry: dismissed: repaired in this pull request before its merge

## The rest of the delta is sound

- `coordinator.py`, `_whatif_solve`: main's side stays, which solves from the snapshot taken on the loop. This branch's gated reader now reads that snapshot, with the entry's staleness options and Home Assistant's clock, as `_live_reader` does. `state_snapshot` holds every entity that reader asks for: the power entity, the frequency entity and the frequency sensor. The hybrid forecast already uses the live reader inside `_capture_whatif`.
- `tests/features_inputs.py`: two fixtures store the price under `total`, the key ingress reads since #4872. No check changed.
- `dev/audit/config/scopes.json` is exactly the two approved moves. Merged with main 9f4fa043, D5 `s2` holds 4006 units and `s3` 4109, below the 4500 cap.
- Budgets: `class_excess_loc` 16295 (main 16306), `max_class_loc` 7370 (7381), `module_excess_loc` 21438 (21452). None is above main.
- It merges with main 9f4fa043 without a conflict.

## Not run

- `tests/features_inputs.py`, with the check that a stale meter caps neither solve, `tests/features_plan.py`, `tests/structure.py`, `tests/class_ratchet.py` as a whole, and the other suites. pending-ci: gate
