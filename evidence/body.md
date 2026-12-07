Mutation-test debt for `custom_components/heatpump_optimizer/topology.py` (R11-MUTPIN-topology). Every unpinned site of the module at the merge base is now classified: kill rate **18/20** sites in scope, **2 equivalent**, **0 gap**. Nine are the mutpin box's drain at 004f30d3f5 (`seats/topology` of 6d82ce5bae), applied with `mutation_table.apply_drained(<dir>, HEAD, drain_changed(...))`, which re-keyed all nine anchors unchanged (`changed`). The box's 11 survivors are 7 anchors (9 mutants) killed by a new `_topology_pins()` section of `tests/guard_pins.py`, which already holds this module's `_slot_lines` and `render_text_summary` pins and runs in about 14 s (`tests/features.py` is frozen; `tests/entities.py` takes about 41 min a run). The other 2 are the `_window_peak` guards, triaged `equivalent`. The register rows `topology.py:outdoor_cop_miss_sek CMP_BOUND d3739792` and `topology.py:suggest_house_power_entity GUARD_OFF 84888766` in `tests/mutation_survivors.json` are retired by `record_survivors`' own rule: a row stays only while its anchor is unpinned. No site moved, and no other PR pinned one, between the measured head and the merge base: the base's `--list` draws exactly the box's 20 sites at the box's line numbers.

What each new check reads, through the production symbols (`describe_setup`, `render_text_summary`, `rank_sensor_gaps`, `outdoor_cop_miss_sek`, `suggest_house_power_entity`), against literal or production-derived expected values:
- `_slot_lines`' place filter (726 GUARD_OFF): the `Outside` and `Heat pump` sections list exactly the slots `describe_setup` places there. Mutant: every slot under every heading.
- `_slot_lines`' manual-setpoint arm (729 GUARD_OFF): a valve target with no entity and `mixing_valve_target: 21.0` renders `21 °C`. Mutant: `not configured`.
- `render_text_summary`'s two-zone branch (772 GUARD_OFF): a two-zone house lists upper, lower and floor-loop slots; a one-zone house lists the upper slot only. Mutant: the lower zone and floor loop vanish.
- `render_text_summary`'s valve branch (793 GUARD_OFF): a manual valve renders `* Mixing valve: manual` with its slots and no "not throttled" line; a valveless install names the valve under its buffer heading. Mutant: the manual install reads "none (delivery is not throttled)".
- `render_text_summary`'s gap panel (833 GUARD_OFF): a house-meter gap priced by `rank_sensor_gaps` (hourly house peak 4 kW against a 2 kW heat-pump-only peak: (4 - 2) kW × 90 per kW over 3 peaks = 60) adds the panel with `Whole-house power: 60`; the unpriced setup has no panel. Mutant: the panel never renders.
- `outdoor_cop_miss_sek`'s COP guard (875 GUARD_OFF and both 875 CMP_BOUND): a zero or negative true or guessed COP prices 0.0; 3.2 against 2.6 prices above 0. Mutants: `ZeroDivisionError` at a zero COP (each `<` mutant on its own operand).
- `suggest_house_power_entity`'s blank-id skip (997 GUARD_OFF): a Pulse-shaped candidate with `entity_id: ""` ahead of `sensor.pulse_power` yields `sensor.pulse_power`. Mutant: `""`.

Equivalents (both `survivor_triage/topology.py/_window_peak.GUARD_OFF.*.json`, reason in the record):
- 843 `if not series:`: off, an empty series reaches `tariff.metering_windows`, which returns a size-0 input unchanged, and the next guard returns the same 0.0. Only a numpy array of size > 1 separates the two, and no production caller passes one: `SensorGapAdvisorSensor._gaps` passes `sensor._numeric_samples`' list, and `describe_setup` passes the empty-tuple default.
- 848 `if windows.size == 0:`: reached only with a non-empty series, and `metering_windows` returns a non-empty array for every non-empty input (the input itself at one step per window, else head + full windows + tail, else `[mean]`). Deleting it would leave `windows.max()` relying on that cross-module contract with no local guard, so the guard stays and is triaged. Deleting the 843 guard instead would put a production edit into a tests-only diff to remove one equivalent site, with no behaviour gained.

