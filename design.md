# Design: R11-MUTPIN-sensor — classify every unpinned mutation site of sensor.py

Revise round 2: answers `Design review: revise a61ccc3c5224bc69c544f760ca72c3cdedefd5e3 architecture-unsound`
(design-verdict/r11-mutpin-sensor at 44a1fe2f); its one point is answered under "Revise answer" below, and every other section stands.

Base: `8a9c9a5e54b9a42fcc70d0baab4f765bfbeaee3a` (= origin/main when read; no predecessor, `after: none`).
Drain: `seats/sensor` at `1c07ebc1078060e4ab003a645fcb47650b48648f`, measured at `004f30d3f5`.
`git diff --stat 004f30d3f5 8a9c9a5e -- custom_components/heatpump_optimizer/sensor.py` prints nothing:
no site moved, none is out of scope by line motion.

## Seam
Test-only change; no production line moves. Owner of the behaviour: `custom_components/heatpump_optimizer/sensor.py`.
Pins go in two drivers: `tests/entities.py` for entity state and attributes (the module's existing `killed_by` rows),
and `tests/features_surface.py` for the Sensor-Gap Advisor helpers `_gap_energy_rate`/`_gap_probe_terms`. `tests/features.py`
is frozen (R11-OWNER-FEATURES-SPLIT) and takes no pin from this group. One owner; no design finding.

## Revise answer (point 1)
- At base, `python3 dev/audit/harnesses/features_freeze.py --seam custom_components/heatpump_optimizer/sensor.py` prints
  `tests/features_surface.py` (sensor.py is not in its module table; that is the default). The same command for `topology.py` prints
  the same script.
- `tests/closures.json` lists `custom_components/heatpump_optimizer/sensor.py` in `tests/features_surface.py`'s closure, so the
  mutation drivers re-run it against these sites; no closure or `INERT` change is needed.
- Rows 2855 GUARD_OFF, 2855 CMP_BOUND, 2822 CONST, 2910 CMP_BOUND, and the optional 2851/2853 conversion, put their checks in
  `tests/features_surface.py` and record `killed_by: tests/features_surface.py`. The checks call the helpers directly
  (`from heatpump_optimizer import sensor`), as the table states; no new harness.
- `tests/features.py` is off the hot-file list. The fixer adds no line to it, and `tests/entities.py`'s freeze check
  ("tests/features.py keeps the freeze") stays green with no budget raise.
- Rejected: `tests/entities.py` for these four. It would also pass the freeze, but the freeze rule's `--seam` answer is
  features_surface, and the helper checks are pure-function checks with no entity under test.

## Figures (re-measure at your merge base)
Enumerator: `cd tests && for k in BOOLOP CLAMP_DROP CMP_BOUND CONST GUARD_OFF RAISE_DEL RETURN_DEL; do python3 mutation_table.py --list $k; done | grep -c 'UNPINNED custom_components/heatpump_optimizer/sensor.py'`
- before (base): 49 = 30 drained kills (`seats/sensor/pins.json`) + 19 survivors (`seats/sensor/survivors.txt`).
- planned after: 0 unpinned; 47 killed, 2 equivalent, 0 gap → kill rate 47/49.

## Site table — the 19 survivors
Each kill: a check that FAILS on the mutated line, proven by `tools/audit/seat/mutant_run.py --spec` (killed after,
alive before, NULL mutant survives), recorded under `killed_by`. Tests assert observable values, never recompute a formula.

| site | state | killing input → original vs mutant | driver |
|---|---|---|---|
| 480 GUARD_OFF | kill | data `{"optimization_status":"optimal"}` → `optimal` vs `not_run` | entities |
| 912 GUARD_OFF | kill | data with `next_optimization` ISO time → datetime vs None | entities |
| 925 GUARD_OFF | kill | same for `last_optimization` | entities |
| 873 GUARD_OFF | kill | `solar_diagnostics {"k":1}` → attr `k` present vs absent | entities |
| 1383 CMP_BOUND | kill | `solar_reduction_factor 0.8`, urgency 0 → `normal` vs `solar_anticipation` (also settles register row `PredictiveInsightSensor.native_value CMP_BOUND 27dd2bb8`) | entities |
| 1385 CMP_BOUND | kill | urgency 0.5, solar 1.0 → `normal` vs `pre_heating` | entities |
| 1385 GUARD_OFF | kill | urgency 0.9, solar 1.0 → `pre_heating` vs `normal` | entities |
| 1524 GUARD_OFF | kill | `coordinator.data = None` → `no plan` vs AttributeError; both `SpaceHeatingPlanSensor` and `DHWHeatingPlanSensor` | entities |
| 1537 GUARD_OFF | kill | plan with slots and `active_now: True` → `heating now` vs `N slots planned`; both plan sensors | entities |
| 2457 GUARD_OFF | kill | payload without `contract_comparison` → `_waiting_for == "contract_comparison_configuration"` vs `settled_metered_month` | entities |
| 2675 GUARD_OFF | kill | narrative `items` a non-empty dict/str → None vs `idle` | entities |
| 2678 GUARD_OFF | kill | items `["junk", {"reason":"preheat"}]` → `preheat` vs AttributeError | entities |
| 423 RAISE_DEL | kill | a minimal `_WaitsForEvidenceMixin` subclass with no `_waiting_for` override: reading `available` raises `NotImplementedError` vs silently available. All 7 in-tree subclasses override (AST walk over sensor.py), so this pins the mixin's fail-loud contract | entities |
| 2855 GUARD_OFF | kill | `_gap_energy_rate({}, {})` (contract default `DEFAULT_CONTRACT_FIXED_PRICE` 0.0) → 1.0 vs 0.0 | features_surface |
| 2855 CMP_BOUND | kill | same input (rate exactly 0.0) | features_surface |
| 2822 CONST | kill | no price published: `_gap_energy_rate({}, {})` equals `_gap_energy_rate({}, {"contract_fixed_price": 1.0})`; pins the nominal value deliberately, as `PARALLEL_UPDATES` is pinned | features_surface |
| 2910 CMP_BOUND | kill | `_gap_probe_terms` with hp series `[0.0, 2.0]` gives fewer outdoor hours than `[2.0, 2.0]` (comparison, no formula); mutant makes them equal | features_surface |
| 1304 RETURN_DEL | equivalent | deleting the inner `return "no schedule"` falls to line 1305 `return "no schedule"`: same value on every input | — |
| 2973 BOOLOP | equivalent | `topology.rank_sensor_gaps` gives every configured row 0.0 and every row `max(0.0, …)` (peak/outdoor/dhw miss functions), sorted descending; so `empty or sek` and `empty and sek` lead with the same row when any row is >0, and both give 0.0 otherwise. Not separated by the sibling attribute site 2981 (already pinned): `native_value` returns a number only | — |

Optional, recommended (prefer (1)): the existing `gap` row `_gap_energy_rate CMP_BOUND 6c88eaac` (lines 2851/2853, same anchor) is
killable by the same family: recent 0.0 + current 5.0 → 5.0; recent None + current 0.0 + contract 3.0 → 3.0. Convert it to a kill
if both lines die under `mutant_run.py`, with the checks and `killed_by` in `tests/features_surface.py`; otherwise leave it as is.

## The 30 drained kills — a finding the fixer must carry
24 of the 30 (`pins.json`) are `killed_by: tests/typing_ruler.py` on `return None`/`return {}` → `pass`. Measured here: line 914
mutated, `typing_ruler.py` fails `by_code[return]` (mypy `--strict` missing return) **only with `HPO_TYPING_PYTHON` set**; with it
unset it exits 0. CI's `mutation`/`mutation-pins` jobs set no such variable; the census runs in CI's `typing` job. So:
- the kill is real (a pinned grader refuses the mutant) and matches the existing ledger convention (96 `typing_ruler` rows), but the
  fixer's `mutant_run.py` proof for these runs with `HPO_TYPING_PYTHON` set and the body says so;
- if `tests / mutation` re-drives added pins without the census, they read alive: the body names that before handoff rather than
  re-triaging them `equivalent`. Their runtime behaviour is identical, as the existing `equivalent` rows
  `OutdoorTempSensor.native_value RETURN_DEL d7923b87` and `MonthlySavingsSensor._open_saving RETURN_DEL d7923b87` record; those two rows stay.
Land via `mutation_table.apply_drained(<dir>, HEAD, mutation_table.drain_changed(<dir>/head contents, HEAD))` from `tests/`.

## Register rows (`tests/mutation_survivors.json`)
Measured 7 rows for sensor.py, not the brief's 6: the 7th is `ContractComparisonSensor._waiting_for RETURN_DEL d7923b87`.
The brief says 5 were not re-drawn; measured: all 6 RETURN_DEL rows are in `pins.json` (typing_ruler kills), and the CMP_BOUND row is
site 1383 above. `record_survivors` retires a row once a disposition lands; the fixer checks the PR's tree has no sensor.py row
left, and removes them in this PR if `apply_drained` did not.

## D12 matrix (rows this test-only change reaches)
Null control: no production change, so unconfigured keys behave as before and goldens are byte-identical by construction; every new check passes on unmutated base.
- DHW present/absent: 1524/1537 tested on both `SpaceHeatingPlanSensor` and `DHWHeatingPlanSensor`.
- prices present/absent, contract price configured/unconfigured: 2822/2855 (+ optional 2851/2853).
- heat-pump power series present/absent: 2910 (and the empty case returns the zero terms already).
- contract comparison configured/unconfigured: 2457.
- solar diagnostics present/absent: 873.
- buffer, mixing valve, secondary heat, zones, cooling, emitters, control surface: not reached (no site reads them).

## Alternatives that lost
- Triage the 24 typing_ruler sites `equivalent`: a pinned grader does fail on them, so the verdict would misstate the gate.
- Kill 2973 by monkeypatching `rank_sensor_gaps` to return a negative row: production cannot produce one (`max(0.0, …)`); a test of an unreachable state pins nothing.
- Make `_waiting_for` an `abc.abstractmethod` (423): a production change, outside a pin group, and it would delete the site rather than classify it.

## Evidence and handoff plan
Per kill: `mutant_run.py --spec` killed-after, alive-before, NULL survives. Round-note probe `vacuous_probe.py` before handoff; every
A/B/C line answered. `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh <BODY>` only; red-check line reads `tests / mutation`.
Hot files: `tests/entities.py`, `tests/features_surface.py`, `tests/mutation_ledger/killed_by/sensor.py/`, `tests/mutation_ledger/survivor_triage/sensor.py/`,
`tests/mutation_survivors.json` (shared with sibling mutpin groups: on a ledger conflict use `mutation_table.py --carry-rows`).
Serial position: none required. One PR fits review size (17 checks + 2 verdicts + drained ledger).
Carries received:
- Carry: R11-MUTPIN-sensor (item 423-raise-del) — the PR body states that 423 RAISE_DEL pins the `_WaitsForEvidenceMixin`
  subclass contract (a subclass that omits `_waiting_for` fails loud on `available`) as the observable behaviour: the mixin is a
  base other code subclasses, so a subclass without the override is a reachable input, unlike the negative gap row the
  "Alternatives" section rejects for 2973, which no production path can produce.
Carries owed: none.
