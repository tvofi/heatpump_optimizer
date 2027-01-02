On a house with a power meter and no heat meter, the learned efficiency walked to its limit when the pump simply drew the power it was asked for: a meter reading 2 % low took the scale to 1.6. Every correction asked for the next one, because such a pump answers with the same share of the ask whatever the plan believes.

The walk is now watched. Once the scale has moved by 35 %, the metered share of the ask must have moved with it. If it has not, the meter only repeats the plan: the scale goes back to the configured one and these intervals teach nothing until that share changes (`plan_echo.py`). Where the plan writes the compressor's frequency that holds from the first interval. Nothing is held back and nothing is tried out on the house, so a pump that delivers the heat learns exactly as before.

The efficiency is also asked at the store the heat goes into. The fastest a pump can warm a tank is priced at the water the rise began from, so a stove beside a hot tank is noticed. That holds where the household has answered *Yes* to whether an electric heater is on the power meter; without that answer the limit stays as it was, because an unmentioned element would pass for outside heat (3 kW element: 20 of 72 own charges, 0 on main); and a backup heater's heat is converted at the buffer's own temperature and part load. Two more readers of the pump's heat, the stove detector's and the joined tanks' learner, asked at the outdoor temperature alone and now ask at the buffer. An efficiency map never answers above the Carnot limit or without a number, and a map typed upside down is refused when it is saved.

What changes for a user: on a house as above a learned efficiency that had run away returns to the configured one within days. A map with its rows in the wrong order is named on the options page; one already stored stays in force until it is saved again, so look at the order of its rows once.

Not chosen: an experiment that moved the scale by 7 % and watched the draw. It was built first and an independent reader found ten cases against it. Houses that learn today lost their learning: a pump at its maximum, a fixed-speed pump on a tank, a daily restart, hot water on its own programme. Also not chosen: refusing a map whose COP falls as it gets warmer, since a frosting band does that in a real one.

Left as on main: the walk reaches up to 55 % before it is undone, and beside hot water made at the pump's own power the scale can swing between 1.0 and 1.6 through a summer. Of 480 random homes one is worse than main by more than 0.02 in its mean error (0.216 against 0.184): an on/off pump asked for its maximum four times in five, which main leaves at the limit of 1.6 and this at 1.0, its true scale being 1.3. After an update that finds a run-away scale, the house loss learned beside it is relearned in about three days; in a simulated house at 0 and -7 C one of those days peaked 1.2 to 1.5 C warmer than on main, and from then on it runs as a newly set up one.

For R13-LEARN-EVIDENCE, which changes `_interval_space_power` too: its `return 0.0` for a pump at rest and the `draw_with_element_kw` in the last line here are both needed, and its table of what starts over together does not name `measured_cop/echo` yet.

Closes #5116
Closes #5133
Closes #5256
Closes #5257
Closes #5274

## Head

`3facc7a1c2a6aff5d9d1608a8fc09ffe2eee05d3`

## Mutation proof

The 84 mutation sites this diff adds were driven with `tests/mutation_table.py --scope changed --pin-killed`: 82 are killed and have a ledger row, 2 are equivalent and say why in `survivor_triage`. The driver was `tests/features_model.py` cut to this group's section and what it needs (25 s in place of 584 s), and `tests/guard_pins.py`; a check that fails there stands in the full file too.

One check written for the last repair fails on the code before it: with a pump that delivers the heat, 30 % scatter and a true scale of 0.71, the configured scale was put back once; now never.

## Null control

`dev/audit/harnesses/r13_cop_learner.py --null` on both trees, then `--compare`: 48 houses (one or two zones, no tank, a buffer or joined tanks, the four valve modes, hot water on or off). Plans on the nameplate and on a map, and five days of the learner with a heat meter, without any meter, and on a pump that delivers the heat: moved in 0 of 48 houses each. In the arm the change is for, a pump that draws what it is asked, all 48 moved. The watch's own new record is left out of the comparison for the pump that delivers the heat.

## Figures

Main first, this head second.

- #5133, the finder's `cop_walk.py`, error of the scale over the meter's: 11.67 and 0.00; a pump that delivers the heat 1.00 and 1.00
- #5256, the finder's ratio of the limit to the pump's own rise, tank at 55 and 65 C: 1.61, 1.89 and 1.00, 1.00
- #5257, the finder's error with a 3 kW element: 1.29 kW and 0.00 kW
- #5116, the finder's answers that are no number: 2 and 0
- #5274, the finder's largest ratio to Carnot: 1.26 and 1.00
- 480 random homes, mean error of the learned scale as a log: power-led heating alone 0.349 and 0.048, beside hot water at its own power 0.344 and 0.056, both power-led 0.384 and 0.049; every kind that delivers the heat as main or lower, to 0.001
- limits and charges: `python3 dev/audit/harnesses/r13_cop_learner.py`
- architecture score, `Architecture score: dS +0.0035`: `python3 tools/audit/archscore/score.py --diff origin/main`
- structure ratchet, no metric rises: `python3 tests/structure.py`
- scoped gate: `env GATE_SCOPE=auto bash tests/run.sh`

## Red checks

n/a: no check has run on this head; the red history was not read in this box and is read once per head before the merge.

The scoped gate ran whole at `a38bdbd673eca809ed2fe1f02af3eb73c992f184`: all green but `tests/class_ratchet.py` (one new silent-zero seam, in the watch). At this head, after that repair and a merge of main, these ran again: `class_ratchet`, `features_model`, `guard_pins`, `config_flow_steps`, `typing_ruler`, `structure` and `doc_claims` pass. `tests/entities.py` fails 1 of 3533, the template arm, because `dev/governance/dimensions/D16.md` is 8 tokens over its cap; `origin/main` at `496db1b2b42b` fails the same.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
