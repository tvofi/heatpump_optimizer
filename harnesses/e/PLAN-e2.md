# e2: what was built and what stays open

Built (branch e2): one ceiling per quantity in inputs.py, applied after unit conversion in
`read_power_kw`, `read_state_power_kw` and `read_flow_kg_s`: house 100 kW, thermal 100 kW, pump 60 kW,
room sources 60 kW, flow 15 kg/s. Export (negative) admitted.
Open: a 65535 W house or thermal reading (under 100 kW; options below); `setup_history.py:153`
(history parse, no ceiling); PV production meter (no ceiling); E4 solar.
The text below is the analysis written before the build.

# PLAN e2: absurd power readings (not built)

## Why stopped
"A bound no real house exceeds" and "refuses 65535 W" cannot both hold for house power.
The options flow admits a 125 A main fuse (config_flow.py `_number(0, 125, 1, 'A')`, 1 or 3 phases):
3 x 230 V x 125 A = 86 kW, above 65.5 kW. A fixed house ceiling below 65535 W is a choice to refuse a
configurable install. That choice is the owner's.

## (a) The existing mechanism
`INPUT_PLAUSIBLE_RANGE_C` is applied only in `InputReader.read`, to the value before power conversion
(the number is still in W or kW), so a power row in that table would be wrong. Its keys are temperature
slots: `tests/setup_check.py tables_are_complete` demands a setup_check rule for each, and
`setup_history.py:70` applies it to recorder history.
On refusal: `value=None`, `problem="implausible"`, recorded in `InputHealth`.
Power is converted afterwards in two places: `InputReader.read_power_kw` (inputs.py `_converted`) and
`state_power_kw` (also used by `read_state_power_kw` and `setup_history.py:153`). A power bound has to sit
in both. It is a new check, not a new row.

## Consumers of a missing reading (read, not driven)
| consumer | on None | verdict |
|---|---|---|
| coordinator `_track_realised_peak` (~6076) | house -> pump meter -> commanded | records a lower peak; safe |
| coordinator `_power_headroom` (~6304) | house -> pump meter -> planned | OVERSTATES headroom: baseline load invisible. A refused real high house reading is the unsafe direction for a fuse |
| `_detect_immersion` / `immersion_over` | not over | two-sample latch: a refused sample counts towards clearing |
| `_accumulate_energy` | planned kW booked | acceptable |
| `_record_accuracy` sample, delivered ratio (defrost) | None, skipped | safe |
| COP: `cycle_elec_kwh` | electric counter step | safe |
| `draw_range.fold`, `_observe_frequency`, house-learner split (~3567) | skipped | safe |
| `cycle_draw` | mean closes to None | safe |
| `running_signal`, `quiet_windows`, `pump_arbiter` ~635 | no reading | safe |
| pv production step 0 | forecast stands | safe |
| `external_heat` commanded/measured | falls to commanded | safe |

## (b) Bounds
- Heat pump meter: nameplate option is 1..20 kW electrical; an immersion element on the same meter adds
  perhaps 9-18 kW. A fixed 60 kW is over twice any such total and refuses 65535 W and 0xFFFFFFFF.
  Not derived from the entry's nameplate: it is a suggested value the user may never have set.
- House meter, options:
  1. Fixed 60 kW (3 x 230 V x 87 A). Refuses a real draw on 100/125 A supplies.
  2. From the entry: `main_fuse_amperes` set -> 1.5 x fuse kW (125 A gives 130 kW and then admits 65535 W,
     correctly, since it is possible there; 63 A gives 65.2 kW, refuses it by 0.3 kW: use 1.3, 56 kW);
     unset (the default, 0) -> 100 kW, which admits 65535 W. Closes E2 only for entries with a fuse set.
  3. Refuse the register sentinels by value (65535, 4294967295, 32767 in the unit reported), plus 1000 kW
     for unit faults. No claim about houses; misses other spikes. Recommended with option 2.
- Negative (export) stays admitted: bound the upper side only. A large negative (-32768 W) still raises
  headroom above the limit and is not covered by any option above.

## Seams if approved
const.py (bounds); inputs.py (`read_power_kw`, `state_power_kw`, one helper). Test: tests/features_inputs.py.
Option 2 needs `self.config` in `read_power_kw`; `state_power_kw` has no config, so its callers pass the
bound or keep the fixed one.

## E4 solar: not "one more row"
A table row needs a setup_check.py rule (third module), applies temperature semantics in setup_history,
and checks no unit: a lux value under 2000 would still pass. Proposed separately: in inputs.py refuse a
solar reading whose unit is not W/m2 and whose value is outside (-50, 2000), with setup_check listing it
as not judged.
