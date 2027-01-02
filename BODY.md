On a house with a power meter and no heat meter, the learned efficiency walked to its limit when the pump simply drew the power it was asked for: a meter reading 2 % low took the scale to 1.6. Every correction asked for the next one, because such a pump answers with the same share of the ask whatever the plan believes.

The walk is now watched, heating and hot water apart by the plan's split. Once the scale has moved by 35 %, the metered share of the ask must have moved with it. If it has not, the meter only repeats the plan: the scale goes back to the configured one and these intervals teach nothing until that share changes (`plan_echo.py`). Where the plan writes the compressor's frequency that holds from the first interval. Nothing is tried out on the house. A pump that delivers its heating and makes hot water at a power of its own has only the hot water's intervals refused. Finding that puts the scale back to the configured one once, and the heating learns it again.

The efficiency is also asked at the store the heat goes into. The fastest a pump can warm a tank is priced at the water the rise began from, so a stove beside a hot tank is noticed. That holds where the household has answered *Yes* to whether an electric heater is on the power meter; without that answer the limit stays as it was, because an unmentioned element would pass for outside heat (3 kW element: 20 of 72 own charges, 0 on main); and a backup heater's heat is converted at the buffer's own temperature and part load. Two more readers of the pump's heat, the stove detector's and the joined tanks' learner, asked at the outdoor temperature alone and now ask at the buffer. An efficiency map never answers above the Carnot limit or without a number, and a map typed upside down is refused when it is saved.

What changes for a user: on a house as above a learned efficiency that had run away returns to the configured one within days. A map with its rows in the wrong order is named on the options page; one already stored stays in force until it is saved again, so look at the order of its rows once.

Not chosen: an experiment that moved the scale by 7 % and watched the draw. It was built first and an independent reader found ten cases against it. Houses that learn today lost their learning: a pump at its maximum, a fixed-speed pump on a tank, a daily restart, hot water on its own programme. Also not chosen: refusing a map whose COP falls as it gets warmer, since a frosting band does that in a real one.

Left as on main: the walk reaches up to 55 % before it is undone. Of 200 homes drawn by the review (real coordinator) one is worse than main by more than 0.02 in its mean error, home 50123 (0.228 against 0.125): an on/off pump on flat heating asks that the heat-ask probe, after the scale goes back, no longer asks; a new install of that kind on main ends the same. One accepted price: where both duties draw what they are asked, the review measured 0.061 with one watch and 0.106 with two (main 0.356); this head reads 0.101 there. After an update that finds a run-away scale, the house loss learned beside it is relearned over a few days, and the review measured the rooms up to 21.8 C for 20.8 at -7 C during one or two of them (a right loss beside a scale of 1.6: up to 22.3 C).

For R13-LEARN-EVIDENCE, which changes `_interval_space_power` too: its `return 0.0` for a pump at rest and the `draw_with_element_kw` in the last line here are both needed, and its table of what starts over together names neither `measured_cop/echo` nor `echo_hot` yet.

Closes #5116
Closes #5133
Closes #5256
Closes #5257
Closes #5274

## Head

`e48c4505efe2e2c88e7d4ac713ec2c8d7e41aa00`

## Mutation proof

The ledger rows this diff adds (77 under `killed_by`, 3 under `survivor_triage`) leave `tests/mutation_table.py --scope changed --max 0` passing. The rows of the lines the two watches rewrote were recorded with `--pin-killed --scripts tests/features_model.py` (8 sites, 8 killed).

Two checks for the review's findings. The home with its own hot water power, a winter, a summer and a winter: at `3facc7a1c2a6` the scale ends the three seasons at 0.887, 1.0, 1.0 (red), here at its true 0.9 in both winters. The learner's own steps between two readings of the watch: green here, red with `self.measured_cop.echo.last = ...` deleted (the watch restarts, 1 row for 61).

## Null control

At this head against `origin/main` `463533c559bf`. `dev/audit/harnesses/r13_cop_learner.py --null` on both trees, then `--compare`: nameplate, map, heat meter, no meter and a pump that delivers the heat moved in 0 of 48 houses each; a pump that draws what it is asked, the arm the change is for, moved in 48 of 48. The review's 18 homes with a right scale (on/off and modulating; power meter, heat meter, COP sensor; 25 days with restarts): stored data, scale path and interval power equal, but for the watch's own records, 18 of 18; 96 plans equal, 96 of 96.

Stored data: a store written here loads in v12.0.0 with its scale and sample count unchanged, the two watch records dropped (`emitter_output` differs there too when v12.0.0 reads its own store). A one-watch record of `3facc7a1c2a6` reads here byte for byte into the heating watch.

## Figures

Main first, this head second. The review's probes, kept on `probe/pre-t-review-r13-cop-learner-final`, at `463533c559bf` and at this head:

- `home13.py 100 112` (hot water 2.4 kW of its own, true 0.9, 12 seeds): mean error 0.015 and 0.002; none worse by more than 0.02 (with one watch 0.105, 12 of 12 held at 1.000)
- `t50023.py`: 0.055 and 0.032
- `p24_summer_after_a_winter.py own 0.6,2.0 0.8 0.05 2 60 4`: all four homes end the last winter at the true scale (0.80), as on main
- `own_homes.py 0 60`: 0.083 and 0.040; none worse by more than 0.02
- `random_homes.py 50000 50200 real`: power-led heating alone 0.523 and 0.048, beside own hot water 0.392 and 0.057, both power-led 0.356 and 0.101; every other kind as main or lower, to 0.001; one home worse by more than 0.02 (50123, above)
- Measured at `3facc7a1c2a6` and not re-run here, the finders' harnesses for #5133 #5256 #5257 #5116 #5274: 11.67 and 0.00; 1.61, 1.89 and 1.00, 1.00; 1.29 kW and 0.00; 2 and 0; 1.26 and 1.00
- architecture score, `Architecture score: dS +0.0035`: `python3 tools/audit/archscore/score.py --diff origin/main`
- structure ratchet, no budget raised (`class_excess_loc`, `max_class_loc`, `module_excess_loc` recorded lower): `python3 tests/structure.py`

## Red checks

n/a: no check has run on this head; the red history was not read in this box and is read once per head before the merge.

Run whole at this head: `features_model`, `structure`, `doc_claims` (493) and `entities` (3527) pass, and the mutation table above. The other scripts of the gate were not run after the merge of main.

## Forward-carry

Carry: R13-SEAM-LEARN-EVIDENCE (`dev/programme/rosters/wave-r13-groups.json`) -- start the learned house loss over together with the COP scale the watch puts back; the review's closed loop peaked at 22.3 C without that and 21.3 C with it, at the same cost.
Carry: R13-LEARNER-LAWS (`dev/programme/rosters/wave-r13-groups.json`) -- after the scale is put back, the heat-ask probe of home 50123's kind answers "does not follow" and never asks again (0.150 against 0.219 over 20 seeds, from the review).

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
