Fix review: blocked ea38194d4fd18fb3a171143bbc639c141f1f2339 class-open: axis d12 unenumerated (e.g. minimum unset x gate-held flow set-point, pump running on its own: learned idle = running draw, uncapped threshold drops every run)

bus-nonce: db89c2d296f903deb1d3240472fc9c7d

## Block

This is round 1 of review for #4226, at head `ea38194d4fd18fb3a171143bbc639c141f1f2339`.

The body rejects alternative (b) because "a gate-held flow-set-point install whose pump runs on its own learns an idle at its running draw. Uncapped, that idle would raise the threshold over the minimum and stop counting every real start". The head still ships that uncapped rule whenever the configured minimum is 0, because of `cfg_min > 0.0 else standby` in `draw_range.meter_on_kw`. A minimum of 0 is reachable:
- `config_flow.py:1850` offers `_number(0, 10, 0.5, 'kW')`.
- `_power_errors` refuses only min > max.
- `thermal_model.py:752` handles a minimum of 0 explicitly.

The gate learner (`is_idle_reading`, `draw_range.py:1031`) takes no minimum and no bound on the draw, so the cap the plan-idle surface gets from `is_plan_idle_reading` never applies there.

Measured with the reviewer's probe `ev/probe_min0.py`, output in `ev/probe_min0.out`. The probe drives `draw_range.fold` 12 times with a gate-held command (written_c = gate_c), no ask, and a 2.0 kW draw, then classes a 2.0 kW run:
- Head, minimum 0: learned idle 2.0, threshold 2.500, the 2.0 kW run is **not counted**.
- Base `12c3eaaad8`, minimum 0: threshold 0.100, the run is counted.
- Head and base, minimum 0.8: the run is counted (capped at 0.8).

The start counter (`running_signal.source`) and the arbiter's ledger (`ran_kw`) both read this threshold. On that install every real run of the pump stops counting, which is the regression the body names under (b), reached on the unset-minimum row.

`_MS_MATRIX` row `(0.0, 0.4)` pins the uncapped value on a hand-fed `DrawRange` and never drives the gate learner. So the reachable row (minimum unset x flow-set-point gate x pump that runs on its own) is neither enumerated nor tested.

A repair needs that row tested through `fold`, with a bound that holds when no minimum is configured. Options include "no raise without a configured minimum" or a bound in the gate learner. The fixer chooses, and the D12 matrix gains the row.

## Evidence

- RESULT: `tests/features_actuation.py` at the head: `ALL 127 FEATURE CHECKS (ACTUATION SEAM) PASSED`.
- RESULT: reviewer's semantic mutants (`ev/mut.sh`, `ev/semantic_mutants.txt`), each run on `tests/features_actuation.py`, all killed:
  - `coord_no_idle`: 1 failed.
  - `ran_kw_no_idle`: 1 failed.
  - `no_cap`: 1 failed.
  - `margin_one`: 3 failed.
  - `cap_always`: 1 failed.
  The mutation proof the body claims holds for the rule as written.
- RESULT: the round note's vacuous probe, at merge base `6ece58f66e` (`ev/vacuous_probe.txt`), printed rule A 0, B 0, C 1: `coordinator.py:3577`. The body measures that line as `coordinator.py:3572 LINE_REVERT`, its pre-merge line number, plus the semantic `signal_old_threshold`. Reverting line 3577 to its base text is killed by `features_actuation.py` with a TypeError (`ev/mutant_coord3577.txt`), and `coord_no_idle` above is its semantic kill. Carry: dismissed: evidence, not a finding
- RESULT: `git merge-tree --write-tree origin/main <head>` exits 0 with tree `a723a1fb23`, so there is no conflict (`ev/merge_tree.txt`).
- RESULT: the three-dot diff leaves `VERSION`, the manifest version, the notes heading and both claim files untouched.
- RESULT: CI at this head: `merge_train.py classify` still prints `rc=3 WAIT ... pending: gate red: none` (`ev/classify.txt`). The block is on code and does not turn on CI.
- The finder's command (`finder.py`) and the companion (`probe.py`) are out of tree, so they are the fixer's builds, not committed harnesses. The `_MS_MATRIX` block is the in-tree form of the companion's table. I did not re-run either script. Carry: dismissed: the companion's table lands in tree as _MS_MATRIX in tests/features_actuation.py, and the re-cut extends that same block