The gap panel is reachable only for a setup that carries measured gaps: the config-flow overview (`config_flow._setup_overview_form`) builds its setup through `describe_setup`, whose `rank_sensor_gaps(config, language=...)` call has no probe history, so every row prices 0.0 there. The pin covers `render_text_summary`'s own contract for any caller, as `tests/features.py`'s `_sensor_gap_lines` check already does one level down.

D12 combination matrix: the diff changes no `custom_components/` or `www/` line, so no axis's behaviour changes and every golden is untouched by construction. The checks still drive the axes the pinned lines read. Zones: one and two (772, 726). Mixing valve: manual (throttling) and none (793, 729). Optional sensors: house power meter absent with a priced gap, outdoor probe present (833), and a Pulse candidate with and without an id (997). Buffer, DHW, secondary heat, emitters, control surface and cooling are read by no pinned line on these paths.

## Head

`79812ef908502e624bc8e22b814004ea48f789af` is this PR's head, unchanged: its code was already in it and main merged cleanly, so the orchestrator's script set this body without a push.

`67baa25aaeb9da4df5b103072283e6d4913502ce` is a two-parent merge of the reviewed head `604a0cbefcc15928767ba5f3551fb7c403de5615` and origin/main `e273fc9d0d4a44ad27158c4b5570ef751cc06439` (`date -u` 2026-12-06), measured at that head. Review it as a delta: `git diff 604a0cbe 67baa25aae`, `--reviewed-head 604a0cbe`. The one conflict was `tests/guard_pins.py`'s `main()` dispatch tail: main added the `_lgm_pins()` loop (R11-MUTPIN-legionella), this branch the `_topology_pins()` loop at the same place. Resolved as a union, main's loop first, then this branch's; no function is defined twice (an `ast` scan of module-level names finds no repeat). No pin, survivor triage, killed_by record or claim of this PR changed.

`tests/mutation_survivors.json` auto-merged. main also moved `custom_components/heatpump_optimizer/topology.py` (+42 −2: 9fb69af0be, 79e31216bc, 4f02a4861c), which this PR does not edit but pins: every pinned site keeps its anchor and moved down 40 lines (726→766 … 997→1037), so the line numbers in the text and spec names below are the reviewed head's.

Resolution checks at the merged head:
- `git diff origin/main -- tests/guard_pins.py` removes 0 lines, and its added lines equal, line for line, the added lines of `git diff 4ef23b9b35 604a0cbe -- tests/guard_pins.py` (`diff` of the two `^+` lists exits 0); `git diff 604a0cbe -- tests/guard_pins.py` removes 0 lines. Had the union dropped a line from either side, one of the two removal counts would be nonzero.
- `PYTHONPATH=tests/hastub python3 tests/guard_pins.py`: `ALL 465 GUARD PIN CHECKS PASSED`, rc 0, with all 7 `R11-MUTPIN-topology` checks and all 14 `R11-MUTPIN-legionella` lines `ok`. Control: the merge base 4ef23b9b35 prints 444, the reviewed head 451 (+7), origin/main 458 (+14); 444 + 7 + 14 = 465, so neither side's checks were lost.
- `tests/mutation_survivors.json`: its `^[-+]` lines against origin/main equal this PR's own against its merge base (the two topology.py rows deleted, nothing else).
- The same 11-mutant spec, re-keyed by anchor to the merged head's lines (each `old` occurs once), `PYTHONPATH=tests/hastub python3 tools/audit/seat/mutant_run.py --spec <spec> --cmd 'python3 tests/guard_pins.py'`: `SURVIVED NULL`, KILLED 726, 729, 772, 793, 833, 875 ×3, 997 (9), SURVIVED 843 and 848 (the two triaged equivalents): the table under `## Mutation proof` unchanged.
- `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)`: `MODE: SCOPED -- 3 script(s) run, 37 scoped out` (`doc_claims.py` `ALL 449 checks PASSED`; `guard_pins.py` above; `entities.py` left to CI). `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`. The round's `vacuous_probe.py` over the merge base: `PASS -- 0 changed production file(s); rule A 0, B 0, C 0`.

