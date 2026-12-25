Fix review: blocked a2db412a06f6ca7734ce9496287de4fcd8237732 false-credit: a stored hold credits a cycle on one hot reading after a stop; two rulings of the brief are not met

Round 1, R12-OWNER-DISINFECTION-CYCLE. Base 45ac0e077e. Reviewed at the head above, on Python for macOS. The finder's harness is held by the reviewer; the fixer has not seen it.

## Blocking

1. `false-credit`. `CycleRecord` stores `hold_minutes` and `hold_last`, `_adopt` takes them back at any age, and `async_track` counts the whole gap to the next hot reading as held, up to 90 minutes. Driven through `stored_form` and `read_record`, free disinfection on, 60 °C: 6 minutes held, then a stop, then ONE hot reading.

   | stopped for | base | head |
   |---|---|---|
   | 3 min | no credit | no credit |
   | 1 h | no credit | credited |
   | 3 h | no credit | credited |
   | 72 h | no credit | credited |

   The brief lets the hold survive a restart or start over; it does not let time nobody read count as held. Without a restart, 300 minutes with no reading between two hot ones also credits, on both trees; the 90-minute cap dates from one reading per plan and is not needed with a reading each minute. Wanted: a gap longer than a few reading intervals starts the hold over, with a failing check for the stop and for the silent sensor.

2. `programme-fight`. Brief point 7: the pump's own switch falling back to off is told, and our code does not fight it. In control mode, switch turned off by the pump at minute 30: writes are `turn_on` at 0, `turn_on` again at 30, `turn_off` at 720. The notice raised then says "The optimizer does not turn the switch on again against the pump", in six languages. Text and behaviour contradict. The check `programme_off` configures no control mode, so it asserts an empty list of writes and cannot see this. Wanted: one of the two changed, and the check run in control mode.

3. `note-2-absent`. Nothing on this head keys on a slab fed straight from a combi store: no rule, no text in any language, no house row and no retry spacing with its heat cost. What such a house gets instead is a hold. Stand-in, a tank that cannot pass 51 °C with the target at 55, 34 hours: hot-water duty asked 1295 minutes on the head against 192 on the base (after the first flat hour the head asks for hot water and space heating together, so not all of it is tank heating). The notice then says "the heat pump ended the charge by itself", which is not the cause in that piping. The seat's log names a second part on its own branch; this head must not land without it.

## Shown

- A due cycle reaches and holds its temperature. Finder's harness, adapted only so that the guard gets its new `read_tank` and `publish`, is sampled each minute, and `LegionellaGuard.cycle_duty` is asked for the command. Hours to the credit (heated minutes):

  | row | base | head |
  |---|---|---|
  | planned rate, decimals | 3.7 (60) | 1.1 (66) |
  | slow top alone | 3.3 (58) | 1.1 (67) |
  | 1 K/h loss alone | 28.0 (158) | 1.1 (66) |
  | both, decimals | 28.0 (171) | 1.1 (67) |
  | both, sensor rounds | 28.9 (173) | 1.1 (67) |
  | both, sensor cuts | not in 48 h (177) | 1.1 (69) |
  | both, sensor cuts, space heating as rival | not in 36 h (161) | 1.1 (69) |
  | both, sensor rounds, restart in the hold | not run | 1.1 (68) |

- An Off window, turning the optimizer off and a hot-water block set during the cycle each end a held cycle at once, on the real coordinator and `pump_arbiter._step_duty`. A pump mode that makes no hot water does so in `cycle_interrupt` (read, and pinned by the group's own check; not driven here).
- An existing record without `confirmed` becomes the start of the countdown, and the notice says there is no record of an earlier cycle. A really confirmed one reads the same after the update; the body should say so.
- A missing tank reading, first plan after a start, with the group's harness on both trees (level used, level published, hot water planned in the first 3 h):

  | stored | base | head |
  |---|---|---|
  | a reading of 40 | 40.0, 40.0, 1.76 kWh | 40.0, 40.0, 1.76 kWh |
  | no reading, 40 kept 1 h ago | 55.0, 55.0, 0.30 kWh | 39.8, none, 1.78 kWh |
  | nothing | 55.0, 55.0, 0.30 kWh | 45.0, none, 1.33 kWh |

- Null rows, 6 h, the same digest of actions on both trees: cycle not due (bf4600ed) and no hot water (23bc0671).
- Merges with main without a conflict. `VERSION`, the manifest and the release notes are untouched. No budget is raised.

## Not shown, and owed at the next head

- The D12 cycle table for this head is running with its owner. It drives the planner alone, so it says nothing about the hold. No word on "no setup is worse" is given here.
- Mutation proof: the ledger entries were not re-run. CI's lane or the next round.
- "Byte-identical without a cycle due" rests on the two null rows above and on that table's comparison of ordinary rows.

## Notes

- Note: manual-plan: a hot-water slot the user's MANUAL PLAN holds off does not stop a due or held cycle. The plan releases it, on base and head alike (9 steps on the base, 19 on the head), and README says the anti-legionella clock overrides manual slots. The branch for it in `cycle_interrupt` is therefore not reached while a cycle is due. If "Off steps" is meant to include these, the ruling and README change together.
- Note: body: no body ref is on origin. It must state the heat a held cycle costs and which function a harness asks for the command (`cycle_duty`, through `pump_arbiter`).
- Note: d2-seam: against `handoff-wip/r12-d-combi-repairs` 870f57cb the merge conflicts in `coordinator`, `dhw_planner`, `legionella`, `store`, `thermal_model`, `strings.json`, all six translations, two test files and the drift claims. By meaning:
  1. D2 widens `off` with the steps where a cycle's hold would not fit (`_off_for_a_cycle`). `reach_step_at_top` reads `off` as "the pump stands still". It must get the plain Off steps, and the placement the widened ones, or the climb is counted too long.
  2. D2 lets a cycle not be booked where no stretch fits. The guard's hold does not know that: a running cycle keeps its duty with nothing booked. Say which one rules.
  3. D2 books the hold's steps after the cycle's step at 20 minutes and bounds the run-up by the full-rate ramp; this head climbs the last 10 K slower. The two bounds must use one rate.
  4. D2's sentence on Off windows belongs in both overdue texts here, `dhw_legionella_overdue` and `dhw_legionella_overdue_never`.
