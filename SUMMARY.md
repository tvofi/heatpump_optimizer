STATUS: FINAL

# R12 pre-intake D3 verifier, lens 1 of 3 (V1 reproduce: verifier.md steps 1, 3 and the perturbation)

Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, each seat in its own clone. Input: every finding in
r12pre/find/D3-k1 (8), -k2 (9) and -k3 (7), 24 in all. Security/privacy findings dropped: 0.

## Verdicts: 22 confirm, 2 refute, 0 void, 0 unresolved
- refute D3-k1-6 (thermal_model.py:3546 `cold <= 0.0` -> `cold < 0.0`): the suite kills it. tests/dst_checks.py,
  which tests/features.py:29615 runs as a subprocess (HASTUB_TZ=Europe/Stockholm) and checks for rc 0, goes from
  rc=0 "ALL 142 DST / QUARTER-GRID CHECKS PASSED" at baseline to rc=1 ZeroDivisionError on the mutant. The
  sub-seat measured this and the seat re-took it. The finder never ran features.py (tier C). The default away DHW
  floor (20 C) equals the default tank room temperature (20 C), so cold == 0 in away solves too.
- refute D3-k3-3 (away.py:550 naive-tz branch): the probe reproduces at the leaf, but every production caller
  hands _apply_return a timezone-aware time (parse_return_time / stored_instant; coordinator.py:9585, 9602-9638;
  away.py:602-610). Through the production path both arms read [2.0, 2.0] (differs=0), so the claimed consequence
  does not occur. This one goes to the judge.
- confirm: all others. Every finder RESULT line reproduced exactly, mutant and null arm (load1 0.18-0.64,
  thread_factor 1). Null controls the k2 finder had only argued were executed, and all were flat.

## Gate-mode attack (suite survival), beyond the finders' pre-screens
Mutants grouped per slice and applied together (each in a different function). Contended numbers, load1 ~2.5-3.1.
- k1 (the 7 confirmed mutants): features.py 6488/6488 pass, features_plan.py 354/354 pass, env_drift.py --all
  20d2f3a9e5 NO UNCLAIMED DRIFT over 57 scenarios. With k1-6 added, features.py fails 2 checks (dst subprocess and
  #1736 away solve_failed).
- k2 (all 9): features.py 6488 pass, features_plan.py 354 pass, plus 22 cheap closure scripts all rc=0. These
  replace the finder's sampler inferences with executed runs. env_drift --all on k2-9 alone: no drift.
- k3 (all 7): features.py and 7 cheap closure scripts rc=0. env_drift --all on away.py:293 + scenario_offer.py:369:
  no drift.
- Not run for any finding: entities.py (~66 min), stress/edge/backtest (excluded by the brief). Per-mutant
  isolation was not done for the grouped runs: a green grouped run implies green for each mutant unless one
  mutant masks another, and none was found.

## Severity notes (lens 1 view; V3 owns class)
- weaken to low: k2-4 (inputs.py rejects a non-finite actual), k2-5 (the 96-step horizon is padded, so the clamp
  never binds), k2-8 (config flow 10-1500 L plus finite_float).
- weaken to low-medium: k2-2 (needs an integration that publishes a step of 0), k2-3.
- high on D3-k1-5 holds only with a holiday calendar configured.
- high on k3-2 and k3-5 is a cost/report consequence, not comfort or control: medium-high.

Per-finding readings, scripts run (base/mutant rc), attacks and reasons: verdicts.jsonl.