The reviewed head's own measurement, kept: 896341d665ca7cc9aa1437855314e1977b21a3c3, merge base 8a9c9a5e54b9a42fcc70d0baab4f765bfbeaee3a.

## Mutation proof

`PYTHONPATH=tests/hastub python3 tools/audit/seat/mutant_run.py --spec <spec> --cmd 'python3 tests/guard_pins.py'`, the spec being the box's 11 survivors' `old`/`new` from `mutation_table.inventory()` (each `old` occurs once). At the head (killed after):

```
SURVIVED NULL
KILLED 726_GUARD_OFF_place
KILLED 729_GUARD_OFF_manual_setpoint
KILLED 772_GUARD_OFF_two_zone
KILLED 793_GUARD_OFF_valve
KILLED 833_GUARD_OFF_gap_lines
SURVIVED 843_GUARD_OFF_series
SURVIVED 848_GUARD_OFF_size
KILLED 875_GUARD_OFF_cop
KILLED 875_CMP_BOUND_cop_true
KILLED 875_CMP_BOUND_cop_guess
KILLED 997_GUARD_OFF_entity_id
```

The same spec and command at the merge base 8a9c9a5e54 (alive before): `SURVIVED` on NULL and on all eleven.

Each kill fails the check written for it (`guard_pins.py` run on a copy with one mutant applied, `FAIL` lines counted): 726 fails the place check and the two-zone check (its sections gain every slot); 729 the setpoint check; 772 the two-zone check; 793 the valve check and the setpoint check (the valve target slot renders only under a throttling valve); 833 the gap-panel check; each 875 mutant the COP check; 997 the Pulse check. Each is rc 0 failed 0 → rc 1 failed 1 or 2, recorded in its `killed_by` reason. The nine drained pins are the box's measurement, re-keyed: `tests/env_drift.py` ×3, `tests/features.py` ×3, `tests/entities.py`, `tests/guard_pins.py` and `tests/typing_ruler.py` one each, from `seats/topology/pins.json`.

## Null control

The NULL mutant (no edit) SURVIVED at both ends, so each kill comes from the mutant's edit. On the unmutated head, `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` prints `ALL 451 GUARD PIN CHECKS PASSED`, rc 0, with all seven new checks `ok`. Each check carries a row the guard must leave alone: the one-zone house (772), the valveless install (793), the unpriced setup with no panel (833), the 3.2/2.6 COP pair pricing above 0 (875), and the id-bearing Pulse candidate (997).

## Figures

- topology.py unpinned sites, base 20 → head 0: `python3 tests/mutation_table.py --list <OP> | grep 'heatpump_optimizer/topology.py' | grep -c UNPINNED`, run per operator at each end: GUARD_OFF 14 → 0, RETURN_DEL 4 → 0, CMP_BOUND 2 → 0; BOOLOP, CLAMP_DROP, CONST and RAISE_DEL read 0 at both ends. If the rule missed the sites, the base would read 0.
- Kill rate: 18 killed / 20 in scope (in scope = the base's UNPINNED topology.py rows over every LISTED operator); 2 equivalent, 0 gap. Same count from `mutation_table.unpinned_sites(load_budgets(), inventory(None, LISTED))` filtered to topology.py: 20 at the base, 11 after `apply_drained`, 0 at the head.
- Survivor register rows for topology.py: `grep -c heatpump_optimizer/topology.py tests/mutation_survivors.json` reads 2 at the base and 0 at the head; `git diff 8a9c9a5e54 -- tests/mutation_survivors.json` deletes those two rows only.
- Scope: `python3 tests/closure.py select --diff 8a9c9a5e54` prints `MODE: SCOPED -- 3 script(s) run, 37 scoped out`, naming `tests/doc_claims.py` (`ALL 449 checks PASSED`), `tests/entities.py` (`ALL 2896 ENTITY CHECKS PASSED`) and `tests/guard_pins.py` (`ALL 451 GUARD PIN CHECKS PASSED`).
- `python3 dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none


