# R11-OUTSIDE-DHW-RESTART-HEATING-CUT: an optional input role for the duty the pump really serves

Designer seat, round 1. Base and code read at 44bcd608243a2333aecde2f6be61460c67f2bc58 (no predecessor: `after` is empty). Group re-cut as size L, option A, by the orchestrator's ruling (inbox NOTE 3, mandate 6893738184, blocked stops item 6), answering the fixer's stop at 6383424bd7 (BLOCKED.md). Outside report #3529 (Bankaifan): credit by name in every commit and body.

## 1. The finding, as the tree reads it

Finder's harness: `dev/audit/harnesses/dhw_short_charge.py series` at d3121653ff (#4205, unmerged; not a descendant of the base), fixture `dhw_short_charge/contrib-2026-12-05-to-07.json` there. Base output, the row at issue: `2026-12-07 12:51  running heating  3.0  30.2  48.9  never`. The fixture's operating-state sensor (`sensor.e_7ed5f45e6c`, states heating 8, no_request 7, hot_water 7, defrost 2) reads, in UTC: 11:50:45 heating, 11:51:45 hot_water, 11:54:45 no_request. The fixer's stop places the restart's baseline write at 12:42:17 local and the first plan's heating write at 12:54:13 local (11:54:13Z): 32 s before the sensor leaves hot_water.

Why the tree cuts it (all at the base):
- `duty_switch._kept_leg` returns `wanted` at once when the leg record is empty, and otherwise keeps only a single duty read from the **written** mode (`pump_mode.SINGLE_DUTY`). In Heating + DHW the current leg is `None`, so the `space` step passes; a charge the pump entered itself is invisible.
- `pump_signals.with_dhw_under_way` infers a charge from the mode plus the executing step's planned hot water; with no plan step, a combined mode reads no charge, so the solve's `dhw_charge_under_way` is False too.
- No configured role reports the duty: the mode role is the select the integration writes, and the defrost, online and fault roles read on/off only (`pump_signals.read`).

## 2. Owning seam

`pump_signals.py` owns the reading: what the pump says about itself (it already owns `PumpSignals.mode_observed` and the charge flag). `duty_switch.py` owns the kept-leg rule and only calls the reading. `pump_arbiter.py` carries the reading into `ArbiterInputs`, as it carries `defrosting` today, and is a caller. `tests/seam_map.json` maps none of these three modules, so the seam is named here by ownership of the concern; one owner, no split.

## 3. Shape

**New optional role** (named in prose; the fixer picks the key beside `CONF_HEAT_PUMP_DEFROST_ENTITY` in `const.py`): an entity reporting the duty the pump is serving. Wired at every site the defrost role is: `const.py` key and `INPUT_MAX_AGE_MINUTES` entry, `entry_config.py` slot, `topology.py` role row, `inputs.py` key group, `config_flow.py` field on the `entities_pump` step, `strings.json` and `translations/en.json`, `sv.json`, `de.json` (label and help, each block the defrost key has), the card's health label in `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`, `docs/configuration.md`.

**Reading** (`pump_signals.read`): `reader.read_state` on the role; a word table in `pump_signals.py` folds the state to one of `dhw`, `space`, `defrost`, `idle`, else `None`. Seed words from the contributor's sensor (hot_water, heating, defrost, no_request) plus the obvious synonyms (dhw, hot water, space heating, standby, idle, off); an unknown word, an unreadable or stale entity, and an unmapped role all read `None`, never a guess. Two new `PumpSignals` fields: the duty, and when it began (the state's `last_changed` on a live read, else `None`). `as_dict` gains both for the diagnostics.

**Consumers**, both gated on the duty being not `None`:
1. `with_dhw_under_way`: an observed duty decides alone, `dhw_charge_under_way = (duty == "dhw")`. Not ANDed with `running`: at a restart the running fallback is the planned draw, 0 with no plan, which is the very case. `defrost` and `idle` read no charge.
2. `_kept_leg` gains the observed duty and its start (through a new parameter of `served_leg`, passed by `pump_arbiter._share` from a new `ArbiterInputs` field filled where `defrosting` is). It applies **before** the empty-record return and only where the written mode gives no single duty (record empty, or a combined mode): current = the observed `space`/`dhw`, age from the observed start. The existing keep/need arithmetic then runs unchanged. A written single mode keeps today's rule untouched.
3. `note_mode_write`: a write entering the duty the pump was already observed serving starts its leg at the observed start, not at the write, so the kept leg is not re-armed for a second full minimum.

Data flow, after:

```
coordinator cycle -> pump_signals.read -> PumpSignals(duty, duty_since)
  -> duty_switch.solve_fields -> with_dhw_under_way -> SolveInputs.state.dhw_charge_under_way
  -> pump_arbiter.own -> ArbiterInputs(pump_duty) -> _share -> served_leg -> _kept_leg -> _mode_for -> _write
```

**Invariants.** Unmapped role: every path is today's, bit for bit (the null control). A written single mode is never overridden by the observation. An observed start ahead of now holds nothing (the existing rule). Defrost holds nothing and plans nothing new. No new persistent state: the record stays memory-only.

## 4. Alternatives, and why each lost

