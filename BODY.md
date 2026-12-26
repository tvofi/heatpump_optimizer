One new number setting, "Allowed drop below the minimum at night" (`night_min_offset`, K, 0 to 3 in steps of 0.1, default 0.5, today's behaviour), beside the minimum temperature in setup and options, six languages. No migration and no stored version change. The constant 0.5 in `OptimizationConfig.get_temp_bounds` is replaced by the setting, read there only; the widened-floor 15 C clamp uses the same value.

Base: 1a1ffae66528975692628821187f5be7e50d9f2c (batch D2 candidate, not yet in main). probe/d2-gate has since moved to ca2af75a9d; a merge-tree of it with this head is clean, but nothing below was re-run on it. Merge main once D2 lands and re-run.

Owner question (pending): the form already refused a night comfort temperature under the MINIMUM (comfort_outside_band). That refusal is unchanged; only a night temperature under the night LIMIT now gets its own message (night_below_limit). A night temperature between the limit and the minimum is still refused. Should it be allowed?

Release note: How far the house may fall below the coldest acceptable temperature at night is now a setting (0.5 K unless changed).

Readers of the night limit, all through `get_temp_bounds`: the solve's bounds (optimizer.py, including each zone group, whose configuration carries the field), the room margins (rooms.py), the holiday setback (slot_drivers.py), the curve-comfort tracking floor (coordinator.py). Diagnostics shows the key through its live `config` view. The card shows no night floor (it reads `min_temperature`), so it is unchanged. `_power_to_setpoints` maps between `min_temp` and `max_temp`, not the night limit: unchanged.

Rules and constants added:
- `DEFAULT_NIGHT_MIN_OFFSET = 0.5`: the previous literal; without it default installs would change.
- Selector 0..3 step 0.1 K: the brief's range.
- `night_below_limit`: the plain message the brief asks for; without it the older band sentence is shown. It does not change which saves are refused.
- `round(..., 2)` on the limit: 19 - 0.1 in binary must not call 18.9 below the limit.

## Head

3721011e6220c5e4a4a92e7bb10b6c9ba0c3cdbf

## Mutation proof

Hand mutants, each restored, `tests/features_model.py` (2 checks fail there at base too):
- `under` uses 0.5: red "the night floor is min_temperature less night_min_offset", "a widened night floor stops ... at a 1 K offset", "a holiday setback below the night floor still wins at a 3 K offset".
- widened floor back to `- 0.5`: red "a widened night floor stops ... at a 1 K offset".
- `night < night_limit` to `<=`: red "from the night limit up to the minimum ... comfort_outside_band", "a night temperature on a limit that rounds in binary (19 - 0.1) is not below it".
- `night_min_offset=` dropped from `from_mapping`: red "the night floor ...", "every zone group's configuration carries the house's night_min_offset".

The CI mutant list also draws a CONST_SWAP of the rounding digits (2 to 3), which is equivalent for 0.5/0.1 step inputs: unpinned, disposition equivalent.

## Null control

At the default, day is `min - 0.0` and night `min - 0.5`, the same floating operations as before. `tests/env_drift.py --all 1a1ffae665` moved only `config_flow` (the new field); every plan fixture was byte-identical or did not move.

Combination matrix (D12): the setting enters only through `get_temp_bounds`, a comfort bound.

| axis | how it is served |
|---|---|
| one zone, two zones / zone groups | every group's configuration carries the field (test) |
| emitter kinds, valves, stores, heat sources, actuators | none reads the setting; they consume the bounds. Unchanged |
| hot water | own limits; unchanged |
| heating / cooling | floor only; the maximum is not touched |
| optional sensors | not read; mold floor applies on top as before |
| modes: economy widening, open window, away, holiday | same order as before, at 0 and 1 K (tests on the widened clamp and holiday) |
| setup, options, services | setup temperature step and options comfort page carry the field; no service writes it |

Not done: no independent-plant before/after per matrix row for non-default values. At the default the rows are identical by construction; a user-chosen value moves the night bound by that amount.

## Figures

- scoped gate on 9ff7b179: `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=1a1ffae665 ./tests/run.sh` had red scripts; the later commits fix the ones below as mine.
- structure: `python3 tests/structure.py` class_excess_loc base +109 over budget, head +111; module_excess_loc base +322, head +331. No budget raised or re-recorded.
- typing: `python3 tests/typing_ruler.py` reports 3 errors, none on a changed line, the same 3 with mypy on the base.
- architecture score: not measured. `python3 tools/audit/archscore/score.py --diff 1a1ffae665`, and `vector.py` on the base tree alone, were killed for lack of memory on a 15 GB box.

## Red checks

- `structure` (class_excess_loc, module_excess_loc): red at base; this change adds 2 and 9 lines. Not paid: a new setting needs its constant, key, field and bound lines, and a raise needs the owner.
- `typing_ruler`, comment ratchet in `doc_claims`, the feature scripts and `entities`: the failing check names after the fixes are all in the base run of the same scripts.
- `optimality` (3 checks) and `stress` (memory peaks): not run on the base; plan fixtures did not move, so judged inherited, unverified.
- The older night-comfort checks, the exception-key census, the one-home doc rule and the D6 header counts were red from this change and are fixed; the cheaper detector is the scoped script itself, run before handoff.
- `arch_score_head`: ended without a summary (exit 247); unverified.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
