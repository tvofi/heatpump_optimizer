Design review: revise 63737f266816dc78f2d62e843892c0e5478fecba class-open: section D leaves one fixed cycle-length limit in place, the 90 min outage gap, which its enumeration cannot see

Round 2. Read against `origin/main` `9737753e8f`. The spike was run on the note's stack (main `9f4fa043ef` with #4843 `c0d43e053a`, #4845 `81a35b0c1a`, #4859 `1959104b71`). Both points of the first review are answered as asked. One site of the same class is left; the first review missed it too. Everything else is ready to approve, and the point needs one table row, one test and one more search.

## Revise point

1. **class-open: `OUTAGE_GAP_MINUTES`, 90 min (`const.py:642`, read in `_outage_reading`, `coordinator.py:895`).** Section D says it replaces every fixed limit on a cycle's length; this one is neither in its table nor in the out-of-scope list. The limit is compared with the age of `last_tick`, which is saved once per cycle, so above 90 min the age passes it with no cycle missed. `_detect_outage` runs at every setup; the trace found no exemption for a reload, so an option save counts too.
   Driven through `_detect_outage` on a real coordinator, outage recovery on:

   | interval | last save, min ago | reads as | null: 240 min ago |
   |---|---|---|---|
   | 30 | 25, 35 | no outage | outage |
   | 60 | 55, 65 | no outage | outage |
   | 90 | 85 / 95 | no outage / outage | outage |
   | 120 | 115, 125 | outage | outage |
   | 120, recovery off (the default) | 115, 125 | no outage | no outage |

   A false outage opens the 2 h recovery window and queues hot water for 45 min. The spike gives the same.
   Wanted:
   - a row in D that takes D's function: its default floor of 1.5 h is today's 90 min, so 72 min and below is unchanged and 120 min gets 150; or a reason it is out of scope;
   - a failing test at 120 min with a 115 min old save, with 30 min and a 240 min old save as the nulls;
   - a matrix row for outage recovery on, above 72 min;
   - an enumeration that finds it. The second search misses a gap in minutes and the third misses `_MINUTES`. Adding `gap(_min(utes)?)?` and `_GAP_MINUTES` also finds `legionella.py:328`, `min(gap_min, 90.0)`. That one is harmless, since the hold it counts to is 20 min; it needs only an out-of-scope reason.

   Carry: R12-SEAM-learners-sysid-F (item dr2-1)

## The first review's two points

- **dr-1, closed.** With each cycle 5 s over its interval, joined tanks, 12 h: at 60, 90 and 120 min the pump-origin heat is 0.00 kWh and the fire share 1.000 on the stack, 6.00 to 6.01 kWh and 0.700 on the spike. At 120 min the pair is lost, then kept. Null: 10 and 30 min are equal at both ends; a re-run after 2 min and a 4 h gap are refused. Carry: dismissed: closed by section D
- **dr-2, closed.** The reader table covers every reader the first search finds. A live coordinator gives 0 mismatches for finish, abort and freeze at 120 min and for finish at 20 and 60; quiet time credited over elapsed is 0.99 to 1.00. The rule for which interval a reader takes is sound. The heat meter's span close is right with the configured interval: under D's 2.5 h bound a span may close after 0.45 h, so 30 min steps still get their own metered heat. Carry: dismissed: closed by section C

## Findings re-verified, stack against spike

| finding | stack | spike |
|---|---|---|
| D2-s3-81 | shape 0.2279 | 1.0000 |
| D2-s3-82 | +0.2005 | +0.0080 (-0.0369 to +0.0871) |
| D2-s3-05 | -0.1797 at 1 K, -0.4707 at 2 K, 0 without noise | +0.0085, +0.0263, 0 |
| D2-s3-83 | not rerun this round | void matrix below |
| D5-s3-09 | 96 samples accepted after a bad entry; 6 stale kept | 0 and 0 |
| D6-s1-88 | sweep 3, no-sample intervals 1, probe cells 5 | 0, 0, 0 with `proto/cadence_arm.py` |
| D6-s11-10 | 5 false texts | 1, the residue the note explains |
| D7-s2-01 | 10 of 78 adopt over 10 % wrong; 1 applied over 10 % | cap applied to the recorded weights: 0 applied |
| D3-s1-03 | told half-width 0.0266 and 0.0192; COP prior doubled 1.5595, metered control 1.0000; outdoor prior doubled 1.3541 | tests only |

