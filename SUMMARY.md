STATUS: FINAL

# R12 pre-intake finder: D15, slice 2 of 3

Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674 (detached worktree).

## Slice
`dev/audit/config/scopes.json` gives D15 a `seats` map, so seat index 1 belongs to slice 2: **s2**, steps **M5** (timeline replay) and **M6** (monitor re-run), files `**`.

## Universe and coverage
- Enumerator: `python3 tools/audit/enumerate.py d15-installs`
- universe=1 (`install-1 2026-10-14 round=10 steps=M1,M2,M3,M4,M6,M7`)
- examined=0
- not_reached=install-1. The task names no bundle path, and no copy of that "Download diagnostics" file exists on this box (a filesystem search for diagnostics or bundle files found only third-party library code). D15.md: "A round with no real bundle reports 0 of those lines, no finding."
- redispatched: none handed over.

## Findings
0. `findings.jsonl` is empty. D15 allows no finding without a real bundle.

## Null control (synthetic bundle, run first as D15.md requires): non-findings and leads
- Generator: `PYTHONPATH=tests/hastub python3 tools/replay/dbg_bundle_gen.py --out <tmp>`. Its output (`hpo-debug/2`, mean_row_bytes=511) became the input to the next command.
- M5: `PYTHONPATH=tests/hastub HPO_PLANDATA=<tmp> python3 tools/replay/debug_replay.py --bundle <tmp>/bundle.json` printed cycles=336, finite=0, unit=0, no_default=0, cycle=0, agreement=41, smoke_verdict=pass (wall 34 s, provisional).
  The 41 agreement offenders fall from 2026-01-15T23:00Z onward (heat_pump_action power_kw 4.0 while the plan step draws 0.00 kW). That is the synthetic week's planted agreement instant, the one `--offender` trims around, so the judge firing on it is the control working. Synthetic-only, so not a finding.
- M6: the synthetic `diagnostics.accuracy` reads samples=335, temperature_mae=0.223, temperature_bias=0.025. The synthetic bundle has no recorded `accuracy_drift` latch, so the comparison of `drift.py:Cusum` / `snapshots.py:SnapshotRing.observe_bias` against a latch is vacuous on it. Not run as evidence.
- Lead (synthetic-only, not measured): the synthetic `diagnostics.accuracy.cost_error_percent` is 330.77 (realised_cost 5.05 vs predicted_cost 21.75). Owner seat: D15 s3 / D2. File: the generator `tools/replay/dbg_bundle_gen.py` against the accuracy cost tracker. Unverified whether this is a generator artefact.

## Coverage gaps
- M5 and M6 on install-1: not reached. The real bundle is absent from this box and the task names no path to it. A re-dispatch needs the bundle path.

## Exposure
- Read the header docstring of `dev/audit/rounds/round10/D15/s1/intake.py` (the evidence file `bundles.json` names) while looking for the bundle. No earlier report was read.

## Security / privacy
DX0 matters: 0.
