STATUS: FINAL

# R12 pre-intake finder: D3 slice 2 of 3 (seat D3-s2)

Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, detached worktree. Slice: `dev/audit/config/scopes.json` D3 `seats`,
index 1 = `s2`: sensor, binary_sensor, climate, switch, button, entity, store, ledger, snapshots, payload, inputs,
topology, entry_config, diagnostics, accuracy, services, const, `__init__` (`check_scopes.py --seat D3-s2`: 18 files, M1-M5).

## Universe (M1)
`PYTHONPATH=tests/hastub python3 tools/audit/enumerate.py d3-sites | grep -E 'heatpump_optimizer/(sensor|binary_sensor|climate|switch|button|entity|store|ledger|snapshots|payload|inputs|topology|entry_config|diagnostics|accuracy|services|const|__init__)\.py:' | grep -vE ' (killed|triaged)( #[0-9]+)?$'`
universe=51 (18 unrecorded + 33 debt:D3-s2; the files hold 1292 inventory sites: 1222 killed, 19 triaged).
14 of the 18 files hold no unpinned site at all (only `__init__`, accuracy, const, inputs, ledger, store do).

examined=51 by in-process differential (each mutant built from the baseline source, the production symbol driven on
original and mutant with a distinguishing input, outputs compared): 15 equivalent, 36 distinguishing.
gate pre-screened=21 sites (below); not gate-pre-screened=30 (listed under gaps).

## Gate pre-screen (M2), what killed what
Tool: `tests/mutation_table.py --scope full --anchor` (patched locally to accept `||`-joined anchors; the patch is not
pushed) with `--scripts` = every closures.json script but stress.py, edge.py, backtest.py; env_drift.py runs
`--all HEAD^1` (HEAD^1 = d45831798d differs from the baseline only in tools/ci/selftest_closures.json: no production,
no golden input). Null controls `__init__.py:38` and `accuracy.py:66` NULL_COMMENT survived every driver.
The all-51 drive (15:16Z) was stopped at 16:18Z: ~4 mutants per 25 min on 4 cores projected ~5 h, and the tool
prints verdicts only at its end. A 15-site consequence-ranked re-drive (16:19Z) was cut at 19:06Z for the deadline and
memory; its verdicts are inferred from 30 s worker sampling (`drive_sampler.log`). Six ledger/inputs/const mutants got a
partial pre-screen on their own worktrees (12-14 cheap closure scripts, `rc` per script).

| site | result |
|---|---|
| accuracy.py:72 CONST, :161 CONST, :274 GUARD_OFF, :567 CLAMP_DROP | survived every driver reached incl. features, features_plan, entities, env_drift --all (inferred) -> findings 3,4,5,7 |
| accuracy.py:568 (one of 3 sites) | killed by features.py (inferred; the in-process analysis names `len(dhw) <= steps`: UX-6 fixture dhw has exactly 96 entries) -- the recorded survival is stale |
| accuracy.py:568 (two other sites) | survived features.py, features_plan.py, env_drift, cut inside entities.py |
| accuracy.py:599 (one of 2 sites) | killed by features.py (inferred; in-process: `< end`, the UX-6 last sample sits at start+24 h) -- the recorded triage's "no sample on a bound" is stale |
| accuracy.py:599 (other) | survived through entities.py, cut |
| const.py:1631 GUARD_OFF | 12 cheap scripts rc=0; drive cut inside features.py -> finding 8 |
| ledger.py:904 CMP_BOUND | **killed**: guard_pins.py `FAIL R11-MUTPIN-coordinator 1e0eb2cb a roll closing nothing saves nothing` (1 of 606) -- the debt:D3-s2 survival record is stale |
| ledger.py:846, inputs.py:678 | 14 cheap scripts rc=0 -> findings 1,2 |
| ledger.py:924, inputs.py:1303 | 12 cheap scripts rc=0 -> findings 6,9 |

## Findings: 9 (findings.jsonl), harness `harness/d3s2_probe.py`, both readings executed and quoted in each
medium: 1 ledger reason lines in frozen receipt; 2 zero setpoint step -> ZeroDivisionError; 3 lead-sigma alpha unpinned
(constant-error fixtures); 4 NaN actual -> NaN sigma; 5 promise clamp (tank, <24 h plan -> no promise).
low: 6 receipt retention; 7 PROMISE_DAYS check compares against its own constant; 8 NaN tank volume bounds; 9 read_state text.

## Non-findings (examined, held)
Equivalent (no input distinguishes; in-process): `__init__`:189 GUARD_OFF; const:481 RETURN_DEL (callers test truthiness);
const:1631 and :1648 `capacity < 0` (capacity >= 1e-6*C); inputs:384, :1069, :1338, :1351, :1368; accuracy:124, :343
`lead >=` (unique dict keys), :392; equivalent in production: accuracy:282, :342, :343 tie bound.
Killed at baseline despite a survival record: ledger:904 (guard_pins), one accuracy:568 and one accuracy:599 site (features.py).
Boundary-only flips (differ only at exact equality of a continuous quantity), distinguishing but low and not gate-driven:
`__init__`:198, inputs:1219, :1625, ledger:868, :869, accuracy:288, :384, :396, :648 x2, :633 (2-point promise), :568 `steps<=1`.
Distinguishing, low, not gate-driven: accuracy:230, :251, :437, :599 `start<=`; const:1630, :1631/:1648 area bound and :1648
GUARD_OFF (same mechanism as finding 8); inputs:963 x2 (debug log text only); store:129 (tuple arm, JSON never yields tuples).

## M5 (resource use) -- provisional, contention on 4 cores, load1 ~4
Baseline walls vs closures.json `recorded.seconds`: entities.py 1296 s vs 3937 s; features_plan.py 720 s vs 1625 s;
typing_ruler.py 21 s vs 0.6 s; env_drift.py 347 s vs 1.0 s (the documented stub record). Leads only (wall numbers not
contention-immune): recorded seconds drive closure cost and mutation-drive order/timeouts.

## Coverage gaps (reason: time; deadline 19:45Z)
Not gate-pre-screened (30): every site in "Non-findings" except ledger:904 and the two killed accuracy sites, plus none
else. Findings 1, 2, 6, 8, 9 lack features.py, entities.py, features_plan.py and env_drift.py --all runs; findings 3, 4, 5, 7
lack a printed verdict (inferred). M3 (quiet-window full gate on top six), M4 answered per finding (`fix`), M5 partial.
DX0 matters found: 0.