- H: with the COP prior halved, the R9-P5 sweep still adopts 41 of 96 with none over 10 % wrong, scaled or literal, so nothing there catches it, as the note says. The halved outdoor prior was not run in that sweep.
- G's alternative: a COP prior of 0.02 leaves 8 wrong adoptions, 0.05 leaves none and also adopts none of the truly told nights, as the note says.
- F: armed 04:00 at 30 min the stack commands 05:30 to 07:00 and the spike waits; armed 02:00 it ends at 04:30.
- Suites on the spike: `features_model.py`, `features_inputs.py` and `features_dhw.py` pass; `features_actuation.py` fails the six checks the note lists. `features_surface.py`, `guard_pins.py`, `structure.py`, `features.py` and the goldens were not run here.
- On the parents' present heads (#4843 `197f4dc99b`, #4845 `81a35b0c1a`, #4859 `c8e0dd05b9`) the spike patch applies cleanly, and the limits and the 120 min live run read the same.

## Combination matrix

| setup | result |
|---|---|
| no sensor changed (null) | bias and every part kept |
| supply sensor changed / removed | every part empty |
| buffer changed / removed | `charge_space`, `coupling` empty; the rest kept |
| hot-water sensor changed / removed | `charge_dhw` empty; the rest kept |
| wood top or bottom changed / removed | `coupling` empty; the rest kept |
| store without the stamp, supply changed | kept, as the note says |
| joined tanks, 10 and 30 min (null) / 60 to 120 min | equal / the pump's own heat no longer booked as fire |
| interval 20, 60, 120 during an experiment | readers agree with the next cycle |
| outage recovery on, above 90 min | missing from the note, point 1 |

The void rows went through the coordinator's own save payload and load. Two-zone, combi, extra heat, mixing valve and gains learning off were read, not run this round. No card view changes, so no preview is owed.

## Siblings in flight

Fourteen open design notes were read for this seam. None changes the update interval, the experiments' cadence, the flow-bias restore or D's limits. `design/r12-nzone-physics-r2` edits `sysid.py` and `fabric_learning.py` and leaves `JointGainsMoments` at house level, so it follows this group, as the note says. Carry: dismissed: no seam claimed twice

## Decisions, unchanged and still open

- `decision: orchestrator` -- F, the probe window. Recommended: keep. Carry: R12-SEAM-learners-sysid-F (item dr-5)
- `decision: orchestrator` -- G, the weight cap on unmetered nights. Recommended: the cap. The finder's own count stays at 10, so the body must say that what is bounded is the error applied. Carry: #4752
- `decision: orchestrator` -- the outdoor-sensor void, outside the shape until ruled. Carry: #4732
- `decision: orchestrator` -- the joint fit reads worse on 0.1 degC quantised readings in calm weather. Not rerun this round. Recommended: accept, both rows in the body. Carry: #4750

## Notes for the fixer

- #4843 and #4859 have moved since the note; #4843's head now contains #4859's old head `1959104b71`. Start from the present heads, or from main once they merge. Carry: R12-SEAM-learners-sysid-F (item dr2-2)
- Joining #4845 and #4859 in `tests/features_model.py` by keeping both sides drops one closing bracket before the `R12-SEAM-plant-laws` section, and the file then does not parse. Carry: R12-SEAM-learners-sysid-F (item dr2-3)

No seat token count is reported by this harness.
