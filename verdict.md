Fix review: merge 9d94d8cf0c988d6a25c64a500bc85ce805131bed
pending-ci: gate

Group R12-MOVE-M2-SOLVE-PIPELINE, part P5 only, first round. Read from a detached worktree at the head, against part 1 (837d6856bbb3d4d61589b632c4b58d66f3542f25). The harnesses in ev/ are this reviewer's own; no harness of the fixer was used. No harness is committed for D9-s2-01, so the reading below is of the metric the finding text states.

## The null: solves compared whole

RESULT null: 0 differences in 11 setups, base against head (ev/whole_solve.py, ev/whole_solve_compare.txt). Compared in each: every field of the solve but its time, the running action, the rest of the payload, the four row lists, the comfort event at three floors, the diagnostics plan summary, and every sensor and binary sensor (68 or 71 entities) at the solve, 3 h, 23.8 h and 30 h later, before a plan and without data.

| asked | read |
|---|---|
| 1 zone | with and without hot water, and with an active combi store: equal |
| 2 zones | with and without hot water, by mode and by floor fields, and with a smart_write store: equal |
| 3 and 6 zone groups | **cannot be shown: neither tree can express them.** The solver holds one or two zones (`two_zone_enabled`, `zone_trajectories` returns two floors); zone groups are a ROADMAP entry. Read instead: 3 and 6 room sensors, on one and on two zones, equal. That is a stand-in and not the null asked for |

## The finding

RESULT D9-s2-01 (ev/perturb.py), bytes of the payload, and how often each planned step's time stands:

| horizon | base | head |
|---|---|---|
| 24 h | 80,444, four times | 32,480, once |
| 12 h (the finding's perturbation) | 47,060, four times | 23,213, once |

The one-byte differences between runs are `solve_time_ms`.

## Mutation

RESULT 31 mutants of plan_rows.py and published_plan.py against the group's section of tests/features_plan.py run alone: 30 killed, 1 survives (ev/mutants.txt; the first note). Five of `notifier._comfort` against its four checks run alone: all killed. In tests/entities.py: an emptied `schedule` attribute and a wrong index in `_plan_outdoor_now` are killed, an emptied `dhw_schedule` attribute is not (the second note).

## Other checks at this head

- tests/features_plan.py 399 of 399, tests/entities.py 3312 of 3312.
- tests/env_drift.py --all against part 1: no unclaimed drift, no stale fixture.
- The departure the body raises is right. With the six fixtures put back as the design has them, the same run exits 1, "6 COMMITTED FIXTURE(S) ARE STALE". Each fixture differs by exactly the three keys claimed.
- tests/structure.py passes; typing ruler passes; features_freeze holds; architecture score dS +0.0000 NULL.
- tests/closures.json: plan_rows.py is in all 28 closures that hold one of its importers.
- VERSION, the manifest version and the notes are untouched. The head merges into main 40527efbe6 without conflict, and main's newer commits add no reader of the removed keys.
- No code of the package still reads a removed key off the payload.
- Both notes of the design approval are met: zones and solar gain shorten the `schedule` rows, and a short plan raises nowhere (1500 cut plans, none raises at either end).

## Notes

Note: unpinned: `column` without its `plain_types` call passes the group's section. The base published such values raw in the `schedule` rows, so what is published stays equal.
Carry: dismissed: equal to the base's behaviour

Note: test-gap: no check reads the rows of DHWScheduleSensor's `dhw_schedule` attribute. With the attribute emptied, tests/entities.py fails one check of 3312, on the CI metrics table and not on the sensor; why that one failed was not looked into. The attribute itself is right here (the null above reads it). One assertion on the entity's rows closes it.
Carry: R12-NZONE-CYCLE-SURFACE

Note: short-plan: of 1500 plans with series cut at random, 407 differ from the base. An empty room trajectory makes `schedule_steps` -1, so 95 rows are published where the base had none. A tank trajectory of one entry gives a full `dhw_schedule` at 0.0 degrees where the base had none. The comfort event reads the room past the end of a shorter other series. None is reachable today: the package builds an OptimizationResult in one place, which fills every series, and 14 solves on cut prices or weather gave no uneven series. `max(0, ...)` around `schedule_steps` would close the first.
Carry: R12-NZONE-CYCLE-SURFACE

## Not run

The full gate, tests/features.py whole and the mutation table: CI's.
