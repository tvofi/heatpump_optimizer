Close the R12 `class_ratchet.py` T1 blind spots and promote `N-unreleased-hold` out of `void` without adding any new standalone `tests/*.py` script-run slot or editing `custom_components/`:

- Extends `tools/audit/classes/p1_nonfinite_input.py` with `bool-int`, `overflow-ts`, `overflow-float`, `json-envelope`, and `attr-plausibility` (closing the S6 `state.attributes` blind spot), and scans every `bool-number` check in a function instead of stopping at a guarded first site (`seams_flagged` 51 -> 95 at `a8912b4682`).
- Promotes `N-unreleased-hold` out of `void` via `tools/audit/classes/n_unreleased_hold.py` (`write_sites=9`, `exits_checked=9`, `seams=1` at `a8912b4682`: `pump_mode.py:378 write_mode`), checking actuator writes, `off_restore` exit wiring (`cycle-off`, `cycle-stale`, `cycle-cooling`, `mode-off`, `unload`, `setup-grace`, `expire`, `forget`), and `fault_hold.release`.
- Adds `tools/audit/classes/p7_dst_compare.py` closing the P7 `<`, `<=`, `>`, `>=` same-zone autumn-fold datetime comparison blind spot (`comparisons_checked=29`, `seams=24` at `a8912b4682`, including `wood_fuel.py:383, 390` `ts < end` and `ts + step > start`).
- Adds `tools/audit/classes/n_registry_leak.py` pairing strong module-level containers and `hass.data` lifecycle buckets keyed by coordinator/`hass`/entry/store IDs with cleanup reachable from unload/remove/shutdown (`registries=7`, `weak_registries=33`, `seams=0` at `a8912b4682`).
- Updates `dev/audit/config/class_ratchet.json` (`measured_at` `a8912b4682`; `void` keeps `P4` only), `dev/audit/config/bugclasses.json` (`P1`, `P7`, `N-unreleased-hold`, `N-registry-leak`), and `tests/closures.json` (`tests/class_ratchet.py`, `tests/entities.py`).

## Head

19eec901f69757f315f20889150bfdb6e1d94db9

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --probe --diff origin/main...HEAD --mutant 'tools/audit/classes/p1_nonfinite_input.py:170 LINE_REVERT' --cmd 'python3 tools/audit/classes/p1_nonfinite_input.py --controls'`

```
PROOF tools/audit/classes/p1_nonfinite_input.py:170 LINE_REVERT: killed by tools/audit/classes/p1_nonfinite_input.py, which the diff changed; green on the head and on an inert edit
```

`PYTHONPATH=tests/hastub python3 tests/class_ratchet.py --self-test P1 P7 N-unreleased-hold N-registry-leak` verified every planted perturbation moves its class count from 0 to 1:

- `P1`: 12 of 12 perturbations (`num-flag`, `bool-number`, `dyn-timedelta`, `opt-float`, `window`, `feed-instant`, `store-leaf`, `bool-int`, `overflow-ts`, `overflow-float`, `json-envelope`, `attr-plausibility`) read `seams_flagged=1 (want 1)`.
- `P7`: 4 of 4 perturbations (`lt`, `lte`, `gt`, `gte`) read `seams=1 (want 1)`.
- `N-unreleased-hold`: 6 of 6 perturbations (`cycle-off`, `cycle-stale`, `cycle-cooling`, `unload`, `unwired-write`, `hold-release`) read `seams=1 (want 1)`.
- `N-registry-leak`: 3 of 3 perturbations (`strong-dict`, `no-unload-hook`, `hass-data`) read `seams=1 (want 1)`.

## Null control

`PYTHONPATH=tests/hastub python3 tests/class_ratchet.py` at `19eec901f69757f315f20889150bfdb6e1d94db9` reported `RESULT classes=17 controls_run=14 void=1 failed=0`, with every null control reading `0`:

- `CONTROL P1 null --null: seams_flagged=0 (want 0)`
- `CONTROL P7 null --null: seams=0 (want 0)`
- `CONTROL N-unreleased-hold null --null: seams=0 (want 0)`
- `CONTROL N-registry-leak null --null: seams=0 (want 0)`

`python3 tools/audit/classes/p1_nonfinite_input.py` at baseline `a8912b4682` (before extending) read `seams_total=84`, `seams_flagged=51`.

## Figures

- `python3 tools/audit/classes/p1_nonfinite_input.py` -> `RESULT seams_total=165`, `RESULT seams_flagged=95` (`bool-int` 3 flagged, `overflow-ts` 6 flagged, `overflow-float` 27 flagged, `json-envelope` 2 flagged, `attr-plausibility` 6 flagged; `bool-number` 25 flagged unchanged).
- `python3 tools/audit/classes/n_unreleased_hold.py` -> `RESULT write_sites=9 exits_checked=9 seams=1` (`pump_mode.py:378 write_mode`).
- `python3 tools/audit/classes/p7_dst_compare.py` -> `RESULT comparisons_checked=29 seams=24`.
- `python3 tools/audit/classes/n_registry_leak.py` -> `RESULT registries=7 weak_registries=33 seams=0`.
- `PYTHONPATH=tests/hastub python3 tests/class_ratchet.py` -> `RESULT classes=17 controls_run=14 void=1 failed=0`.
- `python3 tests/structure.py` -> `STRUCTURE RATCHET PASSED` (all metrics at or below `structure_budgets.json`).
- `python3 tools/audit/fold_ledger.py check` -> `fold_ledger: 0 violation(s)`.
- `python3 tools/audit/seat/tmp_paths.py --check` -> `tmp_paths: 0 refused, 0 stale allow entries at HEAD`.
- `python3 tools/pr/ci_predict.py --base origin/main` -> `CI PREDICT: no closures, fast, governance or instrument red predicted against a8912b46825f`.
- `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)` -> `MODE: SCOPED -- 3 script(s) run, 41 scoped out.` (`tests/class_ratchet.py`, `tests/doc_claims.py`, `tests/entities.py`).

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