- **B, a restart hold** (no baseline write until the first plan): changes the restart write of every install with a mode select, and on this replay the charge began 9 min after the restart write, so holding that write alone does not reach the cut at 11:54:13Z unless the select held something other than Heating + DHW before 12:42:17, which the fixture does not record.
- **C, count a baseline Heating + DHW leg as a possible hot-water leg**: the leg began at 12:42:17, 11.9 min before the cut, past the default `mode_leg_dhw_min_minutes` of 10; it misses the replay's own case (BLOCKED.md).
- **Return `both` from the kept leg** (hold the combined mode rather than write hot water only): it reaches every slot `_served` feeds (pump_arbiter.py:1913), set-points included, with a duty the plan never chose; returning the observed single duty reuses the one path an own hot-water leg already takes.
- **Infer the charge from the power meter or the supply temperature**: no threshold separates a hot-water draw from heating on the fixture's 15 s power and 30 s supply (12:51 starts at supply 30.2 against a 48.9 tank), and it would be a learner, not a reading.

## 5. Sibling sites and the D12 matrix

Enumerators the fixer re-runs at its merge base: `grep -n 'SINGLE_DUTY' custom_components/heatpump_optimizer/*.py` (every reading of duty from the written mode: each either takes the observed duty or is shown not to decide a write), `grep -n 'dhw_charge_under_way' custom_components/heatpump_optimizer/*.py` (consumers: `dhw_planner.py`, `dhw_start.py`, `dhw_charges.py`, `thermal_model.py`; they read the flag only, unchanged), and the defrost role's wiring grep `grep -rn 'heat_pump_defrost_entity\|CONF_HEAT_PUMP_DEFROST_ENTITY' custom_components tests docs` (every hit has a sibling for the new role, or a stated reason). Class checks `I1`, `N-unreleased-hold`, `N-swallowed-failure`, `N-entry-data-placement`, `N-comment-style` in `dev/audit/config/bugclasses.json` name these modules; each is answered on the new branch. `tools/audit/enumerate.py d12-cells` gains the role as an optional-entity row.

| row | role | mode select | running signal | expected |
|---|---|---|---|---|
| m0 null | unmapped | any | any | identical to base; goldens byte-identical |
| m1 replay | mapped, `hot_water` from 11:51:45Z | Heating + DHW, no plan step, then a `space` step | absent | 11:54:13Z pass keeps `dhw` (age 2.5 < 10); heating written at the first pass after the sensor leaves hot_water or at 12:01:45Z, whichever first |
| m2 | mapped `hot_water` | offers DHW only | any | kept `dhw` writes hot water only; leg start backdated (shape 3) |
| m3 | mapped `heating` | Heating + DHW, step wants `dhw` | any | heating kept only if entered from hot water under `heat_min`, else `dhw` passes, as an own leg |
| m4 | mapped `defrost` / `idle` / unknown word / stale | any | any | no keep; charge flag False for defrost/idle, unknown and stale read as unmapped |
| m5 | mapped | written single mode (heat or DHW) | any | today's rule; the observation never overrides a written single duty |
| m6 | mapped | select absent (no duty control) | any | no mode write exists; only the charge flag moves (solve side) |
| m7 | mapped | cooling (cool, Cool + DHW) | any | `_mode_for` writes nothing in cooling; flag only |
| m8 | mapped `dhw` | any, `dhw_min` 0 | any | nothing kept (perturbation) |

Not reached, with the reason the fixer confirms by the grep above: buffer, secondary/extra heat, mixing valve, emitters, zones read neither the kept leg nor the charge flag. Control surface (climate, number, switch, ECL110 MQTT, Tuya) is reached only through m6 vs the rest: the mode write exists or not.

## 6. Evidence, by file

- **Failing test first** in `tests/features_plan.py`: m1 built from the five fixture rows above as literals (the fixture is on an unmerged branch), asserting `served_leg` returns `dhw` at 11:54:13Z with the role mapped and `space` unmapped; m4, m5, m8 as rows of the same check. A `with_dhw_under_way` row: mapped `hot_water`, no planned hot water, running False -> True.
- **Finder's harness at both ends**: `series` reads recordings and prints the same at both ends (base row above); the fixed-end figure is the m1 test's predicted write time and the kept duty. State both in the body; the harness itself is not changed.
- **Null control**: m0 across the existing suite; `GOLDEN_MODE=drift` shows no fixture moved; `tests/golden/config_flow.json` moves by the new field only (schema, not a solver float: no claim file entry).
- **Mutation targets**: the word table entries, the `None`-gate in `with_dhw_under_way`, the new branch in `_kept_leg` (its placement before the empty-record return, and the combined-mode condition), the backdating in `note_mode_write`. Run the round's vacuous probe and `tests/mutation_table.py --pin-killed` (inbox NOTE 1).
- Structure ratchet: a new role grows config and translation counts; check `tests/structure.py` before push, and ask the owner before any raise.

## 7. Hot files, order, carries

Hot files: `config_flow.py`, `strings.json` and the three translations, `coordinator.py`, `tests/features_plan.py`, `duty_switch.py`, `pump_arbiter.py`, `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`. The roster's `files` list omits `const.py`, `entry_config.py`, `topology.py`, `inputs.py`, `pump_arbiter.py`, the card and `docs/configuration.md`, all needed: the roster entry is widened before the fixer dispatches. `optimizer.py` is not needed by this shape. Serial position: no `after`; `duty_switch.py` is also the owning file of design/r11-outside-dhw-approach-learner (7953395ee2, owner decision pending): whichever merges second rebases on the other's `_kept_leg`. Inbox NOTE 2's open PRs on `coordinator.py` and `tests/features_plan.py`: keep edits localized.

The contributor's mode-select history changes one decision: if the select held a mode other than Heating + DHW before 12:42:17, the restart's baseline write itself changed the pump's duty, a separate D16 write-without-target defect for a group of its own (option B's question); if it held Heating + DHW, this design is the whole fix. Carry: R11-OUTSIDE-DHW-RESTART-HEATING-CUT (pending the contributor's mode-select series).
