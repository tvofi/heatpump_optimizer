Pins the `ok` guard in `InputReading.ok_value` (`inputs.py`), review item bb5e098c of #4147 (verdict comment 7471249538): dropping it (`return self.value`) survived every closure script that review ran. The mutant is not equivalent: `InputReader._age_gate` keeps `value` on a stale reading and sets only `problem`, so without the guard a stale dhw, buffer, valve-outlet, wood-tank, power, house-power or energy reading reaches the external-heat detector and the ledger as current. Tests only: `tests/features_inputs.py` gains a block that reads, through the production `InputReader`, every key `coordinator.py` takes `ok_value` from, stale and fresh, and a census precondition that refuses any coordinator `ok_value` line it does not cover.

Each key is read from a polling source (`last_reported` after `last_updated`), because power, house power and energy read from an on-change source are unbounded (`INPUT_ON_CHANGE_MAX_AGE_MINUTES` holds them at `inf`) and can never be stale; the stale arm is aged an hour past the limit the fresh read itself applied (`InputReading.max_age_minutes`, from `age_limit_for`).

## Head

ed0a111e25f2aba745cc03a1bf6bc791d7172379, measured on `origin/main` edae518476f1ae787407ca818df01437cad956bb at 2026-12-12T10:45Z.

## Mutation proof

Mutant `OK_GUARD_DROPPED`: `custom_components/heatpump_optimizer/inputs.py`, in `InputReading.ok_value`, `return self.value if self.ok else None` -> `return self.value` (spec `[{"name":"OK_GUARD_DROPPED","file":"custom_components/heatpump_optimizer/inputs.py","old":"        return self.value if self.ok else None","new":"        return self.value"}]`).

`PYTHONPATH=tests/hastub python3 tools/audit/seat/mutant_run.py --probe --diff edae518476f1ae787407ca818df01437cad956bb...HEAD --spec <that spec> --cmd 'python3 tests/features_inputs.py'`:

```
PROOF OK_GUARD_DROPPED: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit
ADVISORY OK_GUARD_DROPPED rule C: the mutant edits no line the diff added, so its kill pins a neighbour
```

Rule C is the brief's shape: a tests-only pin of an existing production line, so the mutated line is by construction not one the diff adds. The same spec under `--spec` alone printed `SURVIVED NULL` then `KILLED OK_GUARD_DROPPED`.

The kill is per site, not one aggregate: under the mutant (applied to a `git archive` copy of the head) the stale check's own diagnostic shows every one of the eight keys leaking its stale value as `ok_value`:

```
FAIL a reading past its age limit is stale, keeps its value, and its ok_value is None, on every key the coordinator reads ok_value from (R11-D3-PINS-ok-value)  [{'dhw_temp_entity': ('stale', 45.0, 45.0), 'buffer_tank_temp_entity': ('stale', 40.0, 40.0), 'valve_outlet_temp_entity': ('stale', 38.0, 38.0), 'wood_tank_top_entity': ('stale', 75.0, 75.0), 'wood_tank_bottom_entity': ('stale', 50.0, 50.0), 'heat_pump_power_entity': ('stale', 2.0, 2.0), 'house_power_entity': ('stale', 1.5, 1.5), 'heat_pump_energy_entity': ('stale', 1234.5, 1234.5)}]
1 of 60 FEATURE CHECKS (inputs) FAILED
```

At the head the same check reads `(problem, value, ok_value)` = `('stale', <value>, None)` on all eight.

## Null control

A fresh reading (one minute old, same polling source, same keys) is `ok` and its `ok_value` equals its `value` on all eight keys: the third check of the block, green at the head and under the mutant alike, so the stale check is not red for any reason but the guard.

Census null control: in a `git archive` copy of the head, `coordinator.py`'s `self._measured_energy = reader.read(CONF_ENERGY_ENTITY).ok_value` edited to read `CONF_HEAT_ENERGY_ENTITY` (a key outside the census) turns the census precondition red (`FAIL census precondition: every coordinator ok_value line ...`, `1 of 60 FEATURE CHECKS (inputs) FAILED`); the unedited head is green.

A first draft aged power, house power and energy from an on-change source and read them `problem None`, `ok_value == value` at the head: the polling-source construction above is what makes their stale arm reachable, and the census precondition now asserts every census key's read applies a finite age limit.

## Figures

Class enumeration (the brief's rule): `grep -n "ok_value" custom_components/heatpump_optimizer/inputs.py custom_components/heatpump_optimizer/coordinator.py` returns 10 lines; each against its disposition:

- `inputs.py:151` `def ok_value`: the mutated site, closed in this diff (killed above).
- `coordinator.py` `dhw_temp=dhw.ok_value` and `buffer_temp=buffer.ok_value` (the external-heat observation): closed in this diff, keys `dhw_temp_entity` and `buffer_tank_temp_entity` via `read`.
- `coordinator.py` `outlet_temp=`, `wood_top=`, `wood_bottom=` (same observation): closed, `valve_outlet_temp_entity`, `wood_tank_top_entity`, `wood_tank_bottom_entity` via `read`.
- `coordinator.py` `self._measured_power`, `self._measured_house_power` (`read_power_kw`): closed, `heat_pump_power_entity`, `house_power_entity` via `read_power_kw`.
- `coordinator.py` `self._measured_energy` (`read`): closed, `heat_pump_energy_entity`.
- `coordinator.py` the wood-tank pair `reader.read(CONF_WOOD_TANK_TOP_ENTITY).ok_value, reader.read(CONF_WOOD_TANK_BOTTOM_ENTITY).ok_value`: closed, same keys and read as above.

The census's own rule is the same enumeration, executed: every `coordinator.py` line containing `ok_value` must match `.(read|read_power_kw)(CONF_*).ok_value` for a census key and read, or `dhw.ok_value`/`buffer.ok_value`; its null control is above.

- Scope: `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD) --workdir "$D"` -> `MODE: SCOPED -- 3 script(s) run, 38 scoped out` (`tests/doc_claims.py`, `tests/entities.py`, `tests/features_inputs.py`).
- `PYTHONPATH=tests/hastub python3 tests/features_inputs.py` -> `ALL 60 FEATURE CHECKS (inputs) PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/doc_claims.py` -> `ALL 473 checks PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/entities.py` -> `ALL 3073 ENTITY CHECKS PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/harness_headers.py` (a `run.sh` `run_always` line) -> `ALL 112 HARNESS HEADER CHECKS PASSED`; `python3 tests/closure.py selftest` -> `ALL 118 closure shrink pins PASSED`; `python3 tests/layout.py` -> `layout self-test: ok`.
- `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh <this body>` (scoped, the owner's ruling) -> `rc=0` at ed0a111e25f2.
- `python3 tests/structure.py` -> `STRUCTURE RATCHET PASSED`.
- `python3 tests/env_drift.py --claims-only edae518476f1ae787407ca818df01437cad956bb` -> `claims hygiene: ... ok`; both claim files byte-identical to the base.
- Vacuous probe (round note): `python3 vacuous_probe.py --repo . --head HEAD --base edae518476f1ae787407ca818df01437cad956bb --body <body>` -> `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`.
- Architecture score: n/a, no production file changed. D12 combination matrix: n/a, no diff under `custom_components/` or `www/`; the eight keys are each optional-sensor rows, every one driven present-and-stale and present-and-fresh.

## Red checks

none

## Forward-carry

none

Carry 0: built in this PR, it is this group's own item (review item bb5e098c of #4147): the stale-reading `ok_value` check above, killing the guard-dropped mutant at every coordinator site.

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
