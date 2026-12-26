Fix review: blocked 0a477715245e54be7e549f284d8e42e5744c7806 product-tradeoff-regression: with a cycle due, combi rows 413 and 301 get less hot water than on main at a higher bill and finish no cycle, and the head conflicts with main in production code
pending-ci: gate

Round 5, a delta review: `git diff 2a6d5846fd 0a47771524`. From the fourth round the contract asks for a re-cut. "Main" in the tables is the merge base 95d258172f (v11.1.1), not v11.2.0.

## The three questions

1. **The block of round 4 is resolved.** `LegionellaGuard._may_open` refuses a plan whose grid starts before the last credit. `disinfection_reopen.py`, at 45 min: open and held at 2a6d5846, open at main, closed here, and closed to the end of the run. With `predates` answering False, two checks of `tests/features_dhw.py` fail. The rule is general: one comparison of two times, no constant. The older `ev/reopen.py` still reopens here only because it hands the guard no `plan_start`; the coordinator always does when a plan exists.
2. **A slab hanging on a combi store** ends after an hour without a climb, is not credited, and gets the piping notice. The check table for it passes, and with `given_up` answering False six checks fail. I did not find a text named NOTE-2 in the verdict the brief names; I judged the behaviour as the brief words it.
3. **The null holds.** `disinfection_cycle.py --null-plan`: with the full rate learned, all four plan digests are the same at main, 2a6d5846 and this head. With nothing learned, the state with no cycle due is the same on all three; the three with a cycle due differ from main as designed and are the same at 2a6d5846 and here. The delta touches no planner code.

## What blocks

`disinfection_guarded.py`, run here on three trees. No tree credits a cycle in either row; each gives up two tries.

| row | tree | hot water short, K*h | kWh | bill | hours held |
|---|---|---|---|---|---|
| 413, due in 28 h, 60 h | main | 20.59 | 121.9 | 110.19 | 0 |
| | 2a6d5846 | 22.71 | 210.3 | 195.19 | 36 |
| | this head | 23.81 | 197.8 | 187.09 | 32.5 |
| 301, due in 8 h, 48 h | main | 84.50 | 202.3 | 328.34 | 0 |
| | 2a6d5846 | 89.80 | 222.3 | 363.59 | 36 |
| | this head | 90.36 | 206.1 | 332.16 | 15.25 |

- Finding 1, blocks. Both rows are worse than main on hot water and on the bill, so no weighing of one against the other saves them. The bill is as the harness sums it, without a price on the store's end heat; the missed hot water does not depend on that. The owner's rule of 25 December: no row may get worse, and missed hot water is never bought with money. The stall rule lowers the cost of round 4 but takes more hot water from both rows. Row 413 is still held 32.5 h because its store keeps reading as climbing. The harness gives a held cycle the pump's whole hot-water power, so the cost is the upper end. Round 4 tied these rows to a run on the join with D2; the body shows none, and I ran none. Wanted: that run with both rows no worse than main, or the hold off where it cannot finish. Carry: r12-owner-disinfection-cycle
- Finding 2, blocks. `git merge-tree --write-tree` against main fa4cebecc8 (v11.2.0) conflicts in `legionella.py`, `store.py`, `docs/configuration.md`, `tests/features_dhw.py` and `tests/features_inputs.py`. The claim file is resolved by its driver. The conflict is one of substance: main now stores lost switches and the switch record in the same places where this group stores the cycle, so the join needs its own checks. The refused body names the conflict. Carry: r12-owner-disinfection-cycle
- Finding 3, repair in the same round. Taking the piping condition off `given_up` spreads a known narrow fault to every store. A climb must exceed 1 K, so a sensor of whole degrees needs two steps, and the limit is about 2 K an hour, not 1. The comment at `STALL_MINUTES` ("less than twelve degrees") is wrong for the very sensor it names. My own sweep, a steady climb from 50 °C through the real guard, read each minute: with whole degrees, 1.1 to 1.9 K/h is credited after 336 to 566 min at 2a6d5846 and given up at minute 60 here; from 2.1 K/h both credit. With half degrees the same happens at 1.1 and 1.3 K/h. Main closes all of these when the plan moves on too, so this is a loss against round 4, not against main. In the group's cold house with readings cut to whole degrees (10 h): 2a6d5846 credits after 7.5 h in one try; this head gives one try up after 5.5 held hours, is credited at 7.25 h after that hold had ended, and is short 1.48 K*h of hot water against 0.84. `SensorStep` already knows the sensor's step. The new checks do not drive a slow climb on a whole-degree sensor read each minute. Carry: r12-owner-disinfection-cycle

## Notes

- Note: stale-body: the body on `handoff-body` still describes 2a6d5846. The one for this head is on `handoff-wip` as a refused body, refused for the merge conflict. I read that one. Carry: r12-owner-disinfection-cycle
- Note: row-53-overdue: the refused body leaves the overdue placement of row 53 to a round 6. In my one life of it (8 h overdue, 8 h long) the shortfall is 40.55 K*h here against 40.49 at main, with no credit on either. That does not reproduce the 3.34 K*h the order names, which may be measured another way. Carry: r12-owner-disinfection-cycle
- Note: dead-duty: `given_up` now ends every hold at a stall that a reading shows, so the "both" duty of `cycle_duty` is left only for a silent sensor or the minutes before the next reading. Its docstring still says "both once stalled". Carry: r12-owner-disinfection-cycle

## Run here, and not

- Green at this head: `tests/features_dhw.py` (152 checks), `tests/structure.py`, `tests/comment_ratchet.py`, `tests/class_ratchet.py`. The delta does not touch `VERSION`, the manifest, the release notes or a claim file.
- `tests/entities.py` was stopped by me after more than twenty minutes, not finished. Its log holds lines starting `FAIL a3:` and `FAIL a4:`; I could not tell whether they are its own planted controls. Left to the gate.
- Not run: the goldens, `env_drift.py`, the mutation table, the architecture score, `stress.py`, `harness_headers.py`, the whole D12 matrix, rows 53 (due in 8 h), 165 and 853. The body's figures for these are not verified here. The red history was not read in this box.
- The sweep and the whole-degree variant of `disinfection_guarded.py` are the reviewer's own, not committed.
