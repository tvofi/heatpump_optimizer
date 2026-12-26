Fix review: merge 6a2c63ed62eea4664f915e3662053706851cb949
pending-ci: gate

Reviewed: the group's own diff, `c19f3a29a94d` (batch F) to 6a2c63ed62eea4664f915e3662053706851cb949, less the merge of main fa4cebecc8. One production file, `custom_components/heatpump_optimizer/off_restore.py`, 37 lines added and 29 removed. No blocking finding. It may enter a batch **with or after batch F**, never before: it is stacked on that candidate, which is not in main.

## What I ran

| Check | Base c19f3a29a94d | Head |
|---|---|---|
| The finder's switch harness, as it is | 11 of 13; 8 and 9 wrong | 8 of 13; 2, 5, 8, 9 and 12 wrong |
| The same, its test Home Assistant made to run the entry's tasks | 11 of 13; 8 and 9 wrong | **13 of 13** |
| `tests/features_actuation.py` | not run | 615 checks, all pass |
| `tests/structure.py`, `tests/class_ratchet.py` | not run | pass |
| Body lint | | 0 errors; the red history was not read here |

The unmodified harness fails at the head for the reason the body gives, and the one-line change does not alter the base's result. Home Assistant starts an entry's task whether the entry is loaded or not, so the change to the harness is honest.

**Mutants.** Seven of mine on the group's lines, whole actuation script each, all killed; the unmutated copy passes. The unload never keeps the listener (8 checks fail); the setup leaves the old listener (1); one try at a stop (2); the run's task in place of the entry's (11); arming without `may_write` (5); the stop leaves the listener (1); no bound on the wait (2).

**Nine more histories on the finder's own test world, base and head.** A dropout while unloaded is still owed and a removal turns the pump on. A clean unload leaves no listener. Five reloads with the switch away leave one listener, not five. A setup that fails after the watch began keeps the hold watched. After a reload the plan's own new off is turned on at a stop. A slow answer inside the wait is one call. Two slow refusals end inside one wait (1.01 of it) and stay armed. An off asked for after the stop is not written. After a removal nothing listens. The ends agree with the base in all nine; only the number of listeners differs, as intended.

## Combination matrix

Accepted. The change is reached only with a power switch configured and enters no plan, plant or solver input, so zones, emitters, valves, stores, sources and sensors keep today's behaviour, and the row-by-row cost comparison has nothing to compare. Its own axes (three switch kinds, five ways out, who holds it, loaded or not, no switch at all) each have a row in `tests/features_actuation.py`. No golden or claim file moves in the group's diff.

## Judged

- One listener that lives as long as the hold replaces a guess from the state afterwards. It is one rule for every history, not a case for a failing row.
- Leaving `_disarm_unwatched` in place is right. The judge's rule reads `last_changed`, which Home Assistant renews at every start, so it would end holds nobody touched and leave a pump off.
- The file is not smaller, and the body says so. Two wrong outcomes become right for about one code line. The body gives 465 to 466 lines and 151 to 152 branches; my counting rule gives 458 to 459 and 143 to 145.

## Notes

1. Note: The judge's rows a4 r176 and r177 (`_PLAIN_NAMES`, `_warn_waiting`) are not done. The names would have to come with each registration, in files this group was not given. They need an owner.
   Carry: R12-SIMPLIFY-P13 (items r176, r177)
2. Note: The body reports that `tests/arch_score_head.py` runs out of memory on batch F itself (`hub_solve_writes` passes 11 GB). I did not run it. If it holds, batch F's own check stops, and this group cannot merge until that is fixed.
   Carry: dismissed: owned by batch F, which must be green before this group enters
3. Note: The body names `mutation` as red on an earlier commit below this branch. No commit of this group has run in CI, so the gate and the red history are still to be read at the batch's head.
   Carry: dismissed: read at the batch head, as pending-ci says
4. Note: The second try at a stop now follows the first at once. Before, it waited for Home Assistant's stop event, after the other shutdown jobs. A switch that needs a moment to recover gets less time. I found no history where the end differs, and the wait's bound is unchanged.
   Carry: dismissed: no failing history found
5. Note: The early exit in `async_let_go` has no effect on any check, as the body says. The judge marks it as kept.
   Carry: dismissed: kept by the judge's ruling

Not run: `tests/entities.py`, `tests/golden.py`, `env_drift.py`, the typing check, the architecture score, a real Home Assistant. The finder's harness and the tests use the suite's stand-in.

`run/` holds the added histories, the mutant script and the harness line.
