# Design note: R11-OUTSIDE-DHW-EVIDENCE (outside issue #4243, nickles-lee)

Base `86376ab448247b5e178948834d01d488c32c617a` (origin/main; no predecessor, `after` none, so code read there).
Evidence: `dev/audit/intake/4243/TRIAGE.md` and `dev/audit/intake/4243/repro_echoed_mode.py` at `b386d08b3dd78714b2999e5f19b1996f0b07c62b`.
Revision 2, answering `design-verdict/r11-outside-dhw-evidence` at `145297671c8468bda8912550b1641c64538399ac` (section 8).
Re-measured at base: harness `VERDICT mode_alone_decides=yes control_flat=no-rise`, exit 0; `--mode-heating` gives `no`/`space-instead`, exit 1.

## 1. Owning seam

Concern: *what one arbiter pass counts as "the pump is making hot water", and what a step closes on.*
Owner: `custom_components/heatpump_optimizer/duty_ledger.py` (pure; holds the precedence rule and the verdict).
Callers / readers only: `pump_arbiter.py` `_observe` (reads the entities, passes readings in);
`inputs.py` (two new module-level readers beside `read_setpoint`, the existing entity-read edge, fixer step 17).
`hold`, `supply_hold.py` and `pump_mode.py` are not changed (section 4). One owner; no split.

## 2. Shape

**Readers (`inputs.py`), new, plain functions of `hass` and an entity id:**
- *hot-water evidence of the DHW set-point entity*: `bool | None`. Only a `climate` entity answers; any other domain,
  or state `unavailable`/`unknown`/missing, is `None`. Attribute `hvac_action` present and not `None`:
  `heating` is `True`, `idle` and `off` are `False`, any other action is `None`. No `hvac_action`: state (the HVAC mode)
  `off` is `False`, any other mode is `None` (an enabled DHW thermostat is not a running one).
- *select reads back*: `False` exactly when the state's attribute `assumed_state` is `True`; otherwise `True`.

**Precedence (`duty_ledger.py`, new pure function), per pass:**
evidence = climate reading if not `None`; else, if the select reads back, `mode == MODE_DHW` exactly as today
(an unresolved or absent select stays `False`); else `None`.

