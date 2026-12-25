Fix review: blocked 9ad9937c2e3ddaf51ae1e34cf39773f3ab435973 null-control-fails: on a machine where every what-if fits, the plan is published beside the previous cycle's readings before the pump's write, which v11.1.1 does not do (binding condition 5)
pending-ci: gate

Round 1. Own diff read against ab7f45c2ad693af71ac60614e56cfc76a5e91581 (v11.2.0, merged in). It merges cleanly with main 659aa761. The head had not moved when this was written.

## Binding conditions

| # | Condition | Result |
|---|---|---|
| 1 | loop_calls budgets restored, cycle lane green | Met as measured, but see finding 1: it depends on the fault. Records 8621, 8716, 9071, 8709, 9071; 25 of 25 checks pass; readings 11387, 11482, 11933, 11475, 11933 |
| 2 | P11 is 19 | Met: 19 (main 20, 638ef80f 19) |
| 3 | Retained bytes do not grow | Met: 28 to 83 a cycle, main 235 to 263 |
| 4 | Replay green on both houses, limits of 638ef80f | Synthetic met. `install-away` not established, see finding 2 |
| 5 | Fast machine byte for byte as v11.1.1 | NOT met, findings 1 and 3 |

## Findings

1. **Blocks. Stale readings are published with the new plan.** `coordinator.py`, `_actuate_plan`, builds the publication ahead of the pump's write with `_build_data_dict(landed=bool(self.data))`. `solve_gate.async_publish_solved` lays that part over the last published payload. The docstring says what the plan does not change stands as last published, but the left-out views also hold keys that this cycle's reads changed. This is on every machine, not only a slow one.
   - Measured, fast machine, hot water, six cycles 15 minutes apart, last publication before the write, here against main: cycle 5 `current_price` 0.6833 against 0.725; cycle 5 `ecl110_displace` 1.8 against 3.3; cycle 2 `dhw_temperature` 55.0 against 53.97; cycle 2 `input_ages_at` one interval old. In all, 18 to 23 keys differ from that cycle's own end here, 9 to 11 on main. The same fault shows on one zone, on wood with hot water, and on two zones with hot water. Against v11.1.1 itself (run on hot water) the differences are the same, apart from the plan keys v11.2.0 renamed.
   - Exposure: from that publication until the next one, so as long as the write takes. That publication exists because a write can be held.
   - Cause proven: with only `landed=False` in its place, that publication equals main's except `next_optimization` (finding 3) and the solve's wall time.
   - It pays for condition 1. With `landed=False` all five loop_calls rows fail: 13957, 14057, 14598, 14049, 14598 against 12932, 13074, 13606, 13064, 13606. So the repair must find about 7 to 8 percent elsewhere. Raising a budget is not a repair.
   - Not caught by the part's own check "the publication ahead of the write holds the new plan and the readings", which passes here. It needs a price and a tank reading that change between two cycles.
   - The body says a machine where the what-ifs fit behaves as v11.1.1, and does not name this change. Its matrix hashes only the final payload.
   Carry: R12-CLASS-CLOSE-PRODUCT

2. **Condition 4 is not established for `install-away`; no regression against main is shown.** Three trees side by side in one box, one clean run each, limits 1064.6876 and 0.2503:

   | Tree | cycle CPU ratio | loop share | reference ms | cycle CPU ms | loop ms |
   |---|---|---|---|---|---|
   | 638ef80f | 778.4 | 0.2585 over | 34.6 | 26948 | 24.3 |
   | main | 1628.8 over | 0.4718 over | 24.9 | 40491 | 38.7 |
   | here | 985.5 | 0.2311 | 40.9 | 40355 | 31.4 |

   This head reads inside both limits, where the body reads it over both (1472.5 and 0.3806). Neither reading decides: the reference solve moved from 24.9 to 40.9 ms between trees run together, and this head drew the slowest. On 638ef80f's reference, this head would read about 1166 and 0.334, over both. In milliseconds it costs what main costs; the rise of about half over 638ef80f came with v11.2.0. These were ungraded single runs. The graded lane, with its doubled arms, was not run on this house. GitHub's `replay` job has to decide, and the condition stays open until it is green.
   Synthetic is met: graded, 217 of 217 checks pass; 2.0336 and 0.1396 against 2.7082 and 0.1838. Main reads 0.2147, over. The body's 0.2038 for this head did not reproduce.
   Carry: R12-CLASS-CLOSE-PRODUCT

3. **Blocks as condition 5 is worded, unless tvofi accepts it.** `next_optimization` is set before the what-if instead of after, so on a fast machine it differs from main at the cycle's end too (cycle 2: 06:31 against 06:34, with three 60-second solves). The new value is the right one and the body names the change, but not as an exception to the null control.
   Carry: R12-CLASS-CLOSE-PRODUCT

4. Note: carry-missing: both carries in the body name this part's own group with no `fixer.md` exception. The body push refused them, so no `handoff-body` ref exists.
   Carry: R12-CLASS-CLOSE-PRODUCT

## Re-taken and confirmed

- Mutation proof: `_took_interval` returning False turns `tests/features_plan.py` red on the three checks the body names, then stops it. Unmutated: 509 checks pass.
- Install matrix: 73 of 73 rows have main's plan and final payload, and all 73 paced figures equal the whole solve's. So the plan, and with it the bill and comfort, is unchanged on every row; the fault is in what is published before the write.
- A fast day (`day --plan-min 0.1 --fuse`): same output as v11.1.1, 96 plans, 75 of 75 what-if solves finished.
- `env_drift.py --all` against the merged main: no unclaimed drift, no stale fixture. No version, notes, manifest, golden or claim file is touched.

## Not re-taken

- The body's slow-day table at both ends, the architecture score, the typing ruler, and screenshots of the card's new rows.
- The independent-plant comparison: not run, because the plans are identical on every row.
- No special-case gate was found in the rules the body lists: slowness is one measurement against the user's interval.

## Harness of finding 1

Built for this review and not in the tree, so a disclosed reviewer's instrument. It uses `r12_whatif_fit.py`'s plants with a pump switch added, the real solver in process, 60 simulated seconds per solve, and records `coord.data` at every `async_update_listeners` beside each service call. Two runs of this head differ only in `solve_time_ms`. It departs from a real cycle in that no entity is subscribed and the what-if's time limit runs on real time. The repair should land an equal check in `tests/features_plan.py`.
