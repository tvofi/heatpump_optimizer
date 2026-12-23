Fix review: blocked a585cd63b72992d2d37ace6a5e67ced2a154927f class-open: optimizer.py:6086 and optimizer.py:1992 combi_dhw_net_series without the compressor's level; thermal_model.py:2678 dhw_cap_per_cop_kw without the COP floor

Pre-review of the returned repair, read at `a585cd63b72992d2d37ace6a5e67ced2a154927f` (`handoff/r12-fix-4859`), which is not on the pull request: its head is still `216040cbe4`. The repair is one merge of main `d5d04e266d` and nothing else. The merge is sound and clears the conflict. The two law seams the review of `216040cbe4` blocked on are unchanged by it, and the body names neither as residue.

Not judged, as dispatched: the solver-step cost of the supply ceiling in `tests/stress.py`.

## Block

1. **The combi hot-water series the plan is scored on is still derated at the hot-water draw alone; the published walk derates it at space plus hot water.** `combi_dhw_net_series` has no level argument. `optimizer.py:6086` calls it with the space plan `heat` in scope, while `simulate_trajectory_with_dhw` passes `level_kw=sp_i + dw_i`. The body says both walks pass the level.

   Measured at this head with real `optimize` solves: combi 300 L, valve manual, 24 h, my own price curve. The reference is the same series with `heat + dhw` as the level, on the same published plan.

   | derate | zones | outdoor, C | two-leg steps | net heat overstated, kWh | largest step, kW | objective, as is | objective, level passed |
   |---|---|---|---|---|---|---|---|
   | 0.3 | 1 | -8 | 8 | 0.9340 | 0.9155 | 143.6877 | 143.5743 |
   | 0.3 | 1 | 2 | 7 | 0.1528 | 0.1178 | 99.2682 | 99.2936 |
   | 0.3 | 2 | -8 | 10 | 0.6154 | 0.5753 | 163.8848 | 163.7333 |
   | 0.3 | 2 | 2 | 6 | 0.0980 | 0.0964 | 103.9170 | 103.9343 |
   | 0 | 1 and 2 | -8 | 0 | 0.0000 | 0.0000 | null | null |

   The derate 0 solves hold no two-leg step, so that null shows no more than the instrument reading 0. The objective ranks the descent arms and valve schedules; no flipped choice was seen or searched for. `optimizer.py:1992`, the series the space descent runs against, omits the level too. There the space draw is the unknown, so it is no pass-through: read, not measured.

   Owed: the level at 6086 with a check that fails without it, and 1992 closed or named in the body as residue with its reason.
   Carry: dismissed: owed inside this pull request before it merges

2. **The hot-water taper's cap is still not floored.** `dhw_cap_per_cop_kw` calls `heat_per_cop_kw(params, max_power)` without the COP, so the cap falls below the floored forward law it bounds. The body says the forward law and its inverse are floored alike everywhere. Derate 0.3, 3 kW, maximum outlet 55, charge offset 5, tank 50, where the taper fraction is exactly 1 and should take nothing:

   | COP | `dhw_heat_kw` | `delivered_heat_kw` | ratio |
   |---|---|---|---|
   | 1.2 | 2.52 | 3.00 | 0.84 |
   | 1.4 | 2.94 | 3.00 | 0.98 |
   | 2.0 | 4.20 | 4.20 | 1.00 |

   At 52.5 C, half the taper, the ratios are the same. At derate 0 every ratio is 1. Main `d5d04e266d` gives the same `dhw_heat_kw`, so the seam is left behind rather than introduced. It needs a maximum outlet set, a derate, and a hot-water COP under 1/(1 - derate).

   Owed: the COP handed through, with a check that fails without it.
   Carry: dismissed: owed inside this pull request before it merges

## Earlier findings of the review of 216040cbe4

- Conflict with main in `tests/wood_advisor.py`: resolved. This tree differs from git's own merge in that file alone, both check blocks are kept, and `git merge-tree` against main `ed93672c04` is clean.
  Carry: dismissed: resolved at this head
- `class_ratchet.py` red inherited from main: cleared, it passes here.
  Carry: dismissed: resolved at this head
- `docs/how-it-works.md` still says the plan prices each step at the combined draw, while the hot-water planner prices at its own: no file under `docs/` was touched by hand in this repair.
  Carry: dismissed: a wording note for this pull request's next push
- The silent drop of a stored super-Carnot map, the ceiling's residual ringing on very light slabs, and the two unchanged pre-derate readers stay as that review left them; the repair does not reach them.
  Carry: dismissed: unchanged notes already settled in the earlier review

## The merge

- Main's production delta over the old head is 26 files of time arithmetic. No line it adds computes a COP, a derate, a delivered heat, a loss or a ceiling, so it opens no new seam of this class.
- `R.check(` counts in `tests/wood_advisor.py`: 39, 40, 43, 44 at `e24da1b7f0`, `216040cbe4`, `d5d04e266d` and here, as the body says.
- The two re-keyed coordinator lines in the body, 5137 and 9086, hold the quoted text.
- `VERSION`, the manifest, the release notes and `tests/golden` are main's. Every structure budget that moves goes down.

## Evidence

- At this head: `features_model.py` 381 ok, `wood_advisor.py` 33 ok, `guard_pins.py` 635 ok, `structure.py` and `class_ratchet.py` pass, `env_drift.py --all` reads no unclaimed drift and no stale fixture over 57 scenarios.
- Mutants on copies of this head, failing checks. `features_model.py`: `derated_cop` bare 5, `direct_excess_kw` zero 10, `combi_net_floored_kw` off 8, coil excess off 2, Carnot guard off 2, inert comment 0. `wood_advisor.py`: `_no_advice` sharing one dict 1, `_scan_wood_night` at now 1, at the horizon 1, inert comment 0.
- The two instruments behind the block tables are this reviewer's, not a finder's.
- `entities.py` is inconclusive: it had not reached its summary after 900 s on a shared 4-core box, so neither a pass nor a red is claimed. Its log carries FAIL lines that look like the script's own planted controls; not all were traced.
- Not run here: the finders' harnesses, which that earlier review reproduced at `216040cbe4`; `features.py`, `tests/stress.py`, the mutation table, `arch_score.py`. No CI run exists for this head.

RESULT blocked: 2 law seams open, 0 new defects from the merge
