# R11-OUTSIDE-DHW-RESTART-HEATING-CUT: an optional input role for the duty the pump really serves

Designer seat, revise 1 of 3, answering `design-verdict/r11-outside-dhw-restart-heating-cut` (d5e8a2f5c1, on f3d7bce504). Base and code read at 44bcd608243a2333aecde2f6be61460c67f2bc58 (no predecessor: `after` is empty). Size L, option A (orchestrator ruling, inbox NOTE 3). Outside report #3529 (Bankaifan): credit by name in every commit and body.

Answers: revise 1 is section 3's `dhw_enabled` gate and row m9; revise 2 is section 3's observed-leg bound, rows m1a/m1b, and its stated reason; notes r1-r4 are answered in sections 3 and 6.

## 1. The finding, as the tree reads it

Finder's harness: `dev/audit/harnesses/dhw_short_charge.py series` at d3121653ff (#4205, unmerged; not a descendant of the base), fixture `dhw_short_charge/contrib-2026-12-05-to-07.json` there. Base output, the row at issue: `2026-12-07 12:51  running heating  3.0  30.2  48.9  never`. The fixture's operating-state sensor (`sensor.e_7ed5f45e6c`) reads, in UTC: 11:50:45 heating, 11:51:45 hot_water, 11:54:45 no_request. The restart's baseline write is 11:42:17Z (Heating + DHW); the first plan's heating write is 11:54:13Z, 32 s before the sensor leaves hot_water.

Why the tree cuts it: `duty_switch._kept_leg` returns `wanted` when the leg record is empty, and otherwise keeps only a single duty read from the **written** mode (`pump_mode.SINGLE_DUTY`); in Heating + DHW the current leg is `None`, so the `space` step passes. `pump_signals.with_dhw_under_way` infers a charge from the mode plus the step's planned hot water; with no plan step a combined mode reads no charge. No configured role reports the duty (`pump_mode._STATUS_AMBIGUOUS` refuses `heating`/`hot water` from anything but a select).

## 2. Owning seam

`pump_signals.py` owns the reading. The vocabulary (note r3) lives in `pump_mode.py` beside `_fold` and `_ALIASES`, as a second table folded by the same `_fold`, with one public function returning `dhw`, `space`, `defrost`, `idle` or `None`; `pump_signals` calls it. `duty_switch.py` owns the kept-leg rule and only calls the reading. `pump_arbiter.py` and `coordinator.py` carry it, as `defrosting` is carried. One owner per concern, no split.

## 3. Shape

**New optional role** (named in prose; the key beside `CONF_HEAT_PUMP_DEFROST_ENTITY` in `const.py`), wired at every site the defrost role is: `const.py` key and `INPUT_MAX_AGE_MINUTES`, `entry_config.py`, `topology.py`, `inputs.py`, `config_flow.py` (the `entities_pump` step), `strings.json`, `translations/en.json`, `sv.json`, `de.json`, the card's health label in `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`, `docs/configuration.md`.

