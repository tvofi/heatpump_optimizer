Fix review: merge 19c40b7126bc0add9fa9bcfa375561e59991ea34

First review of this branch, all four commits (fd66d19b9e, 62ac147fb9, d991a33243, 19c40b7126). Base 9fdad610; it merges onto main 3080188d without conflict. The harnesses are the reviewer's own (`harnesses/`, output in `numbers/`); `n3.py` borrows one form-reading helper from the author's folder and nothing else. No real heat pump or Home Assistant was used.

## What was measured, main against head

Window texts, run length and fault spacing are set in the scripts, not printed in `numbers/`.

| | Main | Head | Null control |
|---|---|---|---|
| N1, 14,964 random texts against a separate reading of the grammar | 3,478 wrong | 0 wrong, 0 lost on the round trip | texts naming no day still give no weekly form |
| N1, off 05-09 daily over a 06-08 hot-water window | off window ignored, 4.05 kWh hot water | off window held, 1.03 kWh at 04-05, tank 54.6 °C at 06 and 24.6 °C at 08 | the same text with the day-less range last: same plan to the bit |
| N2, true readings in every listed unit (96 flow, 68 power) | 0 refused | 0 refused | 16 kg/s is refused in all eight flow units |
| N2, 24 h closed loop, 16 A, one 65535 W pump reading every 4 h | lowest room 19.09 °C, 1 half-hour over the fuse | 19.39 °C, 0 over | healthy meter: 19.39 °C both |
| N3, first setup submitted as shown with a tank sensor | hot water off, 0 kWh | on, 4.77 kWh | no sensor, a stored no and an unticked box: off both |
| N4, "nan", "inf" and "-inf" to the thermostat | stored | refused, nothing changed | 22 and "22.5" stored both |

## The attacks asked for

- **N1, overlap.** The plan heats the tank just before the off window and leaves the hot-water minimum unmet inside it (20.5 °C short at worst, from a tank at 38 °C, published as the floor breach). That is what main does with the same windows typed in the other order. An options save carrying either window text is then refused with the overlap message; an unrelated save passes.
- **N2, real houses.** The forms take at most 20 kW electrical. With an 18 kW element on the same meter, 38 kW reads as before, and 80 kW on the house meter with 125 A does too. A heat reading of 100.1 to 120 kW is refused; the plan was the same as with it accepted. gal/min and BTU/h are refused on main already.
- **N2, fuse guard with the pump reading refused.** The guard then counts the pump's own draw as other load, as it does today for an unavailable meter. It never exceeded the fuse. With a pump meter in watts labelled kW, 16 A and 1.8 kW of other load, the lowest room temperature is 19.00 °C against 19.43 °C on main, with nearly equal means (20.03 and 20.07). Main gets there by running over the fuse in 8 of 48 half-hours, up to 5.48 kW on a 3.68 kW fuse. With 1.0 kW of other load head is the warmer one.
- **N2, the #4501 check.** The change is right: overflow to infinity still reads "not_numeric", energy keeps its 1e306, and only power and flow past the ceiling now read "implausible".
- **N3.** Quick setup is unchanged with and without a sensor. Reconfigure and the options pages do not use this step. A window kept from the device pre-fill now also suggests "on"; main suggested "off" and dropped it. Someone with a display-only sensor must untick the box; doing so is kept.
- **N4.** A stored nan or inf loads 21.0 and plans as main does, and the next good target replaces it. `set_thermal_parameters` already refuses both. All seven text files carry the message and have the same set of keys.
- **Generality.** No set-up ended worse, with the one trade in the tight-fuse case above.

## Mutation proof

Production put back to main's, the head's tests kept: `features_inputs` 11 red, `features` 6, `config_flow_steps` 1, `features_actuation` 1. Line by line, all red: ceiling in `read_power_kw` 5, in `read_state_power_kw` 4, flow ceiling 3, heat ceiling lifted 2, a ceiling added to the house meter 1, the finite check removed 1.

## Suites

At the head: `features_inputs` 403, `features_actuation` 741 and `config_flow_steps` 1451 pass. On the merge with main: `typing_ruler`, `structure` (no budget raised), `golden`, `features_surface`, `finite_boundary` and `doc_claims` pass. `features` (all 6447) and `entities` pass there too; their first runs, on a crowded box, hit a time limit with no failure printed by `features` and were repeated whole in a clean tree. Not run: `prepr.sh`, the scoped gate, the full mutation table and the browser suite.
Version, manifest, release notes, golden files and claim files are untouched.
BODY.md passes `policy_lint --pr-body` with 0 errors; the red history was not read here (UNCHECKED), and is read once per head before the merge.

## Notes

- Note: body: the author's report does not mention that the architecture score reads dS -0.0014 (`coord_footprint` 2068 to 2070), which the required score check refuses unless the body explains it. All of it is N4's `if` and `raise`. BODY.md explains it and the check then passes. Carry: dismissed: explained in BODY.md
- Note: fuse guard: while the pump meter is unreadable the guard counts the pump as other load and plans less heat than the fuse allows. Main does the same with an unavailable meter. Carry: dismissed: existing behaviour, belongs with row P2 of the prework report for round 13's plan
- Note: release note: windows regained at upgrade, the overlap refusal, and the ticked box for a display-only tank sensor are listed in BODY.md for it. Carry: dismissed: stated in BODY.md
- Note: house meter, PV production meter and recorder history still have no ceiling, as the commit says. Carry: dismissed: rows P2 and L6 of the prework report hold them
- `carry_audit.py check` over the body and this verdict reported 0 finding items and 0 unrouted. It did not recognise the notes above as items, so that is no confirmation of their markers.
