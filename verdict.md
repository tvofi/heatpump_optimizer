Fix review: merge cb41cd00b5713fac131af0c571f7c5afebb088b9
pending-ci: gate

Round 1. Range 7d56e142..cb41cd00, read from a detached worktree at the head. The body read is the one at ca5dde6e48; it names this head.

## Measured first: the whole solve through optimize(), hot water on, stove in the last group

The harness is this reviewer's own: 48 steps, the heat taken from `room_source.forecast` over the parsed entry, each house solved with and without the stove, pump free and pump held off, without a valve and behind a reading one. Largest gain per group in K, no valve, pump free:

| Groups | cb41cd00 | 02aa84cf (repaired join) | 7d56e142 |
|---|---|---|---|
| 1 | 0.715 | 0.715 | ValueError (48,) against (47,) |
| 2 | 0, 1.431 | 0.715, 0.715 | same ValueError |
| 3 | 0, 0, 2.146 | 0.358, 0.715, 1.073 | same ValueError |
| 6 | 0, 0, 0, 0, 0, 4.292 | 0.204 to 1.226, by floor area | same ValueError |

- All 16 pairs of solves at the head are `optimal`. The solve buys less space heat with the stove in every free-pump case.
- With the head's `thermal_model.py` line alone put back to two columns: `IndexError` at one group in every solve. At three and six groups the plans print the same figures as the head, so the loss there does not show in optimize(). The branch's direct test of `simulate_trajectory_with_dhw` is what holds it.
- Behind a valve the other groups gain up to 0.40 K: the tank stays warmer. They are also up to 0.56 K cooler at times, an hour in or late in the day, which fits one valve sending one water temperature to every group. The stove's own group is never cooler. The join shows the same dip with its spread heat, so this change does not bring it.
- One stored group made from the house's own figures, hot water on, pump off: within 0.0051 K of the house without groups. Two floors as two groups: within 0.034 K.

## The rest of the brief

- Zone names, areas 1:2:5, 2 kW: a group's id gives that group all; `upper` the first, `lower` the second; `both`, an id that is gone, a malformed id, an empty one and None give 0.25, 0.5, 1.25.
- One zone and two floors as today: 24 random houses (hot water, valve, weather, zone name varied), each with a whole plan, the last interval's heat and the coefficient's fold, give the same digests on 7d56e142, 02aa84cf and cb41cd00.
- Seams: every reader of the room heat was listed independently of the body. The readers of two columns are reached without groups only; `_free_heat` in `zone_physics.py` and the replay take any width. None is missing from the body's table that matters to a house with groups.
- Mutation proof: the fold's weight taken off fails two checks of `tests/features_inputs.py`. Thirteen further planted defects against the new section of `tests/features_plan.py`, run on its own: twelve fail it, each at the check that names the behaviour; unmutated it passes, 10 of 10, before and after. The thirteenth is the first note.
- Unmutated: `features_plan.py` 525, `features_inputs.py` 254 and `features_model.py` 606 checks pass.
- `env_drift.py --all` against 02aa84cf: no unclaimed drift, no stale fixture, 57 scenarios. Claim files, goldens, VERSION, the manifest and the release notes are untouched.
- `structure.py`: `module_excess_loc` 20087 to 20080 and no other row moves; the rows that are red are the join's. archscore: dS +0.0000, NULL, as the body says. `no-copies` and `check_scopes.py` pass.
- Design: followed. The fold's full weight with groups departs from the prototype, is named in the body, and is right for a residual of the whole house.

Not run: the gate, the mutation table, `stress.py`, `harness_headers.py`: CI's.

## Notes

- Note: test-gap: no check gives `room_source.forecast` two sources that both release. `out = series[:, None] * ...` in place of `out +=` drops the first source and passes the new section, `features_inputs.py` and `features_model.py`. The frozen `features.py` had not finished under it at publication and had no failure in 3688 checks. The head is right: a stove in the third group and a panel in the first give 0.8, 0, 2.0. The body's row "two sources at once" is held for `interval_kw` alone. One line beside that check closes it.
  Carry: R12-NZONE-CYCLE-SURFACE
- Note: body-figure: the body opens by saying a house with one group, or three and more, lost a stove's heat. On 02aa84cf no heat is lost through optimize(): the source writes two columns, they pass `_horizon_weather`, and `_free_heat` spreads their sum by floor area. One group plans as at the head; from two groups on the heat lands in the wrong groups. The body's own setups table says it right ("every group warms").
  Carry: dismissed: wording of the body, the code and its test are right
- Note: interim-learner: at this head `house_loss_terms` still reads one zone or the upper floor, so the fold's "whole house" holds with groups only once the learner's part 2 is in, as the body says. No form stores groups before that.
  Carry: dismissed: settled by the learner's part 2, already built

RESULT solve_groups_ok=1,2,3,6 hot_water=on
RESULT legacy_digests_equal=3/3
RESULT planted_defects_killed=12/13
