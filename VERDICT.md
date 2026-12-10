Fix review: blocked ea38194d4fd18fb3a171143bbc639c141f1f2339 class-open: axis d12 unenumerated (e.g. flow set-point surface x configured minimum 0 x idle learned at the running draw)

bus-nonce: 20408430dc57d9a130deb4187b9167e0

Round: 1 (first review of #4226; review scope full).

## Block

The body rejects alternative (b), an uncapped `IDLE_MARGIN` x idle, for this reason: a gate-held flow set-point install whose pump runs on its own learns its idle at the running draw, and uncapped that idle "would raise the threshold over the minimum and stop counting every real start". `meter_on_kw` applies the cap only `if cfg_min > 0.0`. On a configured minimum of 0, which `config_flow.py` accepts (`_number(0, 10, ...)` for `heat_pump_min_power`) and which the body enumerates as its "unset (0)" axis value, the head therefore ships the defect that alternative (b) describes.

`draw_range.is_idle_reading` (the flow-command learner) bounds the learned draw by nothing. It accepts any reading taken while the command is written at the gate with no hot-water draw. Measured at both ends by `ev/probe_min0.py` (`ev/min0_probe.txt`):

- head: `min=0.0 learned idle=1.5 kW -> threshold 1.875; a 1.5 kW run counts running: False`
- base 12c3eaaad8: `min=0.0 learned idle=1.5 kW -> threshold 0.100; a 1.5 kW run counts running: True`
- control at a 0.8 kW minimum: the threshold is capped at 0.800 and the 1.5 kW run counts at both ends.

So on that install, both the start counter (`running_signal.source` via the coordinator lambda) and the arbiter ledger (`ran_kw`) stop counting real runs at the learned draw. That is a regression against main, where the threshold was 0.1 kW. `_MS_MATRIX` crosses minimum 0 only with idle 0.1 and 0.4 kW. It has no row for minimum 0 x an idle learned at a running draw on the flow set-point surface, which is the row the body's own rationale names. That reachable D12 row is missing, and its behaviour contradicts the stated design.

Release path for the fixer, not prescribed: bound the uncapped branch, for example by the threshold the plan's running rule or `max_electrical_power` gives, or by learning no idle when no minimum is configured. Pin it with a matrix row (0.0, idle at a running draw) whose expected class is running.

## Findings

- Residual: on a surface no flow set-point drives, a 0.40 kW standby against a 0.5 kW minimum is never learned (`is_plan_idle_reading` refuses it), so the threshold stays 0.25 kW there. The body's own residual; I reviewed it and it is consistent with R11-D12-idle-floor's learner cap. Carry: dismissed: the meter alone cannot separate that reading from the compressor at its floor (the body's disposition, which I confirmed)

## Evidence

- RESULT mutation: 9 targeted mutants at the head (`ev/mut.sh`, `ev/mutants.txt`), each run against `tests/features_actuation.py` and each KILLED by the check the body names: ran_kw revert (the arbiter ledger check), coordinator signal revert (the start-counter check), ignore idle, uncapped, cap-only, no max, margin 1.0, cap shifted, coordinator window dropped. The head runs green: `ALL 127 FEATURE CHECKS (ACTUATION SEAM) PASSED`.
- RESULT vacuous probe (round note), against the true merge base 6ece58f66e: `rule A 0, B 0, C 1`. The one C line is `coordinator.py:3577`. The body's PROOF line names the same statement as `coordinator.py:3572`, the number before main's merge shifted it, and my M2 mutant kills that line. This is a line-number drift, not vacuity (`ev/vacuous_probe.txt`).
- RESULT merge: `git merge-tree --write-tree origin/main ea38194d` printed one tree, rc 0, no conflict (`ev/merge_tree.txt`).
- RESULT VERSION, manifest and notes heading: untouched by the three-dot diff (17 paths, none of them).
- RESULT claim files: untouched, and the body's golden/env_drift runs report no stale fixture. I did not re-run them, because this is a blocked verdict on code.
- RESULT CI: classify was still printing `WAIT ... pending: gate red: none` at the last read (`ev/classify.log`). This verdict blocks on code, so the CI wait does not decide it.
- RESULT finder's harness: none committed. The body's `finder.py` and `probe.py` are out-of-tree builder instruments (figure_lint: not verified). I did not re-derive their sha1-pinned outputs, and the probe in this verdict is mine.
- RESULT role contract: main's `dev/governance/roles/` differs from the merge base only in wording; the steps I applied are unchanged.