**Reading** (`pump_signals.read`): two new `PumpSignals` fields, the duty and its start (the state's `last_changed`), both `None` for an unmapped role, an unknown word, or an unreadable or stale entity. `as_dict` gains both.

**One gate (revise 1).** The coordinator hands the observed duty onward only where `ctx._thermal_params.dhw_enabled` holds; otherwise it hands `None`. Sites: a new `ArbiterInputs` field filled beside `defrosting` (coordinator.py, the `ArbiterInputs(` call), and a new `solve_fields` parameter (its caller in coordinator.py). Reason: on an install where the integration plans no hot water it never writes a hot-water mode today, and holding one because the pump charges on its own is behaviour no finding names. The reading still shows in diagnostics. Carry for that install's own question: see section 7.

**Consumers**, all reading the gated duty and acting only when it is not `None`:
1. `with_dhw_under_way` (new parameter, from `solve_fields`): an observed duty decides alone, `dhw_charge_under_way = (duty == "dhw")`; not ANDed with `running`, whose restart fallback is the planned draw, 0 with no plan.
2. `_kept_leg` (through a new `served_leg` parameter passed by `pump_arbiter._share`): before the empty-record return, and only where the written mode gives no single duty (record empty or combined), the current leg is the observed `space`/`dhw` and its age runs from the observed start; the existing keep/need arithmetic is unchanged.
3. `note_mode_write` gains whether the write came from consumer 2 (an **observed-origin** write: the kept duty equals the observed duty and the written mode gave none). Such a leg is recorded with the observed start (not the write time) and a fourth tuple element marking its origin. It ends an open learner episode and opens none (it switches nothing on the pump), so `DutySwitchLearner.mode_write` gets a flag that skips the open; at the base Heating + DHW to DHW opens nothing anyway (`_DIRECTION`), but Heating to DHW would open a `space_dhw` episode mid-charge.

**Observed-leg bound (revise 2).** In `_kept_leg`, an observed-origin leg is kept only while the gated duty still reads that leg's duty, `defrost` or `None` (a defrost interrupts a charge; an unreadable role falls back to the age rule); `space` or `idle` releases it at once. A leg the integration wrote for its own plan keeps today's rule untouched (row m5). Reason: once the pump's own charge has ended, holding DHW only for the remainder of `dhw_min` keeps the compressor off space heating for up to that long with no switch to protect; the minimum leg exists to avoid cutting a running duty, and the role says none is running.

**`_leased` (note r1).** It counts the integration's DHW-only write, as now: `dhw_since` starts at the first pass that writes it, because the lease bounds how long the integration holds a single hot-water mode; the observed-leg bound already ends the pump's own charge's hold.

Data flow, after:

```
coordinator cycle -> pump_signals.read -> PumpSignals(duty, duty_since)
  -> [dhw_enabled gate] -> duty_switch.solve_fields -> with_dhw_under_way -> dhw_charge_under_way
  -> [dhw_enabled gate] -> ArbiterInputs(pump duty) -> _share -> served_leg -> _kept_leg
  -> _mode_for -> _write -> note_mode_write(observed origin) -> rec.leg
```

**Invariants.** Unmapped role, or `dhw_enabled` False: every path is today's, bit for bit (null control). A leg the integration wrote for its plan is never overridden by the observation. An observed start ahead of now holds nothing. No new persistent state: the record stays memory-only.

## 4. Alternatives, and why each lost

- **B, a restart hold**: changes every select install's restart write; the charge began 9 min after the restart write, so it misses 11:54:13Z unless the select held a mode other than Heating + DHW before, which the fixture does not record.
- **C, a baseline Heating + DHW leg as a possible hot-water leg**: 11.9 min old at the cut, past the default `mode_leg_dhw_min_minutes` of 10; misses the case.
- **Return `both` from the kept leg**: reaches every slot `_served` feeds, set-points included, with a duty the plan never chose.
- **Bound every DHW leg by the observation** (not only observed-origin ones): changes m5, the integration's own planned legs, which no finding names.
- **Keep on a DHW-absent install** (revise 1's other option): writes DHW only on installs that never got one; no finding names it.
- **Infer the charge from power or supply temperature**: no threshold separates them on the fixture (12:51 starts at supply 30.2 against a 48.9 tank).

## 5. Sibling sites and the D12 matrix

Enumerators re-run at the fixer's merge base: `grep -n 'SINGLE_DUTY' custom_components/heatpump_optimizer/*.py` (duty_switch.py's keep and pump_arbiter.py's learner context only), `grep -n 'dhw_charge_under_way' custom_components/heatpump_optimizer/*.py` (flag readers, unchanged), `grep -n 'note_mode_write\|rec.leg' custom_components/heatpump_optimizer/*.py` (every reader of the tuple takes the fourth element or ignores it by index), and `grep -rn 'heat_pump_defrost_entity\|CONF_HEAT_PUMP_DEFROST_ENTITY' custom_components tests docs` (a sibling for each, or a reason). Class checks in `dev/audit/config/bugclasses.json` over these modules (`I1`, `N-unreleased-hold`, `N-swallowed-failure`, `N-entry-data-placement`, `N-comment-style`) are answered on the branch. `tools/audit/enumerate.py d12-cells` gains the role as an optional-entity row.

| row | role / hot water | select | expected |
|---|---|---|---|
| m0 null | unmapped | any | identical to base; goldens byte-identical |
| m1a replay | `hot_water` from 11:51:45Z, `dhw_enabled` | Heating + DHW and Heating, no DHW only | 11:54:13Z keeps `dhw`, `_mode_for` gives Heating + DHW (already written, no leg); first pass at or after 11:54:45Z (`no_request`) writes Heating |
| m1b replay | same | offers DHW only | 11:54:13Z writes DHW only, observed-origin leg from 11:51:45Z; first pass at or after 11:54:45Z releases it and writes Heating (not 12:01:45Z) |
| m2 | `hot_water`, then `defrost` | DHW only | observed-origin leg held through defrost under the age rule |
| m3 | `heating` | Heating + DHW, step wants `dhw` | heating kept only if entered from hot water under `heat_min`, else `dhw` passes as an own leg |
| m4 | `idle` / unknown word / stale | any | no keep; flag False for idle, unknown and stale read as unmapped |
| m5 | mapped, any duty | integration's own single-mode leg | today's rule; observation neither keeps nor releases it |
| m6 | mapped | absent (no duty control) | no mode write; flag only |
| m7 | mapped | cooling | `_mode_for` writes nothing; flag only |
| m8 | `hot_water`, `dhw_min` 0 | any | nothing kept (perturbation) |
| m9 | mapped `hot_water`, `dhw_enabled` False | any | gate hands `None`: writes and flag identical to m0 (revise 1) |

Not reached: buffer, secondary/extra heat, mixing valve, emitters, zones read neither the kept leg nor the flag. The control surface is reached only as m6 against the rest.

## 6. Evidence, by file

- **Failing test first**, `tests/features_plan.py`: m1a and m1b from section 1's rows as literals (the fixture is unmerged), asserting the duty `served_leg` returns at 11:54:13Z (`dhw`) and the write at the first pass after 11:54:45Z (Heating), each failing at the base (Heating at 11:54:13Z). Rows m2, m4, m5, m8, m9 as cases of the same check; a `with_dhw_under_way` row (`hot_water`, no planned hot water, running False -> True); a learner row (Heating to DHW observed-origin opens no episode).
- **Finder's harness at both ends (note r4)**: `series` reads recordings only, so it prints the base row above at both ends. The fixed-end figure is the m1a/m1b tests' predicted writes: `dhw` kept at 11:54:13Z, Heating written at the first pass at or after 11:54:45Z on both select shapes. The body states both and that the harness is unchanged.
- **Null control**: m0 and m9 across the suite; `GOLDEN_MODE=drift` shows no fixture moved; `tests/golden/config_flow.json` moves by the new field only (schema, no claim file entry).
- **Mutation targets**: the vocabulary entries, the gate's `dhw_enabled` condition, the `None`-gate in `with_dhw_under_way`, consumer 2's placement before the empty-record return and its combined-mode condition, the observed-leg release condition, the backdating and origin mark in `note_mode_write`, the learner's skip. Run the round's vacuous probe and `tests/mutation_table.py --pin-killed` (inbox NOTE 1).
- Structure ratchet: check `tests/structure.py` before push; ask the owner before any raise.

## 7. Hot files, order, carries

Hot files: `config_flow.py`, `strings.json` and the three translations, `coordinator.py`, `tests/features_plan.py`, `pump_mode.py`, `pump_signals.py`, `duty_switch.py`, `pump_arbiter.py`, the card. The roster entry is widened to `const.py`, `entry_config.py`, `topology.py`, `inputs.py`, `pump_mode.py`, `pump_arbiter.py`, the card and `docs/configuration.md` before the fixer dispatches; `optimizer.py` is not needed. Serial position: no `after`. `duty_switch.py` is shared with design/r11-outside-dhw-approach-learner (7953395ee2): whichever merges second rebases on the other's `_kept_leg` and makes an observed-origin entry open no approach episode, pinned by a test (note r2). Inbox NOTE 2's open PRs on `coordinator.py` and `tests/features_plan.py`: keep edits localized.

The contributor's mode-select history changes one decision: if the select held a mode other than Heating + DHW before 11:42:17Z, the restart's baseline write changed the pump's duty, a separate D16 write-without-target defect (option B's question); if Heating + DHW, this design is the whole fix. Carry: #3529

D12 gap outside this scope: on an install with `dhw_enabled` False whose pump charges hot water itself, the integration's Heating write may cut that charge; no finding names it, so row m9 keeps today's behaviour. Carry: #3529
