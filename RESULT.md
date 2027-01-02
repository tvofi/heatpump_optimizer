Fix done: 98087544f159dd2c67c1c4a111988d847ce74039

Issue #5209 (D16-s2-01), for v12.1. Code: refs/heads/handoff-wip/r13-freq-split-ready, base main 463533c559. Body and title: BODY.md, TITLE.txt here. No budget raised.

## The reviewer's probes

Writes of the step's frequency while the pump is in the other duty / minutes such a value stands / minutes of the step's own duty at another frequency. 90 minutes per cell. No cell is worse than v12.0.0.

| cell | v12.0.0 | 38e8ece3d670 | head |
|---|---|---|---|
| takes its mode at once (null control) | 0/0/58 | 0/0/5 | 0/0/5 |
| the call fails or is ignored for good, in heating | 0/0/5 | 2/45/5 | 0/0/5 |
| the same, in hot water | 0/0/0 | 3/40/0 | 0/0/0 |
| fails or is ignored from minute 20 to 50 | 0/15/35 | 1/15/5 | 0/0/5 |
| 1 minute late | 0/1/55 | 4/4/5 | 0/0/5 |
| 3 minutes late | 0/4/46 | 4/16/5 | 0/0/5 |
| 6 minutes late | 0/7/37 | 4/28/5 | 0/0/5 |
| 10 minutes late (longer than any request stands) | 0/0/5 | 2/45/5 | 0/0/5 |
| ignored for good, a cycle every 10 min | 0/0/5 | 2/45/5 | 0/0/5 |
| 3 minutes late, a cycle every 10 min | 0/0/36 | 4/16/5 | 0/0/5 |
| read-only sensor follows the set-points, 0/1/3/10 min late; cycle 10 | 1/10/0 | 3/40/0 | 0/0/0 |
| the same with the actual-duty sensor | 1/10/0 | 3/35/0 | 0/0/0 |
| read-only sensor, stays in heating | 0/0/5 | 2/45/5 | 0/0/5 |
| read-only sensor, stays in hot water | 0/0/0 | 3/40/0 | 0/0/0 |
| a full tank | 0/0/5 | 0/0/5 | 0/0/5 |
| read-only sensor, shared steps; idle steps between | 1/10/0 | 2/25/0 | 0/0/0 |

The finder's harness: 365 wrong minutes of 1410 at v12.0.0, 0 at 38e8ece3d670, 0 at the head; null 0.

## The 240 seeded houses

Sums: writes / stand / own duty at another frequency; the last figure is the number of houses above v12.0.0 in any of them.

| pumps | v12.0.0 | 38e8ece3d670 | head |
|---|---|---|---|
| 120 that take their mode | 19/686/4097 | 130/275/179; 51 | 0/97/171; 1 |
| 120 that raise, are late, ignore or only show it | 23/959/1699 | 323/2734/133; 82 | 0/150/98; 4 |

240 other houses, drawn after the repair was written and measured at 69eb5c8dbd, before the last three merges of main: takes 27/723/4170 at v12.0.0, 0/96/192 at the head, 2 houses above; the others 21/918/2079 and 0/95/106, 4 above.

## The 13 houses

Same three figures. "Before" is the head the question was asked about.

| house | pump | v12.0.0 | before | head | state |
|---|---|---|---|---|---|
| 2123 | takes | 2/9/3 | 0/0/6 | 0/0/6 | 14 wrong minutes and writes to 6; A |
| 2064 | 6 minutes late | 0/11/2 | 0/12/0 | 0/0/0 | cured; B |
| 2065 | sensor | 0/0/0 | 0/0/1 | 0/0/1 | 1 minute; A |
| 2101 | sensor | 0/9/14 | 0/10/3 | 0/4/3 | cured; B |
| 2102 | sensor | 0/14/6 | 0/25/0 | 0/2/0 | cured; B |
| 2123 | ignores | 1/9/0 | 0/0/3 | 0/0/3 | 10 to 3; A |
| 2133 | raises | 0/0/24 | 0/14/2 | 0/0/2 | cured; B |
| 2142 | 6 minutes late | 0/0/1 | 0/10/0 | 0/0/0 | cured; B |
| 2152 | sensor | 0/0/0 | 0/0/1 | 0/0/1 | 1 minute; A |
| 2161 | sensor | 0/47/18 | 0/59/0 | 0/30/0 | cured; B |
| 2172 | sensor | 0/37/17 | 0/51/0 | 0/24/1 | cured; B |
| 2174 | 6 minutes late | 0/27/9 | 0/30/0 | 0/1/0 | cured; B |
| 2178 | 6 minutes late | 0/0/10 | 0/2/5 | 0/0/0 | cured; C |

One house is new above v12.0.0 in one figure: 2163 (sensor), 1/2/4 to 0/0/6, 7 to 6 in sum.

Causes:

- B. The pump changed duty by itself, and the frequency of the duty it left stayed until the next step. Cure: the frequency last due is kept per duty, and a pump in the other duty is sent that one, in the same minute or five minutes after the last write.
- C. The same during a power sweep, where the minute tick wrote nothing. Cure: the tick corrects there too, with the sweep's action as it is.
- A. Not cured, 1 to 3 minutes per house. The frequency was written for the duty the pump was in, and the pump or the plan changed duty 1 to 4 minutes later. Two frequency writes are at least five minutes apart, so the next one waits. When the first was sent nothing showed the change to come. v12.0.0 has fewer minutes there because the value it had left standing was the matching one, or because it had not written. In sum of the three figures only 2065 and 2152 are above v12.0.0, by one minute each.

No cure asks what kind of pump it is.

## Checks

- Green at the head: features_actuation, structure, `mutation_table.py --scope changed --max 0` against main 463533c559, closure record and check, and 44 of 44 mutants made by hand are killed. All 17 changed sites are pinned.
- entities: one red, `a stand-in on PATH wins in a bash -c under a BASH_ENV`. It is red at main 463533c559 on the same server too.
- Green at ba6875727a, the same product files: features, features_plan, features_model, features_inputs, features_surface, features_dhw, features_cycle, doc_claims, card, card_drift, env_drift, class_ratchet, guard_pins, validate, config_flow_steps, typing_ruler, no-copies.
- The rest of the scripts were green before the last merges of main and were not run again.

## Left

- The checks that measure time (`tests/stress.py`, the processor-time rows) were not run on the shared server. GitHub's own run decides them.
- The learners' forecast of 0 kW at a change of duty, D15-s3-05 (#5346), stays open as in the brief.