**`observe`**: `dhw_mode: bool | None` (the evidence) plus a new keyword `dhw_echo: bool`, the select's state is
`MODE_DHW` exactly as `_observe` computes `dhw_mode` today, readback or not. Row gains `dhw_read` (any pass with
evidence not `None`) and `dhw_echo` (any pass `True`); `dhw_mode` stays "any pass `True`"; `dhw_last` takes
`evidence is True` so `dhw_min` keeps its meaning. The open row is in memory only (`arbiter_record.py` persists closed
rows, and `step_verdict`'s returned keys are unchanged), so no store migration.

**`_actual(row, rose, planned)`, measured and ran** (unmeasured and idle branches as today):
1. `dhw` on a tank rise or `dhw_mode`; 2. else `space` when `dhw_read`;
3. else (kind unread) on a planned `dhw`/`both` step: `None`;
4. else (kind unread, planned `space`, `idle` or `None`): today's rule on the echo, `dhw` if `dhw_echo` else `space`.
Branch 4 keeps every non-hot-water step's `actual` and verdict as at base, whatever the select (verdict point 1).
**`step_verdict`:** passes `planned` to `_actual`; at `actual is None` (only branch 3 or unmeasured), a measured run
on a `dhw`/`both` step whose tank was read at both ends and did not rise closes `no-rise`; every other such step closes
`unknown`, as an unmeasured step does today. A hot-water step is never `delivered` on the write alone.

```
pump_arbiter._observe ──read──> inputs: climate evidence, select reads-back, select state (resolve)
        │ evidence = duty_ledger.<precedence>(climate, mode==DHW, reads_back)
        └──> duty_ledger.observe(…, dhw_mode=evidence) ──step edge──> close ──> step_verdict
```
Invariants kept: a tank rise makes `actual` `dhw` on any step; a flat tank at both ends closes a `dhw`/`both` step
`no-rise` whenever the kind is not read as `space` (today: whenever `actual` is `dhw`); a `space`/`idle`/baseline step
closes exactly as at base when no climate evidence exists (branch 4 is today's formula over today's bool);
`VERDICTS` unchanged; a readback select with no climate evidence makes `dhw_read` true on every pass, so branches 1-2
are today's formula and no step changes.

**Disagreement:** the climate overrules the select, because it is the device's own reading and the select may be the
optimizer's write; a tank rise overrules both. On a `space`/`idle` step climate evidence also decides (rows 5-6, 11):
climate `heating` on a planned `space` step closes `dhw-instead` where today it is `delivered`; that change is the
finding's own mechanism (the select reads space because the optimizer wrote it) seen from the other side, and is
red-tested, not incidental.

## 3. Question 2 – a select with no readback, and the hold

Recognition is `assumed_state`, verified in Home Assistant source, not a stub (class P11):
2025.12.0 `components/template/entity.py` sets `_attr_assumed_state` from `optimistic`, and `helpers/entity.py`
publishes `ATTR_ASSUMED_STATE` when true; at the `hacs.json` floor 2025.6.0 `components/template/select.py` line 148
sets it. The ESPHome integration sets it only on cover, lock, switch and valve, never on a select, so the reporter's
firmware-template select is **not** recognisable from its state. Real-instance confirmation is not done here; the fixer
adds a `tests/ha_contract.py` contract for the attribute name (and the floor name if the HA constant is imported).
The reporter is covered by the climate instead: its `off` overrules the echoed `DHW (Hot Water)`.

**The hold is unchanged.** On an echoing select its mode comparison still catches a person's or automation's edit
(the select shows it) and can never raise *the pump does not hold a write*, so no repair it cannot clear exists today
or is added. `supply_hold.py`'s cooling-return check has the same blind spot and raises nothing on it. The docs state
the blind spot.

## 4. Alternatives, each lost on the code

- *New hot-water-running entity key:* an options-flow key, `strings.json` plus five translations, a D12 axis; the
  reporter's DHW climate is already the configured `dhw_setpoint_entity`, and no install reported needs it. Re-cut
  if an integration exposes only a binary sensor.
- *Declaration "the mode select has no readback":* the same key cost, and it closes only the residual below.
- *Hold checks the mode against the climate:* `hvac_mode` is an enable, not the select's mode; a DHW thermostat the
  user turned off would raise a repair the optimizer cannot clear. Refused by the brief's "never a repair it cannot clear".
- *Climate `heat` as positive evidence:* an enabled thermostat on a satisfied tank would score space runs as hot water.

- *Every unread-kind step `unknown` (revision 1):* moved `space` steps from `delivered` and `idle` steps from
  `space-instead` to `unknown` on an `assumed_state` select with no climate evidence, a regression the brief does not
  ask for (item 3 names only hot-water steps); branch 4 keeps them.

**Residuals, named:** (a) an ESPHome optimistic select with no climate `off`/`hvac_action` and the tank read at one end
still closes on the write. Remedy in the docs: the tank sensor (both ends then decide). (b) On an `assumed_state`
select with no climate evidence and one tank end, a `space` step on which the pump made hot water by itself still
closes `delivered` (branch 4, as today); the tank at both ends catches a rise. Docs name it with (a).

## 5. Sibling sites and the D12 matrix

Sites: `grep -n '_slot_state(inp, "mode")\|heat_pump_mode_entity' custom_components/heatpump_optimizer/*.py`.
`_observe` in scope; `_observed`/`hold` and `supply_hold.py` unchanged (section 3); `cooling_mode` and
`pump_signals.py` read the user's own season, which an echo does not falsify; `_mode_for` reads `options` only;
`_pass_record` stores the raw state in `draw_range.py`'s `PassRecord.mode`, outside `run_key`, no verdict: out of scope.
Class checks over the call: N-staleness — the climate reader has no age gate, availability is its freshness channel
(an on-change DHW thermostat's mode stands for days); P11 — above. Buffer, extra heat, mixing valve: not reached.

| # | mode slot | DHW set-point entity | tank | today | after |
|---|---|---|---|---|---|
| 1 | readback select | number / absent / water_heater | both ends | tank, then mode | unchanged (**null control**) |
| 2 | readback select | same | one end | mode decides | unchanged |
| 3 | `assumed_state` select | same | both, flat / rose; `dhw`/`both` step | no-rise / delivered | verdict unchanged; `actual` None on flat |
| 4 | `assumed_state` select | same | one end; `dhw`/`both` step | the write decides | `unknown` |
| 4s | `assumed_state` select | same | any; `space` step ran | delivered (dhw-instead on rise) | unchanged (branch 4) |
| 4i | `assumed_state` select | same | any; `idle` step ran | space-instead (dhw-instead on echo or rise) | unchanged (branch 4) |
| 4b | `assumed_state` select | same | any; baseline / not measured / not ran | baseline / unknown / idle-based | unchanged |
| 5 | any select | climate `off`, no action | one end | the write decides | not hot water: `space-instead` on a dhw step |
| 6 | any select | climate with `hvac_action` | one end | the write decides | the action decides |
| 7 | none (GCHV gating) | number | any | run reads `space` unless rose | unchanged |
| 8 | any | climate unavailable / `heat` with no action | one end | as 2/4 | falls to the select rule (2 or 4) |
| 9 | `assumed_state` select | any | – | hold never repairs | unchanged, documented |
| 10 | Heating + DHW | none | one end | `both` step delivered on any run | readback: unchanged; assumed: `unknown` |
| 11 | any select | climate `heating` action | one end; `space` step ran | delivered | `dhw-instead` (climate decides) |

Null control: unconfigured new behaviour = a non-climate DHW set-point and a select without `assumed_state`; every row
as today. Rows 4s, 4i, 4b are a second null control: `assumed_state` with no climate evidence changes only `dhw`/`both`
steps. No golden carries ledger rows (`grep -l '"verdict"' tests/golden/*` is empty), so goldens are byte-identical
and no claim file is touched.

## 6. Evidence plan, by file

- Failing test first: `tests/block_duty.py` (holds the ledger cases): rows 4, 5, 6, 8, 10-assumed, 11 against base,
  red; rows 1, 2, 3, 4s, 4i, 4b, 7, 10-readback as the null control, green before and after. Row 4s and 4i each
  cover rose, flat both ends and one end, so the verdict's flat-tank case is pinned on `space`/`idle` steps.
- Finder's harness: `repro_echoed_mode.py` lands with the fix and gains `--climate off|heating` and `--assumed`,
  routed through the precedence function; at the fix the default arm (row 2) still prints `mode_alone_decides=yes`
  (the null control), `--assumed` and `--climate off` print `no`.
- Mutation targets: the precedence function's three branches; `_actual`'s branches 2, 3 and 4 and branch 3's
  planned-kind test (mutating it to all steps reddens 4s/4i; deleting it reddens row 4); the `no-rise` branch at
  `actual is None`; `dhw_echo`'s fold in `observe`; the reader's `hvac_action` and `off` branches; the reads-back predicate.
- Goldens: `GOLDEN_MODE=drift` must show none.

## 7. Hot files, order, carries

Hot: `duty_ledger.py`, `pump_arbiter.py` (`_observe` only), `inputs.py`, `tests/block_duty.py`, `docs/configuration.md`.
**PR 1 (docs, first):** a section under `docs/configuration.md` "Pump duty control" (heading at line 679), linked from
the existing table rows for the operating mode and the DHW set-point entity: the select vocabulary from
`pump_mode.py` `MODES`, the room-thermostat climate as an indoor space set-point, cooling left alone with
*No cooling circuit* off, the echo caveat with the tank sensor as the remedy. **PR 2:** the code above, its docs
update of the caveat, the D12 matrix. No p1/p2 grader split. Carries owed or received: none. The pump-side DN 22
stall is not built.

## 8. Revision 2: the verdict's point

Point 1 (`product-tradeoff-regression`, revision 1 design.md:32, :41, :89): accepted as a defect of revision 1. Fix
taken is the verdict's first option: `_actual` takes `planned`, and the unread-kind `None` is branch 3, `dhw`/`both`
steps only; `space`/`idle`/baseline steps use branch 4, today's formula over the raw echo bit `dhw_echo`, so their
`actual` and verdict are unchanged on an `assumed_state` select, flat tank at both ends included. The false invariant
("two tank readings overrule every mode or climate reading") is replaced by the stated ones in section 2. Matrix rows
4s, 4i, 4b and 11 added; `tests/block_duty.py` red/green list and mutation targets extended (section 6). The
alternative of moving space and idle steps too is recorded in section 4 with why it lost. Nothing else in revision 1
moved; the reviewer's held points stand.
