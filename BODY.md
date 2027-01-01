Four small faults that let a wrong value or a dropped window reach the plan. Each is repaired where the value is read, one commit per fault.

- **A time window without a day, typed before a window with a day, was dropped on all seven days.** `06:00-08:00, weekend 09:00-10:00` gave Monday to Friday no window at all. `parse_weekly_windows` now gives a range without a day to every day wherever it stands. The same parser reads the hot-water, silent and pump-off windows.
- **An impossible heat, flow, pump-power or room-source reading was believed.** `InputReader` now refuses a reading past its ceiling as it refuses an impossible temperature: no value, problem "implausible". The ceilings are 100 kW for a heat meter, 60 kW for the pump meter and the room sources, and 15 kg/s for a flow meter, judged after unit conversion. The house meter has none, because without its reading the fuse guard counts no other load.
- **The first setup's Hot water page, submitted as shown after a tank sensor was chosen, stored hot water as off.** The page now suggests what the answers held already plan.
- **A target temperature that is not a finite number was accepted.** `async_set_target_temperature` refuses it before the live config, the comfort learner or the entry options take it. The message is in all seven text files.

What changes on an existing install, for the release note:

- A stored text of the first shape regains its hours, pump-off windows included. Where a regained pump-off window covers a hot-water window, the pump stays off in it: the tank is heated just before, and the hot-water minimum is not held inside. An options save that carries either window text is then refused with the existing overlap message until one of them is changed. Unrelated saves still pass.
- A text already saved through the card or `apply_schedule` lost its window at that save and is not restored: look at your windows.
- A meter whose unit is wrong now shows as a problem on the input-health sensor, and the estimate falls back to electricity times COP.
- Someone who chose a tank sensor in first setup only to display it unticks the box, which is shown ticked.

No issue is closed; leaves #3744 open. This branch does not contain the Off-restores change (ab997709dd1fe8b33223c3092734f4e1debccb07): neither is an ancestor of the other.

## Head
d8512edaa3f76a0deb2d0f4517448ffc1d2e64c0

## Mutation proof

Each production file put back to main's, the head's tests kept:

- `inputs.py`: `tests/features_inputs.py` red. Line by line, red each time: the ceiling in `read_power_kw`, the ceiling in `read_state_power_kw`, the flow ceiling, the heat ceiling raised to no limit, and a ceiling added to the house meter.
- `dhw_schedule.py`: `tests/features.py` red.
- `config_flow.py`: `tests/config_flow_steps.py` red on "tank sensor, untouched".
- `coordinator.py`: `tests/features_actuation.py` red on the non-finite thermostat target; red too with only the new `if` removed.

## Null control

- The pump-off text with the day-less range typed last, which main reads correctly, gives the same plan to the bit as the same text typed first does here. On main the text typed first gives the plan of no pump-off window.
- True readings up to the largest set-up the forms take (20 kW nameplate with an 18 kW element, 125 A on three phases with 80 kW on the house meter) read the same on main and here. So do 164 ordinary readings spread over every listed unit of power and flow.
- No tank sensor, a stored "no", and an unticked box store hot water as off, as on main. A finite target is stored as on main.

## Class enumeration

`grep -rnE 'normalize_power_kw|normalize_flow_kg_s|state_power_kw' custom_components/heatpump_optimizer --include=*.py` lists every place that turns a power or flow state into a number. Through the reader, and so under the ceilings: the pump, heat, flow, house-flow and room-source slots. Without a ceiling here, each as on main: the house meter (its ceiling needs the headroom figure made safe first), the PV production meter, the recorder history of `setup_history.py`, the statistics of `scenario_offer.py` (bounded there) and the on/off threshold of `external_heat.py`.

## Combination matrix

| set-up | fault | outcome against main |
|---|---|---|
| fuse guard, house and pump meter, 16 A and 25 A | one 65535 W reading every four hours | warmer, and no half-hour over the fuse where main has one |
| the same | pump meter in watts labelled kW | no half-hour over the fuse; as warm, except below |
| the same, 16 A with 1.8 kW of other load | pump meter in watts labelled kW | lowest room temperature 0.43 °C lower, equal mean; main is over the fuse in 8 of 48 half-hours |
| fuse guard, pump meter only | 65535 W | reads missing; never planned over the fuse, and the headroom figure uses the planned power |
| hot water with and without a tank sensor; quick setup; device pre-fill | the setup page submitted as shown | on where the answers plan it, off otherwise |

## Figures

The review's runs on the commit before the ledger and test commits, except features_inputs, re-run at this head; the last three are on the merge with main 3080188d. Production code is unchanged since the review.

- features_inputs, 406 checks pass: `python3 tests/features_inputs.py`
- features_actuation, 741 checks pass: `python3 tests/features_actuation.py`
- config_flow_steps, 1451 checks pass: `python3 tests/config_flow_steps.py`
- features, 6447 checks pass: `python3 tests/features.py`
- no structure budget is raised: `python3 tests/structure.py`
- no golden fixture moves and no claim file is touched: `python3 tests/golden.py`

The changed-scope mutation table leaves no unpinned site: `python3 tests/mutation_table.py --scope changed --base 9fdad610b6dde673db474719a0c1ba8b0383131c --max 0`. Not run: the scoped gate, the full mutation table, the browser suite, and any CI. No real heat pump or Home Assistant was used.

## Architecture score
`gate.py` at the merge with main: `Architecture score: dS -0.0014`.

- `coord_footprint` 2068 -> 2070: the new refusal in `async_set_target_temperature` is an `if` and a `raise`. It stands in the coordinator's method because that is the one write every thermostat call passes, ahead of the live config, the learner and the options; the method's single-use alias went to pay part of it.

## Red checks
- `mutation`: the reviewed commit left stale pins and unpinned sites in the mutation ledger, which `tools/pr/prepr.sh` refused. The ledger is now up to date, with boundary checks added to `tests/features_inputs.py` for the survivors. The cheaper detector is the `ci predict` step of `prepr.sh`, run before the handoff; it exists, so nothing new is built.

## Forward-carry
none

## Friction
`none`

## Contribution licence
- [x] I certify the three points of the contributing guide's licence section.

Third-party: `none`
