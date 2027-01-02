INCOMPLETE
R13-SETTINGS-TABLE, second reader, from the home's side. Read at 62509fb9bc87593d579d1fb95ffec546b4706e2b. Findings 1 to 4 hold at 9f84a6059ef4801184496210aa911e36d0e7fe6f too: probed again there, except the wizard pages of 3 and the service of 4, whose code is unchanged.
Between the two heads one rule (a commanded valve needs its entity), its texts and one line of docs were added. None of the findings was sent to the builder as a note.
"Probe" means a small call of the real functions, without Home Assistant. "Read" means followed in the code only. No suite and no mutant was run.

## Findings, heaviest first
### 1. A comfort weight v12.0.0 had raised stays raised after the update (probe: v12.0.0's learner, then this head's)
- Who: comfort learning on, a typed weight under 1 (v12.0.0's form took 0.1 and up), and at least one learning step taken in v12.0.0. It needs no act of the person.
- Input: weight 0.5, 14 quiet days in v12.0.0, its stored data given to this head's `ComfortLearner.from_dict`.
- Happens: v12.0.0 stored 1.0, its old lower bound, although the evidence asked for less. This head loads 1.0 and uses it. A fresh install uses 0.5. So the fix of D7-s3-02 (#5397) does not reach the homes that had the fault.
- Path (read): the stored weight is admitted as it is (store_schema.py:306-308) and handed to `from_dict` (coordinator.py:5793), which only clips it to the new range.
- Should: a stored value that is only the old bound gives way to the typed one.
- It wears off with quiet days. Estimate from the run at weight 5, which fell to 3.78 in 14 days: about five weeks. A home with no learning step yet stored 0.5 and is right (read).
- main still has the original fault: a typed 0.5 is used as 1.0 (probe).
### 2. A settings reset removes the typed water limits and keeps the entity they protect (probe, then read)
- Who: a home with low-temperature floor heating whose water set-point entity has a typed limit.
- Input: `space_setpoint_entity` set, unit flow, `space_setpoint_high_limit_c` 38, `flow_heat_c` 35, then `factory_settings` (entry_config.py:699).
- Happens (probe): the entity and its unit stay, the limit becomes none, the heating ceiling becomes 55. Pump duty control goes to off, so nothing is written at first. The harm comes when the person turns it on again.
- Then (read): full planned power writes up to the heating ceiling, now 55 (pump_arbiter.py:751, 760-769). A boost writes the entity's own maximum, up to 70, because only a ceiling other than 55 caps it (pump_arbiter.py:730-740).
- Should: the typed limit stays with the entity. Its help calls it the highest value the pump accepts, and it has no shipped value, which is the change's own rule for what a reset keeps (setting_ranges.py:600-602). Over all settings that rule is missed for two: this limit and `heater_on_power_meter` (probe). The ceiling has a shipped value, so the rule drops it, with the same harm here. The reset page names the unit as kept and does not name the limits.
- main has it too (probe at 33fe6194ce6).
### 3. Quick setup stores one sensor for both tank and loop without refusing it (probe)
- Who: a home with a buffer tank that picks the same sensor in both places in the wizard.
- Happens: the sensors page accepts the pair, because no volume is known yet. Quick setup then stores 500 L and does not ask the judge. The pair is now the faulty one (`standing` names it).
- A page that did ask would pass it too: `tank_read_as_loop` is asked only when one of the two sensors changes, not the volume or the valve.
- Softened by (read): the notice at the first start, and the limit that keeps the reading out of the floor's temperature. The person is told late; the plan is not fed wrong.
- Same gap (read): the wizard's building, thermal and zone pages, and quick setup in the options. Touches D15-s2-80 (#5467). The rule is new in this change; main: not run.
### 4. A silent schedule can still be left capping nothing (probe for the rule, read for page and service)
- Raising the kept share from 0.6 to 1.0 with windows 22:00-06:00 stored: the judge refuses nothing, and the page's own check looks only for a share that is too low (config_flow.py:1745). Entering the windows at share 1.0 is refused. The rule asks only the windows (setting_rules.py, `silent_mode_fraction_uncapped`).
- `apply_schedule` stores silent windows after the comfort band, hot-water and overlap checks only (services.py:932 on, `_refuse_quiet` at 429). At the shipped share 1.0 they cap nothing, and the call answers as applied.
- Not settled: whether raising the share is meant as the way to switch the cap off. Touches D4-s2-02 (#5169). main: not run.

## Suspicions, effect not followed
- The reset also drops what a kept meter is (probe: dropped): the source of power, heat and COP goes to auto, and `heat_meter_sees_dhw`, `heat_pump_cop_sees_dhw` and `no_cooling_circuit` go to off. By the help text, hot-water runs then record no measured COP. A room heat source keeps kind, zone and entities but loses its power, firing and decay figures.
- Wizard with hot water off: a refused minimum is left out and the set-point is stored. Whether the pair is sound when hot water is switched on later was not tried.

## Followed and found right
- Fee catalogue: neither of its 2 rows breaks a rule (probe, rules only), which was the first reviewer's note 4. Service forms: 41 number fields have the setting's own range (probe).
- New valve rule: only the chosen entity can carry the command (coordinator.py:5208-5215), so a home without it is rightly told (read). A combi store answered yes without a store that can serve it gets `combi_needs_store` (read).

## Findings of the group (read unless a probe is named; for none did I check that its test fails without the fix)
- Built: D12-s2-02 #5223, D12-s3-73 #5099, D17-s2-73 #5107, D17-s3-72 #5111, D17-s3-76 #5113, D4-s2-05 #5276, D7-s4-02 #5407. By a count (probe): D10-s2-73 #5172 (15 raised errors, none with fixed English), D4-s2-75 #5325 (each service choice has its words in six languages).
- Built with a gap: D7-s3-02 #5397 (finding 1), D15-s2-80 #5467 (finding 3), D4-s2-02 #5169 (finding 4).
- Partly checked: D17-s3-73 #5147 (the upper ends agree; the form starts the wood price at 0.01, the service at 0), D4-s2-08 #5149 (the texts now point to the card's Setup tab; the tab not opened).
- Built with a leftover: D4-s2-76 #5304. The lower floor's room thermometer (`lower_floor_temp_entity`) still stands under "Heat pump and tanks", in the wizard and in the options, as on main (read in both trees).

## Carries
- Built (read): "Tibber" in the recovery line, VAT and surcharge in `series_error`, wood tank "no" with a new probe, the late valve suggestion with two zones, the reset pairs (but see finding 2). Left elsewhere by the builder: dead weather feed, `peak_miss_sek`, flat-price saving, dead tank sensor value held, class issue #4740.
- Not checked: savings back-fill with weekday comfort at weekends, an emptied number that returns after a refused form, the six texts of #4423, the combi matrix (fresh-water station, wood or solar, radiators, several circuits, modulating pump, no diverter).

## Homes
No home was walked hour by hour. Tried at settings level only: weight 0.5 with learning on from v12.0.0, one sensor in both places through quick setup, typed water limits through a reset, the fee catalogue.
Left: the eight homes with restart, missing sensor, own change and first day; whether each finding's test fails without its fix; everything marked not checked or partly checked; the diffs of docs, zone_flow.py and setup_page.py.
