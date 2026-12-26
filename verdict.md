Fix review: blocked 2cfa042c3a9c90bed268f540a48a3fa110d12255 class-open: axis two_zone_mode=off with a stored valve_write_target=flow unenumerated (a one-zone house whose valve nobody writes is treated as written, moves without the store condition, and gets worse)
pending-ci: gate

Part 1 of R12-OWNER-EMITTER-CONDUCTANCE, first fix review. Base: main `4fe49cec1b177c99a1ce6b30aefd8552b31e5b49`, which is the merge base; the change merges into main `959b258f` without a conflict. Paths are under `custom_components/heatpump_optimizer/` unless they start with `tests/` or `dev/`. One finding blocks. It is one missing condition; everything else checked holds.

## Blocking

**1. `valve_flow_written` is true in a one-zone house, where the coordinator never writes the valve.**

- **The two sides disagree.** `coordinator.py` `_command_valve_target` writes no flow unless `two_zone_enabled` (it logs "mixing_valve_write_target_kind=flow needs two-zone"). `emitters.py` `emitter_setup` sets `valve_flow_written` from mode, entity and kind only.
- **The body rests on the missing half.** "a written flow needs two zones and so a floor circuit" is given as the reason why the 55 degC ceiling is left out. No code in the diff ensures it. `tests/features_model.py` even pins the field true for an entry without any zone key (`_oe_entry`).
- **The forms reach it.** Only the building page and the pre-fill page refuse the pair. Driven through the options flow: stored `smart_write`, a write entity, kind `flow`, two zones on; page `thermal_model_zones` saved with `two_zone_mode: off`. Result: saved, no error, kind still `flow`, `two_zone_enabled` False, `valve_flow_written` True. Null, same save with `on`: two zones, field True, as it should be.
- **What it does.** `EmitterEvidence._judge` does not ask whether the store is the limit where `valve_flow_written` is set. So this house moves behind a shut thermostat, which is the case that condition exists for. `valve_flow_set` also caps the model's curve at a ceiling meant for a flow that is written.
- **Measured**, on the committed plant of `dev/audit/harnesses/r12_emitter_rows.py`, row `one_rad_mid_trv19`, valve mode `smart_write`, the valve itself on its own curve since nothing writes it:

  | Start, K | Today | Head as it is | Head with the field False |
  |---|---|---|---|
  | 0 | 14458.81 | 14462.04 | 14458.81 |
  | 0.2 | 14458.30 | 14460.79 | 14458.30 |
  | 0.4 | 14458.72 | 14461.38 | 14458.72 |

  Mean +2.79 at a noise of 0.51 (today's spread over the starts): worse, and worse at each start. Hours under the minimum do not improve (62.81 to 62.82, 62.81, 62.81 Kh); the bill rises by 2.35, 1.84 and 2.14. It moves at hour 12 with an outlet that follows by -0.15 to -0.25. With the field False it stands still as `store_not_the_limit`, to today's number. The increase is small, but tvofi's rule of 25 December has no lower limit beyond the noise.
- **Not every such house loses.** First start, same arms: `one_rad_mid_trv17` 113719.84 to 113702.87, `one_floor_trv17_all` 105004.92 to 105000.90.
- **Why the matrix missed it.** `r12_emitter_coverage.py` places `valve_write_target=flow` on two-floor rows and `two_zone_mode=off` on hand-set rows; the pair is on neither. `tests/generality_matrix.py` counts the pair as refused, which is true of the building page only.
- **What closes it.** The field asks for two zones as the coordinator does, preferably through one shared predicate, so that the two cannot drift apart again. No new rule, threshold or constant. A test through `from_config` with `two_zone_mode: off` and kind `flow` stored: field False, and a shut-thermostat series does not move. `_oe_entry` gets zones. The pair gets its line in the matrix.

To repeat it, from the repository root with `PYTHONPATH=tests/hastub:tests:custom_components OPENBLAS_NUM_THREADS=1`, arguments `<today|as_is|guarded> <start>`; the instrument is the reviewer's wrapper on the fixer's committed plant:

```python
import sys, json, dataclasses as dc
sys.path.insert(0, "dev/audit/harnesses"); arm, start = sys.argv[1], float(sys.argv[2]); sys.argv = ["x"]
import r12_emitter_rows as R
base = R.base_params
R.base_params = lambda r: dc.replace(base(r), valve_flow_written=arm != "guarded", mixing_valve_mode="smart_write")
print(json.dumps(R.run("one_rad_mid_trv19", "today" if arm == "today" else "evidence", start)))
```

Carry: R12-OWNER-EMITTER-CONDUCTANCE

## Notes, not blocking

- Note: figure: the body says ten equivalent mutants under `tests/mutation_ledger/survivor_triage/`; the diff adds nine files there. Their reasons read as sound.
  Carry: R12-OWNER-EMITTER-CONDUCTANCE
- Note: matrix: 109 of the 148 rows ran at the first start only and take the other two from the note. The sample below found nothing against it. The rerun after the fix does not need the whole table: the fix changes one-zone houses with kind `flow` only.
  Carry: dismissed: sampled and equal, no rerun owed

## What was checked, at this head

| Check | Result |
|---|---|
| `r12_emitter_null.py --base` main | `rows=73 differing=0`; position 1 forced: `forced_rows=94 moved=23 stays_differing=0` |
| Written flow through `flow_target_for_indoor`, main against head, own instrument: 1500 random houses at four temperatures, 430 with a direct slab | 0 differ, to the bit; the removed `slab_fed_direct` test changes nothing at position 0 |
| `r12_emitter_coverage.py`, `tests/generality_matrix.py` | `levels=236 unplaced=0`; `rows=73 passed=73 failed=0` |
| `tests/features_model.py`, `config_flow_steps.py`, `finite_boundary.py`, `doc_claims.py`, `structure.py` | all exit 0; 778 and 1302 checks in the first two |
| Budgets | every changed figure falls, no raise |
| Architecture score against main | `dS +0.0629 IMPROVES`, from the same two metrics the body names |
| `VERSION`, manifest, `RELEASE_NOTES.md`, `tests/golden` | untouched |
| `tests/env_drift.py --all` against `origin/main` | `NO UNCLAIMED DRIFT: 57 scenario(s)`, `NO STALE FIXTURE: 57` |

**Seven mutants of my own, all killed by `tests/features_model.py`**, and a comment-only control that passes: the store condition dropped (6 checks fail), the cold-floor condition (4), the settling time after a lost reading (3), the coordinator's refusals (2), the `zone_groups` stay (1), the ceiling on the written flow (1), the nameplate figure for the fallback (1).

**Rows of the body run again**, starts 0.2 and 0.4: `large_flow_write`, `weak_above_strong_below`, `weak_trv21_19_open_valve`, `large_low_curve`, `large_min21_trv21_all`, `large_cold`, `measured_trv20`. None is worse than the note's `today`; the eleven runs that do not move equal it to the last digit, one start of `large_flow_write` gains 73.58 and both of `weak_trv21_19_open_valve` gain (415.31 and 336.59).

**Setups the table does not hold**, first start, two floors, mine:

| Setup (`large` house) | Today | After |
|---|---|---|
| flow written, pump heat read low | 1388.34 | 580.67 |
| the same with hot water | 1393.74 | 589.88 (hot water 45.3 degC in both) |
| flow written, minimum 21 | 17375.18 | 16306.33 |
| flow written, minimum 21, heat read low | 17375.18 | 1582.89 |
| flow written, minimum 21, sun and stove | 6788.20 | 6743.96 |
| minimum 21, heat read low | 719.65 | 447.98 |
| the same with a 100 L tank | 1553.97 | 766.41 |
| both floors lose 1.3 and 1.25 times the configured heat, heat read low | 3169.96 | 1006.88 |
| a pump of 1.3 kW, too small for the house, heat read high or low | 2174.51 | 2174.51 |

Eight more setups of mine did not move: `large` flow-written with the higher losses, `large` with hot water at a minimum of 21, `large` with a valve that never throttles, `floor_rad_strong` flow-written and at a minimum of 21, `one_rad_mid` at a minimum of 21 and with a written flow, `one_floor` at a minimum of 21.

**Architecture.** One owner for the figure, the stays in one list, no rule that names a row. The constants are the approved note's.

## Not checked

The full table of 148 rows, the gate, `tests/features.py`, `tests/entities.py` and `tests/stress.py` were not run here; they are the gate's. The body lint's red history was not read in this box. No pull request exists yet, so there are no check runs to read. The two rows over the 23 degC maximum are taken as the coordinator's decision that the body quotes; I have seen no ruling by tvofi on it.
