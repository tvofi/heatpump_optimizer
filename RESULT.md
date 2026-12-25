# diag-r12-d1-speed: which member of batch D1 costs the 22 % on install-away

VERDICT: cause: ad0fd1c257 (R12-CLASS-CLOSE-PRODUCT part 1), one line of `_whatif_solve`

Trees: base 381da76e7e8f303993c2fafa6b79775b8ae1e422, D1 e404079adf98ea003934175514dabc22ca56fb77.

**The cost is more evaluations, not dearer ones, and only in background what-ifs made while away.** No live plan
moved: all 16 have equal inputs, equal outputs and equal counts. The member is a correctness fix (an away what-if now
keeps the live plan's mold floor), so this is not a reason to revert it. A cure that leaves every answer unchanged
takes back 39 % of the timed rise and 62 % of the whole rise.

## Counts

`count.py` in the root of each tree: tests/replay.py's own `run_fixture` on install-away.json, one BLAS thread,
`OPENBLAS_CORETYPE=Haswell`, memory tracing off (it changes no count). 16 cycles, 31 solves on both trees.
"Timed" is the seven cycles whose CPU makes `cpu_ratio`; "evaluations" is the sum of scipy's `nfev`.

| tree | evaluations, all | timed | iterations | minimizer calls | batch simulations | live plans |
|---|---|---|---|---|---|---|
| base | 30560 | 14020 | 17018 | 572 | 30085 | 17780 |
| D1 | 35272 (x1.154) | 17012 (x1.213) | 20068 | 593 | 34757 | 17780 |
| D1 less the member's line | 30560 | as base | 17018 | 572 | 30085 | as base |
| base plus the member | 35272 | as D1 | 20068 | 593 | 34757 | as D1 |
| D1 plus the cure | 32335 (x1.058) | 15850 (x1.131) | 18848 | 547 | 31865 | 17780 |

The x1.213 of the timed cycles is the reported 1.22. `cpu_ratio` of one plain `--one` run each, on a box that was
running other arms: 1077 to 1391 (x1.29). That figure is noisy and only agrees in direction; the counts decide.

## Bisect

Not a walk over every member: the counts named one input, so the two arms that settle it were run instead.

- The only solver input that differs between the trees, in any solve, is `limits.min_temp_floors`, in 8 of 31 solves.
  Only one member's diff changes how a what-if builds it.
- Necessary: D1 with `capped_mold_floors(snap.mold_cap_c(overrides))` put back to
  `capped_mold_floors(float(scratch_config.target_temp))` equals base in all 31 solves: inputs, outputs, counts.
- Sufficient: base plus the production diff of ad0fd1c257 alone equals D1 in all 31 solves, likewise.

So the other members add no solver work on this day. Not covered: the event-loop share (`loop_cpu_ratio` 0.4135 to
0.4335 in the same noisy runs) was not bisected.

## Where the evaluations go

| solve (replayed update) | ask | base | D1 |
|---|---|---|---|
| 10 (6) | next smaller fuse, cap 13.8 kW | 80 | 1040 |
| 11 (6) | its steady pair, uncapped side | 1207 | 1162 |
| 12 (6) | its steady pair, capped side | 1207 | 1162 |
| 14 (7) | degree tile | 19 | 583 |
| 16 (8) | degree tile | 455 | 1949 |
| 19 (10) | degree tile | 330 | 958 |
| 21 (11) | degree tile | 673 | 1234 |
| 24 (13) | degree tile | 650 | 1245 |

Before the member these asks capped the mold floor at the lowered away target. The house then needed almost no heat
and the solver stopped at once (19 and 80 evaluations). With the floor at its true height there is a plan to find, and
the counts are those of an ordinary what-if (583 to 1949).

## Profile

cProfile over solves 10 to 16, the same seven solves on both trees:

| | base | D1 |
|---|---|---|
| `simulate_trajectory_batch` calls | 4999 | 7905 (x1.58) |
| its cumulative seconds per call | 0.0232 | 0.0214 |
| its share of the profile | 74 % | 74 % |
| `_wood_share_vec` calls | 479904 | 758880 (x1.58) |

The same functions lead in the same order; only the number of calls grew.

## Proposed cure (`cure.patch`, on D1; one file, whatif.py)

The fuse advisor and the cap tile price a cap with a steady pair: the plan without the cap, then the plan with it. On
this day the cap is 13.8 kW on a 4 kW pump, so the second solve repeats the first to the byte (solves 4 and 5, 11 and
12; only the cap's own breach figure is added). The cure uses the first plan for both sides when the ask is a power
cap alone, the first plan's space plus hot-water power is within the cap at every step, and the cap is not below the
pump's lowest level. A cap only removes plans, so a best plan that already obeys it stays the best.

Plans unchanged, on this day:

- The cured run makes 29 solves: D1's 31 without solves 5 and 12. The other 29 are equal in inputs and outputs, in order.
- The published data of all 17 updates is equal but for `solve_time_ms` and `first_solve_pending_since`, both clocks.

Limit: where the cap lies between the plan's peak and the pump's maximum, the solver might have found a different
local optimum under the cap, so the steady monthly figure (never a plan) could differ there. This day has no such
case: its cap is above the pump's maximum, where the two problems are the same one. Demanding `cap >=
max_electrical_power` instead removes that doubt and saves the same on this day, but rarely helps the cap tile (0.75
of the maximum).

Control (`control.py`, in the root of the cured tree): 7 of 7 cases, one solve for a cap that cannot change the plan,
two for a binding cap, for a cap under the lowest level and for every ask with a degree in it. On uncured D1 the three
one-solve cases fail. tests/structure.py on the cured tree: ratchet passed.

**The cure is not ready to merge as it stands.** tests/features_plan.py passes 482 of 482 on D1 and fails 3 of 482 with
the cure. All three are #4479 checks that count the steady pair's solves on an ask of a 1000 kW cap, which the cure
no longer solves twice: the snapshot race (wants 2 solves, gets 1), the moved price or house parameter (the same), and
the census of the kept half's inputs (takes one solve off for the capped side). No money figure in them is wrong, but
their "reads 0" part holds by construction once one plan serves both sides. A fixer has to move them to an ask that is
still solved, or they stop guarding the shared snapshot. No other test script was run on the cure.

## For the decision

- Nothing here holds the release: the extra work is the right answer to a question that was answered wrongly.
- With the cure the timed rise is 13 % instead of 21 %. The rest is the five degree tiles and solve 10. Taking it
  back means fewer background what-ifs while away, or a different start for them; neither was measured, and a different
  start may change the figures.
- Seen, not examined: the fuse advisor is a weekly job but ran twice in this four-hour window, before and after the
  replayed reload. Whether a real reload repeats it, or only the replay's store does, was not checked.

Files: `count.py` (the counter), `report.py`, `timed.py` and `cmp.py` (the tables), `control.py`, `cure.patch`.
